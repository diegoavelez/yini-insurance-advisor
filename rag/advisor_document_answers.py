"""Answer bounded advisor questions from authenticated local PDF pages."""

from __future__ import annotations

import hashlib
import re
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from contracts import (
    AdvisorDraftResponse,
    ChunkBundle,
    ChunkRecord,
    Citation,
    GroundedAnswerResult,
    GroundingVerification,
)
from contracts.responses import DocumentaryBasisItem
from contracts.tools import DocumentFilters
from core.query_scope import SALUD_PAGE_TOPICS, AdvisorDocumentTopic

PDF_ROOT = Path("data/raw")
SALUD_CHUNKS_ROOT = Path("data/processed/chunks")


@dataclass(frozen=True)
class Source:
    path: str
    sha256: str
    name: str
    kind: str
    product: str
    aliases: tuple[str, ...]
    version: str | None = None


@dataclass(frozen=True)
class Passage:
    source: Source
    page: int
    section: str
    start: int
    end: int
    quote_sha256: str


@dataclass(frozen=True)
class Answer:
    text: str
    passages: tuple[Passage, ...]
    clarification: bool = False


AUTOS = Source(
    "MOVILIDAD/AUTOS/clausulado seguro de autos.pdf",
    "b4eed007b9c7d859f7f3e5a2a959d1c1203b93ee2e5c46a97f303ed851204b65",
    "Seguro de Autos · Clausulado F-13-18-0040-289 · 16/03/2026",
    "policy", "auto", ("Seguro de Autos", "clausulado seguro de autos"), "16/03/2026",
)
SALUD = Source(
    "SALUD/SALUD CLASICO/clausulado plan salud clasico.pdf",
    "b051e4493c22e8277984e786230f161d67767c44709f71b1be6ae30f8173197c",
    "Plan Salud Clásico · Clausulado F-14-11-0090-296 · 02/03/2026",
    "policy", "salud-clasico", ("Plan Salud Clásico", "clausulado plan salud clasico"),
    "02/03/2026",
)
SALUD_GUIDE = Source(
    "SALUD/SALUD CLASICO/brochure salud clasico.pdf",
    "32f4de03dff0eb9904e7c0cb4f03ce9c207e90d4a311f6f2c176585eacad6f37",
    "Seguro de Salud Clásico · brochure comercial sin fecha impresa identificada",
    "guide", "salud-clasico", ("Seguro de Salud Clásico", "brochure salud clasico"),
)


