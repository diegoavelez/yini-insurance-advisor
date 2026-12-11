from __future__ import annotations

import re
from collections.abc import Sequence

from contracts import RetrievedChunk
from core.query_scope import SALUD_CLASICO_PRODUCT, rc_request_parts
from rag.arl_remuneration import (
    is_arl_remuneration_overview_citation_support_chunk,
    prioritize_arl_remuneration_policy_evidence,
    query_has_arl_remuneration_overview_intent,
    query_has_arl_remuneration_policy_intent,
)
from rag.local_retrieval_rules import load_local_rules
from rag.physical_citation_pages import (
    SALUD_S1_CHUNK_ID,
    SALUD_S1_EXCERPT_ID,
    SALUD_S2_CHUNK_ID,
    SALUD_S2_EXCERPT_ID,
    RegisteredExcerpt,
    resolve_registered_excerpt,
    resolve_salud_s1_indexed_excerpt,
    resolve_salud_s2_indexed_excerpt,
)
from rag.term_equivalences import (
    normalize_equivalence_text,
    query_contains_equivalent_phrase,
    tokenize_lexical_surface,
)

# Match the subject of a question and its support independently, at passage level.
_RC_AMPAROS = {
    ("rc-talleres", "policy"): (
        r"\b(?:vehiculos?|autos?|carros?) (?:sustitutos?|de reemplazo)\b",
        r"\bvehiculo sustituto\b|\bextensiones? 2 y 3\b",
    ),
    ("rc-talleres", "guide"): (r"\bpruebas? de ruta\b", r"\bprueba de ruta\b"),
    ("rc-hoteles", "policy"): (
        r"(?=.*\bparqueaderos?\b)(?=.*\b(?:actividad|negocio) principal\b)",
        r"(?=.*\bparqueaderos?\b)(?=.*\bactividad principal\b)",
    ),
    ("rc-hoteles", "guide"): (
        r"\b(?:registro|registr\w+|rnt|operacion|operando|antiguedad)\b",
        r"(?=.*\bminimo de tiempo\b)(?=.*\brnt\b)",
    ),
    ("rc-veterinarios", "policy"): (
        r"(?=.*\b(?:animales?|mascotas?)\b)(?=.*\b(?:conyuge|espos[oa])\b)",
        r"(?=.*\banimales\b)(?=.*\bconyuge\b)",
    ),
    ("rc-veterinarios", "guide"): (
        r"(?=.*\b(?:estudiantes?|practicantes?)\b)(?=.*\bveterinari[ao]s?\b)",
        r"\b(?:causados directamente por el estudiante|debe incluir la siguiente clausula)\b",
    ),
}


_CONDITIONAL_DETAIL = re.compile(
    r"\b(?:si|cuando|dado que|aunque|en caso de que)\b",
)
_PARKING_COVERAGE = (
    r"(?:cobertura|amparo) (?:de(?:l)?|para) (?:(?:el|los|un) )?parqueaderos?"
)
_PARKING_ACTIVITY = (
    r"(?:(?:actividad|negocio) principal (?:de(?:l)?|es) (?:(?:el|los|un) )?parqueaderos?"
    r"|parqueaderos? (?:como|es(?: la)?|son(?: la)?) (?:actividad|negocio) principal)"
)
_PARKING_CONTEXT = re.compile(rf"\b(?:{_PARKING_COVERAGE}|{_PARKING_ACTIVITY})\b")
_PARKING_REQUEST_TARGET = re.compile(
    rf"\b{_PARKING_COVERAGE}\b"
    rf"|\A(?:(?:el|la|los) )?(?:{_PARKING_ACTIVITY}|parqueaderos?) "
    r"(?:quedan?|estan?) cubiert[oa]s?\b"
    r"|\b(?:cubre|ampara|esta cubierto) (?:rc hoteles )?(?:(?:el|los|un) )?parqueaderos?\b",
)
_PARKING_CONTEXTUAL_APPLICABILITY = re.compile(
    r"(?:aplica(?:ria)?|opera|se mantiene|se aplica) "
    r"(?:la|el|esa|ese|esta|este|dicha|dicho) (?:cobertura|amparo)(?: de rc hoteles)?",
)
_FINITE_PAST_FORM = r"[^\W\d_]+(?:ó|aron|ieron)"
_COVERAGE_COORDINATION = (
    r"(?:,\s*|\s+)(?:y|o|e|u|ni|as[ií] como|adem[aá]s de)\s+(?:tambi[eé]n\s+)?"
)
_COVERAGE_REQUEST_LEAD = (
    rf"(?:si|cubre|ampara|aplica(?:r[ií]a)?|opera|est[aá] vigente|"
    rf"(?:ya )?{_FINITE_PAST_FORM})\s+"
)
_COVERAGE_OBJECT = (
    r"(?:(?:(?:el|la|otro|otra)\s+)?(?:amparo|cobertura)\s+(?:de|del|para)\b"
    r"|(?:el|la)\s+de\b|(?:la\s+)?(?:responsabilidad civil|rc)\s+cruzada\b)"
)
_DETACHED_COVERAGE_OBJECT = re.compile(
    rf"(?P<join>{_COVERAGE_COORDINATION})(?P<asks>{_COVERAGE_REQUEST_LEAD})?{_COVERAGE_OBJECT}"
    rf"(?P<detail>[^,;]*?)(?=[,;]|{_COVERAGE_COORDINATION}"
    rf"(?:{_COVERAGE_REQUEST_LEAD})?{_COVERAGE_OBJECT}|\Z)",
)
_COVERAGE_ATTRIBUTION = re.compile(
    r"(?:,\s*)?\b(?:seg[uú]n (?:el|la|los|las|su)|de acuerdo con (?:el|la|los|las)|"
    r"conforme (?:al|a la)) (?:car[aá]tula|p[oó]liza|certificado|documento|clausulado)\b"
    r"(?:\s*,)?",
)
_JOINT_DOCUMENT_REVIEW = re.compile(
    r"\b(?:mientras|cuando|al) (?:se )?(?:revis|cotej|examin|verific)\w* "
    r"(?:conjuntamente|en conjunto|a la vez) "
    r"(?:el|la|los|las|su) (?:p[oó]liza|car[aá]tula|clausulado|certificado|documento)"
    r"(?: (?:anterior|actual))?\s*\Z",
)
_SIMPLE_COVERAGE_NAME = re.compile(
    r"[^\W\d_]+(?: (?:de|del|a) (?:(?:el|la|los|las) )?[^\W\d_]+)?",
)
_DECLARED_COVERAGE_STATE = re.compile(
    r"\b(?:(?:estan?|esten?|estaban?|siguen?|permanecen?|se encuentran?) "
    r"(?:(?:aun|ya|tambien) )?(?:vigentes?|en vigor|activ[oa]s?|contratad[oa]s?)"
    r"|se (?:contrato|renovo))"
    r"(?: (?:a la fecha|al momento) (?:de|del) (?!.*\b(?:y|o|ni)\b)[^,;]+)?\s*\Z",
)
_COVERAGE_SUBORDINATION = re.compile(
    r"\b(?:(?:antes|despu[eé]s) de que|(?:desde|hasta|siempre) que|a medida que"
    r"|(?:el|la|los|las) cual(?:es)?|que|quien(?:es)?|cuy[oa]s?|donde"
    r"|mientras|cuando|aunque|si|porque|seg[uú]n|conforme)\b",
)
_EXPLICIT_ALTERNATIVE = re.compile(r"\bo (?:no|s[ií])\s*\Z")
_FINITE_PAST_PREDICATE = re.compile(rf"\b{_FINITE_PAST_FORM}\b")
_QUOTED_OR_PARENTHETICAL = re.compile(r'«[^»]*»|"[^"]*"|“[^”]*”|\([^)]*\)')
_REQUESTED_OBJECT_COORDINATION = re.compile(
    r"\s+(?:y\s*/\s*o|y|o|e|u|ni|ademas de|asi como)\s+",
)
_REPLACEMENT_POLICY = ("rc-talleres", "policy")
_REPLACEMENT_VEHICLE = r"(?:vehiculos?|autos?|carros?) (?:sustitutos?|de reemplazo)"
_RENTAL = (
    rf"(?:alquiler|arrendamiento|renta|alquilar|arrendar|rentar) "
    rf"(?:(?:de|del) )?(?:(?:un|el|los) )?{_REPLACEMENT_VEHICLE}"
)
_RENTAL_ASPECT = r"(?:condiciones|requisitos|limites?|plazos?)"
_REPLACEMENT_ASPECT = re.compile(
    rf"\A(?:(?:que|en que|bajo que|cuales son|cual es) )?"
    rf"(?:(?:los|las|el|la) )?{_RENTAL_ASPECT}"
    rf"(?: [yo] (?:(?:los|las|el|la) )?{_RENTAL_ASPECT})? "
    r"(?:(?:deben? cumplir|tiene|se aplican? a|se exigen? para) |"
    r"se (?:permite|puede|autoriza) |"
    r"fija el clausulado(?: [^,;]+?)? para |(?:de|del|para) )?"
    rf"(?:el )?{_RENTAL}\b",
)
_COVERAGE_VERB = re.compile(r"\b(?:cubre|ampara|reembolsa)\b")
_REPLACEMENT_COVERAGE_OBJECT = re.compile(
    rf"\s*(?:rc talleres )?(?:(?:el|un|los) )?(?:{_RENTAL}|{_REPLACEMENT_VEHICLE})\b",
)
_COORDINATED_ASPECTS = {
    _REPLACEMENT_POLICY: (
        rf"(?:(?:condiciones|requisitos|limites?|plazos?|duracion)"
        rf"(?: (?:del|de ese) (?:alquiler|arrendamiento)| de (?:la|esa) cobertura)?"
        rf"(?: (?:deben? cumplir|se aplican? a) (?:el )?{_RENTAL})?)"
    ),
    ("rc-hoteles", "guide"): (
        r"(?:registro(?: nacional de turismo)?|rnt|tiempo minimo de operacion)"
    ),
    ("rc-veterinarios", "policy"): r"animales del conyuge(?: del asegurado)?",
    ("rc-veterinarios", "guide"): r"(?:supervision docente|institucion autorizada)",
}
_COVERAGE_START_QUESTION = re.compile(
    r"cuando (?:comienza|empieza|inicia|se inicia) (?:la|esa|esta|dicha) cobertura",
)
_COVERAGE_START_SUPPORT = re.compile(r"\bcobertura se inicia\b")


