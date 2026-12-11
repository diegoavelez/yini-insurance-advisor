"""Test the bounded Movilidad flows through the grounded-answer entry point."""

import json
from hashlib import sha256

import pytest

from app.ui import format_citations
from contracts import ChunkRecord, RetrievalQuery
from core.config import Settings
from rag import ingestion, local_retrieval_rules, physical_citation_pages
from rag.term_equivalences import normalize_equivalence_text

TRAVEL = "¿Qué cubre el seguro de viajes si me enfermo y necesito atención médica durante el viaje?"
DEDUCTIBLE = "¿Dónde verifico el deducible que me corresponde por daños en mi auto?"
TOW = "¿Se excluye la grúa en el Seguro de Autos si fue solicitada por participar en una carrera?"
MOTO = "¿Cómo pido la asistencia de pequeños eventos para mi motocicleta?"


@pytest.fixture
def local_policies(tmp_path, monkeypatch):
    records = []
    registry = []
    rules = (
        ("movilidad__autos__clausulado-seguro-de-autos", "auto", (
            (16, "7. Deducible",
             'Ejemplo ficticio. Consulta el deducible de cada cobertura en la carátula.'),
            (36, "5.3.1. Exclusiones de asistencia",
             'Ejemplo ficticio. El servicio por cuenta propia requiere '
             'consentimiento previo salvo fuerza mayor.'),
            (37, "5.3.9. Exclusiones de asistencia",
             'Ejemplo ficticio. No se brinda asistencia por causa de la '
             'participación en competencias.'),
        )),
        ("movilidad__motos__clausulado-plan-motos", "moto", (
            (19, "4.1.1. Autorización previa",
             'Ejemplo ficticio. Solicita al Centro de Atención su autorización antes de empezar.'),
            (22, "6. Solicitud de asistencia",
             'Ejemplo ficticio. El canal móvil de esta prueba es #888.'),
        )),
        ("movilidad__viajes__clausulado-viaje-nacional-v1", "viajes", (
            (2, "3. Gastos médicos por accidente o enfermedad",
             'Ejemplo ficticio. El gasto médico del viaje tiene un límite de valor asegurado.'),
        )),
        ("movilidad__viajes__clausulado-viaje-internacional-v1", "viajes", (
            (2, "1. Gastos médicos por accidente o enfermedad",
             'Ejemplo ficticio. El valor asegurado limita los gastos por enfermedad '
             'no preexistente.'),
        )),
    )
    for source_id, product, clauses in rules:
        pdf = tmp_path / f"{source_id}.pdf"
        pdf.write_bytes(source_id.encode())
        passages = []
        for index, (page, section, text) in enumerate(clauses):
            chunk = ChunkRecord(
                chunk_id=f"{source_id}:v2:{index:04d}", chunk_index=index,
                source_pdf_id=source_id, source_pdf_relative_path=pdf.name,
                source_pdf_path=pdf.name, cleaned_markdown_output_path=f"{source_id}.md",
                document_name=source_id, section=section, product=product,
                document_type="policy", text=text,
            )
            records.append(chunk)
            digest = sha256(text.encode()).hexdigest()
            passages.append({
                "chunk_id": chunk.chunk_id, "text_sha256": digest, "page": page,
                "start": 0, "end": len(text),
                "preview": {"quote_sha256": digest, "start": 0, "document_name": source_id,
                            "section": section},
            })
        registry.append({"source_pdf_id": source_id, "source_pdf_relative_path": pdf.name,
                         "pdf_sha256": sha256(pdf.read_bytes()).hexdigest(), "passages": passages})
    manifest = tmp_path / "registry.json"
    manifest.write_text(json.dumps({"documents": registry}))
    rules_path = tmp_path / "synthetic-rules.json"
    topics = {
        "deductible/auto": ("carátula para cada cobertura", (rules[0][2][0],)),
        "tow/auto": (
            "con ocasión de la participación; salvo fuerza mayor que te impida comunicarte",
            rules[0][2][1:],
        ),
        "small_events/moto": ("llama al #888 al Centro de Atención y pide autorización antes",
                              rules[1][2]),
        "medical_travel/national": ("valor asegurado", rules[2][2]),
        "medical_travel/international": ("valor asegurado por enfermedad no preexistente",
                                         rules[3][2]),
    }
    rules_path.write_text(json.dumps({"mobility": {
        topic: {"answer": f"Respuesta sintética: {answer}.",
                "anchors": [normalize_equivalence_text(text) for _, _, text in clauses]}
        for topic, (answer, clauses) in topics.items()
    }}))
    monkeypatch.setattr(local_retrieval_rules, "_RULES_PATH", rules_path)
    monkeypatch.setattr(physical_citation_pages, "_PDF_ROOT", tmp_path)
    monkeypatch.setattr(physical_citation_pages, "_MANIFEST_PATH", manifest)
    monkeypatch.setattr(ingestion, "load_local_chunk_corpus", lambda: tuple(records))
    monkeypatch.setattr(ingestion, "ensure_groq_backend_available", lambda: None)
    monkeypatch.setattr(ingestion, "ensure_qdrant_backend_available", lambda: None)
    monkeypatch.setattr(ingestion, "create_qdrant_client", lambda _settings: object())
    monkeypatch.setattr(ingestion, "generate_embedding_vector", lambda *_args: [0.0])
    monkeypatch.setattr(ingestion, "search_qdrant_chunks", lambda **_kwargs: [])
    return records


def ask(question, *, top_k=5, **filters):
    calls = []

    def complete(prompt, _settings):
        calls.append(prompt)
        return "Completación inerte."

    result = ingestion.generate_grounded_answer(
        RetrievalQuery(query=question, filters=filters, top_k=top_k),
        settings=Settings(
            _env_file=None, groq_api_key="inert", qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid", app_env="test",
        ),
        completion_generator=complete,
    )
    return result.response, calls


