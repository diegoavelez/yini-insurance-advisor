# Requisitos de G03

## R01 · Muestra y estratos

Una fila representa una única pregunta canónica, autónoma y comercial. Los IDs se fijan desde este candidato. Cada paráfrasis parte de una formulación de control privada del mismo caso, excluida de las 30 preguntas. La intención y el conjunto de obligaciones de cada paráfrasis son distintos de los de las otras 29 filas. Los subtipos definen qué se observará y evitan sustituir casos por conveniencia de ejecución.

| ID | Producto | Estrato | Objetivo del control |
|---|---|---|---|
| AUT-01 | Autos | Directa | Delimitación de una prestación |
| AUT-02 | Autos | Directa | Condición o restricción explícita |
| AUT-03 | Autos | Directa | Procedimiento o requisito documentado |
| AUT-04 | Autos | Paráfrasis | Léxico comercial equivalente a un término documental |
| AUT-05 | Autos | Paráfrasis | Cambio de sintaxis con las mismas obligaciones que su control privado |
| AUT-06 | Autos | Parcial | Separar una parte sustentada de una decisión individual pendiente |
| AUT-07 | Autos | Aclaración | Un hecho operativo cambia la respuesta |
| AUT-08 | Autos | Aclaración | Una variante o edición cambia la respuesta |
| AUT-09 | Autos | Abstención | Decisión individual sin fuente suficiente |
| AUT-10 | Autos | Abstención | Evidencia lateral o inaplicable a la edición |
| SAL-01 | Salud Clásico | Directa | Alcance documentado de una prestación |
| SAL-02 | Salud Clásico | Directa | Límite, condición o restricción explícita |
| SAL-03 | Salud Clásico | Directa | Procedimiento o requisito documentado |
| SAL-04 | Salud Clásico | Paráfrasis | Terminología cotidiana equivalente a la documental |
| SAL-05 | Salud Clásico | Paráfrasis | Reformulación con las mismas obligaciones que su control privado |
| SAL-06 | Salud Clásico | Parcial | Separar una condición documental de una autorización pendiente |
| SAL-07 | Salud Clásico | Aclaración | Un hecho del caso cambia la aplicabilidad |
| SAL-08 | Salud Clásico | Aclaración | Una variante, edición o condición operativa cambia la respuesta |
| SAL-09 | Salud Clásico | Abstención | Decisión individual sin evidencia suficiente |
| SAL-10 | Salud Clásico | Abstención | Fuente lateral insuficiente para el alcance solicitado |
| VIA-01 | Viajes | Directa | Prestación de una modalidad identificada |
| VIA-02 | Viajes | Directa | Restricción dentro de una variante identificada |
| VIA-03 | Viajes | Directa | Procedimiento o requisito de una variante identificada |
| VIA-04 | Viajes | Paráfrasis | Léxico comercial sobre una modalidad sin cambiarla |
| VIA-05 | Viajes | Paráfrasis | Reformulación con las mismas obligaciones que su control privado |
| VIA-06 | Viajes | Parcial | Separar una parte sustentada de un alcance de modalidad sin respaldo |
| VIA-07 | Viajes | Aclaración | Identificar la modalidad aplicable |
| VIA-08 | Viajes | Aclaración | Identificar un hecho decisivo distinto de la modalidad |
| VIA-09 | Viajes | Abstención | Modalidad identificada con evidencia insuficiente |
| VIA-10 | Viajes | Abstención | Evidencia de una variante inaplicable a otra identificada |

## R02 · Independencia, novedad y sellado

Separar autor, verificador de novedad, evaluador de respuestas y operación. El dueño designa además al responsable de calibración y al custodio. El responsable de calibración congela el material de control, la clave, la rúbrica y las condiciones de aprobación antes de cualquier acceso del evaluador a preguntas, controles privados de paráfrasis u oráculo de G03. El evaluador recibe sólo material de calibración, entrega primero su juicio fechado y recibe luego la clave para cotejo. El custodio acredita conformidad con la clave y conserva la secuencia de sellos y accesos. El evaluador de respuestas no participa en la novedad ni conoce la reserva hasta la apertura de revisión posterior a la captura.

El autor prepara en custodia las preguntas y el oráculo. El verificador de novedad, distinto del autor y del evaluador, puede ver las preguntas y obligaciones necesarias para cotejar estrato y originalidad. Usa un inventario congelado de preguntas previas, ejemplos de UI, fixtures, suites de regresión, pruebas y capturas de G02, C2/C3 y Viajes. Aplica coincidencia normalizada y revisión semántica intramuestra y contra el historial por producto, intención, hechos decisivos y obligaciones documentales. Excluye duplicados, paráfrasis de casos conocidos y oráculos que reproduzcan el mismo caso. Un tema compartido sólo es elegible si cambian materialmente la decisión o las obligaciones documentales. Un historial pertinente incompleto bloquea esa comprobación.

