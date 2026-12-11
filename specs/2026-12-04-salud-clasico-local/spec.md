# Salud Clásico · Lote local

Nivel 1 · YINI-SALUD-CLASICO-LOCAL · 2026-12-04

## Fuentes y alcance

Sólo los dos PDF aprobados de `SALUD/SALUD CLASICO`, ambos con vigencia actual sin confirmar. Conservar las rutas de origen y usar Docling local una vez en una raíz aislada. Preservar el corpus previo de 3.770 fragmentos y añadir únicamente los artefactos y pasajes de estas fuentes.

| Fuente | Tipo | Página física decisiva |
| --- | --- | --- |
| brochure salud clasico.pdf | Guía comercial | 2, tarjeta «Red abierta» |
| clausulado plan salud clasico.pdf | Clausulado | 6, sección I, numeral 1.8 |

## Criterios de aceptación

- S1 histórica. Citar la tarjeta de red abierta para consulta externa, médicos y exámenes de laboratorio. Cotejar la estructura visual y acotar la cita a la tarjeta.
- S2 histórica. Citar el numeral 1.8 con el acuerdo entre la persona asegurada, el médico tratante y SURA. Conservar las condiciones que aporte el pasaje completo.
- Ejecutar ambos literales con selector vacío por el callback real, en sesiones nuevas, en el lote y en el corpus acumulado. Verificar citas visibles y tipadas, vista previa y todo el contexto de completación. Si falta la fuente decisiva, abstenerse.
- Conservar fuentes, registro previo y artefactos ajenos. Cero proveedores, descargas y escritura Git. Distinguir el resultado local de generación real y de vigencia contractual.

## Corrección C1

- S1 acepta «hay cobertura de red abierta» con el mismo alcance documental de S1 histórica. Sin el brochure aplicable o con un selector incompatible, la consulta se abstiene antes de usar recuperación general. La solicitud explícita de otra prestación, o de la fuente equivocada, queda fuera de estos temas verificados.
- La vista previa del numeral 1.8 muestra íntegro el pasaje registrado, incluidos los tres partícipes y la condición sobre la zona de cobertura de la red. La extensión sólo se configura en ese pasaje. No se añade contenido del numeral 1.9.
- Repetir S1 histórica, S1 con la paráfrasis y S2 en el lote de 416 y el acumulado de 4.186. Contrastar citas, vista previa y bloques efectivos. Mantener las huellas de ambos corpus y de los artefactos de ingesta.

## Corrección C2

- El encabezado explícito de Salud Clásico se reconoce con coma, dos puntos, punto y coma, punto, raya, semirraya, guion, espacio o signo de apertura de pregunta. El mismo reconocimiento delimita la fuente para la selección y la guarda. La pregunta restante debe corresponder por completo al tema verificado de esa fuente.
- Validar ambos corpus, incluida la paráfrasis con dos puntos, con controles de fuente ausente, selector incompatible, extensión del nombre del producto y preguntas ajenas o compuestas. Conservar la cita íntegra y el bloque del numeral 1.8 en S2.

## Ruta opcional por ID para S1

- `SALUD_S1_VERIFIED_RETRIEVAL=local` mantiene el modo predeterminado.
  En modo `qdrant`, la consulta S1 reconocida de red abierta solicita sólo
  el punto `a9e8fdb8-4975-5249-8890-b8ddbef76a27` en `yini-policies`,
  mediante lectura por ID con consistencia `all`.
- La identidad y los bytes del punto se cotejan con el payload aprobado.
  El registro físico y la huella del PDF autentican la cita del brochure,
  p. 2, con la identidad original del fragmento 0010 y su huella cotejada
  entre el punto y el registro.
- Si falta el punto, difiere o falla su lectura, el handler se abstiene
  sin consultar el corpus local ni hacer búsqueda vectorial. S2 conserva
  su opción de recuperación independiente.
- Comprobar desde el callback habitual una lectura real y la cita íntegra,
  y simular ausencia, divergencia de payload y cambio de la huella del
  fragmento original en el registro, en memoria y con completador inerte.

## Ruta opcional por ID para S2

- `SALUD_S2_VERIFIED_RETRIEVAL=local` conserva el comportamiento predeterminado.
  Con `qdrant`, el handler solicita sólo `10d3777d-dede-5be3-8c67-69209ac32ec6`
  en `yini-policies` con consistencia `all`.
- Comprueba el payload aprobado y contrasta la huella de 0025 con el registro
  y el PDF. Cita íntegro el numeral 1.8 en p. física 6 y conserva la respuesta
  aceptada sobre persona asegurada, acuerdo con médico tratante y SURA, y
  condición territorial. Esta ruta no necesita completación externa.
- Ante ausencia o divergencia, se abstiene sin búsqueda ni sustitución local.
  S1, Autos y los modos locales mantienen sus ámbitos propios.

### Insumos de ejecución de las respuestas documentales

La lectura directa usa `pypdfium2` en la versión declarada, PDF autorizados
con identidad SHA-256 conocida y, para las ocho consultas de Salud, el corpus
local ya preparado. El registro distribuye identidad, página, rangos y huellas.
Las reglas privadas se mantienen en la custodia indicada por la
[guía de reglas locales](../../docs/operations/local-retrieval-rules.md).
Si falta un insumo exigido o diverge su identidad, la ruta evaluada se abstiene.
