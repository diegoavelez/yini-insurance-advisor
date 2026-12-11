"""Identify bounded Movilidad requests and the policy needed to answer them."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Literal

Topic = Literal["deductible", "tow", "small_events", "medical_travel"]
Policy = Literal["auto", "moto", "national", "international"]

_AUTO = r"\b(?:autos?|automoviles?|carros?)\b"
_MOTO = r"\b(?:motos?|motocicletas?)\b"
_TRAVEL = r"\b(?:seguro|plan) (?:de )?viajes?\b"
_PLAN_NAME = r"(?:internacional|nacional)(?:es)?"
_TRAVEL_PLAN = re.compile(
    rf"{_TRAVEL} (?P<link>(?:corresponde (?:a|al)|es(?: de| del)?) (?:el )?plan |es )?"
    rf"(?P<name>{_PLAN_NAME})\b"
)
_TRAVEL_PLAN_NAME = re.compile(rf"\bplan (?:de viajes? )?({_PLAN_NAME})\b")
_TRAVEL_PLAN_ALTERNATIVE = re.compile(
    rf"(?:\s*,?\s*¿?\s*\b(?:o|u)\b|"
    rf"\s*(?:[/,]|\b(?:y|e)\b)\s*(?:(?:al|del|el) )?(?:plan )?{_PLAN_NAME}\b)",
)
_TRAVEL_CONTINUED_ALTERNATIVE = re.compile(
    rf"\s*¿?\s*(?:o|u)\s+(?:(?:al|del|el) )?(?:plan )?{_PLAN_NAME}\b",
)
_TRAVEL_IDENTITY_DOUBT = re.compile(
    r"\b(?:no (?:se|recuerdo|tengo claro|estoy segur[oa])\s+(?:de )?"
    r"(?:si|cual|que (?:seguro|plan|poliza))|"
    r"no estoy segur[oa]\b|creo(?: que|$)|supongo que|puede que|"
    r"tal vez|quizas?|probablemente|dudo (?:si|que))\b",
)
_TRAVEL_UNCONFIRMED = re.compile(
    r"\b(?:aun |todavia )?no (?:lo )?(?:(?:he )?(?:confirmad[oa]|verificad[oa]|comprobad[oa]|"
    r"confirme|verifique|comprobe)|(?:pude|he podido) (?:confirmar|verificar|comprobar))"
    rf"(?P<policy> (?:el|la|mi|ese|esa) (?:plan|poliza|seguro(?: de viajes?)?)"
    rf"(?: {_PLAN_NAME})?)?(?: aun| todavia)?(?=$|,)",
)
_TRAVEL_POLICY_REFERENT = re.compile(
    rf"\b(?:{_PLAN_NAME}|plan(?:es)?|polizas?|seguros?|coberturas?|contratos?|"
    r"modalidad(?:es)?|beneficios?|reembolsos?|deducibles?)\b",
)
_TRAVEL_CONTRACT_VERB = r"(?:contrate|(?:he|habia|tengo) contratado)"
_TRAVEL_PURCHASE_VERB = (
    r"(?:compre|adquiri|elegi|seleccione|me vendieron|"
    r"(?:he|habia|tengo) (?:comprado|adquirido|elegido|seleccionado))"
)
_TRAVEL_CONTRACTED_ITEM = (
    rf"\b(?:el|la|lo) (?:que (?:yo )?{_TRAVEL_CONTRACT_VERB}|contratad[oa])\b"
)
_TRAVEL_ACQUIRED_ITEM = (
    rf"\b(?:el|la|lo) (?:que (?:yo )?{_TRAVEL_PURCHASE_VERB}|comprad[oa]|adquirid[oa])\b"
)
_TRAVEL_PLAN_LABEL = rf"(?:{_PLAN_NAME}|basic[oa]|estandar|premium)"
_TRAVEL_OBJECT_BOUNDARY = r"(?=$|[,.;?!]| (?:y|o|pero|aunque)\b)"
_TRAVEL_POLICY_OBJECT = (
    rf"(?:(?:el|la|un|una|mi|ese|esa|otr[oa]|dos|varias) )?"
    rf"(?:polizas?\b|seguros?\b|plan(?: de viajes?\b| "
    rf"{_TRAVEL_PLAN_LABEL}\b{_TRAVEL_OBJECT_BOUNDARY}|\b{_TRAVEL_OBJECT_BOUNDARY})"
    rf"|{_TRAVEL_PLAN_LABEL}\b{_TRAVEL_OBJECT_BOUNDARY})"
)
_TRAVEL_ELIDED_POLICY_OBJECT = r"(?:(?:el|la) )?(?:otr[oa]|mism[oa]|otra cosa)(?=$|,)"
_TRAVEL_CONTRACT_TARGET = (
    rf"(?: (?:{_TRAVEL_POLICY_OBJECT}|{_TRAVEL_ELIDED_POLICY_OBJECT})|(?=$|,))"
)
_TRAVEL_UNCERTAIN_PURCHASE = re.compile(
    rf"{_TRAVEL_IDENTITY_DOUBT.pattern} (?:{_TRAVEL_PURCHASE_VERB} {_TRAVEL_POLICY_OBJECT}|"
    rf"(?:lo |la )?{_TRAVEL_CONTRACT_VERB}{_TRAVEL_CONTRACT_TARGET})"
    rf"|\b(?:podria|puede) haber contratado{_TRAVEL_CONTRACT_TARGET}",
)
_TRAVEL_PURCHASE_ELLIPSIS = re.compile(
    rf"{_TRAVEL_IDENTITY_DOUBT.pattern} (?:lo |la )?{_TRAVEL_PURCHASE_VERB}\b"
    r"(?: (?:el |la )?(?:otr[oa]|mism[oa])\b"
    r"(?=$|,| (?:antes|despues|durante|ayer|hoy|en|para)\b)|"
    r"(?: ayer| hoy)?(?=$|,))",
)
_TRAVEL_PURCHASE_ADVERSATIVE = r"\bpero (?:(?:luego|despues) )?"
_TRAVEL_PURCHASE_CONTEXT = re.compile(
    # Skip embedded verbs, but allow an adversative to resume the purchase.
    r"\b(?:que|donde|cuando|mientras|porque)\b[^,;]*?"
    rf"(?:(?P<resume>{_TRAVEL_PURCHASE_ADVERSATIVE})(?={_TRAVEL_PURCHASE_VERB}\b)|(?=[,;]|$))|"
    rf"\b(?P<main>{_TRAVEL_PURCHASE_VERB}|compare|(?:estaba|estoy) comparando|"
    r"vi|mire|revise|considere|evalue|pedi|busque|"
    r"(?:me|nos) (?:ofreci(?:o|eron)|recomend(?:o|aron)|mostr(?:o|aron)|"
    r"propus(?:o|ieron)|present(?:o|aron)|sugiri(?:o|eron)|"
    r"(?:dio|dieron) a (?:elegir|escoger)(?: entre)?)|"
    r"(?:en cuanto|respecto) (?:a|(?P<topic_article>al)))(?: |$)",
)
_TRAVEL_PURCHASE_ADJUNCT = re.compile(
    r"^(?:(?:ayer|hoy|anteayer|online|offline|[a-z]+mente|"
    r"a ciegas|sin mirar|de inmediato|en linea|por internet|por telefono|"
    r"(?:el|este|ese|aquel|un) (?:(?:pasado|proximo|ultimo) )?fin de semana"
    r"(?: pasado)?|(?:la|esta|esa) semana(?: pasada| anterior| proxima)?|"
    r"(?P<month_end>el (?:fin|final) (?:de|del) mes)|"
    r"el otro dia)(?: |$))+",
)
_TRAVEL_PURCHASE_HEAD = re.compile(
    r"(?:el|la|los|las|un|una|unos|unas|mi|mis|dos|tres|cuatro|"
    r"algun[oa]s?|varios|varias|este|estos|estas?|ese|esos|esas?) "
    r"(?P<head>[a-z][a-z-]+)\b",
)
# Explicit bare object names cover common travel items and the existing medication case.
_TRAVEL_BARE_PURCHASE_OBJECT = re.compile(
    r"(?:ibuprofeno|paracetamol|medicamentos|pasajes|boletos|billetes|entradas|asientos)\b",
)
_TRAVEL_OPAQUE_PURCHASE_HEAD = re.compile(
    rf"(?:{_TRAVEL_PLAN_LABEL}|algo|nada|uno|una|dos|tres|varios|varias|"
    r"primer[oa]|segund[oa]|tercer[oa]|ultim[oa]|siguiente|anterior|mas|menos|mejor|peor|"
    r"otr[oa]|mism[oa]|lo|la|las|el|los|eso|es[ea]|"
    r"aquell[oa]|algun[oa]|"
    r"que|cual|cosas?|opciones?|alternativas?|plan(?:es)?|"
    r"ayer|hoy|anteayer|manana|antes|despues|temprano|tarde|"
    r"lunes|martes|miercoles|jueves|viernes|sabado|domingo|"
    r"dias?|semanas?|mes(?:es)?|anos?|horas?|minutos?|vez|veces|rato|momento|mediodia|"
    r"poco|mucho|par|principio|final|pasad[oa]|proxim[oa]|"
    r"bien|mal|aqui|ahi|alli|alla|ya|entonces|online|offline|[a-z]+mente|"
    r"al|a|de|del|en|hacia|para|por|con|sin)",
)
_TRAVEL_EXPLICIT_POLICY_MENTION = re.compile(rf"(?:{_TRAVEL}|\b(?:polizas?|seguros?)\b)")
_TRAVEL_TICKET = re.compile(r"(?:pasajes?|boletos?|billetes?)\b")
_TRAVEL_TICKET_WITHOUT_POLICY = re.compile(
    r" sin (?:una )?poliza\b(?=$|[,;]| (?:y|e|o|u|pero|aunque|que|donde)\b)",
)
_TRAVEL_TRIP_MODIFIER = (
    rf"(?:de viajes?|del (?:seguro de )?viajes?|"
    rf"(?:de (?:este|ese|aquel|mi|nuestro)|para (?:el|este|ese|aquel|mi|nuestro)) viajes?)"
    rf"(?: {_PLAN_NAME})?\b"
)
_TRAVEL_COVERAGE_RELATIVE = (
    r"que (?:cubre|cubren|cubra|cubran|cubria|ampara|ampare|protege|proteja)"
)
_TRAVEL_OTHER_TRIP = rf"(?:de|para|{_TRAVEL_COVERAGE_RELATIVE}) otros? viajes?\b"
_TRAVEL_THIS_TRIP_RELATIVE = (
    rf"{_TRAVEL_COVERAGE_RELATIVE} (?:el|este|ese|aquel|mi|nuestro) viaje\b"
)
_TRAVEL_POSSESSION_VERB = r"(?:tengo|tenia|cuento con|contaba con)"
_TRAVEL_SUPPLEMENTAL_KIND = r"(?:adicional(?:es)?|complementarias?|extras?|mas)"
_TRAVEL_TIME = (
    r"(?:ayer|anteayer|anoche|hoy|manana|ya|antes|esta vez|ese dia|"
    r"(?:el|este|ese) (?:lunes|martes|miercoles|jueves|viernes|sabado|domingo))"
)
_TRAVEL_WITHOUT_POLICY = re.compile(
    r"\b(?:viajo|viajé|viajare|voy a viajar|he viajado|estoy viajando|"
    r"(?P<shared_person>viajaba|iba a viajar|habia viajado|estaba viajando)|"
    r"me (?:fui|voy|iba|ire|he ido|habia ido)"
    rf"(?: {_TRAVEL_TIME})? de viaje)"
    rf"(?: {_TRAVEL_TIME})? sin (?:(?:una|la|mi) )?poliza\b"
    rf"(?! (?:{_TRAVEL_SUPPLEMENTAL_KIND}\b|de otra aseguradora\b))"
    r"(?!,? (?:(?:solo |solamente )?si|en caso de que)\b)",
)
_TRAVEL_QUOTATION = re.compile(r"\"[^\"]*\"|'[^']*'")
_TRAVEL_ASSERTION_BOUNDARY = re.compile(
    rf"\b(?:pero|aunque|sino)\b|, y (?=(?:{_TRAVEL_TIME},? )?yo\b)",
)
_TRAVEL_PREDICATE_LINK = re.compile(r"\b(?:y|e|que|cual|si)\b")
_TRAVEL_NEGATED_PREDICATE = re.compile(
    r"\b(?:no(?! (?:solo|solamente)\b)|nunca|jamas|tampoco|ni)\b",
)
_TRAVEL_NONASSERTED_FRAME = re.compile(
    r"\b(?:(?:dice|dijo|dicen|dijeron|cuenta|conto|contaron|pregunto|preguntaron|"
    r"afirma|afirmaron|asegura|aseguraron|escribio|escribieron|comentaron)"
    rf"(?: {_TRAVEL_TIME})?(?: (?:ella|ellos|ellas|(?:mi|tu|su|el|la) [a-z]+))?"
    rf"(?: {_TRAVEL_TIME})?\s*(?:que\b|:)"
    r"|(?:no es (?:verdad|cierto)|es (?:falso|mentira)|niego|desmiento|"
    r"(?<!\bno )es (?:incorrecto|falso) (?:afirmar|decir|sostener)) que\b)",
)
_TRAVEL_CONDITIONAL = re.compile(r"\b(?:si|en caso de que)\b")
_TRAVEL_FIRST_PERSON_SUBJECT = re.compile(rf"(?:{_TRAVEL_TIME},? )?yo\b")
_TRAVEL_ATTRIBUTED_SUBJECT = re.compile(
    rf"{_TRAVEL_FIRST_PERSON_SUBJECT.pattern}, segun (?:ella|el|ellas|ellos|mi amig[oa]),"
    rf"(?: {_TRAVEL_TIME})?",
)
_TRAVEL_ATTRIBUTED_RATIFICATION = re.compile(r", y (?:yo )?(?:sí )?lo confirmo")
_TRAVEL_POLICY_POSSESSION_OBJECT = re.compile(
    r"(?:(?:unas?|las?|mis?|ningunas?|esas?|estas?) )?(?P<other>otras? )?polizas?\b"
    rf"(?P<supplement> {_TRAVEL_SUPPLEMENTAL_KIND}\b)?"
    rf"|las?(?= (?:{_TRAVEL_TRIP_MODIFIER}|{_TRAVEL_OTHER_TRIP}|{_TRAVEL_THIS_TRIP_RELATIVE}))",
)
_TRAVEL_POLICY_POSSESSION = re.compile(
    rf"(?:\b(?:no|tampoco)|{_TRAVEL_IDENTITY_DOUBT.pattern}) {_TRAVEL_POSSESSION_VERB}"
    rf" (?:{_TRAVEL_POLICY_POSSESSION_OBJECT.pattern})",
)
_TRAVEL_SUPPLEMENTAL_MODIFIERS = re.compile(
    rf"(?: (?:(?P<other_trip>{_TRAVEL_OTHER_TRIP})|"
    rf"{_TRAVEL_TRIP_MODIFIER}|{_TRAVEL_THIS_TRIP_RELATIVE}))?(?: de otra aseguradora\b)?",
)
_TRAVEL_SUPPLEMENTAL_BOUNDARY = re.compile(r"(?=$|,? (?:pero|aunque)\b)")
_TRAVEL_NEGATIVE_CONTINUATION = re.compile(
    rf"[ ,]*(?:(?:pero|aunque|y|e)[ ,]+)?(?:"
    rf"(?:no|tampoco|ni(?: siquiera)?)[ ,]+"
    rf"(?:(?:{_TRAVEL_POSSESSION_VERB}|contrate|compre|adquiri|llevo|llevaba) |con )?"
    r"|(?:carezco de|me faltan?) )",
)
_TRAVEL_CONTINUED_DENIAL = re.compile(r"(?:tampoco|ni|pero|aunque|y|e)\b")
_TRAVEL_ELIDED_SUPPLEMENT = re.compile(
    rf"(?:(?:unas?|las?|ningunas?) )?(?:otras?|{_TRAVEL_SUPPLEMENTAL_KIND})\b",
)
_TRAVEL_NONPOLICY_ADDITION = re.compile(
    r"(?:(?:el|la|los|las|un|una|unos|unas|mi|mis|ningun[oa]s?) )?"
    r"(?:(?:tarjetas? (?:de embarque|del viaje)|pasaportes?|pasajes?|boletos?|billetes?|"
    r"equipaje|maletas?)\b"
    r"(?: (?:del viaje|(?:de|para) (?:el|este|ese|aquel|mi|nuestro|otro) viaje))?"
    r"|(?:sintomas?(?: graves?)?|fiebre))\b",
)
_TRAVEL_NONPOLICY_POSSESSION = re.compile(
    rf"(?:[ ,]*(?:pero|aunque|y|e) )?(?:sí )?{_TRAVEL_POSSESSION_VERB} "
    rf"{_TRAVEL_NONPOLICY_ADDITION.pattern}",
)
_TRAVEL_CONTRACTED_IDENTITY = re.compile(
    rf"(?:(?P<contracted>{_TRAVEL_CONTRACTED_ITEM})|{_TRAVEL_ACQUIRED_ITEM})"
    rf"(?P<doubt>,? {_TRAVEL_IDENTITY_DOUBT.pattern})? "
    r"(?:(?P<assertion>es|fue|resulto ser|corresponde (?:al|a))|"
    r"no (?:es|fue|corresponde (?:al|a))|podria ser|puede(?: que sea| ser)|seria|"
    r"(?:me )?parece(?: ser)?|(?:tal vez|quizas?) (?:sea|es)) ",
)
_TRAVEL_ASSERTED_LABEL = re.compile(
    rf"(?:(?:el|la) )?(?:{_TRAVEL} |plan(?: de viajes?)? )?(?P<name>{_PLAN_NAME})\b",
)
_TRAVEL_DOUBTFUL_PREFIX = re.compile(rf"{_TRAVEL_IDENTITY_DOUBT.pattern}\s*$")
_TRAVEL_OPAQUE_COORDINATION = re.compile(
    r"\b(?:y|e|o|u|pero|aunque) (?:el|la|lo) que [^¿?,;]+? "
    r"(?:podria ser|puede ser|es|seria|resulto ser) "
    r"(?:otra cosa|algo (?:distinto|diferente)|otro|otra)\b",
)
_TRAVEL_DIAGNOSTIC_FRAME = re.compile(
    r"(?:(?:el|mi) (?:diagnostico(?: clinico| medico)?|hipotesis clinica) "
    r"(?:es|seria|podria ser|puede ser)|(?:los|mis) sintomas podrian deberse a|"
    r"por mis sintomas,? (?:podria|puede) ser) [^¿?,;]+",
)
_TRAVEL_DIAGNOSTIC_ELLIPSIS = re.compile(
    r"(?:podria (?:ser|tener)|puede ser|creo que tengo) (?P<predicate>.+)",
)
# Clinical wording supplies evidence only when the speaker omits the subject.
_TRAVEL_CLINICAL_WORDING = re.compile(
    r"(?:una )?(?:influenza|gripe|covid(?:-19)?|neumo[a-z]+|[a-z]{2,}itis|"
    r"(?:infeccion|enfermedad)(?: respiratoria| viral)?|intoxicacion alimentaria)",
)
_TRAVEL_UNASSERTED_REFERENCE = re.compile(
    r"\b(?:(?:no|nunca|jamas) (?:tengo|contrate|adquiri|elegi|es)|"
    r"si (?:tengo|contrate|adquiri|elegi)) (?:el |un |mi )?$",
)
_TRAVEL_NEGATED_SUFFIX = re.compile(
    r"\s+(?:no es (?:el que tengo|mi (?:seguro|plan|poliza))|"
    r"no lo (?:tengo|contrate|adquiri)|lo descarte)\b",
)
_TRAVEL_QUALIFIED_SUFFIX = re.compile(r"(?:,|\b(?:aunque|pero)\b)[^¿]*$")
_TRAVEL_SUBJECT = re.compile(
    r"(?:(?:te |le |les )?confirmo que )?(?:(?:el|mi|nuestro|su|este|ese) )?",
)
_TRAVEL_FOLLOWING_QUESTION = re.compile(
    r",\s*(?:¿|(?:que|cuales) (?:gastos|servicios|atencion)\b)",
)
_RACE = r"\b(?:competencias?|carreras?|practicas? deportivas?)\b"
_DEDUCTIBLE_CASE = (
    r"\b(?:mi caso|me (?:aplica|corresponde)|deducible (?:que )?aplica|"
    r"donde (?:verifico|consulto|encuentro|reviso)|"
    r"en que parte de la poliza se (?:revisa|consulta|verifica) el deducible por danos parciales)\b"
)
_SMALL_EVENT = r"\b(?:pequenos? eventos?|eventos? pequenos?)\b"
_PROCEDURE = r"\b(?:solicit\w*|pido|pedir|contact\w*|canal(?:es)?|tramito|tramitar)\b"
_MOTO_CONTACT = (
    r"\b(?:(?:contact\w*|llam\w*) (?:al |con el |el )?"
    r"|(?:me )?comunic\w* con el |(?:canal|numero|telefono) del )centro de atencion"
    r"(?: de sura)?\b"
)
_MOTO_REQUEST = r"\b(?:solicit\w*|pid\w*|pedir|obten\w*|tramit\w*) (?:la |una )?"
_MOTO_AUTHORIZATION = rf"{_MOTO_REQUEST}(?:autorizacion|(?:el |un )?permiso)\b"
_MOTO_AUTHORIZATION_TOPIC = re.compile(r"\b(?:autori[zc]\w*|permiso)\b")
_MOTO_SERVICE = rf"asistencia (?:por|para|de|en) (?:un |los )?{_SMALL_EVENT}"
_MOTO_PRODUCT = rf"(?:(?:plan|seguro de) motos(?: sura)?|{_MOTO})"
_MOTO_EVENT_OBJECT = rf"{_MOTO_SERVICE}(?: (?:de|para) (?:mi|tu|la) {_MOTO})?"
_MOTO_CONTEXT = re.compile(
    rf"^(?:(?:(?:en|para|segun) (?:mi |el |la )?{_MOTO_PRODUCT}"
    rf"|(?:en|para) (?:la )?{_MOTO_EVENT_OBJECT}"
    rf"|por un {_SMALL_EVENT}(?: de mi {_MOTO})?"
    rf"|si (?:mi|el) {_MOTO_PRODUCT} incluye (?:la )?{_MOTO_SERVICE}),\s*)+",
)
_MOTO_QUESTION = re.compile(
    r"^(?:como|cuando|donde|por que canal|a que (?:numero|telefono)|cual es(?: el)?) "
    r"(?:(?:debo|puedo) )?",
)
_MOTO_COORDINATION = re.compile(r"\b(?:y|o|e|ademas de)\s+|[?;]\s*(?=\w)")
_MOTO_REPAIR_ALTERNATIVE = re.compile(
    r"\b(reparar|reparacion) (?:y|o) (?:la )?(sustituir|sustitucion)\b",
)
_MOTO_REPAIR_REFERENCE = re.compile(r"\b(reparar|sustituir)la\b")
_MOTO_REPAIR = (
    r"(?:reparar(?:/sustituir)?|sustituir|(?:hacer |realizar |efectuar )?(?:la )?"
    r"(?:reparacion(?:/sustitucion)?|sustitucion))"
    rf"(?: (?:de )?(?:(?:mi|tu|la) )?{_MOTO})?"
)
_MOTO_EVENT_PURPOSE = (
    rf"para (?:(?:un |los )?{_SMALL_EVENT}(?: de (?:mi|la) {_MOTO})?"
    rf"|(?:la )?{_MOTO_SERVICE})"
)
_MOTO_APPROVED_PURPOSE = rf"(?:(?:antes de|para) {_MOTO_REPAIR}|{_MOTO_EVENT_PURPOSE})"
_MOTO_CONTACT_STEP = re.compile(rf"{_MOTO_CONTACT}(?: {_MOTO_APPROVED_PURPOSE})?")
_MOTO_AUTHORIZATION_STEP = re.compile(
    rf"{_MOTO_AUTHORIZATION}(?: previ[oa])? {_MOTO_APPROVED_PURPOSE}",
)
_MOTO_EVENT_STEP = re.compile(rf"{_MOTO_REQUEST}{_MOTO_EVENT_OBJECT}")
_MOTO_EVENT_REFERENCE_STEP = re.compile(
    rf"(?:{_MOTO_AUTHORIZATION}(?: previ[oa])?|solicit\w*la|pedirla)",
)
_ILLNESS = r"\b(?:enfermedad|enferm\w*)\b"
_MEDICAL = r"\b(?:atencion medica|gastos medicos|servicios medicos)\b"
_ADDITIONAL_QUESTION = re.compile(
    r"(?:[?;]\s*|\b(?:y|o|e|ademas|tambien)\s+)"
    r"(?:tambien\s+)?(?:como|cuando|cuanto|que|cual(?:es)?|donde|quien(?:es)?|por que)\b",
)
_ADDITIONAL_MEDICAL_OBJECT = re.compile(
    rf"{_MEDICAL}(?: por (?:un |una )?(?:accidente|enfermedad))?"
    r"(?: durante (?:el|mi|tu) viaje)?\s+(?:y|o|e|ademas de)\s+"
    r"(?!(?:si|cuando|porque|necesito|requiero|acudo|accidente|enfermedad)\b)\w",
)
_NEGATIVE_POLICY = re.compile(
    r"\b(?:no (?:es(?: de)?|hablo de|me refiero (?:a|al)|cuento con|"
    r"(?:tengo|he|hemos) (?:contratad[oa]|adquirid[oa]|comprad[oa])|tengo)|sin|excepto|descarto) "
    r"(?:el |la |un |mi )?(?:(?:seguro|plan|poliza) (?:de(?:l)? )?(?:mi |tu |un )?)?"
    r"(?:autos?|automoviles?|carros?|motos?|motocicletas?|viajes?)\b",
)


@dataclass(frozen=True)
class MobilityRequest:
    topic: Topic
    policy: Policy | None
    unsupported_detail: bool = False
    ambiguous_purchase: bool = False


def _travel_policy_claims(statement: str) -> Iterator[tuple[re.Match[str], str]]:
    for claim in _TRAVEL_CONTRACTED_IDENTITY.finditer(statement):
        target = statement[claim.end():]
        if re.match(_TRAVEL_POLICY_OBJECT, target) or (
            claim["contracted"] and re.match(_TRAVEL_ELIDED_POLICY_OBJECT, target)
        ):
            yield claim, target


def _travel_antecedent(declaration: str, offset: int, previous_statement: str) -> str:
    before = declaration[:offset].rstrip(" ,")
    return before.removesuffix(" pero").removesuffix(" y").rstrip(" ,") or previous_statement


def _travel_purchase_mentions_policy(target: str) -> bool:
    """Treat a ticket's immediate lack-of-policy modifier as part of the ticket."""
    nominal = _TRAVEL_PURCHASE_HEAD.match(target)
    ticket = _TRAVEL_TICKET.match(target, nominal.start("head") if nominal else 0)
    modifier = _TRAVEL_TICKET_WITHOUT_POLICY.match(target, ticket.end()) if ticket else None
    if modifier:
        return bool(_TRAVEL_EXPLICIT_POLICY_MENTION.search(target, modifier.end()))
    return bool(_TRAVEL_EXPLICIT_POLICY_MENTION.search(target))