def test_travel_without_plan_asks_for_full_question_and_plan(local_policies):
    answer, calls = ask(TRAVEL)
    assert "Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert "pregunta completa" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize(
    ("question", "pages", "expected"),
    [
        (DEDUCTIBLE, [16], "carátula para cada cobertura"),
        (TOW, [36, 37], "con ocasión de la participación"),
        (MOTO, [19, 22], "llama al #888"),
        (TRAVEL.replace("seguro de viajes", "Seguro de Viaje Nacional"),
         [2], "valor asegurado"),
        (TRAVEL.replace("seguro de viajes", "Seguro de Viaje Internacional"),
         [2], "enfermedad no preexistente"),
    ],
)
def test_visible_answer_uses_only_the_necessary_verified_pages(
    local_policies, question, pages, expected,
):
    answer, calls = ask(question)
    assert expected in answer.suggested_answer
    assert answer.confidence == "medium"
    assert [c.page for c in answer.citations] == pages
    assert [b.page for b in answer.documentary_basis] == pages
    assert all(f"página: {page}" in format_citations(answer.citations) for page in pages)
    assert not calls
    if question == TOW:
        assert "¿La pediste a SURA" in answer.suggested_answer
        assert "¿La necesidad del remolque" not in answer.suggested_answer


def test_towing_does_not_infer_the_nexus_from_request_timing(local_policies):
    answer, _ = ask("¿Qué pasa con el remolque si ya lo solicité y estaba en competencia?",
                    product="auto")
    assert "¿La necesidad del remolque surgió por la participación" in answer.suggested_answer
    assert "¿La pediste a SURA" in answer.suggested_answer
    assert [c.page for c in answer.citations] == [36, 37]


@pytest.mark.parametrize(
    ("question", "filters"),
    [
        ("No me refiero al seguro de Autos. ¿Qué deducible aplica a mi caso?",
         {"product": "auto"}),
        ("No tengo contratado el Seguro de Autos. ¿Cómo sé qué deducible aplica a mi caso?",
         {"product": "auto"}),
        ("No he contratado el seguro de mi carro. ¿Dónde verifico el deducible que me corresponde?",
         {"product": "auto"}),
        (MOTO, {"product": "auto"}),
        (DEDUCTIBLE, {"product": "rc-parqueaderos"}),
        (TRAVEL.replace("seguro de viajes", "Seguro de Viaje Nacional").rstrip("?")
         + " y qué cubre en mi equipaje?", {}),
        (TRAVEL.replace("seguro de viajes", "Seguro de Viaje Internacional")
         .replace("si me enfermo", "si tengo una enfermedad preexistente"), {}),
        (TRAVEL.replace("seguro de viajes", "Seguro de Viaje Nacional o Internacional"), {}),
        (TRAVEL.replace("durante el viaje", "durante un congreso internacional"), {}),
        (TRAVEL.replace("seguro de viajes", "Seguro de Viaje Nacional").rstrip("?")
         + " y cómo funciona la repatriación sanitaria?", {}),
        ("En el Seguro de Viaje Nacional, ¿qué gastos médicos por enfermedad y repatriación "
         "sanitaria cubre durante el viaje?", {}),
    ],
)
def test_ambiguous_or_conflicting_requests_do_not_cite_or_complete(
    local_policies, question, filters,
):
    answer, calls = ask(question, **filters)
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("missing", ["channel", "pdf", "budget"])
def test_motorcycle_needs_both_verified_passages(local_policies, tmp_path, missing):
    top_k = 5
    if missing == "channel":
        local_policies[:] = [
            row for row in local_policies
            if not (row.product == "moto" and row.chunk_index == 1)
        ]
    elif missing == "pdf":
        (tmp_path / "movilidad__motos__clausulado-plan-motos.pdf").write_bytes(b"other version")
    else:
        top_k = 1
    answer, calls = ask(MOTO, top_k=top_k)
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize(
    "premise",
    [
        "Contraté la grúa por mi cuenta sin autorización previa.",
        "Contraté la grúa por mi cuenta sin consentimiento previo. "
        "Una fuerza mayor me impidió comunicarme con SURA.",
        "Contraté la grúa por mi cuenta con consentimiento previo de SURA.",
        "Contraté la grúa por mi cuenta sin consentimiento previo. No pude comunicarme.",
        "Contraté la grúa por mi cuenta con autorización previa del organizador de la competencia.",
        "Si contraté la grúa por mi cuenta con autorización previa de SURA, ¿qué debo verificar?",
    ],
)
def test_towing_explains_prior_consent_without_attributing_it(local_policies, premise):
    answer, calls = ask(
        f"En el Seguro de Autos, durante una competencia. {premise}",
    )
    assert [cite.page for cite in answer.citations] == [36, 37]
    assert "verifica si contabas con consentimiento previo de SURA" in answer.suggested_answer
    assert "salvo fuerza mayor que te impida comunicarte" in answer.suggested_answer
    assert "Indicas que SURA dio" not in answer.suggested_answer
    assert "¿La pediste a SURA" not in answer.suggested_answer
    assert not calls


def test_towing_direct_request_only_checks_the_competition_nexus(local_policies):
    answer, calls = ask("Pedí la grúa a SURA para mi auto durante una competencia. ¿Aplica?")

    assert [cite.page for cite in answer.citations] == [36, 37]
    assert "¿La necesidad del remolque" in answer.suggested_answer
    assert "verifica si contabas" not in answer.suggested_answer
    assert "¿La pediste a SURA" not in answer.suggested_answer
    assert not calls


def test_towing_abstains_without_the_prior_consent_clause(local_policies):
    local_policies[:] = [row for row in local_policies if not (
        row.product == "auto" and row.section.startswith("5.3.1")
    )]

    answer, calls = ask(TOW)

    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