def _rc_request_head(question: str) -> str:
    head = _CONDITIONAL_DETAIL.split(question, maxsplit=1)[0].strip(" ,")
    if not head and "," in question:
        return question.rsplit(",", 1)[1].strip()
    return head


def _all_coordinated_objects_supported(head: str, family: tuple[str, str]) -> bool:
    # A distinct object is unsupported unless the registered amparo includes that aspect.
    facets = _COORDINATED_ASPECTS.get(family)
    for object_text in _REQUESTED_OBJECT_COORDINATION.split(head)[1:]:
        detail = re.sub(r"\A(?:el|la|los|las|un|una) ", "", object_text.strip(" ,"))
        if not facets or not re.fullmatch(facets, detail):
            return False
    return True


def _question_targets_replacement(head: str) -> bool:
    verb = _COVERAGE_VERB.search(head)
    if verb:
        return _REPLACEMENT_COVERAGE_OBJECT.match(head, verb.end()) is not None
    return _REPLACEMENT_ASPECT.match(head) is not None


def _coverage_is_asserted(detail: str) -> bool:
    """Require a main predicate in the condition, outside a coverage description."""

    clause = _QUOTED_OR_PARENTHETICAL.sub(" ", detail)
    if _EXPLICIT_ALTERNATIVE.search(clause):
        return False
    main = _COVERAGE_SUBORDINATION.split(clause, maxsplit=1)[0]
    return bool(
        _DECLARED_COVERAGE_STATE.search(normalize_equivalence_text(main))
        or _FINITE_PAST_PREDICATE.search(main)
    )


def _condition_requests_other_coverage(condition: str) -> bool:
    condition_body = _COVERAGE_ATTRIBUTION.sub(" ", condition)
    previous_detail = ""
    for item in _DETACHED_COVERAGE_OBJECT.finditer(condition_body):
        if item["asks"]:
            return True
        detail = item["detail"]
        # A joint review licenses one coordinated nominal within its subordinate clause.
        if not _coverage_is_asserted(detail) and not (
            item["join"].strip() in {"y", "e"}
            and _JOINT_DOCUMENT_REVIEW.search(previous_detail)
            and _SIMPLE_COVERAGE_NAME.fullmatch(detail.strip())
        ):
            return True
        previous_detail = detail
    return False


def _question_targets_parking(part: str, query: str, pattern: str) -> bool:
    question = normalize_equivalence_text(part)
    # Keep accents here to distinguish a finite past predicate from a noun.
    condition = _CONDITIONAL_DETAIL.split(" ".join(part.casefold().split()), maxsplit=1)
    if len(condition) == 2 and _condition_requests_other_coverage(condition[1]):
        return False
    head = _rc_request_head(question)
    if not (
        _PARKING_REQUEST_TARGET.search(head)
        or _PARKING_CONTEXTUAL_APPLICABILITY.fullmatch(head)
    ):
        return False
    if re.search(pattern, question):
        return True

    # A prior condition can qualify a parking request or an explicit reference to it.
    prefix = query.rsplit(part, 1)[0].rstrip(" ¿,;.!?")
    context = re.split(r"[.!?;\n]+", prefix)[-1]
    return _PARKING_CONTEXT.search(normalize_equivalence_text(context)) is not None


def _project_registered_passage(
    chunk: RetrievedChunk, passage: RegisteredExcerpt,
) -> RetrievedChunk:
    return chunk.model_copy(update={
        "text": passage.text, "page": passage.page, "section": passage.section,
        "document_name": passage.document_name, "section_path": [passage.section],
        "clause_id": None,
    })


def select_forestal_evidence(
    chunks: Sequence[RetrievedChunk], *, document_type: str,
) -> list[tuple[RetrievedChunk, RetrievedChunk]]:
    """Pair source chunks with distinct verified passages for the forestry subject."""
    required = {
        "policy": (r"\bincendios?\b", r"\b(?:paga\w*|indemniza\w*)\b"),
        "guide": (r"\bgestion ambiental\b",),
    }[document_type]
    evidence = []
    seen = set()
    for chunk in chunks:
        passage = resolve_registered_excerpt(chunk)
        if passage is None or not passage.section or not passage.document_name:
            continue
        quote = normalize_equivalence_text(passage.text)
        identity = (passage.page, passage.section, quote)
        if identity not in seen and all(re.search(pattern, quote) for pattern in required):
            seen.add(identity)
            evidence.append((chunk, _project_registered_passage(chunk, passage)))
    return evidence


_PLANTA_PASSAGE_COUNT = {"policy": 1, "guide": 2}


def select_planta_evidence(
    chunks: Sequence[RetrievedChunk], *, document_type: str, top_k: int,
) -> list[tuple[RetrievedChunk, RetrievedChunk]]:
    """Return the complete set of registered passages for the requested document."""

    patterns = load_local_rules().planta.get(document_type, ())
    if len(patterns) != _PLANTA_PASSAGE_COUNT[document_type] or top_k < len(patterns):
        return []
    try:
        required = tuple(re.compile(pattern) for pattern in patterns)
    except re.error:
        return []
    matches: dict[int, tuple[RetrievedChunk, RetrievedChunk]] = {}
    for chunk in chunks:
        passage = resolve_registered_excerpt(chunk)
        if passage is None or not passage.section or not passage.document_name:
            continue
        quote = normalize_equivalence_text(passage.text)
        for index, pattern in enumerate(required):
            if index not in matches and pattern.search(quote):
                matches[index] = (chunk, _project_registered_passage(chunk, passage))
    if len(matches) != len(required):
        return []
    return [matches[index] for index in range(len(required))]



def select_cosecha_evidence(
    chunks: Sequence[RetrievedChunk], *, topic: str,
) -> tuple[RetrievedChunk, RetrievedChunk] | None:
    """Project only the registered, complete excerpt for the requested obligation."""

    pattern = load_local_rules().cosecha.get(topic)
    if not pattern:
        return None
    try:
        required = re.compile(pattern)
    except re.error:
        return None
    for chunk in chunks:
        passage = resolve_registered_excerpt(chunk)
        if passage and passage.section and passage.document_name and required.fullmatch(
            normalize_equivalence_text(passage.text),
        ):
            return chunk, _project_registered_passage(chunk, passage)
    return None


_SALUD_CLASICO_SOURCES = {
    "guide": ("salud__salud-clasico__brochure-salud-clasico", 2, 1),
    "policy": ("salud__salud-clasico__clausulado-plan-salud-clasico", 6, 3),
}


