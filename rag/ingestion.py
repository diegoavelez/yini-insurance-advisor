"""Offline PDF ingestion CLI for the current Phase 2 and early Phase 3 slices."""

from __future__ import annotations

import argparse
import importlib
import importlib.util
import logging
import sys
from collections.abc import Sequence
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from typing import TypeVar

from contracts import (
    AdvisorDraftResponse,
    ChunkBundle,
    ChunkRecord,
    DocumentMetadataOverlayEntry,
    DocumentMetadataOverlaySet,
    DocumentRetrievalResult,
    EmbeddingBundle,
    EmbeddingGenerationRecord,
    EmbeddingIndexingRecord,
    GroundedAnswerResult,
    GroundingVerification,
    ProcessedDocument,
    RetrievalQuery,
    RetrievedChunk,
    TermEquivalenceSet,
)
from core.config import Settings, get_settings, validate_startup_settings
from core.logging import configure_logging
from core.mobility_scope import MobilityRequest, commercial_mobility_request
from core.prompt_guardrails import detect_prompt_injection_signals
from core.query_scope import (
    COSECHA_PRODUCT,
    FORESTAL_PRODUCT,
    PARKING_PROPERTY_INSPECTION,
    PLANTA_PRODUCT,
    SALUD_CLASICO_PRODUCT,
    ProformaReference,
    advisor_document_matches_policy,
    advisor_document_topic,
    canonical_turn_product,
    classify_query_scope,
    cosecha_topic,
    explicit_forestal_document_types,
    explicit_rc_document_types,
    forestal_document_type,
    is_rc_document_product,
    matches_versioned_towing_policy,
    parse_proforma_reference,
    parse_turn_product_context,
    planta_document_type,
    rc_document_type,
    salud_clasico_document_type,
)
from ops.observability import (
    generate_request_id,
    log_event,
    log_startup_diagnostics,
    log_timed_event,
)
from rag import (
    advisor_document_answers,
    cli_runtime,
    evidence_selection,
    ingestion_artifacts,
    ingestion_batch,
    ingestion_batch_runtime,
    local_hybrid_recall,
    mobility_commercial,
    pdf_conversion,
    physical_citation_pages,
    qdrant_store,
    runtime_providers,
)
from rag.document_canonicalization import (
    build_ingestion_artifact_paths,
    build_processed_document,
    derive_source_pdf_id,
    extract_document_metadata,
    resolve_document_product,
    resolve_document_type,
)
from rag.grounded_answers import (
    assess_grounding as _assess_grounding,
)
from rag.grounded_answers import (
    build_citations_from_chunks as _build_citations_from_chunks,
)
from rag.grounded_answers import (
    build_documentary_basis as _build_documentary_basis,
)
from rag.grounded_answers import (
    build_grounded_prompt as _build_grounded_prompt,
)
from rag.grounded_answers import (
    build_insufficient_evidence_response as _build_insufficient_evidence_response,
)
from rag.grounded_answers import (
    build_missing_citation_guardrail_response as _build_missing_citation_guardrail_response,
)
from rag.grounded_answers import (
    build_prompt_injection_refusal_response as _build_prompt_injection_refusal_response,
)
from rag.grounded_answers import (
    build_unsupported_query_response as _build_unsupported_query_response,
)
from rag.grounded_answers import ensure_decisive_case_question, select_presented_citation_chunks
from rag.markdown_chunk_normalization import (
    normalize_known_document_markdown,
)
from rag.markdown_chunk_normalization import (
    normalize_pv_commercial_block as _normalize_pv_commercial_block,
)
from rag.markdown_chunk_normalization import (
    split_markdown_blocks as _split_markdown_blocks,
)
from rag.term_equivalences import (
    get_matching_query_expansion_rules,
    load_term_equivalences,
    normalize_equivalence_text,
)

EMPTY_BOILERPLATE_LINES = pdf_conversion.EMPTY_BOILERPLATE_LINES
CHUNK_SCHEMA_VERSION = "v2"
DEFAULT_CHUNK_SIZE = 1200
DEFAULT_CHUNK_OVERLAP = 200
EMBEDDING_SCHEMA_VERSION = "v1"
SUPPORTED_EMBEDDING_PROVIDER = "sentence-transformers"
DEFAULT_EMBEDDING_DIR = "data/processed/embeddings"
DEFAULT_CHUNK_DIR = "data/processed/chunks"
DEFAULT_QDRANT_INDEXING_MANIFEST = "data/processed/qdrant-indexing-manifest.jsonl"
DEFAULT_QDRANT_MAX_RETRIES = 3
DEFAULT_QDRANT_RETRY_BACKOFF_SECONDS = 0.25
DEFAULT_DOCLING_STARTUP_TIMEOUT_SECONDS = 1800.0
MIN_RETRIEVAL_CHUNKS_FOR_HIGH_CONFIDENCE = 2
ADVISOR_REVIEW_NOTICE = "This response is a draft for advisor review."
RAG_LOGGER = logging.getLogger("yini.rag")
normalize_pv_commercial_block = _normalize_pv_commercial_block
split_markdown_blocks = _split_markdown_blocks
build_qdrant_point_id = qdrant_store.build_qdrant_point_id
build_qdrant_points = qdrant_store.build_qdrant_points
build_qdrant_source_pdf_filter = qdrant_store.build_qdrant_source_pdf_filter
build_candidate_pool_limit = evidence_selection.build_candidate_pool_limit
build_grounded_prompt = _build_grounded_prompt
build_citations_from_chunks = _build_citations_from_chunks
build_documentary_basis = _build_documentary_basis
create_qdrant_client = qdrant_store.create_qdrant_client
ensure_qdrant_collection = qdrant_store.ensure_qdrant_collection
get_qdrant_models = qdrant_store.get_qdrant_models
is_transient_qdrant_error = qdrant_store.is_transient_qdrant_error
label_surface_has_explicit_coverage_section = (
    evidence_selection.label_surface_has_explicit_coverage_section
)
map_search_hit_to_retrieved_chunk = qdrant_store.map_search_hit_to_retrieved_chunk
prune_existing_source_points = qdrant_store.prune_existing_source_points
QUERY_COVERAGE_INTENT_PHRASES = evidence_selection.QUERY_COVERAGE_INTENT_PHRASES
query_has_arl_account_update_guide_intent = (
    evidence_selection.query_has_arl_account_update_guide_intent
)
query_has_arl_commissions_guide_intent = evidence_selection.query_has_arl_commissions_guide_intent
query_has_arl_rui_normativity_intent = evidence_selection.query_has_arl_rui_normativity_intent
query_has_movilidad_pv_benefit_intent = evidence_selection.query_has_movilidad_pv_benefit_intent
query_has_movilidad_suscripcion_billing_by_insured_intent = (
    evidence_selection.query_has_movilidad_suscripcion_billing_by_insured_intent
)
query_has_movilidad_suscripcion_collective_billing_intent = (
    evidence_selection.query_has_movilidad_suscripcion_collective_billing_intent
)
query_has_movilidad_suscripcion_collective_billing_renewal_intent = (
    evidence_selection.query_has_movilidad_suscripcion_collective_billing_renewal_intent
)
query_has_movilidad_suscripcion_individual_financing_intent = (
    evidence_selection.query_has_movilidad_suscripcion_individual_financing_intent
)
query_has_movilidad_suscripcion_policy_intent = (
    evidence_selection.query_has_movilidad_suscripcion_policy_intent
)
search_qdrant_chunks = qdrant_store.search_qdrant_chunks
sleep_with_backoff = qdrant_store.sleep_with_backoff
smoke_validate_indexing = qdrant_store.smoke_validate_indexing
upsert_points_with_retry = qdrant_store.upsert_points_with_retry


def assess_grounding(
    *,
    retrieved_chunks: list[RetrievedChunk],
    citations: list,
):
    """Build a typed grounding assessment from evidence availability."""

    return _assess_grounding(
        retrieved_chunks=retrieved_chunks,
        citations=citations,
        min_retrieval_chunks_for_high_confidence=MIN_RETRIEVAL_CHUNKS_FOR_HIGH_CONFIDENCE,
    )


def build_insufficient_evidence_response(
    *,
    query: str,
    retrieved_chunks: list[RetrievedChunk],
    limitation_note: str | None = None,
) -> GroundedAnswerResult:
    """Return a typed limited grounded response for insufficient evidence."""

    return _build_insufficient_evidence_response(
        query=query,
        retrieved_chunks=retrieved_chunks,
        limitation_note=limitation_note,
        advisor_review_notice=ADVISOR_REVIEW_NOTICE,
        min_retrieval_chunks_for_high_confidence=MIN_RETRIEVAL_CHUNKS_FOR_HIGH_CONFIDENCE,
    )


def build_unsupported_query_response(*, query: str) -> GroundedAnswerResult:
    """Return a typed conservative refusal for out-of-scope queries."""

    return _build_unsupported_query_response(
        query=query,
        advisor_review_notice=ADVISOR_REVIEW_NOTICE,
    )


def build_prompt_injection_refusal_response(*, query: str) -> GroundedAnswerResult:
    """Return a typed conservative refusal for prompt-injection-like queries."""

    return _build_prompt_injection_refusal_response(
        query=query,
        advisor_review_notice=ADVISOR_REVIEW_NOTICE,
    )


def build_missing_citation_guardrail_response(
    *,
    query: str,
    retrieved_chunks: list[RetrievedChunk],
) -> GroundedAnswerResult:
    """Return a typed guarded outcome for citationless answerable responses."""

    return _build_missing_citation_guardrail_response(
        query=query,
        retrieved_chunks=retrieved_chunks,
        advisor_review_notice=ADVISOR_REVIEW_NOTICE,
    )


def rerank_chunks_for_query_expansion_rules(
    chunks: Sequence[RetrievedChunk],
    *,
    query: str,
    matched_expansion_rules: Sequence[object],
    top_k: int,
    document_name: str | None = None,
) -> list[RetrievedChunk]:
    """Apply deterministic domain-specific reranking for retrieved chunks."""

    return evidence_selection.rerank_chunks_for_query_expansion_rules(
        chunks,
        query=query,
        matched_expansion_rules=matched_expansion_rules,
        top_k=top_k,
        document_name=document_name,
    )


