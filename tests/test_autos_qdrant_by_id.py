"""Exercise verified Autos point reads from the normal query handler."""

import json
import uuid
from hashlib import sha256
from types import SimpleNamespace

import pytest

from app.ui import build_loading_query_handler
from contracts import ChunkRecord
from core.config import Settings
from rag import ingestion, local_retrieval_rules, physical_citation_pages, qdrant_store

SOURCE = "movilidad__autos__clausulado-seguro-de-autos"
DEDUCTIBLE = (
    "En el Seguro de Autos, ¿dónde verifico el deducible que aplica a una "
    "pérdida parcial por daños de mi vehículo?"
)
TOW = (
    "En el Seguro de Autos, ¿aplica el remolque por avería si ya lo solicité "
    "y el servicio se prestaría durante una competencia cronometrada?"
)


@pytest.mark.parametrize("check_compatibility", [True, False])
@pytest.mark.parametrize("supports_option", [True, False])
def test_qdrant_client_passes_only_supported_options(
    monkeypatch, check_compatibility, supports_option,
):
    class LegacyClient:
        def __init__(self, *, url, api_key, **kwargs):
            assert not kwargs
            self.url = url
            self.api_key = api_key

    class CurrentClient(LegacyClient):
        def __init__(self, *, url, api_key, check_compatibility):
            super().__init__(url=url, api_key=api_key)
            self.check_compatibility = check_compatibility

    module = SimpleNamespace(QdrantClient=CurrentClient if supports_option else LegacyClient)
    monkeypatch.setattr(qdrant_store.importlib, "import_module", lambda name: module)
    settings = Settings(_env_file=None, qdrant_url="http://127.0.0.1:6333", qdrant_api_key="inert")

    client = qdrant_store.create_qdrant_client(settings, check_compatibility=check_compatibility)

    assert client.url == settings.qdrant_url
    assert client.api_key == "inert"
    if supports_option:
        assert client.check_compatibility is check_compatibility
    else:
        assert not hasattr(client, "check_compatibility")


def point_id(suffix):
    return str(uuid.uuid5(qdrant_store.QDRANT_POINT_ID_NAMESPACE, f"{SOURCE}:v2:{suffix}"))


@pytest.fixture
def autos_sources(tmp_path, monkeypatch):
    pdf = tmp_path / "autos.pdf"
    pdf.write_bytes(b"Synthetic document for a verified evidence fixture")
    passages = []
    points = {}
    local = []
    for suffix, page, section, anchor in (
        ("0071", 16, "7. Deducible", "caratula por cobertura"),
        ("0154", 36, "5.3.1. Exclusiones de asistencia", "condicion de consentimiento"),
        ("0155", 37, "5.3.9. Exclusiones de asistencia", "nexo con la competencia"),
    ):
        chunk_id = f"{SOURCE}:v2:{suffix}"
        quote = f"Pasaje simulado sobre {anchor}."
        digest = sha256(quote.encode()).hexdigest()
        passages.append({
            "chunk_id": chunk_id, "text_sha256": digest, "page": page,
            "start": 0, "end": len(quote),
            "preview": {"quote_sha256": digest, "start": 0, "document_name": "Autos",
                        "section": section},
        })
        identity = dict(chunk_id=chunk_id, source_pdf_id=SOURCE, source_pdf_relative_path=pdf.name,
                        document_name="SEGURO DE AUTOS", document_type="policy", product="auto",
                        text=quote, chunk_index=int(suffix), chunk_schema_version="v2")
        local.append(ChunkRecord(
            **identity, source_pdf_path=pdf.name, cleaned_markdown_output_path="autos.md",
        ))
        points[point_id(suffix)] = {
            **identity, "page": 999, "section": "Atributos de cita del payload",
        }

    manifest = tmp_path / "registry.json"
    manifest.write_text(json.dumps({"documents": [{
        "source_pdf_id": SOURCE, "source_pdf_relative_path": pdf.name,
        "pdf_sha256": sha256(pdf.read_bytes()).hexdigest(), "passages": passages,
    }]}))
    rules = tmp_path / "rules.json"
    rules.write_text(json.dumps({"mobility": {
        "deductible/auto": {"anchors": ["caratula por cobertura"], "answer": "Revisa la carátula."},
        "tow/auto": {"anchors": ["condicion de consentimiento", "nexo con la competencia"],
                     "answer": "Verifica las dos condiciones de asistencia."},
    }}))
    monkeypatch.setattr(physical_citation_pages, "_MANIFEST_PATH", manifest)
    monkeypatch.setattr(physical_citation_pages, "_PDF_ROOT", tmp_path)
    monkeypatch.setattr(local_retrieval_rules, "_RULES_PATH", rules)
    return points, local


class ReadClient:
    def __init__(self, points, fault=None):
        self.points = points
        self.fault = fault
        self.calls = []
        self.closed = 0

    def retrieve(self, **kwargs):
        self.calls.append(kwargs)
        if self.fault == "transport":
            raise TimeoutError("Synthetic transport failure")
        records = [
            SimpleNamespace(id=key, payload=dict(self.points[key]))
            for key in reversed(kwargs["ids"]) if key in self.points
        ]
        if self.fault == "duplicate":
            records.append(records[0])
        if self.fault == "unexpected":
            records[0].id = point_id("9999")
        if self.fault in {"chunk_id", "product", "source_pdf_id", "text",
                          "document_type", "document_name", "document_version"}:
            records[0].payload[self.fault] = "Untrusted"
        return records

    def close(self):
        self.closed += 1


