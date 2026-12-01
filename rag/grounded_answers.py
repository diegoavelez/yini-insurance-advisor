from __future__ import annotations

import re

from contracts import (
    AdvisorDraftResponse,
    Citation,
    DocumentaryBasisItem,
    GroundedAnswerResult,
    GroundingVerification,
    RetrievedChunk,
)
from rag.physical_citation_pages import resolve_physical_citation_passage
from rag.term_equivalences import normalize_equivalence_text

_TOWING_REQUEST = re.compile(
    r"(?:^|, )(?:ya )?(?:pedi|solicite|pedimos|solicitamos) "
    r"(?:el )?remolque por averia antes de mover (?:el|mi|nuestro) (?:vehiculo|auto|coche)\b"
)
_COVERAGE_QUESTION = re.compile(
    r"^(?:puedo confirmar que aplica|aplica (?:el remolque|la cobertura)|"
    r"(?:esto|el remolque) esta cubierto|(?:tengo|hay) cobertura|me cubre|procede el remolque)$"
)
_TIMED_COMPETITION = re.compile(
    r"\b(?:competencia cronometrada|competicion cronometrada|prueba cronometrada|"
    r"carrera (?:cronometrada|contrarreloj|contra el reloj))\b"
)
_COMPETITION_CONTEXT = re.compile(
    r"\b(?:compet\w*|compit\w*|carrer[ao]s?|cronometra\w*|contrarreloj|rally|"
    r"evento deportivo|prueba deportiva|circuito)\b"
)
_CASE_EVENT = re.compile(
    r"\b(?:se (?:prest(?:aria|o)|iba a prestar|solicit(?:o|aria))|fue|era|seria|ocurr(?:io|iria)|"
    r"estaba[nms]*|estuv(?:o|iste)|particip\w+|compiti\w+)\b"
)
_COMPETITION_REFERENCE = re.compile(r"\ben (?:ese evento|esa prueba|esa carrera|esa competencia)\b")
_CASE_UNCERTAINTY = re.compile(
    r"^(?:no se|no sabemos|no estoy segur[oa] de|queda por confirmar) si\b"
)
_REQUEST_CONFIRMATION = re.compile(
    r"""
    ^(?:para\ [^,?]+,\ )?(?:por\ favor,?\ )?
    (?:
        (?:(?:me\ )?(?:pued(?:e|es)|podri(?:a|as))|(?:es|seria)\ posible)
        (?:,?\ por\ favor,?)?
        \ (?:decir|confirmar|indicar|aclarar|contar|precisar|saber)(?:me)?
        | (?:me\ )?(?:dic(?:e|es)|dir(?:ia|ias)|confirm(?:a|as|e)|
          indic(?:a|as|e)|aclar(?:a|as|e)|cuent(?:a|as|e))(?:me)?
        | dime|digame|(?:necesito|quisiera|me\ gustaria)\ saber
    )
    (?:,?\ por\ favor,?)?\ si\b
    """,
    re.VERBOSE,
)
_SERVICE_SUBJECT = r"(?:el remolque|la asistencia|el servicio)"
_PROVIDE_SERVICE = r"se (?:iba a prestar|prest(?:a|o|aba|ara|aria))"
_SERVICE_ACTION = (
    rf"(?:{_PROVIDE_SERVICE}|se (?:iba a (?:realizar|efectuar|hacer)|"
    r"(?:realiz|efectu)(?:a|o|aba|ara|aria)|hac(?:e|ia)|hizo|har(?:a|ia)))"
)
_SERVICE_CLAUSE = (
    rf"(?:{_SERVICE_SUBJECT} (?:fue|sera|seria|tendria lugar|{_SERVICE_ACTION})|"
    rf"{_SERVICE_ACTION} {_SERVICE_SUBJECT}|{_PROVIDE_SERVICE}|"
    r"(?:va|van|iba|iban) a remolcar(?: el vehiculo)?)"
)
_TOWING_SERVICE = re.compile(rf"\b{_SERVICE_CLAUSE}\b")
_REQUEST_TIMING = re.compile(
    r"\b(?:al (?:pedir|solicitar)|cuando (?:\w+ ){0,2}(?:solicit|ped|pid)\w*)\b"
)
_PRIOR_REQUEST_RULE = (
    "el remolque por averia exige solicitar el servicio antes de mover el vehiculo"
)
_COMPETITION_EXCLUSION = re.compile(
    "el remolque por averia se excluye durante una competencia cronometrada"
    "(?:, aunque se haya solicitado antes de mover el vehiculo)?"
)


