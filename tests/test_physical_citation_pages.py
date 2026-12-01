import hashlib
import json
from pathlib import Path

import pytest

from contracts import RetrievedChunk
from rag.grounded_answers import build_citations_from_chunks


def _fixture(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    source = Path("data/raw/examples/terms.pdf")
    source.parent.mkdir(parents=True)
    pdf_bytes = b"synthetic fixed PDF identity"
    source.write_bytes(pdf_bytes)
    chunk = RetrievedChunk(
        chunk_id="examples__terms:v2:0001",
        source_pdf_id="examples__terms",
        source_pdf_relative_path="examples/terms.pdf",
        document_name="Example terms",
        text="End of previous page.\n\nRenewal requires a form.",
        score=1,
    )
    manifest = {
        "documents": [{
            "source_pdf_id": chunk.source_pdf_id,
            "source_pdf_relative_path": chunk.source_pdf_relative_path,
            "pdf_sha256": hashlib.sha256(pdf_bytes).hexdigest(),
            "passages": [{
                "chunk_id": chunk.chunk_id,
                "text_sha256": hashlib.sha256(chunk.text.encode()).hexdigest(),
                "page": 3,
                "start": 23,
                "end": 47,
            }],
        }],
    }
    Path("ops").mkdir()
    return chunk, source, manifest


def _write_manifest(manifest):
    Path("ops/physical-citation-pages.json").write_text(json.dumps(manifest), encoding="utf-8")


def test_citation_uses_evidence_page_and_quotes_only_its_passage(tmp_path, monkeypatch):
    chunk, _, manifest = _fixture(tmp_path, monkeypatch)
    _write_manifest(manifest)

    [citation] = build_citations_from_chunks([chunk])

    assert (citation.page, citation.quote) == (3, "Renewal requires a form.")
    assert chunk.page is None


@pytest.mark.parametrize(
    "condition",
    (
        "missing manifest",
        "missing mapping",
        "stale text",
        "stale PDF",
        "missing PDF",
        "other PDF ID",
        "other relative path",
        "ambiguous passage",
        "ambiguous document",
        "invalid excerpt range",
    ),
)
def test_unverified_citation_preserves_its_excerpt_without_a_page(tmp_path, monkeypatch, condition):
    chunk, source, manifest = _fixture(tmp_path, monkeypatch)
    document = manifest["documents"][0]
    passage = document["passages"][0]
    match condition:
        case "missing mapping":
            document["passages"].clear()
        case "stale text":
            chunk.text += " Updated."
        case "stale PDF":
            source.write_bytes(b"different PDF bytes at the same path")
        case "missing PDF":
            source.unlink()
        case "other PDF ID":
            chunk.source_pdf_id = "examples__another-terms"
        case "other relative path":
            chunk.source_pdf_relative_path = "examples/another-terms.pdf"
        case "ambiguous passage":
            document["passages"].append({**passage, "page": 4})
        case "ambiguous document":
            manifest["documents"].append(document)
        case "invalid excerpt range":
            passage["end"] = len(chunk.text) + 1
    if condition != "missing manifest":
        _write_manifest(manifest)

    [citation] = build_citations_from_chunks([chunk])

    assert (citation.page, citation.quote) == (None, chunk.text)


def test_citation_keeps_the_existing_page_and_quote(tmp_path, monkeypatch):
    chunk, _, manifest = _fixture(tmp_path, monkeypatch)
    chunk.page = 2
    _write_manifest(manifest)

    [citation] = build_citations_from_chunks([chunk])

    assert (citation.page, citation.quote) == (2, chunk.text)
