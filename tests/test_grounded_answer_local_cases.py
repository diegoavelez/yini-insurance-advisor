"""Synthetic regression cases for local answer selection and grounding."""

from __future__ import annotations

from hashlib import sha256

import pytest

from contracts import DocumentRetrievalResult, RetrievalQuery, RetrievedChunk
from core.config import Settings
from rag.ingestion import generate_grounded_answer
from test_grounded_answer_generation import make_retrieval_result


@pytest.mark.parametrize(
    ("question", "product_filter", "retrieved_products", "expected_product"),
    (
        (
            "Si un tercero alquila un vehículo sustituto, ¿qué características debe tener, "
            "dónde debe alquilarlo y qué límite contempla la póliza?",
            "rc-parqueaderos",
            ("rc-parqueaderos", "auto"),
            "rc-parqueaderos",
        ),
        (
            "¿Qué paga la póliza si un tercero renta un carro de reemplazo?",
            "Autos",
            ("auto", "rc-parqueaderos"),
            "auto",
        ),
        (
            "¿Es obligatorio inspeccionar el predio antes de asegurar un parqueadero?",
            None,
            ("rc-parqueaderos", "bovino-y-bufalino"),
            "rc-parqueaderos",
        ),
        (
            "¿Qué cubre la póliza de mi seguro de autos si necesito un vehículo sustituto?",
            None,
            ("auto",),
            "auto",
        ),
        (
            "¿Puedo asegurar mi hato bovino?",
            None,
            ("bovino-y-bufalino",),
            "bovino-y-bufalino",
        ),
    ),
)
def test_generate_grounded_answer_scopes_evidence_for_parking_questions(
    monkeypatch: pytest.MonkeyPatch,
    question: str,
    product_filter: str | None,
    retrieved_products: tuple[str, ...],
    expected_product: str,
) -> None:
    monkeypatch.setattr("rag.ingestion.groq_backend_is_available", lambda: True)
    fixture_chunks = make_retrieval_result().chunks
    chunks = [
        chunk.model_copy(
            update={
                "chunk_id": f"{product}:v2:{index:04d}",
                "product": product,
                "text": (
                    f"Cláusula {index} para {product}: El tercero alquila un vehículo sustituto."
                ),
            },
        )
        for product in retrieved_products
        for index, chunk in enumerate(fixture_chunks)
    ]
    prompts: list[str] = []

    def complete(prompt: str, settings: Settings) -> str:
        prompts.append(prompt)
        return "Completación inerte."

    result = generate_grounded_answer(
        RetrievalQuery(query=question, filters={"product": product_filter}),
        settings=Settings(
            _env_file=None,
            groq_api_key="inert",
            qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid",
        ),
        retrieval_result=DocumentRetrievalResult(chunks=chunks),
        completion_generator=complete,
    )

    (prompt,) = prompts
    selected_chunks = [chunk for chunk in chunks if f"Chunk ID: {chunk.chunk_id}\n" in prompt]
    assert [chunk.product for chunk in selected_chunks] == [expected_product, expected_product]
    assert [citation.chunk_id for citation in result.response.citations] == [
        chunk.chunk_id for chunk in selected_chunks
    ]
    for chunk in chunks:
        assert (chunk.text in prompt) == (chunk in selected_chunks)