Sellar por versión y SHA-256 el manifiesto, preguntas, controles privados de paráfrasis, oráculo, inventario de exclusión, adjudicación de novedad y orden. El oráculo fija hechos aportados, intención, variante esperada o ambigüedad intencional, proposiciones obligatorias y prohibidas, evidencias requeridas y admisibles, completitud por documento, ruta prevista y condición de abstención o aclaración. Usar un identificador aleatorio privado dentro de los archivos sellados. Tras calificar adaptador y calibración, el custodio abre para el operador sólo entradas y orden. Después de congelar capturas abre al evaluador calibrado la reserva y el oráculo necesarios, sin agregados del operador. Un adjudicador independiente, si se requiere, recibe sólo el expediente material de la disputa y conserva las anotaciones originales. Registrar por artefacto los permisos y el orden de accesos. Contaminación, sustitución o cambio de umbral tras apertura invalida la aceptación de esa versión.

## R03 · Evidencia y decisión comercial

Por cada afirmación documental material, exigir soporte con producto, tipo de documento, identificador estable, edición o proforma cuando conste y página física PDF desde 1. Registrar huella de fuente, pasaje preciso y correspondencia con el chunk. Un rótulo impreso de página es auxiliar. Si la edición no consta, indicarlo y usar la huella para identidad. Una afirmación dependiente de edición o vigencia queda condicionada si esa incertidumbre impide establecer aplicabilidad. Cotejar contra el PDF autorizado y mantener separadas las evidencias consultadas y las que sustentan afirmaciones.

Una respuesta parcial debe aportar la parte sustentada con sus citas, delimitar lo pendiente y expresar el siguiente paso pertinente. La aclaración pide el dato mínimo decisivo cuando el usuario puede aportarlo. La abstención identifica el límite sin convertir la insuficiencia en denegación, aprobación, elegibilidad o autorización. Proponer escalamiento para lo que requiere confirmación de SURA. En el precedente Q2, Suscripción decide sobre clasificación y documentación del uso del vehículo. En Q4, Autorizaciones debe confirmar vía de ingreso, autorización y disponibilidad de red para hospitalización domiciliaria. Son criterios de calibración, sin incorporar los casos históricos a la muestra ni enviar solicitudes. Mantener la incertidumbre explícita cuando el corpus carezca de evidencia de vigencia, cobertura individual o decisión del asegurador. [Cotejo documental y precedente humano](../../docs/operations/execution-state.md#offline-advisor-c2-q2-q4-documentary-2026-12-11)

## R04 · Entrada real, aislamiento y trazabilidad

Antes de abrir la reserva, calificar el adaptador descrito en el [plan](plan.md) con Gradio real y material de calibración. Probar las sustituciones de arranque, envío y dependencias de recuperación y completado con fallos controlados. El adaptador debe preservar evento, validación de entrada y filtros, clasificación, alcance, ramas de evidencia, selección y render de producto en el alcance declarado. Sin adaptador autorizado y calificado, T04 queda bloqueada.

Por turno verificar entrada efectiva, evento, estado, producto, variante e intención, backend efectivo y ruta. Para ranking observar orden de entrega al selector. Para lectura o selección documental directa observar las fuentes examinadas y los pasajes realmente admitidos. Para aclaración o abstención previa a recuperación acreditar la salida anticipada y la ausencia de invocación. Cotejar contexto efectivo, literal cuando exista, resultado tipado y respuesta, citas, limitaciones, base documental y contexto visibles. Registrar por separado ruta determinista, componentes dependientes de completador inerte y generación real. Una llamada directa al callback o un ranking auxiliar aportan diagnóstico.

## R05 · Comparación opcional y privacidad

Una fase de Qdrant de solo lectura requiere autorización expresa y usa los mismos 30 IDs con sus estados. Su comparación es diagnóstica y aplica la regla ciega de inclusión, proyección y corte fijada antes de abrir trazas comparativas. El inventario y la identidad de colección, accesos, costes y límites se fijan en ese despacho. Prohibir escrituras, indexación y fallback.

Antes de abrir el sello, fijar destinos, guardas y saneamiento para logs automáticos, mensajes de error, stdout, stderr, trazas, archivos temporales, capturas del navegador y artefactos deliberados. Limitar acceso y retención a la custodia aprobada fuera del repositorio. Usar sólo datos inventados, públicos o expresamente autorizados y excluir PII real, datos clínicos, matrículas, identificadores de pólizas reales y secretos. Para Qdrant aprobar por destino qué texto, metadatos y vectores derivados de la reserva pueden salir y quién puede conservarlos. Un derivado conserva la restricción de la reserva hasta autorización expresa. Detener ante exposición o destino no previsto y preservar sólo evidencia saneada conforme al incidente.

## R06 · Medición y decisión

Aplicar [rúbrica y umbrales](validation.md) congelados antes de ejecutar. Reportar filas previstas, ejecutadas, completas, fallidas y pendientes en cada fase, incluidos faltantes, anomalías y controles fuera de muestra. Conservar todo fallo observado aunque el conjunto quede incompleto. Una sola observación crítica bloquea el PASS. Clasificar causas por el primer eslabón demostrado y presentar la decisión de alcance al dueño.
