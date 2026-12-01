from __future__ import annotations

import json
from pathlib import Path

import pytest

from contracts import DocumentRetrievalResult, RetrievalQuery
from core.config import Settings
from rag.ingestion import generate_grounded_answer, main

FIXTURE = Path(__file__).parent / "fixtures" / "q02_missing_follow_up.json"


@pytest.fixture
def answer_case(monkeypatch: pytest.MonkeyPatch):
    captured = json.loads(FIXTURE.read_text(encoding="utf-8"))
    settings = Settings(
        _env_file=None,
        groq_api_key="synthetic",
        qdrant_url="https://example.invalid",
        qdrant_api_key="synthetic",
    )
    monkeypatch.setattr("rag.ingestion.ensure_groq_backend_available", lambda: None)

    def unexpected_backend(*_args, **_kwargs):
        pytest.fail("Expected frozen retrieval and an inert completion")

    monkeypatch.setattr("rag.ingestion.retrieve_ranked_chunks", unexpected_backend)
    monkeypatch.setattr("rag.ingestion.generate_grounded_completion", unexpected_backend)

    def run(*, query=None, answer=None, passages=None):
        literal = captured["literal_completion"] if answer is None else answer
        returned = []

        def complete(prompt, _settings):
            assert "Chunk ID: A02" in prompt and "Chunk ID: A03" in prompt
            returned.append(literal)
            return literal

        request = RetrievalQuery.model_validate(captured["query"])
        if query is not None:
            request = request.model_copy(update={"query": query})
        result = generate_grounded_answer(
            request,
            settings=settings,
            retrieval_result=DocumentRetrievalResult.model_validate(
                captured["retrieval"] if passages is None else passages
            ),
            completion_generator=complete,
        )
        assert returned == [literal]
        assert [cite.chunk_id for cite in result.response.citations] == ["A02", "A03"]
        return literal, result.response.suggested_answer

    return captured, run


def test_adds_the_missing_case_question_to_the_real_q02_completion(answer_case) -> None:
    captured, run = answer_case
    literal, final = run()

    assert literal == captured["literal_completion"] and "?" not in literal
    assert final == (
        literal.rstrip() + "\n\n"
        "Para confirmar si aplica la cobertura, falta aclarar si corresponde la exclusión "
        "indicada en la cita 【A03】. ¿Se prestaría el remolque durante una competencia "
        "cronometrada?"
    )


@pytest.mark.parametrize(
    "follow_up",
    [
        "¿Durante una carrera contrarreloj se iba a prestar la asistencia?",
        "¿Durante una carrera contrarreloj, se iba a prestar la asistencia?",
        "¿El remolque se realizaría mientras el vehículo participaba en esa competencia?",
        "¿Van a remolcar el vehículo durante una prueba cronometrada?",
        "¿Se prestaría el remolque durante el evento?",
        "¿Puedes decirme si se prestaría el remolque durante una competencia cronometrada?",
        "¿Me podrías indicar si se realizaría el remolque durante la competencia cronometrada?",
        "¿Podría, por favor, confirmarme si el remolque se haría durante esa competencia?",
        "Por favor, ¿me dirías si el servicio se prestaría durante una prueba cronometrada?",
        "¿Sería posible aclarar si se iba a prestar la asistencia durante la carrera contrarreloj?",
        "Necesito saber si el remolque se prestaría durante la competencia cronometrada.",
        "Para confirmarlo, dime si el vehículo participaba en una prueba cronometrada "
        "cuando se prestaría el servicio.",
        "¿Se prestaría el remolque\n durante una competencia cronometrada?",
        "¿Estaba participando en ese evento cuando se iba a prestar el remolque?",
        "¿El remolque tendría lugar en el transcurso de la competencia cronometrada?",
    ],
)
def test_preserves_an_equivalent_question_or_request(answer_case, follow_up) -> None:
    captured, run = answer_case
    literal, final = run(answer=captured["literal_completion"] + "\n\n" + follow_up)

    assert final == literal