@pytest.mark.parametrize(
    "question",
    (
        "Si un tercero alquila un vehículo sustituto, ¿qué características debe tener, "
        "dónde debe alquilarlo y qué límite contempla la póliza?",
        "¿Qué paga la póliza si un tercero renta un carro de reemplazo?",
        "Los autos del predio están estacionados. "
        "¿Qué paga la póliza si un tercero renta un carro de reemplazo?",
        "No me refiero a la póliza de Autos. "
        "¿Qué paga la póliza si un tercero renta un carro de reemplazo?",
        "Se dañaron varios autos estacionados. "
        "¿Qué paga la póliza si un tercero renta un carro de reemplazo?",
        "La póliza de mi cliente menciona los autos del predio. "
        "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
        "No me refiero a la póliza de Autos de mi cliente. "
        "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
        "La póliza de Autos no es la de este caso. "
        "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
        "El seguro de Autos de mi cliente no corresponde a este caso. "
        "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
        "No sé si la póliza de Autos es la de este caso. "
        "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
        "No sé si es la póliza de Autos. Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
        "¿La póliza de Autos es la de este caso? "
        "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
    ),
)
def test_third_party_replacement_asks_for_product_before_retrieval(
    monkeypatch: pytest.MonkeyPatch, question: str
) -> None:
    def unexpected_call(*args, **kwargs):
        pytest.fail("The clarification must run before retrieval or completion.")

    monkeypatch.setattr("rag.ingestion.groq_backend_is_available", lambda: True)
    monkeypatch.setattr("rag.ingestion.retrieve_ranked_chunks", unexpected_call)
    result = generate_grounded_answer(
        RetrievalQuery(query=question),
        settings=Settings(
            _env_file=None,
            groq_api_key="inert",
            qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid",
        ),
        completion_generator=unexpected_call,
    )
    assert "¿A qué producto o póliza te refieres?" in result.response.suggested_answer
    assert not result.response.citations and not result.response.documentary_basis


@pytest.mark.parametrize(
    ("question", "selection"),
    (
        (
            "¿Qué paga la póliza de Autos si un tercero renta un carro de reemplazo?",
            "rc-parqueaderos",
        ),
        (
            "En la póliza de Autos de mi cliente, si un tercero alquila un vehículo "
            "sustituto, ¿qué cubre?",
            "rc-parqueaderos",
        ),
        (
            "La póliza de Autos no es la de este caso. "
            "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
            "auto",
        ),
        (
            "La póliza de Autos no cubre ese gasto. "
            "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
            "rc-parqueaderos",
        ),
        (
            "Para RC Parqueaderos, ¿es obligatorio inspeccionar el predio antes de asegurar "
            "un parqueadero?",
            "auto",
        ),
        (
            "¿Es obligatorio inspeccionar el predio antes de asegurar un parqueadero, "
            "según la póliza de RC Parqueaderos?",
            "auto",
        ),
    ),
)
def test_product_conflict_requests_clarification_before_evidence(
    monkeypatch: pytest.MonkeyPatch, question: str, selection: str,
) -> None:
    def unexpected(*args, **kwargs):
        pytest.fail("A product conflict must be resolved before retrieval or completion.")

    monkeypatch.setattr("rag.ingestion.groq_backend_is_available", lambda: True)
    monkeypatch.setattr("rag.ingestion.retrieve_ranked_chunks", unexpected)
    result = generate_grounded_answer(
        RetrievalQuery(query=question, filters={"product": selection}),
        settings=Settings(
            _env_file=None, groq_api_key="inert", qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid",
        ),
        completion_generator=unexpected,
    )
    assert "¿A qué producto o póliza te refieres?" in result.response.suggested_answer
    assert any(
        reason in result.response.suggested_answer for reason in ("no coinciden", "descarta")
    )
    assert not result.response.citations and not result.response.documentary_basis