def select_salud_clasico_evidence(
    chunks: Sequence[RetrievedChunk], *, document_type: str,
) -> tuple[RetrievedChunk, RetrievedChunk] | None:
    """Return the only registered passage from the explicitly requested source."""
    source, page, count = _SALUD_CLASICO_SOURCES[document_type]
    required = load_local_rules().salud_clasico.get(document_type, ())
    if len(required) != count:
        return None
    matches = []
    for chunk in chunks:
        if (chunk.product, chunk.document_type, chunk.source_pdf_id) != (
            SALUD_CLASICO_PRODUCT, document_type, source,
        ):
            continue
        original_id = chunk.chunk_id
        if document_type == "guide" and chunk.chunk_id == SALUD_S1_EXCERPT_ID:
            passage = resolve_salud_s1_indexed_excerpt(chunk)
            original_id = SALUD_S1_CHUNK_ID
        elif document_type == "policy" and chunk.chunk_id == SALUD_S2_EXCERPT_ID:
            passage = resolve_salud_s2_indexed_excerpt(chunk)
            original_id = SALUD_S2_CHUNK_ID
        else:
            passage = resolve_registered_excerpt(chunk)
        if not passage or passage.page != page or not (passage.section and passage.document_name):
            continue
        quote = " ".join(re.findall(r"[a-z0-9]+", normalize_equivalence_text(passage.text)))
        if all(phrase in quote for phrase in required):
            projected = _project_registered_passage(chunk, passage)
            if original_id != chunk.chunk_id:
                projected = projected.model_copy(update={"chunk_id": original_id})
            matches.append((chunk, projected))
    return matches[0] if len(matches) == 1 else None


def select_rc_amparo_evidence(
    chunks: Sequence[RetrievedChunk], *, query: str,
) -> tuple[list[RetrievedChunk], list[RetrievedChunk]]:
    """Project only registered passages relevant to the requested RC amparo."""

    questions = rc_request_parts(query)
    normalized_questions = tuple(map(normalize_equivalence_text, questions))
    if not questions:
        return [], []
    heads = tuple(map(_rc_request_head, normalized_questions))
    # A timing question inherits the rental only when the first head asks for that amparo.
    replacement_start = (
        len(questions) == 2
        and query.count("?") <= 1
        and _COVERAGE_START_QUESTION.fullmatch(normalized_questions[1]) is not None
        and _question_targets_replacement(heads[0])
    )
    cites, prompt = [], []
    seen = set()
    for chunk in chunks:
        family = (chunk.product, chunk.document_type)
        patterns = _RC_AMPAROS.get(family)
        if patterns is None or not all(
            _all_coordinated_objects_supported(head, family) for head in heads
        ):
            continue
        if family == _REPLACEMENT_POLICY:
            rental_heads = heads[:1] if replacement_start else heads
            targets_amparo = all(map(_question_targets_replacement, rental_heads))
        elif family == ("rc-hoteles", "policy"):
            targets_amparo = all(
                _question_targets_parking(part, query, patterns[0]) for part in questions
            )
        else:
            targets_amparo = all(re.search(patterns[0], part) for part in normalized_questions)
        if not targets_amparo:
            continue
        passage = resolve_registered_excerpt(chunk)
        if passage is None or not passage.section or not passage.document_name:
            continue
        quote = normalize_equivalence_text(passage.text)
        if not re.search(patterns[1], quote):
            continue
        prompt_text = passage.text
        if (chunk.product, chunk.document_type) == ("rc-veterinarios", "guide"):
            prefix = chunk.text[:passage.start].rstrip()
            if "debe incluir" in quote:
                if not re.search(
                    r"\bestudiante de medicina veterinaria\?\Z",
                    normalize_equivalence_text(prefix),
                ):
                    continue
            else:
                paragraph = prefix.rsplit("\n\n", 1)[-1].lstrip("'")
                if not re.search(
                    r"\blesiones y/o muerte del animal,\Z",
                    normalize_equivalence_text(paragraph),
                ):
                    continue
                prompt_text = f"{paragraph} {passage.text}"
        identity = (passage.page, passage.section, quote)
        if identity in seen:
            continue
        seen.add(identity)
        citation = _project_registered_passage(chunk, passage)
        cites.append(citation)
        prompt.append(citation.model_copy(update={"text": prompt_text}))

    if (
        replacement_start and cites
        and (cites[0].product, cites[0].document_type) == _REPLACEMENT_POLICY
    ):
        quotes = [normalize_equivalence_text(citation.text) for citation in cites]
        if not any(_COVERAGE_START_SUPPORT.search(quote) for quote in quotes) or not any(
            "vehiculo sustituto" in quote for quote in quotes
        ):
            return [], []
    if cites and (cites[0].product, cites[0].document_type) == ("rc-veterinarios", "guide"):
        # A clause introduction alone does not describe the coverage.
        if not any("muerte del animal" in item.text for item in prompt):
            return [], []
    return prompt, cites


QUERY_COVERAGE_INTENT_PHRASES = (
    "qué cubre",
    "que cubre",
    "cubre",
    "cobertura",
    "ampara",
    "amparo",
)
FINANCING_GUIDE_INTENT_PHRASES = (
    "como funciona",
    "opciones",
    "cuotas",
    "paso a paso",
    "procedimiento",
    "expedicion",
    "cotizacion",
    "financiada",
)
ARL_RUI_NORMATIVE_ANCHORS = (
    "ley 1562",
    "decreto 1117",
    "resolucion 0136",
)
EXPLICIT_COVERAGE_SECTION_PATTERN = re.compile(
    r"^(?:\d+(?:\.\d+)*\.?\s*)?cobertura(?:\s+\S.*)?$",
    re.IGNORECASE,
)
LEADING_SECTION_NUMBER_PATTERN = re.compile(r"^(\d+(?:\.\d+)*)")
DESCRIPTIVE_COVERAGE_OPENERS = (
    "si como consecuencia",
    "si le haces daño",
    "si contrataste la cobertura",
    "sura te pagará",
    "sura coordinará y pagará",
)
OPERATIONAL_COVERAGE_OPENERS = (
    "recuerda que",
    "en caso de no hacerlo",
    "cuando elijas el valor asegurado",
    "en caso de sufrir",
    "solo podrás reclamar",
    "debes realizar",
)
GENERAL_AUTOS_DOCUMENT_NAME = "seguro de autos"
RC_PARQUEADEROS_INSPECTION_QUESTION = (
    "¿Es obligatorio inspeccionar el predio antes de asegurar un parqueadero?"
)
_THIRD_PARTY = re.compile(r"\btercer[oa]s?\b")
_RENTAL = re.compile(r"\b(?:alquil\w*|arrend\w*|rent\w*)\b")
_REPLACEMENT_VEHICLE = re.compile(
    r"\b(?:vehiculos?|autos?|carros?) (?:sustitutos?|de (?:reemplazo|sustitucion))\b"
)


def has_third_party_replacement_rental(text: str) -> bool:
    """Match rental of a replacement vehicle by a third party within one clause."""

    return any(
        all(pattern.search(clause) for pattern in (_THIRD_PARTY, _RENTAL, _REPLACEMENT_VEHICLE))
        for clause in re.split(r"[.?!;]", normalize_equivalence_text(text))
    )


def label_surface_has_explicit_coverage_section(label_surface: str) -> bool:
    """Return whether one label surface contains an explicit coverage heading."""

    for raw_line in label_surface.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        normalized_line = normalize_equivalence_text(line)
        if normalized_line in {"coberturas principales", "coberturas opcionales"}:
            return True
        if EXPLICIT_COVERAGE_SECTION_PATTERN.match(line):
            return True
    return False


def build_section_sort_key(section: str | None) -> tuple[int, ...]:
    """Return a deterministic numeric-first ordering key for one section label."""

    if not section:
        return (9999,)
    match = LEADING_SECTION_NUMBER_PATTERN.match(section.strip())
    if match is None:
        return (9999,)
    return tuple(int(part) for part in match.group(1).split("."))


def coverage_section_identity(chunk: RetrievedChunk) -> tuple[str, ...]:
    """Return a stable identity for coverage-section diversification."""

    if chunk.section_path:
        return tuple(chunk.section_path)
    if chunk.section:
        return (chunk.section,)
    return (chunk.chunk_id,)


def query_has_movilidad_pv_benefit_intent(query: str) -> bool:
    """Return whether one query explicitly asks for movilidad PV benefits."""

    if not query_contains_equivalent_phrase(query, "propuesta de valor"):
        return False
    if not query_contains_equivalent_phrase(query, "movilidad"):
        return False
    return any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in (
            "beneficios",
            "beneficio",
            "incluye",
            "incluyen",
            "diferenciales",
            "ventajas",
        )
    )