ANSWERS: dict[AdvisorDocumentTopic, Answer] = {
    "theft": Answer(
        "Para Plan Autos Global, el clausulado fija como base de la pérdida total el valor "
        "comercial al momento del siniestro, con Fasecolda como referencia comparada con el "
        "mercado, con el valor de carátula como tope y menos el deducible pactado. "
        "La regla no toma como base el precio de factura. "
        "SURA puede ofrecer reposición según disponibilidad y suficiencia del valor asegurado, "
        "sin cambiar la base de indemnización. El excedente del vehículo nuevo lo paga el cliente. "
        "Para un cero kilómetros en la primera vigencia, «Nuevo de Nuevo» es una cobertura "
        "opcional descrita para pérdida parcial por daños. El clausulado cotejado no establece "
        "garantía de reposición a nuevo por hurto en el primer año. Según lo contratado, Global "
        "reconoce traspaso y, si corresponde, cancelación de matrícula del vehículo siniestrado "
        "hasta 60 salarios mínimos legales diarios vigentes. No pude confirmar que se paguen "
        "la matrícula inicial o el SOAT del vehículo de reemplazo.",
        (
            Passage(AUTOS, 15, "Valor asegurado para daños y hurto",
                    1937, 2102,
                    "85228e0c461c38f3299f574820145f79a0a45e4880aa3f5e86fffee50f53d6b3"),
            Passage(AUTOS, 16, "Pérdidas totales y parciales", 501, 716,
                    "c6989769bee35440de15b1b3afcc1f2d7e65a9b88b5134d2070355649adc9d7f"),
            Passage(AUTOS, 19, "Reposición en pérdidas totales",
                    956, 1422,
                    "18319fa8f82dffa38c905268a2d847c21d70d606ee59b1f7625d7f5cc3c4b518"),
            Passage(AUTOS, 18, "10.2.2 · Pérdida total hurto",
                    2900, 3292,
                    "4fc0de95170f45a58f21b8f57d68470283499220dd6825e7b4874cc4007659b6"),
            Passage(AUTOS, 11, "Nuevo de Nuevo", 744, 1597,
                    "c04f614355d74cbe286ee022f7cea4b7b94c4ee76b6fcee28d013215f5ac66c7"),
        ),
    ),
    "cargo": Answer(
        "El clausulado de Autos excluye emplear el vehículo para un uso distinto al establecido "
        "en la carátula. Enumera aparte el transporte remunerado de pasajeros. "
        "Llevar mercancía propia ocasionalmente y sin flete no resuelve por sí solo si "
        "el uso coincide con el declarado. El clausulado no permite confirmar el amparo "
        "del siniestro ni exigir un anexo concreto o calificar el supuesto como agravación. "
        "¿Qué uso figura en la carátula y qué condiciones particulares o anexos se pactaron?",
        (
            Passage(AUTOS, 13, "Exclusiones para todas las coberturas · literal b",
                    237, 506,
                    "6d4e562682b3acdc9c4411a4804b841432c21df9f64efa316a73df2272888168"),
        ),
        clarification=True,
    ),
    "bariatric": Answer(
        "En Salud Clásico, el programa de obesidad de SURA debe definir y aprobar la cirugía "
        "y la persona asegurada debe cumplir sus indicaciones. No cuentan consultas o tratamientos "
        "previos o externos al programa. Entre los requisitos figuran IMC mayor de 40, o IMC "
        "de 35 a menos de 40 con una comorbilidad listada, edad mayor de 18 y menor de 65, "
        "tratamiento en Colombia y obesidad no excluida al contratar. Exige el anexo de "
        "Consulta Externa Ilimitado con Copago. Prevé autorización previa, atención en convenio, "
        "sin reembolso y con deducible del 20 %. Si el programa no está disponible en la ciudad "
        "de residencia, SURA valida la indicación y la pertinencia. "
        "La ficha del programa describe 12 meses de intervención intensiva, incluida nutrición. "
        "El numeral de cirugía y la tabla de carencia consultada no fijan una carencia específica "
        "de 12 meses ni un plazo mínimo de tratamiento nutricional para autorizar la cirugía. "
        "El plazo clínico aplicable queda sujeto a las indicaciones del programa.",
        (
            Passage(SALUD, 10, "1.18 · Elegibilidad y evaluación del programa",
                    132, 1703,
                    "7c373458399e2ad3f45fde871285061d06e417e9224d1b417d788bf707ecbf5c"),
            Passage(SALUD, 10, "1.18 · Autorización, red y tratamientos previos",
                    1928, 2456,
                    "5fa5443f95de3241b9f48f9fe760870d94a0928cedc6327ca744e815970c7c3f"),
            Passage(SALUD, 23, "Sección III · Cirugía programada o electiva",
                    1011, 1404,
                    "ef4b7a18113e726bfeaff39baecb521ecc6e9331e5496a32c14b3c4a81e432b8"),
            Passage(SALUD, 24, "Sección III · Tabla de carencias, continuación",
                    132, 1968,
                    "02d30398b62620d4321dbc89ce778bb35330b271c189d0e40c6c03b0afea527b"),
            Passage(SALUD_GUIDE, 11, "Acompañamiento a personas con condición de obesidad",
                    1843, 2361,
                    "5673f594d75ec6c50ebf6ed3858400a7c893cc0ab4e77c4c7444737c5a96763c"),
        ),
    ),
    "home_admission": Answer(
        "En Salud Clásico, el numeral 1.8 exige acuerdo entre la persona asegurada, el médico "
        "tratante y SURA. La red adscrita presta en casa los servicios médicos, medicamentos y "
        "exámenes de laboratorio para ese fin, según la zona de cobertura de sus proveedores. "
        "El numeral no establece que deba existir una hospitalización institucional previa "
        "ni autoriza expresamente iniciar la atención desde consulta externa o urgencias por "
        "orden de un médico adscrito. El numeral 1.9 regula por separado medicamentos y "
        "laboratorios relacionados con una hospitalización o cirugía. La vía de ingreso "
        "requiere confirmación con SURA y el equipo tratante.",
        (
            Passage(SALUD, 6, "1.8 · Atención médica hospitalaria domiciliaria",
                    132, 535,
                    "4799bb9c1133ee01f15fa8a18b9f286c49bb621758b85ce96153b264a75a72c1"),
            Passage(SALUD, 6, "1.9 · Medicamentos y laboratorios pre y post hospitalarios",
                    536, 890,
                    "01501700e4fcf6b88b5142daa55d83a4c1bef6b13a010d1b7f334f0e627325f9"),
        ),
    ),
}


