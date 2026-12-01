"""Regression checks for document identity and citations in the Gradio handler."""

from __future__ import annotations

import pytest

from core.query_scope import classify_query_scope, parse_proforma_reference


@pytest.mark.parametrize(
    ("query", "codes", "variants"),
    [
        ("Cláusulas de la proforma x – 23 – 456 – 789", {"X-23-456-789"}, set()),
        ("¿Qué cubre el POS de Renta Diaria?", set(), {"POS"}),
        ("Compara Renta Diaria PAS y POS", set(), {"PAS", "POS"}),
        ("Proforma: X-123, ¿qué dice la póliza?", {"X-123"}, set()),
    ],
)
def test_proforma_reference(query, codes, variants):
    reference = parse_proforma_reference(query)
    assert reference is not None
    assert (reference.codes, reference.variants) == (codes, variants)


@pytest.mark.parametrize(
    "question",
    [
        "¿Cuál es la temperatura de Bogotá según la proforma X-23-456-789?",
        "En Renta Diaria POS, ¿cómo se define la fotosíntesis?",
        "¿Qué hora es?",
    ],
)
def test_document_reference_alone_does_not_admit_noninsurance_query(question):
    assert classify_query_scope(question).scope == "unsupported"