def _travel_purchase_antecedent(statement: str) -> Literal["nonpolicy", "unresolved", "ambiguous"]:
    referent = previous = None
    resumed = False
    for match in _TRAVEL_PURCHASE_CONTEXT.finditer(statement):
        if match["main"]:
            if referent is not None:
                preceding_target = statement[referent.end():match.start()]
                if re.search(rf"{_TRAVEL_PURCHASE_ADVERSATIVE}$", preceding_target) and (
                    _travel_purchase_mentions_policy(
                        _TRAVEL_PURCHASE_ADJUNCT.sub("", preceding_target, count=1),
                    )
                ):
                    return "unresolved"
            referent = match
            resumed = bool(previous and previous["resume"] and previous.end() == match.start())
        previous = match
    if referent is None:
        return "unresolved"
    target = statement[referent.end():]
    if referent["topic_article"]:
        target = f"el {target}"
    adjunct = _TRAVEL_PURCHASE_ADJUNCT.match(target)
    if adjunct:
        target = target[adjunct.end():]
    if re.match(_TRAVEL_POLICY_OBJECT, target) or _travel_purchase_mentions_policy(target):
        return "unresolved"
    nominal = _TRAVEL_PURCHASE_HEAD.match(target)
    if (nominal and not _TRAVEL_OPAQUE_PURCHASE_HEAD.fullmatch(nominal["head"])) or (
        _TRAVEL_BARE_PURCHASE_OBJECT.match(target)
    ):
        return "nonpolicy"
    if resumed or (adjunct and adjunct["month_end"]):
        return "ambiguous"
    return "unresolved"