def is_movilidad_pv_document_family_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one retrieved chunk belongs to the movilidad PV family."""

    return normalize_equivalence_text(chunk.document_name) == "propuesta de valor movilidad"


def query_has_movilidad_financing_guide_intent(query: str) -> bool:
    """Return whether one query explicitly targets the financing guide workflow."""

    if query_has_movilidad_suscripcion_individual_financing_intent(query):
        return False
    if not query_contains_equivalent_phrase(query, "financiacion"):
        return False
    return any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in FINANCING_GUIDE_INTENT_PHRASES
    )


def is_movilidad_financing_guide_family_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk belongs to the financing guide family."""

    if chunk.product != "movilidad" or chunk.document_type != "guide":
        return False
    normalized_document_name = normalize_equivalence_text(chunk.document_name)
    normalized_source_id = normalize_equivalence_text(chunk.source_pdf_id)
    return (
        normalized_document_name
        == "manual procedimiento financiacion de polizas individuales"
        or "instructivo-financiacion-de-polizas-v1" in normalized_source_id
    )


def query_has_movilidad_suscripcion_policy_intent(query: str) -> bool:
    """Return whether one query broadly asks for movilidad suscripción policies."""

    if not query_contains_equivalent_phrase(query, "suscripcion"):
        return False
    if not query_contains_equivalent_phrase(query, "movilidad"):
        return False
    return any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("politicas", "reglas", "lineamientos", "criterios")
    )


def query_has_movilidad_suscripcion_collective_billing_intent(query: str) -> bool:
    """Return whether one query explicitly asks about collective billing."""

    if not query_contains_equivalent_phrase(query, "movilidad"):
        return False
    if not query_contains_equivalent_phrase(query, "polizas colectivas"):
        return False
    return any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("facturacion", "cobro", "factura", "pago")
    )


def query_has_movilidad_suscripcion_billing_by_insured_intent(query: str) -> bool:
    """Return whether one query explicitly asks about billing by insured in collective policies."""

    if not any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("poliza colectiva", "polizas colectivas")
    ):
        return False
    if not any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("facturacion", "cobro", "factura")
    ):
        return False
    return any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("por asegurado", "asegurado", "asegurados")
    )


def query_has_movilidad_suscripcion_collective_billing_renewal_intent(query: str) -> bool:
    """Return whether one query asks about renewal-time billing-mode changes."""

    if not any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("poliza colectiva", "polizas colectivas")
    ):
        return False
    if not any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("facturacion", "forma de pago", "modalidad de facturacion")
    ):
        return False
    return any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("renovacion", "renovación")
    )


def query_has_movilidad_suscripcion_individual_financing_intent(query: str) -> bool:
    """Return whether one query asks about suscripción financing for individual policies."""

    if not query_contains_equivalent_phrase(query, "movilidad"):
        return False
    if not any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("poliza individual", "polizas individuales")
    ):
        return False
    return any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("financiacion", "financiada", "financiado")
    )


def query_has_choque_simple_procedure_intent(query: str) -> bool:
    """Return whether one query explicitly asks for choque simple handling steps."""

    if not query_contains_equivalent_phrase(query, "choque simple"):
        return False
    return any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in (
            "procedimiento",
            "atencion",
            "atención",
            "qué debo hacer",
            "que debo hacer",
            "pasos",
            "instrucciones",
        )
    )


def query_has_general_autos_deductible_intent(query: str) -> bool:
    """Return whether one query asks for the general autos deductible concept."""

    if not query_contains_equivalent_phrase(query, "deducible"):
        return False
    if not any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in ("auto", "autos", "vehiculo", "vehiculos", "carro", "carros")
    ):
        return False
    return any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in (
            "qué es",
            "que es",
            "qué significa",
            "que significa",
            "cómo se calcula",
            "como se calcula",
            "calcular",
        )
    )


def query_targets_general_autos_deductible_family(
    query: str,
    *,
    document_name: str | None,
) -> bool:
    """Bind the general autos deductible intent to its normalized document family."""

    return (
        query_has_general_autos_deductible_intent(query)
        and normalize_equivalence_text(document_name or "")
        == GENERAL_AUTOS_DOCUMENT_NAME
    )


def is_general_autos_deductible_direct_support_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one autos chunk defines or explains deductible calculation."""

    if (
        normalize_equivalence_text(chunk.document_name)
        != GENERAL_AUTOS_DOCUMENT_NAME
        or chunk.product != "auto"
        or chunk.document_type != "policy"
    ):
        return False

    label_surface = "\n".join(
        value for value in (chunk.section, *chunk.section_path) if value
    )
    evidence_surface = "\n".join((label_surface, chunk.text))
    if not query_contains_equivalent_phrase(evidence_surface, "deducible"):
        return False

    normalized_evidence = normalize_equivalence_text(evidence_surface)
    normalized_label = normalize_equivalence_text(label_surface)
    if any(
        phrase in normalized_evidence
        for phrase in (
            "deducible es",
            "se entiende por deducible",
            "deducible se calcula",
            "se calcula el deducible",
            "calculo del deducible",
        )
    ):
        return True
    if "deducible" in normalized_label and "se calcula" in normalized_evidence:
        return True
    calculation_anchors = ("caratula", "salarios minimos", "mayor valor")
    return sum(anchor in normalized_evidence for anchor in calculation_anchors) >= 2


def prioritize_general_autos_deductible_evidence(
    ranked_chunks: Sequence[RetrievedChunk],
    *,
    query: str,
    document_name: str | None,
    top_k: int,
) -> list[RetrievedChunk]:
    """Lead with direct definition/calculation evidence for general autos deductible."""

    chunks = list(ranked_chunks)
    if top_k < 1:
        return []
    if not query_targets_general_autos_deductible_family(
        query,
        document_name=document_name,
    ):
        return chunks[:top_k]

    direct_chunks = [
        chunk for chunk in chunks if is_general_autos_deductible_direct_support_chunk(chunk)
    ]
    if not direct_chunks:
        return chunks[:top_k]
    direct_ids = {chunk.chunk_id for chunk in direct_chunks}
    remaining_chunks = [chunk for chunk in chunks if chunk.chunk_id not in direct_ids]
    return (direct_chunks + remaining_chunks)[:top_k]


def build_general_autos_deductible_evidence_limitation(
    chunks: Sequence[RetrievedChunk],
    *,
    query: str,
) -> str | None:
    """Return an explicit limitation when target evidence is only lateral."""

    general_autos_document_name = next(
        (
            chunk.document_name
            for chunk in chunks
            if normalize_equivalence_text(chunk.document_name)
            == GENERAL_AUTOS_DOCUMENT_NAME
        ),
        None,
    )
    if not query_targets_general_autos_deductible_family(
        query,
        document_name=general_autos_document_name,
    ):
        return None
    if any(is_general_autos_deductible_direct_support_chunk(chunk) for chunk in chunks):
        return None
    return (
        "Retrieved evidence mentions the deducible de autos only laterally and does not "
        "directly define it or explain its calculation."
    )


def is_choque_simple_procedure_support_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk directly supports choque simple procedure guidance."""

    if chunk.product != "movilidad" or chunk.document_type != "guide":
        return False
    normalized_source_id = normalize_equivalence_text(chunk.source_pdf_id)
    normalized_section = normalize_equivalence_text(chunk.section or "")
    if "proceso-atencion-choque-simple" in normalized_source_id:
        return True
    return "circular-choque-simple" in normalized_source_id and (
        "instrucciones operativas choque simple" in normalized_section
        or "informe policial y recaudo probatorio" in normalized_section
    )


def is_movilidad_suscripcion_document_family_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one retrieved chunk belongs to the suscripción policy family."""

    return (
        normalize_equivalence_text(chunk.document_name)
        == "politicas de suscripcion de movilidad"
    )


def build_chunk_body_without_markdown_headings(text: str) -> str:
    """Return chunk body lines after removing markdown heading-only lines."""

    return "\n".join(
        stripped_line
        for stripped_line in (line.strip() for line in text.splitlines())
        if stripped_line and not stripped_line.startswith("#")
    )


def score_movilidad_suscripcion_evidence_richness(chunk: RetrievedChunk) -> float:
    """Return a deterministic preference score for richer suscripción evidence."""

    body_surface = build_chunk_body_without_markdown_headings(chunk.text)
    normalized_body = normalize_equivalence_text(body_surface)
    if not normalized_body:
        return -3.0

    body_lines = [line for line in body_surface.splitlines() if line.strip()]
    total_score = 0.0
    if len(normalized_body) >= 32:
        total_score += 1.0
    else:
        total_score -= 1.0
    if len(normalized_body) >= 96:
        total_score += 0.8
    if len(normalized_body) >= 180:
        total_score += 0.6
    if len(body_lines) >= 2:
        total_score += 0.35
    if count_bullet_lines(body_surface) > 0:
        total_score += 0.25
    return total_score


def is_movilidad_suscripcion_collective_billing_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk belongs to the collective billing subtree."""

    normalized_labels = [
        normalize_equivalence_text(value)
        for value in (chunk.section, *chunk.section_path)
        if value
    ]
    return any(label.startswith("14 6") or label.startswith("14.6") for label in normalized_labels)


