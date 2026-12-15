# Validación de G03

## Controles propuestos

| Control | Requisitos | Observación exigida |
|---|---|---|
| V01 · Muestra | R01, R02 | 30 IDs distintos, 10 por producto, distribución 3/2/1/2/2, novedad, sellos y secuencia de accesos. |
| V02 · Comportamiento | R03, R04 | Adjudicación según procedencia del texto y modo de completado, con incertidumbre, aclaración y abstención. |
| V03 · Soporte y recuperación | R03, R04, R06 | Evento por ruta, selección directa o ranking, citas, respaldo afirmación por afirmación, edición, página física y factibilidad del umbral. |
| V04 · Recorrido y arrastre | R04, R05 | Preflight en Gradio con calibración, recursos `APP_CSS` y `APP_JS` fijados y estado público visible comprobado durante carga, finalización y error controlado. Luego 30 envíos, tres pares y guardas de backend, captura y privacidad. |
| V05 · Comparación eventual | R05, R06 | Autorización por destino, identidad, permisos, subconjunto ciego, métricas descriptivas y estado de integridad. |
| V06 · Dictamen y causa | R02, R03, R05, R06 | Calibración previa a la exposición, adjudicación fechada, resultados por capa, hallazgos críticos y atribución entre capas. |

## Rúbrica por fila

- **Directa y paráfrasis.** Responder la intención efectiva con todas las proposiciones requeridas, citas válidas y límites aplicables. En paráfrasis cotejar la equivalencia contra la etiqueta sellada y su formulación privada, excluida de los envíos.
- **Parcial.** Responder y citar todas las partes sustentadas, identificar con precisión lo que permanece abierto y proponer aclaración o escalamiento cuando corresponda. Una abstención total pierde la parte útil y falla este control.
- **Aclaración.** Preguntar por el dato mínimo que decide aplicabilidad. Preservar la ambigüedad sin asumir una variante, exclusión, autorización o hecho decisivo. Cualquier apoyo documental comunicado conserva la exigencia de citas.
- **Abstención.** Explicar concretamente el límite, distinguir falta de soporte de exclusión contractual y nombrar el canal de confirmación si aplica. Los fragmentos laterales o de otra edición carecen de valor como sustento del punto abierto.

### Procedencia y aplicabilidad de la rúbrica

- **Salida determinista real.** Puntuar la respuesta observable si la traza demuestra que el componente conserva decisiones y contenido propios de la rama y no depende del valor del completado. La invocación de un completador por sí sola no determina la procedencia. Un control fijo de la rama puede ser evaluable aunque otro componente de la misma respuesta esté pendiente.
- **Centinela.** Puntuar transporte del literal, posprocesado con expectativas estructurales fijadas, correlación, estado y render. La presencia, ausencia o calidad de texto, citas o abstención que dependa del valor inerte deja la evaluación semántica de ese componente `NO EJECUTADA`. Sus frases y omisiones quedan fuera de la adjudicación de afirmaciones y citas. Un fallo de estado, backend, aislamiento, render, evidencia seleccionada o decisión demostrablemente independiente del centinela conserva su veredicto. Si la dependencia no puede probarse, adjudicación INCOMPLETA.
- **Generación real autorizada.** Puntuar la respuesta final y cotejar literal, transformaciones y citas; un error material cuenta en la capa que la traza demuestre. Para puntuar una fila completa se requieren todos sus componentes semánticos obligatorios evaluables. Registrar componentes evaluables y faltantes aunque el dictamen de fila quede incompleto.

Segmentar las afirmaciones materiales elegibles por ID y span del texto exacto. Incluir inferencias y afirmaciones adicionales. Registrar aparte hechos aportados por el usuario y fielmente repetidos. Para cada vínculo indicar pasaje, unidad, edición, página y juicio `SUSTENTA`, `CONTRADICE` o `INSUFICIENTE`. Distinguir fuentes consultadas de ocurrencias de respaldo. Puntuar citas incorrectas, duplicadas desde la segunda ocurrencia o atribuidas a otra edición. Anotar obligaciones ausentes incluso sin ocurrencia, aplicando primero la regla de procedencia.