def test_towing_keeps_the_competition_exclusion_when_the_nexus_is_stated(local_policies):
    answer, calls = ask(
        "En el Seguro de Autos contraté por mi cuenta sin consentimiento previo. "
        "La asistencia se requirió con ocasión de la competencia. ¿Aplica la grúa?",
    )

    assert [cite.page for cite in answer.citations] == [36, 37]
    assert "aplica la exclusión por competencia del numeral 5.3.9" in answer.suggested_answer
    assert "¿La necesidad del remolque" not in answer.suggested_answer
    assert not calls


def test_towing_does_not_treat_questions_as_case_facts(local_policies):
    answer, calls = ask(
        "En el Seguro de Autos contraté el remolque por mi cuenta sin consentimiento previo. "
        "¿Una fuerza mayor me impidió comunicarme con SURA? "
        "¿La asistencia se requirió con ocasión de la competencia?",
    )

    assert [cite.page for cite in answer.citations] == [36, 37]
    assert "exclusión por competencia del numeral 5.3.9" not in answer.suggested_answer
    assert "La fuerza mayor que indicas" not in answer.suggested_answer
    assert "verifica si contabas con consentimiento previo de SURA" in answer.suggested_answer
    assert not calls


def test_an_event_descriptor_cannot_override_the_explicit_travel_plan(local_policies):
    answer, calls = ask(
        "En el Seguro de Viaje Internacional, ¿qué gastos médicos se cubren "
        "si me enfermo durante un congreso nacional?",
    )

    [citation] = answer.citations
    assert citation.page == 2 and "internacional" in citation.source_pdf_relative_path
    assert "enfermedad no preexistente" in answer.suggested_answer
    assert not calls


@pytest.mark.parametrize(
    ("explicit_link", "plan"),
    [("corresponde al plan Internacional", "internacional"), ("es del plan Nacional", "nacional")],
)
def test_an_explicit_link_to_the_travel_plan_selects_its_own_policy(
    local_policies, explicit_link, plan,
):
    answer, calls = ask(
        f"Mi seguro de viajes {explicit_link}. "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    [citation] = answer.citations
    assert citation.page == 2 and f"viaje-{plan}-" in citation.source_pdf_relative_path
    assert ("enfermedad no preexistente" in answer.suggested_answer) == (plan == "internacional")
    assert not calls


@pytest.mark.parametrize("link", ["corresponde al plan Nacional o el plan Internacional",
                                 "es para un congreso internacional"])
def test_a_conflicting_plan_or_event_descriptor_requires_clarification(local_policies, link):
    answer, calls = ask(
        f"Mi seguro de viajes {link}. ¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("question", [
    "Para el Plan Motos, ¿por qué canal contacto al Centro de Atención "
    "y cómo solicito la autorización antes de la reparación?",
    "En mi moto, ¿por qué canal llamo al Centro de Atención "
    "y cuándo pido autorización antes de reparar?",
    "Para mi motocicleta, ¿cómo pido autorización antes de reparar o sustituir "
    "y por qué canal llamo al Centro de Atención?",
])
def test_motorcycle_channel_and_prior_authorization_are_one_procedure(local_policies, question):
    answer, calls = ask(question)

    assert [cite.page for cite in answer.citations] == [19, 22]
    assert "#888" in answer.suggested_answer and "Centro de Atención" in answer.suggested_answer
    assert "autorización" in answer.suggested_answer and "antes" in answer.suggested_answer
    assert not calls


@pytest.mark.parametrize("question", [
    "¿Cómo solicito la asistencia por un pequeño evento de mi moto y el conductor elegido?",
    "En mi moto, ¿por qué canal contacto al Centro de Atención y cómo solicito la autorización "
    "antes de la reparación y el conductor elegido?",
    "En mi moto, ¿cómo solicito el conductor elegido y por qué canal contacto al Centro de "
    "Atención y cómo solicito la autorización antes de la reparación?",
    "En mi moto, ¿cómo solicito el conductor elegido por un pequeño evento y por qué canal "
    "contacto al Centro de Atención y cómo solicito la autorización antes de la reparación?",
])
def test_motorcycle_separates_other_benefits_regardless_of_order(local_policies, question):
    answer, calls = ask(question)

    assert "una pregunta por cobertura" in answer.suggested_answer
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("declaration", [
    "No sé si mi seguro de viajes corresponde al plan Nacional o al plan Internacional.",
    "No sé si mi seguro de viajes corresponde al plan Internacional.",
    "Mi seguro de viajes corresponde al plan Nacional o al plan Internacional.",
    "Mi seguro de viajes no corresponde al plan Internacional.",
    "Creo que tengo el Seguro de Viaje Internacional.",
    "Mi seguro de viajes es del plan Nacional, aunque no estoy segura.",
    "Mi seguro de viajes es del plan Internacional. No lo he confirmado.",
    "¿Mi seguro de viajes corresponde al plan Internacional?",
    "Si mi seguro de viajes corresponde al plan Nacional,",
    "No contraté el Seguro de Viaje Nacional.",
    "El Seguro de Viaje Internacional no es mi póliza.",
    "Mi seguro de viajes corresponde al plan Nacional. ¿O al Internacional?",
])
def test_unconfirmed_travel_plan_requires_identification(local_policies, declaration):
    answer, calls = ask(
        f"{declaration} ¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("question", [
    "No sé qué gastos médicos cubre mi Seguro de Viaje Nacional si me enfermo durante el viaje.",
    "Creo que me enfermé durante el viaje, ¿qué gastos médicos cubre mi Seguro de Viaje Nacional?",
    "Mi seguro de viajes corresponde al plan Nacional, ¿qué gastos médicos cubre "
    "si me enfermo durante el viaje?",
])
def test_travel_distinguishes_coverage_question_from_plan_uncertainty(local_policies, question):
    answer, calls = ask(question)

    [citation] = answer.citations
    assert citation.page == 2 and "viaje-nacional-" in citation.source_pdf_relative_path
    assert not calls


