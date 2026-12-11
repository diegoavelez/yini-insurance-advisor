"""The two Salud Clásico questions require their own verified PDF passages."""

import json
from hashlib import sha256

import pytest

from app.ui import format_citations
from contracts import ChunkRecord, RetrievalQuery
from core.config import Settings
from rag import ingestion, local_retrieval_rules, physical_citation_pages

S1 = ("Según el brochure de Salud Clásico, ¿hay red abierta para consulta externa "
      "con médicos y exámenes de laboratorio?")
S1_COVERAGE = S1.replace("¿hay red abierta", "¿hay cobertura de red abierta")
S1_COLON = S1_COVERAGE.replace(", ", ": ", 1)
S2 = ("Según el clausulado de Salud Clásico, ¿entre quiénes debe existir acuerdo "
      "para la atención médica hospitalaria domiciliaria?")
GUIDE = "Ejemplo ficticio: red abierta para consultar médicos y realizar exámenes de laboratorio."
POLICY = (
    "Ejemplo ficticio de atención en casa: se requiere que la persona asegurada, el médico "
    "tratante y SURA estén de acuerdo. Los servicios se prestan en el domicilio con los "
    "profesionales de la red. La disponibilidad depende de la zona de cobertura."
)



@pytest.fixture
def sources(tmp_path, monkeypatch):
    specs = (
        ("brochure-salud-clasico", "brochure salud clasico.pdf", "guide", 2, GUIDE),
        ("clausulado-plan-salud-clasico", "clausulado plan salud clasico.pdf", "policy", 6, POLICY),
    )
    records, documents = [], []
    for slug, filename, kind, page, quote in specs:
        source = f"salud__salud-clasico__{slug}"
        relative = f"SALUD/SALUD CLASICO/{filename}"
        pdf = tmp_path / relative
        pdf.parent.mkdir(parents=True, exist_ok=True)
        pdf.write_bytes(source.encode())
        text = f"Un apartado ajeno a la pregunta.\n\n{quote}"
        record = ChunkRecord(
            chunk_id=f"{source}:v2:0000", chunk_index=0, source_pdf_id=source,
            source_pdf_relative_path=relative, source_pdf_path=relative,
            cleaned_markdown_output_path=f"{slug}.md", document_name=slug,
            section=slug, product="salud-clasico", document_type=kind, text=text,
        )
        start = text.index(quote)
        records.append(record)
        documents.append({
            "source_pdf_id": source, "source_pdf_relative_path": relative,
            "pdf_sha256": sha256(pdf.read_bytes()).hexdigest(),
            "passages": [{
                "chunk_id": record.chunk_id, "text_sha256": sha256(text.encode()).hexdigest(),
                "page": page, "start": start, "end": len(text),
                "preview": {
                    "quote_sha256": sha256(quote.encode()).hexdigest(),
                    "start": 0, "max_chars": 356 if kind == "policy" else 320,
                    "document_name": slug, "section": slug,
                },
            }],
        })
    rules = tmp_path / "synthetic-rules.json"
    rules.write_text(json.dumps({"salud_clasico": {
        "guide": ["red abierta para consultar medicos"],
        "policy": [
            "medico tratante y sura esten de acuerdo",
            "se prestan en el domicilio",
            "depende de la zona de cobertura",
        ],
    }}))
    monkeypatch.setattr(local_retrieval_rules, "_RULES_PATH", rules)
    manifest = tmp_path / "registry.json"
    manifest.write_text(json.dumps({"documents": documents}))
    monkeypatch.setattr(physical_citation_pages, "_PDF_ROOT", tmp_path)
    monkeypatch.setattr(physical_citation_pages, "_MANIFEST_PATH", manifest)
    monkeypatch.setattr(ingestion, "load_local_chunk_corpus", lambda: tuple(records))
    monkeypatch.setattr(ingestion, "ensure_groq_backend_available", lambda: None)
    monkeypatch.setattr(
        ingestion, "ensure_qdrant_backend_available",
        lambda: pytest.fail("Salud Clásico requiere recuperación local"),
    )
    return records


def ask(question, *, completion="Completación inerte.", **filters):
    prompts = []

    def complete(prompt, _settings):
        prompts.append(prompt)
        return completion

    answer = ingestion.generate_grounded_answer(
        RetrievalQuery(query=question, filters=filters),
        settings=Settings(
            _env_file=None, groq_api_key="inert", qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid", app_env="test",
        ),
        completion_generator=complete,
    )
    return answer.response, prompts