def test_app_and_answer_query_show_the_final_answer(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from app.ui import run_query

    captured = json.loads(FIXTURE.read_text(encoding="utf-8"))
    query = captured["query"]["query"]
    passages = DocumentRetrievalResult.model_validate(captured["retrieval"])
    settings = Settings(
        _env_file=None,
        groq_api_key="synthetic",
        qdrant_url="https://example.invalid",
        qdrant_api_key="synthetic",
    )
    monkeypatch.setattr("rag.ingestion.get_settings", lambda: settings)
    monkeypatch.setattr("rag.ingestion.ensure_groq_backend_available", lambda: None)
    monkeypatch.setattr("rag.ingestion.retrieve_ranked_chunks", lambda *_a, **_kw: passages)
    monkeypatch.setattr(
        "rag.ingestion.generate_grounded_completion",
        lambda *_args: captured["literal_completion"],
    )

    ui_answer, ui_citations, *_ = run_query(query, settings=settings)
    assert main(["answer-query", "--query", query]) == 0
    cli_response = json.loads(capsys.readouterr().out)["response"]
    question = "¿Se prestaría el remolque durante una competencia cronometrada?"
    assert ui_answer == cli_response["suggested_answer"]
    assert ui_answer.startswith(captured["literal_completion"]) and ui_answer.endswith(question)
    assert [cite["chunk_id"] for cite in cli_response["citations"]] == ["A02", "A03"]
    assert "cláusula: 1.2" in ui_citations and "cláusula: 1.3" in ui_citations


@pytest.mark.parametrize(
    "incidental",
    [
        "¿Necesitas algo más?",
        "¿Puedes decirme si se confirma la cobertura en caso de que se prestara el remolque "
        "durante una competencia cronometrada?",
        "¿Se confirma la cobertura cuando se iba a prestar el remolque durante la competencia "
        "cronometrada?",
        "¿Durante una competición cronometrada se confirma la cobertura en caso de que se "
        "prestara el servicio?",
        "¿Puedes confirmar la cobertura, dado que se iba a prestar la asistencia durante "
        "una prueba cronometrada?",
        "¿Se prestaría el remolque solo en caso de que hubiera cobertura durante una "
        "competencia cronometrada?",
        "¿Puedes decirme si la póliza establece que se prestaría el remolque durante una "
        "competencia cronometrada?",
        "¿Se prestaría el remolque durante un evento de exhibición?",
        "¿Puedes decirme si estaría cubierto el remolque si se prestara durante una "
        "competencia cronometrada?",
        "¿Podrías, por favor, confirmarme si el remolque se haría en esa ciudad "
        "cuando solicitaste el servicio durante la competencia cronometrada?",
        "La póliza confirma si se prestaría el remolque durante una competencia cronometrada.",
        "¿Estaba participando en ese evento cuando solicitaste el remolque?",
        "¿En qué ciudad fue la competencia cronometrada?",
        "¿En qué ciudad se prestaría el remolque durante la competencia cronometrada?",
        "La prestación sería durante la competencia cronometrada. ¿En qué ciudad fue?",
        "El remolque sería durante la competencia cronometrada; en qué ciudad fue?",
        "¿Se realizaría el pago durante la competencia cronometrada?",
        "¿Estaría excluido el remolque si el servicio se prestara durante una competencia "
        "cronometrada?",
        "Para confirmarlo, dime si el vehículo participaba en una prueba cronometrada.",
    ],
)
def test_adds_follow_up_when_only_a_different_question_was_asked(answer_case, incidental) -> None:
    captured, run = answer_case
    literal, final = run(answer=captured["literal_completion"] + "\n\n" + incidental)

    assert final.startswith(literal)
    assert final.count("¿Se prestaría el remolque durante una competencia cronometrada?") == 1


def test_adds_follow_up_when_competition_was_not_mentioned_at_all(answer_case) -> None:
    _, run = answer_case
    literal, final = run(
        query="Con Bruma v1, solicité el remolque por avería antes de mover mi vehículo. "
        "¿Aplica la cobertura?"
    )

    assert final.startswith(literal)
    assert final.endswith("¿Se prestaría el remolque durante una competencia cronometrada?")


@pytest.mark.parametrize(
    "incident",
    [
        "El vehículo estaba compitiendo cuando solicité el remolque.",
        "¿En qué ciudad fue la competencia cronometrada?",
    ],
)
def test_context_at_request_time_or_incidental_query_leaves_service_unknown(
    answer_case, incident
) -> None:
    _, run = answer_case
    literal, final = run(
        query="Con Bruma v1, pedí el remolque por avería antes de mover el vehículo. "
        + incident
        + " ¿Puedo confirmar que aplica?"
    )

    assert final.startswith(literal)
    assert final.endswith("¿Se prestaría el remolque durante una competencia cronometrada?")


@pytest.mark.parametrize(
    "case_detail",
    [
        "Se prestaría durante una competencia cronometrada. ¿Puedo confirmar que aplica?",
        "El auto no estaba en ninguna prueba cronometrada. ¿Puedo confirmar que aplica?",
        "Estábamos en una carrera contra el reloj. ¿Puedo confirmar que aplica?",
        "No sé si se prestaría durante una competencia cronometrada; "
        "pero el coche sí estaba compitiendo. ¿Puedo confirmar que aplica?",
        "No sé si se prestaría durante una competencia cronometrada. "
        "El coche sí participaba en ese evento. ¿Puedo confirmar que aplica?",
        "¿Cuál es el monto máximo de reembolso?",
        "No sé si la póliza excluye las competencias cronometradas. ¿Puedo confirmar que aplica?",
    ],
)
def test_leaves_other_responses_and_known_case_facts_alone(answer_case, case_detail) -> None:
    _, run = answer_case
    literal, final = run(
        query="Con Bruma v1, pedí el remolque por avería antes de mover el vehículo. " + case_detail
    )

    assert final == literal


@pytest.mark.parametrize(
    "query",
    [
        "Con Bruma v2, pedí el remolque por avería antes de mover el vehículo. "
        "La Bruma v1 no me aplica. ¿Puedo confirmar que aplica?",
        "Con Bruma v1, pedí el remolque por avería después de mover el vehículo. "
        "¿Puedo confirmar que aplica?",
    ],
)
def test_does_not_assume_applicability_or_a_satisfied_prerequisite(answer_case, query) -> None:
    _, run = answer_case
    literal, final = run(query=query)

    assert literal == final


@pytest.mark.parametrize(
    "passage",
    [
        "El remolque por avería no se excluye durante una competencia cronometrada.",
        "El remolque por avería se excluye durante una competencia cronometrada, "
        "salvo si el vehículo ya estaba detenido.",
        "El remolque por avería exige que la póliza indique una suma para reembolso.",
    ],
)
def test_cannot_create_a_condition_without_the_matching_documentary_rule(
    answer_case, passage
) -> None:
    captured, run = answer_case
    passages = {
        "chunks": [
            captured["retrieval"]["chunks"][0],
            {**captured["retrieval"]["chunks"][1], "text": passage},
        ]
    }
    literal, final = run(passages=passages)

    assert final == literal