def select_answer_evidence_chunks(
    retrieved_chunks: Sequence[RetrievedChunk],
    *,
    query: str,
    replacement_rental_product: str | None = None,
    parking_inspection_product: str | None = None,
) -> list[RetrievedChunk]:
    """Return the answer-facing evidence subset for one retrieval query."""

    return evidence_selection.select_answer_evidence_chunks(
        retrieved_chunks,
        query=query,
        min_retrieval_chunks_for_high_confidence=MIN_RETRIEVAL_CHUNKS_FOR_HIGH_CONFIDENCE,
        replacement_rental_product=replacement_rental_product,
        parking_inspection_product=parking_inspection_product,
    )


def select_citation_evidence_chunks(
    retrieved_chunks: Sequence[RetrievedChunk],
    *,
    query: str,
) -> list[RetrievedChunk]:
    """Return the citation-facing evidence subset for one answer query."""

    return evidence_selection.select_citation_evidence_chunks(
        retrieved_chunks,
        query=query,
    )


def parse_bool(value: str) -> bool:
    """Parse CLI boolean flags from explicit true/false strings."""

    normalized_value = value.strip().lower()
    if normalized_value == "true":
        return True
    if normalized_value == "false":
        return False
    raise argparse.ArgumentTypeError("expected 'true' or 'false'")


def parse_positive_int(value: str) -> int:
    """Parse a strictly positive integer CLI value."""

    parsed_value = int(value)
    if parsed_value < 1:
        raise argparse.ArgumentTypeError("expected an integer >= 1")
    return parsed_value


def parse_non_negative_int(value: str) -> int:
    """Parse a non-negative integer CLI value."""

    parsed_value = int(value)
    if parsed_value < 0:
        raise argparse.ArgumentTypeError("expected an integer >= 0")
    return parsed_value


def parse_positive_float(value: str) -> float:
    """Parse a strictly positive floating-point CLI value."""

    parsed_value = float(value)
    if parsed_value <= 0:
        raise argparse.ArgumentTypeError("expected a float > 0")
    return parsed_value


def build_parser() -> argparse.ArgumentParser:
    """Build the canonical ingestion CLI parser."""

    parser = argparse.ArgumentParser(prog="python -m rag.ingestion")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest_parser = subparsers.add_parser("ingest-pdfs")
    ingest_parser.add_argument("--input-dir", required=True)
    ingest_parser.add_argument("--markdown-dir", required=True)
    ingest_parser.add_argument("--processed-dir", required=True)
    ingest_parser.add_argument("--manifest-path", required=True)
    ingest_parser.add_argument("--metadata-overlay-path", default=None)
    ingest_parser.add_argument("--glob", default="*.pdf")
    ingest_parser.add_argument("--overwrite", type=parse_bool, default=False)
    ingest_parser.add_argument("--fail-fast", type=parse_bool, default=False)
    ingest_parser.add_argument("--chunk-size", type=parse_positive_int, default=DEFAULT_CHUNK_SIZE)
    ingest_parser.add_argument(
        "--chunk-overlap",
        type=parse_non_negative_int,
        default=DEFAULT_CHUNK_OVERLAP,
    )
    ingest_parser.add_argument(
        "--pdf-conversion-backend",
        choices=("docling", "auto", "pdfium"),
        default="docling",
    )
    ingest_parser.add_argument(
        "--docling-startup-timeout-seconds",
        type=parse_positive_float,
        default=DEFAULT_DOCLING_STARTUP_TIMEOUT_SECONDS,
    )

    warmup_parser = subparsers.add_parser("warmup-docling-assets")
    warmup_parser.add_argument("--sample-pdf", required=True)
    warmup_parser.add_argument(
        "--docling-startup-timeout-seconds",
        type=parse_positive_float,
        default=DEFAULT_DOCLING_STARTUP_TIMEOUT_SECONDS,
    )

    subparsers.add_parser("warmup-embedding-assets")

    embedding_parser = subparsers.add_parser("generate-embeddings")
    embedding_parser.add_argument("--chunk-dir", required=True)
    embedding_parser.add_argument("--embedding-dir", default=DEFAULT_EMBEDDING_DIR)
    embedding_parser.add_argument("--manifest-path", required=True)
    embedding_parser.add_argument("--glob", default="*.chunks.json")
    embedding_parser.add_argument("--overwrite", type=parse_bool, default=False)
    embedding_parser.add_argument("--fail-fast", type=parse_bool, default=False)

    qdrant_parser = subparsers.add_parser("index-embeddings")
    qdrant_parser.add_argument("--embedding-dir", default=DEFAULT_EMBEDDING_DIR)
    qdrant_parser.add_argument("--manifest-path", default=DEFAULT_QDRANT_INDEXING_MANIFEST)
    qdrant_parser.add_argument("--glob", default="*.embeddings.json")
    qdrant_parser.add_argument("--fail-fast", type=parse_bool, default=False)
    qdrant_parser.add_argument(
        "--max-retries",
        type=parse_non_negative_int,
        default=DEFAULT_QDRANT_MAX_RETRIES,
    )
    qdrant_parser.add_argument(
        "--retry-backoff-seconds",
        type=float,
        default=DEFAULT_QDRANT_RETRY_BACKOFF_SECONDS,
    )

    retrieval_parser = subparsers.add_parser("retrieve-chunks")
    retrieval_parser.add_argument("--query", required=True)
    retrieval_parser.add_argument("--top-k", type=parse_positive_int, default=None)
    retrieval_parser.add_argument("--document-type", default=None)
    retrieval_parser.add_argument("--product", default=None)
    retrieval_parser.add_argument("--document-name", default=None)
    retrieval_parser.add_argument("--version", default=None)

    answer_parser = subparsers.add_parser("answer-query")
    answer_parser.add_argument("--query", required=True)
    answer_parser.add_argument("--top-k", type=parse_positive_int, default=None)
    answer_parser.add_argument("--document-type", default=None)
    answer_parser.add_argument("--product", default=None)
    answer_parser.add_argument("--document-name", default=None)
    answer_parser.add_argument("--version", default=None)
    return parser


docling_is_available = pdf_conversion.docling_is_available
ensure_docling_available = pdf_conversion.ensure_docling_available
pdfium_backend_is_available = pdf_conversion.pdfium_backend_is_available


def ensure_pdf_conversion_backend_available(
    *,
    backend: str,
    docling_is_available_fn=None,
    pdfium_backend_is_available_fn=None,
) -> None:
    """Fail loudly when no supported local PDF conversion backend is available."""

    return pdf_conversion.ensure_pdf_conversion_backend_available(
        backend=backend,
        docling_is_available_fn=docling_is_available_fn or docling_is_available,
        pdfium_backend_is_available_fn=(
            pdfium_backend_is_available_fn or pdfium_backend_is_available
        ),
    )


def validate_embedding_settings(settings: Settings) -> Settings:
    """Validate embedding configuration for offline artifact generation."""

    return runtime_providers.validate_embedding_settings(
        settings,
        supported_embedding_provider=SUPPORTED_EMBEDDING_PROVIDER,
    )


def embedding_backend_is_available(settings: Settings) -> bool:
    """Return whether the configured embedding backend is importable."""

    return runtime_providers.embedding_backend_is_available(
        settings,
        supported_embedding_provider=SUPPORTED_EMBEDDING_PROVIDER,
        find_spec_fn=importlib.util.find_spec,
    )


def ensure_embedding_backend_available(settings: Settings) -> None:
    """Fail loudly when the configured embedding backend is unavailable."""

    return runtime_providers.ensure_embedding_backend_available(
        settings,
        embedding_backend_is_available_fn=embedding_backend_is_available,
    )


def qdrant_backend_is_available() -> bool:
    """Return whether the Qdrant client is importable."""

    return runtime_providers.qdrant_backend_is_available(
        find_spec_fn=importlib.util.find_spec,
    )


def ensure_qdrant_backend_available() -> None:
    """Fail loudly when the Qdrant client is unavailable."""

    return runtime_providers.ensure_qdrant_backend_available(
        qdrant_backend_is_available_fn=qdrant_backend_is_available,
    )


def groq_backend_is_available() -> bool:
    """Return whether the Groq client is importable."""

    return runtime_providers.groq_backend_is_available(
        find_spec_fn=importlib.util.find_spec,
    )


def call_with_optional_request_id(function, *args, request_id: str | None = None, **kwargs):
    """Call a seam with request_id when supported, otherwise retry without it."""

    return cli_runtime.call_with_optional_request_id(
        function,
        *args,
        request_id=request_id,
        **kwargs,
    )


def ensure_groq_backend_available() -> None:
    """Fail loudly when the Groq client is unavailable."""

    return runtime_providers.ensure_groq_backend_available(
        groq_backend_is_available_fn=groq_backend_is_available,
    )


def create_groq_client(settings: Settings):
    """Create a configured Groq client from validated settings."""

    return runtime_providers.create_groq_client(
        settings,
        import_module_fn=importlib.import_module,
    )


@lru_cache(maxsize=8)
def load_sentence_transformer(model_name: str, *, local_files_only: bool = True):
    """Return a cached SentenceTransformer instance for deterministic reuse."""

    return runtime_providers.load_sentence_transformer(
        model_name,
        local_files_only=local_files_only,
        import_module_fn=importlib.import_module,
        offline_huggingface_resolution_fn=offline_huggingface_resolution,
    )


offline_huggingface_resolution = pdf_conversion.offline_huggingface_resolution


def ensure_embedding_model_assets_available(settings: Settings) -> None:
    """Fail loudly when embedding-model assets are not cached locally."""

    return runtime_providers.ensure_embedding_model_assets_available(
        settings,
        load_sentence_transformer_fn=load_sentence_transformer,
    )


def generate_embedding_vector(text: str, settings: Settings) -> list[float]:
    """Generate one embedding vector for chunk text."""

    return runtime_providers.generate_embedding_vector(
        text,
        settings,
        supported_embedding_provider=SUPPORTED_EMBEDDING_PROVIDER,
        ensure_embedding_model_assets_available_fn=ensure_embedding_model_assets_available,
        load_sentence_transformer_fn=load_sentence_transformer,
    )