@pytest.mark.parametrize("question", [
    "En mi moto, ¿por qué canal contacto al Centro de Atención "
    "y cómo solicito la autorización para repatriar la motocicleta?",
    "En mi moto, ¿por qué canal contacto al Centro de Atención "
    "y cómo solicito la autorización para el conductor elegido?",
    "En mi moto, ¿cómo pido autorización antes de la reparación para repatriar la motocicleta "
    "y por qué canal llamo al Centro de Atención?",
    "En mi moto, ¿por qué canal contacto al Centro de Atención para repatriar la motocicleta "
    "y cómo pido autorización antes de reparar?",
    "Por un pequeño evento de mi moto, ¿cómo solicito la autorización para el conductor elegido?",
    "En mi moto, ¿por qué canal contacto al Centro de Atención y cómo consigo que me autoricen "
    "a repatriar la moto?",
])
def test_motorcycle_checks_the_purpose_of_each_requested_step(local_policies, question):
    answer, calls = ask(question)

    assert "una pregunta por cobertura" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("question", [
    "Para el Plan Motos, ¿por qué canal llamo al Centro de Atención para un pequeño evento "
    "y cómo solicito autorización antes de la reparación?",
    "En mi moto, ¿por qué canal contacto al Centro de Atención "
    "y cómo pido autorización para la reparación?",
    "En mi moto, ¿cuál es el teléfono del Centro de Atención de SURA "
    "y cómo tramito el permiso previo para reparar mi moto?",
])
def test_motorcycle_allows_a_verified_purpose_for_each_step(local_policies, question):
    answer, calls = ask(question)

    assert [citation.page for citation in answer.citations] == [19, 22]
    assert "#888" in answer.suggested_answer and "autorización" in answer.suggested_answer
    assert not calls


@pytest.mark.parametrize(("declaration", "plan"), [
    ("Te confirmo que mi seguro de viajes corresponde al plan Internacional.", "internacional"),
    ("Confirmo que mi seguro de viajes corresponde al plan Nacional.", "nacional"),
    ("Mi seguro de viajes corresponde al plan Internacional. "
     "Podría ser influenza. No lo he confirmado.", "internacional"),
    ("Te confirmo que mi seguro de viajes corresponde al plan Internacional. "
     "Podría ser influenza. No lo he confirmado.", "internacional"),
])
def test_travel_preserves_affirmative_identity_when_only_the_illness_is_uncertain(
    local_policies, declaration, plan,
):
    answer, calls = ask(
        f"{declaration} ¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    [citation] = answer.citations
    assert citation.page == 2 and f"viaje-{plan}-" in citation.source_pdf_relative_path
    assert ("enfermedad no preexistente" in answer.suggested_answer) == (plan == "internacional")
    assert not calls


@pytest.mark.parametrize("declaration", [
    "Mi seguro de viajes corresponde al plan Internacional. "
    "Podría ser influenza. No he confirmado el plan Internacional.",
    "Tengo el Seguro de Viaje Nacional. No lo he confirmado.",
    "No te confirmo que mi seguro de viajes corresponde al plan Internacional.",
    "Te confirmo que mi seguro de viajes corresponde al plan Nacional o al plan Internacional.",
])
def test_travel_clarifies_uncertainty_about_the_plan(local_policies, declaration):
    answer, calls = ask(
        f"{declaration} ¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("question", [
    "En mi moto, ¿por qué canal llamo al Centro de Atención y cuándo pido autorización "
    "antes de repararla?",
    "Para mi motocicleta, ¿cómo solicito autorización antes de sustituirla "
    "y por qué canal llamo al Centro de Atención?",
])
def test_motorcycle_recognizes_repair_with_a_pronoun_bound_to_the_motorcycle(
    local_policies, question,
):
    answer, calls = ask(question)

    assert [citation.page for citation in answer.citations] == [19, 22]
    assert "#888" in answer.suggested_answer and "autorización" in answer.suggested_answer
    assert not calls


