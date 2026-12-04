import json

import pytest

from contracts import RetrievedChunk
from core.mobility_scope import MobilityRequest
from rag import evidence_selection, local_retrieval_rules, mobility_commercial
from rag.physical_citation_pages import RegisteredExcerpt


def _chunk(chunk_id, text, *, source="synthetic", product="synthetic", kind="policy"):
    return RetrievedChunk(
        chunk_id=chunk_id,
        source_pdf_id=source,
        document_name="Synthetic document",
        product=product,
        document_type=kind,
        score=1.0,
        text=text,
    )


@pytest.fixture
def local_rules(tmp_path, monkeypatch):
    path = tmp_path / "synthetic-rules.json"
    path.write_text(json.dumps({
        "planta": {"guide": ["first milestone", "second milestone"]},
        "cosecha": {"notice": "report a mock event"},
        "salud_clasico": {"guide": ["synthetic outpatient passage"]},
        "mobility": {
            "medical_travel/national": {
                "anchors": ["mock travel condition"], "answer": "Synthetic answer",
            },
        },
    }))
    monkeypatch.setattr(local_retrieval_rules, "_RULES_PATH", path)
    return path


@pytest.fixture
def passages(monkeypatch):
    excerpts = {}

    def resolve(chunk):
        return excerpts.get(chunk.chunk_id)

    monkeypatch.setattr(evidence_selection, "resolve_registered_excerpt", resolve)
    monkeypatch.setattr(mobility_commercial, "resolve_registered_excerpt", resolve)
    return excerpts


def test_planta_requires_both_registered_milestones_in_rule_order(local_rules, passages):
    first = _chunk("first", "First milestone")
    second = _chunk("second", "Second milestone")
    passages.update(
        first=RegisteredExcerpt(5, first.text, 0, "Synthetic guide", "Step A"),
        second=RegisteredExcerpt(5, second.text, 0, "Synthetic guide", "Step B"),
    )

    actual = evidence_selection.select_planta_evidence(
        [second, first], document_type="guide", top_k=2,
    )
    assert [projected.text for _, projected in actual] == [first.text, second.text]
    assert evidence_selection.select_planta_evidence(
        [first], document_type="guide", top_k=2,
    ) == []
    assert evidence_selection.select_planta_evidence(
        [first, second], document_type="guide", top_k=1,
    ) == []


def test_cosecha_rejects_a_partial_match_and_accepts_registered_text(local_rules, passages):
    correct = _chunk("correct", "Report a mock event")
    longer = _chunk("longer", "Report a mock event only if a second condition applies")
    for chunk in (correct, longer):
        passages[chunk.chunk_id] = RegisteredExcerpt(8, chunk.text, 0, "Synthetic policy", "Notice")

    assert evidence_selection.select_cosecha_evidence([longer], topic="notice") is None
    _, projected = evidence_selection.select_cosecha_evidence([longer, correct], topic="notice")
    assert projected.text == correct.text and projected.page == 8


def test_salud_requires_the_matched_source_and_physical_page(local_rules, passages):
    text = "Synthetic outpatient passage"
    correct = _chunk(
        "right", text, source="salud__salud-clasico__brochure-salud-clasico",
        product="salud-clasico", kind="guide",
    )
    other = _chunk("other", text, product="salud-clasico", kind="guide")
    passages["right"] = RegisteredExcerpt(3, text, 0, "Synthetic brochure", "Summary")
    passages["other"] = RegisteredExcerpt(2, text, 0, "Another brochure", "Summary")

    candidates = [other, correct]
    assert evidence_selection.select_salud_clasico_evidence(
        candidates, document_type="guide",
    ) is None
    passages["right"] = RegisteredExcerpt(2, text, 0, "Synthetic brochure", "Summary")
    _, projected = evidence_selection.select_salud_clasico_evidence(
        candidates, document_type="guide",
    )
    assert projected.page == 2 and projected.text == text


def test_mobility_requires_a_unique_matched_page(local_rules, passages):
    request = MobilityRequest(topic="medical_travel", policy="national")
    source = "movilidad__viajes__clausulado-viaje-nacional-v1"
    one = _chunk("one", "Mock travel condition", source=source, product="viajes")
    two = _chunk("two", one.text, source=source, product="viajes")
    excerpt = RegisteredExcerpt(2, one.text, 0, "Synthetic plan", "Medical")
    passages.update(one=excerpt, two=excerpt)

    rules = mobility_commercial.load_mobility_passage_rules(request)
    result = mobility_commercial.select_mobility_passages(
        [one], request, top_k=1, local_rule=rules,
    )
    assert result[0][1].text == one.text
    assert mobility_commercial.select_mobility_passages(
        [one, two], request, top_k=2, local_rule=rules,
    ) == []


@pytest.mark.parametrize(
    "contents", [None, "{}", '{"cosecha":{"notice":"["}}', '{"cosecha":{"notice":42}}'],
)
def test_missing_or_invalid_local_rule_never_selects_evidence(local_rules, passages, contents):
    if contents is None:
        local_rules.unlink()
    else:
        local_rules.write_text(contents)
    chunk = _chunk("synthetic", "Report a mock event")
    passages["synthetic"] = RegisteredExcerpt(8, chunk.text, 0, "Synthetic policy", "Notice")

    assert evidence_selection.select_cosecha_evidence([chunk], topic="notice") is None
