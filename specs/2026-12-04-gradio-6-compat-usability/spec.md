# Evaluación local de Gradio 6.33.0

Nivel 2 · YINI-GRADIO-6-COMPAT-USABILITY · 2026-12-04 · Candidato documental C1

## Objetivo y alcance

Decidir si Yini puede migrar de Gradio 5.50.0 a 6.33.0 conservando el
contrato de revisión del asesor. Primero se verifica la compatibilidad local
y luego la capacidad de un asesor para verificar fuentes, resolver ambigüedad
y reconocer los límites de la evidencia.

El candidato se limita al adaptador de Gradio, sus dos declaraciones de
dependencias y pruebas focalizadas en la UI si fueran necesarias. Se mantiene
el entrypoint `python -m app.ui`, el contrato tipado y el comportamiento de
recuperación, citas y contexto por turno. Esta entrega autoriza sólo la
preparación documental. Instalación, implementación, gates, uso de corpus
privados, publicación, despliegue y proveedores requieren sus propias
decisiones. No se propone ingesta ni modificación del corpus.

## Líneas base

| Referente | Observación y uso |
| --- | --- |
| Publicación indicada en el despacho | El objeto local `7ab43a8b01d86e8725f5ab2b8cc403f3155349f7` está disponible y se usa como ancla de comparación estática. Su correspondencia con una referencia externa no se verificó aquí. |
| Publicación histórica documentada | El recibo del 1 de diciembre acredita readback de `ed22e2995990a1f06760ef8d10271ae920a3699f` en ese momento. Ese recibo no vincula el OID indicado en el despacho. |
| Checkout inspeccionado | `main` en `c8d9239d700ca431be95d5a2f04cffae575faa55`, cuatro commits por delante de la referencia local cacheada `origin/main` (`5d87d1c708b61ea317d3baf1c7e347d542a4e0b8`), staging sin delta y árbol con cambios pendientes y archivos sin seguimiento. La comparación con el ancla no mostró delta en UI, dependencias, Makefile o Dockerfile. Sí mostró diferencias en recuperación local. |
| Control de ejecución futuro | Gradio **5.50.0** fijado en entorno aislado sobre el punto de partida que el dueño apruebe. El repositorio declara `gradio>=5,<6` en ambas fuentes de dependencias. El intervalo no demuestra qué versión se instaló o sirvió. |
| Candidato de ejecución | Gradio **6.33.0**, publicado en PyPI el 1 de diciembre de 2026. Usará el mismo punto de partida que el control salvo el delta de migración y transitorios justificados. |

Antes de ejecutar, el dueño debe identificar el punto de partida que contiene
los comportamientos locales aceptados y autorizar su uso con los corpus
correspondientes. Si el ancla publicada carece de esos comportamientos, sirve
para comparación de código y no como oráculo de producto. Si el control 5.50.0
no reproduce los comportamientos aceptados, el resultado es HOLD antes de
atribuir diferencias a Gradio 6. La familia real L de Viajes tiene 289
fragmentos. El acumulado histórico de 3.770 conserva su propio dictamen. El
acumulado observado de 4.186 es propuesta de línea base y su ejecución con
el control sigue NOT_RUN. En el ancla, `docs/operations/local-retrieval-rules.md`
rige la custodia de reglas, registro y fuentes. [Selección y oráculos](validation.md#familia-y-oráculos-de-viajes).

Fuentes versionables
[recibo histórico](../../docs/operations/receipts/2026-12-01-yini-publication-ed22e299.md) ·
[estado de cierres locales](../../docs/operations/execution-state.md) ·
[Gradio 5.50.0 en PyPI](https://pypi.org/project/gradio/5.50.0/) ·
[Gradio 6.33.0 en PyPI](https://pypi.org/project/gradio/6.33.0/).

## Contrato de presentación heredado

La respuesta sugerida permanece como superficie principal. Debajo, el rótulo
**Citas clave** está visible con el acordeón cerrado al inicio. Al abrirlo se
puede leer nombre de fuente, página, sección y vista previa según lo que
entrega el contrato. Base documental y estados de revisión conservan su
función. Las tablas anchas tienen indicación de desplazamiento, acceso al
contenido completo, primera columna legible mientras se desplaza y el mismo
tamaño de letra. Donde el navegador soporte el gutter, se verifica el espacio
estable de la barra. C mide presencia y paridad técnica de esos elementos
en el DOM. U observa si las personas los encuentran y los usan, incluida
la lectura asistida. [Reparto de observaciones](requirements.md#r4--presentación-accesible).

[Spec previa de acordeón y tablas](../2026-06-22-spaces-citation-accordion-and-wide-table-usability/requirements.md) ·
[validación previa](../2026-06-22-spaces-citation-accordion-and-wide-table-usability/validation.md) ·
[QA manual](../../docs/spaces-manual-qa-checklist.md).

## Salida para decisión

Compatibilidad y usabilidad son gates separados, ambos **NOT_RUN** al entregar
este candidato. Un PASS técnico habilita solicitar la revisión de usabilidad del
mismo artefacto. Con ambos PASS, el dueño puede seleccionar una fase posterior
con alcance explícito o conservar 5.50.0. Un HOLD conserva el control y
requiere una disposición sobre el hallazgo o la evidencia faltante.

[Requisitos](requirements.md) · [Plan y rollback](plan.md) ·
[Tareas y autoridades](tasks.md) · [Matriz y gates](validation.md).