@pytest.mark.parametrize("purpose", [
    "repararla para repatriar la motocicleta",
    "repatriarla",
])
def test_motorcycle_pronouns_do_not_license_another_service(local_policies, purpose):
    answer, calls = ask(
        f"En mi moto, ¿por qué canal llamo al Centro de Atención y cuándo pido autorización "
        f"antes de {purpose}?",
    )

    assert "una pregunta por cobertura" in answer.suggested_answer
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("declaration", [
    "Tengo Seguro de Viaje Nacional, según el vendedor. No lo he confirmado.",
    "Tengo el Seguro de Viaje Internacional, según me dijeron. No lo he confirmado.",
    "Tengo el Seguro de Viaje Nacional. No lo he confirmado.",
    "Tengo el Seguro de Viaje Internacional. No lo he confirmado.",
    "Tengo el Seguro de Viaje Nacional. Recibí un mensaje ayer. No lo he confirmado.",
    "Tengo el Seguro de Viaje Internacional, según consta en un mensaje, "
    "y todavía no lo he podido verificar.",
    "Tengo el Seguro de Viaje Nacional, según consta en un mensaje. "
    "No lo he confirmado, lo revisaré mañana.",
    "Tengo el Seguro de Viaje Internacional. Podría ser influenza. "
    "Aún no he confirmado el plan Internacional.",
    "Tengo el Seguro de Viaje Nacional. Podría ser influenza o quizá mi plan no sea Nacional. "
    "No lo he confirmado.",
])
def test_travel_requests_confirmation_when_its_referent_is_unclear(local_policies, declaration):
    answer, calls = ask(
        f"{declaration} ¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize(("declaration", "plan"), [
    ("Tengo el Seguro de Viaje Nacional, según la carátula. Podría ser influenza. "
     "No lo he confirmado.", "nacional"),
    ("Tengo el Seguro de Viaje Internacional. Podría tener gripe. Aún no lo he confirmado.",
     "internacional"),
    ("Tengo el Seguro de Viaje Nacional. Podría ser influenza, pero no lo he confirmado.",
     "nacional"),
    ("Tengo el Seguro de Viaje Internacional, según la carátula.", "internacional"),
])
def test_travel_keeps_the_plan_without_plan_uncertainty(local_policies, declaration, plan):
    answer, calls = ask(
        f"{declaration} ¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    [citation] = answer.citations
    assert citation.page == 2 and f"viaje-{plan}-" in citation.source_pdf_relative_path
    assert ("enfermedad no preexistente" in answer.suggested_answer) == (plan == "internacional")
    assert not calls


@pytest.mark.parametrize(("antecedent", "plan"), [
    ("El diagnóstico podría ser una intoxicación alimentaria", "Internacional"),
    ("Podría ser neumonía", "Internacional"),
    ("Mi hipótesis clínica podría ser dengue", "Nacional"),
    ("El diagnóstico podría ser un trastorno que aún no tiene nombre", "Nacional"),
    ("Podría ser bronquitis", "Nacional"),
    ("Los síntomas podrían deberse a una afección cutánea", "Internacional"),
    ("Por mis síntomas, podría ser una afección aún sin clasificar", "Nacional"),
])
def test_travel_distinguishes_diagnostic_referents_from_plan_uncertainty(
    local_policies, antecedent, plan,
):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje {plan}. "
        f"{antecedent}. No lo he confirmado. "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    [citation] = answer.citations
    assert citation.page == 2 and f"viaje-{plan.lower()}-" in citation.source_pdf_relative_path
    assert antecedent not in answer.suggested_answer
    assert not calls


@pytest.mark.parametrize("uncertainty", [
    "Podría ser Nacional. No lo he confirmado.",
    "Podría ser Básico. No lo he confirmado.",
    "Podría ser otro contrato. No lo he confirmado.",
    "Podría ser un error. No lo he confirmado.",
    "Podría ser fraude. No lo he confirmado.",
    "El diagnóstico podría ser una intoxicación alimentaria. No he confirmado mi plan.",
    "El diagnóstico podría ser neumonía, pero no sé si mi plan es Internacional. "
    "No lo he confirmado.",
])
def test_travel_keeps_ambiguous_or_policy_antecedents_unresolved(local_policies, uncertainty):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje Internacional. {uncertainty} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("declaration", [
    "El diagnóstico podría ser neumonía y el que contraté podría ser Básico. No lo he confirmado.",
    "El que contraté podría ser Básico y el diagnóstico podría ser neumonía. No lo he confirmado.",
    "El diagnóstico podría ser neumonía y el que elegí quizá sea Básico. No lo he confirmado.",
    "El diagnóstico podría ser neumonía y el que he comprado podría ser Básico.",
    "El diagnóstico podría ser neumonía y el que me vendieron podría ser Básico.",
    "El diagnóstico podría ser neumonía y lo que me dieron podría ser otra cosa. "
    "No lo he confirmado.",
    "Lo contratado podría ser Básico y el diagnóstico podría ser neumonía.",
    "El diagnóstico podría ser neumonía y creo que contraté el Básico.",
    "El diagnóstico podría ser neumonía y podría haber contratado el Básico.",
    "El diagnóstico podría ser neumonía y no sé si el que contraté es Internacional.",
    "El diagnóstico podría ser neumonía y el que contraté, no sé si es Básico.",
    "El diagnóstico podría ser neumonía y el que contraté es Nacional.",
    "El diagnóstico podría ser neumonía y el que compré es el Básico.",
    "El diagnóstico podría ser neumonía y el que contraté es Internacional. No lo he confirmado.",
])
def test_travel_preserves_product_uncertainty_next_to_a_diagnostic_clause(
    local_policies, declaration,
):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje Internacional. {declaration} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize(("declaration", "plan"), [
    ("El diagnóstico podría ser neumonía y el que contraté es Internacional. "
     "No he confirmado el diagnóstico.", "Internacional"),
    ("El que contraté es Nacional y el diagnóstico podría ser una intoxicación. "
     "No he confirmado el diagnóstico.", "Nacional"),
    ("El diagnóstico podría ser neumonía y el que contraté fue el Seguro de Viaje Internacional. "
     "No he confirmado el diagnóstico.", "Internacional"),
    ("Lo que contraté corresponde al plan Nacional y el diagnóstico podría ser bronquitis. "
     "No he confirmado el diagnóstico.", "Nacional"),
    ("Los síntomas podrían deberse a fiebre y tos persistente. No lo he confirmado.",
     "Internacional"),
    ("El diagnóstico podría ser neumonía o bronquitis. No lo he confirmado.", "Nacional"),
    ("El diagnóstico podría ser una infección con fiebre y tos que contraje durante el viaje. "
     "No lo he confirmado.", "Nacional"),
])
def test_travel_keeps_agreeing_affirmations_and_clinical_coordination(
    local_policies, declaration, plan,
):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje {plan}. {declaration} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    [citation] = answer.citations
    assert citation.page == 2 and f"viaje-{plan.lower()}-" in citation.source_pdf_relative_path
    assert not calls


@pytest.mark.parametrize("declaration", [
    "Creo que compré ibuprofeno en el aeropuerto.",
    "Supongo que elegí un asiento de pasillo.",
    "Creo que compré el pasaje nacional.",
    "Creo que elegí el plan básico de datos para mi celular.",
    "Podría haber contratado una excursión guiada.",
    "Lo que compré podría ser un pase de tren.",
    "El diagnóstico podría ser neumonía y lo que compré podría ser un medicamento. "
    "No lo he confirmado.",
    "El diagnóstico podría ser neumonía o lo que el médico llamó bronquitis. "
    "No lo he confirmado.",
    "El diagnóstico podría ser una alergia o lo que la especialista describió como urticaria. "
    "No lo he confirmado.",
])
def test_travel_keeps_confirmed_plan_when_purchase_or_relative_is_unrelated(
    local_policies, declaration,
):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje Internacional. {declaration} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    [citation] = answer.citations
    assert citation.page == 2 and "viaje-internacional-" in citation.source_pdf_relative_path
    assert not calls


@pytest.mark.parametrize("declaration", [
    "Creo que compré el Seguro de Viaje Nacional.",
    "No sé si elegí la póliza de viajes o el plan Nacional.",
    "Creo que compré el Básico.",
    "El diagnóstico podría ser neumonía y el que compré podría ser el plan Nacional. "
    "No lo he confirmado.",
    "El diagnóstico podría ser neumonía y el que contraté podría ser Básico. No lo he confirmado.",
    "El diagnóstico podría ser neumonía y lo que me dieron podría ser otra cosa. "
    "No lo he confirmado.",
    "El diagnóstico podría ser neumonía o lo que el corredor llamó plan Nacional. "
    "No lo he confirmado.",
    "Creo que compré ibuprofeno, pero el que contraté podría ser Básico. No lo he confirmado.",
    "Podría haber contratado el Básico.",
    "No recuerdo cuál contraté.",
    "Viajé sin póliza.",
    "No sé si viajé sin póliza.",
    "No tengo póliza.",
    "No sé si tengo póliza.",
])
def test_travel_preserves_uncertainty_about_policy_and_unresolved_references(
    local_policies, declaration,
):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje Internacional. {declaration} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("statement", [
    "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje.",
    "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje de otra aseguradora.",
    "Tengo el Seguro de Viaje Internacional. No cuento con otra póliza para este viaje.",
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional "
        "ni la que cubre otro viaje.",
        id="c1-otro-viaje-elidido",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional, pero tampoco tengo "
        "otra póliza que cubra otro viaje.",
        id="c1-otro-viaje-con-verbo",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje "
        "ni la tarjeta de embarque.",
        id="c1-objeto-ajeno-coordinado",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje, "
        "pero tampoco la tarjeta de embarque de este viaje.",
        id="c2-complemento-del-objeto-ajeno",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No cuento con una póliza adicional "
        "ni los boletos para este viaje.",
        id="c2-destino-del-objeto-ajeno",
    ),
])
def test_travel_keeps_plan_when_modifier_describes_another_policy(local_policies, statement):
    answer, calls = ask(f"{statement} ¿Qué gastos médicos cubre si me enfermo durante el viaje?")

    [citation] = answer.citations
    assert citation.page == 2 and "viaje-internacional-" in citation.source_pdf_relative_path
    assert not calls