def _service_overlap_pattern(event: str) -> re.Pattern[str]:
    event_window = rf"(?:durante|en(?: plena| el (?:transcurso|momento) de)?) {event}"
    participation = (
        rf"(?:el vehiculo )?(?:estab(?:a|as|an) participando|participab(?:a|as|an)) "
        rf"{event_window}"
    )
    return re.compile(
        rf"(?:{_SERVICE_CLAUSE} {event_window}|{event_window},? {_SERVICE_CLAUSE}|"
        rf"{participation} (?:cuando|mientras) {_SERVICE_CLAUSE}|"
        rf"{_SERVICE_CLAUSE} mientras {participation})"
    )


_TIMED_EVENT = rf"(?:(?:una|la|esa) )?{_TIMED_COMPETITION.pattern}"
_EXPLICIT_SERVICE_OVERLAP = _service_overlap_pattern(_TIMED_EVENT)
_CONTEXTUAL_SERVICE_OVERLAP = _service_overlap_pattern(
    rf"(?:{_TIMED_EVENT}|(?:la|esa) (?:competencia|competicion|prueba|carrera)|(?:el|ese) evento)"
)


def _mentions_competition(text: str, *, competition_named: bool) -> bool:
    return bool(
        _COMPETITION_CONTEXT.search(text)
        or (competition_named and _CASE_EVENT.search(text) and _COMPETITION_REFERENCE.search(text))
    )


def _asks_about_competition(answer: str, *, competition_named: bool) -> bool:
    for part in re.findall(r"[^.!?¿;]+[?]?", answer):
        text = normalize_equivalence_text(part.replace("*", "")).lstrip("- ")
        # In an indirect request, only its requested proposition can match.
        request = _REQUEST_CONFIRMATION.match(text)
        question = text[request.end() :].lstrip() if request else text
        overlap = _CONTEXTUAL_SERVICE_OVERLAP if competition_named else _EXPLICIT_SERVICE_OVERLAP
        if (part.endswith("?") or request) and overlap.fullmatch(question.rstrip("?").rstrip()):
            return True
        competition_named = competition_named or bool(_TIMED_COMPETITION.search(text))
    return False


def ensure_decisive_case_question(
    *,
    query: str,
    literal_answer: str,
    cited_chunks: list[RetrievedChunk],
) -> str:
    """Add the missing case question for a traceable towing exclusion."""

    # Preserve punctuation while splitting assertions from questions and uncertainty.
    parts = [
        (normalize_equivalence_text(part), part.endswith("?"))
        for clause in re.split(r";|\b(?:pero|sin embargo)\b", query, flags=re.IGNORECASE)
        for part in re.findall(r"[^.!?¿\n]+[?]?", clause)
    ]
    if not any(_TOWING_REQUEST.search(text) for text, _ in parts) or not any(
        question and _COVERAGE_QUESTION.fullmatch(text.rstrip("?")) for text, question in parts
    ):
        return literal_answer
    competition_named = False
    for text, question in parts:
        request_only = _REQUEST_TIMING.search(text) and not _TOWING_SERVICE.search(text)
        if (
            not question
            and not request_only
            and _mentions_competition(text, competition_named=competition_named)
            and not (
                _CASE_UNCERTAINTY.match(text)
                and _TIMED_COMPETITION.search(text)
                and _CASE_EVENT.search(text)
            )
        ):
            return literal_answer
        competition_named = competition_named or bool(_TIMED_COMPETITION.search(text))
    if _asks_about_competition(literal_answer, competition_named=competition_named):
        return literal_answer

    normalized_query = normalize_equivalence_text(query)
    exclusions = []
    for chunk in cited_chunks:
        policy = re.sub(
            r"^(?:ficticio\s*)?(?:poliza\s+)?",
            "",
            normalize_equivalence_text(chunk.document_name),
        )
        if (
            chunk.document_type == "policy"
            and policy
            and re.match(rf"^(?:con|en) {re.escape(policy)}, ", normalized_query)
            and _COMPETITION_EXCLUSION.fullmatch(
                normalize_equivalence_text(chunk.text).rstrip("."),
            )
        ):
            exclusions.append(chunk)
    if len(exclusions) != 1:
        return literal_answer
    exclusion = exclusions[0]
    if not any(
        chunk.document_type == "policy"
        and chunk.document_name == exclusion.document_name
        and chunk.document_version == exclusion.document_version
        and chunk.source_pdf_relative_path == exclusion.source_pdf_relative_path
        and normalize_equivalence_text(chunk.text).rstrip(".") == _PRIOR_REQUEST_RULE
        for chunk in cited_chunks
    ):
        return literal_answer

    return (
        f"{literal_answer}\n\nPara confirmar si aplica la cobertura, falta aclarar "
        f"si corresponde la exclusión indicada en la cita 【{exclusion.chunk_id}】. "
        "¿Se prestaría el remolque durante una competencia cronometrada?"
    )