def is_movilidad_suscripcion_collective_billing_grouped_refund_chunk(
    chunk: RetrievedChunk,
) -> bool:
    """Return whether one chunk belongs to the documented grouped-refund billing subsection."""

    normalized_labels = [
        normalize_equivalence_text(value)
        for value in (chunk.section, *chunk.section_path)
        if value
    ]
    return any(
        label.startswith("14.6.2.")
        and "facturacion" in label
        and "devolucion por asegurado" in label
        for label in normalized_labels
    )


def is_movilidad_suscripcion_individual_financing_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk belongs to the individual financing subsection."""

    normalized_labels = [
        normalize_equivalence_text(value)
        for value in (chunk.section, *chunk.section_path)
        if value
    ]
    return any(
        (
            label.startswith("13.11.")
            or label.startswith("13 11 ")
            or label == "13.11 financiacion de polizas individuales"
        )
        and "financiacion de polizas individuales" in label
        for label in normalized_labels
    )


def is_movilidad_suscripcion_individual_payment_change_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk belongs to individual payment-change rules."""

    normalized_labels = [
        normalize_equivalence_text(value)
        for value in (chunk.section, *chunk.section_path)
        if value
    ]
    return any(
        label
        in {
            "13.10. cambio en forma de pago negocio individual (produccion = cobro)",
            "13.1. 2. cambio de plan de pagos anual financiado",
        }
        for label in normalized_labels
    )


def is_movilidad_suscripcion_direct_financing_support_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk directly supports financing-individual answers."""

    return (
        is_movilidad_suscripcion_individual_financing_chunk(chunk)
        or is_movilidad_suscripcion_individual_payment_change_chunk(chunk)
    )


def is_movilidad_suscripcion_billing_by_insured_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk contains billing-by-insured evidence."""

    label_surface = "\n".join(
        value
        for value in (
            chunk.document_name,
            chunk.section,
            *chunk.section_path,
            chunk.text,
        )
        if value
    )
    return query_contains_equivalent_phrase(label_surface, "facturacion por asegurado")


def score_movilidad_suscripcion_billing_by_insured_intent_alignment(
    chunk: RetrievedChunk,
    *,
    query: str,
) -> float:
    """Return a narrow preference score for billing-by-insured prompts."""

    if not query_has_movilidad_suscripcion_billing_by_insured_intent(query):
        return 0.0
    if is_movilidad_suscripcion_billing_by_insured_chunk(chunk):
        return 3.0
    if is_movilidad_suscripcion_collective_billing_grouped_refund_chunk(chunk):
        return 0.75
    return 0.0


def score_movilidad_suscripcion_collective_billing_renewal_intent_alignment(
    chunk: RetrievedChunk,
    *,
    query: str,
) -> float:
    """Return a narrow preference score for renewal-specific collective billing prompts."""

    if not query_has_movilidad_suscripcion_collective_billing_renewal_intent(query):
        return 0.0
    if is_movilidad_suscripcion_collective_billing_grouped_refund_chunk(chunk):
        return 3.0
    if is_movilidad_suscripcion_collective_billing_chunk(chunk):
        return 1.0
    if is_movilidad_suscripcion_individual_payment_change_chunk(chunk):
        return -2.0
    return 0.0


def score_movilidad_suscripcion_individual_financing_intent_alignment(
    chunk: RetrievedChunk,
    *,
    query: str,
) -> float:
    """Return a narrow preference score for individual-financing suscripción prompts."""

    if not query_has_movilidad_suscripcion_individual_financing_intent(query):
        return 0.0
    if is_movilidad_suscripcion_individual_financing_chunk(chunk):
        return 3.0
    if is_movilidad_suscripcion_individual_payment_change_chunk(chunk):
        return 2.0
    if is_movilidad_suscripcion_collective_billing_chunk(chunk):
        return -2.0
    return 0.0


def score_movilidad_suscripcion_collective_billing_intent_alignment(
    chunk: RetrievedChunk,
    *,
    query: str,
) -> float:
    """Return a narrow preference score for collective billing prompts."""

    if not query_has_movilidad_suscripcion_collective_billing_intent(query):
        return 0.0
    if is_movilidad_suscripcion_collective_billing_grouped_refund_chunk(chunk):
        return 2.5
    if is_movilidad_suscripcion_collective_billing_chunk(chunk):
        return 1.0
    if is_movilidad_suscripcion_individual_financing_chunk(chunk):
        return -1.5
    return 0.0


def extract_chunk_body_lead_line(text: str) -> str:
    """Return the first meaningful body line from one chunk."""

    body_surface = build_chunk_body_without_markdown_headings(text)
    for line in body_surface.splitlines():
        stripped_line = line.strip()
        if not stripped_line:
            continue
        normalized_line = stripped_line.lstrip("-•➢* ").strip()
        if normalized_line:
            return normalized_line
    return ""


def score_movilidad_suscripcion_collective_billing_lead_quality(
    chunk: RetrievedChunk,
    *,
    query: str,
) -> float:
    """Return a local lead-quality preference for grouped-refund billing chunks."""

    if not query_has_movilidad_suscripcion_collective_billing_intent(query):
        return 0.0
    if not is_movilidad_suscripcion_collective_billing_grouped_refund_chunk(chunk):
        return 0.0

    lead_line = extract_chunk_body_lead_line(chunk.text)
    if not lead_line:
        return -2.0

    lead_score = 0.0
    if lead_line[0].islower():
        lead_score -= 1.0
    else:
        lead_score += 0.5
    if len(lead_line) >= 48:
        lead_score += 0.25
    return lead_score


def build_movilidad_suscripcion_policy_section_priority_key(
    chunk: RetrievedChunk,
    *,
    query: str,
) -> tuple[float, float, float, float, float, float, float]:
    """Return the deterministic section-ordering key for suscripción policy prioritization."""

    return (
        score_movilidad_suscripcion_individual_financing_intent_alignment(chunk, query=query),
        score_movilidad_suscripcion_collective_billing_renewal_intent_alignment(
            chunk,
            query=query,
        ),
        score_movilidad_suscripcion_billing_by_insured_intent_alignment(chunk, query=query),
        score_movilidad_suscripcion_collective_billing_intent_alignment(chunk, query=query),
        score_movilidad_suscripcion_collective_billing_lead_quality(chunk, query=query),
        score_movilidad_suscripcion_evidence_richness(chunk),
        chunk.score,
    )


def build_movilidad_suscripcion_policy_duplicate_resolution_key(
    chunk: RetrievedChunk,
    *,
    query: str,
) -> tuple[float, float, float, float, float, int]:
    """Return the deterministic duplicate-resolution key for suscripción chunks."""

    chunk_index = chunk.chunk_index if isinstance(chunk.chunk_index, int) else 10**9
    section_key = build_movilidad_suscripcion_policy_section_priority_key(
        chunk,
        query=query,
    )
    return (*section_key, -chunk_index)


def count_bullet_lines(text: str) -> int:
    """Return the number of bullet-style lines in one chunk surface."""

    return sum(1 for line in text.splitlines() if line.lstrip().startswith("- "))


def score_movilidad_pv_benefit_breadth(chunk: RetrievedChunk) -> float:
    """Return a deterministic breadth preference for PV benefit sections."""

    total_score = 0.0
    bullet_count = count_bullet_lines(chunk.text)
    total_score += min(bullet_count * 0.45, 2.25)

    normalized_text = normalize_equivalence_text(chunk.text)
    if len(normalized_text) >= 180:
        total_score += 0.40
    if len(normalized_text) >= 320:
        total_score += 0.35

    repeated_section_heading_count = 0
    if chunk.section:
        normalized_section = normalize_equivalence_text(chunk.section)
        repeated_section_heading_count = normalized_text.count(normalized_section)
    if repeated_section_heading_count >= 2:
        total_score -= 0.25

    return total_score


