"""Exercise Agrícola Forestal through grounded answers with synthetic sources."""

import json
from hashlib import sha256

import pytest

from contracts import ChunkRecord, RetrievalQuery
from core.config import Settings
from core.query_scope import classify_query_scope
from rag import ingestion, physical_citation_pages

FIRE_QUESTION = (
    "Según la cobertura básica del Seguro Agrícola Forestal, "
    "¿qué valor se paga si un árbol sufre daño material por incendio?"
)


@pytest.fixture
def local_forestry(tmp_path, monkeypatch, request):
    records = []
    registry = []

    def add(source, product, kind, title, section, page, excerpt):
        pdf = tmp_path / f"{source}.pdf"
        pdf.write_bytes(f"PDF sintético {source}".encode())
        text = f"Texto de otro apartado.\n\n{excerpt}\n\nFin del apartado."
        chunk = ChunkRecord(
            chunk_id=f"{source}:v2:0000",
            chunk_index=0,
            chunk_schema_version="v2",
            source_pdf_id=source,
            source_pdf_relative_path=pdf.name,
            source_pdf_path=pdf.name,
            cleaned_markdown_output_path=f"{source}.md",
            document_name=title,
            section=section,
            product=product,
            document_type=kind,
            text=text,
        )
        records.append(chunk)
        start = text.index(excerpt)
        registry.append({
            "source_pdf_id": source,
            "source_pdf_relative_path": pdf.name,
            "pdf_sha256": sha256(pdf.read_bytes()).hexdigest(),
            "passages": [{
                "chunk_id": chunk.chunk_id,
                "text_sha256": sha256(text.encode()).hexdigest(),
                "page": page,
                "start": start,
                "end": start + len(excerpt),
                "preview": {
                    "quote_sha256": sha256(excerpt.encode()).hexdigest(),
                    "start": 0,
                    "document_name": title,
                    "section": section,
                },
            }],
        })

    fire = getattr(
        request, "param",
        "La aseguradora indemniza los daños por incendio hasta 800 unidades por árbol.",
    )
    add("condiciones", "agricola-forestal", "policy", "Póliza local", "Sección I", 9, fire)
    add(
        "ficha", "agricola-forestal", "guide", "Ficha local", "Servicios de gestión", 8,
        "Gestión ambiental: taller de restauración de suelos.",
    )
    add("otros-danos", "bovino", "policy", "Otra póliza", "Sección I", 2, fire)
    manifest = tmp_path / "registry.json"
    manifest.write_text(json.dumps({"documents": registry}))
    monkeypatch.setattr(physical_citation_pages, "_PDF_ROOT", tmp_path)
    monkeypatch.setattr(physical_citation_pages, "_MANIFEST_PATH", manifest)
    monkeypatch.setattr(ingestion, "load_local_chunk_corpus", lambda: tuple(records))
    monkeypatch.setattr(ingestion, "ensure_qdrant_backend_available", lambda: None)
    monkeypatch.setattr(ingestion, "create_qdrant_client", lambda *_: object())
    monkeypatch.setattr(ingestion, "generate_embedding_vector", lambda *_: [0.0])
    monkeypatch.setattr(ingestion, "search_qdrant_chunks", lambda **_: [])
    monkeypatch.setattr(ingestion, "ensure_groq_backend_available", lambda: None)
    return tmp_path


def ask(question, **filters):
    inputs = []

    def complete(prompt, _settings):
        inputs.append(prompt)
        return "Completación de prueba."

    answer = ingestion.generate_grounded_answer(
        RetrievalQuery(query=question, filters=filters, top_k=1),
        settings=Settings(
            _env_file=None, groq_api_key="inert", qdrant_api_key="inert",
            qdrant_url="http://127.0.0.1.invalid", app_env="test",
        ),
        completion_generator=complete,
    )
    return answer.response, inputs


def test_forestal_fire_uses_just_verified_policy(local_forestry):
    response, inputs = ask(FIRE_QUESTION)

    [citation] = response.citations
    assert (citation.source_pdf_relative_path, citation.page, citation.section) == (
        "condiciones.pdf", 9, "Sección I",
    )
    assert citation.quote == (
        "La aseguradora indemniza los daños por incendio hasta 800 unidades por árbol."
    )
    [prompt] = inputs
    assert prompt.split("\n\nEvidence:\n")[1] == (
        "Chunk ID: condiciones:v2:0000\nDocument: Póliza local\n"
        f"Section: Sección I\nText: {citation.quote}"
    )


def test_forestal_environmental_service_uses_just_verified_sheet(local_forestry):
    response, inputs = ask(
        "¿Qué servicio de gestión ambiental presenta la ficha comercial para clientes "
        "del Seguro Agrícola Forestal?"
    )

    [citation] = response.citations
    assert (citation.source_pdf_relative_path, citation.page, citation.section) == (
        "ficha.pdf", 8, "Servicios de gestión",
    )
    assert citation.quote == "Gestión ambiental: taller de restauración de suelos."
    [prompt] = inputs
    assert prompt.split("\n\nEvidence:\n")[1] == (
        "Chunk ID: ficha:v2:0000\nDocument: Ficha local\n"
        f"Section: Servicios de gestión\nText: {citation.quote}"
    )


