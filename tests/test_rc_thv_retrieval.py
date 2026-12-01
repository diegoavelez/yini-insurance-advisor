"""Exercise RC routing and document identity without relying on fragment IDs."""

import pytest

from contracts import ChunkRecord, RetrievalQuery, RetrievedChunk
from core.query_scope import (
    classify_query_scope,
    explicit_rc_document_types,
    parse_turn_product_context,
    rc_document_type,
)
from rag import evidence_selection, ingestion
from rag.physical_citation_pages import RegisteredExcerpt


@pytest.mark.parametrize(
    ("question", "product", "document_type"),
    [
        (
            "En Responsabilidad Civil de Talleres, ¿cómo ampliar una prueba de ruta?",
            "rc-talleres",
            "guide",
        ),
        (
            "¿Aplica la cobertura de RC Hoteles si la actividad principal es el parqueadero?",
            "rc-hoteles",
            "policy",
        ),
        (
            "¿Qué lesión excluye el clausulado de RC Profesional Veterinarios?",
            "rc-veterinarios",
            "policy",
        ),
        (
            "¿Qué piden para suscribir la cobertura de un practicante de medicina veterinaria?",
            "rc-veterinarios",
            "guide",
        ),
        (
            "Según la proforma X-23-456-789 de Talleres, ¿qué cubre el vehículo sustituto?",
            "rc-talleres",
            "policy",
        ),
    ],
)
def test_rc_scope_uses_policy_identity_and_documentary_intent(question, product, document_type):
    assert classify_query_scope(question).scope == "supported"
    assert parse_turn_product_context(question).affirmed == {product}
    assert rc_document_type(question) == document_type


@pytest.mark.parametrize(
    "question",
    [
        "¿A qué hora cierra el taller RC Talleres?",
        "¿Dónde estudiar medicina veterinaria?",
        "¿Cuántos años dura la carrera según la proforma X-23-456-789 de Talleres?",
        "¿Cuánto cuesta la habitación de RC Hoteles?",
        "¿Cuál es el tiempo mínimo de espera para entrar a la piscina de RC Hoteles?",
        "¿Cuál es el tiempo mínimo de espera para entrar a un hotel de RC Hoteles?",
    ],
)
def test_rc_scope_requires_insurance_intent(question):
    assert classify_query_scope(question).scope == "unsupported"


def test_rc_context_distinguishes_competing_products_from_activity():
    context = parse_turn_product_context(
        "¿Qué diferencias hay entre RC Hoteles y RC Parqueaderos en cobertura?"
    )
    assert context.affirmed == {"rc-hoteles", "rc-parqueaderos"}
    context = parse_turn_product_context(
        "No me refiero a la póliza de RC Hoteles. ¿Qué cobertura tiene RC Talleres?"
    )
    assert context.affirmed == {"rc-talleres"}
    assert context.excluded == {"rc-hoteles"}


@pytest.mark.parametrize(
    ("owner", "product"),
    [
        ("Parqueaderos", "rc-parqueaderos"),
        ("los Parqueaderos", "rc-parqueaderos"),
        ("RC Hoteles", "rc-hoteles"),
        ("Renta Diaria", "renta-diaria"),
        ("Autos", "auto"),
        ("Auto", "auto"),
        ("el Auto", "auto"),
    ],
)
def test_proforma_owner_is_explicit_even_when_product_is_bare(owner, product):
    context = parse_turn_product_context(
        f"Según la proforma X-23-456-789 de {owner}, ¿qué cubre el vehículo sustituto?"
    )
    assert context.affirmed == {product}


def test_explicit_document_type_is_distinct_from_underwriting_intent():
    assert rc_document_type(
        "En el clausulado de RC Talleres, ¿cómo amplío una prueba de ruta?"
    ) == ("policy")
    assert rc_document_type("En los lineamientos de RC Hoteles, ¿qué cobertura se pide?") == (
        "guide"
    )
    assert rc_document_type(
        "Según los lineamientos y el clausulado de RC Hoteles, ¿qué cubre?"
    ) is (None)


def test_multiple_matching_documents_do_not_mix(monkeypatch):
    record = ChunkRecord(
        chunk_id="synthetic-1",
        chunk_index=0,
        chunk_schema_version="v2",
        document_name="Ficha A",
        source_pdf_id="a",
        source_pdf_relative_path="a.pdf",
        source_pdf_path="a.pdf",
        cleaned_markdown_output_path="a.md",
        product="rc-hoteles",
        document_type="policy",
        text="Cobertura de parqueadero",
    )
    other = record.model_copy(
        update={
            "chunk_id": "synthetic-2",
            "document_name": "Ficha B",
            "source_pdf_id": "b",
            "source_pdf_relative_path": "b.pdf",
        }
    )
    monkeypatch.setattr(ingestion, "load_local_chunk_corpus", lambda: (record, other))
    question = "¿Qué cobertura de parqueadero tiene RC Hoteles?"
    assert not ingestion.retrieve_ranked_chunks(RetrievalQuery(query=question)).chunks
    result = ingestion.retrieve_ranked_chunks(
        RetrievalQuery(
            query=question,
            filters={"document_name": "Ficha B"},
        )
    )
    assert {chunk.source_pdf_id for chunk in result.chunks} == {"b"}


