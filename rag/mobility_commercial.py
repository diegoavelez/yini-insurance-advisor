"""Select and present the registered passages for commercial Movilidad requests."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

from contracts import RetrievedChunk
from core.mobility_scope import MobilityRequest
from rag.local_retrieval_rules import MobilityPassageRules, load_local_rules
from rag.physical_citation_pages import resolve_registered_excerpt
from rag.term_equivalences import normalize_equivalence_text

_AUTO = "movilidad__autos__clausulado-seguro-de-autos"
_MOTO = "movilidad__motos__clausulado-plan-motos"


@dataclass(frozen=True)
class _EvidenceRule:
    source_id: str
    product: str
    pages: tuple[int, ...]


_RULES = {
    ("deductible", "auto"): _EvidenceRule(
        _AUTO, "auto", (16,),
    ),
    ("tow", "auto"): _EvidenceRule(
        _AUTO, "auto", (36, 37),
    ),
    ("small_events", "moto"): _EvidenceRule(
        _MOTO, "moto", (19, 22),
    ),
    ("medical_travel", "national"): _EvidenceRule(
        "movilidad__viajes__clausulado-viaje-nacional-v1", "viajes",
        (2,),
    ),
    ("medical_travel", "international"): _EvidenceRule(
        "movilidad__viajes__clausulado-viaje-internacional-v1", "viajes",
        (2,),
    ),
}


def load_mobility_passage_rules(request: MobilityRequest) -> MobilityPassageRules | None:
    return load_local_rules().mobility.get(f"{request.topic}/{request.policy}")


def select_mobility_passages(
    chunks: Sequence[RetrievedChunk], request: MobilityRequest, *, top_k: int,
    local_rule: MobilityPassageRules | None,
) -> list[tuple[RetrievedChunk, RetrievedChunk]]:
    """Require all registered passages from one approved policy and their exact page."""

    rule = _RULES.get((request.topic, request.policy))
    if (not rule or local_rule is None or top_k < len(rule.pages)
            or len(local_rule.anchors) != len(rule.pages)):
        return []
    matched = {}
    for chunk in chunks:
        if (chunk.source_pdf_id, chunk.product, chunk.document_type) != (
            rule.source_id, rule.product, "policy",
        ):
            continue
        passage = resolve_registered_excerpt(chunk)
        if not passage or not passage.section or not passage.document_name:
            continue
        text = normalize_equivalence_text(passage.text)
        for page, anchor in zip(rule.pages, local_rule.anchors, strict=True):
            if passage.page != page or anchor not in text:
                continue
            if page in matched:
                return []
            matched[page] = (chunk, chunk.model_copy(update={
                "text": passage.text, "page": passage.page, "section": passage.section,
                "document_name": passage.document_name, "section_path": [passage.section],
                "clause_id": None,
            }))
    if len(matched) != len(rule.pages):
        return []
    return [matched[page] for page in rule.pages]


def _tow_follow_up(question: str) -> list[str]:
    text = normalize_equivalence_text(question)
    follow_up = []
    hired = re.search(
        r"\b(?:(?P<negative>no) (?:lo |la )?)?(?:contrate|contratamos)\b"
        r"[^.!?,;]{0,45}\bpor (?:mi|nuestra) cuenta\b",
        text,
    )
    asked_sura = re.search(
        r"\b(?:(?P<negative>no) (?:lo |la )?)?(?:pedi|solicite|llame)\b"
        r"[^.!?,;]{0,35}\ba sura\b",
        text,
    )
    if hired and not hired["negative"]:
        follow_up.append(
            "Para aplicar esa cláusula, verifica si contabas con consentimiento previo de SURA "
            "o si una fuerza mayor te impidió comunicarte. "
            "La exclusión por competencia se evalúa por separado."
        )
    elif not asked_sura or asked_sura["negative"]:
        follow_up.append("¿La pediste a SURA o la contrataste por tu cuenta?")

    nexus = re.search(
        r"\b(?:con ocasion de|a causa de|por participar en|debido a la participacion)\b",
        text,
    )
    if not nexus:
        follow_up.append(
            "¿La necesidad del remolque surgió por la participación en la competencia?"
        )
    elif re.search(
        r"(?:^|[.!?]\s+)(?:la asistencia|la grua|el remolque) (?:se requirio|se necesito) "
        r"(?:con ocasion de|a causa de) la (?:competencia|participacion(?: en la competencia)?)"
        r"(?:\.|$)",
        text,
    ):
        follow_up.append("En ese supuesto aplica la exclusión por competencia del numeral 5.3.9.")
    return follow_up


def mobility_answer(request: MobilityRequest, question: str, answer: str) -> str:
    return " ".join([answer, *_tow_follow_up(question)]) if request.topic == "tow" else answer
