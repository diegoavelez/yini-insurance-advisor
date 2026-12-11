"""Resolve verified physical page excerpts for legacy chunks without pagination."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from contracts import Citation, RetrievedChunk
from core.query_scope import ProformaReference, parse_proforma_reference

SALUD_S1_SOURCE = "salud__salud-clasico__brochure-salud-clasico"
SALUD_S1_CHUNK_ID = f"{SALUD_S1_SOURCE}:v2:0010"
SALUD_S1_EXCERPT_ID = f"{SALUD_S1_CHUNK_ID}:p2-red-abierta"
SALUD_S1_PATH = "SALUD/SALUD CLASICO/brochure salud clasico.pdf"
SALUD_S1_PDF_SHA256 = "32f4de03dff0eb9904e7c0cb4f03ce9c207e90d4a311f6f2c176585eacad6f37"
SALUD_S1_ORIGINAL_SHA256 = "1a63347dcfbc449597b3f0745a19ba69a9078e6fff0096a69ff0cf38877cb641"
SALUD_S1_QUOTE_SHA256 = "b4c84e4c0cf347b518c33a09c4165c25032e2ca9d13bc6e52a4427a03d087a48"

SALUD_S2_SOURCE = "salud__salud-clasico__clausulado-plan-salud-clasico"
SALUD_S2_CHUNK_ID = f"{SALUD_S2_SOURCE}:v2:0025"
SALUD_S2_EXCERPT_ID = f"{SALUD_S2_CHUNK_ID}:p6-n1.8"
SALUD_S2_PATH = "SALUD/SALUD CLASICO/clausulado plan salud clasico.pdf"
SALUD_S2_PDF_SHA256 = "b051e4493c22e8277984e786230f161d67767c44709f71b1be6ae30f8173197c"
SALUD_S2_ORIGINAL_SHA256 = "d6aa789797581b8d8c9093be70a350b5486e2675182b50e2c3bcc108e803275c"
SALUD_S2_QUOTE_SHA256 = "ba282f0c75c1e4583418109e83a71a079d29237c2566c72fa0eccbc5d0565f5d"

_MANIFEST_PATH = Path("ops/physical-citation-pages.json")
_PDF_ROOT = Path("data/raw")
_Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class _Preview(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    quote_sha256: _Sha256
    start: int = Field(ge=0)
    max_chars: int = Field(default=220, ge=220, le=360)
    document_name: str | None = Field(default=None, min_length=1)
    section: str | None = Field(default=None, min_length=1)


class _Passage(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    chunk_id: str
    text_sha256: _Sha256
    page: int = Field(ge=1)
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    preview: _Preview | None = None


class _Document(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    source_pdf_id: str
    source_pdf_relative_path: str
    pdf_sha256: _Sha256
    passages: list[_Passage]


class _Manifest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    documents: list[_Document]


def _load_manifest() -> _Manifest | None:
    try:
        return _Manifest.model_validate_json(_MANIFEST_PATH.read_bytes())
    except (OSError, ValidationError):
        return None


def resolve_proforma_source(reference: ProformaReference) -> tuple[str, str] | None:
    """Resolve a single policy source from its registered display identity."""

    manifest = _load_manifest()
    if manifest is None:
        return None

    matches = []
    for document in manifest.documents:
        identities = set()
        for passage in document.passages:
            if passage.preview is None or passage.preview.document_name is None:
                continue
            title = passage.preview.document_name
            if title == "Clausulado RC Parqueaderos":
                # The legacy presentation omits the code printed on this policy.
                title = f"{title} (F-01-10-020)"
            registered = parse_proforma_reference(title)
            if registered is not None:
                identities.add((registered.codes, registered.variants))
        if len(identities) != 1:
            continue
        codes, variants = identities.pop()
        if (
            len(codes) == 1
            and reference.codes <= codes
            and reference.variants <= variants
        ):
            matches.append((document.source_pdf_id, document.source_pdf_relative_path))
    return matches[0] if len(matches) == 1 else None


def resolve_citation_presentation(citation: Citation) -> _Preview | None:
    """Find display metadata for an exact, registered citation quote."""

    if not (citation.chunk_id and citation.source_pdf_relative_path and citation.quote):
        return None
    if citation.page is None:
        return None
    manifest = _load_manifest()
    if manifest is None:
        return None
    passages = [
        passage
        for document in manifest.documents
        if document.source_pdf_relative_path == citation.source_pdf_relative_path
        for passage in document.passages
        if passage.chunk_id == citation.chunk_id
    ]
    if len(passages) != 1:
        return None
    passage = passages[0]
    preview = passage.preview
    if preview is None or passage.page != citation.page:
        return None
    if hashlib.sha256(citation.quote.encode()).hexdigest() != preview.quote_sha256:
        return None
    if not citation.quote[preview.start:].strip():
        return None
    return preview


@dataclass(frozen=True)
class RegisteredExcerpt:
    page: int
    text: str
    start: int
    document_name: str | None
    section: str | None


def resolve_registered_excerpt(chunk: RetrievedChunk) -> RegisteredExcerpt | None:
    """Read the verified quote and labels bound to the original fragment and PDF."""

    if not chunk.source_pdf_id or not chunk.source_pdf_relative_path:
        return None

    manifest = _load_manifest()
    if manifest is None:
        return None

    documents = [
        document
        for document in manifest.documents
        if document.source_pdf_id == chunk.source_pdf_id
        and document.source_pdf_relative_path == chunk.source_pdf_relative_path
    ]
    if len(documents) != 1:
        return None
    document = documents[0]
    passages = [passage for passage in document.passages if passage.chunk_id == chunk.chunk_id]
    if len(passages) != 1:
        return None
    passage = passages[0]
    if not 0 <= passage.start < passage.end <= len(chunk.text):
        return None
    excerpt = chunk.text[passage.start:passage.end].strip()
    if not excerpt or hashlib.sha256(chunk.text.encode()).hexdigest() != passage.text_sha256:
        return None

    relative_pdf = Path(document.source_pdf_relative_path)
    if relative_pdf.is_absolute() or ".." in relative_pdf.parts:
        return None
    try:
        pdf_root = _PDF_ROOT.resolve()
        pdf = (pdf_root / relative_pdf).resolve()
        if not pdf.is_relative_to(pdf_root) or not pdf.is_file():
            return None
        with pdf.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != document.pdf_sha256:
                return None
    except (OSError, RuntimeError, ValueError):
        return None
    preview = passage.preview
    if preview is not None and hashlib.sha256(excerpt.encode()).hexdigest() != preview.quote_sha256:
        return None
    return RegisteredExcerpt(
        page=passage.page,
        text=excerpt,
        start=passage.start,
        document_name=preview.document_name if preview else None,
        section=preview.section if preview else None,
    )


def resolve_salud_s1_indexed_excerpt(chunk: RetrievedChunk) -> RegisteredExcerpt | None:
    return _resolve_indexed_salud_excerpt(
        chunk, excerpt_id=SALUD_S1_EXCERPT_ID, source_id=SALUD_S1_SOURCE,
        relative_path=SALUD_S1_PATH, quote_sha=SALUD_S1_QUOTE_SHA256,
        chunk_id=SALUD_S1_CHUNK_ID, original_sha=SALUD_S1_ORIGINAL_SHA256,
        pdf_sha=SALUD_S1_PDF_SHA256, page=2, offsets=(43, 121),
    )


def resolve_salud_s2_indexed_excerpt(chunk: RetrievedChunk) -> RegisteredExcerpt | None:
    return _resolve_indexed_salud_excerpt(
        chunk, excerpt_id=SALUD_S2_EXCERPT_ID, source_id=SALUD_S2_SOURCE,
        relative_path=SALUD_S2_PATH, quote_sha=SALUD_S2_QUOTE_SHA256,
        chunk_id=SALUD_S2_CHUNK_ID, original_sha=SALUD_S2_ORIGINAL_SHA256,
        pdf_sha=SALUD_S2_PDF_SHA256, page=6, offsets=(89, 445),
        expected_section="Sección I · 1.8. Atención médica hospitalaria domiciliaria",
    )


def _resolve_indexed_salud_excerpt(
    chunk: RetrievedChunk, *, excerpt_id: str, source_id: str, relative_path: str,
    quote_sha: str, chunk_id: str, original_sha: str, pdf_sha: str, page: int,
    offsets: tuple[int, int], expected_section: str | None = None,
) -> RegisteredExcerpt | None:
    if (
        chunk.chunk_id != excerpt_id
        or chunk.source_pdf_id != source_id
        or chunk.source_pdf_relative_path != relative_path
        or hashlib.sha256(chunk.text.encode()).hexdigest() != quote_sha
    ):
        return None
    manifest = _load_manifest()
    if manifest is None:
        return None
    rows = [
        (document, passage)
        for document in manifest.documents
        if document.source_pdf_id == source_id
        and document.source_pdf_relative_path == relative_path
        for passage in document.passages if passage.chunk_id == chunk_id
    ]
    if len(rows) != 1:
        return None
    document, passage = rows[0]
    preview = passage.preview
    if (
        passage.page != page or (passage.start, passage.end) != offsets
        or passage.text_sha256 != original_sha
        or document.pdf_sha256 != pdf_sha
        or preview is None or preview.quote_sha256 != quote_sha
        or (expected_section is not None and preview.section != expected_section)
        or preview.start != 0 or not preview.document_name or not preview.section
    ):
        return None
    try:
        root = _PDF_ROOT.resolve()
        pdf = (root / relative_path).resolve(strict=True)
        if not pdf.is_relative_to(root) or not pdf.is_file():
            return None
        with pdf.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != document.pdf_sha256:
                return None
    except (OSError, RuntimeError, ValueError):
        return None
    return RegisteredExcerpt(page, chunk.text, 0, preview.document_name, preview.section)


def resolve_physical_citation_passage(chunk: RetrievedChunk) -> tuple[int, str] | None:
    """Find a page and matching excerpt, leaving unverified chunks unpaginated."""
    if chunk.page is not None:
        return None
    excerpt = resolve_registered_excerpt(chunk)
    return (excerpt.page, excerpt.text) if excerpt is not None else None