@pytest.mark.parametrize("statement", [
    "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional, pero tampoco la del viaje.",
    "No tengo póliza adicional, pero tampoco la del viaje. Tengo el Seguro de Viaje Internacional.",
    "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional. Tampoco la del viaje.",
    "Tengo el Seguro de Viaje Internacional. No tengo la del viaje, ni una póliza adicional.",
    "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional, pero tampoco tengo "
    "la de este viaje.",
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje, pero tampoco "
        "la póliza que cubre este viaje.",
        id="c1-relativa-explicita",
    ),
    pytest.param(
        "No tengo otra póliza de viaje, pero tampoco la póliza que cubre este viaje. "
        "Tengo el Seguro de Viaje Internacional.",
        id="c1-plan-declarado-despues",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional "
        "pero tampoco la que cubre este viaje.",
        id="c1-relativa-elidida",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje, "
        "pero tampoco cuento con la que cubre este viaje.",
        id="c1-relativa-con-verbo",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje, "
        "pero tampoco la mía.",
        id="c1-posesivo",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje, pero tampoco esa.",
        id="c1-demostrativo",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje, pero tampoco "
        "la tarjeta de embarque ni la póliza que cubre este viaje.",
        id="c1-ajeno-y-aplicable",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje. "
        "Tampoco la que cubre este viaje.",
        id="c1-elipsis-en-enunciado-siguiente",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje ni "
        "la tarjeta de embarque. Tampoco la que cubre este viaje.",
        id="c2-elipsis-despues-de-coordinacion",
    ),
    pytest.param(
        "No cuento con póliza adicional ni el pasaporte ni la tarjeta de embarque. "
        "Tampoco cuento con la que ampara este viaje. Tengo el Seguro de Viaje Internacional.",
        id="c2-elipsis-despues-de-varios-objetos",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje ni "
        "la tarjeta de embarque de este viaje, aunque viajo sin póliza.",
        id="c3-viajo-sin-poliza",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No cuento con póliza adicional, "
        "aunque viajaré sin mi póliza.",
        id="c3-viajare-sin-poliza",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. Me fui de viaje sin póliza.",
        id="c4-me-fui-sin-poliza",
    ),
    pytest.param(
        "No tengo otra póliza de viaje ni la tarjeta de embarque, pero sí tengo el pasaporte. "
        "Tampoco la que cubre este viaje. Tengo el Seguro de Viaje Internacional.",
        id="c3-elipsis-despues-de-afirmar-pasaporte",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional ni "
        "la tarjeta de embarque. Sí tengo el pasaporte. Tampoco la que ampara este viaje.",
        id="c3-pasaporte-en-enunciado-separado",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. No tengo otra póliza de viaje, "
        "pero tampoco la que me dieron.",
        id="c1-relativa-sin-referente-inequivoco",
    ),
])
def test_travel_clarifies_when_ellipsis_denies_the_applicable_policy(local_policies, statement):
    answer, calls = ask(f"{statement} ¿Qué gastos médicos cubre si me enfermo durante el viaje?")

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("statement", [
    pytest.param("El lunes viajé sin póliza.", id="fecha"),
    pytest.param("Compré el boleto y viajé sin póliza.", id="coordinada"),
    pytest.param("Mi amiga es la persona con la que viajé sin póliza.", id="relativa"),
    pytest.param("Ayer yo viajaba sin póliza.", id="c6-imperfecto-temporal"),
    pytest.param("Mi amiga dijo que se quedaba, y yo viajé sin póliza.", id="c6-coordinada-propia"),
    pytest.param("No es falso afirmar que viajé sin póliza.", id="c7-rechazo-negado"),
    pytest.param(
        "Mi amiga dijo que se quedaba, y yo, según ella, viajé sin póliza, y lo confirmo.",
        id="c8-ratificacion",
    ),
])
def test_travel_clarifies_first_person_without_policy(local_policies, statement):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje Internacional. {statement} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


