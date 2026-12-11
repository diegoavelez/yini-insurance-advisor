"""Agrícola de Planta through the real local retrieval and grounding paths."""

import json
import re
from hashlib import sha256

import pytest

from app.ui import format_citations
from contracts import ChunkRecord, RetrievalQuery
from core.config import Settings
from core.query_scope import classify_query_scope
from rag import ingestion, local_retrieval_rules, physical_citation_pages
from rag.term_equivalences import normalize_equivalence_text

VALUE_QUESTION = (
    "Según el clausulado del Seguro Agrícola de Planta, "
    "¿cómo se calcula el valor asegurado por lote y dónde queda consignado?"
)
CLAIM_QUESTION = (
    "Según la ficha comercial del Seguro Agrícola de Planta, "
    "¿cuándo me contactan después de presentar la reclamación y cuándo responden "
    "una vez completa la documentación?"
)
VALUE = (
    'Ejemplo ficticio. Multiplica el importe de cada planta por el número '
    'de plantas del lote y anota el resultado en su certificado individual.'
)
CONTACT = (
    'Ejemplo ficticio. El equipo se comunica entre 5 y 7 días calendario '
    'tras presentar la reclamación.'
)
REPLY = (
    'Ejemplo ficticio. Con el expediente completo, el equipo envía una '
    'respuesta a los 7 días hábiles.'
)
CLAIM_ANSWER = (
    "Según la ficha comercial, te contactarán entre 5 y 7 días calendario después de presentar "
    "la reclamación. Recibirás una respuesta a los 7 días hábiles desde que la documentación "
    "requerida esté en orden."
)
PLANTA = "agricola-de-planta"


@pytest.fixture
def planta_sources(tmp_path, monkeypatch):
    records = []
    registry = {}

    def add(source, product, kind, index, page, section, excerpt):
        pdf = tmp_path / f"{source}.pdf"
        pdf.write_bytes(f"Identidad PDF sintética {source}".encode())
        text = f"Otro apartado.\n\n{excerpt}\n\nFin del apartado."
        chunk = ChunkRecord(
            chunk_id=f"{source}:v2:{index:04d}", chunk_index=index,
            source_pdf_id=source, source_pdf_relative_path=pdf.name,
            source_pdf_path=pdf.name, cleaned_markdown_output_path=f"{source}.md",
            document_name=source, section=section, product=product, document_type=kind, text=text,
        )
        records.append(chunk)
        entry = registry.setdefault(source, {
            "source_pdf_id": source, "source_pdf_relative_path": pdf.name,
            "pdf_sha256": sha256(pdf.read_bytes()).hexdigest(), "passages": [],
        })
        quote_start = text.index(excerpt)
        entry["passages"].append({
            "chunk_id": chunk.chunk_id, "text_sha256": sha256(text.encode()).hexdigest(),
            "page": page, "start": quote_start, "end": quote_start + len(excerpt),
            "preview": {
                "quote_sha256": sha256(excerpt.encode()).hexdigest(), "start": 0,
                "document_name": source, "section": section,
            },
        })

    add("clausulado-planta", PLANTA, "policy", 0, 6, "Sección III · numeral 3", VALUE)
    add("ficha-planta", PLANTA, "guide", 0, 5, "Paso 2", CONTACT)
    add("ficha-planta", PLANTA, "guide", 1, 5, "Paso 3", REPLY)
    add("clausulado-forestal", "agricola-forestal", "policy", 0, 4, "Sección I", VALUE)
    add("ficha-forestal", "agricola-forestal", "guide", 0, 4, "Paso 2", CONTACT)
    manifest = tmp_path / "registry.json"
    manifest.write_text(json.dumps({"documents": list(registry.values())}))
    rules = tmp_path / "synthetic-rules.json"
    rules.write_text(json.dumps({"planta": {
        "policy": [re.escape(normalize_equivalence_text(VALUE))],
        "guide": [re.escape(normalize_equivalence_text(quote)) for quote in (CONTACT, REPLY)],
    }}))
    monkeypatch.setattr(local_retrieval_rules, "_RULES_PATH", rules)
    monkeypatch.setattr(physical_citation_pages, "_PDF_ROOT", tmp_path)
    monkeypatch.setattr(physical_citation_pages, "_MANIFEST_PATH", manifest)
    monkeypatch.setattr(ingestion, "load_local_chunk_corpus", lambda: tuple(records))
    monkeypatch.setattr(ingestion, "ensure_groq_backend_available", lambda: None)
    monkeypatch.setattr(
        ingestion, "ensure_qdrant_backend_available",
        lambda: pytest.fail("La recuperación de Planta debe seguir la ruta local"),
    )
    return records


def ask(question, *, draft="Completación inerte.", top_k=5, **filters):
    prompts = []

    def complete(prompt, _settings):
        prompts.append(prompt)
        return draft

    result = ingestion.generate_grounded_answer(
        RetrievalQuery(query=question, filters=filters, top_k=top_k),
        settings=Settings(
            _env_file=None, groq_api_key="inert", qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid", app_env="test",
        ),
        completion_generator=complete,
    )
    return result.response, prompts


