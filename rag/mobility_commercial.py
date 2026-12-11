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
    qdrant_chunk_ids: tuple[str, ...] = ()


_RULES = {
    ("deductible", "auto"): _EvidenceRule(
        _AUTO, "auto", (16,), (f"{_AUTO}:v2:0071",),
    ),
    ("tow", "auto"): _EvidenceRule(
        _AUTO, "auto", (36, 37), (f"{_AUTO}:v2:0154", f"{_AUTO}:v2:0155"),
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


def verified_qdrant_chunk_ids(request: MobilityRequest) -> tuple[str, ...]:
    """Return the approved Autos fragments available for an exact point read."""

    rule = _RULES.get((request.topic, request.policy))
    return rule.qdrant_chunk_ids if rule else ()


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


_TOW_SUBJECT = r"(?:(?:mi|la|el) (?:asegurad[oa]|cliente)|la persona asegurada) "
_TOW_SURA_REQUEST = re.compile(
    rf"^(?:(?:ya )?(?:(?:la|lo) )?(?:pedi|solicite|llame)|"
    rf"{_TOW_SUBJECT}(?:pidio|solicito))"
    r"(?: (?:una|la|el) (?:grua|remolque|asistencia))? a sura"
    r"(?: para (?:mi|su) auto)?"
    r"(?: (?:durante una competencia|despues de una averia en una competencia))?$"
)
_TOW_SELF_HIRE = re.compile(
    rf"^(?:(?:ya )?(?:(?:la|lo) )?(?:contrate|contratamos)|"
    rf"{_TOW_SUBJECT}contrato)"
    r"(?: (?:una|la|el) (?:grua|remolque|asistencia))? por (?:mi|nuestra|su) cuenta"
    r"(?: (?:con|sin) (?:consentimiento|autorizacion) previ[oa]"
    r"(?: (?:de sura|del organizador de la competencia))?)?$"
)
_TOW_NEXUS = re.compile(
    r"^(?:la asistencia|la grua|el remolque) (?:(?P<negative>no) )?"
    r"(?:se requirio|se necesito) (?:con ocasion de|a causa de) "
    r"la (?:competencia|participacion(?: en la competencia)?)$"
)
_TOW_HEDGE = (
    r"quizas?|tal vez|posiblemente|probablemente|supuestamente|presuntamente|"
    r"al parecer|segun parece|por lo visto|aparentemente|sin confirmar|no confirmado"
)
_TOW_UNRESOLVED = re.compile(
    rf"\b(?:{_TOW_HEDGE}|o|no se si|no sabemos si|no sabe si|"
    r"no estoy segur[oa]|no esta segur[oa]|creo que|puede que|en caso de|si)\b"
)
_TOW_AUTO_PREAMBLE = re.compile(r"^en el seguro de autos[ ,]+")
_TOW_GENERAL_CAUSAL_QUESTION = re.compile(
    r"^se excluye la (?:grua|asistencia) en el seguro de autos "
    r"si (?:fue solicitada|se requirio) por participar en (?:una|la) (?:carrera|competencia)$"
)
_TOW_HYPOTHETICAL_SELF_HIRE = re.compile(
    r"^si (?P<scenario>[^,]+), (?:que (?:debo|puedo) verificar)\?$"
)


_TOW_POSSIBLE_BOUNDARY = re.compile(r"[;,]\s*|\s+(?:y|pero)\s+")
_TOW_UNCERTAIN_CLAUSE = re.compile(r"^no (?:se|sabe|sabemos) si ")


def _tow_fact_kind(clause: str) -> str | None:
    clause = _TOW_UNCERTAIN_CLAUSE.sub("", clause)
    if _TOW_NEXUS.fullmatch(clause):
        return "nexo"
    if _TOW_SURA_REQUEST.fullmatch(clause) or _TOW_SELF_HIRE.fullmatch(clause):
        return "contratacion"
    return None


def _tow_statements(sentences: list[str]) -> list[str]:
    """Only separate clauses when both sides supply evidence about different facts.

    Keep other continuations with their clause. Unknown wording, a qualifier with
    any complement, or an ambiguous alternative therefore cannot confirm a fact.
    """
    statements = []
    for sentence in sentences:
        if sentence.endswith("?"):
            continue
        text = _TOW_AUTO_PREAMBLE.sub("", sentence.strip(" .!"))
        start = 0
        kind = None
        for boundary in _TOW_POSSIBLE_BOUNDARY.finditer(text):
            left = text[start:boundary.start()].strip()
            if kind is None:
                kind = _tow_fact_kind(left)
            right = text[boundary.end():].removeprefix("y ").removeprefix("pero ")
            heads = _TOW_POSSIBLE_BOUNDARY.split(right, maxsplit=2)
            next_kind = _tow_fact_kind(heads[0].strip())
            if boundary.group().startswith(";") and len(heads) > 1 and not next_kind:
                # After a semicolon an introductory qualifier belongs to the next clause.
                # At a comma it could qualify the previous clause, so keep it attached.
                if _TOW_UNRESOLVED.search(heads[0]):
                    next_kind = _tow_fact_kind(heads[1].strip())
            if kind and next_kind and kind != next_kind:
                statements.append(left)
                start = len(text) - len(right)
                kind = next_kind
        statements.append(text[start:].strip())
    return [statement for statement in statements if not _TOW_UNRESOLVED.search(statement)]


def tow_follow_up(question: str) -> list[str]:
    text = normalize_equivalence_text(question)
    sentences = re.findall(r"[^.!?]+[.!?]?", text)
    statements = _tow_statements(sentences)
    asked_sura = any(_TOW_SURA_REQUEST.fullmatch(statement) for statement in statements)
    hired = any(_TOW_SELF_HIRE.fullmatch(statement) for statement in statements)
    hypothetical_hire = any(
        (scenario := _TOW_HYPOTHETICAL_SELF_HIRE.fullmatch(sentence.strip())) is not None
        and not _TOW_UNRESOLVED.search(scenario["scenario"])
        and _TOW_SELF_HIRE.fullmatch(scenario["scenario"]) is not None
        for sentence in sentences
    )

    follow_up = []
    if not asked_sura and (hired or hypothetical_hire):
        follow_up.append(
            "Para aplicar esa cláusula, verifica si contabas con consentimiento previo de SURA "
            "o si una fuerza mayor te impidió comunicarte. "
            "La exclusión por competencia se evalúa por separado."
        )
    elif asked_sura == hired:
        follow_up.append("¿La pediste a SURA o la contrataste por tu cuenta?")

    nexus = {
        bool(match["negative"])
        for statement in statements
        if (match := _TOW_NEXUS.fullmatch(statement))
    }
    if nexus == {False}:
        follow_up.append("En ese supuesto aplica la exclusión por competencia del numeral 5.3.9.")
    elif nexus != {True} and not _TOW_GENERAL_CAUSAL_QUESTION.fullmatch(text.rstrip("?")):
        follow_up.append(
            "¿La necesidad del remolque surgió por la participación en la competencia?"
        )
    return follow_up