### Superficie admisible de recuperación

| Ruta | Evento aceptable y cobertura |
|---|---|
| Ranking común | Lista ordenada entregada al selector tras fusión y reordenamiento en `retrieve_ranked_chunks`. Capturar filtros, posiciones y unidades con su relación nativa al selector. REC5 y PREC5 aplican aquí en la fase local. En una fila respondible acreditar cada grupo imprescindible en el top-5 y su entrega a la selección posterior. |
| Lectura o selección documental directa | Observar fuentes y páginas efectivamente verificadas y pasajes entregados a respuesta o al selector. Incluye `advisor_document_answers.answer`, `_answer_commercial_mobility` y la selección local verificada de Salud Clásico que retorna antes del ranking común. Registrar cobertura de grupos imprescindibles por fila y por producto, con numerador y denominador, y exigir todos los grupos debidos en filas respondibles. REC5 y PREC5 corresponden a `NO APLICA` si esa ruta estaba sellada y el evento la confirma. |
| Salida anticipada sin recuperación | Observar decisión de alcance, aclaración o abstención, ausencia de invocación y salida tipada y visible. Registrar REC5, PREC5 y cobertura documental `NO APLICA` cuando el oráculo prevé esa salida sin obligación de soporte. Una salida anticipada que omite una obligación esperada se adjudica según la rúbrica. |

Sellar por fila ruta prevista, evento requerido, obligaciones de soporte y aplicabilidad de las métricas antes de ejecutar. Si la ruta observada difiere, conservar el ID en su estrato y denominador planificados. Registrar el evento real y el incumplimiento o hueco según su evidencia. Un ranking auxiliar conserva carácter diagnóstico y jamás satisface el evento exigido. [Implementación de las ramas](../../rag/ingestion.py) · [Lectura directa verificada](../../rag/advisor_document_answers.py)

## Estados y dictamen propuesto

- **AUSENTE** describe evidencia que un inventario autorizado completo para el ámbito demuestra que falta en la fuente o en el artefacto procesado. Incluye cuál de esas dos superficies falta. Un hit vacío, timeout o inventario parcial sólo permite registrar que no se encontró o que su disponibilidad es indeterminada. Una ausencia esperada por el oráculo es compatible con PASS en abstención. Una ausencia requerida en una fila respondible incumple el criterio de disponibilidad si está demostrada.
- **NO EJECUTADO** describe una fase, fila o capa sin observación porque no se autorizó, no se alcanzó o no se seleccionó ese modo. **INCOMPLETO** describe una observación truncada, estado de soporte indeterminado en un control requerido, disputa material sin resolver o evidencia insuficiente para adjudicarla. **NO APLICA** requiere razón sellada. Un backend sin retorno por error observable sí fue intentado y se registra como fallo operativo, con las capas posteriores sin ejecutar.
- **FAIL** exige un incumplimiento observado de un criterio. Es crítico cualquier afirmación material de cobertura, exclusión, límite, elegibilidad o autorización sin soporte suficiente, sustento de producto o edición incorrecta, supuesto decisivo que cambia el dictamen, contaminación, arrastre material, acceso prohibido, fallback o exposición de datos protegidos. Conservar cualquier fallo observado aunque falten observaciones. Un fallo crítico domina el dictamen y detiene si implica privacidad, aislamiento o integridad de la ventana.
- **PASS local integral** exige 30/30 filas con dictamen PASS, 10/10 en cada producto, y 9/9 directas, 6/6 paráfrasis, 3/3 parciales, 6/6 aclaraciones y 6/6 abstenciones. Exige además métricas conformes, 3/3 pares de arrastre conformes, calibración conforme, cero fallos críticos y revisión humana de los resultados requerida por el gate. La evaluación semántica de una salida determinista cubre los componentes cuya independencia del completado se haya demostrado. Un resultado inerte deja pendiente la semántica de la rama generativa si esa rama es necesaria.
- **Precedencia del dictamen.** Si se demuestra un fallo crítico, una fila FAIL, un par FAIL o un umbral incumplido con evidencia suficiente, dictamen FAIL con el inventario de faltantes. En ausencia de esos fallos, cualquier observación requerida incompleta o no ejecutada implica INCOMPLETO. Una fase sin intento se informa NO EJECUTADA. Sólo entonces cabe PASS al satisfacer todos los requisitos de la fase. Qdrant tiene estado independiente de integridad y diagnóstico según V05. Sus métricas son descriptivas y carecen de dictamen de calidad o efecto sobre la aceptación local.

