# Corrección de la matriz comercial local de Movilidad

Nivel 1 · YINI-MOVILIDAD-CORRECCION · 2026-12-03

## Comportamiento

- Deducible particular. Sin producto identificado, pedir el seguro. Para Autos, explicar que el deducible está en la carátula por cobertura (p. física 16) y pedir la carátula y cobertura afectada para determinar el valor particular. El corpus general no aporta ese valor.
- Remolque y competencia. Sin producto identificado, pedir el seguro. Para Autos, combinar 5.3.1 de p. 36 y 5.3.9 de p. 37. Distinguir la solicitud a SURA de contratar por cuenta propia sin consentimiento previo, con la salvedad de fuerza mayor que impida comunicarse. La exclusión por competencia exige el nexo con la participación. Exponer las reglas y pedir sólo los datos de solicitud, consentimiento, fuerza mayor o nexo que falten para aplicar la regla.
- Pequeños eventos Motos. Una consulta sobre el trámite debe mostrar autorización previa del Centro de Atención (p. 19) y un canal operativo del clausulado (p. 22). La respuesta indica #888 desde celular para solicitar la asistencia antes de ejecutar el servicio.
- Gastos médicos por enfermedad durante el viaje. Solicitar que se identifique Nacional o Internacional y se reenvíe la pregunta cuando falte plan o haya conflicto. Con plan explícito, citar sólo su cláusula médica (p. 2). La cobertura general de Internacional especifica enfermedad no preexistente y el tope asegurado. La regla nacional menciona enfermedad durante el viaje y el tope asegurado.
- Ante un producto negado, filtro incompatible, tema vecino coordinado o evidencia incompleta, aclarar o abstenerse. El nombre de Viaje Nacional o Internacional debe estar vinculado al nombre del plan o seguro. La descripción de un congreso, torneo o destino no identifica la póliza. Una pregunta que coordina otra prestación exige separación aunque nombre un plan. Las respuestas acotadas se construyen de forma determinista a partir de pasajes registrados verificados, con confianza media para respaldo general y baja para abstención.

## Lectura por ID para deducible y remolque de Autos

- `AUTOS_VERIFIED_RETRIEVAL=local` es el modo predeterminado. Con
  `AUTOS_VERIFIED_RETRIEVAL=qdrant`, una consulta reconocida de deducible
  o remolque de Autos solicita por ID determinista sólo sus fragmentos
  aprobados del clausulado. Deducible usa `0071` (p. 16). Remolque exige
  `0154` y `0155` (pp. 36 y 37) y conserva ese orden en las citas.
- El selector existente confirma fuente, producto, tipo, ancla y
  correspondencia con el registro físico y el PDF local. La lectura usa
  consistencia `all` y aplica la abstención habitual ante un faltante,
  un punto duplicado, una identidad inconsistente o un error de lectura.
  El corpus local queda fuera de la recuperación para esas consultas
  cuando el modo es `qdrant`.
- Verificar ambos positivos y la omisión individual de cada fragmento
  desde el handler normal. Las tres omisiones deben producir confianza
  baja y cero citas y base documental. Cotejar los campos visibles con
  el modo local en los positivos. Mantener la ruta de las consultas
  ambiguas y los demás temas, y probar payload alterado, lectura fallida
  y preservación del modo predeterminado.

## Corrección C2

- Remolque. Mantener las dos cláusulas y presentar el consentimiento previo de SURA como condición. Si la consulta plantea contratación propia, indicar qué verificar sobre ese consentimiento y la fuerza mayor. La respuesta no atribuye una autorización a SURA ni al organizador ni determina la cobertura particular.
- Viajes. Admitir el nombre del plan unido al seguro también mediante una relación explícita, como «mi seguro de viajes corresponde al plan Internacional». Dos planes en conflicto o un adjetivo que sólo describe el evento requieren aclaración.
- Motos. Con el producto identificado, responder juntos el canal del Centro de Atención y la solicitud de autorización previa a la reparación, apoyados en pp. 19 y 22. Una prestación adicional, como conductor elegido, debe consultarse por separado. La pregunta de procedimiento sin producto identificado exige indicar el seguro.
- Repetir las 35 salidas de C1 y probar variantes de consentimiento de terceros, supuesto hipotético, plan vinculado, conflicto y procedimiento de Motos, incluyendo la combinación con otra prestación.

## Corrección C3