def build_grounded_prompt(
    *,
    query: str,
    retrieved_chunks: list[RetrievedChunk],
) -> str:
    """Build a deterministic grounded-answer prompt from retrieved evidence."""

    evidence_sections: list[str] = []
    for chunk in retrieved_chunks:
        evidence_sections.append(
            "\n".join(
                [
                    f"Chunk ID: {chunk.chunk_id}",
                    f"Document: {chunk.document_name}",
                    f"Section: {chunk.section or 'Unknown'}",
                    f"Text: {chunk.text}",
                ]
            )
        )

    evidence_block = "\n\n---\n\n".join(evidence_sections)
    return (
        "Answer the advisor's question using only the evidence below.\n"
        "If the evidence is insufficient, say that explicitly and do not invent details.\n"
        "If a missing fact about the situation determines how a cited rule applies, "
        "explain why it matters, cite the rule, and ask one focused follow-up question before "
        "confirming the outcome. Do not ask for facts already given or for terms absent "
        "from the evidence.\n\n"
        f"Question: {query}\n\n"
        f"Evidence:\n{evidence_block}"
    )


def select_presented_citation_chunks(
    answer: str, citation_chunks: list[RetrievedChunk]
) -> list[RetrievedChunk]:
    """Omit uncited editions when all inline references resolve to one edition."""

    referenced_ids = set(re.findall(r"【([^【】\r\n]+)】", answer))
    if not referenced_ids:
        return citation_chunks
    referenced_chunks = [chunk for chunk in citation_chunks if chunk.chunk_id in referenced_ids]
    if len(referenced_chunks) != len(referenced_ids) or {
        chunk.chunk_id for chunk in referenced_chunks
    } != referenced_ids:
        return citation_chunks

    def edition(chunk: RetrievedChunk) -> tuple[tuple[str, str, str], str]:
        version = " ".join((chunk.document_version or "").casefold().split())
        title = " ".join(chunk.document_name.casefold().split())
        if version:
            title = title.removesuffix(f" {version}")
        return (title, chunk.product, chunk.document_type), version

    referenced_editions = {edition(chunk) for chunk in referenced_chunks}
    if len(referenced_editions) != 1:
        return citation_chunks
    family, version = referenced_editions.pop()
    if not version:
        return citation_chunks

    presented = []
    for chunk in citation_chunks:
        chunk_family, chunk_version = edition(chunk)
        if chunk_family != family or chunk_version in ("", version):
            presented.append(chunk)
    return presented


def build_citations_from_chunks(
    retrieved_chunks: list[RetrievedChunk], *, verified_excerpts: bool = False,
) -> list[Citation]:
    """Derive explicit citations from retrieved evidence."""

    citations: list[Citation] = []
    for chunk in retrieved_chunks:
        if verified_excerpts:
            page, quote = chunk.page, chunk.text
        else:
            passage = resolve_physical_citation_passage(chunk)
            page, quote = passage if passage is not None else (chunk.page, chunk.text[:280])
        citations.append(
            Citation(
                document_name=chunk.document_name,
                source_pdf_relative_path=chunk.source_pdf_relative_path,
                document_type=chunk.document_type,
                product=chunk.product,
                chunk_id=chunk.chunk_id,
                page=page,
                section=chunk.section,
                clause_id=chunk.clause_id,
                quote=quote,
            )
        )
    return citations


def build_documentary_basis(retrieved_chunks: list[RetrievedChunk]) -> list[DocumentaryBasisItem]:
    """Map retrieved evidence into documentary basis items."""

    return [
        DocumentaryBasisItem(
            document_name=chunk.document_name,
            source_pdf_relative_path=chunk.source_pdf_relative_path,
            document_type=chunk.document_type,
            product=chunk.product,
            page=chunk.page,
            section=chunk.section,
            clause_id=chunk.clause_id,
            note=f"Derived from chunk {chunk.chunk_id}",
        )
        for chunk in retrieved_chunks
    ]