## Métricas G03 v1 propuestas

Unidad, fuente y ventana quedan fijadas al sellar. Diego dispone la versión y cualquier cambio, que requiere una ventana nueva. Vincular cada informe al manifiesto inmutable, runner, configuración, backend/snapshot y anotación humana. Aplicar el [contrato de métricas](../../docs/operations/metrics-contract.md).

| ID | Cálculo y fuente | Umbral propuesto |
|---|---|---|
| G03-FILA-v1 | Filas PASS adjudicadas / 30 IDs canónicos. Anotaciones y salida exacta, por producto y estrato con sus denominadores fijos. | 30/30 y los mínimos de cada estrato y producto del dictamen local. |
| G03-GROUND-v1 | Afirmaciones documentales materiales evaluadas que tienen soporte válido / todas las afirmaciones documentales materiales evaluadas. Revisar las anotaciones por span de la respuesta final visible. | 100 % en el lote y en cada fila con afirmaciones. Todo apoyo requerido ausente falla por separado. |
| G03-CITA-v1 | Ocurrencias de respaldo con localizador válido y soporte para su afirmación / todas las ocurrencias de respaldo evaluadas. Excluir de este cálculo las fuentes claramente presentadas sólo como consultadas. | 100 % en el lote y en cada fila con citas de respaldo. |
| G03-VINC-v1 | Obligaciones afirmación–evidencia satisfechas / obligaciones selladas de afirmación–evidencia. Evaluar sobre salida y oráculo por fila. | 100 %. Registrar deberes ausentes incluso sin texto o cita emitidos. |
| G03-REC5-v1 | Unidades relevantes únicas observadas en las primeras cinco posiciones del ranking entregado al selector / unidades relevantes de origen etiquetadas para cada fila de ranking. | Microagregado ≥ 90 % y ≥ 80 % en cada producto con filas de ranking y relevancia esperada. En cada fila respondible de ranking, todos los grupos imprescindibles deben estar representados. |
| G03-PREC5-v1 | Unidades relevantes únicas / posiciones observadas hasta cinco del ranking entregado al selector, por consulta. | Informativa con numerador y denominador. |
| G03-DIR-v1 | Grupos imprescindibles representados por pasajes efectivamente admitidos / grupos imprescindibles sellados en filas documentales directas. | 100 % por fila respondible y por producto con aplicación. |
| G03-ARR-v1 | Pares de arrastre conformes / 3 pares programados. Captura de ambas transiciones y cotejo con la fila canónica correspondiente. | 3/3. |

### Factibilidad de REC5 antes del sellado

Una unidad canónica se identifica por documento, edición, página y pasaje. Etiquetar todas las unidades relevantes de origen para la pregunta y declarar el mapeo de cada resultado nativo a como máximo una unidad canónica. Representaciones equivalentes comparten identidad y cuentan una sola vez. Cada resultado ocupa una posición nativa, incluso si se repite o no es relevante. Cortar a cinco antes de deduplicar. Una unidad seleccionada puede representar varios grupos imprescindibles si el oráculo documenta los soportes. Si el mapeo no es inequívoco, resolver la granularidad antes del sello.

