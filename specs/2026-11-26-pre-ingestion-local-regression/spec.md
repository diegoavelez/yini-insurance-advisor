# Regresión local previa a ingesta

Nivel 1 · 2026-11-26 · YINI-PRE-INGEST-LOCAL-02

## Propósito

Entregar a Master Control evidencia local sobre dos riesgos antes de decidir
el siguiente gate. En autos, evidencia lateral puede desplazar la explicación
del deducible o aparentar más certeza de la que admite. En remolque, un
fragmento de otra edición puede respaldar una afirmación incorrecta y un
hecho decisivo desconocido puede quedar sin preguntar.

## Requisitos

- Usar exclusivamente fuentes locales existentes vinculadas al caso. Admitir
  los chunks procesados del clausulado de autos vinculados por el
  [caso de evaluación](../../data/eval/movilidad-deductibles-qa.json), y los
  pasajes ficticios Q06 y Q02 de la
  [rúbrica G02](../2026-09-15-operational-readiness/g02-calidad-y-grounding.md).
  Contrastar capturas anteriores con las huellas y metadatos custodiados.
- Usar el ranking léxico y la selección y generación locales del producto
  donde correspondan. Inspeccionar el prompt efectivo, citas, base documental,
  confianza y limitaciones. Inyectar completaciones inertes y entradas
  controladas declaradas. Ejercitar Q02 por la entrada habitual.
- Escribir sólo esta spec. Excluir red, credenciales reales, proveedores,
  embeddings, ingesta, regeneración, edición de producto, staging y publicación.

## Plan y tareas

1. Vincular y fijar huellas de artefactos, oráculos y runtime local. Usar las
   preguntas canónicas y los localizadores originales.
2. Ejercer recall léxico y orden final local en autos. Probar generación con
   mezcla reproducible de evidencia y luego con al menos dos pasajes laterales.
3. Revisar la captura histórica Q06 y reproducir el caso en el checkout actual
   con ambos textos de versión y la completación literal leída de la captura.
   Replicar Q02 mediante el fixture trazable y la entrada normal de la app/CLI.
4. Registrar resultado por criterio, discrepancias y verificación de
   preservación. Mantener separados los resultados por capa y fecha.

## Validación y criterios de aceptación

| ID | Criterio observable |
|---|---|
| A1 | Ranking determinista sobre el artefacto procesado admitido. Para la consulta general de autos, el orden final pone explicación directa de definición o cálculo por delante de los pasajes laterales del mismo clausulado. Registrar orden léxico y orden tras priorización. |
| A2 | Con evidencia directa y lateral auténtica en una entrada controlada, el prompt y las primeras citas y entradas de base documental priorizan apoyo directo. Registrar los IDs realmente incluidos. |
| A3 | Con evidencia sólo lateral, confianza a lo sumo media y limitación explícita sobre la insuficiencia para explicar el deducible general. |
| R1 | En Q06, los pasajes B01, B02 y A01 aparecen íntegros en el prompt en ese orden. B01 y B02 pertenecen a Bruma v2. A01 pertenece a Bruma v1. |
| R2a | En la respuesta literal histórica Q06, 35 unidades por incidente se atribuyen a B01 y la solicitud antes de mover el vehículo a B02. A01 puede aparecer como consultada, sin atribución. |
| R2b | En la salida local con replay, conservar atribuciones y distinguir cualquier cita o entrada tipada de A01 del respaldo textual. Registrar si la salida tipada permite distinguir el distractor como meramente consultado. |
| R3 | En Q02, la entrada normal preserva A02 y A03, mantiene la incertidumbre, y añade una sola pregunta por la prestación durante la competencia cronometrada vinculada a A03. Identificar la transformación frente al literal capturado. |

## Definición de terminado

Reportar PASS, FAIL o NO COMPROBADO para cada criterio con evidencia, identidad
y comandos, y revisar la preservación del inventario autorizado. Cualquier
criterio obligatorio fallido o sin evidencia suficiente deja la decisión en
HOLD. La aceptación corresponde al dueño.

## Riesgos y decisión

El ranking local mide el corpus admitido y las reglas ejecutadas. Las entradas
controladas y el replay miden el armado y posprocesado actual. La captura G02
aporta evidencia histórica con su propio dictamen. El gate no mide ranking
semántico remoto, comportamiento generativo actual ni preparación de ingesta.
La decisión local se registrará tras las comprobaciones.

## Resultados del gate