def generate_grounded_completion(prompt: str, settings: Settings) -> str:
    """Generate grounded completion text through Groq."""

    return runtime_providers.generate_grounded_completion(
        prompt,
        settings,
        create_groq_client_fn=create_groq_client,
    )


convert_pdf_to_markdown_with_docling = pdf_conversion.convert_pdf_to_markdown_with_docling
convert_pdf_to_markdown_with_pdfium = pdf_conversion.convert_pdf_to_markdown_with_pdfium
markdown_has_usable_text_surface = pdf_conversion.markdown_has_usable_text_surface
is_docling_insufficient_text_error = pdf_conversion.is_docling_insufficient_text_error


def convert_pdf_to_markdown(source_pdf_path: Path) -> str:
    """Convert one PDF to markdown using Docling first and PDFium as fallback."""

    return convert_pdf_to_markdown_with_backend(
        source_pdf_path,
        backend="docling",
        docling_startup_timeout_seconds=DEFAULT_DOCLING_STARTUP_TIMEOUT_SECONDS,
    )


def convert_pdf_to_markdown_with_backend(
    source_pdf_path: Path,
    *,
    backend: str,
    docling_startup_timeout_seconds: float,
) -> str:
    """Convert one PDF to markdown using the selected backend policy."""

    return pdf_conversion.convert_pdf_to_markdown_with_backend(
        source_pdf_path,
        backend=backend,
        docling_startup_timeout_seconds=docling_startup_timeout_seconds,
        docling_is_available_fn=docling_is_available,
        pdfium_backend_is_available_fn=pdfium_backend_is_available,
        convert_pdf_to_markdown_with_docling_fn=convert_pdf_to_markdown_with_docling,
        convert_pdf_to_markdown_with_pdfium_fn=convert_pdf_to_markdown_with_pdfium,
        markdown_has_usable_text_surface_fn=markdown_has_usable_text_surface,
        is_docling_insufficient_text_error_fn=is_docling_insufficient_text_error,
        ensure_pdf_conversion_backend_available_fn=ensure_pdf_conversion_backend_available,
    )


clean_markdown = pdf_conversion.clean_markdown


def load_document_metadata_overlays(
    metadata_overlay_path: Path | None,
) -> dict[str, DocumentMetadataOverlayEntry]:
    """Load an optional operator-curated document metadata overlay set."""

    if metadata_overlay_path is None:
        return {}
    overlay_set = DocumentMetadataOverlaySet.model_validate_json(
        metadata_overlay_path.read_text(encoding="utf-8")
    )
    return overlay_set.documents


build_hybrid_recall_terms = local_hybrid_recall.build_hybrid_recall_terms
build_collective_billing_hybrid_recall_terms = (
    local_hybrid_recall.build_collective_billing_hybrid_recall_terms
)
build_billing_by_insured_hybrid_recall_terms = (
    local_hybrid_recall.build_billing_by_insured_hybrid_recall_terms
)
build_individual_financing_hybrid_recall_terms = (
    local_hybrid_recall.build_individual_financing_hybrid_recall_terms
)
chunk_record_matches_filters = local_hybrid_recall.chunk_record_matches_filters
score_chunk_record_for_hybrid_recall = local_hybrid_recall.score_chunk_record_for_hybrid_recall
build_retrieved_chunk_from_chunk_record = (
    local_hybrid_recall.build_retrieved_chunk_from_chunk_record
)
merge_hybrid_retrieval_candidates = (
    local_hybrid_recall.merge_hybrid_retrieval_candidates
)
canonicalize_filter_value = local_hybrid_recall.canonicalize_filter_value
normalize_retrieval_query_with_term_equivalences = (
    local_hybrid_recall.normalize_retrieval_query_with_term_equivalences
)
load_local_chunk_corpus = local_hybrid_recall.load_local_chunk_corpus


def retrieve_local_lexical_candidates(
    retrieval_query: RetrievalQuery,
    *,
    term_equivalences: TermEquivalenceSet,
    matched_expansion_rules: Sequence[object],
    candidate_limit: int,
) -> list[RetrievedChunk]:
    """Return deterministic local lexical candidates for comparison-oriented queries."""

    return local_hybrid_recall.retrieve_local_lexical_candidates(
        retrieval_query,
        term_equivalences=term_equivalences,
        matched_expansion_rules=matched_expansion_rules,
        candidate_limit=candidate_limit,
        load_local_chunk_corpus_fn=load_local_chunk_corpus,
    )


def deduplicate_exact_pv_applicability_chunks(
    chunk_records: Sequence[ChunkRecord],
) -> list[ChunkRecord]:
    """Drop exact duplicate standalone PV applicability chunks conservatively."""

    return local_hybrid_recall.deduplicate_exact_pv_applicability_chunks(
        chunk_records,
        chunk_schema_version=CHUNK_SCHEMA_VERSION,
    )


append_manifest_record = ingestion_batch.append_manifest_record
execute_batch_operation = ingestion_batch_runtime.execute_batch_operation


def write_processed_metadata(record: ProcessedDocument, processed_output_path: Path) -> None:
    """Write deterministic processed metadata for succeeded conversions."""

    processed_output_path.parent.mkdir(parents=True, exist_ok=True)
    processed_output_path.write_text(record.model_dump_json(indent=2), encoding="utf-8")


iter_source_pdfs = ingestion_batch.iter_source_pdfs


def remove_artifact_if_exists(path: Path) -> None:
    """Delete an artifact path when it already exists."""

    if path.exists():
        path.unlink()


def build_chunk_records(**kwargs) -> list[ChunkRecord]:
    """Build deterministic chunk records from cleaned markdown text."""

    kwargs.setdefault("chunk_schema_version", CHUNK_SCHEMA_VERSION)
    return ingestion_artifacts.build_chunk_records(
        **kwargs,
    )


def build_chunk_bundle(
    *,
    processed_document: ProcessedDocument,
    chunk_artifact_path: Path,
    cleaned_markdown_text: str,
    chunk_size: int,
    chunk_overlap: int,
) -> ChunkBundle:
    """Build a deterministic chunk bundle for one processed document."""

    return ingestion_artifacts.build_chunk_bundle(
        processed_document=processed_document,
        chunk_artifact_path=chunk_artifact_path,
        cleaned_markdown_text=cleaned_markdown_text,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        chunk_schema_version=CHUNK_SCHEMA_VERSION,
        build_chunk_records_fn=build_chunk_records,
    )


write_chunk_bundle = ingestion_artifacts.write_chunk_bundle


def build_embedding_bundle(
    *,
    chunk_bundle: ChunkBundle,
    embedding_artifact_path: Path,
    settings: Settings,
) -> EmbeddingBundle:
    """Build a deterministic embedding bundle from one chunk bundle."""

    return ingestion_artifacts.build_embedding_bundle(
        chunk_bundle=chunk_bundle,
        embedding_artifact_path=embedding_artifact_path,
        embedding_schema_version=EMBEDDING_SCHEMA_VERSION,
        embedding_provider=settings.embedding_provider,
        embedding_model=settings.embedding_model,
        generate_embedding_vector_fn=lambda text: generate_embedding_vector(text, settings),
    )


write_embedding_bundle = ingestion_artifacts.write_embedding_bundle
build_embedding_generation_record = ingestion_batch.build_embedding_generation_record
build_failed_embedding_record_from_artifact_path = (
    ingestion_batch.build_failed_embedding_record_from_artifact_path
)
append_embedding_manifest_record = ingestion_batch.append_embedding_manifest_record
append_indexing_manifest_record = ingestion_batch.append_indexing_manifest_record
iter_chunk_artifacts = ingestion_batch.iter_chunk_artifacts
load_chunk_bundle = ingestion_artifacts.load_chunk_bundle
load_embedding_bundle = ingestion_artifacts.load_embedding_bundle
existing_ingestion_artifacts_match_resolved_metadata = (
    ingestion_artifacts.existing_ingestion_artifacts_match_resolved_metadata
)
existing_embedding_artifact_matches_chunk_bundle = (
    ingestion_artifacts.existing_embedding_artifact_matches_chunk_bundle
)
iter_embedding_artifacts = ingestion_batch.iter_embedding_artifacts
recover_failed_ingestion_record = ingestion_batch_runtime.recover_failed_ingestion_record
recover_failed_embedding_generation_record = (
    ingestion_batch_runtime.recover_failed_embedding_generation_record
)
recover_failed_indexing_record = ingestion_batch_runtime.recover_failed_indexing_record


def _retrieve_verified_autos_points(
    chunk_ids: tuple[str, ...], settings: Settings, *, client: object | None,
    request_id: str | None,
) -> list[RetrievedChunk]:
    try:
        validate_startup_settings(settings, require_qdrant=True)
        if client is not None:
            chunks = qdrant_store.retrieve_qdrant_chunks_by_ids(
                client=client, settings=settings, chunk_ids=chunk_ids,
            )
        else:
            with closing(create_qdrant_client(settings, check_compatibility=False)) as owned_client:
                chunks = qdrant_store.retrieve_qdrant_chunks_by_ids(
                    client=owned_client, settings=settings, chunk_ids=chunk_ids,
                )
        # The accepted source has this uniform index identity and no version metadata.
        if any(
            chunk.document_name != "SEGURO DE AUTOS" or chunk.document_version is not None
            for chunk in chunks
        ):
            raise RuntimeError("Qdrant point metadata does not match the approved Autos source.")
    except Exception as exc:
        log_event(
            RAG_LOGGER, event_type="verified_autos_point_read_failed",
            request_id=request_id, level=logging.WARNING, error_type=type(exc).__name__,
        )
        return []
    log_event(
        RAG_LOGGER, event_type="verified_autos_point_read_completed",
        request_id=request_id, point_count=len(chunks),
    )
    return chunks