def forbid(monkeypatch, *names):
    def unexpected(*args, **kwargs):
        pytest.fail("An unapproved retrieval or generation path ran")

    for name in names:
        monkeypatch.setattr(ingestion, name, unexpected)


def submit(question, *, mode=None, product="auto", top_k=5):
    override = {} if mode is None else {"autos_verified_retrieval": mode}
    settings = Settings(
        _env_file=None, app_env="test", groq_api_key="inert", qdrant_api_key="inert",
        qdrant_url="http://localhost:6333", top_k=top_k, **override,
    )
    handler = build_loading_query_handler(settings=settings)
    initial, final = handler(question, product)
    assert initial[:3] == ("", "", "")
    assert final[9] == "No hay errores activos."
    return final


def assert_abstained(final):
    assert final[0] == (
        "No encontré todos los pasajes verificados del seguro para responder la consulta."
    )
    assert final[1] == "No hay citas disponibles."
    assert final[2] == "No hay base documental disponible."
    assert "Degradada" in final[8]


@pytest.mark.parametrize(
    ("question", "suffixes", "pages"),
    [(DEDUCTIBLE, ("0071",), [16]), (TOW, ("0154", "0155"), [36, 37])],
)
def test_autos_handler_reads_only_required_ids_using_registered_pages(
    autos_sources, monkeypatch, question, suffixes, pages,
):
    points, local = autos_sources
    fake = ReadClient(points)
    monkeypatch.delenv("AUTOS_VERIFIED_RETRIEVAL", raising=False)
    monkeypatch.setattr(ingestion, "load_local_chunk_corpus", lambda: tuple(local))
    forbid(
        monkeypatch, "search_qdrant_chunks", "generate_embedding_vector",
        "generate_grounded_completion", "create_qdrant_client",
    )
    baseline = submit(question)
    forbid(monkeypatch, "load_local_chunk_corpus")
    def open_client(settings, *, check_compatibility):
        assert check_compatibility is False
        return fake

    monkeypatch.setattr(ingestion, "create_qdrant_client", open_client)
    final = submit(question, mode="qdrant")
    assert final[:6] == baseline[:6]
    assert [int(line.split("página: ")[1].split()[0])
            for line in final[1].splitlines() if "página: " in line] == pages
    assert "página: 999" not in final[1]
    assert len(fake.calls) == fake.closed == 1
    read = fake.calls[0]
    assert read["collection_name"] == "yini-policies"
    assert read["ids"] == [point_id(suffix) for suffix in suffixes]
    assert read["with_vectors"] is False and read["consistency"] == "all"


@pytest.mark.parametrize(
    ("question", "missing"),
    [(DEDUCTIBLE, "0071"), (TOW, "0154"), (TOW, "0155")],
)
def test_autos_handler_abstains_when_a_required_id_is_missing(
    autos_sources, monkeypatch, question, missing,
):
    points, _ = autos_sources
    del points[point_id(missing)]
    fake = ReadClient(points)
    monkeypatch.setattr(ingestion, "create_qdrant_client", lambda settings, **kwargs: fake)
    forbid(
        monkeypatch, "load_local_chunk_corpus", "search_qdrant_chunks",
        "generate_grounded_completion",
    )
    assert_abstained(submit(question, mode="qdrant"))
    assert len(fake.calls) == fake.closed == 1
    assert point_id(missing) in fake.calls[0]["ids"]


@pytest.mark.parametrize(
    "fault",
    ["transport", "duplicate", "unexpected", "chunk_id", "product", "source_pdf_id",
     "text", "document_type", "document_name", "document_version"],
)
def test_autos_handler_abstains_on_unreliable_qdrant_read(autos_sources, monkeypatch, fault):
    points, _ = autos_sources
    fake = ReadClient(points, fault)
    monkeypatch.setattr(ingestion, "create_qdrant_client", lambda settings, **kwargs: fake)
    forbid(
        monkeypatch, "load_local_chunk_corpus", "search_qdrant_chunks",
        "generate_grounded_completion",
    )
    assert_abstained(submit(TOW, mode="qdrant"))
    assert len(fake.calls) == fake.closed == 1


def test_autos_handler_rejects_numeric_document_version_with_other_tow_point_valid(
    autos_sources, monkeypatch,
):
    points, _ = autos_sources
    points[point_id("0154")]["document_version"] = 2
    points[point_id("0155")]["document_version"] = None
    fake = ReadClient(points)
    monkeypatch.setattr(ingestion, "create_qdrant_client", lambda settings, **kwargs: fake)
    forbid(
        monkeypatch, "load_local_chunk_corpus", "search_qdrant_chunks",
        "generate_grounded_completion",
    )

    final = submit(TOW, mode="qdrant")

    assert_abstained(final)
    assert final[3] == "Baja"
    assert len(fake.calls) == fake.closed == 1
    assert fake.calls[0]["ids"] == [point_id("0154"), point_id("0155")]


def test_autos_handler_skips_point_read_when_scope_is_unresolved_or_top_k_is_too_small(
    autos_sources, monkeypatch,
):
    forbid(
        monkeypatch, "create_qdrant_client", "load_local_chunk_corpus",
        "generate_grounded_completion",
    )
    unclear = submit("¿Cómo sé qué deducible aplica a mi caso?", mode="qdrant", product=None)
    assert "seguro aplicable" in unclear[0]
    assert_abstained(submit(TOW, mode="qdrant", top_k=1))
