# Plan de migración y decisión

## Materialización documental

Destino propuesto `specs/2026-12-04-gradio-6-compat-usability/`, con
`spec.md`, `requirements.md`, `plan.md`, `tasks.md` y `validation.md`.
Primero se preparan y verifican los cinco archivos fuera del repositorio.
Materializarlos requiere despacho fresco con el checkout principal, ruta de
bootstrap por llamada, cobertura explícita v1, v2 o v3 y contrato cerrado
ligado al punto fijo posterior a la publicación pertinente. Debe ligar rama,
HEAD, índice, inventario y bytes y modos protegidos, incluir el estado ajeno
permitido, las cinco rutas de escritura y los pines del mecanismo. Si se
selecciona v3, verificar su elegibilidad de configuración y el contrato
absent-only. El grant documental recibido no contiene esa cobertura ni
contrato. Un resultado completo MATCH según la cobertura y la autorización
de escritura son precondiciones para copiar las cinco rutas. El candidato de
custodia se entrega para revisión y aceptación con la misma jerarquía relativa
`specs/<directorio>/` del destino. El espejo privado contiene sólo enlaces a
los archivos de referencia autorizados para lectura. Copiar exclusivamente
los cinco Markdown, sin el espejo, manifiesto ni recibo privado. Verificar
ambos contextos con la regla de resolución del recibo de custodia.

[Preflight y selección](../../docs/agents/executor-workflow.md#deterministic-preflight-and-bounded-recovery) ·
[bootstrap](../2026-09-17-deterministic-readonly-preflight/plan.md#bootstrap-and-later-adoption).

## Preparación futura

1. Fijar identidad del control, Python, corpus y archivos de referencia. Crear
   dos raíces de ejecución y dos entornos virtuales desechables previa
   selección del dueño. Ligar reglas privadas, registro físico y fuentes
   por huella y mismo montaje de sólo lectura antes de comparar versiones. Levantar el control y reproducir su oráculo antes de
   interpretar resultados del candidato. Conservar ambos entornos y el
   inventario de paquetes para la decisión.
2. Ajustar sólo el adaptador de `app/ui.py` para aplicar CSS en launch. Mantener
   consistentes `pyproject.toml`, fuente de verdad, y `requirements.txt`,
   export alterno. Fijar la versión candidata exacta en el insumo de la
   prueba. Cualquier cambio permanente al rango publicado se decide con el
   dueño. `Dockerfile` usa Python 3.11, instala por `pip install .` y arranca
   por el módulo. Revisar esa resolución durante el análisis local sin
   requerir build ni lanzamiento de un contenedor para este gate. Si hace
   falta cobertura nueva, limitarla a `tests/test_app_ui.py` o al reproductor
   del gate en su raíz aislada.
3. Ejecutar C con identidad y evidencia fijadas. Con PASS y autorización
   separada, ejecutar U con el mismo candidato binario/dependencias y la
   instrumentación de prueba pertinente. Documentar resultados por fila y
   devolver la decisión. Cambios posteriores del candidato o los insumos
   requieren nueva disposición y repetición de la evidencia afectada.

[Adaptador de UI](../../app/ui.py) · [dependencias del proyecto](../../pyproject.toml) ·
[export pip](../../requirements.txt) · [contenedor](../../Dockerfile) ·
[pruebas UI](../../tests/test_app_ui.py).

## Supuestos y riesgos

El dueño podrá autorizar raíces aisladas y proveer artefactos de corpus ya
existentes para los casos y sus controles. C fijará esos insumos antes de
intentar la prueba. La migración del constructor a launch puede pasar un
doble de pruebas y fallar al servir CSS real. Los riesgos principales son
cambios en la serialización o el orden del callback y `gr.skip()`, foco y
scroll en el DOM, drift del oráculo de recuperación, divergencia del resolver
y confusión de vigencia con la sola existencia de una cita. Cada riesgo tiene
un control en [validación](validation.md).

## Rollback y decisión del dueño

Ante HOLD, detener la instancia de 6.33.0, aislar su evidencia y volver a
seleccionar el artefacto de control de 5.50.0 con sus dependencias y código
identificados. En la eventual tarea autorizada, verificar importación,
arranque loopback, versión, presencia del CSS y un envío sintético con cita
visible en el control restaurado. Registrar si el rollback se ensayó y si
pasó. Preservar entornos y evidencia hasta la disposición. El rollback
descrito es local y futuro. Si una fase posterior llega a desplegarse,
el rollback de ese entorno exige su propio artefacto, preflight y permiso.

Con C y U en PASS, el dueño decide si conserva el control o autoriza un
siguiente paso local o de release. La aceptación documental por sí sola
cierra esta entrega en el nivel de evidencia estático. Ni la aprobación
del protocolo ni sus futuros PASS acreditan vigencia documental o despliegue.