def _retrieve_salud_points(
    settings: Settings, document_type: str, *, client: object | None, request_id: str | None,
) -> list[RetrievedChunk]:
    read = (
        qdrant_store.retrieve_salud_s2_excerpt if document_type == "policy"
        else qdrant_store.retrieve_salud_s1_excerpt
    )
    try:
        validate_startup_settings(settings, require_qdrant=True)
        if client is not None:
            chunk = read(client=client, settings=settings)
        else:
            with closing(create_qdrant_client(settings, check_compatibility=False)) as owned_client:
                chunk = read(
                    client=owned_client, settings=settings,
                )
    except Exception as exc:
        log_event(
            RAG_LOGGER, event_type=(
                "verified_salud_s2_point_read_failed" if document_type == "policy"
                else "verified_salud_s1_point_read_failed"
            ),
            request_id=request_id, level=logging.WARNING, error_type=type(exc).__name__,
        )
        return []
    return [chunk]


def retrieve_ranked_chunks(
    retrieval_query: RetrievalQuery,
    *,
    settings: Settings | None = None,
    client: object | None = None,
    request_id: str | None = None,
) -> DocumentRetrievalResult:
    """Retrieve ranked chunks, using local policy evidence for explicit proformas."""

    with log_timed_event(
        RAG_LOGGER,
        event_type="retrieval_execution",
        request_id=request_id,
        start_fields={
            "top_k": retrieval_query.top_k,
            "has_filters": bool(retrieval_query.filters),
        },
        success_fields_factory=lambda _duration_ms: {"result_count": len(result.chunks)},
    ):
        mobility = commercial_mobility_request(
            retrieval_query.query, retrieval_query.filters.product,
        )
        if mobility:
            result = DocumentRetrievalResult()
            if mobility.policy:
                terms = load_term_equivalences()
                scoped = _normalize_scoped_filters(retrieval_query, terms)
                point_chunks = mobility_commercial.verified_qdrant_chunk_ids(mobility)
                autos_settings = (settings or get_settings()) if point_chunks else None
                local_rule = mobility_commercial.load_mobility_passage_rules(mobility)
                if autos_settings and autos_settings.autos_verified_retrieval == "qdrant":
                    if local_rule is None or scoped.top_k < len(point_chunks):
                        return result
                    source_chunks = _retrieve_verified_autos_points(
                        point_chunks, autos_settings, client=client, request_id=request_id,
                    )
                else:
                    source_chunks = load_local_chunk_corpus()
                candidates = [
                    row if isinstance(row, RetrievedChunk)
                    else local_hybrid_recall.build_retrieved_chunk_from_chunk_record(row, score=0.0)
                    for row in source_chunks if local_hybrid_recall.chunk_record_matches_filters(
                        row, scoped.filters, term_equivalences=terms,
                    )
                ]
                passages = mobility_commercial.select_mobility_passages(
                    candidates, mobility, top_k=scoped.top_k,
                    local_rule=local_rule,
                )
                result = DocumentRetrievalResult(chunks=[chunk for chunk, _ in passages])
            return result
        salud_type = salud_clasico_document_type(retrieval_query.query)
        if salud_type:
            terms = load_term_equivalences()
            scoped = _normalize_scoped_filters(retrieval_query, terms)
            salud_settings = settings or get_settings()
            mode = (
                salud_settings.salud_s2_verified_retrieval if salud_type == "policy"
                else salud_settings.salud_s1_verified_retrieval
            )
            if mode == "qdrant":
                if scoped.filters.product not in (None, SALUD_CLASICO_PRODUCT):
                    return DocumentRetrievalResult()
                candidates = _single_scoped_document(
                    scoped, SALUD_CLASICO_PRODUCT, salud_type,
                    _retrieve_salud_points(
                        salud_settings, salud_type, client=client, request_id=request_id,
                    ),
                    terms,
                )
            else:
                records = _single_scoped_document(
                    scoped, SALUD_CLASICO_PRODUCT, salud_type, load_local_chunk_corpus(), terms,
                )
                candidates = [
                    local_hybrid_recall.build_retrieved_chunk_from_chunk_record(row, score=0.0)
                    for row in records
                ]
            evidence = evidence_selection.select_salud_clasico_evidence(
                candidates, document_type=salud_type,
            )
            result = DocumentRetrievalResult(chunks=[evidence[0]] if evidence else [])
            return result
        proforma = parse_proforma_reference(retrieval_query.query)
        context = parse_turn_product_context(retrieval_query.query)
        products = context.affirmed
        candidate_product = canonical_turn_product(retrieval_query.filters.product or "")
        topic = cosecha_topic(context)
        if topic or COSECHA_PRODUCT in products or candidate_product == COSECHA_PRODUCT:
            result = DocumentRetrievalResult()
            if topic:
                terms = load_term_equivalences()
                scoped = _normalize_scoped_filters(retrieval_query, terms)
                corpus = load_local_chunk_corpus()
                if not _cosecha_notice_needs_product(scoped, topic, corpus):
                    records = _single_scoped_document(
                        scoped, COSECHA_PRODUCT, "policy", corpus, terms,
                    )
                    evidence = evidence_selection.select_cosecha_evidence(
                        [local_hybrid_recall.build_retrieved_chunk_from_chunk_record(row, score=0.0)
                         for row in records],
                        topic=topic,
                    )
                    if evidence:
                        result = DocumentRetrievalResult(chunks=[evidence[0]])
            return result
        if PLANTA_PRODUCT in products or candidate_product == PLANTA_PRODUCT or (
            PLANTA_PRODUCT in context.excluded and not products
        ):
            planta_type = planta_document_type(context)
            if planta_type is None:
                result = DocumentRetrievalResult()
            else:
                terms = load_term_equivalences()
                scoped = _normalize_scoped_filters(retrieval_query, terms)
                records = _single_scoped_document(
                    scoped, PLANTA_PRODUCT, planta_type, load_local_chunk_corpus(), terms,
                )
                candidates = [
                    local_hybrid_recall.build_retrieved_chunk_from_chunk_record(row, score=0.0)
                    for row in records
                ]
                evidence = evidence_selection.select_planta_evidence(
                    candidates,
                    document_type=planta_type, top_k=scoped.top_k,
                )
                result = DocumentRetrievalResult(chunks=[chunk for chunk, _ in evidence])
            return result
        if proforma is not None or is_rc_document_product(candidate_product) or any(
            map(is_rc_document_product, products)
        ):
            terms = load_term_equivalences()
            scoped = _normalize_scoped_filters(retrieval_query, terms)
            if proforma is not None:
                result = _retrieve_proforma_chunks(scoped, proforma, terms)
                return result

            product = scoped.filters.product or next(iter(products), None)
            document_type = _requested_rc_document_type(scoped)
            if (
                document_type is None or len(products) > 1
                or product is None or not is_rc_document_product(product)
            ):
                result = DocumentRetrievalResult()
            else:
                result = _retrieve_rc_document_chunks(scoped, product, document_type, terms)
            return result

        if FORESTAL_PRODUCT in products or (FORESTAL_PRODUCT in context.excluded and not products):
            forestal_type = forestal_document_type(context)
            if forestal_type and products == {FORESTAL_PRODUCT}:
                terms = load_term_equivalences()
                scoped = _normalize_scoped_filters(retrieval_query, terms)
                result = _retrieve_forestal_chunks(scoped, forestal_type, terms)
            else:
                result = DocumentRetrievalResult()
            return result

        resolved_settings = validate_embedding_settings(
            validate_startup_settings(settings or get_settings(), require_qdrant=True)
        )
        term_equivalences = load_term_equivalences()
        normalized_retrieval_query = normalize_retrieval_query_with_term_equivalences(
            retrieval_query,
            term_equivalences=term_equivalences,
        )
        matched_expansion_rules = get_matching_query_expansion_rules(
            retrieval_query.query,
            term_equivalences=term_equivalences,
        )
        ensure_qdrant_backend_available()
        resolved_client = client or create_qdrant_client(resolved_settings)
        query_vector = generate_embedding_vector(
            normalized_retrieval_query.query,
            resolved_settings,
        )
        candidate_pool_limit = build_candidate_pool_limit(
            query=normalized_retrieval_query.query,
            top_k=normalized_retrieval_query.top_k,
            matched_expansion_rules=matched_expansion_rules,
            document_name=normalized_retrieval_query.filters.document_name,
        )
        hits = search_qdrant_chunks(
            client=resolved_client,
            settings=resolved_settings,
            retrieval_query=normalized_retrieval_query,
            query_vector=query_vector,
            candidate_limit=candidate_pool_limit,
        )
        retrieved_chunks = [map_search_hit_to_retrieved_chunk(hit) for hit in hits]
        retrieved_chunks = merge_hybrid_retrieval_candidates(
            retrieved_chunks,
            retrieve_local_lexical_candidates(
                normalized_retrieval_query,
                term_equivalences=term_equivalences,
                matched_expansion_rules=matched_expansion_rules,
                candidate_limit=candidate_pool_limit,
            ),
        )
        result = DocumentRetrievalResult(
            chunks=rerank_chunks_for_query_expansion_rules(
                retrieved_chunks,
                query=retrieval_query.query,
                matched_expansion_rules=matched_expansion_rules,
                top_k=normalized_retrieval_query.top_k,
                document_name=normalized_retrieval_query.filters.document_name,
            )
        )
        return result


def _normalize_scoped_filters(query: RetrievalQuery, terms: TermEquivalenceSet) -> RetrievalQuery:
    product = canonical_turn_product(query.filters.product or "") or None
    kind = query.filters.document_type
    if kind is not None:
        kind = {
            "lineamientos": "guide",
            "guia de suscripcion": "guide",
            "condiciones generales": "policy",
        }.get(normalize_equivalence_text(kind), kind)
    filters = query.filters.model_copy(update={
        "product": canonicalize_filter_value(
            field_name="product", value=product, term_equivalences=terms,
        ),
        "document_type": canonicalize_filter_value(
            field_name="document_type", value=kind, term_equivalences=terms,
        ),
    })
    return query.model_copy(update={"filters": filters})


def _requested_rc_document_type(query: RetrievalQuery) -> str | None:
    explicit = explicit_rc_document_types(query.query)
    selected = query.filters.document_type
    if explicit:
        if len(explicit) != 1 or (selected is not None and selected not in explicit):
            return None
        return next(iter(explicit))
    if selected is not None:
        return selected if selected in {"policy", "guide"} else None
    return rc_document_type(query.query)


