"""Agrícola de Cosecha must ground both clauses in their own verified policy."""

import json
import re
from hashlib import sha256

import pytest

from app.ui import format_citations
from contracts import ChunkRecord, RetrievalQuery
from core.config import Settings
from rag import ingestion, local_retrieval_rules, physical_citation_pages
from rag.term_equivalences import normalize_equivalence_text

COVERAGE = (
    "Para que opere la cobertura por un evento climático contratado, "
    "¿cómo debe quedar la cosecha final frente a la asegurada?"
)
NOTICE = "¿En qué plazo debo avisar a SURA y desde qué momento se cuenta?"
NAMED_NOTICE = "Según el clausulado del Seguro Agrícola de Cosecha, " + NOTICE
COVERAGE_TEXT = (
    'Ejemplo ficticio. La cosecha final debe ser inferior a la cosecha asegurada.'
)
NOTICE_TEXT = (
    'Ejemplo ficticio. Avisa dentro de tres días desde los primeros síntomas de daño visibles.'
)


@pytest.fixture
def sources(tmp_path, monkeypatch):
    records = []
    registry = []

    def add(source_id, product, clauses):
        pdf = tmp_path / f"{source_id}.pdf"
        pdf.write_bytes(source_id.encode())
        passages = []
        for index, (page, section, quote) in enumerate(clauses):
            text = f"Contenido ajeno.\n\n{quote}\n\nOtro apartado."
            chunk = ChunkRecord(
                chunk_id=f"{source_id}:v2:{index:04d}", chunk_index=index,
                source_pdf_id=source_id, source_pdf_relative_path=pdf.name,
                source_pdf_path=pdf.name, cleaned_markdown_output_path=f"{source_id}.md",
                document_name=source_id, section=section, product=product,
                document_type="policy", text=text,
            )
            records.append(chunk)
            start = text.index(quote)
            passages.append({
                "chunk_id": chunk.chunk_id, "text_sha256": sha256(text.encode()).hexdigest(),
                "page": page, "start": start, "end": start + len(quote),
                "preview": {"quote_sha256": sha256(quote.encode()).hexdigest(), "start": 0,
                            "document_name": source_id, "section": section},
            })
        registry.append({"source_pdf_id": source_id, "source_pdf_relative_path": pdf.name,
                         "pdf_sha256": sha256(pdf.read_bytes()).hexdigest(), "passages": passages})

    add("cosecha", "agricola-de-cosecha", (
        (4, "Sección I", COVERAGE_TEXT), (8, "Numeral 10 · literal a", NOTICE_TEXT),
    ))
    add("planta", "agricola-de-planta", (
        (6, "Sección III", COVERAGE_TEXT), (10, "Aviso", NOTICE_TEXT),
    ))
    manifest = tmp_path / "registry.json"
    manifest.write_text(json.dumps({"documents": registry}))
    rules = tmp_path / "synthetic-rules.json"
    rules.write_text(json.dumps({"cosecha": {
        "coverage": re.escape(normalize_equivalence_text(COVERAGE_TEXT)),
        "notice": re.escape(normalize_equivalence_text(NOTICE_TEXT)),
    }}))
    monkeypatch.setattr(local_retrieval_rules, "_RULES_PATH", rules)
    monkeypatch.setattr(physical_citation_pages, "_PDF_ROOT", tmp_path)
    monkeypatch.setattr(physical_citation_pages, "_MANIFEST_PATH", manifest)
    monkeypatch.setattr(ingestion, "load_local_chunk_corpus", lambda: tuple(records))
    monkeypatch.setattr(ingestion, "ensure_groq_backend_available", lambda: None)
    monkeypatch.setattr(
        ingestion, "ensure_qdrant_backend_available",
        lambda: pytest.fail("La recuperación de Cosecha debe ser local"),
    )
    return records


def ask(question, **filters):
    prompts = []

    def completion(prompt, _settings):
        prompts.append(prompt)
        return "Completación inerte."

    result = ingestion.generate_grounded_answer(
        RetrievalQuery(query=question, filters=filters),
        settings=Settings(
            _env_file=None, groq_api_key="inert", qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid", app_env="test",
        ),
        completion_generator=completion,
    )
    return result.response, prompts


@pytest.mark.parametrize(
    ("question", "page", "quote", "isolated"),
    [(COVERAGE, 4, COVERAGE_TEXT, False), (NOTICE, 8, NOTICE_TEXT, True),
     (NAMED_NOTICE, 8, NOTICE_TEXT, False)],
)
def test_cosecha_projects_only_the_requested_registered_clause(
    sources, question, page, quote, isolated,
):
    if isolated:
        sources[:] = [row for row in sources if row.source_pdf_id == "cosecha"]
    response, prompts = ask(question)

    [citation] = response.citations
    assert (citation.source_pdf_relative_path, citation.page, citation.quote) == (
        "cosecha.pdf", page, quote,
    )
    assert f"página: {page}" in format_citations(response.citations)
    [prompt] = prompts
    assert prompt.count("Chunk ID:") == 1
    assert prompt.endswith(f"Text: {quote}")


def test_unnamed_notice_in_mixed_corpus_asks_for_policy(sources):
    response, prompts = ask(NOTICE)

    assert "¿A qué producto o póliza te refieres?" in response.suggested_answer
    assert not (response.citations or response.documentary_basis or prompts)


@pytest.mark.parametrize("missing", ["notice", "pdf", "conflicting_product"])
def test_cosecha_abstains_without_matching_verified_evidence(sources, tmp_path, missing):
    filters = {}
    if missing == "notice":
        sources[:] = [
            row for row in sources if row.source_pdf_id != "cosecha" or row.chunk_index != 1
        ]
    elif missing == "pdf":
        (tmp_path / "cosecha.pdf").write_bytes(b"Identidad distinta")
    else:
        filters["product"] = "agricola-de-planta"

    response, prompts = ask(NAMED_NOTICE, **filters)

    assert not (response.citations or response.documentary_basis or prompts)