def test_travel_clarifies_ratified_claim_before_a_new_question(local_policies):
    answer, calls = ask(
        "Tengo el Seguro de Viaje Internacional. "
        "Mi amiga dijo que se quedaba, y yo, según ella, viajé sin póliza, y lo confirmo\n"
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("statement", [
    pytest.param("Es incorrecto afirmar que viajé sin póliza.", id="c6-negacion-de-afirmacion"),
    pytest.param(
        "Para mi hermano es falso afirmar que viajé sin póliza.",
        id="c8-no-como-token",
    ),
    pytest.param("Mi amiga dijo ayer que viajé sin póliza.", id="c6-reporte-temporal"),
    pytest.param(
        "Mi amiga dijo que se quedaba, y yo, según ella, viajé sin póliza.",
        id="c7-inciso-atribuido",
    ),
])
def test_travel_keeps_confirmed_plan_when_travel_claim_is_rejected_or_attributed(
    local_policies, statement,
):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje Internacional. {statement} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    [citation] = answer.citations
    assert citation.page == 2 and "viaje-internacional-" in citation.source_pdf_relative_path
    assert not calls


@pytest.mark.parametrize("statement", [
    "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional.",
    "No tengo póliza adicional, pero tengo el Seguro de Viaje Internacional.",
    "Tengo el Seguro de Viaje Internacional, pero no tengo una póliza complementaria.",
    "Tengo el Seguro de Viaje Internacional. No tengo ninguna otra póliza.",
    "Tengo el Seguro de Viaje Internacional. No sé si tengo póliza adicional.",
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. Nunca viajo sin póliza.",
        id="c4-nunca-viajo-sin-poliza",
    ),
    pytest.param(
        "Tengo el Seguro de Viaje Internacional. Me ofrecieron un viaje sin póliza, "
        "pero compré un boleto para este viaje.",
        id="c3-oferta-de-viaje-sin-poliza",
    ),
])
def test_travel_keeps_confirmed_plan_for_supplemental_policy(local_policies, statement):
    answer, calls = ask(f"{statement} ¿Qué gastos médicos cubre si me enfermo durante el viaje?")

    [citation] = answer.citations
    assert citation.page == 2 and "viaje-internacional-" in citation.source_pdf_relative_path
    assert not calls


@pytest.mark.parametrize("statement", [
    "Tengo el Seguro de Viaje Internacional. No tengo ninguna póliza.",
    "No tengo ninguna póliza. Tengo el Seguro de Viaje Internacional.",
    "Tengo el Seguro de Viaje Internacional. No tengo pólizas.",
    "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional ni la del viaje.",
    "Tengo el Seguro de Viaje Internacional. No tengo póliza adicional, pero tampoco tengo "
    "la póliza de ese viaje.",
    "Tengo el Seguro de Viaje Internacional. No cuento con la póliza del viaje, pero no tengo "
    "póliza adicional.",
])
def test_travel_clarifies_when_possession_contradicts_plan(local_policies, statement):
    answer, calls = ask(f"{statement} ¿Qué gastos médicos cubre si me enfermo durante el viaje?")

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize(("plan", "declaration"), [
    ("Internacional", "No recuerdo cuál compré."),
    ("Nacional", "No sé si compré otro."),
    ("Nacional", "No recuerdo cuál compré."),
    ("Internacional", "No sé si compré otro."),
    ("Nacional", "Compré algo ayer. No sé si compré otro."),
    ("Internacional", "Compré el segundo. No recuerdo cuál compré."),
    ("Internacional", "Compré el más barato. No sé si compré otro."),
    ("Nacional", "Compré ayer. No recuerdo cuál compré."),
    ("Nacional", "Compré online. No recuerdo cuál compré."),
    ("Internacional", "Compré casi sin mirar. No recuerdo cuál compré."),
    ("Internacional", "Compré el lunes. No recuerdo cuál compré."),
    ("Internacional", "Compré muy rápido. No recuerdo cuál compré."),
    ("Internacional", "Elegí casi a ciegas. No recuerdo cuál compré."),
    ("Internacional", "Adquirí rápidamente. No sé si compré otro."),
    ("Internacional", "Me ofrecieron por internet. No recuerdo cuál compré."),
    ("Internacional", "Me recomendaron dos veces. No sé si compré otro."),
    ("Internacional", "Me recomendaron dos pólizas. No recuerdo cuál compré."),
    (
        "Internacional",
        "Me ofrecieron la póliza, pero después compré dos pasajes. No recuerdo cuál compré.",
    ),
    (
        "Internacional",
        "Me ofrecieron dos boletos sin póliza y la póliza de viajes, pero después compré dos "
        "pasajes. No recuerdo cuál compré.",
    ),
    (
        "Internacional",
        "Me ofrecieron dos boletos sin póliza que incluían otro seguro, pero después compré dos "
        "pasajes. No recuerdo cuál compré.",
    ),
    ("Internacional", "Me ofrecieron lo mismo. No sé si compré otro."),
    ("Internacional", "Me mostraron dos entradas y compré a ciegas. No recuerdo cuál compré."),
    ("Internacional", "Me ofrecieron el fin de semana por teléfono. No recuerdo cuál compré."),
    ("Internacional", "Me recomendaron la semana pasada por teléfono. No sé si compré otro."),
    ("Internacional", "Compré este fin de semana. No sé si compré otro."),
    ("Internacional", "Compré casi sin mirar porque vi dos entradas. No recuerdo cuál compré."),
    (
        "Internacional",
        "Compré un boleto que vi ayer, pero luego compré a ciegas. No recuerdo cuál compré.",
    ),
    ("Internacional", "Compré un boleto que vi ayer y compré la póliza. No recuerdo cuál compré."),
    ("Internacional", "Compré un pasaje para el tren y compré la póliza. No recuerdo cuál compré."),
    ("Nacional", "Compré un boleto. No sé si compré otra póliza de viajes."),
    (
        "Internacional",
        "Me ofrecieron la póliza por la que pregunté pero después compré dos pasajes. "
        "No recuerdo cuál compré.",
    ),
    (
        "Internacional",
        "Me ofrecieron la póliza por la que pregunté, pero luego compré dos pasajes. "
        "No recuerdo cuál compré.",
    ),
    (
        "Internacional",
        "Me ofrecieron el fin de mes por teléfono. No recuerdo cuál compré. "
        "En concreto, no recuerdo si compré la póliza.",
    ),
    (
        "Internacional",
        "Compré un boleto que vi ayer pero luego compré a ciegas. No recuerdo cuál compré. "
        "En concreto, no recuerdo si compré la póliza.",
    ),
])
def test_travel_clarifies_elided_purchase_with_policy_or_opaque_antecedent(
    local_policies, plan, declaration,
):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje {plan}. {declaration} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert "confirmar Viaje Nacional o Viaje Internacional" in answer.suggested_answer
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize("declaration", [
    "Compré un boleto que vi ayer pero luego compré a ciegas. No recuerdo cuál compré.",
    "Compré un boleto sin póliza que vi ayer pero luego compré a ciegas. No recuerdo cuál compré.",
    "Me ofrecieron el fin de mes por teléfono. No recuerdo cuál compré.",
    "Compré un asiento que vi ayer pero compré. No recuerdo cuál compré.",
    "Me ofrecieron el final del mes por internet. No recuerdo cuál compré.",
])
def test_travel_asks_which_purchase_when_the_latest_object_is_missing(local_policies, declaration):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje Internacional. {declaration} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    assert answer.suggested_answer == (
        "¿La duda es sobre cuál seguro contrataste o sobre otra compra?"
    )
    assert answer.confidence == "low"
    assert not (answer.citations or answer.documentary_basis or calls)