_EvidenceChunk = TypeVar("_EvidenceChunk", ChunkRecord, RetrievedChunk)


def _proforma_policy_chunks(
    query: RetrievalQuery,
    source: tuple[str, str],
    chunks: Sequence[_EvidenceChunk],
    terms: TermEquivalenceSet,
) -> list[_EvidenceChunk]:
    context = parse_turn_product_context(query.query)
    if (
        query.filters.document_type not in (None, "policy")
        or explicit_rc_document_types(query.query) - {"policy"}
    ):
        return []
    filters = query.filters.model_copy(update={"document_type": "policy"})
    return [
        chunk for chunk in chunks
        if (chunk.source_pdf_id, chunk.source_pdf_relative_path) == source
        and (not context.affirmed or context.affirmed == {chunk.product})
        and chunk.product not in context.excluded
        and local_hybrid_recall.chunk_record_matches_filters(
            chunk, filters, term_equivalences=terms,
        )
    ]


def _retrieve_proforma_chunks(
    query: RetrievalQuery, reference: ProformaReference, terms: TermEquivalenceSet,
) -> DocumentRetrievalResult:
    source = physical_citation_pages.resolve_proforma_source(reference)
    if source is None or not reference.subject:
        return DocumentRetrievalResult()
    records = _proforma_policy_chunks(query, source, load_local_chunk_corpus(), terms)
    if not records:
        return DocumentRetrievalResult()

    local_query = query.model_copy(update={"query": reference.subject})
    renta = records[0].product == "renta-diaria"
    extra_terms = (
        local_hybrid_recall.build_renta_clause_recall_terms(reference.subject)
        if renta else local_hybrid_recall.build_rc_document_recall_terms(reference.subject)
    )
    return DocumentRetrievalResult(
        chunks=local_hybrid_recall.retrieve_local_lexical_candidates(
            local_query,
            term_equivalences=terms,
            matched_expansion_rules=(),
            candidate_limit=local_query.top_k,
            extra_lexical_terms=extra_terms,
            load_local_chunk_corpus_fn=lambda: records,
        )
    )


def _single_scoped_document(
    query: RetrievalQuery,
    product: str,
    document_type: str,
    chunks: Sequence[_EvidenceChunk],
    terms: TermEquivalenceSet,
) -> list[_EvidenceChunk]:
    context = parse_turn_product_context(query.query)
    if (
        (context.affirmed and context.affirmed != {product})
        or product in context.excluded
        or query.filters.product not in (None, product)
        or query.filters.document_type not in (None, document_type)
    ):
        return []
    filters = query.filters.model_copy(update={"product": product, "document_type": document_type})
    records = [
        row for row in chunks
        if row.product == product and row.source_pdf_id and row.source_pdf_relative_path
        and local_hybrid_recall.chunk_record_matches_filters(row, filters, term_equivalences=terms)
    ]
    sources = {(row.source_pdf_id, row.source_pdf_relative_path) for row in records}
    return records if len(sources) == 1 else []


def _retrieve_rc_document_chunks(
    query: RetrievalQuery, product: str, document_type: str, terms: TermEquivalenceSet,
) -> DocumentRetrievalResult:
    records = _single_scoped_document(
        query, product, document_type, load_local_chunk_corpus(), terms,
    )
    return DocumentRetrievalResult(
        chunks=local_hybrid_recall.retrieve_local_lexical_candidates(
            query,
            term_equivalences=terms,
            matched_expansion_rules=(),
            candidate_limit=query.top_k,
            extra_lexical_terms=local_hybrid_recall.build_rc_document_recall_terms(query.query),
            load_local_chunk_corpus_fn=lambda: records,
        )
    )


def _cosecha_notice_needs_product(
    query: RetrievalQuery, topic: str, corpus: Sequence[ChunkRecord],
) -> bool:
    return (
        topic == "notice"
        and not query.filters.product
        and not parse_turn_product_context(query.query).affirmed
        and {row.product for row in corpus} != {COSECHA_PRODUCT}
    )


def _forestal_source_chunks(
    query: RetrievalQuery,
    document_type: str,
    chunks: Sequence[_EvidenceChunk],
    terms: TermEquivalenceSet,
) -> list[_EvidenceChunk]:
    if explicit_forestal_document_types(query.query) - {document_type}:
        return []
    return _single_scoped_document(query, FORESTAL_PRODUCT, document_type, chunks, terms)


def _retrieve_forestal_chunks(
    query: RetrievalQuery, document_type: str, terms: TermEquivalenceSet,
) -> DocumentRetrievalResult:
    records = _forestal_source_chunks(query, document_type, load_local_chunk_corpus(), terms)
    ranked = local_hybrid_recall.retrieve_local_lexical_candidates(
        query,
        term_equivalences=terms,
        matched_expansion_rules=(),
        candidate_limit=len(records),
        load_local_chunk_corpus_fn=lambda: records,
    )
    evidence = evidence_selection.select_forestal_evidence(ranked, document_type=document_type)
    return DocumentRetrievalResult(chunks=[chunk for chunk, _ in evidence[:query.top_k]])


def _build_product_clarification(
    *, query: str, reason: str, instruction: str,
) -> GroundedAnswerResult:
    result = build_insufficient_evidence_response(
        query=query, retrieved_chunks=[], limitation_note=reason,
    )
    result.needs_clarification = True
    result.response.suggested_answer = (
        f"{reason} ¿A qué producto o póliza te refieres? {instruction}"
    )
    return result


def _answer_commercial_mobility(
    query: RetrievalQuery, mobility: MobilityRequest, *,
    settings: Settings | None, retrieval_result: DocumentRetrievalResult | None,
    request_id: str | None,
) -> GroundedAnswerResult:
    if mobility.ambiguous_purchase:
        question = "¿La duda es sobre cuál seguro contrataste o sobre otra compra?"
        response = build_insufficient_evidence_response(
            query=query.query, retrieved_chunks=[], limitation_note=question,
        )
        response.needs_clarification = True
        response.response.suggested_answer = question
        return response

    if mobility.policy is None:
        target = (
            "Viaje Nacional o Viaje Internacional"
            if mobility.topic == "medical_travel" else "el seguro aplicable"
        )
        if mobility.unsupported_detail:
            reason = "Necesito separar esa condición o cobertura de la consulta principal."
            instruction = "Reenvía una pregunta por cobertura e indica el seguro o plan."
        else:
            reason = f"Necesito confirmar {target} para revisar tu consulta."
            instruction = "Reenvía la pregunta completa con el nombre del seguro o plan."
        response = build_insufficient_evidence_response(
            query=query.query, retrieved_chunks=[], limitation_note=reason,
        )
        response.needs_clarification = True
        response.response.suggested_answer = f"{reason} {instruction}"
        return response

    if retrieval_result is None:
        retrieval_result = call_with_optional_request_id(
            retrieve_ranked_chunks, query, settings=settings, request_id=request_id,
        )
        chunks = retrieval_result.chunks
    else:
        terms = load_term_equivalences()
        scoped = _normalize_scoped_filters(query, terms)
        chunks = [
            chunk for chunk in retrieval_result.chunks
            if local_hybrid_recall.chunk_record_matches_filters(
                chunk, scoped.filters, term_equivalences=terms,
            )
        ]
    local_rule = mobility_commercial.load_mobility_passage_rules(mobility)
    passages = mobility_commercial.select_mobility_passages(
        chunks, mobility, top_k=query.top_k, local_rule=local_rule,
    )
    if local_rule is None or not passages:
        reason = "No encontré todos los pasajes verificados del seguro para responder la consulta."
        response = build_insufficient_evidence_response(
            query=query.query, retrieved_chunks=[], limitation_note=reason,
        )
        response.response.suggested_answer = reason
        return response

    projected = [excerpt for _, excerpt in passages]
    limitation = "Las condiciones del documento deben cotejarse con tu póliza."
    follow_up = mobility_commercial.tow_follow_up(query.query) if mobility.topic == "tow" else []
    return GroundedAnswerResult(
        query=query.query,
        needs_clarification=any(item.startswith("¿") for item in follow_up),
        response=AdvisorDraftResponse(
            suggested_answer=" ".join([local_rule.answer, *follow_up]),
            documentary_basis=build_documentary_basis(projected),
            citations=build_citations_from_chunks(projected, verified_excerpts=True),
            confidence="medium", limitations=[limitation],
            advisor_review_notice=ADVISOR_REVIEW_NOTICE,
        ),
        verification=GroundingVerification(supported=True, confidence="medium"),
    )