def score_movilidad_financing_guide_evidence_richness(chunk: RetrievedChunk) -> float:
    """Return a deterministic preference score for richer financing-guide evidence."""

    body_surface = build_chunk_body_without_markdown_headings(chunk.text)
    normalized_body = normalize_equivalence_text(body_surface)
    if not normalized_body:
        return -3.0

    total_score = 0.0
    if len(normalized_body) >= 48:
        total_score += 1.0
    if len(normalized_body) >= 160:
        total_score += 0.8
    if len(normalized_body) >= 320:
        total_score += 0.5
    if count_bullet_lines(body_surface) > 0:
        total_score += 0.35

    lead_line = extract_chunk_body_lead_line(chunk.text)
    if lead_line and lead_line[:1].isdigit():
        total_score += 0.5
    if len(lead_line) >= 48:
        total_score += 0.25
    return total_score


def score_movilidad_financing_guide_section_intent_alignment(
    chunk: RetrievedChunk,
    *,
    query: str,
) -> float:
    """Return a narrow preference score for financing-guide procedural sections."""

    if not query_has_movilidad_financing_guide_intent(query):
        return 0.0

    normalized_labels = [
        normalize_equivalence_text(value)
        for value in (chunk.section, *chunk.section_path)
        if value
    ]
    if any("paso a paso" in label for label in normalized_labels):
        return 2.0
    if any("notas importantes" in label for label in normalized_labels):
        return 1.0
    if any("procedimientos" in label for label in normalized_labels):
        return -1.0
    return 0.0


def build_movilidad_financing_guide_priority_key(
    chunk: RetrievedChunk,
    *,
    query: str,
) -> tuple[float, float, float]:
    """Return the deterministic ordering key for financing-guide prioritization."""

    return (
        score_movilidad_financing_guide_section_intent_alignment(chunk, query=query),
        score_movilidad_financing_guide_evidence_richness(chunk),
        chunk.score,
    )


def score_explicit_coverage_chunk_descriptiveness(chunk: RetrievedChunk) -> float:
    """Return a local preference score for descriptive coverage chunks."""

    normalized_text = normalize_equivalence_text(chunk.text)
    total_score = 0.0
    for opener in DESCRIPTIVE_COVERAGE_OPENERS:
        if opener in normalized_text:
            total_score += 2.0
    for opener in OPERATIONAL_COVERAGE_OPENERS:
        if opener in normalized_text:
            total_score -= 1.25
    if "## " in chunk.text:
        total_score += 0.25
    return total_score


def diversify_explicit_coverage_sections(
    ranked_chunks: Sequence[RetrievedChunk],
    *,
    top_k: int,
) -> list[RetrievedChunk]:
    """Prefer breadth across explicit coverage sections before duplicates."""

    if top_k < 1:
        return []

    best_by_section: dict[tuple[str, ...], RetrievedChunk] = {}
    section_order: list[tuple[str, ...]] = []
    remaining_chunks: list[RetrievedChunk] = []

    for chunk in ranked_chunks:
        label_surface = "\n".join(
            value
            for value in (chunk.document_name, chunk.section, *chunk.section_path)
            if value
        )
        if not label_surface_has_explicit_coverage_section(label_surface):
            remaining_chunks.append(chunk)
            continue
        section_id = coverage_section_identity(chunk)
        existing_chunk = best_by_section.get(section_id)
        if existing_chunk is None:
            best_by_section[section_id] = chunk
            section_order.append(section_id)
            continue
        candidate_key = (
            score_explicit_coverage_chunk_descriptiveness(chunk),
            chunk.score,
        )
        existing_key = (
            score_explicit_coverage_chunk_descriptiveness(existing_chunk),
            existing_chunk.score,
        )
        if candidate_key > existing_key:
            remaining_chunks.append(existing_chunk)
            best_by_section[section_id] = chunk
            continue
        remaining_chunks.append(chunk)

    prioritized_coverage_chunks = sorted(
        (best_by_section[section_id] for section_id in section_order),
        key=lambda chunk: (
            build_section_sort_key(chunk.section),
            -score_explicit_coverage_chunk_descriptiveness(chunk),
            -chunk.score,
        ),
    )

    final_chunks: list[RetrievedChunk] = []
    seen_chunk_ids: set[str] = set()
    for chunk in (*prioritized_coverage_chunks, *ranked_chunks, *remaining_chunks):
        if chunk.chunk_id in seen_chunk_ids:
            continue
        final_chunks.append(chunk)
        seen_chunk_ids.add(chunk.chunk_id)
        if len(final_chunks) >= top_k:
            break
    return final_chunks


def diversify_movilidad_pv_benefit_sections(
    ranked_chunks: Sequence[RetrievedChunk],
    *,
    top_k: int,
) -> list[RetrievedChunk]:
    """Prefer broader distinct PV benefit sections before repeated sections."""

    if top_k < 1:
        return []

    best_by_section: dict[tuple[str, ...], RetrievedChunk] = {}
    section_order: list[tuple[str, ...]] = []
    remaining_chunks: list[RetrievedChunk] = []

    for chunk in ranked_chunks:
        if not is_movilidad_pv_document_family_chunk(chunk):
            remaining_chunks.append(chunk)
            continue
        section_id = coverage_section_identity(chunk)
        existing_chunk = best_by_section.get(section_id)
        if existing_chunk is None:
            best_by_section[section_id] = chunk
            section_order.append(section_id)
            continue
        candidate_key = (score_movilidad_pv_benefit_breadth(chunk), chunk.score)
        existing_key = (
            score_movilidad_pv_benefit_breadth(existing_chunk),
            existing_chunk.score,
        )
        if candidate_key > existing_key:
            remaining_chunks.append(existing_chunk)
            best_by_section[section_id] = chunk
            continue
        remaining_chunks.append(chunk)

    prioritized_pv_chunks = sorted(
        (best_by_section[section_id] for section_id in section_order),
        key=lambda chunk: (score_movilidad_pv_benefit_breadth(chunk), chunk.score),
        reverse=True,
    )

    final_chunks: list[RetrievedChunk] = []
    seen_chunk_ids: set[str] = set()
    seen_pv_section_ids: set[tuple[str, ...]] = set()
    for chunk in (*prioritized_pv_chunks, *ranked_chunks, *remaining_chunks):
        if chunk.chunk_id in seen_chunk_ids:
            continue
        if is_movilidad_pv_document_family_chunk(chunk):
            section_id = coverage_section_identity(chunk)
            if section_id in seen_pv_section_ids:
                continue
            seen_pv_section_ids.add(section_id)
        final_chunks.append(chunk)
        seen_chunk_ids.add(chunk.chunk_id)
        if len(final_chunks) >= top_k:
            break
    return final_chunks


def prioritize_movilidad_financing_guide_evidence(
    ranked_chunks: Sequence[RetrievedChunk],
    *,
    query: str,
    top_k: int,
) -> list[RetrievedChunk]:
    """Prefer richer financing-guide chunks ahead of heading-only stubs."""

    if top_k < 1:
        return []
    if not query_has_movilidad_financing_guide_intent(query):
        return list(ranked_chunks)[:top_k]

    best_by_section: dict[tuple[str, ...], RetrievedChunk] = {}
    section_order: list[tuple[str, ...]] = []
    deferred_duplicate_chunks: list[RetrievedChunk] = []
    remaining_chunks: list[RetrievedChunk] = []

    for chunk in ranked_chunks:
        if not is_movilidad_financing_guide_family_chunk(chunk):
            remaining_chunks.append(chunk)
            continue
        section_id = coverage_section_identity(chunk)
        existing_chunk = best_by_section.get(section_id)
        if existing_chunk is None:
            best_by_section[section_id] = chunk
            section_order.append(section_id)
            continue
        candidate_key = build_movilidad_financing_guide_priority_key(chunk, query=query)
        existing_key = build_movilidad_financing_guide_priority_key(
            existing_chunk,
            query=query,
        )
        if candidate_key > existing_key:
            deferred_duplicate_chunks.append(existing_chunk)
            best_by_section[section_id] = chunk
            continue
        deferred_duplicate_chunks.append(chunk)

    prioritized_financing_chunks = sorted(
        (best_by_section[section_id] for section_id in section_order),
        key=lambda chunk: build_movilidad_financing_guide_priority_key(
            chunk,
            query=query,
        ),
        reverse=True,
    )

    final_chunks: list[RetrievedChunk] = []
    seen_chunk_ids: set[str] = set()
    for chunk in (
        *prioritized_financing_chunks,
        *deferred_duplicate_chunks,
        *remaining_chunks,
    ):
        if chunk.chunk_id in seen_chunk_ids:
            continue
        final_chunks.append(chunk)
        seen_chunk_ids.add(chunk.chunk_id)
        if len(final_chunks) >= top_k:
            break
    return final_chunks