- Viajes. Una mención de plan bajo duda, negación, pregunta, hipótesis o alternativas no identifica la póliza. Revisar la declaración completa y las otras referencias explícitas antes de usar una p. 2. Una duda sobre los gastos que cubre un plan identificado mantiene la consulta dentro de alcance.
- Motos. Revisar la finalidad de cada solicitud, incluso si contiene «centro de atención» o «autorización». El trámite de pequeños eventos admite el contacto y la autorización previa para reparar o sustituir. Un paso cuyo objeto sea repatriación, conductor elegido u otra prestación requiere separación, también cuando se añade como finalidad del contacto o de la autorización.
- Repetir las salidas de C2 por callback y comprobar variantes de identificación afirmada y dudosa, y finalidades dentro y fuera del trámite de Motos. Conservar los pasajes físicos que ya respaldan los positivos.

## Corrección C4

- Viajes. Una confirmación afirmativa como «Te confirmo que mi seguro de viajes corresponde al plan Internacional» identifica el plan. «No lo he confirmado» se aplica a la identificación si la declaración inmediatamente anterior identificaba la póliza. Si esa frase sigue a una hipótesis sobre la enfermedad, la identidad afirmada se conserva. Una duda que nombra el plan sigue requiriendo aclaración.
- Motos. Cuando la consulta identifica la moto como referente, «repararla» o «sustituirla» corresponde al mismo procedimiento respaldado por pp. 19 y 22. Una finalidad ajena, incluso añadida a ese procedimiento, sigue requiriendo separación.

## Corrección C5

- Viajes. Ante «No lo he confirmado», pedir aclaración antes de recuperar, aunque un inciso acompañe el nombre del plan. Una referencia directa a un plan sin confirmar siempre aclara. Sólo se conserva la identidad afirmada ante un antecedente inmediatamente anterior que sea inequívocamente diagnóstico, como «Podría ser influenza». Una aclaración no lleva citas ni llama al completador.

## Corrección C6

- Viajes. Distinguir el referente de la falta de confirmación. Un marco explícito de diagnóstico, hipótesis clínica o síntomas permite interpretar la duda como clínica sin reconocer el nombre de la afección. Una hipótesis sin sujeto requiere una póliza previamente identificada y una señal lingüística clínica; los sustantivos genéricos y las menciones de póliza o cobertura mantienen la aclaración. La salida positiva sigue siendo la regla documental de p. 2, sin emitir un diagnóstico.

## Corrección C7

- Viajes. Una referencia a «el que contraté» o equivalente conserva su sentido de producto aunque esté coordinada con un diagnóstico. Si la cláusula de contratación expresa duda o contradice el plan, pedir aclaración en cualquier orden. Una afirmación concordante y una duda explícitamente clínica conservan la p. 2. Si «No lo he confirmado» puede referirse a la contratación, pedir aclaración. Coordinar síntomas o hipótesis clínicas conserva el alcance médico.

## Corrección C8

- Viajes. Una duda sobre una compra, elección o contratación sólo modifica la identidad del plan si apunta a una póliza, a un nombre de plan o a una referencia elíptica de contratación. Una compra ajena al seguro y una cláusula relativa que da otro nombre al diagnóstico conservan el plan afirmado. Cuando la relativa introduce un segundo referente indeterminado y la falta de confirmación no distingue a cuál se refiere, pedir aclaración.

## Corrección C9

- Viajes. Resolver el objeto omitido en «No recuerdo cuál compré» y en pronombres como «No sé si compré otro» con el antecedente inmediato. Si sólo está identificada la póliza o el antecedente es opaco, aclarar antes de recuperar. Una compra previa que nombra inequívocamente un objeto ajeno conserva el plan. Los objetos expresos de la propia duda siguen evaluándose directamente.

## P2 de Viajes sobre C9

- Un objeto ajeno identificable en el antecedente inmediato conserva el plan afirmado, también cuando se presenta como oferta, recomendación, muestra, propuesta o comparación. La regla del objeto es la misma para esos marcos y para una compra. «Me ofrecieron dos pasajes de tren» y «En el aeropuerto me recomendaron dos medicamentos» conservan Viaje Internacional y su cita física de p. 2. La respuesta se limita al respaldo de la póliza.
- Una circunstancia de modo, tiempo, lugar o canal por sí sola deja el referente indeterminado. «Compré casi sin mirar» requiere confirmar Nacional o Internacional antes de recuperar, citar o llamar al completador. Una circunstancia que acompaña a un objeto expreso conserva el referente del objeto.
- Repetir las 176 salidas de C9 por el callback local de Gradio. Añadir los tres literales del hallazgo y variantes de objeto expreso, circunstancia, referencia opaca y referencia de póliza sobre el mismo corpus de 3.770 fragmentos.