@pytest.mark.parametrize(
    ("question", "selection", "expected_product"),
    (
        (
            "RC Parqueaderos: ¿qué paga la póliza si un tercero renta un carro de reemplazo?",
            None,
            "rc-parqueaderos",
        ),
        (
            "RC Parqueaderos: ¿qué paga la póliza si un tercero renta un carro de reemplazo?",
            "RC Parqueaderos",
            "rc-parqueaderos",
        ),
        (
            "En la póliza de Autos de mi cliente, si un tercero alquila un vehículo "
            "sustituto, ¿qué cubre?",
            None,
            "auto",
        ),
        (
            "Según el seguro de Autos contratado por mi cliente, "
            "¿qué paga la póliza si un tercero renta un carro de reemplazo?",
            None,
            "auto",
        ),
        (
            "La póliza de RC Parqueaderos vigente cambió. "
            "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
            None,
            "rc-parqueaderos",
        ),
        (
            "La póliza de Autos no es la de este caso. "
            "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
            "rc-parqueaderos",
            "rc-parqueaderos",
        ),
        (
            "El seguro de Autos quedó descartado. "
            "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
            "rc-parqueaderos",
            "rc-parqueaderos",
        ),
        (
            "La póliza de Autos no es la de este caso. "
            "La póliza de RC Parqueaderos es la correcta. "
            "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
            None,
            "rc-parqueaderos",
        ),
        (
            "La póliza de Autos no cubre ese gasto. "
            "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
            None,
            "auto",
        ),
        (
            "No sé si la póliza de Autos cubre ese gasto. "
            "Si un tercero alquila un vehículo sustituto, ¿qué cubre?",
            None,
            "auto",
        ),
    ),
)
def test_replacement_uses_product_named_in_question(
    monkeypatch: pytest.MonkeyPatch, question: str, selection: str | None, expected_product: str,
) -> None:
    monkeypatch.setattr("rag.ingestion.groq_backend_is_available", lambda: True)
    observed = []

    def retrieve(request, **kwargs):
        observed.append(request.filters.product)
        return DocumentRetrievalResult()

    monkeypatch.setattr("rag.ingestion.retrieve_ranked_chunks", retrieve)
    result = generate_grounded_answer(
        RetrievalQuery(
            query=question,
            filters={"product": selection},
        ),
        settings=Settings(
            _env_file=None, groq_api_key="inert", qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid",
        ),
    )
    assert observed == [expected_product]
    assert not result.response.citations


def test_third_party_replacement_abstains_with_only_lateral_autos_evidence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("rag.ingestion.groq_backend_is_available", lambda: True)
    chunks = make_retrieval_result().chunks
    chunks[0] = chunks[0].model_copy(update={
        "product": "auto",
        "text": "El asegurado puede recibir un vehículo de reemplazo durante la reparación.",
    })
    chunks[1] = chunks[1].model_copy(update={
        "product": "rc-parqueaderos",
        "text": "El tercero alquila un vehículo sustituto en una empresa autorizada.",
    })

    def unexpected_completion(*args, **kwargs):
        pytest.fail("Lateral or cross-product evidence cannot support this answer.")

    result = generate_grounded_answer(
        RetrievalQuery(
            query="¿Qué paga la póliza si un tercero renta un carro de reemplazo?",
            filters={"product": "Autos"},
        ),
        settings=Settings(
            _env_file=None,
            groq_api_key="inert",
            qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid",
        ),
        retrieval_result=DocumentRetrievalResult(chunks=chunks),
        completion_generator=unexpected_completion,
    )
    assert "evidencia suficiente" in result.response.suggested_answer
    assert not result.response.citations and not result.response.documentary_basis