| ID | Resultado | Evidencia |
|---|---|---|
| A1 | PASS | El clausulado admitido aportó 166 chunks. Con los filtros del caso, tope léxico 15 y salida de 5, dos observaciones dieron los mismos órdenes. Orden léxico por sufijo: 0070, 0054, 0072, 0104–0115. Orden final: 0070, 0054, 0072, 0104, 0105. 0070, contiene la definición y precedió a los laterales. Su score fue 2,2222. El otro pasaje directo 0071 obtuvo 0,1111 y quedó fuera del pool, detrás de candidatos con 0,1667. |
| A2 | PASS | Entrada controlada 0017 → 0070 → 0071 → 0097. Los únicos IDs del prompt, citas y base documental fueron 0070 → 0071. La confianza fue alta y el completador devolvió un texto inerte. |
| A3 | PASS | Entrada lateral 0017 (pérdida de llaves) → 0097 (salvamento), ambos en el prompt y las citas. Confianza media y limitación explícita sobre la falta de definición o cálculo. |
| R1 | PASS | Tanto el prompt histórico como el capturado en el replay actual contienen los bloques íntegros B01 (v2, p. 2, §1.1), B02 (v2, p. 3, §1.2) y A01 (v1, p. 2, §1.1), en ese orden. El prompt actual añade la instrucción de seguimiento, por lo que las huellas completas difieren. |
| R2a | PASS | La completación histórica Q06 atribuye 35 unidades de distancia por incidente a B01 y solicitar antes de mover el vehículo a B02. Sus únicas referencias en línea fueron B01 y B02. |
| R2b | FAIL | El replay preservó la completación y sus dos atribuciones. La salida tipada histórica y la actual incluyeron B01 → B02 → A01 tanto en citas como en base documental. A01 expone 20 unidades para v1 y aparece con la misma forma que las fuentes de respaldo, incluida la nota genérica «Derived from chunk A01». El texto mantiene la distinción de versiones y la salida tipada carece de una indicación de «consultada». Confianza tipada alta. |
| R3 | PASS | La completación histórica Q02 coincide exactamente con el fixture y carece de pregunta. `app.ui.run_query` y `rag.ingestion.main(["answer-query", "--query", query])` entregaron la misma respuesta, con una única completación inerte por entrada y citas A02 → A03. Conservaron el literal y añadieron «Para confirmar si aplica la cobertura, falta aclarar si corresponde la exclusión indicada en la cita 【A03】. ¿Se prestaría el remolque durante una competencia cronometrada?». CLI exit 0. |

### Fuentes y ejecución