ANSWERS.update({
    "salud_form": Answer(
        "En la portada del clausulado examinado, las dos columnas indican 02/03/2026 como "
        "fecha a partir de la cual se utiliza el formato. El código del clausulado es "
        "F-14-11-0090-296 y el de la nota técnica es N-14-11-0090-068.",
        (Passage(SALUD, 1, "Portada · Identificación del formato", 621, 921,
                    "f54e09b1c4be5c39454c33bdd3ec119ce0191608d0ecae220dda00508dd0f5ff"),),
    ),
    "salud_pre_post": Answer(
        "El numeral 1.9 señala 30 días calendario anteriores o posteriores a la salida "
        "del hospital o clínica. Los medicamentos, incluido el oxígeno domiciliario, y "
        "los exámenes de laboratorio deben estar directamente relacionados con la causa "
        "de la hospitalización o cirugía.",
        (Passage(SALUD, 6, "1.9 · Ventana y relación con hospitalización o cirugía",
                 536, 890,
                    "01501700e4fcf6b88b5142daa55d83a4c1bef6b13a010d1b7f334f0e627325f9"),),
    ),
    "salud_elective": Answer(
        "Con permanencia continua en el seguro, la fila general de cirugía programada "
        "o electiva indica el primer día del quinto mes. La nota para vasectomía y tubectomía "
        "exige atención en la red en convenio para ese fin y autorización previa. "
        "De lo contrario, no hay reembolso.",
        (
            Passage(SALUD, 23, "Sección III · Permanencia continua",
                    349, 487,
                    "7adcfe067186ff2347b116996ffc8021741e6718c668e52147a4842bde550c82"),
            Passage(SALUD, 23, "Sección III · Cirugía programada o electiva",
                    1011, 1404,
                    "ef4b7a18113e726bfeaff39baecb521ecc6e9331e5496a32c14b3c4a81e432b8"),
        ),
    ),
    "salud_sclerotherapy": Answer(
        "La fila de escleroterapia indica el primer día del mes 61. Exige cinco años "
        "sin interrupciones con SURA, otra aseguradora o una entidad de medicina prepagada. "
        "La atención debe realizarse en las instituciones de la red que ofrece SURA. De lo "
        "contrario, no hay reembolso.",
        (Passage(SALUD, 24, "Sección III · Fila Escleroterapia", 1438, 1819,
                    "e3ab487bf14965e5271e3e62470ad0439d512d4afc31a8e8ed05f5cb328a9281"),),
    ),
    "salud_brochure_cover": Answer(
        "El extracto identifica la pieza como «Seguro de Salud Clásico». Para confirmar "
        "si la portada muestra una fecha o una proforma necesito verificar la imagen completa "
        "de esa portada.",
        (Passage(SALUD_GUIDE, 1, "Portada · Identificación textual",
                 0, 233,
                    "df9ad1e72ca79d191ae14ac5272d81c6fd004c4efdedd286569299d6938c1aea"),),
    ),
    "salud_open_network_count": Answer(
        "La tarjeta del brochure describe red abierta ilimitada para consulta externa, "
        "médicos y exámenes de laboratorio. La cifra anunciada cuenta personas: "
        "más de 6.000 médicos especialistas.",
        (Passage(SALUD_GUIDE, 2, "Coberturas · Red abierta y cifra de especialistas",
                 199, 311,
                    "f70ea8b27e6ea8aaacce77953be6ed386d031e12bc8a46c52c372a7b77e18785"),),
    ),
    "salud_brochure_pre_post": Answer(
        "La tarjeta del brochure dice hasta 30 días. Incluye oxígeno domiciliario y "
        "exámenes de laboratorio directamente relacionados con la causa de la "
        "hospitalización o cirugía.",
        (Passage(SALUD_GUIDE, 3, "Coberturas · Medicamentos pre y post hospitalarios",
                 378, 563,
                    "d5dfcaa7f26853f732bc3d17419ce2acbf7f3a3767536135ef41474778eeb21c"),),
    ),
    "salud_program_duration": Answer(
        "El brochure describe 12 meses de intervención intensiva y, tras egresar del modelo, "
        "otros 12 meses de seguimiento. Es la duración del programa.",
        (Passage(SALUD_GUIDE, 11, "Programa de obesidad · Intervención y seguimiento",
                 1843, 1983,
                    "9243a92a99311a71da374850c5a113e1226056577b4f6df8b636c3cf1f7b116f"),),
    ),
})