@pytest.mark.parametrize(
    ("question", "source"),
    (
        ("Para el Seguro Agrícola Forestal, ¿cuánto se paga por un incendio?", "condiciones.pdf"),
        (
            "¿Qué taller ambiental ofrece el Seguro Agrícola Forestal?",
            "ficha.pdf",
        ),
        (
            "Según la póliza del Seguro Agrícola Forestal, ¿cuál es la indemnización por incendio?",
            "condiciones.pdf",
        ),
        (
            "Según la ficha comercial del Seguro Agrícola Forestal, "
            "¿qué taller ambiental se ofrece a sus clientes?",
            "ficha.pdf",
        ),
        (
            "En el Seguro Agrícola Forestal, ¿está cubierto el daño material "
            "por incendio de un árbol?",
            "condiciones.pdf",
        ),
        (
            "¿Qué servicio de gestión ambiental ofrece a sus clientes el Seguro Agrícola Forestal?",
            "ficha.pdf",
        ),
        (
            "¿Cuál es la indemnización por incendio según la póliza del Seguro Agrícola Forestal "
            "si no se ha emitido ningún anexo?",
            "condiciones.pdf",
        ),
        (
            "Si no se ha emitido ningún anexo, ¿cuál es la indemnización por incendio "
            "según la póliza del Seguro Agrícola Forestal?",
            "condiciones.pdf",
        ),
        (
            "Según la póliza del Seguro Agrícola Forestal, "
            "¿cuánto se paga por un incendio si no se ha emitido un anexo?",
            "condiciones.pdf",
        ),
        (
            "¿Cuál es la indemnización por incendio de acuerdo con la póliza del Seguro "
            "Agrícola Forestal si no se ha emitido ningún anexo?",
            "condiciones.pdf",
        ),
        (
            "De acuerdo con la póliza del Seguro Agrícola Forestal, ¿cuánto se paga por "
            "incendio si no se ha emitido ningún anexo?",
            "condiciones.pdf",
        ),
        (
            "¿Cuál es la indemnización por incendio con la póliza del Seguro "
            "Agrícola Forestal si no se ha emitido ningún anexo?",
            "condiciones.pdf",
        ),
        (
            "Si no se ha emitido ningún anexo, ¿cuánto se paga por incendio de acuerdo "
            "con la póliza del Seguro Agrícola Forestal?",
            "condiciones.pdf",
        ),
    ),
)
def test_forestal_documentary_variants_use_the_same_source(local_forestry, question, source):
    response, inputs = ask(question)

    assert [citation.source_pdf_relative_path for citation in response.citations] == [source]
    assert len(inputs) == 1


@pytest.mark.parametrize(
    "question",
    (
        "¿Qué medidas ambientales exige la autoridad a clientes del Seguro Agrícola Forestal?",
        "¿Qué taller ambiental ofrece la alcaldía?",
        "¿Dónde puedo estudiar gestión ambiental para el Seguro Agrícola Forestal?",
        "¿Qué deducible tengo en un curso de gestión ambiental del Seguro Agrícola Forestal?",
        "El Seguro Agrícola Forestal no corresponde a este caso. ¿Qué cubre un incendio?",
    ),
)
def test_unrelated_or_excluded_forestal_queries_have_unsupported_scope(question):
    assert classify_query_scope(question).scope == "unsupported"


@pytest.mark.parametrize(
    ("question", "filters"),
    (
        (FIRE_QUESTION, {"product": "auto"}),
        (FIRE_QUESTION, {"document_type": "guide"}),
        (
            "Según la ficha comercial del Seguro Agrícola Forestal, ¿cuánto se paga por incendio?",
            {},
        ),
        (
            "Según el clausulado del Seguro Agrícola Forestal, ¿qué taller ambiental se ofrece?",
            {},
        ),
    ),
)
def test_forestal_conflicting_document_or_product_yields_no_evidence(
    local_forestry, question, filters,
):
    response, inputs = ask(question, **filters)

    assert not response.citations
    assert not inputs


def test_forestal_cannot_complete_without_a_verified_pdf(local_forestry):
    (local_forestry / "condiciones.pdf").write_bytes(b"PDF cambiado")

    response, inputs = ask(FIRE_QUESTION)

    assert not response.citations
    assert not inputs