def test_planta_value_uses_only_the_verified_lot_rule(planta_sources):
    assert classify_query_scope(VALUE_QUESTION).scope == "supported"
    response, prompts = ask(VALUE_QUESTION)
    [citation] = response.citations
    assert (citation.source_pdf_relative_path, citation.page, citation.quote) == (
        "clausulado-planta.pdf", 6, VALUE,
    )
    [prompt] = prompts
    assert prompt.split("\n\nEvidence:\n")[1].endswith(f"Text: {VALUE}")
    assert prompt.count("Chunk ID:") == 1
    assert "página: 6" in format_citations(response.citations)


def test_planta_claim_needs_both_verified_milestones(planta_sources):
    response, prompts = ask(CLAIM_QUESTION)

    assert [(row.source_pdf_relative_path, row.page, row.quote) for row in response.citations] == [
        ("ficha-planta.pdf", 5, CONTACT), ("ficha-planta.pdf", 5, REPLY),
    ]
    assert response.suggested_answer == CLAIM_ANSWER
    assert not prompts
    assert format_citations(response.citations).count("página: 5") == 2


@pytest.mark.parametrize(
    "draft",
    [
        "Te pagarán la indemnización a los 7 días hábiles.",
        "Recibirás el importe asegurado a los 7 días hábiles desde que la documentación "
        "esté en orden.",
    ],
)
def test_planta_claim_never_uses_the_draft_to_state_the_claim_deadlines(
    planta_sources, monkeypatch, draft,
):
    monkeypatch.setattr(
        ingestion, "ensure_groq_backend_available",
        lambda: pytest.fail("Q2 no necesita comprobar la disponibilidad del completador"),
    )
    response, prompts = ask(CLAIM_QUESTION, draft=draft)

    assert response.suggested_answer == CLAIM_ANSWER
    assert not prompts
    assert [citation.quote for citation in response.citations] == [CONTACT, REPLY]


@pytest.mark.parametrize(
    "missing", ["paso-2", "paso-3", "ficha-pdf", "fuente-ambigua", "presupuesto"],
)
def test_planta_claim_abstains_when_full_verified_support_is_unavailable(
    planta_sources, tmp_path, missing,
):
    top_k = 5
    if missing in {"paso-2", "paso-3"}:
        expected = 0 if missing == "paso-2" else 1
        planta_sources[:] = [
            row for row in planta_sources
            if not (row.source_pdf_id == "ficha-planta" and row.chunk_index == expected)
        ]
    elif missing == "ficha-pdf":
        (tmp_path / "ficha-planta.pdf").write_bytes(b"Identidad distinta")
    elif missing == "fuente-ambigua":
        other = next(row for row in planta_sources if row.source_pdf_id == "ficha-planta")
        planta_sources.append(other.model_copy(update={
            "chunk_id": "ficha-planta-otra:v2:0000",
            "source_pdf_id": "ficha-planta-otra",
            "source_pdf_relative_path": "ficha-planta-otra.pdf",
        }))
    else:
        top_k = 1

    response, prompts = ask(CLAIM_QUESTION, top_k=top_k)
    assert not (response.citations or response.documentary_basis or prompts)


@pytest.mark.parametrize(
    "question",
    [
        CLAIM_QUESTION.replace("responden", "pagan"),
        CLAIM_QUESTION.replace("la ficha comercial", "el clausulado"),
        VALUE_QUESTION.replace("el clausulado", "la ficha comercial"),
        VALUE_QUESTION.replace("dónde queda consignado", "cuándo se paga el siniestro"),
        CLAIM_QUESTION.replace(
            "Agrícola de Planta,", "Agrícola de Planta y del Seguro Agrícola Forestal,",
        ),
    ],
)
def test_planta_refuses_incompatible_requests_before_retrieval(
    planta_sources, monkeypatch, question,
):
    monkeypatch.setattr(
        ingestion, "load_local_chunk_corpus",
        lambda: pytest.fail("Una consulta fuera de alcance no debe recuperar documentos"),
    )
    response, prompts = ask(question)
    assert classify_query_scope(question).scope == "unsupported"
    assert not (response.citations or response.documentary_basis or prompts)


@pytest.mark.parametrize("filters", [{"product": "agricola-forestal"}, {"document_type": "policy"}])
def test_planta_claim_cannot_use_incompatible_filters(planta_sources, filters):
    response, prompts = ask(CLAIM_QUESTION, **filters)
    assert not (response.citations or response.documentary_basis or prompts)


def test_planta_claim_accepts_a_bounded_paraphrase(planta_sources):
    question = CLAIM_QUESTION.replace("Según", "De acuerdo con").replace(
        "me contactan", "se comunican conmigo",
    ).replace("una vez completa la documentación", "cuando la documentación esté en orden")
    response, prompts = ask(question)
    assert not prompts
    assert response.suggested_answer == CLAIM_ANSWER
    assert [cite.quote for cite in response.citations] == [CONTACT, REPLY]
