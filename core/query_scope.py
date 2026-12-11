"""Deterministic query-scope classification for supported insurance workflows."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field

from core.mobility_scope import commercial_mobility_request

QueryScope = Literal["supported", "unsupported"]

# Bind the exclusion question to a versioned product and elapsed time since activation.
GLASS_WAITING_PERIOD_EXCLUSION = re.compile(
    r"\A\s*en\s+[^\W\d_]+(?:[ -][^\W\d_]+){0,3}\s+v\d+\s+"
    r"han\s+transcurrido\s+(?:\w+\s+){1,6}días(?:[ ,]+\w+){0,10}"
    r"\s+desde\s+la\s+activación\.\s*¿?\s*sigue\s+"
    r"excluida\s+la\s+reposición\s+del\s+cristal\s+lateral\s+"
    r"por\s+el\s+período\s+de\s+espera\s*(?:[?.!]|$)",
    re.IGNORECASE,
)

# A versioned reference must introduce both the towing limit and the request condition.
VERSIONED_TOWING_CONDITIONS = re.compile(
    r"\A\s*(?:para|en|con)\s+(?P<title>[^\W\d_]+(?:[ -][^\W\d_]+){0,3})\s+"
    r"(?P<version>v\d+)\s*,\s*¿?\s*"
    r"(?:cu[aá]l\s+es\s+el\s+)?l[ií]mite\s+de\s+distancia\s+por\s+incidente\s+"
    r"de\s+remolque\s+por\s+aver[ií]a\s+y\s+cu[aá]ndo\s+"
    r"(?:debo|se\s+debe|hay\s+que)\s+solicitar(?:lo|se)?\s*\??\s*\Z",
    re.IGNORECASE,
)

DIGITAL_PROTECTION_PRODUCT = re.compile(
    r"\bprotecci[oó]n\s+digital\s+(?:para\s+)?empresas\b", re.IGNORECASE
)
DIGITAL_PROTECTION_POLICY_TERM = re.compile(
    r"\b(?:renovar|renovaci[oó]n|renuevo|vigente|vigencia|vence|vencimiento)\b",
    re.IGNORECASE,
)

PARKING_PROPERTY_INSPECTION = re.compile(
    r"\A\s*¿?\s*(?:es\s+obligatorio\s+inspeccionar\s+el"
    r"|es\s+obligatoria\s+la\s+inspecci[oó]n\s+del)\s+predio"
    r"\s+antes\s+de\s+asegurar\s+(?:un|el)\s+parqueadero\s*\??\s*\Z",
    re.IGNORECASE,
)

# Product names need a question label, an explicit scope phrase, or a policy reference.
_PARKING_PRODUCT_NAME = (
    r"(?:rc[\s-]+parqueaderos|responsabilidad\s+civil\s+(?:(?:de|para)\s+)?parqueaderos)"
)
FORESTAL_PRODUCT = "agricola-forestal"
_FORESTAL_PRODUCT_NAME = r"agr[ií]cola[\s-]+forestal"
PLANTA_PRODUCT = "agricola-de-planta"
_PLANTA_PRODUCT_NAME = r"agr[ií]cola[\s-]+de[\s-]+planta"
COSECHA_PRODUCT = "agricola-de-cosecha"
_COSECHA_PRODUCT_NAME = r"agr[ií]cola[\s-]+de[\s-]+cosecha"
SALUD_CLASICO_PRODUCT = "salud-clasico"
_SALUD_CLASICO_SOURCE = r"de\s+(?:(?:el\s+)?(?:seguro|plan)\s+)?salud[\s-]+cl[aá]sico"
_SALUD_CLASICO_GUIDE_REFERENCE = rf"(?:brochure|folleto(?:\s+comercial)?)\s+{_SALUD_CLASICO_SOURCE}"
_SALUD_CLASICO_POLICY_REFERENCE = rf"clausulado\s+{_SALUD_CLASICO_SOURCE}"
_SALUD_CLASICO_DOCUMENT_HEADER = re.compile(
    rf"\s*seg[uú]n\s+el\s+(?:(?P<guide>{_SALUD_CLASICO_GUIDE_REFERENCE})|"
    rf"{_SALUD_CLASICO_POLICY_REFERENCE})(?:\s*[,.:;–—-]\s*|\s+|(?=¿|$))",
    re.IGNORECASE,
)
_SALUD_CLASICO_GUIDE = re.compile(
    r"¿?\s*(?:hay|existe)\s+(?:cobertura\s+de\s+)?"
    r"red\s+abierta\s+para\s+consulta\s+externa"
    r"(?:\s+con|\s*,)\s+m[eé]dicos\s+y\s+ex[aá]menes\s+de\s+laboratorio\s*\??",
    re.IGNORECASE,
)
_SALUD_CLASICO_POLICY = re.compile(
    r"¿?\s*"
    r"(?:entre\s+qui[eé]nes\s+debe\s+existir\s+acuerdo|"
    r"qui[eé]nes\s+deben\s+estar\s+de\s+acuerdo)\s+para\s+la\s+"
    r"atenci[oó]n\s+m[eé]dica\s+hospitalaria\s+domiciliaria\s*\??",
    re.IGNORECASE,
)
_BOVINE_PRODUCT_NAME = r"bovinos?(?:[\s-]+y[\s-]+b[uú]falinos?)?"
_PRODUCT_NAME = (
    rf"(?:{_PARKING_PRODUCT_NAME}|{_FORESTAL_PRODUCT_NAME}|{_PLANTA_PRODUCT_NAME}|"
    rf"{_COSECHA_PRODUCT_NAME}|{_BOVINE_PRODUCT_NAME}|autos)"
)
_COSECHA_SOURCE = rf"(?:seg[uú]n el clausulado del seguro {_COSECHA_PRODUCT_NAME}\s*,\s*)?"
_COSECHA_COVERAGE = re.compile(
    rf"{_COSECHA_SOURCE}para que opere la cobertura por un evento clim[aá]tico contratado"
    r"\s*,\s*¿?\s*c[oó]mo debe quedar la cosecha final frente a la asegurada\s*\??",
    re.IGNORECASE,
)
_COSECHA_NOTICE = re.compile(
    rf"{_COSECHA_SOURCE}¿?\s*en qu[eé] plazo debo avisar a SURA "
    r"y desde qu[eé] momento se cuenta\s*\??",
    re.IGNORECASE,
)
_PLANTA_VALUE_QUESTION = re.compile(
    rf"(?:seg[uú]n|de\s+acuerdo\s+con)\s+el\s+clausulado\s+del\s+seguro\s+"
    rf"{_PLANTA_PRODUCT_NAME}\s*,\s*¿?\s*c[oó]mo\s+se\s+calcula\s+el\s+valor\s+"
    r"asegurado\s+por\s+lote\s+y\s+d[oó]nde\s+(?:queda\s+consignado|se\s+registra)\s*\??",
    re.IGNORECASE,
)
_PLANTA_CLAIM_QUESTION = re.compile(
    rf"(?:seg[uú]n|de\s+acuerdo\s+con)\s+la\s+ficha\s+comercial\s+del\s+seguro\s+"
    rf"{_PLANTA_PRODUCT_NAME}\s*,\s*¿?\s*cu[aá]ndo\s+"
    r"(?:me\s+contactan|se\s+comunican\s+conmigo)\s+despu[eé]s\s+de\s+"
    r"presentar\s+(?:la|mi)\s+reclamaci[oó]n\s+y\s+cu[aá]ndo\s+(?:me\s+)?responden\s+"
    r"(?:una\s+vez\s+completa\s+la\s+documentaci[oó]n|"
    r"cuando\s+la\s+documentaci[oó]n\s+est[eé]\s+en\s+orden)\s*\??",
    re.IGNORECASE,
)
_FIRE = re.compile(r"\bincendios?\b", re.IGNORECASE)
_FORESTAL_INSURANCE_PRODUCT = rf"(?:(?:de|del|para)\s+)?{_FORESTAL_PRODUCT_NAME}"
_FORESTAL_INSURANCE = rf"(?:seguro|p[oó]liza)\s+{_FORESTAL_INSURANCE_PRODUCT}"
_FIRE_AMOUNT_QUESTION = (
    r"(?:qu[eé]\s+(?:valor|monto|importe)\s+(?:se\s+)?(?:paga|indemniza|reconoce)|"
    r"cu[aá]nto\s+(?:se\s+)?(?:paga|indemniza|reconoce)|"
    r"cu[aá]l\s+es\s+(?:el\s+(?:valor|monto|importe)|la\s+indemnizaci[oó]n))"
)
_FIRE_COVERAGE_QUESTION = re.compile(
    rf"\A(?:(?:qu[eé]\s+)?(?:(?:el|la)\s+{_FORESTAL_INSURANCE}\s+)?(?:cubre|ampara)|"
    rf"{_FIRE_AMOUNT_QUESTION}|cu[aá]l\s+es\s+la\s+cobertura\s+b[aá]sica)\b",
    re.IGNORECASE,
)
_PASSIVE_FIRE_COVERAGE_QUESTION = re.compile(
    r"est[aá]\s+cubierto\s+(?:el\s+)?da[ñn]o\s+material\s+por\s+(?:un\s+)?incendio"
    r"(?:\s+(?:de|a)\s+un\s+[aá]rbol)?",
    re.IGNORECASE,
)
_OTHER_FIRE_ASPECT = re.compile(
    r"\b(?:exclusi[oó]n|exclusiones|exclu(?:ye|yen|id[oa]s?)|deducibles?)\b",
    re.IGNORECASE,
)
_ENVIRONMENTAL_SERVICE = re.compile(
    r"\A(?:qu[eé]|cu[aá]l(?:es)?)\s+(?:(?:es|son)\s+(?:el|los)\s+)?"
    r"(?:servicios?|taller(?:es)?)\s+(?:de\s+)?(?:gesti[oó]n\s+)?ambiental(?:es)?\b",
    re.IGNORECASE,
)
_COMMERCIAL_SHEET_NAME = r"(?:fichas?\s+comercial(?:es)?|propuesta\s+de\s+valor)"
_SERVICE_VERB = r"(?:ofrece|presenta|incluye|brinda)"
_SERVICE_OWNER = (
    rf"(?:(?:el|la)\s+)?(?:{_FORESTAL_INSURANCE}|"
    rf"{_COMMERCIAL_SHEET_NAME}(?:\s+del\s+{_FORESTAL_INSURANCE})?|(?:seguros\s+)?sura)"
)
_SERVICE_RECIPIENT = (
    rf"\s+(?:a|para)\s+(?:los\s+|sus\s+)?clientes(?:\s+del\s+{_FORESTAL_INSURANCE})?"
)
_FORESTAL_SERVICE_OFFER = re.compile(
    rf"\s+(?:{_SERVICE_VERB}(?:\s+{_SERVICE_OWNER}(?:{_SERVICE_RECIPIENT})?|"
    rf"{_SERVICE_RECIPIENT}\s+{_SERVICE_OWNER})|"
    rf"se\s+{_SERVICE_VERB}(?:\s+con\s+el\s+{_FORESTAL_INSURANCE})?"
    rf"(?:{_SERVICE_RECIPIENT})?)",
    re.IGNORECASE,
)
_UNISSUED_ANNEX_CONDITION = (
    r"\bsi\s+no\s+se\s+ha\s+emitido\s+(?:(?:ning[uú]n|un)\s+)?anexo\b"
)
_FORESTAL_POLICY_LINK = (
    r"\b(?:seg[uú]n|en|(?:de\s+acuerdo\s+)?con|consulta|usa|utiliza)"
)
_FORESTAL_POLICY_REQUEST = re.compile(
    rf"{_FORESTAL_POLICY_LINK}\s+(?:(?:las?|una)\s+)?p[oó]lizas?\b",
    re.IGNORECASE,
)
_FORESTAL_PAYOUT_SOURCE = (
    rf"(?:{_FORESTAL_POLICY_LINK}\s+(?:(?:la|una)\s+)?p[oó]liza\s+"
    rf"(?:(?:de|del)\s+)?(?:seguro\s+)?{_FORESTAL_PRODUCT_NAME}|"
    rf"(?:en|para)\s+el\s+seguro\s+{_FORESTAL_INSURANCE_PRODUCT})"
)
_FIRE_PAYOUT = rf"{_FIRE_AMOUNT_QUESTION}\s+por\s+(?:un\s+)?incendios?"
_FORESTAL_FIRE_PAYOUT = (
    rf"(?:{_FORESTAL_PAYOUT_SOURCE}\s*,\s*¿?\s*{_FIRE_PAYOUT}|"
    rf"¿?\s*{_FIRE_PAYOUT}\s+{_FORESTAL_PAYOUT_SOURCE})"
)
_FORESTAL_PAYOUT_WITHOUT_ANNEX = re.compile(
    rf"\s*¿?\s*(?:{_UNISSUED_ANNEX_CONDITION}\s*,\s*{_FORESTAL_FIRE_PAYOUT}|"
    rf"{_FORESTAL_FIRE_PAYOUT}(?:\s*,)?\s+{_UNISSUED_ANNEX_CONDITION})\s*\??\s*",
    re.IGNORECASE,
)
_FORESTAL_SOURCE_TYPES = (
    ("guide", re.compile(rf"\b{_COMMERCIAL_SHEET_NAME}\b", re.IGNORECASE)),
    ("policy", _FORESTAL_POLICY_REQUEST),
    ("annex", re.compile(r"\banexos?\b", re.IGNORECASE)),
    ("faq", re.compile(r"\b(?:faq|preguntas frecuentes)\b", re.IGNORECASE)),
    ("form", re.compile(r"\b(?:formatos?|formularios?)\b", re.IGNORECASE)),
)
_RC_PRODUCT_NAMES = {
    "rc-talleres": r"talleres",
    "rc-hoteles": r"hoteles",
    "rc-veterinarios": r"(?:profesional\s+)?veterinarios?",
}
_RC_PRODUCT_PREFIX = r"(?:rc[\s-]+|responsabilidad\s+civil\s+(?:(?:de|para)\s+)?)"
_RC_PRODUCT = re.compile(
    rf"\b{_RC_PRODUCT_PREFIX}(?:{'|'.join(_RC_PRODUCT_NAMES.values())})\b", re.IGNORECASE
)
_RC_PRODUCT_WITH_PARKING = re.compile(
    rf"(?:{_RC_PRODUCT.pattern}|\b{_PARKING_PRODUCT_NAME}\b)", re.IGNORECASE
)
_PROFORMA_PRODUCT_NAMES = {
    **_RC_PRODUCT_NAMES,
    "rc-parqueaderos": r"parqueaderos",
    "auto": r"autos?",
    "renta-diaria": r"renta[\s-]+diaria",
}
_RC_PROFORMA_OWNER = re.compile(
    rf"\s+(?:de|del)\s+(?:(?:los|las|el|la)\s+)?(?:{_RC_PRODUCT_PREFIX})?"
    rf"(?P<name>{'|'.join(_PROFORMA_PRODUCT_NAMES.values())})\b", re.IGNORECASE
)
_GUIDE_NOUN = r"(?:gu[ií]as?|manual(?:es)?|instructivos?)"
_EXPLICIT_GUIDE = re.compile(
    rf"\b(?:lineamientos|{_GUIDE_NOUN}\s+(?:de\s+(?:(?:la|las)\s+)?"
    r"(?:suscripci[oó]n|proformas?)|para\s+suscribir)"
    rf"|(?:seg[uú]n|en|consulta(?:r)?|usa(?:r)?|utiliza(?:r)?)\s+(?:(?:el|la|un|una)\s+)?{_GUIDE_NOUN})\b",
    re.IGNORECASE,
)
_RC_QUESTION_SENTENCE = re.compile(
    r"(?P<intro>[^.!?¿;\n]*)¿(?P<marked>[^?¿]+)(?:\?|$)"
    r"|(?P<unmarked>[^.!?¿;\n]+)\?"
)
_RC_QUESTION_COORDINATION = re.compile(
    r"(?:,\s*|\s+)(?:y|o|e)\s+(?=(?:qu[eé]|cu[aá]l(?:es)?|cu[aá]nt[oa]s?|"
    r"c[oó]mo|d[oó]nde|cuándo|se exige|aplica)\b)",
    re.IGNORECASE,
)
_RC_INLINE_QUESTION = re.compile(
    r",\s*(?=(?:qu[eé]|cu[aá]l(?:es)?|cu[aá]nt[oa]s?|c[oó]mo|"
    r"d[oó]nde|cuándo|se exige|aplica)\b)",
    re.IGNORECASE,
)
_DOCUMENT_REQUEST = re.compile(
    r"\A\s*(?:usa|utiliza|consulta|quiero|solicito|responde\s+(?:con|seg[uú]n))\b",
    re.IGNORECASE,
)
_EXPLICIT_POLICY = re.compile(
    r"\b(?:clausulados?|condiciones\s+generales)\b", re.IGNORECASE
)
_RC_UNDERWRITING = re.compile(
    r"\b(?:suscri\w*|requisitos?\s+de\s+aseguramiento|pruebas?\s+de\s+ruta|"
    r"(?:contratar|adquirir)\s+(?:(?:el|un|este)\s+)?seguro|"
    r"asegurar\s+(?:(?:a|el|un|este|los|unos)\s+)*hotel(?:es)?|"
    r"hotel(?:es)?\s+(?:sea|sean|es|son)\s+asegurable[s]?)\b",
    re.IGNORECASE,
)
_RC_POLICY = re.compile(
    r"\b(?:clausulados?|cl[aá]usulas?|p[oó]lizas?|coberturas?|cubr\w*|ampar\w*|"
    r"cubiert[oa]s?|exclusi\w*|lesiones?|siniestros?)\b",
    re.IGNORECASE,
)
_RC_REPLACEMENT = re.compile(r"\bveh[ií]culos?\s+(?:sustitutos?|de\s+reemplazo)\b", re.IGNORECASE)
_RC_VET_STUDENT = re.compile(
    r"\b(?:estudiantes?|practicantes?)\s+de\s+(?:medicina\s+)?veterinaria\b",
    re.IGNORECASE,
)
_POLICY_LABEL = r"(?:p[oó]liza|seguro|producto)\s+(?:(?:de|del|para)\s+)?"
_PRODUCT_INTRO = r"(?:en|para|seg[uú]n|sobre|con|bajo)\s+(?:(?:el|la|mi|su)\s+)?"
_LEADING_PRODUCT = re.compile(
    rf"\A\s*¿?\s*(?:{_PRODUCT_INTRO})?(?:{_POLICY_LABEL})?(?P<name>{_PRODUCT_NAME})"
    r"\s*(?:[:,]\s*|(?=¿|es\s+obligatori[oa]\b|si\s+un\s+tercero\b))",
    re.IGNORECASE,
)
_TRAILING_PRODUCT = re.compile(
    rf"(?:,\s*|\s+){_PRODUCT_INTRO}(?:{_POLICY_LABEL})?(?P<name>{_PRODUCT_NAME})"
    r"\s*(?=\??\s*\Z)",
    re.IGNORECASE,
)
_POLICY_PRODUCT = re.compile(
    rf"\b(?:{_POLICY_LABEL}|clausulados?\s+(?:(?:de|del)\s+)?)(?P<name>{_PRODUCT_NAME})\b",
    re.IGNORECASE,
)
_NEGATED_PRODUCT = re.compile(
    r"\b(?:sin|excepto|descarto|descartamos|se\s+descarta|"
    r"no(?:\s+(?:es|en|para|me\s+refiero\s+a|se\s+refiere\s+a|se\s+trata\s+de))?)"
    r"\s*(?:(?:el|la|mi|su|un|una)\s+)?\s*\Z",
    re.IGNORECASE,
)
_PRODUCT_CLAUSE_BREAK = re.compile(r"([,.!?;:\n]|\b(?:pero|sino|sin embargo)\b)", re.IGNORECASE)
_PRODUCT_OWNER = (
    r"(?:\s+(?:de|del)\s+(?:(?:el|la|mi|su|nuestro)\s+)?(?:cliente|titular|asegurad[oa]))?"
)
_PRODUCT_SUBJECT_INTRO = re.compile(r"\s*(?:(?:el|la|un|una|mi|su|nuestro)\s+)?", re.IGNORECASE)
_CASE = r"(?:el|este|ese|aquel|mi|tu|su|nuestro|vuestro)\s+caso"
_CASE_IDENTITY = (
    rf"(?:{_CASE}|(?:el|la)\s+(?:(?:p[oó]liza|seguro|producto)\s+)?"
    rf"(?:correct[oa]|aplicable|de\s+{_CASE}|del\s+caso))"
)
_PRODUCT_CASE_PREDICATE = re.compile(
    rf"\A{_PRODUCT_OWNER}\s+(?P<negation>no\s+)?"
    rf"(?:(?:(?P<tentative>podr[ií]a\s+ser|puede\s+ser)|es|sea|fuera)\s+{_CASE_IDENTITY}"
    rf"|correspond[ea]\s+(?:a\s+{_CASE_IDENTITY}|al\s+caso))\b",
    re.IGNORECASE,
)
_PRODUCT_DISCARDED = re.compile(
    rf"\A{_PRODUCT_OWNER}\s+(?:(?:queda|qued[oó]|est[aá]|fue)\s+descartad[oa]|se\s+descarta)\b",
    re.IGNORECASE,
)
_UNCERTAIN_PRODUCT = re.compile(
    r"\b(?:(?:no\s+(?:s[eé]|sabemos|tengo\s+claro|estoy\s+segur[oa])|dud[oa]|dudamos)"
    r"\s+(?:(?:de\s+)?(?:si|que))|si|quiz[aá]s?|tal\s+vez|puede\s+que)\s+"
    r"(?P<identity>(?:es|sea|fuera|se\s+trata\s+de)\s+)?(?:(?:el|la|mi|su|un|una)\s+)?\Z",
    re.IGNORECASE,
)

LIVESTOCK_INSURANCE = re.compile(
    r"\b(?:asegurar(?:lo|los)?\b(?!\s+que\b)|clausulado\b|"
    r"(?:el|un|mi|este)\s+seguro\b|seguro\s+(?:bovino|ganadero|para|de)\b)",
    re.IGNORECASE,
)
LIVESTOCK_SUBJECT = re.compile(r"\b(?:hatos?|ganado|bovinos?|bufalinos?|búfalos?)\b", re.IGNORECASE)
PET_SUBJECT = re.compile(r"\bmascotas?\b", re.IGNORECASE)
PET_INSURANCE_ADMISSION = re.compile(
    r"\b(?:especies?\b|edad\s+de\s+(?:ingreso|admisi[oó]n|aseguramiento)\b|renov\w*\b)",
    re.IGNORECASE,
)
# Require a noun context for "seguro", which can also describe safety.
PET_INSURANCE_CONTEXT = re.compile(
    r"\b(?:(?:al|del|el|un|mi|tu|su|este|ese|contratar)\s+seguro"
    r"|seguro\s+de\s+mascotas?|asegurad[ao]s?|asegurar(?!\s+que\b)|p[oó]lizas?)\b"
    r"|^\s*¿?\s*seguro\s+para\s+mascotas?\b",
    re.IGNORECASE,
)
PET_LEGAL_REIMBURSEMENT = re.compile(r"\b(?:reembols\w*|honorarios?)\b", re.IGNORECASE)
PET_COVERED_DAMAGE = re.compile(r"\bdaños?\s+cubiertos?\b", re.IGNORECASE)
CLAIM_PHOTO = re.compile(r"\b(?:fotos?|fotograf[ií]as?)\b", re.IGNORECASE)
WIDE_SHOT = re.compile(r"\bplanos?\s+general(?:es)?\b", re.IGNORECASE)
CLAIM_EVIDENCE = re.compile(
    r"\b(?:sustentar|respaldar|documentar|acreditar|evidencia|prueba|soporte)\b",
    re.IGNORECASE,
)
# An unqualified claim can refer to the guide. A qualifier must signal insurance.
INSURANCE_CLAIM = re.compile(
    r"\breclamaci(?:[oó]n|ones)\b"
    r"(?=\s*(?:[?!.;,]|$|(?:del\s+seguro|ante\s+la\s+aseguradora)\b))",
    re.IGNORECASE,
)

_CODE_DASH = r"\s*[-‐‑–—]\s*"
_PROFORMA_CODE = re.compile(
    rf"\b(?:proforma\s*:?\s+(?:n(?:[úu]mero|[.°º])?\s+)?"
    rf"|(?=f(?:{_CODE_DASH}\d+){{3}}(?![\w-])))"
    rf"([a-z]+(?:{_CODE_DASH}\d+)+)(?![\w-])",
    re.IGNORECASE,
)
_RENTA_VARIANT = re.compile(
    r"\brenta\s+diaria(?:\s+|\s*[-–—]\s*)(pas|pos)\b"
    r"(?:\s+(?:y|o|vs\.?)\s+(pas|pos)\b)?"
    r"|\b(pas|pos)\s+de(?:l\s+plan)?\s+renta\s+diaria\b",
    re.IGNORECASE,
)
_POLICY_REFERENCE_INTENT = re.compile(
    r"\b(?:clausulado|cl[aá]usulas?|asegur\w*|p[oó]lizas?|cotizantes?|beneficiarios?)\b"
    r"|\b(?:edad|a[ñn]os)\b.{0,45}"
    r"\b(?:ingres\w*|admi\w*|afilia\w*|contrat\w*|entrar|permanencia)\b",
    re.IGNORECASE,
)

SUPPORTED_QUERY_TOKENS = {
    "asistencia",
    "assist",
    "arl",
    "auto",
    "autos",
    "accident",
    "accidente",
    "authorization",
    "autorizacion",
    "autorización",
    "benefit",
    "beneficio",
    "bici",
    "bicicleta",
    "bicicletas",
    "bicis",
    "claim",
    "choque",
    "clause",
    "clausula",
    "cláusula",
    "compare",
    "comparison",
    "copay",
    "copago",
    "comparacion",
    "comparación",
    "comparar",
    "complementario",
    "coverage",
    "cobertura",
    "covered",
    "cotizador",
    "deductible",
    "deducible",
    "declinacion",
    "declinación",
    "difference",
    "diferencia",
    "endorsement",
    "endoso",
    "exclusion",
    "exclusión",
    "afiliacion",
    "afiliación",
    "asegurabilidad",
    "factura",
    "hospital",
    "hospitalizacion",
    "hospitalización",
    "insurance",
    "intermediacion",
    "intermediación",
    "intermediario",
    "intermediarios",
    "laborales",
    "poliza",
    "policy",
    "póliza",
    "pac",
    "pospuestos",
    "premium",
    "prima",
    "procedure",
    "procedimiento",
    "registro",
    "reembolso",
    "reimbursement",
    "restriccion",
    "restriction",
    "restricción",
    "evento",
    "eventos",
    "facturacion",
    "facturación",
    "moto",
    "motos",
    "movilidad",
    "muevete",
    "muévete",
    "polizas",
    "pólizas",
    "suscripcion",
    "suscripción",
    "siniestro",
    "soat",
    "patineta",
    "patinetas",
    "tarifa",
    "tarifas",
    "transito",
    "tránsito",
    "travel",
    "utilitario",
    "utilitarios",
    "vehiculo",
    "vehículo",
    "viaje",
    "viajes",
    "versus",
    "vs",
    "pesado",
    "pesados",
    "riesgos",
    "rui",
}


class QueryScopeDecision(BaseModel):
    """Typed scope decision for one user query."""

    scope: QueryScope
    reason: str = Field(min_length=1)


@dataclass(frozen=True)
class ProformaReference:
    codes: frozenset[str]
    variants: frozenset[str]
    subject: str


@dataclass(frozen=True)
class TurnProductContext:
    affirmed: frozenset[str]
    excluded: frozenset[str]
    subject: str


def canonical_turn_product(name: str) -> str:
    """Canonicalize the product names handled by the turn-context questions."""

    if re.fullmatch(_PARKING_PRODUCT_NAME, name, re.IGNORECASE):
        return "rc-parqueaderos"
    if re.fullmatch(_FORESTAL_PRODUCT_NAME, name.strip(), re.IGNORECASE):
        return FORESTAL_PRODUCT
    if re.fullmatch(_PLANTA_PRODUCT_NAME, name.strip(), re.IGNORECASE):
        return PLANTA_PRODUCT
    if re.fullmatch(_COSECHA_PRODUCT_NAME, name.strip(), re.IGNORECASE):
        return COSECHA_PRODUCT
    if re.fullmatch(_BOVINE_PRODUCT_NAME, name.strip(), re.IGNORECASE):
        return "bovino-y-bufalino"
    name = name.strip()
    normalized = re.sub(r"[\s-]+", "-", name.casefold())
    if normalized in _PROFORMA_PRODUCT_NAMES:
        return normalized
    for product, suffix in _PROFORMA_PRODUCT_NAMES.items():
        if re.fullmatch(rf"(?:{_RC_PRODUCT_PREFIX})?{suffix}", name, re.IGNORECASE):
            return product
    return name


def rc_request_parts(query: str, *, include_introductions: bool = False) -> tuple[str, ...]:
    """Separate what is asked from earlier declarative context in an RC request."""

    questions = []
    for match in _RC_QUESTION_SENTENCE.finditer(query):
        if match["marked"] is None:
            body = match["unmarked"]
        else:
            intro = match["intro"] if include_introductions else ""
            body = f"{intro} {match['marked']}"
        if match["marked"] is None and not include_introductions:
            body = _RC_INLINE_QUESTION.split(body, maxsplit=1)[-1]
        questions.extend(_RC_QUESTION_COORDINATION.split(body))
    if not questions:
        unmarked = [part.strip() for part in re.split(r"[.!;\n]+", query) if part.strip()]
        if unmarked:
            body = unmarked[-1]
            if not include_introductions:
                body = _RC_INLINE_QUESTION.split(body, maxsplit=1)[-1]
            questions = _RC_QUESTION_COORDINATION.split(body)
    return tuple(question.strip() for question in questions if question.strip())


def _document_request_parts(query: str) -> tuple[str, ...]:
    requests = tuple(part for part in re.split(r"[.!;\n]+", query)
                     if _DOCUMENT_REQUEST.match(part))
    return (*rc_request_parts(query, include_introductions=True), *requests)


def explicit_rc_document_types(query: str) -> frozenset[str]:
    """Find documents explicitly requested in the question or its introduction."""

    requested = _document_request_parts(query)
    matches = (("guide", _EXPLICIT_GUIDE), ("policy", _EXPLICIT_POLICY))
    return frozenset(
        kind for kind, pattern in matches if any(pattern.search(part) for part in requested)
    )


def rc_document_type(query: str) -> str | None:
    """Resolve explicit document names before inferring type from the subject."""

    explicit = explicit_rc_document_types(query)
    if explicit:
        return next(iter(explicit)) if len(explicit) == 1 else None
    requested = " ".join(rc_request_parts(query))
    introduced = " ".join(rc_request_parts(query, include_introductions=True))
    hotel_admission_detail = re.search(
        r"\b(?:registro|rnt|operaci[oó]n|operando|antig[uü]edad)\b",
        requested, re.IGNORECASE,
    )
    if _RC_UNDERWRITING.search(requested) or (
        hotel_admission_detail and _RC_UNDERWRITING.search(introduced)
    ):
        return "guide"
    if _RC_POLICY.search(requested) or _RC_REPLACEMENT.search(requested):
        return "policy"
    return None


def _asks_about_forestal_service(question: str) -> bool:
    service = _ENVIRONMENTAL_SERVICE.match(question)
    return service is not None and _FORESTAL_SERVICE_OFFER.fullmatch(
        question, service.end(),
    ) is not None


def forestal_document_type(context: TurnProductContext) -> str | None:
    """Identify supported questions about the named forestry insurance."""

    if FORESTAL_PRODUCT not in context.affirmed:
        return None
    questions = rc_request_parts(context.subject)
    if not questions:
        return None
    if all(
        (_PASSIVE_FIRE_COVERAGE_QUESTION.fullmatch(part)
         or (_FIRE_COVERAGE_QUESTION.match(part) and _FIRE.search(part)))
        and not _OTHER_FIRE_ASPECT.search(part)
        for part in questions
    ):
        return "policy"
    if all(map(_asks_about_forestal_service, questions)):
        return "guide"
    return None


def planta_document_type(context: TurnProductContext) -> str | None:
    """Select the requested Planta document for a supported, single-product question."""

    if context.affirmed != {PLANTA_PRODUCT} or PLANTA_PRODUCT in context.excluded:
        return None
    if _PLANTA_VALUE_QUESTION.fullmatch(context.subject):
        return "policy"
    if _PLANTA_CLAIM_QUESTION.fullmatch(context.subject):
        return "guide"
    return None


def cosecha_topic(context: TurnProductContext) -> Literal["coverage", "notice"] | None:
    """Recognize the two bounded Cosecha questions without assuming a policy."""

    if context.affirmed - {COSECHA_PRODUCT} or COSECHA_PRODUCT in context.excluded:
        return None
    if _COSECHA_COVERAGE.fullmatch(context.subject):
        return "coverage"
    if _COSECHA_NOTICE.fullmatch(context.subject):
        return "notice"
    return None


def explicit_forestal_document_types(query: str) -> frozenset[str]:
    """Recognize explicitly requested document types, including incompatible sources."""
    # Check the whole request before discarding the simple premise for source detection.
    source_query = query
    if _FORESTAL_PAYOUT_WITHOUT_ANNEX.fullmatch(query):
        source_query = re.sub(_UNISSUED_ANNEX_CONDITION, "", query, count=1, flags=re.IGNORECASE)
    subject = parse_turn_product_context(source_query).subject
    requested = (*_document_request_parts(source_query), *_document_request_parts(subject))
    return explicit_rc_document_types(query) | {
        kind for kind, pattern in _FORESTAL_SOURCE_TYPES
        if any(pattern.search(part) for part in requested)
    }


def _product_reference_status(
    before: str, after: str, *, interrogative: bool,
) -> tuple[Literal["affirmed", "excluded", "uncertain"], bool]:
    before = before.lstrip(" ¿\t")
    predicate = _PRODUCT_CASE_PREDICATE.match(after)
    discarded = _PRODUCT_DISCARDED.match(after)
    doubt = _UNCERTAIN_PRODUCT.search(before)
    negative = _NEGATED_PRODUCT.search(before)
    identity = predicate or discarded
    ownership_only = re.fullmatch(_PRODUCT_OWNER, after.rstrip(), re.IGNORECASE) is not None
    identity_only = (
        (bool(_PRODUCT_SUBJECT_INTRO.fullmatch(before)) or bool(doubt and doubt.start() == 0))
        and bool(identity and not after[identity.end():].strip())
    )
    if doubt and (doubt["identity"] or identity or ownership_only):
        return "uncertain", identity_only or (doubt.start() == 0 and ownership_only)
    if predicate and (predicate["tentative"] or interrogative):
        return "uncertain", identity_only
    if negative or discarded or (predicate and predicate["negation"]):
        negative_only = bool(negative and negative.start() == 0 and ownership_only)
        return "excluded", identity_only or negative_only
    return "affirmed", identity_only


def parse_turn_product_context(query: str) -> TurnProductContext:
    """Resolve product identity claims without treating coverage as an identity claim."""

    affirmed = set()
    excluded = set()
    for pattern in (_LEADING_PRODUCT, _TRAILING_PRODUCT):
        match = pattern.search(query)
        if match:
            before = _PRODUCT_CLAUSE_BREAK.split(query[:match.start()])[-1]
            after = _PRODUCT_CLAUSE_BREAK.split(query[match.end():], maxsplit=1)[0]
            status, _ = _product_reference_status(before, after, interrogative=False)
            if status == "affirmed":
                affirmed.add(canonical_turn_product(match["name"]))
                query = (query[:match.start()] + query[match.end():]).strip()
            elif status == "excluded":
                excluded.add(canonical_turn_product(match["name"]))
    clauses = _PRODUCT_CLAUSE_BREAK.split(query)
    rc_pattern = (
        _RC_PRODUCT_WITH_PARKING
        if _RC_PRODUCT.search(query) or _PROFORMA_CODE.search(query) else _RC_PRODUCT
    )
    subject = []
    for index in range(0, len(clauses), 2):
        clause = clauses[index]
        separator = clauses[index + 1] if index + 1 < len(clauses) else ""
        identity_only = False
        for match in _POLICY_PRODUCT.finditer(clause):
            status, is_identity = _product_reference_status(
                clause[:match.start()],
                clause[match.end():],
                interrogative=separator == "?" or clause.lstrip().startswith("¿"),
            )
            identity_only |= is_identity
            if status == "affirmed":
                affirmed.add(canonical_turn_product(match["name"]))
            elif status == "excluded":
                excluded.add(canonical_turn_product(match["name"]))
        for match in rc_pattern.finditer(clause):
            before = re.sub(rf"{_POLICY_LABEL}\Z", "", clause[:match.start()], flags=re.IGNORECASE)
            status, is_identity = _product_reference_status(
                before, clause[match.end():],
                interrogative=separator == "?" or clause.lstrip().startswith("¿"),
            )
            identity_only |= is_identity
            if status == "affirmed":
                affirmed.add(canonical_turn_product(match[0]))
            elif status == "excluded":
                excluded.add(canonical_turn_product(match[0]))
        if not identity_only:
            subject.extend((clause, separator))
    for reference in _PROFORMA_CODE.finditer(query):
        owner = _RC_PROFORMA_OWNER.match(query, reference.end())
        if owner:
            affirmed.add(canonical_turn_product(owner["name"]))
    if (
        not affirmed and not excluded
        and _RC_VET_STUDENT.search(query) and _RC_UNDERWRITING.search(query)
    ):
        affirmed.add("rc-veterinarios")
    return TurnProductContext(
        affirmed=frozenset(affirmed),
        excluded=frozenset(excluded),
        subject="".join(subject).strip() or query,
    )


def is_rc_document_product(product: str | None) -> bool:
    return product in _RC_PRODUCT_NAMES


def parse_proforma_reference(text: str) -> ProformaReference | None:
    """Separate explicit policy identity from the subject to be retrieved."""

    codes = frozenset(
        re.sub(_CODE_DASH, "-", match[1]).upper() for match in _PROFORMA_CODE.finditer(text)
    )
    variants = frozenset(
        variant.upper()
        for match in _RENTA_VARIANT.finditer(text)
        for variant in match.groups()
        if variant is not None
    )
    if not (codes or variants):
        return None
    subject = _RENTA_VARIANT.sub(" ", _PROFORMA_CODE.sub(" ", text)).strip()
    return ProformaReference(codes=codes, variants=variants, subject=subject)


def matches_versioned_towing_policy(
    user_query: str, policy_documents: Iterable[tuple[str, str | None]]
) -> bool:
    """Check a towing query against policy metadata already available to the caller."""
    match = VERSIONED_TOWING_CONDITIONS.search(user_query)
    if match is None:
        return False
    version = match["version"].casefold()
    reference = f"{match['title'].casefold()} {version}"
    for name, document_version in policy_documents:
        if document_version is None or document_version.strip().casefold() != version:
            continue
        title = " ".join(name.casefold().split()).removeprefix("ficticio — ")
        if title.removeprefix("póliza ").removeprefix("poliza ") == reference:
            return True
    return False


def salud_clasico_document_type(user_query: str) -> Literal["guide", "policy"] | None:
    """Identify either explicit Salud Clásico source and its supported question."""
    text = user_query.strip()
    header = _SALUD_CLASICO_DOCUMENT_HEADER.match(text)
    if not header:
        return None
    if header["guide"] and _SALUD_CLASICO_GUIDE.fullmatch(text, header.end()):
        return "guide"
    if not header["guide"] and _SALUD_CLASICO_POLICY.fullmatch(text, header.end()):
        return "policy"
    return None


AdvisorDocumentTopic = Literal[
    "theft", "cargo", "bariatric", "home_admission",
    "salud_form", "salud_pre_post", "salud_elective", "salud_sclerotherapy",
    "salud_brochure_cover", "salud_open_network_count", "salud_brochure_pre_post",
    "salud_program_duration",
]

# The source and the requested detail both matter. A mention in a narrative
# sentence cannot select one of these passages.
SALUD_PAGE_TOPICS = frozenset({
    "salud_form", "salud_pre_post", "salud_elective", "salud_sclerotherapy",
    "salud_brochure_cover", "salud_open_network_count", "salud_brochure_pre_post",
    "salud_program_duration",
})
_SALUD_GUIDE_PAGE_TOPICS = frozenset({
    "salud_brochure_cover", "salud_open_network_count", "salud_brochure_pre_post",
    "salud_program_duration",
})
# These expressions bind the question word to the requested attribute.
# A month mentioned as context does not turn a payment question into a waiting period.
_SALUD_ELECTIVE_SUBJECT = (
    r"(?:cirugias? (?:programadas?|electivas?)|tratamientos quirurgicos "
    r"(?:hospitalarios o ambulatorios )?(?:programados|electivos))"
)
_SALUD_WAITING_REQUEST = (
    r"(?:(?:cuando|desde cuando|desde que mes|en que mes|a partir de que mes) "
    r"(?:inicia|empieza|comienza|aplica|rige|se inicia|se activa|arranca) "
    r"(?:(?:el|la|su) )?(?:(?:fila general|carencia|cobertura) (?:de (?:la |las )?)?)?|"
    r"(?:cual es|cuanto dura|que) (?:la |el )?"
    r"(?:carencia|plazo de carencia|periodo de carencia|plazo de inicio) "
    r"(?:de (?:(?:la|las) )?|del (?:anexo|endoso) de )|"
    r"(?:cual es|cuando es) (?:el )?inicio de (?:la )?cobertura de (?:la |las )?)"
)
_SALUD_OBESITY_PROGRAM = r"(?:el )?(?:programa|acompanamiento) (?:de|para la) obesidad"
_SALUD_PAGE_REQUESTS = {
    "salud_form": (r"\b(?:clausulado|proforma)\b", r"\bnota tecnica\b",
                   r"\b(?:fecha|codigo[s]?|proforma)\b"),
    "salud_brochure_cover": (r"\bportada\b", r"\b(?:fecha|proforma|fecha de edicion)\b"),
    "salud_open_network_count": (
        r"\bred abierta\b", r"\bespecialistas?\b",
        r"\b(?:cuantos|cuantos medicos|unidad|cifra|numero|cantidad|conteo)\b",
    ),
    "salud_elective": (rf"^{_SALUD_WAITING_REQUEST}{_SALUD_ELECTIVE_SUBJECT}\b",),
    "salud_sclerotherapy": (
        rf"^(?:{_SALUD_WAITING_REQUEST}|cuales son las condiciones de "
        r"(?:continuidad y red|red y continuidad) (?:de |para la ))escleroterapia\b",
    ),
    "salud_program_duration": (
        rf"^(?:(?:cuanto dura|cuantos meses dura|cuantos meses comprende) "
        rf"(?:(?:la intervencion|el seguimiento) (?:del|de) )?{_SALUD_OBESITY_PROGRAM}|"
        rf"(?:cual es|que indica) la duracion (?:del|de) {_SALUD_OBESITY_PROGRAM}|"
        rf"como se distribuyen los meses (?:de )?intervencion y seguimiento (?:del|de) "
        rf"{_SALUD_OBESITY_PROGRAM})\b",
    ),
}
_SALUD_PAGE_COMPANIONS = {
    "salud_brochure_pre_post": r"que plazo",
    "salud_pre_post": (
        r"que relacion (?:directa )?deben tener(?: con la (?:hospitalizacion|cirugia))?"
    ),
    "salud_elective": r"que (?:nota|observacion|condicion)(?: especifica)? (?:acompana|aplica) "
                      r"(?:a |para )(?:la )?vasectomia (?:o|y) tubectomia",
    "salud_sclerotherapy": r"cuales son las condiciones de (?:continuidad y red|red y continuidad)",
    "salud_open_network_count": r"que unidad (?:usa|utiliza|emplea) para (?:los )?especialistas",
}
_SALUD_PRE_POST_REQUEST = (
    r"\bmedicamentos?\b", r"\b(?:pre y post|pre y pos|antes.*despues|previos.*posteriores)\b",
    r"\b(?:hospitalarios?|hospitalizacion|hospitalaria|quirurgicos?)\b",
    r"\b(?:dias|plazo|ventana|periodo|duracion|que relacion|cuanto|tiempo|condicion)\b",
)
_SALUD_GUIDE_WORD = re.compile(r"\b(?:brochure|folleto)\b")
_SALUD_UNVERIFIED_REQUEST = re.compile(
    r"\b(?:vigente|vigencia actual|mi poliza|mi caso|mi cirugia|mi tratamiento|"
    r"me cubre|me autorizan|tengo derecho|recomienda[s]?|dosis|diagnostico|"
    r"cuando (?:puedo|debo) operarme|que (?:medicamento|tratamiento) (?:tomo|debo|puedo)|"
    r"que (?:documentos|soportes|tramites)|que [a-z]+ (?:debo|tengo que) presentar|"
    r"como (?:radicar|radico|solicito|presento|me opero)|pago de la prima)\b"
)


def _salud_page_topics(request: str, context: str) -> set[AdvisorDocumentTopic]:
    if "salud clasico" not in context:
        return set()
    guide = bool(_SALUD_GUIDE_WORD.search(context))
    topics = {
        topic for topic, required in _SALUD_PAGE_REQUESTS.items()
        if (topic in _SALUD_GUIDE_PAGE_TOPICS) == guide
        and all(re.search(pattern, request) for pattern in required)
    }
    if guide and re.search(r"\bred abierta\b", request) and re.search(
        r"\bespecialistas?\b", context,
    ) and re.search(r"\b(?:servicios|alcance|cubre)\b", request):
        topics.add("salud_open_network_count")
    if all(re.search(pattern, request) for pattern in _SALUD_PRE_POST_REQUEST):
        topics.add("salud_brochure_pre_post" if guide else "salud_pre_post")
    return topics



def _advisor_terms(text: str) -> str:
    flat = unicodedata.normalize("NFKD", text.casefold())
    return " ".join(re.findall(r"[a-z0-9]+", flat.encode("ascii", "ignore").decode()))


_ADVISOR_REQUEST = (
    r"(?:qu[eé]|cu[aá]l(?:es)?|c[oó]mo|cu[aá]ndo|cu[aá]nt[oa]s?|d[oó]nde|"
    r"necesito saber|quiero saber|dime|ind[ií]came|conf[ií]rmame|"
    r"me (?:confirmas|ayudas|puedes)|podr[ií]as)"
)
_ADVISOR_REQUEST_SPLIT = re.compile(
    rf"(?<=[?!;.])\s*|(?=¿)|"
    rf"(?:,\s*(?!cuando\b)|\s+(?:y|adem[aá]s)\s+)(?={_ADVISOR_REQUEST}\b)",
    re.IGNORECASE,
)
_ADVISOR_UNCOVERED_REQUEST = re.compile(
    r"\b(?:que (?:documentos|papeles|soportes|requisitos) (?:debo |hay que )?"
    r"(?:presentar|entregar|adjuntar)|como (?:reporto|denuncio|radico)|"
    r"que (?:debo|hay que) (?:hacer|presentar) para (?:reportar|denunciar|reclamar)|"
    r"(?:cual es|que) (?:el )?deducible|cuanto (?:cuesta|vale) la cirugia)\b"
)


_ADVISOR_THEFT_VALUATION = re.compile(
    r"\b(?:"
    r"(?:que|cual es|como (?:se )?(?:calcula|determina)) (?:el |la )?"
    r"(?:valor|base|monto|importe|criterio)\b|"
    r"cuanto (?:se )?(?:paga[n]?|reconoce[n]?|indemniza[n]?)\b|"
    r"cuanto (?:me |te )?(?:paga[n]?|reconoce[n]?|indemniza[n]?)\b|"
    r"(?:como|con que (?:valor|base|criterio)) (?:se )?valor\w+\b|"
    r"calculan el valor\b|"
    r"(?:cubre|incluye|reconoce|repone) (?:el |la |los |las )?"
    r"(?:valor (?:de reposicion|comercial|de factura)|reposicion|matricula|soat|"
    r"gastos de matricula)\b"
    r")"
)
_ADVISOR_THEFT_PROCEDURE = re.compile(
    r"\b(?:"
    r"cuando (?:se |me |te |sura )?(?:paga[n]?|pagaria|indemniza[n]?|"
    r"debo|puedo|reporto|denuncio|presento|radico|recibo|recibire)|"
    r"(?:plazo|fecha|termino|limite|tiempo|cuantos dias) (?:de |del |para |tengo para )?"
    r"(?:pago|pagar|recibir|reportar|denunciar|reclamar|radicar)|"
    r"(?:cuanto (?:tiempo|se demora|tarda)|cuantos dias|en que plazo|"
    r"en cuanto tiempo|a partir de cuando|hasta cuando)\b"
    r")\b"
)


def _advisor_request_topics(request: str, context: str) -> set[AdvisorDocumentTopic]:
    def asks(pattern: str) -> bool:
        return re.search(pattern, request) is not None

    def mentions(pattern: str) -> bool:
        return re.search(pattern, context) is not None

    topics: set[AdvisorDocumentTopic] = set()
    valuation = _ADVISOR_THEFT_VALUATION.search(request)
    procedure = _ADVISOR_THEFT_PROCEDURE.search(request)
    if (
        mentions(r"\b(?:hurto|robo|roban|robaron)\b")
        and mentions(r"\b(?:autos global|perdida total|cero kilometros|0 km)\b")
        and valuation is not None
        and (procedure is None or valuation.start() < procedure.start())
    ):
        topics.add("theft")
    if (
        mentions(r"\b(?:mercancia|productos|bienes|carga)\b")
        and mentions(r"\b(?:propia|propio|propios|negocio|emprendimiento|flete)\b")
        and mentions(r"\b(?:vehiculo|auto|autos|carro|camioneta)\b")
        and asks(r"\b(?:uso|ampara|anexo|cubre|cobertura|agravacion)\b")
    ):
        topics.add("cargo")
    if mentions(r"\bbariatric\w*\b") and asks(
        r"\b(?:carencia|protocolo|autoriz\w*|requisitos|nutricion\w*|condiciones|exige|"
        r"requiere|previo|previa)\b"
    ):
        topics.add("bariatric")
    if (
        mentions(r"\b(?:hospitalizacion|hospitalaria|hospital)\b")
        and mentions(r"\b(?:domicili\w*|en casa|en el hogar)\b")
        and asks(r"\b(?:previa|previo|antes|extension|continuacion|consulta externa|urgencias|"
                 r"orden\w*|ingreso|iniciar|inicio|remitir|remision)\b")
    ):
        topics.add("home_admission")
    return topics


def advisor_document_topic(query: str) -> AdvisorDocumentTopic | Literal["multiple"] | None:
    """Consider requests individually so narrative facts cannot select an answer."""
    context = _advisor_terms(query)
    requests = [
        _advisor_terms(part)
        for part in _ADVISOR_REQUEST_SPLIT.split(query)
        if "?" in part or "¿" in part or re.match(
            rf"\s*{_ADVISOR_REQUEST}\b", part, flags=re.IGNORECASE,
        )
    ]
    topics: set[AdvisorDocumentTopic] = set()
    has_other_request = False
    unmatched = []
    for request in filter(None, requests):
        if _ADVISOR_UNCOVERED_REQUEST.search(request):
            has_other_request = True
            continue
        matches = _advisor_request_topics(request, context)
        page_topics = _salud_page_topics(request, context)
        if page_topics and _SALUD_UNVERIFIED_REQUEST.search(request):
            has_other_request = True
        matches.update(page_topics)
        topics.update(matches)
        if not matches:
            unmatched.append(request)
        has_other_request |= (
            "theft" in matches and _ADVISOR_THEFT_PROCEDURE.search(request) is not None
        )
    companion = _SALUD_PAGE_COMPANIONS.get(next(iter(topics))) if len(topics) == 1 else None
    has_other_request |= any(
        not companion or not re.fullmatch(companion, part) for part in unmatched
    )
    if not topics:
        return None
    if len(topics) > 1 or has_other_request:
        return "multiple"
    return next(iter(topics))


_ADVISOR_DOC_LABEL = re.compile(r"\b(?:clausulado|edicion|version)\b")
_ADVISOR_EDITION_ATTRIBUTE = re.compile(
    r"\b(?:fecha(?! (?:del? )?(?:siniestro|evento|hurto|robo|reclamacion)\b)|"
    r"fechad[oa]|emitid[oa]|expedid[oa]|publicad[oa]|actualizad[oa]|identificad[oa]|"
    r"correspondiente)\b"
)
_ADVISOR_EDITION_VALUE = re.compile(
    r"^\s*(?:de(?:l)? |en |al? |es |se indica |dia |ano )*"
    r"(?P<value>v?\d+(?:\s+de\s+[a-z]+\s+de\s+\d{4}"
    r"|\s+\d{1,2}\s+\d{4})?)\b"
)
_ADVISOR_DOCUMENT_QUALIFIERS = re.compile(
    r"^(?:(?:aplicable|contratad[oa]|actual|particular|general|vigente) +)*"
    r"(?:de(?:l)? (?:seguro |plan )?(?:autos(?: global)?|salud clasico) +)?"
)
_ADVISOR_OTHER_EDITION = re.compile(
    r"\b(?:otro|otra|anterior|previa|previo|posterior|diferente|distinta|distinto)\b"
)
_ADVISOR_OTHER_SOURCE = re.compile(
    r"\b(?:segun|(?:con )?base(?:ado|ada)? en|citando|consulta|usa) "
    r"(?:(?:el|la|los|las|este|esta|mi|un|una) )*"
    r"(?:ficha|brochure|folleto|certificado|anexo|condiciones particulares|"
    r"documento|archivo)\b"
)
_MONTHS = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
    "septiembre", "octubre", "noviembre", "diciembre",
)


def _advisor_date(phrase: str) -> tuple[int, ...] | None:
    match = _ADVISOR_EDITION_VALUE.match(phrase)
    if match is None:
        return None
    words = match["value"].split()
    if len(words) == 5 and words[2] in _MONTHS:
        return (int(words[0]), _MONTHS.index(words[2]) + 1, int(words[4]))
    if len(words) == 3:
        return tuple(map(int, words))
    return None


def _advisor_edition_matches(query: str, expected: tuple[int, int, int]) -> bool:
    """Accept a specified edition only if its documentary date can be verified."""
    # Sentence boundaries keep an unrelated date in a different assertion out of the check.
    for clause in re.split(r"[!?;]|\.(?=\s|$)", query):
        text = _advisor_terms(clause)
        for label in _ADVISOR_DOC_LABEL.finditer(text):
            before = text[:label.start()].split()[-2:]
            tail = text[label.end():].strip()
            if _ADVISOR_OTHER_EDITION.search(" ".join(before)) or (
                _ADVISOR_OTHER_EDITION.match(tail)
            ):
                return False
            direct_tail = _ADVISOR_DOCUMENT_QUALIFIERS.sub("", tail, count=1)
            direct = _ADVISOR_EDITION_VALUE.match(direct_tail)
            if direct and _advisor_date(direct_tail) != expected:
                return False
            attributes = list(_ADVISOR_EDITION_ATTRIBUTE.finditer(tail))
            for index, attr in enumerate(attributes):
                # In "publicado con fecha del …", the last attribute binds the date.
                end = attributes[index + 1].start() if index + 1 < len(attributes) else len(tail)
                after = tail[attr.end():end].strip()
                if index + 1 < len(attributes) and after in {"", "con", "en", "de", "de la"}:
                    continue
                if _advisor_date(after) != expected:
                    return False
            if label[0] in {"edicion", "version"} and not (direct or attributes):
                return False
    return True


def _advisor_exact_plan(query: str, name: str, *, extra_continuations: str = "") -> bool:
    # A qualifier after the plan name can change the policy identity. Allow ordinary
    # sentence continuations and punctuation, not arbitrary words inside the name.
    normalized = unicodedata.normalize("NFKD", query.casefold())
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    matches = list(re.finditer(rf"\b{name}\b", normalized))
    return bool(matches) and all(
        re.match(
            r"\s*(?:$|[,.;:?!()¿“”]|"
            r"(?:la|el|los|las|se|para|cuando|si|en|de|que|y|o|puedo|aplica|cubre"
            + (f"|{extra_continuations}" if extra_continuations else "") + r")\b)",
            normalized[match.end():],
        )
        for match in matches
    )


def _salud_page_matches_source(query: str, text: str, topic: AdvisorDocumentTopic) -> bool:
    guide = topic in _SALUD_GUIDE_PAGE_TOPICS
    reference = parse_proforma_reference(query)
    if reference is not None and (
        guide or reference.codes != {"F-14-11-0090-296"} or reference.variants
    ):
        return False
    if re.search(
        r"\b(?:adjunt[oa]|presentacion|pdf externo|documento externo|"
        r"condiciones particulares|salud (?:global|evoluciona|modular|para dos)|"
        r"version vigente|edicion vigente|vigencia actual|clausulado vigente)\b", text,
    ):
        return False
    if re.search(r"\b(?:mi|nuestro) (?:brochure|folleto|clausulado|contrato|poliza)\b", text):
        return False
    # S1 compares identifiers printed on the clausulado cover. This does not
    # authenticate the technical note as an independently requested source.
    if (
        _SALUD_OTHER_SOURCE.search(text)
        or _SALUD_REQUESTED_ALTERNATE_ROLE.search(text)
        or _SALUD_UNVERIFIED_DOCUMENT_VARIANT.search(text)
        or _SALUD_POSTPOSED_EDITION.search(text)
        or (topic != "salud_form" and re.search(r"\bnota tecnica\b", text))
    ):
        return False
    if guide:
        if re.search(r"\b(?:clausulado|nota tecnica)\b", text):
            return False
        if re.search(r"\b(?:19|20)[0-9]{2}\b", text):
            return False
        if re.search(r"\b(?:edicion|version)\b", text) and topic != "salud_brochure_cover":
            return False
        if re.search(r"\b(?:edicion|version) (?:actual|vigente|anterior|posterior|v?\d+)\b", text):
            return False
    else:
        if _SALUD_GUIDE_WORD.search(text) or not _advisor_edition_matches(query, (2, 3, 2026)):
            return False
        # A date can identify the requested source even when introduced by
        # "póliza" or "documento", which need not label a C2 edition attribute.
        remaining = re.sub(r"\b0?2 (?:0?3|de marzo de) 2026\b", "", text)
        if re.search(r"\b(?:19|20)[0-9]{2}\b", remaining):
            return False
    if reference is None and re.search(r"\bproforma\b", text) and topic not in {
        "salud_form", "salud_brochure_cover",
    }:
        return False
    return _advisor_exact_plan(
        query, "salud clasico", extra_continuations="muestra|indica|trae|tiene|publica",
    )


_SALUD_REQUESTED_ALTERNATE_ROLE = re.compile(
    r"\b(?:(?:segun|de acuerdo con|en|citando|con base en|consulta|usa|utiliza) "
    r"(?:(?:el|la|los|las|una?|esta|esa) )*(?:nota tecnica|anexo|endoso)|"
    r"(?:del|de (?:la|el)) (?:anexo|endoso))\b"
)
_SALUD_DOCUMENT_NOUN = (
    r"(?:brochure|folleto|ficha|clausulado|nota tecnica|poliza|documento|edicion|version)"
)
_SALUD_DOCUMENT_VARIANT = (
    r"(?:anterior|previa?|posterior|antigu[oa]|nuev[oa]|actual|vigente|ultim[oa]|"
    r"mas (?:reciente|nuev[oa]|antigu[oa])|diferente|distint[oa]|otra?)"
)
_SALUD_UNVERIFIED_DOCUMENT_VARIANT = re.compile(
    rf"\b(?:{_SALUD_DOCUMENT_NOUN}(?: (?:comercial|general|contractual))? "
    rf"{_SALUD_DOCUMENT_VARIANT}|{_SALUD_DOCUMENT_VARIANT} {_SALUD_DOCUMENT_NOUN})\b"
)


# The source name may intervene between the document role and its qualifier.
# Match modifiers attached to that reference, not a request such as "qué fecha
# de edición muestra la portada", which asks about the contents of the source.
_SALUD_POSTPOSED_EDITION = re.compile(
    rf"\b{_SALUD_DOCUMENT_NOUN}(?: (?:comercial|general|contractual))? (?:de )?"
    rf"(?:(?:el )?(?:plan|seguro) )?salud clasico "
    rf"(?:(?:(?:de(?: la)?|del|el|la|su|en (?:la|su)) )?"
    rf"(?:{_SALUD_DOCUMENT_VARIANT}|(?:edicion|version)"
    r"(?! muestra| indica| trae| (?:de|del) 0?2 (?:0?3|de marzo de) 2026\b)|"
    r"(?:semana|mes|ano) (?:pasad[oa]|anterior)|hace|ayer|anteayer|anoche|"
    r"(?:antes|despues) de)|"
    r"(?:el|la) que|"
    r"que (?:(?:me|nos|te|le) )?"
    r"(?:circul\w*|public\w*|estab\w*|teni\w*|usab\w*|correspond\w*|"
    r"envi\w*|mand\w*|comparti\w*|entreg\w*|"
    r"se (?:usaba|publico|entrego|distribuyo|utilizaba)))\b"
)


_SALUD_OTHER_SOURCE = re.compile(
    r"\b(?:segun|consulta|usa|citando|con base en) (?:el |la |un |una )?"
    r"(?:ficha|anexo|certificado|caratula|tabla externa|presentacion|archivo)\b"
)


def advisor_document_matches_policy(
    query: str, selected_product: str | None, topic: AdvisorDocumentTopic,
) -> bool:
    """Require evidence of the intended plan and reject competing product or form identities."""
    text = _advisor_terms(query)
    autos = topic in {"theft", "cargo"}
    expected = "auto" if autos else SALUD_CLASICO_PRODUCT
    if selected_product and canonical_turn_product(selected_product) != expected:
        return False
    products = parse_turn_product_context(query)
    if products.affirmed - {expected} or expected in products.excluded:
        return False
    if topic in SALUD_PAGE_TOPICS:
        return _salud_page_matches_source(query, text, topic)
    reference = parse_proforma_reference(query)
    form = "F-13-18-0040-289" if autos else "F-14-11-0090-296"
    if reference is not None and (reference.codes != {form} or reference.variants):
        return False
    if reference is None and re.search(r"\bproforma\b", text):
        return False
    expected_date = (16, 3, 2026) if autos else (2, 3, 2026)
    if not _advisor_edition_matches(query, expected_date) or _ADVISOR_OTHER_SOURCE.search(text):
        return False
    if re.search(r"\b(?:no es|no se trata de|no hablo de) (?:el |del )?"
                 r"(?:plan )?(?:autos global|salud clasico)\b", text):
        return False
    if autos:
        if "autos global" in text and not _advisor_exact_plan(query, "autos global"):
            return False
        if re.search(r"\b(?:salud|motos?|autos (?:clasico|basico)|viajes|remolque)\b", text):
            return False
        return bool(
            _advisor_exact_plan(query, "autos global") if topic == "theft"
            else selected_product or "auto" in products.affirmed
            or re.search(r"\b(?:de autos|autos global)\b", text)
        )
    if re.search(
        r"\b(?:salud (?:global|evoluciona)|renta diaria|autos|viajes|medicina prepagada)\b", text,
    ):
        return False
    return _advisor_exact_plan(query, "salud clasico")


def classify_query_scope(user_query: str) -> QueryScopeDecision:
    """Return a deterministic scope decision for one user query."""

    if salud_clasico_document_type(user_query):
        return QueryScopeDecision(
            scope="supported",
            reason="Query matches a verified Salud Clásico document topic.",
        )
    if advisor_document_topic(user_query):
        return QueryScopeDecision(scope="supported", reason="Bounded advisor document question.")
    if _SALUD_CLASICO_DOCUMENT_HEADER.match(user_query):
        return QueryScopeDecision(
            scope="unsupported",
            reason="Query is outside the verified Salud Clásico document topics.",
        )
    if commercial_mobility_request(user_query):
        return QueryScopeDecision(
            scope="supported",
            reason="Query matches a local mobility workflow with policy verification.",
        )

    normalized_tokens = {
        token.strip(".,:;!?()[]{}'\"").lower()
        for token in user_query.split()
        if token.strip(".,:;!?()[]{}'\"")
    }
    proforma = parse_proforma_reference(user_query)
    products = parse_turn_product_context(user_query)
    rc_intent = rc_document_type(products.subject)
    proforma_intent = proforma is not None and bool(
        _POLICY_REFERENCE_INTENT.search(proforma.subject)
        or _RC_REPLACEMENT.search(proforma.subject)
        or explicit_rc_document_types(proforma.subject)
    )
    named_rc = any(map(is_rc_document_product, products.affirmed))
    forestal_intent = forestal_document_type(products)
    planta_intent = planta_document_type(products)
    cosecha_intent = cosecha_topic(products)
    if cosecha_intent is None and (
        COSECHA_PRODUCT in products.affirmed
        or (COSECHA_PRODUCT in products.excluded and not products.affirmed)
    ):
        return QueryScopeDecision(
            scope="unsupported",
            reason="Query is outside the supported insurance-document scope.",
        )
    if planta_intent is None and (
        PLANTA_PRODUCT in products.affirmed
        or (PLANTA_PRODUCT in products.excluded and not products.affirmed)
    ):
        return QueryScopeDecision(
            scope="unsupported",
            reason="Query is outside the supported insurance-document scope.",
        )
    if forestal_intent is None and (
        FORESTAL_PRODUCT in products.affirmed
        or (FORESTAL_PRODUCT in products.excluded and not products.affirmed)
    ):
        return QueryScopeDecision(
            scope="unsupported",
            reason="Query is outside the supported insurance-document scope.",
        )
    if named_rc and not (rc_intent or proforma_intent):
        return QueryScopeDecision(
            scope="unsupported",
            reason="Query is outside the supported insurance-document scope.",
        )
    if (
        normalized_tokens & SUPPORTED_QUERY_TOKENS
        or (rc_intent is not None and named_rc)
        or forestal_intent is not None
        or planta_intent is not None
        or cosecha_intent is not None
        or proforma_intent
        or GLASS_WAITING_PERIOD_EXCLUSION.search(user_query)
        or PARKING_PROPERTY_INSPECTION.fullmatch(products.subject)
        or (LIVESTOCK_INSURANCE.search(user_query) and LIVESTOCK_SUBJECT.search(user_query))
        or (
            PET_SUBJECT.search(user_query)
            and (
                (
                    PET_INSURANCE_CONTEXT.search(user_query)
                    and PET_INSURANCE_ADMISSION.search(user_query)
                )
                or (
                    PET_COVERED_DAMAGE.search(user_query)
                    and PET_LEGAL_REIMBURSEMENT.search(user_query)
                )
            )
        )
        or all(
            pattern.search(user_query)
            for pattern in (CLAIM_PHOTO, WIDE_SHOT, CLAIM_EVIDENCE, INSURANCE_CLAIM)
        )
        or (
            DIGITAL_PROTECTION_PRODUCT.search(user_query)
            and DIGITAL_PROTECTION_POLICY_TERM.search(user_query)
        )
    ):
        return QueryScopeDecision(
            scope="supported",
            reason="Query matches supported insurance-document workflow patterns.",
        )
    return QueryScopeDecision(
        scope="unsupported",
        reason="Query is outside the supported insurance-document scope.",
    )
