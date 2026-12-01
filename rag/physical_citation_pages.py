"""Resolve verified physical page excerpts for legacy chunks without pagination."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from contracts import Citation, RetrievedChunk
from core.query_scope import ProformaReference, parse_proforma_reference

_MANIFEST_PATH = Path("ops/physical-citation-pages.json")
_PDF_ROOT = Path("data/raw")
_Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class _Preview(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    quote_sha256: _Sha256
    start: int = Field(ge=0)
    max_chars: int = Field(default=220, ge=220, le=320)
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


def resolve_physical_citation_passage(chunk: RetrievedChunk) -> tuple[int, str] | None:
    """Find a page and matching excerpt, leaving unverified chunks unpaginated."""
    if chunk.page is not None:
        return None
    excerpt = resolve_registered_excerpt(chunk)
    return (excerpt.page, excerpt.text) if excerpt is not None else None