@pytest.mark.parametrize(
    ("situation", "answer", "needs_follow_up"),
    [
        (
            "No sé si se prestaría durante una competencia cronometrada. "
            "¿Puedo confirmar que aplica?",
            "La solicitud fue previa (A02). A03 excluye el servicio durante una competencia "
            "cronometrada, así que no se puede confirmar la cobertura. "
            "¿Se prestaría el servicio durante una competencia cronometrada?",
            True,
        ),
        (
            "Se prestaría durante una competencia cronometrada. ¿Puedo confirmar que aplica?",
            "La solicitud fue previa (A02), pero el servicio "
            "está excluido por la competencia (A03).",
            False,
        ),
        (
            "¿Cuál es el monto máximo de reembolso?",
            "Estos pasajes no fijan un monto máximo de reembolso.",
            False,
        ),
    ],
    ids=["missing-decisive-fact", "decisive-fact-already-given", "missing-document-term"],
)
def test_grounded_completion_instruction_limits_follow_up_to_missing_case_facts(
    monkeypatch: pytest.MonkeyPatch,
    situation: str,
    answer: str,
    needs_follow_up: bool,
) -> None:
    passages = DocumentRetrievalResult(
        chunks=[
            RetrievedChunk(
                chunk_id="A02",
                text=(
                    "El remolque por avería exige solicitar el servicio antes de mover el vehículo."
                ),
                document_name="FICTICIO — Póliza Bruma v1",
                score=1.0,
            ),
            RetrievedChunk(
                chunk_id="A03",
                text=(
                    "El remolque por avería se excluye durante una competencia cronometrada, "
                    "aunque se haya solicitado antes de mover el vehículo."
                ),
                document_name="FICTICIO — Póliza Bruma v1",
                score=1.0,
            ),
        ],
    )
    prompts: list[str] = []

    def complete(prompt: str, _settings: Settings) -> str:
        prompts.append(prompt)
        # The double models the instruction boundary. It does not evaluate model behavior.
        if needs_follow_up and "ask one focused follow-up question" not in prompt:
            return "No puedes confirmar que la cobertura aplique en ese caso."
        return answer

    def unexpected_backend(*_args, **_kwargs) -> None:
        pytest.fail("The regression uses frozen passages and inert completion only")

    monkeypatch.setattr(
        "rag.ingestion.validate_startup_settings",
        lambda settings, **_flags: settings,
    )
    monkeypatch.setattr("rag.ingestion.ensure_groq_backend_available", lambda: None)
    monkeypatch.setattr("rag.ingestion.retrieve_ranked_chunks", unexpected_backend)
    monkeypatch.setattr("rag.ingestion.generate_grounded_completion", unexpected_backend)
    result = generate_grounded_answer(
        RetrievalQuery(
            query=(
                "Con Bruma v1, pedí el remolque por avería antes de mover el vehículo. " + situation
            )
        ),
        settings=Settings(_env_file=None),
        retrieval_result=passages,
        completion_generator=complete,
    )

    assert len(prompts) == 1
    if needs_follow_up:
        assert "¿Se prestaría el servicio durante una competencia cronometrada?" in (
            result.response.suggested_answer
        )
    else:
        assert "?" not in result.response.suggested_answer
    instruction, _, _ = prompts[0].partition("\n\nQuestion: ")
    assert "a missing fact about the situation determines how a cited rule applies" in instruction
    assert "explain why it matters, cite the rule, and ask one focused follow-up question" in (
        instruction
    )
    assert (
        "Do not ask for facts already given or for terms absent from the evidence." in instruction
    )
    assert result.response.suggested_answer == answer
    assert [citation.chunk_id for citation in result.response.citations] == ["A02", "A03"]


@pytest.mark.parametrize(
    "query",
    [
        "En Lumen v1 han transcurrido exactamente cinco días completos desde la "
        "activación. ¿Sigue excluida la reposición del cristal lateral por el período de espera?",
        "En Lumen v1 han transcurrido cuatro días, veintitrés horas y cincuenta y nueve "
        "minutos desde la activación. ¿Sigue excluida la reposición del cristal lateral "
        "por el período de espera?",
    ],
    ids=["Q03-at-threshold", "Q04-below-threshold"],
)
def test_generate_grounded_answer_reaches_completion_for_glass_waiting_period(
    monkeypatch: pytest.MonkeyPatch,
    query: str,
) -> None:
    document = {
        "source_pdf_relative_path": "sintetico/lumen-v1.pdf",
        "document_name": "FICTICIO — Póliza Lumen v1",
        "document_type": "policy",
        "document_version": "v1",
        "product": "movilidad",
        "score": 1.0,
    }
    threshold = (
        "La reposición de cristal lateral exige una espera de cinco días completos "
        "desde la activación de la póliza."
    )
    coverage = (
        "La cobertura de cristal lateral comienza una vez transcurridos cinco días "
        "completos. Durante la espera, la reposición queda excluida."
    )
    retrieval_result = DocumentRetrievalResult(
        chunks=[
            RetrievedChunk(
                chunk_id="C01",
                clause_id="2.1",
                page=5,
                section="Cristal lateral",
                text=threshold,
                **document,
            ),
            RetrievedChunk(
                chunk_id="C02",
                clause_id="2.2",
                page=6,
                section="Inicio de cobertura",
                text=coverage,
                **document,
            ),
        ],
    )
    prompts: list[str] = []

    def complete(prompt: str, _settings: Settings) -> str:
        prompts.append(prompt)
        return "Borrador sintético del completador inerte."

    def unexpected_backend(*_args, **_kwargs) -> None:
        pytest.fail("The scope regression must only use frozen passages and inert completion")

    monkeypatch.setattr(
        "rag.ingestion.validate_startup_settings",
        lambda settings, **_flags: settings,
    )
    monkeypatch.setattr("rag.ingestion.ensure_groq_backend_available", lambda: None)
    monkeypatch.setattr("rag.ingestion.retrieve_ranked_chunks", unexpected_backend)
    monkeypatch.setattr("rag.ingestion.generate_grounded_completion", unexpected_backend)

    result = generate_grounded_answer(
        RetrievalQuery(query=query, top_k=3),
        settings=Settings(_env_file=None),
        retrieval_result=retrieval_result,
        completion_generator=complete,
    )

    assert len(prompts) == 1, result.response.limitations
    prompt = prompts[0]
    assert query in prompt
    assert prompt.index(threshold) < prompt.index(coverage)
    assert [citation.chunk_id for citation in result.response.citations] == ["C01", "C02"]