@pytest.mark.parametrize(("question", "page", "quote", "kind"), [
    (S1, 2, GUIDE, "guide"), (S1_COVERAGE, 2, GUIDE, "guide"), (S2, 6, POLICY, "policy"),
    (S2.replace("entre quiénes debe existir acuerdo", "quiénes deben estar de acuerdo"),
     6, POLICY, "policy"),
])
def test_salud_clasico_uses_only_the_verified_source(sources, question, page, quote, kind):
    answer, prompts = ask(question)
    [citation] = answer.citations
    assert (citation.page, citation.document_type, citation.quote) == (page, kind, quote)
    visible = format_citations(answer.citations)
    assert f"página: {page}" in visible and f"Vista previa: {quote}" in visible
    [prompt] = prompts
    assert prompt.count("Chunk ID:") == 1 and prompt.endswith(f"Text: {quote}")


@pytest.mark.parametrize(
    ("question", "kind"), [(S1, "guide"), (S1_COVERAGE, "guide"),
                           (S1_COLON, "guide"), (S2, "policy")],
)
def test_salud_clasico_abstains_when_only_the_other_source_is_present(sources, question, kind):
    sources[:] = [row for row in sources if row.document_type != kind]
    answer, prompts = ask(question)
    assert not (answer.citations or answer.documentary_basis or prompts)


@pytest.mark.parametrize("question", [S1, S1_COVERAGE, S1_COLON])
def test_salud_clasico_respects_the_selected_product(sources, question):
    answer, prompts = ask(question, product="auto")
    assert not (answer.citations or answer.documentary_basis or prompts)


@pytest.mark.parametrize("question", [
    "Según el brochure de Salud Clásico, ¿hay cobertura de asistencia en viajes?",
    "Según el brochure de Salud Clásico, ¿qué gastos médicos cubre el seguro de viaje "
    "internacional si me enfermo durante el viaje?",
    "Según el brochure de Salud Clásico, ¿hay cobertura de red abierta "
    "para hospitalización y cirugía?",
    S1_COVERAGE.replace("el brochure", "el clausulado"),
    "Según el brochure de Salud Clásico: ¿hay cobertura de asistencia en viajes?",
    S1_COVERAGE.replace("el brochure", "el clausulado").replace(", ", " ", 1),
    S1_COLON.replace("Clásico:", "Clásico Plus:", 1),
    S1_COLON.removesuffix("?") + " y cuánto reembolsan?",
    S1_COLON.replace(
        "hay cobertura de red abierta", "cuál es el límite de la cobertura de red abierta",
    ),
])
def test_salud_clasico_other_benefits_or_wrong_source_do_not_fall_through(sources, question):
    answer, prompts = ask(question)
    assert not (answer.citations or answer.documentary_basis or prompts)


@pytest.mark.parametrize("separator", [": ", "; ", ". ", " — ", " – ", " - ", " ", "", "\t : \n  "])
@pytest.mark.parametrize(("question", "page", "quote"), [(S1_COVERAGE, 2, GUIDE), (S2, 6, POLICY)])
def test_salud_clasico_keeps_header_and_topic_boundaries_with_common_delimiters(
    sources, separator, question, page, quote,
):
    answer, prompts = ask("  " + question.replace(", ", separator, 1) + "  ")
    [citation] = answer.citations
    assert (citation.page, citation.quote) == (page, quote)
    assert f"Vista previa: {quote}" in format_citations(answer.citations)
    [prompt] = prompts
    assert prompt.count("Chunk ID:") == 1 and prompt.endswith(f"Text: {quote}")


@pytest.mark.parametrize("rule_contents", [None, "{invalid", '{"salud_clasico":{"guide":[]}}'])
def test_salud_clasico_abstains_when_guide_rules_are_unavailable(sources, rule_contents):
    rules = local_retrieval_rules._RULES_PATH
    if rule_contents is None:
        rules.unlink()
    else:
        rules.write_text(rule_contents)

    answer, prompts = ask(S1_COLON)

    assert not answer.citations
    assert not answer.documentary_basis
    assert not prompts



def test_salud_clasico_policy_draft_preserves_agreement_and_territorial_condition(sources):
    incomplete_draft = "El afiliado y el médico deben dar su aprobación."

    guide, _ = ask(S1, completion=incomplete_draft)
    assert guide.suggested_answer == incomplete_draft

    policy, _ = ask(S2, completion=incomplete_draft)
    assert "la persona asegurada, el médico tratante y SURA" in policy.suggested_answer
    assert "zona de cobertura de la red de proveedores" in policy.suggested_answer
    assert "afiliado" not in policy.suggested_answer.lower()
    [citation] = policy.citations
    assert (citation.page, citation.quote) == (6, POLICY)