@pytest.mark.parametrize(("plan", "declaration"), [
    ("Internacional", "Compré un pasaje para el tren. No recuerdo cuál compré."),
    ("Nacional", "Compré ibuprofeno en el aeropuerto. No sé si compré otro."),
    ("Nacional", "Compré un asiento de pasillo, pero no recuerdo cuál compré."),
    ("Internacional", "Compré un boleto para el museo y no sé si compré otro."),
    ("Internacional", "Compré el pasaje nacional. No recuerdo cuál compré."),
    ("Internacional", "Compré ayer un pasaje para el tren. No recuerdo cuál compré."),
    ("Nacional", "Compré un bolso. No sé si adquirí otro antes de salir."),
    ("Nacional", "Estaba comparando dos pasajes de tren. No recuerdo cuál compré."),
    ("Internacional", "Respecto al medicamento, no sé si compré otro."),
    ("Internacional", "Me ofrecieron dos pasajes de tren. No recuerdo cuál compré."),
    ("Internacional", "En el aeropuerto me recomendaron dos medicamentos. No sé si compré otro."),
    ("Internacional", "Me mostraron varios asientos de pasillo, pero no recuerdo cuál compré."),
    ("Internacional", "Nos propusieron una entrada al museo. No sé si compré otra."),
    ("Internacional", "Me dieron a elegir entre dos entradas. No recuerdo cuál compré."),
    ("Internacional", "Comparé ayer dos bolsos. No recuerdo cuál compré."),
    ("Internacional", "Elegí rápidamente un asiento. No recuerdo cuál compré."),
    ("Internacional", "Compré un boleto que vi ayer. No recuerdo cuál compré."),
    (
        "Internacional",
        "Me ofrecieron el fin de semana dos pasajes de tren. No recuerdo cuál compré.",
    ),
    (
        "Internacional",
        "Me recomendaron la semana pasada por teléfono dos medicamentos. No sé si compré otro.",
    ),
    ("Internacional", "Compré un boleto que vi y revisé ayer. No recuerdo cuál compré."),
    ("Internacional", "Me ofrecieron dos pasajes, que revisé ayer. No recuerdo cuál compré."),
    ("Internacional", "Compré un boleto que me recomendaron ayer. No sé si compré otro."),
    (
        "Internacional",
        "Compré un boleto que vi ayer pero luego compré dos pasajes. No recuerdo cuál compré.",
    ),
    (
        "Internacional",
        "Me ofrecieron el fin de mes por teléfono dos pasajes. No recuerdo cuál compré.",
    ),
    ("Internacional", "No recuerdo si compré otro boleto."),
    (
        "Internacional",
        "Me ofrecieron dos boletos sin póliza, pero después compré dos pasajes. "
        "No recuerdo cuál compré.",
    ),
    (
        "Internacional",
        "Me ofrecieron dos pasajes pero después compré dos boletos sin póliza. "
        "No recuerdo cuál compré.",
    ),
])
def test_travel_retains_plan_with_express_nonpolicy_object_or_antecedent(
    local_policies, plan, declaration,
):
    answer, calls = ask(
        f"Tengo el Seguro de Viaje {plan}. {declaration} "
        "¿Qué gastos médicos cubre si me enfermo durante el viaje?",
    )

    [citation] = answer.citations
    assert citation.page == 2 and f"viaje-{plan.lower()}-" in citation.source_pdf_relative_path
    assert not calls