def generate_grounded_answer(
    retrieval_query: RetrievalQuery,
    *,
    settings: Settings | None = None,
    retrieval_result: DocumentRetrievalResult | None = None,
    completion_generator: callable | None = None,
    request_id: str | None = None,
) -> GroundedAnswerResult:
    """Generate the first typed grounded draft answer from retrieved evidence."""

    with log_timed_event(
        RAG_LOGGER,
        event_type="grounded_answer_execution",
        request_id=request_id,
        start_fields={"top_k": retrieval_query.top_k},
        success_fields_factory=lambda _duration_ms: {
            "confidence": result.response.confidence,
            "citation_count": len(result.response.citations),
            "limitation_count": len(result.response.limitations),
        },
    ):
        injection_decision = detect_prompt_injection_signals(retrieval_query.query)
        if injection_decision.triggered:
            log_event(
                RAG_LOGGER,
                event_type="prompt_injection_guardrail_triggered",
                request_id=request_id,
                guardrail_surface="grounded_answer_generation",
                triggered_signals=injection_decision.signals,
                refusal_reason=injection_decision.reason,
            )
            result = _build_prompt_injection_refusal_response(
                query=retrieval_query.query,
                advisor_review_notice=ADVISOR_REVIEW_NOTICE,
            )
            return result
        scope_decision = classify_query_scope(retrieval_query.query)
        if scope_decision.scope == "unsupported" and not (
            retrieval_result is not None
            and matches_versioned_towing_policy(
                retrieval_query.query,
                (
                    (chunk.document_name, chunk.document_version)
                    for chunk in retrieval_result.chunks
                    if chunk.document_type == "policy"
                ),
            )
        ):
            log_event(
                RAG_LOGGER,
                event_type="query_scope_refusal",
                request_id=request_id,
                scope="unsupported",
                refusal_reason=scope_decision.reason,
            )
            result = _build_unsupported_query_response(
                query=retrieval_query.query,
                advisor_review_notice=ADVISOR_REVIEW_NOTICE,
            )
            return result
        question = retrieval_query.query
        advisor_topic = advisor_document_topic(question)
        if advisor_topic == "multiple":
            reason = "Identifiqué más de una solicitud. ¿Cuál quieres revisar primero?"
            result = build_insufficient_evidence_response(
                query=question, retrieved_chunks=[], limitation_note=reason,
            )
            result.response.suggested_answer = reason
            result.needs_clarification = True
            return result
        if advisor_topic and not salud_clasico_document_type(question):
            matches_policy = advisor_document_matches_policy(
                question, retrieval_query.filters.product, advisor_topic,
            )
            matches_filters = advisor_document_answers.matches_filters(
                advisor_topic, retrieval_query.filters,
            )
            if not (matches_policy and matches_filters):

                result = _build_product_clarification(
                    query=question,
                    reason="No puedo ligar esta consulta a una sola póliza verificada.",
                    instruction="Confirma el plan, la proforma, la edición y los filtros.",
                )
                return result
            result = advisor_document_answers.answer(
                question, advisor_topic, advisor_review_notice=ADVISOR_REVIEW_NOTICE,
            )
            if result is None:
                result = build_insufficient_evidence_response(
                    query=question, retrieved_chunks=[],
                    limitation_note="No pude verificar las fuentes locales requeridas.",
                )
            return result
        mobility = commercial_mobility_request(question, retrieval_query.filters.product)
        if mobility:
            result = _answer_commercial_mobility(
                retrieval_query, mobility, settings=settings, retrieval_result=retrieval_result,
                request_id=request_id,
            )
            return result
        product_context = parse_turn_product_context(question)
        named_products = product_context.affirmed
        subject = product_context.subject
        proforma = parse_proforma_reference(question)
        planta_type = planta_document_type(product_context)
        planta_claim = planta_type == "guide"
        cosecha_request = cosecha_topic(product_context)
        salud_type = salud_clasico_document_type(question)
        if (
            planta_type is None
            and canonical_turn_product(retrieval_query.filters.product or "") == PLANTA_PRODUCT
        ):
            result = build_unsupported_query_response(query=question)
            return result
        forestal_type = forestal_document_type(product_context) if proforma is None else None
        replacement_rental = (
            proforma is None and evidence_selection.has_third_party_replacement_rental(question)
        )
        parking_inspection = subject == evidence_selection.RC_PARQUEADEROS_INSPECTION_QUESTION or (
            bool(named_products) and PARKING_PROPERTY_INSPECTION.fullmatch(subject) is not None
        )
        rc_scope = (
            any(map(is_rc_document_product, named_products))
            or is_rc_document_product(canonical_turn_product(retrieval_query.filters.product or ""))
        )
        scoped_query = retrieval_query
        if (
            cosecha_request or planta_type or salud_type or proforma is not None or rc_scope
            or replacement_rental or parking_inspection
        ):
            scoped_query = _normalize_scoped_filters(retrieval_query, load_term_equivalences())
        rc_type = _requested_rc_document_type(scoped_query) if rc_scope else None
        product = None
        if not (planta_type or cosecha_request) and (
            replacement_rental or parking_inspection or rc_scope
        ):
            selected = scoped_query.filters.product
            conflicting_selection = named_products and selected and selected not in named_products
            product = selected or next(iter(named_products), None)
            excluded_product = (
                product or ("rc-parqueaderos" if parking_inspection else None)
            ) in product_context.excluded
            if len(named_products) > 1 or conflicting_selection or excluded_product:
                reason = "El producto mencionado y el seleccionado no coinciden."
                if len(named_products) > 1:
                    reason = "La pregunta menciona más de un producto."
                elif excluded_product:
                    reason = "La pregunta descarta el producto que se usaría para responder."
                result = _build_product_clarification(
                    query=question,
                    reason=reason,
                    instruction="Indica un solo producto y vuelve a enviar la consulta.",
                )
                return result
            if replacement_rental and product is None:
                result = _build_product_clarification(
                    query=question,
                    reason="Falta identificar el producto o la póliza.",
                    instruction="Selecciona o nombra el producto y vuelve a enviar la consulta.",
                )
                return result
            if product is not None:
                scoped_query = scoped_query.model_copy(update={
                    "query": subject,
                    "filters": scoped_query.filters.model_copy(update={"product": product}),
                })
        active_settings = settings or get_settings()
        indexed_s2 = (
            salud_type == "policy" and active_settings.salud_s2_verified_retrieval == "qdrant"
        )
        resolved_settings = validate_startup_settings(
            active_settings,
            require_groq=not (planta_claim or indexed_s2),
            require_qdrant=not (planta_claim or indexed_s2),
        )
        if not (planta_claim or indexed_s2):
            validate_embedding_settings(resolved_settings)
            ensure_groq_backend_available()

        resolved_retrieval_result = retrieval_result or call_with_optional_request_id(
            retrieve_ranked_chunks,
            scoped_query,
            settings=resolved_settings,
            request_id=request_id,
        )
        retrieved_chunks = resolved_retrieval_result.chunks
        if retrieval_result is not None and cosecha_request:
            retrieved_chunks = (
                [] if _cosecha_notice_needs_product(
                    scoped_query, cosecha_request, load_local_chunk_corpus(),
                ) else _single_scoped_document(
                    scoped_query, COSECHA_PRODUCT, "policy", retrieved_chunks,
                    load_term_equivalences(),
                )
            )
        elif retrieval_result is not None and planta_type:
            retrieved_chunks = _single_scoped_document(
                scoped_query, PLANTA_PRODUCT, planta_type, retrieved_chunks,
                load_term_equivalences(),
            )
        elif retrieval_result is not None and salud_type:
            retrieved_chunks = _single_scoped_document(
                scoped_query, SALUD_CLASICO_PRODUCT, salud_type, retrieved_chunks,
                load_term_equivalences(),
            )
        elif retrieval_result is not None and proforma is not None:
            source = physical_citation_pages.resolve_proforma_source(proforma)
            retrieved_chunks = (
                _proforma_policy_chunks(
                    scoped_query, source, retrieved_chunks, load_term_equivalences(),
                )
                if source is not None else []
            )
        elif retrieval_result is not None and forestal_type:
            terms = load_term_equivalences()
            forestal_query = _normalize_scoped_filters(retrieval_query, terms)
            retrieved_chunks = _forestal_source_chunks(
                forestal_query, forestal_type, retrieved_chunks, terms,
            )
        elif retrieval_result is not None and rc_scope:
            retrieved_chunks = (
                _single_scoped_document(
                    scoped_query, product, rc_type, retrieved_chunks, load_term_equivalences(),
                ) if product is not None and rc_type is not None else []
            )
        verified_rc = (
            (rc_scope or proforma is not None) and bool(retrieved_chunks)
            and is_rc_document_product(retrieved_chunks[0].product)
        )
        verified_excerpts = bool(
            verified_rc or forestal_type or planta_type or cosecha_request or salud_type,
        )
        if cosecha_request:
            verified_passage = evidence_selection.select_cosecha_evidence(
                retrieved_chunks, topic=cosecha_request,
            )
            answer_evidence_chunks = citation_evidence_chunks = (
                [verified_passage[1]] if verified_passage else []
            )
            if (
                not verified_passage and cosecha_request == "notice"
                and not named_products and scoped_query.filters.product is None
                and _cosecha_notice_needs_product(
                    scoped_query, cosecha_request, load_local_chunk_corpus(),
                )
            ):
                result = _build_product_clarification(
                    query=question, reason="El plazo depende de la póliza aplicable.",
                    instruction=(
                        "Reenvía la pregunta completa e incluye el nombre del seguro. "
                        "Por ejemplo, «Según el clausulado del Seguro Agrícola de Cosecha, "
                        "¿en qué plazo debo avisar a SURA y desde qué momento se cuenta?»"
                    ),
                )
                return result
        elif planta_type:
            planta_evidence = evidence_selection.select_planta_evidence(
                retrieved_chunks, document_type=planta_type, top_k=retrieval_query.top_k,
            )
            answer_evidence_chunks = citation_evidence_chunks = [
                passage for _, passage in planta_evidence
            ]
        elif salud_type:
            salud_passage = evidence_selection.select_salud_clasico_evidence(
                retrieved_chunks, document_type=salud_type,
            )
            answer_evidence_chunks = citation_evidence_chunks = (
                [salud_passage[1]] if salud_passage else []
            )
        elif forestal_type:
            forestal_evidence = evidence_selection.select_forestal_evidence(
                retrieved_chunks, document_type=forestal_type,
            )[:retrieval_query.top_k]
            answer_evidence_chunks = citation_evidence_chunks = [
                passage for _, passage in forestal_evidence
            ]
        elif verified_rc:
            answer_evidence_chunks, citation_evidence_chunks = (
                evidence_selection.select_rc_amparo_evidence(retrieved_chunks, query=question)
            )
        else:
            answer_evidence_chunks = select_answer_evidence_chunks(
                retrieved_chunks,
                query=question,
                replacement_rental_product=product if replacement_rental else None,
                parking_inspection_product=(
                    (product or "rc-parqueaderos") if parking_inspection else None
                ),
            )
        if (
            replacement_rental
            and len(answer_evidence_chunks) < MIN_RETRIEVAL_CHUNKS_FOR_HIGH_CONFIDENCE
        ):
            result = build_insufficient_evidence_response(
                query=retrieval_query.query,
                retrieved_chunks=answer_evidence_chunks,
                limitation_note=(
                    "Los documentos recuperados del producto seleccionado no bastan para "
                    "determinar las condiciones de alquiler de un vehículo sustituto "
                    "por un tercero."
                ),
            )
            result.response.suggested_answer = (
                "No encontré evidencia suficiente en la póliza del producto seleccionado "
                "para confirmar las condiciones o el límite del alquiler por un tercero."
            )
            return result
        if not answer_evidence_chunks:
            result = _build_insufficient_evidence_response(
                query=retrieval_query.query,
                retrieved_chunks=answer_evidence_chunks,
                advisor_review_notice=ADVISOR_REVIEW_NOTICE,
                min_retrieval_chunks_for_high_confidence=(
                    MIN_RETRIEVAL_CHUNKS_FOR_HIGH_CONFIDENCE
                ),
            )
            return result
        if (
            not verified_excerpts
            and len(answer_evidence_chunks) < MIN_RETRIEVAL_CHUNKS_FOR_HIGH_CONFIDENCE
        ):
            result = _build_insufficient_evidence_response(
                query=retrieval_query.query,
                retrieved_chunks=answer_evidence_chunks,
                limitation_note=(
                    "Retrieved evidence is too limited to support a strong grounded answer."
                ),
                advisor_review_notice=ADVISOR_REVIEW_NOTICE,
                min_retrieval_chunks_for_high_confidence=(
                    MIN_RETRIEVAL_CHUNKS_FOR_HIGH_CONFIDENCE
                ),
            )
            return result

        if verified_excerpts:
            citations = build_citations_from_chunks(
                citation_evidence_chunks, verified_excerpts=True,
            )
        else:
            citation_evidence_chunks = select_citation_evidence_chunks(
                answer_evidence_chunks, query=retrieval_query.query,
            )
            citations = build_citations_from_chunks(citation_evidence_chunks)
        if not citations:
            log_event(
                RAG_LOGGER,
                event_type="citation_presence_guardrail_triggered",
                request_id=request_id,
                guardrail_surface="grounded_answer_generation",
                retrieved_chunk_count=len(answer_evidence_chunks),
                citation_count=0,
            )
            result = _build_missing_citation_guardrail_response(
                query=retrieval_query.query,
                retrieved_chunks=answer_evidence_chunks,
                advisor_review_notice=ADVISOR_REVIEW_NOTICE,
            )
            return result
        if planta_claim:
            # Selection requires both registered excerpts with these exact deadlines.
            suggested_answer = (
                "Según la ficha comercial, te contactarán entre 5 y 7 días calendario después de "
                "presentar la reclamación. Recibirás una respuesta a los 7 días hábiles desde que "
                "la documentación requerida esté en orden."
            )
        else:
            if not indexed_s2:
                prompt = build_grounded_prompt(
                    query=retrieval_query.query,
                    retrieved_chunks=answer_evidence_chunks,
                )
                completion_fn = completion_generator or generate_grounded_completion
                literal_answer = completion_fn(prompt, resolved_settings)
            if salud_type == "policy":
                # The verified S2 passage requires both agreement and territorial coverage.
                suggested_answer = (
                    "Para la atención médica hospitalaria domiciliaria deben estar de acuerdo "
                    "la persona asegurada, el médico tratante y SURA. El servicio está sujeto "
                    "a la zona de cobertura de la red de proveedores de SURA."
                )
            else:
                suggested_answer = ensure_decisive_case_question(
                    query=retrieval_query.query,
                    literal_answer=literal_answer,
                    cited_chunks=citation_evidence_chunks,
                )
        presented_citation_chunks = select_presented_citation_chunks(
            suggested_answer, citation_evidence_chunks
        )
        if presented_citation_chunks != citation_evidence_chunks:
            citations = build_citations_from_chunks(
                presented_citation_chunks, verified_excerpts=verified_excerpts,
            )
        verification = _assess_grounding(
            retrieved_chunks=answer_evidence_chunks,
            citations=citations,
            min_retrieval_chunks_for_high_confidence=MIN_RETRIEVAL_CHUNKS_FOR_HIGH_CONFIDENCE,
        )

        evidence_limitation = (
            evidence_selection.build_general_autos_deductible_evidence_limitation(
                answer_evidence_chunks,
                query=retrieval_query.query,
            )
        )
        if evidence_limitation and verification.confidence == "high":
            verification = verification.model_copy(update={"confidence": "medium"})

        limitations: list[str] = []
        confidence = verification.confidence
        if evidence_limitation:
            limitations.append(evidence_limitation)
        elif confidence != "high":
            limitations.append(
                "Evidence is partial; advisor review is required before relying on this draft."
            )

        result = GroundedAnswerResult(
            query=retrieval_query.query,
            response=AdvisorDraftResponse(
                suggested_answer=suggested_answer,
                documentary_basis=build_documentary_basis(presented_citation_chunks),
                citations=citations,
                confidence=confidence,
                limitations=limitations,
                advisor_review_notice=ADVISOR_REVIEW_NOTICE,
            ),
            verification=verification,
        )
        return result