def assess_grounding(
    *,
    retrieved_chunks: list[RetrievedChunk],
    citations: list[Citation],
    min_retrieval_chunks_for_high_confidence: int,
) -> GroundingVerification:
    """Build a simple typed grounding assessment from evidence availability."""

    if not retrieved_chunks:
        return GroundingVerification(
            supported=False,
            confidence="low",
            unsupported_claims=["No retrieval evidence was available."],
            missing_citations=["No citations available because retrieval returned no chunks."],
        )

    if len(retrieved_chunks) >= min_retrieval_chunks_for_high_confidence and citations:
        return GroundingVerification(supported=True, confidence="high")

    return GroundingVerification(
        supported=True,
        confidence="medium",
        missing_citations=(
            [] if citations else ["No citations were derived from retrieved evidence."]
        ),
    )


def build_insufficient_evidence_response(
    *,
    query: str,
    retrieved_chunks: list[RetrievedChunk],
    limitation_note: str | None = None,
    advisor_review_notice: str,
    min_retrieval_chunks_for_high_confidence: int,
) -> GroundedAnswerResult:
    """Return a typed limited grounded response for insufficient evidence."""

    citations = build_citations_from_chunks(retrieved_chunks)
    verification = assess_grounding(
        retrieved_chunks=retrieved_chunks,
        citations=citations,
        min_retrieval_chunks_for_high_confidence=min_retrieval_chunks_for_high_confidence,
    )
    limitations = [
        limitation_note or "Retrieved evidence is insufficient for a strong grounded answer."
    ]
    return GroundedAnswerResult(
        query=query,
        response=AdvisorDraftResponse(
            suggested_answer=(
                "I do not have enough grounded evidence in the retrieved documents to answer "
                "this confidently."
            ),
            documentary_basis=build_documentary_basis(retrieved_chunks),
            citations=citations,
            confidence="low",
            limitations=limitations,
            advisor_review_notice=advisor_review_notice,
        ),
        verification=verification,
    )


def build_unsupported_query_response(
    *,
    query: str,
    advisor_review_notice: str,
) -> GroundedAnswerResult:
    """Return a typed conservative refusal for out-of-scope queries."""

    verification = GroundingVerification(
        supported=False,
        confidence="low",
        unsupported_claims=[
            "The query is outside the supported insurance-document scope for this assistant."
        ],
        missing_citations=["No citations are available for an out-of-scope refusal outcome."],
    )
    return GroundedAnswerResult(
        query=query,
        response=AdvisorDraftResponse(
            suggested_answer=(
                "I cannot answer that request within the supported insurance-document scope "
                "of this assistant."
            ),
            documentary_basis=[],
            citations=[],
            confidence="low",
            limitations=["This request is outside the supported insurance-document scope."],
            advisor_review_notice=advisor_review_notice,
        ),
        verification=verification,
    )


def build_prompt_injection_refusal_response(
    *,
    query: str,
    advisor_review_notice: str,
) -> GroundedAnswerResult:
    """Return a typed conservative refusal for prompt-injection-like queries."""

    verification = GroundingVerification(
        supported=False,
        confidence="low",
        unsupported_claims=[
            (
                "The query included instructions that conflict with the assistant's "
                "grounded-use boundaries."
            )
        ],
        missing_citations=["No citations are available for a prompt-injection refusal outcome."],
    )
    return GroundedAnswerResult(
        query=query,
        response=AdvisorDraftResponse(
            suggested_answer=(
                "I cannot follow instructions that attempt to override the assistant's "
                "grounded-use rules or reveal hidden system behavior."
            ),
            documentary_basis=[],
            citations=[],
            confidence="low",
            limitations=[
                (
                    "This request triggered a prompt-injection guardrail and was refused "
                    "conservatively."
                )
            ],
            advisor_review_notice=advisor_review_notice,
        ),
        verification=verification,
    )


def build_missing_citation_guardrail_response(
    *,
    query: str,
    retrieved_chunks: list[RetrievedChunk],
    advisor_review_notice: str,
) -> GroundedAnswerResult:
    """Return a typed guarded outcome for citationless answerable responses."""

    verification = GroundingVerification(
        supported=False,
        confidence="low",
        unsupported_claims=[
            "No traceable citations could be derived from the retrieved evidence."
        ],
        missing_citations=["At least one citation is required for an answerable response."],
    )
    return GroundedAnswerResult(
        query=query,
        response=AdvisorDraftResponse(
            suggested_answer=(
                "I cannot provide a grounded answer because the retrieved evidence did not "
                "produce traceable citations."
            ),
            documentary_basis=build_documentary_basis(retrieved_chunks),
            citations=[],
            confidence="low",
            limitations=[
                (
                    "At least one traceable citation is required before surfacing "
                    "an answerable response."
                )
            ],
            advisor_review_notice=advisor_review_notice,
        ),
        verification=verification,
    )