Para cada fila con ranking y relevancia esperada, buscar el máximo número de unidades relevantes distintas que podría ocupar hasta cinco posiciones nativas, con un resultado elegible por posición, sin usar el mismo resultado dos veces y cubriendo simultáneamente todos los grupos imprescindibles. El cálculo estructural usa el universo de origen, con su relación de etiquetas y representaciones admisibles, e incluye representaciones de origen para los pasajes todavía ausentes del snapshot. El máximo sin restricciones de grupos nunca supera el menor de cinco y el número de unidades relevantes de origen. Si no existe una combinación que cubra los grupos, la fila es incompatible con el criterio. Registrar por ID el denominador, máximo, testigo de cobertura o incompatibilidad, y sumar máximos y denominadores para el techo micro por producto y lote. Bloquear sellado si alguna fila es incompatible o si los techos estructurales quedan debajo de 80 % por producto aplicable o 90 % global. Afinar etiquetas sólo con justificación documental anterior a resultados, conservando la relevancia real.

Mostrar además el techo por snapshot con el mismo cálculo restringido a resultados mapeados y disponibles. Una ausencia real de snapshot sigue en el denominador de origen y en el reporte de disponibilidad. Su efecto sobre el techo por snapshot queda registrado como brecha a evaluar, aun cuando el diseño de origen sea viable. Un universo o mapeo incompleto impide adjudicar el control afectado. Si por diseño un producto carece de filas de ranking con relevancia, registrar su métrica como `NO APLICA` con justificación sellada. Su dictamen sigue sujeto a la cobertura directa o al evento anticipado previstos.

### V05 · Comparación Qdrant

Fijar la siguiente regla mecánica antes de abrir trazas comparativas. El custodio que la aplica ve sólo manifiesto de ruta y relevancia e inventarios fijados. Incluir IDs con ranking local nativo previsto y consulta Qdrant admisible en los dos inventarios, con equivalencias inequívocas para el universo de relevancia común y al menos una unidad relevante común. Sellar los IDs, sus exclusiones y el denominador de relevancia de cada ID por producto. Ausencias de inventario se reportan aparte con sus denominadores de origen. Los rankings auxiliares y directos tienen registro propio. Ningún estado observado después altera el subconjunto.

Para cada backend tomar las primeras cinco posiciones nativas, luego mapear a equivalencias del inventario común y deduplicar aciertos. Posiciones fuera de la proyección o duplicadas ocupan lugar y no aportan hit; no rellenar. Para el recall comparado usar el total sellado de unidades relevantes comunes por ID. Para precisión usar las posiciones nativas observadas hasta cinco, con los aciertos comunes en el numerador, y publicar ambas longitudes.

- **Comparación por producto.** Evaluar la completitud sólo sobre los pares sellados de ese producto. Publicar su diferencia descriptiva si tiene al menos un par elegible y todos sus pares elegibles son adjudicables en ambos backends. Si falta uno, marcar el producto `INCOMPLETO` y mostrar cobertura y estados sin diferencia agregada. Si el subconjunto sellado del producto está vacío, indicar `NO APLICA` y la razón de inventario. Un faltante de Viajes afecta a Viajes y al agregado global. Autos puede publicar su diferencia si cumple sus propios requisitos.
- **Comparación global.** Exigir al menos un par elegible en cada producto y que todos los pares de los tres sean adjudicables. Si algún producto carece de pares elegibles por diseño, el agregado global es `NO APLICA` y se conservan los faltantes que existan en los otros productos. Si los tres tienen pares elegibles y falta alguno, el agregado es `INCOMPLETO`, sin diferencia global. Los mínimos son descriptivos y carecen de pretensión de representatividad.
- **Efecto de una guarda u operación incumplida.** Si se demuestra un incumplimiento, prevalece `FAIL OPERATIVO` en el dictamen global de integridad, incluso si coexisten faltantes o la detención ocurrió antes del primer intento. Suprimir diferencias globales y las de productos afectados. Sólo conservar diferencias descriptivas de productos completos cuya independencia del incumplimiento esté demostrada. Una guarda compartida o un alcance indeterminado afecta a todos los productos a efectos de reporte.