# For these branches, each required corpus fragment must match the previously
# verified source exactly. PDF extraction below binds the visible quote to a
# physical page and checks the PDF identity independently.
_SALUD_POLICY_ID = "salud__salud-clasico__clausulado-plan-salud-clasico"
_SALUD_GUIDE_ID = "salud__salud-clasico__brochure-salud-clasico"
_SALUD_CORPUS = {
    "salud_form": (_SALUD_POLICY_ID, {
        "0000": "b2dd3fc8782c7134cbf333eb268cacdae0a365a72f9ffea8ab289e1e2274849a",
    }),
    "salud_pre_post": (_SALUD_POLICY_ID, {
        "0026": "ae27e979c67a921ad8397597815dd0e10e1a0ecce18aefbac54b58be74f7e9e4",
    }),
    "salud_elective": (_SALUD_POLICY_ID, {
        "0112": "d3eb2ddec182675c7ada994848e31d27a2281d7fcb16f0c38bd4d5a50ef2199d",
        "0114": "10ade6c9dc7e3fbb67d9d86343c0abb7c6b2c61bd7330b477d4dad6a090048b5",
    }),
    "salud_sclerotherapy": (_SALUD_POLICY_ID, {
        "0119": "d2a8df19c99ac0b71341e8ee4bf509bc442a77059131995dea5a30a343ebc05f",
    }),
    "salud_brochure_cover": (_SALUD_GUIDE_ID, {
        "0000": "8f5e38e617214fa9e6ce3b68457f73662f9cd69aff2439f05afa724b1fe55d40",
    }),
    "salud_open_network_count": (_SALUD_GUIDE_ID, {
        "0010": "1a63347dcfbc449597b3f0745a19ba69a9078e6fff0096a69ff0cf38877cb641",
    }),
    "salud_brochure_pre_post": (_SALUD_GUIDE_ID, {
        "0022": "d77a9951fc561c3c07fa751f9053f59c324c7eaa774a5bc3e20c0ae3d5aba438",
    }),
    "salud_program_duration": (_SALUD_GUIDE_ID, {
        "0053": "290408556bc048cd45cd98185e062f9d05f73bcf4a1ca94cf8b4438659c01601",
    }),
}


def _matches_salud_identity(
    item: ChunkBundle | ChunkRecord, source_id: str, source: Source,
) -> bool:
    # The checked artifacts have no document_version metadata. The verified
    # PDF supplies the printed edition, so an asserted version is a divergence.
    return (
        item.source_pdf_id == source_id
        and item.source_pdf_relative_path == source.path
        and item.product == source.product
        and item.document_type == source.kind
        and item.document_version is None
        and item.chunk_schema_version == "v2"
    )


def _has_salud_corpus(topic: AdvisorDocumentTopic, source: Source) -> bool:
    source_id, required = _SALUD_CORPUS[topic]
    bundle_path = SALUD_CHUNKS_ROOT / f"{source_id}.chunks.json"
    # Read only the selected bundle each time, rather than accepting a stale
    # entry from the general retrieval cache or reading unrelated artifacts.
    bundle = ChunkBundle.model_validate_json(bundle_path.read_bytes())
    if not _matches_salud_identity(bundle, source_id, source):
        return False
    expected = {f"{source_id}:v2:{suffix}": digest for suffix, digest in required.items()}
    found = set()
    for record in bundle.chunks:
        if record.chunk_id not in expected:
            continue
        if (
            record.chunk_id in found
            or not _matches_salud_identity(record, source_id, source)
            or hashlib.sha256(record.text.encode()).hexdigest() != expected[record.chunk_id]
        ):
            return False
        found.add(record.chunk_id)
    return found == expected.keys()