def _is_travel_diagnostic_antecedent(statement: str, *, plan_identified: bool) -> bool:
    """Identify the subject of a reported uncertainty, without assessing the diagnosis."""
    if (
        _TRAVEL_POLICY_REFERENT.search(statement)
        or re.search(rf"{_TRAVEL_CONTRACTED_ITEM}(?=$|,)", statement)
        or next(_travel_policy_claims(statement), None)
        or _TRAVEL_OPAQUE_COORDINATION.search(statement)
    ):
        return False
    if _TRAVEL_DIAGNOSTIC_FRAME.fullmatch(statement):
        return True
    hypothesis = _TRAVEL_DIAGNOSTIC_ELLIPSIS.fullmatch(statement) if plan_identified else None
    return bool(hypothesis and _TRAVEL_CLINICAL_WORDING.fullmatch(hypothesis["predicate"]))


def _travel_nonapplicable_policy_end(text: str, claim: re.Match[str]) -> int | None:
    modifiers = _TRAVEL_SUPPLEMENTAL_MODIFIERS.match(text, claim.end())
    if claim["other"] or claim["supplement"] or modifiers["other_trip"]:
        return modifiers.end()
    return None


def _travel_denial_remainder(tail: str) -> str | None:
    """Consume coordinated nonapplicable objects, or signal an unresolved denial."""
    while continuation := _TRAVEL_NEGATIVE_CONTINUATION.match(tail):
        start = continuation.end()
        claim = _TRAVEL_POLICY_POSSESSION_OBJECT.match(tail, start)
        if claim:
            end = _travel_nonapplicable_policy_end(tail, claim)
            if end is None:
                return None
        else:
            other = (
                _TRAVEL_NONPOLICY_ADDITION.match(tail, start)
                or _TRAVEL_ELIDED_SUPPLEMENT.match(tail, start)
            )
            if not other:
                return None
            end = other.end()
        tail = tail[end:]
    if _TRAVEL_NONPOLICY_POSSESSION.fullmatch(tail):
        return ""
    return tail if _TRAVEL_SUPPLEMENTAL_BOUNDARY.match(tail) else None