@pytest.mark.parametrize(
    "question",
    (
        "Para el Seguro Agrícola Forestal, ¿qué cubre por incendio la póliza de Bovino y Bufalino?",
        "Según el anexo del Seguro Agrícola Forestal, ¿cuánto se paga por incendio?",
        "¿Qué taller ambiental ofrece la alcaldía a clientes del Seguro Agrícola Forestal?",
        "¿Qué exclusiones tiene la cobertura por incendio de un árbol "
        "del Seguro Agrícola Forestal?",
        "Para el Seguro Agrícola Forestal, ¿qué cubre por incendio el clausulado de Bovino?",
        "Para el Seguro Agrícola Forestal, usa el anexo. ¿Cuánto se paga por incendio?",
        "¿Qué taller ambiental ofrece la ficha comercial de la alcaldía a clientes "
        "del Seguro Agrícola Forestal?",
        "¿Qué taller ambiental se ofrece por la alcaldía a clientes del Seguro Agrícola Forestal?",
        "Según la póliza del Seguro Agrícola Forestal, ¿qué taller ambiental se ofrece?",
        "¿Qué deducible tiene la cobertura por incendio del Seguro Agrícola Forestal?",
        "En el Seguro Agrícola Forestal, ¿está excluido el daño material "
        "por incendio de un árbol?",
        "En el Seguro Agrícola Forestal, ¿está cubierto el daño material por granizo de un árbol?",
        "En el Seguro Agrícola Forestal, ¿está cubierto el daño material "
        "por incendio e inundación de un árbol?",
        "En el Seguro Agrícola Forestal, ¿qué servicio de gestión ambiental "
        "ofrece a sus clientes la alcaldía?",
        "Según el anexo del Seguro Agrícola Forestal, ¿cuál es la indemnización "
        "por incendio si no se ha emitido ningún anexo?",
    ),
)
def test_forestal_abstains_from_incompatible_source_or_intent(local_forestry, question):
    response, inputs = ask(question)

    assert not response.citations
    assert not inputs


@pytest.mark.parametrize(
    "local_forestry",
    ("El aviso de incendio debe presentarse por escrito.",),
    indirect=True,
)
def test_forestal_fire_amount_needs_verified_payment_evidence(local_forestry):
    response, inputs = ask(FIRE_QUESTION)

    assert not response.citations
    assert not inputs


@pytest.mark.parametrize(
    "question",
    (
        "¿Cuál es la indemnización por incendio según la póliza del Seguro Agrícola Forestal "
        "si no se ha emitido ningún anexo que incorpore el predio siniestrado?",
        "¿Cuál es la indemnización por incendio según la póliza del Seguro Agrícola Forestal "
        "si no se ha emitido ningún anexo que amplíe la cobertura?",
        "¿Cuál es la indemnización por incendio según la póliza del Seguro Agrícola Forestal "
        "para un predio que no figura en la póliza si no se ha emitido ningún anexo?",
        "El predio no figura en la póliza. ¿Cuál es la indemnización por incendio "
        "según la póliza del Seguro Agrícola Forestal si no se ha emitido ningún anexo?",
        "¿Cuál es la indemnización por incendio e inundación según la póliza del Seguro "
        "Agrícola Forestal si no se ha emitido ningún anexo?",
        "¿Cuál es la indemnización por incendio de acuerdo con la póliza del Seguro "
        "Agrícola Forestal si no se ha emitido ningún anexo que incorpore el predio siniestrado?",
        "¿Cuál es la indemnización por incendio de acuerdo con la póliza del Seguro "
        "Agrícola Forestal y su ficha comercial si no se ha emitido ningún anexo?",
        "De acuerdo con la póliza del Seguro Agrícola Forestal, usa el anexo. "
        "¿Cuánto se paga por incendio si no se ha emitido ningún anexo?",
        "¿Cuál es la indemnización por incendio e inundación de acuerdo con la póliza "
        "del Seguro Agrícola Forestal si no se ha emitido ningún anexo?",
    ),
)
def test_forestal_abstains_when_annex_question_requires_more_than_basic_payment(
    local_forestry, question,
):
    response, inputs = ask(question)

    assert not response.citations
    assert not inputs


@pytest.mark.parametrize(
    ("source", "supported"),
    (
        ("Consulta la póliza del Seguro Agrícola Forestal", True),
        ("Consulta una póliza del Seguro Agrícola Forestal", True),
        ("Consulta póliza del Seguro Agrícola Forestal", True),
        ("Para el Seguro Agrícola Forestal", True),
        ("Consulta las pólizas del Seguro Agrícola Forestal", False),
        ("Consulta pólizas del Seguro Agrícola Forestal", False),
        ("Consulta las póliza del Seguro Agrícola Forestal", False),
        ("Consulta la pólizas del Seguro Agrícola Forestal", False),
        ("En el póliza Agrícola Forestal", False),
        ("Consulta dos pólizas del Seguro Agrícola Forestal", False),
        ("Consulta varias pólizas del Seguro Agrícola Forestal", False),
        ("Consulta la póliza del Seguro Agrícola Forestal y otra póliza", False),
    ),
)
def test_forestal_unissued_annex_requires_one_unambiguous_policy(
    local_forestry, source, supported,
):
    response, inputs = ask(
        f"{source}, ¿cuánto se paga por incendio si no se ha emitido ningún anexo?"
    )

    sources = [citation.source_pdf_relative_path for citation in response.citations]
    assert sources == (["condiciones.pdf"] if supported else [])
    assert len(inputs) == int(supported)