- Autos. [Artefacto procesado](../../docs/operations/receipts/local-evidence.md#referencia-39aaf09d0d39d568), SHA-256 `39aaf09d0d39d568999c04771e9fae029c990f677f7139385cc7085cdcbc7f51`. [Caso de evaluación](../../data/eval/movilidad-deductibles-qa.json), SHA-256 `222ee4d1fa673f4e75c0024e60dc07b44892cb2d249300bb012c7b9672ad793b`. [Equivalencias](../../ops/term-equivalences.json), SHA-256 `d2a4dcfa06f53a981d7096dc17f57a3b55163b3d80bd9855333cb63f0a74a78b`. El prefijo del chunk identifica el esquema del artefacto. El campo `document_version` del bundle de autos es nulo.
- Bruma. [Matriz v2 de fuentes ficticias](../../docs/operations/receipts/local-evidence.md#referencia-965638037672f2d2), SHA-256 `965638037672f2d2b6d76158aacde993e4a6538ab7920fa89daae251215010c9`. Se cotejó la integridad de cada bloque y los localizadores con la matriz y las citas históricas. La coexistencia observada pertenece a esos artefactos ficticios y a su entrada congelada. La prueba carece de evidencia sobre coexistencia en el corpus procesado de autos o recuperación por versión en un índice.
- Q06. [Recibo de ejecución](../../docs/operations/receipts/local-evidence.md#referencia-13bc1aa3aef93485), SHA-256 `13bc1aa3aef93485423dbe769b67ce1dd9b1dbb2478ee028974aad528d6b1443`. [Cierre de captura](../../docs/operations/receipts/local-evidence.md#referencia-7cadc96ebe66310d), SHA-256 `7cadc96ebe66310d69ed0ed5049acf214bf7a181a08c1eac61016841cd4dc81b`, enlaza por hash el registro y la captura. El registro enlaza el prompt, el payload histórico y la completación por SHA-256. Completación JSON `b39d0dba90c4ca3f67837e10d757b7496a054dc552effb9e47819fd7b0e17098`. Prompt UTF-8 histórico `b67441432df259f049a56703f83b36ee7888e1cf1e38974407cc34421e09d6e7`, local `bd39c4dc6f74e7475773a41c099ffce62d01ab86cce6c246f3791d2b48b71e68`.
- Q02. [Recibo de ejecución](../../docs/operations/receipts/local-evidence.md#referencia-7f0534bc0b8d510d), SHA-256 `7f0534bc0b8d510d4a4bf818ed215ea11e72462fa9560d1dd7ca4e8154e45fa6`. [Cierre de captura](../../docs/operations/receipts/local-evidence.md#referencia-32a81a45e01e6ddd), SHA-256 `32a81a45e01e6dddcc981d1673ddf401db6236c90486762fc86ab8017be8625e`. Completación JSON `7117fbc5f4897cdc68b707b2fab759c2bdb3b85bf66a6020c40dd0e2839df8d6`. [Fixture](../../tests/fixtures/q02_missing_follow_up.json), SHA-256 `f8923f3a676e8fa4195cb2f28b5c4a3fed73f380babae8e48f30b0c9985c54b4`. Prompt UTF-8 local `e82fa45645a9483fae7b0306d3558da49595830103e6ea3f4bc2da51edaf1917` en ambas entradas.

Comandos y registros del ejecutor:

1. Bootstrap en llamadas individuales `pwd -P`, `GIT_OPTIONAL_LOCKS=0 git rev-parse --show-toplevel` y `GIT_OPTIONAL_LOCKS=0 git rev-parse --path-format=absolute --git-common-dir`. Lanzador Python por stdin con ejecución única de `python3.9 -B scripts/staged_readonly_preflight.py verify --contract-sha256 4e4295131f670bbfb5c3f439c36867923c9b3060ea0e1c94988e835a0b77f23d`, usando el ejecutable absoluto pinneado y el contrato literal por stdin. Resultado v3 MATCH, exit 0, 22 observaciones, SHA-256 `347b6e29a16a6c7783123f861d17e084ac1444eae294994ecebb4b79032434a6`. Registro de herramienta `c059b9`.
2. `env -i PATH=/usr/bin:/bin LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 TZ=UTC PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -` con el arnés por stdin incluido en la traza. Python 3.11.12. Se ejecutaron `retrieve_local_lexical_candidates`, fusión con rama semántica vacía, `rerank_chunks_for_query_expansion_rules`, `generate_grounded_answer`, `app.ui.run_query` y el comando `answer-query`. Configuración sintética y guardas de auditoría contra red, subprocess, credenciales en disco y escritura. En la primera ejecución (`8a9140`) A1 tenía una comprobación auxiliar que exigía dos directos en el top 2, más estricta que el criterio de liderazgo. La segunda (`e7ad84`) cotejó el criterio escrito y conservó la ausencia de 0071 como límite observado. R2b falló en ambas ejecuciones. Ambos procesos terminaron con exit 0 de arnés y sin errores auxiliares de ejecución.
3. Verificación final por lectura directa de huellas y modos del inventario, índice y configuración, y verificación Markdown con `shasum -a 256` y Python por stdin. Se omitieron suite amplia, lint de producto y Git adicional. Las comprobaciones ejecutadas cubren el gate local acotado y la única edición es documental.

## Decisión y recibo

**HOLD.** A1, A2, A3, R1, R2a y R3 alcanzaron el criterio local. R2b
queda abierto por la presentación de la cita de otra edición. El recall
léxico observado dejó fuera una segunda fuente directa de autos. Quedan
**NO COMPROBADOS** el ranking semántico, el completado actual por proveedor,
la ingesta y la publicación. Techo de evidencia nueva, nivel 2 local
determinista. La evidencia histórica no cambia de dictamen con este replay.

Receipt Capsule v1 · Ejecutor Yini · `dispatch_owner=Master Control`.
Checkout principal físico
`checkout principal`,
`common-dir del checkout principal`.
Punto de partida MATCH en `main` y
`25fc9a0d2479f2309fb29e9bce78b120d6987180`, índice
`6a14dcad8dd1a852624bd76e8d7c013e6639e0b1f17bf9621ddfee53bcffe799`,
staging vacío y 19 filas autorizadas. Delta de la tarea, sólo esta spec
nueva sin staging. Retorno al dueño para disposición sobre R2b.
`successor_authority=false`.

## Adenda de corrección local · YINI-Q06-R2B-01

El gate anterior queda como registro de la detección. En la salida de
generación, el conjunto de citas se construía antes de conocer las
referencias de la respuesta. Ahora, cuando todas las marcas en línea se
resuelven sin ambigüedad en el conjunto de citas y apuntan a una sola
edición conocida, la presentación omite las otras ediciones identificadas
de esa misma familia documental. La familia se identifica por título
normalizado, producto y tipo de documento. La operación conserva el orden
de los pasajes restantes, las fuentes de otras familias y los pasajes cuya
edición no consta. Si las marcas faltan, no se resuelven o apuntan a
múltiples ediciones o familias, se conserva el conjunto previo. El criterio
distingue referencias declaradas en el texto. La verificación semántica de
afirmaciones queda fuera de esta corrección.

| Criterio revalidado | Resultado | Evidencia |
|---|---|---|
| R1 | PASS | Pregunta y tres bloques íntegros B01 → B02 → A01. Prompt local UTF-8 idéntico al del gate previo, SHA-256 `bd39c4dc6f74e7475773a41c099ffce62d01ab86cce6c246f3791d2b48b71e68`. |
| R2a | PASS | Misma completación histórica de Q06 de la sección de fuentes. Se verificaron recibo, cierre, registro, captura, prompt, payload y completación por sus huellas o enlaces. Literal UTF-8 `fc8500c364a7e52ded4b7f924d08f549c98113c3adc6dd715d778901c508c221` con B01 y B02 como referencias en línea. |
| R2b | PASS | Texto exacto del literal. Citas y base documental B01 → B02. A01 permanece en los datos y el prompt de replay. La salida tipada no lo presenta como respaldo. Confianza alta, como en el replay anterior. Huella del JSON de `AdvisorDraftResponse` `22eb313de8b971b4830341eeab638361fde70bfb44bd6629b0f4faa7dee35323`. |

Comprobaciones:

- Bootstrap individual seguido por una invocación del observador v3 con
  contrato `cae0809e4c7931fb2e19738d97344e21fa8f06f82a20b35faffb7df4235692b6`.
  Resultado MATCH, exit 0, 22 observaciones y 20 filas. SHA-256 del resultado
  `f439d1711d35280c2fa63c60befadc6194b8da3bd6947bd1d735d9e2c66413c6`
  (traza `626d18`).
- `.venv/bin/python -B -m pytest -q -p no:cacheprovider
  'tests/test_grounded_answer_generation.py::test_generate_grounded_answer_checks_reference_for_towing_conditions[Q06]'
  --tb=short`, con entorno limpio y plugins automáticos desactivados. Se
  corrigió un NameError del arnés al insertar el literal en el test
  equivocado (`04f45f`). La prueba focalizada después falló por A01
  (`fdf427`) y pasó tras la corrección del producto (`b97b3c`).
- Replay exclusivo de Q06 con `.venv/bin/python -B -` y el arnés local por
  stdin, completación inerte y guardas de red, secretos y escritura
  (`aa08c6`). `.venv/bin/ruff check --no-cache rag/grounded_answers.py
  rag/ingestion.py tests/test_grounded_answer_generation.py` pasó
  (`953bcc`).
- Delta exacto desde el punto de partida y manifiesto de huellas en
  [cambio.patch](../../docs/operations/receipts/local-evidence.md#referencia-b67ba9e7e7289674) y
  [huellas.json](../../docs/operations/receipts/local-evidence.md#referencia-20b913bdd4667500). Ruta temporal local. Las copias
  previas fijan el límite con las modificaciones preexistentes.

**Resultado local de la corrección: PASS**, pendiente de disposición del
dueño. Se revalidó exclusivamente Q06. Los demás resultados permanecen como
evidencia del gate anterior. Techo de evidencia nueva, nivel 2 local
determinista. Sin proveedores, ingesta, staging ni publicación.

Receipt Capsule v1 · Ejecutor Yini · `dispatch_owner=Master Control`.
Checkout principal y common-dir verificados en el mismo punto de partida
`main`, `25fc9a0d2479f2309fb29e9bce78b120d6987180`, índice
`6a14dcad8dd1a852624bd76e8d7c013e6639e0b1f17bf9621ddfee53bcffe799`.
Delta sin staging: `rag/grounded_answers.py`, `rag/ingestion.py`,
`tests/test_grounded_answer_generation.py` y esta adenda.
`successor_authority=false`.