def _travel_coverage_denial(
    declaration: str, *, continuing_denial: bool,
) -> Literal["conflict", "nonapplicable", "absent"]:
    if continuing_denial and _TRAVEL_NONPOLICY_POSSESSION.fullmatch(declaration):
        return "nonapplicable"
    if (
        continuing_denial
        and _TRAVEL_CONTINUED_DENIAL.match(declaration)
        and _TRAVEL_NEGATIVE_CONTINUATION.match(declaration)
    ):
        remainder = _travel_denial_remainder(declaration)
        if remainder is None:
            return "conflict"
        if not remainder:
            return "nonapplicable"
    for claim in _TRAVEL_POLICY_POSSESSION.finditer(declaration):
        end = _travel_nonapplicable_policy_end(declaration, claim)
        remainder = None if end is None else _travel_denial_remainder(declaration[end:])
        if remainder is None:
            return "conflict"
        if not remainder:
            return "nonapplicable"
    return "absent"


def _travel_declares_no_policy(text: str) -> bool:
    unquoted = _TRAVEL_QUOTATION.sub(" ", text)
    for statement_match in re.finditer(r"([^.!?;]+)([.!?;]?)", unquoted):
        statement, terminator = statement_match.groups()
        declaration, question_opener, _ = statement.partition("¿")
        declaration_is_question = terminator == "?" and not question_opener
        for travel in _TRAVEL_WITHOUT_POLICY.finditer(declaration):
            # A comma and an explicit «yo» can start the speaker's own clause after a report.
            prefix = _TRAVEL_ASSERTION_BOUNDARY.split(declaration[:travel.start()])[-1]
            if _TRAVEL_NONASSERTED_FRAME.search(prefix):
                continue
            condition = _TRAVEL_CONDITIONAL.search(prefix)
            if condition and not _TRAVEL_DOUBTFUL_PREFIX.search(prefix[:condition.end()]):
                continue
            local = _TRAVEL_PREDICATE_LINK.split(prefix)[-1].strip()
            # An immediate, affirmative ratification can adopt an attributed claim.
            if _TRAVEL_ATTRIBUTED_SUBJECT.fullmatch(local) and (
                declaration_is_question
                or not _TRAVEL_ATTRIBUTED_RATIFICATION.fullmatch(
                    declaration[travel.end():].rstrip(),
                )
            ):
                continue
            local = local.strip(" ,")
            if _TRAVEL_NEGATED_PREDICATE.search(local):
                continue
            # An imperfect form can carry a third-person subject. A clause with
            # an explicit subject needs «yo» for this travel predicate.
            if travel["shared_person"] and not _TRAVEL_FIRST_PERSON_SUBJECT.match(local):
                if local or declaration[travel.end():].strip(" ,"):
                    continue
            return True
    return False


