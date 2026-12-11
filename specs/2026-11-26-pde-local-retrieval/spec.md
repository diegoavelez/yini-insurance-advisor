# Recuperación local de Protección Digital Empresas

Nivel 1 · YINI-PDE-RETRIEVAL-01 · 2026-11-26

El lote fijo ya contiene la evidencia que las consultas pierden entre
clasificación y ranking. El cambio debe admitir una renovación vinculada al
producto sin admitir renovaciones ajenas y recuperar la evidencia operativa
con el corpus local actual.

## Plan

1. Reproducir con el recibo fijo `yini-pde-local-03` y la entrada habitual de
   clasificación, ranking y armado de respuesta. Separar los rechazos antes
   del ranking de la ausencia de los pasajes en los primeros cinco puestos.
2. Acotar el clasificador y la expansión léxica por producto o intención.
   Resolver el producto desde la mención explícita en la consulta. Para
   procedimientos, permitir una preferencia documental cuando el cuerpo
   contiene evidencia directa. Evitar fijar preguntas, IDs o respuestas.
3. Ejecutar el mismo arnés contra el lote de 84 y el corpus local completo,
   con filtros vacíos en la entrada, consultas literales, paráfrasis y controles
   ajenos. Sustituir sólo los límites de búsqueda remota, embeddings y
   completado. Conservar la selección de evidencia y las citas tipadas reales.
4. Enlazar los IDs citados con las páginas físicas verificadas en los PDF
   fijados por el recibo y registrar el delta y las huellas. Conservar todos
   los artefactos y cambios preexistentes.

## Aceptación

| Caso | Evidencia requerida en top 5, prompt y citas tipadas |
|---|---|
| Vigencia Q1 | Régimen de vigencia en el clausulado. |
| Renovación Q2 | Requisitos de renovación en la FAQ. |
| Incidente Q3 | Requisitos del procedimiento de atención en el protocolo. |

[Criterios literales bajo custodia](../../docs/operations/receipts/local-evidence.md#referencia-bf0e2917914ecc1e).

La comprobación usa las mismas huellas de chunks y conserva la vigencia
actual como no confirmada. Como los chunks existentes carecen de paginación,
el recibo verifica el localizador físico contra el PDF y lo enlaza con la
cita emitida por ID. El campo de página tipado conserva la procedencia
disponible. El completador inerte comprueba el ensamble. El ranking semántico
remoto y la calidad de una respuesta generada requieren evidencia posterior.

### Lectura de las citas físicas

Vigencia Q1 usa el clausulado, p. física 9, numeral 5. Renovación Q2 usa
la FAQ, p. física 3. Incidente Q3 usa el protocolo, p. física 3. El
[estado de ejecución](../../docs/operations/execution-state.md)
conserva el alcance local de los cierres.