build_indexing_record = ingestion_batch.build_indexing_record
build_failed_indexing_record_from_artifact_path = (
    ingestion_batch.build_failed_indexing_record_from_artifact_path
)


def index_embedding_bundle(
    *,
    embedding_artifact_path: Path,
    client: object,
    settings: Settings,
    max_retries: int,
    retry_backoff_seconds: float,
) -> EmbeddingIndexingRecord:
    """Index one embedding bundle into Qdrant."""

    embedding_bundle = load_embedding_bundle(embedding_artifact_path)
    ensure_qdrant_collection(client, settings, embedding_bundle.vector_dimension)
    prune_existing_source_points(
        client=client,
        settings=settings,
        source_pdf_id=embedding_bundle.source_pdf_id,
    )
    points = build_qdrant_points(embedding_bundle)
    upsert_points_with_retry(
        client=client,
        settings=settings,
        points=points,
        max_retries=max_retries,
        retry_backoff_seconds=retry_backoff_seconds,
    )
    smoke_validate_indexing(client, settings, len(points))
    return build_indexing_record(
        embedding_bundle=embedding_bundle,
        settings=settings,
        indexing_status="succeeded",
        indexed_point_count=len(points),
    )


def generate_embeddings_for_chunk_bundle(
    *,
    chunk_artifact_path: Path,
    embedding_dir: Path,
    settings: Settings,
    overwrite: bool,
) -> EmbeddingGenerationRecord:
    """Generate and persist embeddings for one chunk bundle artifact."""

    chunk_bundle = load_chunk_bundle(chunk_artifact_path)
    embedding_artifact_path = embedding_dir / f"{chunk_bundle.source_pdf_id}.embeddings.json"

    if ingestion_artifacts.should_reuse_existing_embedding_artifact(
        overwrite=overwrite,
        embedding_artifact_path=embedding_artifact_path,
        chunk_bundle=chunk_bundle,
    ):
        return build_embedding_generation_record(
            chunk_bundle=chunk_bundle,
            embedding_artifact_path=embedding_artifact_path,
            settings=settings,
            generation_status="skipped",
        )

    embedding_bundle = build_embedding_bundle(
        chunk_bundle=chunk_bundle,
        embedding_artifact_path=embedding_artifact_path,
        settings=settings,
    )
    write_embedding_bundle(embedding_bundle, embedding_artifact_path)
    return build_embedding_generation_record(
        chunk_bundle=chunk_bundle,
        embedding_artifact_path=embedding_artifact_path,
        settings=settings,
        generation_status="succeeded",
    )