def _confirmed_travel_plans(text: str) -> set[str] | None:
    """Resolve plan declarations; None signals a follow-up about the purchase itself."""
    if _travel_declares_no_policy(text):
        return set()
    plans = set()
    ambiguous_purchase = False
    text = text.replace('"', "").replace("'", "")
    named_plans = {name.removesuffix("es") for name in _TRAVEL_PLAN_NAME.findall(text)}
    previous_statement = ""
    continuing_denial = False
    for statement in re.split(r"[.!?;]", text):
        statement = statement.strip()
        if not statement:
            continue
        declaration = statement.partition("¿")[0].rstrip(" ,") or statement
        denial = _travel_coverage_denial(declaration, continuing_denial=continuing_denial)
        if denial == "conflict" or _TRAVEL_UNCERTAIN_PURCHASE.search(declaration):
            return set()
        continuing_denial = denial == "nonapplicable"
        for elided in _TRAVEL_PURCHASE_ELLIPSIS.finditer(declaration):
            antecedent = _travel_purchase_antecedent(
                _travel_antecedent(declaration, elided.start(), previous_statement),
            )
            if antecedent == "ambiguous" and len(plans) == 1:
                # A later clause may identify the policy as the subject of the doubt.
                ambiguous_purchase = True
            elif antecedent != "nonpolicy":
                return set()
        for claim, target in _travel_policy_claims(declaration):
            label = _TRAVEL_ASSERTED_LABEL.match(target)
            if (
                not claim["assertion"]
                or claim["doubt"]
                or _TRAVEL_DOUBTFUL_PREFIX.search(declaration[:claim.start()])
                or not label
                or _TRAVEL_PLAN_ALTERNATIVE.match(target[label.end():])
            ):
                return set()
            named_plans.add(label["name"].removesuffix("es"))
        for unconfirmed in _TRAVEL_UNCONFIRMED.finditer(declaration):
            if unconfirmed["policy"] or not _is_travel_diagnostic_antecedent(
                _travel_antecedent(declaration, unconfirmed.start(), previous_statement),
                plan_identified=len(plans) == 1,
            ):
                return set()
        previous_statement = statement
        if (
            _TRAVEL_CONTINUED_ALTERNATIVE.match(statement)
            or any(
                _TRAVEL_IDENTITY_DOUBT.search(statement[:named.start()].rsplit("¿", 1)[-1])
                for named in _TRAVEL_PLAN_NAME.finditer(statement)
            )
        ):
            return set()
        for match in _TRAVEL_PLAN.finditer(statement):
            prefix, suffix = statement[:match.start()], statement[match.end():]
            identity_prefix = prefix.rsplit("¿", 1)[-1]
            if (
                _TRAVEL_IDENTITY_DOUBT.search(identity_prefix)
                or _TRAVEL_UNASSERTED_REFERENCE.search(identity_prefix)
                or _TRAVEL_NEGATED_SUFFIX.match(suffix)
                or _TRAVEL_PLAN_ALTERNATIVE.match(suffix)
                or (_TRAVEL_QUALIFIED_SUFFIX.match(suffix.lstrip())
                    and _TRAVEL_IDENTITY_DOUBT.search(suffix))
            ):
                return set()
            if match["link"] and (
                not _TRAVEL_SUBJECT.fullmatch(prefix.lstrip())
                or (suffix.strip() and not _TRAVEL_FOLLOWING_QUESTION.match(suffix))
            ):
                return set()
            plans.add(match["name"].removesuffix("es"))
    if not named_plans <= plans:
        return set()
    if ambiguous_purchase and len(plans) == 1:
        return None
    return plans