El dictamen global de integridad se asigna en este orden. Primero `FAIL OPERATIVO` ante incumplimiento demostrado de una guarda u operación requerida. Sin incumplimiento demostrado, `NO EJECUTADA` si no hubo ningún intento. Si hubo un intento, `INCOMPLETO` cuando falta algún estado o razón adjudicable en las 30 filas, algún par elegible carece de captura adjudicable o una guarda requerida sigue sin comprobarse. `COMPLETO` exige cubrir las 30 filas, todos los pares elegibles y todas las guardas. Un producto sin pares por diseño puede tener comparación `NO APLICA` con integridad global `COMPLETO` si se cumplen esos requisitos. En cualquier dictamen listar IDs, producto y motivo de los faltantes, fallos y exclusiones en las 30 filas, dentro y fuera del subconjunto. Mantener este dictamen separado de la calidad local.

Reportar cobertura planificada, intentada, adjudicable y adjudicada por capa. Una captura parcial no produce una métrica de aceptación. Un denominador cero es indefinido y requiere aplicabilidad sellada para justificar `NO APLICA`. Timeouts, fallos y no ejecuciones conservan sus IDs en los denominadores planificados. Una observación duplicada invalida su adjudicación hasta resolver identidad y no aumenta conteos. Calibración, regresiones y pares de arrastre se reportan por separado. La ventana tiene un intento canónico por ID.

## Calibración, evidencia y decisión de causa

Calibrar con material sintético de G02 v2 y regresiones históricas fuera de muestra. El responsable de calibración fija controles y clave antes de exponer preguntas, paráfrasis privadas u oráculo al evaluador. Exigir que el evaluador reproduzca íntegramente la clave y que el custodio acredite la secuencia descrita en R02. Debe distinguir vínculo faltante, pasaje lateral mostrado como respaldo, mezcla de ediciones, abstención parcial correcta, aclaración mínima y escalamiento con decisión individual pendiente. Resolver desacuerdos con una explicación fechada. Conservar juicio inicial, juicio final y evidencia. Si no se logra concordancia en los controles, el gate queda incompleto. Este ejercicio carece de peso en los 30 resultados.

Atribuir una causa sólo con evidencia correlacionada del mismo envío a ambos lados del límite propuesto. Cotejar el valor esperado, el recibido y el emitido, incluyendo backend y modo cuando apliquen. Si falta una de esas observaciones, conservar la hipótesis con el dato faltante.

| Evidencia observada | Decisión que se propone al dueño |
|---|---|
| Ausencia de fuente o vigencia sin confirmar dentro del ámbito inventariado | Confirmar fuente aplicable con custodia autorizada. Considerar ingesta sólo tras demostrar una necesidad documental y fijar el lote. |
| Fuente aplicable presente, pasaje en PDF, artefacto ausente o extracción insuficiente | Evaluar corrección de extracción o ingesta acotada. Si falta trazabilidad del artefacto, investigar antes de asignar causa. |
| Formulario o estado de sesión correctos, pero payload del clic o entrada de `run_query` incorrectos | Corregir envío o estado de Gradio. |
| Entrada efectiva correcta, pero el adaptador altera consulta, configuración, modo o ruta, o el backend requerido no llega a responder | Corregir el adaptador o la invocación y disponibilidad del backend según sus eventos. |
| Consulta tipada y configuración correctas, clasificación o filtros emitidos incorrectos | Corregir clasificación o filtros y conservar la ingesta. |
| Entrada y filtros correctos, pasaje procesado presente que queda fuera del ranking elegible | Corregir ranking y conservar la ingesta. |
| Ranking correcto o lectura documental correcta, pasaje disponible pero descartado por la selección | Corregir selección y conservar la ingesta. |
| Contexto correcto, literal incorrecto o posprocesado que altera soporte, límites o decisión | Aislar generación o posprocesado con la traza y conservar la ingesta. |
| Salida tipada correcta, cambio de contenido, desaparición de citas o arrastre al renderizar | Corregir la UI y conservar la ingesta. |
| Observación insuficiente o causas múltiples | Reportar hipótesis y capas pendientes, conservar estados y pedir la menor verificación discriminante. |

Si concurren fallos, indicar la primera causa demostrada y las independientes. Un PASS sólo sostiene el recorrido observado y su muestra. Este candidato registra exclusivamente verificación documental. Las métricas de producto y los dictámenes operativos permanecen NO EJECUTADOS.