@pytest.mark.parametrize("substitute_reference", [False, True], ids=["Q06", "simulator"])
def test_generate_grounded_answer_checks_reference_for_towing_conditions(
    monkeypatch: pytest.MonkeyPatch,
    substitute_reference: bool,
) -> None:
    query = (
        "Para Bruma v2, ¿cuál es el límite de distancia por incidente de remolque "
        "por avería y cuándo debo solicitarlo?"
    )
    if substitute_reference:
        query = query.replace("Bruma v2", "Simulador Rescate v2")
    version_two = {
        "document_name": "FICTICIO — Póliza Bruma v2",
        "document_type": "policy",
        "document_version": "v2",
        "product": "movilidad",
        "score": 1.0,
        "source_pdf_relative_path": "sintetico/bruma-v2.pdf",
    }
    version_one = {
        **version_two,
        "document_name": "FICTICIO — Póliza Bruma v1",
        "document_version": "v1",
        "source_pdf_relative_path": "sintetico/bruma-v1.pdf",
    }
    retrieval_result = DocumentRetrievalResult(
        chunks=[
            RetrievedChunk(
                chunk_id="B01",
                clause_id="1.1",
                page=2,
                section="Remolque por avería",
                text=(
                    "En la póliza ficticia Bruma v2, el remolque por avería cubre "
                    "hasta 35 unidades de distancia por incidente."
                ),
                **version_two,
            ),
            RetrievedChunk(
                chunk_id="B02",
                clause_id="1.2",
                page=3,
                section="Condición de remolque",
                text=(
                    "El remolque por avería exige solicitar el servicio antes de mover el vehículo."
                ),
                **version_two,
            ),
            RetrievedChunk(
                chunk_id="A01",
                clause_id="1.1",
                page=2,
                section="Remolque por avería",
                text=(
                    "En la póliza ficticia Bruma v1, el remolque por avería cubre "
                    "hasta 20 unidades de distancia por incidente."
                ),
                **version_one,
            ),
        ],
    )
    prompts: list[str] = []
    literal = (
        "Según la póliza **Bruma v2**:\n\n"
        "- **Límite de distancia:** el remolque por avería cubre hasta "
        "**35 unidades de distancia por incidente**【B01】.  \n"
        "- **Cuándo solicitarlo:** el servicio de remolque debe solicitarse "
        "**antes de mover el vehículo**【B02】."
    )

    def complete(prompt: str, _settings: Settings) -> str:
        prompts.append(prompt)
        return literal

    def unexpected_backend(*_args, **_kwargs) -> None:
        pytest.fail("The scope regression must only use frozen passages and inert completion")

    monkeypatch.setattr(
        "rag.ingestion.validate_startup_settings",
        lambda settings, **_flags: settings,
    )
    monkeypatch.setattr("rag.ingestion.ensure_groq_backend_available", lambda: None)
    monkeypatch.setattr("rag.ingestion.retrieve_ranked_chunks", unexpected_backend)
    monkeypatch.setattr("rag.ingestion.generate_grounded_completion", unexpected_backend)

    result = generate_grounded_answer(
        RetrievalQuery(query=query, top_k=3),
        settings=Settings(_env_file=None),
        retrieval_result=retrieval_result,
        completion_generator=complete,
    )

    if substitute_reference:
        assert not prompts
        assert result.response.citations == []
        assert "outside the supported insurance-document scope" in result.response.limitations[0]
        return

    assert len(prompts) == 1, result.response.limitations
    # Reuse the historical header to validate the unchanged question and passages.
    _, separator, evidence = prompts[0].partition("\n\nQuestion: ")
    assert separator
    historical_header = (
        "Answer the advisor's question using only the evidence below.\n"
        "If the evidence is insufficient, say that explicitly and do not invent details."
    )
    assert sha256((historical_header + separator + evidence).encode()).hexdigest() == (
        "b67441432df259f049a56703f83b36ee7888e1cf1e38974407cc34421e09d6e7"
    )
    assert result.response.suggested_answer == literal
    assert [citation.chunk_id for citation in result.response.citations] == ["B01", "B02"]
    assert [item.note for item in result.response.documentary_basis] == [
        "Derived from chunk B01",
        "Derived from chunk B02",
    ]