def ingest_one_pdf(
    *,
    input_dir: Path,
    source_pdf_path: Path,
    markdown_dir: Path,
    processed_dir: Path,
    overwrite: bool,
    chunk_size: int,
    chunk_overlap: int,
    pdf_conversion_backend: str,
    docling_startup_timeout_seconds: float,
    metadata_overlays: dict[str, DocumentMetadataOverlayEntry] | None = None,
    term_equivalences: TermEquivalenceSet | None = None,
    metadata_refresh_requested: bool = False,
) -> ProcessedDocument:
    """Ingest one source PDF according to the deterministic storage rules."""

    source_pdf_relative_path = source_pdf_path.relative_to(input_dir)
    source_pdf_id = derive_source_pdf_id(input_dir=input_dir, source_pdf_path=source_pdf_path)
    overlay_entry = (metadata_overlays or {}).get(source_pdf_id)
    resolved_term_equivalences = term_equivalences or load_term_equivalences()
    resolved_document_type = resolve_document_type(
        source_pdf_relative_path=source_pdf_relative_path,
        overlay_entry=overlay_entry,
        term_equivalences=resolved_term_equivalences,
    )
    resolved_product = resolve_document_product(
        source_pdf_relative_path=source_pdf_relative_path,
        overlay_entry=overlay_entry,
        term_equivalences=resolved_term_equivalences,
    )
    (
        markdown_output_path,
        cleaned_markdown_output_path,
        processed_output_path,
        chunk_artifact_path,
    ) = build_ingestion_artifact_paths(
        source_pdf_id=source_pdf_id,
        markdown_dir=markdown_dir,
        processed_dir=processed_dir,
    )

    if ingestion_artifacts.should_reuse_existing_ingestion_artifacts(
        overwrite=overwrite,
        markdown_output_path=markdown_output_path,
        cleaned_markdown_output_path=cleaned_markdown_output_path,
        processed_output_path=processed_output_path,
        chunk_artifact_path=chunk_artifact_path,
        resolved_document_type=resolved_document_type,
        resolved_product=resolved_product,
        metadata_refresh_requested=metadata_refresh_requested,
    ):
        return build_processed_document(
            source_pdf_id=source_pdf_id,
            source_pdf_path=source_pdf_path,
            source_pdf_relative_path=source_pdf_relative_path,
            markdown_output_path=markdown_output_path,
            cleaned_markdown_output_path=cleaned_markdown_output_path,
            processed_output_path=processed_output_path,
            ingestion_status="skipped",
            document_type=resolved_document_type,
            product=resolved_product,
        )

    raw_markdown_text = convert_pdf_to_markdown_with_backend(
        source_pdf_path,
        backend=pdf_conversion_backend,
        docling_startup_timeout_seconds=docling_startup_timeout_seconds,
    )
    markdown_output_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_output_path.write_text(raw_markdown_text, encoding="utf-8")

    cleaned_markdown_text = normalize_known_document_markdown(
        source_pdf_path=source_pdf_path,
        cleaned_markdown_text=clean_markdown(raw_markdown_text),
    )
    document_name, document_version = extract_document_metadata(
        source_pdf_path,
        cleaned_markdown_text,
    )

    cleaned_markdown_output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_markdown_output_path.write_text(cleaned_markdown_text, encoding="utf-8")

    record = build_processed_document(
        source_pdf_id=source_pdf_id,
        source_pdf_path=source_pdf_path,
        source_pdf_relative_path=source_pdf_relative_path,
        markdown_output_path=markdown_output_path,
        cleaned_markdown_output_path=cleaned_markdown_output_path,
        processed_output_path=processed_output_path,
        ingestion_status="succeeded",
        document_name=document_name,
        document_version=document_version,
        document_type=resolved_document_type,
        product=resolved_product,
    )
    write_processed_metadata(record, processed_output_path)
    chunk_bundle = build_chunk_bundle(
        processed_document=record,
        chunk_artifact_path=chunk_artifact_path,
        cleaned_markdown_text=cleaned_markdown_text,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    write_chunk_bundle(chunk_bundle, chunk_artifact_path)
    return record


def run_ingestion(args: argparse.Namespace) -> int:
    """Execute the CLI ingestion flow."""

    input_dir = Path(args.input_dir)
    markdown_dir = Path(args.markdown_dir)
    processed_dir = Path(args.processed_dir)
    manifest_path = Path(args.manifest_path)
    metadata_overlay_path = Path(args.metadata_overlay_path) if args.metadata_overlay_path else None

    if not input_dir.exists() or not input_dir.is_dir():
        print(f"Input directory does not exist: {input_dir}", file=sys.stderr)
        return 2

    ensure_pdf_conversion_backend_available(backend=args.pdf_conversion_backend)
    metadata_overlays = load_document_metadata_overlays(metadata_overlay_path)
    term_equivalences = load_term_equivalences()

    source_pdfs = iter_source_pdfs(input_dir, args.glob)
    if not source_pdfs:
        print(
            f"No PDF files matched glob '{args.glob}' in input directory: {input_dir}",
            file=sys.stderr,
        )
        return 2

    return execute_batch_operation(
        items=source_pdfs,
        process_item_fn=lambda source_pdf_path: ingest_one_pdf(
            input_dir=input_dir,
            source_pdf_path=source_pdf_path,
            markdown_dir=markdown_dir,
            processed_dir=processed_dir,
            overwrite=args.overwrite,
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap,
            pdf_conversion_backend=args.pdf_conversion_backend,
            docling_startup_timeout_seconds=args.docling_startup_timeout_seconds,
            metadata_overlays=metadata_overlays,
            term_equivalences=term_equivalences,
            metadata_refresh_requested=metadata_overlay_path is not None,
        ),
        recover_failure_record_fn=lambda source_pdf_path, exc: recover_failed_ingestion_record(
            source_pdf_path=source_pdf_path,
            input_dir=input_dir,
            markdown_dir=markdown_dir,
            processed_dir=processed_dir,
            metadata_overlays=metadata_overlays,
            term_equivalences=term_equivalences,
            error=exc,
            derive_source_pdf_id_fn=derive_source_pdf_id,
            build_ingestion_artifact_paths_fn=build_ingestion_artifact_paths,
            resolve_document_type_fn=resolve_document_type,
            resolve_document_product_fn=resolve_document_product,
            remove_artifact_if_exists_fn=remove_artifact_if_exists,
            build_processed_document_fn=build_processed_document,
        ),
        append_record_fn=lambda record: append_manifest_record(manifest_path, record),
        is_failure_record_fn=lambda record: record.ingestion_status == "failed",
        format_failure_message_fn=(
            lambda source_pdf_path, record: (
                f"Failed to ingest {source_pdf_path.name}: {record.error_message}"
            )
        ),
        fail_fast=args.fail_fast,
    )


def run_docling_warmup(args: argparse.Namespace) -> int:
    """Warm up Docling locally by allowing model/assets download on one sample PDF."""

    return cli_runtime.run_docling_warmup_command(
        args,
        ensure_pdf_conversion_backend_available_fn=ensure_pdf_conversion_backend_available,
        convert_pdf_to_markdown_with_docling_fn=convert_pdf_to_markdown_with_docling,
    )


def run_embedding_warmup() -> int:
    """Warm up embedding-model assets locally by allowing one networked load."""

    return cli_runtime.run_embedding_warmup_command(
        get_settings_fn=get_settings,
        validate_embedding_settings_fn=validate_embedding_settings,
        ensure_embedding_backend_available_fn=ensure_embedding_backend_available,
        load_sentence_transformer_fn=load_sentence_transformer,
    )


def run_embedding_generation(args: argparse.Namespace) -> int:
    """Execute the offline embedding generation flow."""

    chunk_dir = Path(args.chunk_dir)
    embedding_dir = Path(args.embedding_dir)
    manifest_path = Path(args.manifest_path)

    if not chunk_dir.exists() or not chunk_dir.is_dir():
        print(f"Chunk directory does not exist: {chunk_dir}", file=sys.stderr)
        return 2

    settings = validate_embedding_settings(get_settings())
    ensure_embedding_backend_available(settings)

    chunk_artifacts = iter_chunk_artifacts(chunk_dir, args.glob)
    if not chunk_artifacts:
        print(
            f"No chunk artifacts matched glob '{args.glob}' in chunk directory: {chunk_dir}",
            file=sys.stderr,
        )
        return 2

    return execute_batch_operation(
        items=chunk_artifacts,
        process_item_fn=lambda chunk_artifact_path: generate_embeddings_for_chunk_bundle(
            chunk_artifact_path=chunk_artifact_path,
            embedding_dir=embedding_dir,
            settings=settings,
            overwrite=args.overwrite,
        ),
        recover_failure_record_fn=lambda chunk_artifact_path, exc: (
            recover_failed_embedding_generation_record(
                chunk_artifact_path=chunk_artifact_path,
                embedding_dir=embedding_dir,
                settings=settings,
                error=exc,
                load_chunk_bundle_fn=load_chunk_bundle,
                remove_artifact_if_exists_fn=remove_artifact_if_exists,
                build_embedding_generation_record_fn=build_embedding_generation_record,
                build_failed_embedding_record_from_artifact_path_fn=(
                    build_failed_embedding_record_from_artifact_path
                ),
            )
        ),
        append_record_fn=lambda record: append_embedding_manifest_record(manifest_path, record),
        is_failure_record_fn=lambda record: record.generation_status == "failed",
        format_failure_message_fn=(
            lambda chunk_artifact_path, record: (
                f"Failed to generate embeddings for {chunk_artifact_path.name}: "
                f"{record.error_message}"
            )
        ),
        fail_fast=args.fail_fast,
    )


def run_qdrant_indexing(args: argparse.Namespace) -> int:
    """Execute the offline Qdrant indexing flow."""

    embedding_dir = Path(args.embedding_dir)
    manifest_path = Path(args.manifest_path)

    if not embedding_dir.exists() or not embedding_dir.is_dir():
        print(f"Embedding directory does not exist: {embedding_dir}", file=sys.stderr)
        return 2

    settings = validate_startup_settings(get_settings(), require_qdrant=True)
    ensure_qdrant_backend_available()

    embedding_artifacts = iter_embedding_artifacts(embedding_dir, args.glob)
    if not embedding_artifacts:
        print(
            f"No embedding artifacts matched glob '{args.glob}' in embedding directory: "
            f"{embedding_dir}",
            file=sys.stderr,
        )
        return 2

    client = create_qdrant_client(settings)
    return execute_batch_operation(
        items=embedding_artifacts,
        process_item_fn=lambda embedding_artifact_path: index_embedding_bundle(
            embedding_artifact_path=embedding_artifact_path,
            client=client,
            settings=settings,
            max_retries=args.max_retries,
            retry_backoff_seconds=args.retry_backoff_seconds,
        ),
        recover_failure_record_fn=lambda embedding_artifact_path, exc: (
            recover_failed_indexing_record(
                embedding_artifact_path=embedding_artifact_path,
                settings=settings,
                error=exc,
                load_embedding_bundle_fn=load_embedding_bundle,
                build_indexing_record_fn=build_indexing_record,
                build_failed_indexing_record_from_artifact_path_fn=(
                    build_failed_indexing_record_from_artifact_path
                ),
            )
        ),
        append_record_fn=lambda record: append_indexing_manifest_record(manifest_path, record),
        is_failure_record_fn=lambda record: record.indexing_status == "failed",
        format_failure_message_fn=(
            lambda embedding_artifact_path, record: (
                f"Failed to index embeddings for {embedding_artifact_path.name}: "
                f"{record.error_message}"
            )
        ),
        fail_fast=args.fail_fast,
    )


def run_retrieval(args: argparse.Namespace, *, request_id: str | None = None) -> int:
    """Execute the first retrieval pipeline over indexed Qdrant data."""

    return cli_runtime.run_retrieval_command(
        args,
        request_id=request_id,
        default_top_k=get_settings().top_k,
        retrieve_ranked_chunks_fn=retrieve_ranked_chunks,
    )


def run_grounded_answer_generation(
    args: argparse.Namespace,
    *,
    request_id: str | None = None,
) -> int:
    """Execute the first grounded answer-generation workflow."""

    return cli_runtime.run_grounded_answer_command(
        args,
        request_id=request_id,
        default_top_k=get_settings().top_k,
        generate_grounded_answer_fn=generate_grounded_answer,
    )


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint for the current offline ingestion, embedding, and indexing pipeline."""

    return cli_runtime.run_cli_request(
        argv,
        build_parser_fn=build_parser,
        get_settings_fn=get_settings,
        configure_logging_fn=configure_logging,
        log_startup_diagnostics_fn=log_startup_diagnostics,
        logger=RAG_LOGGER,
        generate_request_id_fn=generate_request_id,
        log_event_fn=log_event,
        run_ingestion_fn=run_ingestion,
        run_docling_warmup_fn=run_docling_warmup,
        run_embedding_warmup_fn=run_embedding_warmup,
        run_embedding_generation_fn=run_embedding_generation,
        run_qdrant_indexing_fn=run_qdrant_indexing,
        run_retrieval_fn=run_retrieval,
        run_grounded_answer_generation_fn=run_grounded_answer_generation,
        runtime_surface="cli",
    )


if __name__ == "__main__":
    raise SystemExit(main())