def test_conflicting_explicit_product_does_not_enter_general_retrieval(monkeypatch):
    def fail(*args, **kwargs):
        pytest.fail("The conflicting RC request fell back to hybrid retrieval")

    monkeypatch.setattr(ingestion, "validate_startup_settings", fail)
    query = RetrievalQuery(
        query="¿Qué cobertura de parqueadero tiene RC Hoteles?",
        filters={"product": "rc-parqueaderos"},
    )
    assert not ingestion.retrieve_ranked_chunks(query).chunks


@pytest.mark.parametrize(
    ("question", "allowed"),
    [
        ("¿Se exige un tiempo mínimo de operación para asegurar un hotel con RC Hoteles?", True),
        ("¿Qué antigüedad pide RC Hoteles para que el hotel sea asegurable?", True),
        ("¿Cuál es la espera mínima para entrar a la piscina de RC Hoteles?", False),
        (
            "Para suscribir RC Hoteles se habla de un mínimo de operación. "
            "¿Cuál es la espera mínima para entrar a la piscina?",
            False,
        ),
    ],
)
def test_distinguishes_underwriting_from_guest_service(question, allowed):
    scope = classify_query_scope(question).scope
    assert (scope == "supported") is allowed
    if allowed:
        assert rc_document_type(question) == "guide"


@pytest.mark.parametrize(
    ("question", "types"),
    [
        ("Según la guía de la proforma, ¿qué cubre el vehículo sustituto?", {"guide"}),
        ("Consulta el manual. ¿Qué cubre esa proforma?", {"guide"}),
        ("Leí la guía. Según el clausulado, ¿qué cubre?", {"policy"}),
        ("¿Quién guía al conductor del vehículo sustituto?", set()),
    ],
)
def test_explicit_document_type_comes_from_the_request(question, types):
    assert explicit_rc_document_types(question) == types


@pytest.mark.parametrize(
    ("question", "relevant"),
    [
        (
            "El parqueadero es la actividad principal. "
            "¿Qué cubre el amparo de responsabilidad civil cruzada?",
            False,
        ),
        (
            "El parqueadero es la actividad principal, "
            "qué cubre el amparo de responsabilidad civil cruzada?",
            False,
        ),
        (
            "¿Aplica la cobertura de parqueadero si es la actividad principal "
            "y qué cubre el amparo de responsabilidad civil cruzada?",
            False,
        ),
        (
            "¿Aplica la cobertura de parqueadero o la de responsabilidad civil cruzada "
            "si parqueadero es la actividad principal?",
            False,
        ),
        (
            "¿Qué ampara la responsabilidad civil cruzada en el parqueadero "
            "como actividad principal?",
            False,
        ),
        ("El parqueadero es la actividad principal. ¿Aplica esa cobertura?", True),
        ("¿Si la actividad principal es un parqueadero, aplica la cobertura?", True),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y el amparo de responsabilidad civil cruzada?",
            False,
        ),
        (
            "¿Aplica el amparo de parqueadero cuando es la actividad principal, "
            "o también la cobertura de hurto?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y el hotel está asegurado?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando se cumplen estas dos condiciones: "
            "el parqueadero es la actividad principal, y el amparo de RC cruzada está vigente?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y la cobertura de hurto sigue vigente?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y si el amparo de RC cruzada está vigente?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y está vigente el amparo de RC cruzada?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y qué cubre el amparo de RC cruzada?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal "
            "y el amparo de RC cruzada está vigente a la fecha del siniestro?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal "
            "y el amparo de RC cruzada?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando concurren estas dos condiciones: "
            "el parqueadero es la actividad principal y el amparo de RC cruzada venció "
            "el mes pasado?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal "
            "y el amparo de RC cruzada caducó en mayo?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y el amparo de RC cruzada que venció el mes pasado?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y el amparo de RC cruzada que está vigente?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y venció el amparo de RC cruzada?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal "
            "y el amparo de RC cruzada venció o no?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y el amparo de RC cruzada mientras duró la póliza anterior?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal, "
            "y la cobertura de hurto después de que caducó la póliza anterior?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal "
            "y el amparo de RC cruzada desde que se renovó la póliza?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal "
            "y el amparo de RC cruzada venció mientras duró la póliza anterior?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal "
            "y el amparo de RC cruzada estaba vigente hasta que cambió la póliza?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el amparo "
            "de RC cruzada está vigente mientras opera el hotel y si el amparo de hurto "
            "cubre el equipaje?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el amparo "
            "de RC cruzada venció mientras duró la póliza anterior y la cobertura de hurto?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el amparo "
            "de RC cruzada según la carátula caducó en mayo?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el amparo "
            "de RC cruzada, según el certificado, está vigente?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el amparo "
            "de RC cruzada según la carátula?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el "
            "amparo de RC cruzada caducó mientras se revisaban conjuntamente la póliza "
            "y el amparo de hurto?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el "
            "amparo de RC cruzada venció mientras cotejaban en conjunto el clausulado "
            "y la cobertura de hurto de equipaje?",
            True,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el "
            "amparo de RC cruzada caducó mientras se revisaba la póliza y el amparo de hurto?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el "
            "amparo de RC cruzada caducó mientras se revisaban conjuntamente la póliza, "
            "y el amparo de hurto?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero cuando es la actividad principal y el "
            "amparo de RC cruzada caducó mientras se revisaban conjuntamente la póliza "
            "y si el amparo de hurto cubre el equipaje?",
            False,
        ),
        ("¿Cubre RC Hoteles el parqueadero cuando es la actividad principal?", True),
        (
            "¿Cubre RC Hoteles el parqueadero y la responsabilidad civil cruzada "
            "cuando la actividad principal es el parqueadero?",
            False,
        ),
        (
            "¿Cubre RC Hoteles el parqueadero y hurto de equipaje "
            "cuando el parqueadero es la actividad principal?",
            False,
        ),
        (
            "¿Cubre RC Hoteles la responsabilidad civil cruzada cuando "
            "el parqueadero es la actividad principal?",
            False,
        ),
    ],
)
def test_parking_context_cannot_substitute_for_the_requested_amparo(
    monkeypatch,
    question,
    relevant,
):
    chunk = RetrievedChunk(
        chunk_id="fixture",
        text="Esta cobertura no aplica cuando su actividad principal es parqueaderos.",
        document_name="Clausulado",
        product="rc-hoteles",
        document_type="policy",
        score=1,
    )
    monkeypatch.setattr(
        evidence_selection,
        "resolve_registered_excerpt",
        lambda _: RegisteredExcerpt(5, chunk.text, 0, "Clausulado", "Apartado 8"),
    )
    prompt, citations = evidence_selection.select_rc_amparo_evidence([chunk], query=question)
    assert bool(prompt) is bool(citations) is relevant