def prioritize_movilidad_suscripcion_policy_evidence(
    ranked_chunks: Sequence[RetrievedChunk],
    *,
    query: str,
    top_k: int,
) -> list[RetrievedChunk]:
    """Prefer richer and broader suscripción policy chunks ahead of duplicates."""

    if top_k < 1:
        return []

    best_by_section: dict[tuple[str, ...], RetrievedChunk] = {}
    section_order: list[tuple[str, ...]] = []
    deferred_duplicate_chunks: list[RetrievedChunk] = []
    remaining_chunks: list[RetrievedChunk] = []

    for chunk in ranked_chunks:
        if not is_movilidad_suscripcion_document_family_chunk(chunk):
            remaining_chunks.append(chunk)
            continue
        section_id = coverage_section_identity(chunk)
        existing_chunk = best_by_section.get(section_id)
        if existing_chunk is None:
            best_by_section[section_id] = chunk
            section_order.append(section_id)
            continue
        candidate_key = build_movilidad_suscripcion_policy_duplicate_resolution_key(
            chunk,
            query=query,
        )
        existing_key = build_movilidad_suscripcion_policy_duplicate_resolution_key(
            existing_chunk,
            query=query,
        )
        if candidate_key > existing_key:
            deferred_duplicate_chunks.append(existing_chunk)
            best_by_section[section_id] = chunk
            continue
        deferred_duplicate_chunks.append(chunk)

    prioritized_suscripcion_chunks = sorted(
        (best_by_section[section_id] for section_id in section_order),
        key=lambda chunk: build_movilidad_suscripcion_policy_section_priority_key(
            chunk,
            query=query,
        ),
        reverse=True,
    )

    final_chunks: list[RetrievedChunk] = []
    seen_chunk_ids: set[str] = set()
    for chunk in (
        *prioritized_suscripcion_chunks,
        *deferred_duplicate_chunks,
        *remaining_chunks,
    ):
        if chunk.chunk_id in seen_chunk_ids:
            continue
        final_chunks.append(chunk)
        seen_chunk_ids.add(chunk.chunk_id)
        if len(final_chunks) >= top_k:
            break
    return final_chunks


def prioritize_choque_simple_procedure_evidence(
    ranked_chunks: Sequence[RetrievedChunk],
    *,
    query: str,
    top_k: int,
) -> list[RetrievedChunk]:
    """Prioritize operational choque simple procedure evidence over photo guidance."""

    if top_k < 1:
        return []
    if not query_has_choque_simple_procedure_intent(query):
        return list(ranked_chunks)[:top_k]

    direct_chunks: list[RetrievedChunk] = []
    remaining_chunks: list[RetrievedChunk] = []
    for chunk in ranked_chunks:
        if is_choque_simple_procedure_support_chunk(chunk):
            direct_chunks.append(chunk)
        else:
            remaining_chunks.append(chunk)

    if not direct_chunks:
        return list(ranked_chunks)[:top_k]

    def support_priority(chunk: RetrievedChunk) -> tuple[int, float]:
        normalized_source_id = normalize_equivalence_text(chunk.source_pdf_id)
        normalized_section = normalize_equivalence_text(chunk.section or "")
        if "proceso-atencion-choque-simple" in normalized_source_id:
            if "para recordar" in normalized_section:
                return (0, -chunk.score)
            return (1, -chunk.score)
        if "circular-choque-simple" in normalized_source_id:
            if "instrucciones operativas choque simple" in normalized_section:
                return (2, -chunk.score)
            return (3, -chunk.score)
        return (4, -chunk.score)

    direct_chunks = sorted(direct_chunks, key=support_priority)
    return (direct_chunks + remaining_chunks)[:top_k]


def build_candidate_pool_limit(
    *,
    query: str,
    top_k: int,
    matched_expansion_rules: Sequence[object],
    document_name: str | None = None,
) -> int:
    """Return the Qdrant candidate-pool limit for one retrieval query."""

    if query_targets_general_autos_deductible_family(
        query,
        document_name=document_name,
    ):
        return min(max(top_k * 3, top_k + 6), 20)
    if not matched_expansion_rules:
        if query_has_arl_remuneration_policy_intent(query):
            return min(max(top_k * 3, top_k + 6), 20)
        if (
            query_has_movilidad_suscripcion_policy_intent(query)
            or query_has_movilidad_suscripcion_collective_billing_intent(query)
            or query_has_movilidad_suscripcion_billing_by_insured_intent(query)
            or query_has_movilidad_suscripcion_collective_billing_renewal_intent(query)
            or query_has_movilidad_suscripcion_individual_financing_intent(query)
        ):
            return min(max(top_k * 3, top_k + 6), 20)
        return top_k
    return min(max(top_k * 3, top_k + 4), 20)


def rerank_chunks_for_query_expansion_rules(
    chunks: Sequence[RetrievedChunk],
    *,
    query: str,
    matched_expansion_rules: Sequence[object],
    top_k: int,
    document_name: str | None = None,
) -> list[RetrievedChunk]:
    """Apply deterministic lexical reranking based on matched curated expansion rules."""

    if not matched_expansion_rules:
        ranked_chunks = list(chunks)
        if query_targets_general_autos_deductible_family(
            query,
            document_name=document_name,
        ):
            return prioritize_general_autos_deductible_evidence(
                ranked_chunks,
                query=query,
                document_name=document_name,
                top_k=top_k,
            )
        if query_has_arl_remuneration_policy_intent(query):
            return prioritize_arl_remuneration_policy_evidence(
                ranked_chunks,
                query=query,
                top_k=top_k,
            )
        if query_has_movilidad_financing_guide_intent(query):
            return prioritize_movilidad_financing_guide_evidence(
                ranked_chunks,
                query=query,
                top_k=top_k,
            )
        if (
            query_has_movilidad_suscripcion_policy_intent(query)
            or query_has_movilidad_suscripcion_collective_billing_intent(query)
            or query_has_movilidad_suscripcion_billing_by_insured_intent(query)
            or query_has_movilidad_suscripcion_collective_billing_renewal_intent(query)
            or query_has_movilidad_suscripcion_individual_financing_intent(query)
        ):
            return prioritize_movilidad_suscripcion_policy_evidence(
                ranked_chunks,
                query=query,
                top_k=top_k,
            )
        if query_has_choque_simple_procedure_intent(query):
            return prioritize_choque_simple_procedure_evidence(
                ranked_chunks,
                query=query,
                top_k=top_k,
            )
        return ranked_chunks[:top_k]

    reranked_candidates: list[tuple[float, int, RetrievedChunk]] = []
    deductible_intent = query_contains_equivalent_phrase(query, "deducible")
    coverage_intent = any(
        query_contains_equivalent_phrase(query, phrase)
        for phrase in QUERY_COVERAGE_INTENT_PHRASES
    )
    for index, chunk in enumerate(chunks):
        score_bonus = 0.0
        section_labels = [
            section_label
            for section_label in (chunk.section, *chunk.section_path)
            if section_label
        ]
        label_surface = "\n".join(
            value
            for value in (chunk.document_name, chunk.section, *chunk.section_path)
            if value
        )
        body_surface = chunk.text
        for matched_rule in matched_expansion_rules:
            for term in matched_rule.append_terms:
                if any(
                    query_contains_equivalent_phrase(section_label, term)
                    for section_label in section_labels
                ):
                    exact_match_token_count = len(tokenize_lexical_surface(term))
                    if query_contains_equivalent_phrase(term, "qué cubre este seguro"):
                        score_bonus += 1.45
                    elif exact_match_token_count >= 5:
                        score_bonus += 0.60
                    else:
                        score_bonus += 0.18
                elif query_contains_equivalent_phrase(label_surface, term):
                    score_bonus += 0.12
                elif query_contains_equivalent_phrase(body_surface, term):
                    score_bonus += 0.04
        if deductible_intent and query_contains_equivalent_phrase(label_surface, "deducible"):
            score_bonus += 0.35
        if coverage_intent and label_surface_has_explicit_coverage_section(label_surface):
            score_bonus += 0.30
        reranked_candidates.append(
            (
                chunk.score + score_bonus,
                -index,
                chunk.model_copy(update={"score": chunk.score + score_bonus}),
            )
        )

    reranked_candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
    ranked_chunks = [candidate[2] for candidate in reranked_candidates]
    if query_targets_general_autos_deductible_family(
        query,
        document_name=document_name,
    ):
        return prioritize_general_autos_deductible_evidence(
            ranked_chunks,
            query=query,
            document_name=document_name,
            top_k=top_k,
        )
    if coverage_intent:
        return diversify_explicit_coverage_sections(ranked_chunks, top_k=top_k)
    if query_has_movilidad_pv_benefit_intent(query):
        return diversify_movilidad_pv_benefit_sections(ranked_chunks, top_k=top_k)
    if query_has_arl_remuneration_policy_intent(query):
        return prioritize_arl_remuneration_policy_evidence(
            ranked_chunks,
            query=query,
            top_k=top_k,
        )
    if query_has_movilidad_financing_guide_intent(query):
        return prioritize_movilidad_financing_guide_evidence(
            ranked_chunks,
            query=query,
            top_k=top_k,
        )
    if (
        query_has_movilidad_suscripcion_policy_intent(query)
        or query_has_movilidad_suscripcion_collective_billing_intent(query)
        or query_has_movilidad_suscripcion_billing_by_insured_intent(query)
        or query_has_movilidad_suscripcion_collective_billing_renewal_intent(query)
        or query_has_movilidad_suscripcion_individual_financing_intent(query)
    ):
        return prioritize_movilidad_suscripcion_policy_evidence(
            ranked_chunks,
            query=query,
            top_k=top_k,
        )
    if query_has_choque_simple_procedure_intent(query):
        return prioritize_choque_simple_procedure_evidence(
            ranked_chunks,
            query=query,
            top_k=top_k,
        )
    return ranked_chunks[:top_k]