### Corrección consolidada C1

- Una expresión temporal con artículo, como «el fin de semana» o «la semana pasada», sigue siendo una circunstancia. Si le sigue un objeto ajeno expreso, ese objeto puede resolver la duda.
- Conservar el objeto expreso de la oración principal ante una subordinada que lo describe, como «un boleto que vi ayer». Una subordinada que sólo aporta otro referente tampoco resuelve la falta de objeto en la principal. Una referencia competidora a la póliza conserva la aclaración.
- Repetir las 195 salidas de la versión anterior e incorporar los dos P2 y controles de tiempo, canal, subordinación, coordinación y póliza.

### Referente de compra pendiente

- Si una compra principal adversativa retoma una relativa sin coma, usar el objeto de esa compra. Tratar «el fin de mes» como circunstancia temporal aunque preceda al canal de una oferta. Con el plan ya declarado, cuando estos antecedentes no identifiquen qué se compró, preguntar «¿La duda es sobre cuál seguro contrataste o sobre otra compra?» antes de recuperar, citar o completar. Un objeto ajeno inequívoco mantiene la cita física de p. 2. Una referencia expresa a la póliza mantiene la aclaración de identidad.
- Repetir las 209 salidas previas y verificar por el callback los dos pendientes y las variantes cercanas sin modificar sus oráculos.
- Si una oferta o compra menciona una póliza y una compra adversativa posterior presenta otro objeto, conservar la póliza como referente competidor de la duda elíptica. Antes de preguntar por el referente de una compra ambigua, evaluar el mensaje completo. Si el usuario explicita que duda sobre la póliza, pedir directamente que identifique Viaje Nacional o Viaje Internacional. En ambos casos, aclarar antes de recuperar, citar o completar.
- En «Me ofrecieron dos boletos sin póliza, pero después compré dos pasajes. No recuerdo cuál compré», «sin póliza» describe los boletos. Con Viaje Internacional afirmado, conservar el plan y la cita física de p. 2. Una mención contractual adicional conserva su valor. Si falta identificar el objeto de la compra, aplicar la aclaración correspondiente al antecedente. Una declaración o duda de haber viajado sin póliza o de carecer de ella impide afirmar la cobertura.
- «No tengo póliza adicional» y «No tengo otra póliza de viaje» delimitan la negación a una póliza suplementaria y conservan el plan afirmado y la cita de p. 2. Una continuación negativa puede compartir el verbo de posesión, repetirlo o retomar la declaración en el enunciado siguiente. Sólo conserva el plan si su objeto queda identificado como suplementario o ajeno, por ejemplo «la póliza que cubre otro viaje» o «la tarjeta de embarque». «No tengo ninguna póliza», «pero tampoco la del viaje», «pero tampoco la póliza que cubre este viaje» y una negación de referente contractual sin resolver requieren aclarar antes de recuperar, citar o completar. La regla se mantiene en cualquier orden de declaración del plan y de negación.
- Evaluar cada objeto de la negación coordinada. En «tampoco la tarjeta de embarque de este viaje», el complemento «de este viaje» describe la tarjeta y se conserva la p. 2 del plan afirmado. Una continuación como «Tampoco la que cubre este viaje» después de «No tengo otra póliza de viaje ni la tarjeta de embarque» retoma la negación y exige aclarar antes de recuperar, citar o completar.
- «Aunque viajo sin póliza» expresa falta de cobertura para el viaje y exige aclarar. En una oferta o compra, «sin póliza» puede describir el boleto o el viaje ofrecido como objeto. Afirmar que se tiene un documento ajeno, como en «pero sí tengo el pasaporte», conserva el antecedente de una negación posterior. Una afirmación inequívoca del seguro se evalúa como tal y una referencia ajena posterior no cambia el plan confirmado.

## Verificación

Repetir las 17 salidas del recibo comercial en 3.770 fragmentos mediante Gradio y añadir controles de negación, productos vecinos, selección incompatible y falta de pasaje. Verificar texto visible, citas tipadas y visibles, abstenciones, datos de personalización, fuente y contexto de completación. Conservar Salud Clásico como abstención y Cosecha p. 4 como control. Registrar la identidad y los offsets de los pasajes decisivos sin reingestar. Mantener el corpus y los cambios ajenos; sin proveedores ni descargas. Vigencia y generación real siguen fuera de alcance.