def _supported_moto_procedure(text: str) -> bool:
    context = _MOTO_CONTEXT.match(text)
    event_context = bool(context and re.search(_SMALL_EVENT, context[0]))
    procedure = text[context.end():] if context else text
    if context and re.search(_MOTO, context[0]):
        procedure = _MOTO_REPAIR_REFERENCE.sub(r"\1", procedure)
    procedure = _MOTO_REPAIR_ALTERNATIVE.sub(r"\1/\2", procedure)
    for part in _MOTO_COORDINATION.split(procedure):
        step = _MOTO_QUESTION.sub("", part.strip(" ,.?"))
        if not (
            _MOTO_CONTACT_STEP.fullmatch(step)
            or _MOTO_AUTHORIZATION_STEP.fullmatch(step)
            or _MOTO_EVENT_STEP.fullmatch(step)
            or (event_context and _MOTO_EVENT_REFERENCE_STEP.fullmatch(step))
        ):
            return False
    return True


def commercial_mobility_request(
    question: str, selected_product: str | None = None,
) -> MobilityRequest | None:
    """Resolve the requested evidence family or leave identity for clarification."""

    normalized = unicodedata.normalize("NFKD", question.casefold())
    # Keep the travel verb's person distinct and preserve quotation boundaries.
    normalized = re.sub(r"\bsi\u0301(?!\w)", "sí", normalized)
    normalized = re.sub(r"\bviaje\u0301(?!\w)", "viajé", normalized)
    normalized = re.sub(r"\bviajo\u0301(?!\w)", "viajó", normalized)
    normalized = normalized.translate(str.maketrans("«»“”‘’", "\"\"\"\"''"))
    declarations = " ".join(re.sub(r"[^\x00-\x7f¿íéó]", "", normalized).split())
    text = declarations.translate(str.maketrans({"í": "i", "é": "e", "ó": "o", "¿": None}))
    if re.search(r"\b(?:v\d+|rc|responsabilidad civil|utilitarios?|pesados?)\b", text):
        return None

    topic: Topic
    if re.search(r"\bdeducible\b", text) and re.search(_DEDUCTIBLE_CASE, text):
        topic = "deductible"
    elif re.search(r"\b(?:grua|remolque)\b", text) and re.search(_RACE, text):
        topic = "tow"
    elif (re.search(_SMALL_EVENT, text) and re.search(_PROCEDURE, text)) or (
        re.search(_MOTO_CONTACT, text) and _MOTO_AUTHORIZATION_TOPIC.search(text)
    ):
        topic = "small_events"
    elif all(re.search(pattern, text) for pattern in (_TRAVEL, _ILLNESS, _MEDICAL)):
        topic = "medical_travel"
    else:
        return None

    selected = (selected_product or "").strip().casefold()
    if topic == "medical_travel":
        plans = _confirmed_travel_plans(declarations)
        if not plans or len(plans) != 1:
            return MobilityRequest(topic, None, ambiguous_purchase=plans is None)
    if topic == "small_events":
        if not _supported_moto_procedure(text):
            return MobilityRequest(topic, None, unsupported_detail=True)
    elif _ADDITIONAL_QUESTION.search(text) or (
        topic == "medical_travel" and _ADDITIONAL_MEDICAL_OBJECT.search(text)
    ):
        return MobilityRequest(topic, None, unsupported_detail=True)
    if _NEGATIVE_POLICY.search(text):
        return MobilityRequest(topic, None)

    auto, moto, travel = (bool(re.search(pattern, text)) for pattern in (_AUTO, _MOTO, _TRAVEL))
    if topic == "medical_travel":
        # Preexistence is a separate coverage question, with its own conditions.
        if re.search(
            r"\b(?:pre[- ]?exist\w*|despues de regresar|fuera del viaje|no ocurrio durante)\b",
            text,
        ):
            return MobilityRequest(topic, None, unsupported_detail=True)
        if auto or moto or selected not in ("", "viajes"):
            return MobilityRequest(topic, None)
        if plans == {"nacional"}:
            return MobilityRequest(topic, "national")
        return MobilityRequest(topic, "international")

    if topic == "small_events":
        if auto or travel or selected not in ("", "moto", "motos"):
            return MobilityRequest(topic, None)
        return MobilityRequest(topic, "moto" if moto or selected else None)

    if moto or travel or selected not in ("", "auto", "autos"):
        return MobilityRequest(topic, None)
    return MobilityRequest(topic, "auto" if auto or selected else None)