def matches_filters(topic: AdvisorDocumentTopic, filters: DocumentFilters) -> bool:
    """A requested document or edition must allow every source in the answer."""
    for source in {passage.source for passage in ANSWERS[topic].passages}:
        if filters.document_type and source.kind != filters.document_type.strip().casefold():
            return False
        if filters.document_name:
            names = (source.name, Path(source.path).name, *source.aliases)
            if filters.document_name.strip().casefold() not in {n.casefold() for n in names}:
                return False
        if filters.version and filters.version.strip() != source.version:
            return False
    return True


def show_full_passage(citation: Citation) -> bool:
    """Render the bounded excerpts registered for these answers in full."""
    return any(
        (
            citation.source_pdf_relative_path, citation.document_name,
            citation.document_type, citation.product, citation.section, citation.page,
        ) == (
            passage.source.path, passage.source.name, passage.source.kind,
            passage.source.product, passage.section, passage.page,
        )
        for rule in ANSWERS.values() for passage in rule.passages
    )


def _read_pages(source: Source, numbers: set[int]) -> dict[int, str]:
    import pypdfium2 as pdfium

    pdf_bytes = (PDF_ROOT / source.path).read_bytes()
    if hashlib.sha256(pdf_bytes).hexdigest() != source.sha256:
        raise ValueError("Unexpected PDF identity")
    pages = {}
    with closing(pdfium.PdfDocument(pdf_bytes)) as document:
        for number in sorted(numbers):
            with closing(document[number - 1]) as page, closing(page.get_textpage()) as text:
                raw = re.sub(r"\x02\s*", "", text.get_text_bounded())
                pages[number] = " ".join(raw.split())
    return pages


def _excerpt(page: str, passage: Passage) -> str:
    if not 0 <= passage.start < passage.end <= len(page):
        raise ValueError("Passage outside the verified page")
    excerpt = page[passage.start:passage.end]
    if hashlib.sha256(excerpt.encode()).hexdigest() != passage.quote_sha256:
        raise ValueError("Passage differs from the verified excerpt")
    return excerpt


def answer(
    query: str, topic: AdvisorDocumentTopic, *, advisor_review_notice: str,
) -> GroundedAnswerResult | None:
    """Bind all required citations to the same bytes used to interpret each source."""
    rule = ANSWERS[topic]
    pages_by_source: dict[Source, set[int]] = {}
    for passage in rule.passages:
        pages_by_source.setdefault(passage.source, set()).add(passage.page)
    citations = []
    try:
        if topic in SALUD_PAGE_TOPICS and not _has_salud_corpus(topic, rule.passages[0].source):
            return None
        pages = {
            source: _read_pages(source, numbers) for source, numbers in pages_by_source.items()
        }
        for passage in rule.passages:
            source = passage.source
            citations.append(Citation(
                document_name=source.name,
                source_pdf_relative_path=source.path,
                document_type=source.kind,
                product=source.product,
                page=passage.page,
                section=passage.section,
                quote=_excerpt(pages[source][passage.page], passage),
            ))
    except (OSError, ImportError, ValueError, IndexError, RuntimeError):
        return None
    return GroundedAnswerResult(
        query=query,
        needs_clarification=rule.clarification,
        response=AdvisorDraftResponse(
            suggested_answer=rule.text,
            citations=citations,
            documentary_basis=[
                DocumentaryBasisItem.model_validate(
                    citation.model_dump(exclude={"quote", "chunk_id"}),
                )
                for citation in citations
            ],
            confidence="medium",
            limitations=["Se cotejaron las ediciones citadas. No se confirmó la vigencia."],
            advisor_review_notice=advisor_review_notice,
        ),
        verification=GroundingVerification(supported=True, confidence="medium"),
    )
