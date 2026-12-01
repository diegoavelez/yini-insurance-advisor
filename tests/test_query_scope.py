from __future__ import annotations

import pytest

from core.query_scope import classify_query_scope, parse_turn_product_context


@pytest.mark.parametrize(
    "complement",
    ("al caso", "a el caso", "a este caso", "a ese caso", "a mi caso", "a su caso"),
)
def test_case_complement_excludes_named_policy(complement: str) -> None:
    question = "Si un tercero alquila un vehículo sustituto, ¿qué cubre?"
    query = f"El seguro de Autos de mi cliente no corresponde {complement}. {question}"

    context = parse_turn_product_context(query)

    assert not context.affirmed
    assert context.excluded == {"auto"}
    assert context.subject == question


def test_expense_complement_preserves_named_policy() -> None:
    query = (
        "El seguro de Autos de mi cliente no corresponde al gasto de alquiler. "
        "Si un tercero alquila un vehículo sustituto, ¿qué cubre?"
    )

    context = parse_turn_product_context(query)

    assert context.affirmed == {"auto"}
    assert not context.excluded
    assert context.subject == query


@pytest.mark.parametrize(
    "query",
    (
        "¿Es obligatorio inspeccionar el predio antes de asegurar un parqueadero?",
        "ES OBLIGATORIA LA INSPECCION DEL PREDIO ANTES DE ASEGURAR EL PARQUEADERO?",
    ),
)
def test_classify_query_scope_supports_parking_property_inspection(query: str) -> None:
    assert classify_query_scope(query).scope == "supported"


@pytest.mark.parametrize(
    "query",
    (
        "¿Es obligatorio inspeccionar el predio antes de asegurar que un parqueadero esté vacío?",
        "¿Es obligatorio inspeccionar el predio antes de asegurar la entrada de un parqueadero?",
        "¿Es obligatorio inspeccionar el predio antes de asegurar una bodega?",
        "¿Es obligatorio inspeccionar el predio antes de abrir un parqueadero?",
        "¿Cómo puedo asegurar un parqueadero?",
    ),
)
def test_classify_query_scope_keeps_other_parking_and_inspection_queries_unsupported(
    query: str,
) -> None:
    assert classify_query_scope(query).scope == "unsupported"


def test_mascotas_scope_requires_insurance_context() -> None:
    assert (
        classify_query_scope(
            "Si un tercero reclama por un daño cubierto causado por mi mascota y elijo mi "
            "propio abogado, ¿qué exige SURA para reembolsar sus honorarios?"
        ).scope
        == "supported"
    )
    assert (
        classify_query_scope(
            "¿Qué especies se admiten, cuál es la edad de ingreso "
            "y qué ocurre si la mascota cumple más de nueve años estando asegurada?"
        ).scope
        == "supported"
    )
    assert (
        classify_query_scope("¿Cuál es la edad de ingreso de mi mascota a la guardería?").scope
        == "unsupported"
    )
    assert (
        classify_query_scope("¿Cómo alimentar a mi mascota cuando cumpla nueve años?").scope
        == "unsupported"
    )


def test_mascotas_scope_distinguishes_safety_from_insurance() -> None:
    for query in (
        "¿Es seguro llevar a mi mascota a la guardería? ¿Cuál es la edad de ingreso?",
        "¿Es seguro para mi mascota ir a la guardería? ¿Cuál es la edad de admisión?",
    ):
        assert classify_query_scope(query).scope == "unsupported"

    for query in (
        "¿Cuál es la edad de ingreso al seguro para mi mascota?",
        "Seguro para mascotas: ¿qué especies se admiten?",
        "¿Cuál es la edad de ingreso del seguro de mascotas?",
    ):
        assert classify_query_scope(query).scope == "supported"


def test_classify_query_scope_keeps_english_supported_queries_supported() -> None:
    decision = classify_query_scope("Compare coverage and deductible requirements.")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_spanish_insurance_queries() -> None:
    decision = classify_query_scope("¿Qué cobertura aplica a la hospitalización y al deducible?")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_spanish_autos_assistance_queries() -> None:
    decision = classify_query_scope("¿Qué cubre la asistencia en pequeños eventos para autos?")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_spanish_arl_rui_queries() -> None:
    decision = classify_query_scope(
        "¿Cuál es la normatividad que rige el registro único de intermediarios en ARL?"
    )

    assert decision.scope == "supported"


def test_classify_query_scope_supports_spanish_bicicletas_y_patinetas_queries() -> None:
    decision = classify_query_scope("¿Qué cubre el seguro para bicicletas y patinetas?")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_soat_queries() -> None:
    decision = classify_query_scope("¿Cuáles son las tarifas del SOAT 2026?")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_muevete_libre_queries() -> None:
    decision = classify_query_scope("¿Qué cubre Muévete Libre?")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_choque_simple_queries() -> None:
    decision = classify_query_scope("¿Qué debo hacer en un choque simple?")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_utilitarios_pesados_queries() -> None:
    decision = classify_query_scope("¿Qué cubre el plan de utilitarios y pesados?")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_viajes_queries() -> None:
    decision = classify_query_scope("¿Qué cubre el seguro de viajes internacional?")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_pac_queries() -> None:
    decision = classify_query_scope("¿Qué cubre el PAC 60 Más?")

    assert decision.scope == "supported"


def test_classify_query_scope_supports_pac_operational_queries() -> None:
    decision = classify_query_scope(
        "¿Cómo actualizar el correo para factura global web del plan complementario PAC?"
    )

    assert decision.scope == "supported"


def test_classify_query_scope_supports_pac_long_instructivos_queries() -> None:
    cotizador_decision = classify_query_scope(
        "¿Cómo incluir asegurados en el cotizador del plan complementario PAC?"
    )
    novedades_decision = classify_query_scope(
        "¿Cómo gestionar formularios web de novedades del plan complementario PAC?"
    )

    assert cotizador_decision.scope == "supported"
    assert novedades_decision.scope == "supported"


def test_classify_query_scope_supports_pac_canales_transaccionales_queries() -> None:
    decision = classify_query_scope(
        "¿Qué canales transaccionales y de apoyo tiene el plan complementario PAC?"
    )

    assert decision.scope == "supported"


def test_classify_query_scope_supports_suscripcion_facturacion_por_asegurado_queries() -> None:
    decision = classify_query_scope(
        "¿Qué condiciones aplican a la facturación por asegurado en pólizas colectivas?"
    )

    assert decision.scope == "supported"


def test_classify_query_scope_keeps_non_insurance_spanish_queries_unsupported() -> None:
    decision = classify_query_scope("¿Cómo está el clima en Bogotá hoy?")

    assert decision.scope == "unsupported"