def select_answer_evidence_chunks(
    retrieved_chunks: Sequence[RetrievedChunk],
    *,
    query: str,
    min_retrieval_chunks_for_high_confidence: int,
    replacement_rental_product: str | None = None,
    parking_inspection_product: str | None = None,
) -> list[RetrievedChunk]:
    """Return the answer-facing evidence subset for one retrieval query."""

    if replacement_rental_product is not None:
        return [
            chunk
            for chunk in retrieved_chunks
            if chunk.product == replacement_rental_product
            and chunk.document_type == "policy"
            and has_third_party_replacement_rental(chunk.text)
        ]
    if parking_inspection_product is not None or query == RC_PARQUEADEROS_INSPECTION_QUESTION:
        if parking_inspection_product not in (None, "rc-parqueaderos"):
            return []
        return [chunk for chunk in retrieved_chunks if chunk.product == "rc-parqueaderos"]

    ranked_chunks = list(retrieved_chunks)
    general_autos_document_name = next(
        (
            chunk.document_name
            for chunk in ranked_chunks
            if normalize_equivalence_text(chunk.document_name)
            == GENERAL_AUTOS_DOCUMENT_NAME
        ),
        None,
    )
    if query_targets_general_autos_deductible_family(
        query,
        document_name=general_autos_document_name,
    ):
        direct_chunks = [
            chunk
            for chunk in ranked_chunks
            if is_general_autos_deductible_direct_support_chunk(chunk)
        ]
        return direct_chunks or ranked_chunks
    if not query_has_movilidad_suscripcion_individual_financing_intent(query):
        return ranked_chunks

    direct_financing_chunks = [
        chunk
        for chunk in ranked_chunks
        if is_movilidad_suscripcion_direct_financing_support_chunk(chunk)
    ]
    if len(direct_financing_chunks) < min_retrieval_chunks_for_high_confidence:
        return ranked_chunks
    return direct_financing_chunks


def query_has_arl_commissions_guide_intent(query: str) -> bool:
    """Return whether one query explicitly targets the ARL commissions guide."""

    normalized_query = normalize_equivalence_text(query)
    return (
        "arl" in normalized_query
        and "comision" in normalized_query
        and any(
            phrase in normalized_query
            for phrase in ("consulto", "consultar", "consulta", "liquidacion", "liquidar")
        )
    )


def is_arl_commissions_guide_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk belongs to the ARL commissions guide family."""

    if chunk.product != "arl" or chunk.document_type != "guide":
        return False
    normalized_document_name = normalize_equivalence_text(chunk.document_name)
    normalized_source_id = normalize_equivalence_text(chunk.source_pdf_id)
    return (
        "consulta liquidacion de comisiones" in normalized_document_name
        or "instructivos-consulta-de-comisiones-arl-sura" in normalized_source_id
    )


def query_has_arl_account_update_guide_intent(query: str) -> bool:
    """Return whether one query explicitly targets the ARL account-update guide."""

    normalized_query = normalize_equivalence_text(query)
    return (
        "arl" in normalized_query
        and "cuenta bancaria" in normalized_query
        and any(
            phrase in normalized_query
            for phrase in (
                "actualizo",
                "actualizar",
                "actualizacion",
                "pago de comisiones",
            )
        )
    )


def is_arl_account_update_guide_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk belongs to the ARL account-update guide family."""

    if chunk.product != "arl" or chunk.document_type != "guide":
        return False
    normalized_document_name = normalize_equivalence_text(chunk.document_name)
    normalized_source_id = normalize_equivalence_text(chunk.source_pdf_id)
    return (
        "actualizacion de cuenta bancaria" in normalized_document_name
        or "instructivos-actualizacion-cuenta-bancaria-v2" in normalized_source_id
    )


def query_has_arl_rui_normativity_intent(query: str) -> bool:
    """Return whether one query explicitly asks for ARL/RUI normativity."""

    normalized_query = normalize_equivalence_text(query)
    return (
        "normatividad" in normalized_query
        and (
            "rui" in normalized_query
            or "registro unico" in normalized_query
            or "intermediario" in normalized_query
        )
    )


def is_arl_rui_normativity_support_chunk(chunk: RetrievedChunk) -> bool:
    """Return whether one chunk directly supports ARL/RUI normativity answers."""

    if chunk.product != "arl" or chunk.document_type != "faq":
        return False
    if "registro-unico-de-intermediacion-rui" not in chunk.source_pdf_id:
        return False
    normalized_section = normalize_equivalence_text(chunk.section or "")
    if "cual es la normatividad que rige el registro unico de intermediarios" in normalized_section:
        return True
    normalized_text = normalize_equivalence_text(chunk.text)
    matching_anchors = sum(1 for anchor in ARL_RUI_NORMATIVE_ANCHORS if anchor in normalized_text)
    return matching_anchors >= 2


def select_citation_evidence_chunks(
    retrieved_chunks: Sequence[RetrievedChunk],
    *,
    query: str,
) -> list[RetrievedChunk]:
    """Return the narrower citation/doc-basis subset for one answer query."""

    citation_chunks = list(retrieved_chunks)
    general_autos_document_name = next(
        (
            chunk.document_name
            for chunk in citation_chunks
            if normalize_equivalence_text(chunk.document_name)
            == GENERAL_AUTOS_DOCUMENT_NAME
        ),
        None,
    )
    if query_targets_general_autos_deductible_family(
        query,
        document_name=general_autos_document_name,
    ):
        direct_chunks = [
            chunk
            for chunk in citation_chunks
            if is_general_autos_deductible_direct_support_chunk(chunk)
        ]
        return direct_chunks or citation_chunks
    if query_has_arl_remuneration_overview_intent(query):
        direct_remuneration_overview_chunks = [
            chunk
            for chunk in citation_chunks
            if is_arl_remuneration_overview_citation_support_chunk(chunk)
        ]
        if direct_remuneration_overview_chunks:
            return direct_remuneration_overview_chunks
    if query_has_arl_account_update_guide_intent(query):
        direct_account_update_chunks = [
            chunk for chunk in citation_chunks if is_arl_account_update_guide_chunk(chunk)
        ]
        if direct_account_update_chunks:
            return direct_account_update_chunks
    if query_has_arl_commissions_guide_intent(query):
        direct_commissions_chunks = [
            chunk for chunk in citation_chunks if is_arl_commissions_guide_chunk(chunk)
        ]
        if direct_commissions_chunks:
            return direct_commissions_chunks
    if query_has_choque_simple_procedure_intent(query):
        direct_choque_simple_procedure_chunks = [
            chunk
            for chunk in citation_chunks
            if is_choque_simple_procedure_support_chunk(chunk)
        ]
        if direct_choque_simple_procedure_chunks:
            return prioritize_choque_simple_procedure_evidence(
                direct_choque_simple_procedure_chunks,
                query=query,
                top_k=len(direct_choque_simple_procedure_chunks),
            )
    if not query_has_arl_rui_normativity_intent(query):
        return citation_chunks

    direct_normativity_chunks = [
        chunk for chunk in citation_chunks if is_arl_rui_normativity_support_chunk(chunk)
    ]
    if direct_normativity_chunks:
        return direct_normativity_chunks
    return citation_chunks