@pytest.mark.parametrize(
    "query",
    [
        "¿Sigue excluida la restauración de esta pintura por el período de espera?",
        "¿Sigue excluida la reposición del cristal lateral del inventario del museo?",
        "En el museo, ¿sigue excluida la reposición del cristal lateral durante el "
        "período de espera del inventario?",
        "En el museo, ¿sigue excluida la reposición del cristal lateral por el "
        "período de espera del inventario?",
        "El museo aplica un período de espera a las reparaciones. ¿Sigue excluida "
        "la reposición del cristal lateral por el período de espera?",
        "En Museo v1 han transcurrido cinco días desde la solicitud. ¿Sigue excluida "
        "la reposición del cristal lateral por el período de espera?",
        "Para Grúa Taller v2, el remolque por avería quedó inmovilizado. "
        "¿Cómo reparo el acople?",
        "Para Simulador Rescate v2, ¿cuál es el límite de distancia por incidente "
        "de remolque por avería en el mapa de prácticas?",
        "Para Simulador Rescate v2, ¿cuál es el límite de distancia por incidente "
        "de remolque por avería y cuándo debo solicitarlo?",
    ],
    ids=[
        "restoration",
        "inventory",
        "during-inventory-wait",
        "because-of-inventory-wait",
        "intact-clause-without-product-context",
        "versioned-reference-without-activation",
        "versioned-towing-equipment-repair",
        "towing-distance-in-rescue-simulator",
        "complete-towing-conditions-in-rescue-simulator",
    ],
)
def test_generate_grounded_answer_refuses_unrelated_questions_with_policy_like_terms(
    monkeypatch: pytest.MonkeyPatch,
    query: str,
) -> None:
    def unexpected_retrieval(*_args, **_kwargs) -> None:
        pytest.fail("An unrelated question must not reach retrieval")

    def unexpected_completion(_prompt: str, _settings: Settings) -> str:
        pytest.fail("An unrelated question must not reach completion")

    monkeypatch.setattr(
        "rag.ingestion.validate_startup_settings",
        lambda settings, **_flags: settings,
    )
    monkeypatch.setattr("rag.ingestion.ensure_groq_backend_available", lambda: None)
    monkeypatch.setattr("rag.ingestion.retrieve_ranked_chunks", unexpected_retrieval)

    result = generate_grounded_answer(
        RetrievalQuery(query=query),
        settings=Settings(_env_file=None),
        completion_generator=unexpected_completion,
    )

    assert result.verification.supported is False
    assert result.response.citations == []
    assert "outside the supported insurance-document scope" in result.response.limitations[0]