@pytest.mark.parametrize(
    ("inquiry", "followup", "include_timing", "expected_count"),
    [
        ("En qué condiciones se permite alquilar un vehículo sustituto", "", False, 1),
        ("Bajo qué condiciones se puede arrendar un vehículo de reemplazo", "", False, 1),
        ("En qué condiciones se permite remolcar un vehículo sustituto", "", True, 0),
        (
            "Qué condiciones debe cumplir el alquiler de un vehículo sustituto",
            " y cuándo comienza la cobertura",
            True,
            2,
        ),
        (
            "Qué condiciones y límites debe cumplir el alquiler de un vehículo sustituto",
            "",
            True,
            2,
        ),
        (
            "Qué condiciones debe cumplir el alquiler de un vehículo sustituto",
            " y cuándo empieza esa cobertura",
            True,
            2,
        ),
        (
            "Qué condiciones debe cumplir el alquiler de un vehículo sustituto",
            " y cuándo comienza la cobertura",
            False,
            0,
        ),
        (
            "Qué condiciones debe cumplir el alquiler de un vehículo sustituto",
            " y cuándo comienza la cobertura de grúa",
            True,
            0,
        ),
        (
            "Qué condiciones debe cumplir el alquiler de un vehículo sustituto",
            " y qué cubre el remolque por avería",
            True,
            0,
        ),
        (
            "Qué cubre el remolque por avería del vehículo sustituto",
            " y cuándo comienza esa cobertura",
            True,
            0,
        ),
        (
            "Qué ampara la grúa del carro de reemplazo",
            " y cuándo se inicia dicha cobertura",
            True,
            0,
        ),
    ],
)
def test_replacement_start_stays_bound_to_its_amparo(
    monkeypatch,
    inquiry,
    followup,
    include_timing,
    expected_count,
):
    conditions = RetrievedChunk(
        chunk_id="condition",
        text="Los gastos de contratar un vehículo sustituto.",
        document_name="Clausulado",
        product="rc-talleres",
        document_type="policy",
        score=1,
    )
    timing = conditions.model_copy(
        update={
            "chunk_id": "start",
            "text": "Para las extensiones 2 y 3 la cobertura se inicia el día cuarto.",
        }
    )
    monkeypatch.setattr(
        evidence_selection,
        "resolve_registered_excerpt",
        lambda chunk: RegisteredExcerpt(3, chunk.text, 0, "Clausulado", "Cobertura, numeral 3"),
    )
    question = f"¿{inquiry}{followup}?"
    chunks = [conditions, timing] if include_timing else [conditions]
    prompt, citations = evidence_selection.select_rc_amparo_evidence(chunks, query=question)
    assert len(prompt) == len(citations) == expected_count
