# Seguimiento ante un hecho decisivo desconocido

Nivel 1. Candidato local de comportamiento de producto. La evaluación histórica
de calidad y grounding conserva su rúbrica, capturas y dictamen.

## Comportamiento

`generate_grounded_answer`, consumido por la app y por `answer-query`, conserva
la salida del completador y añade, si falta, una aclaración y una pregunta
concreta en `response.suggested_answer`. Los tipos, citas, prompt y número de
completados se conservan. La aclaración vincula la confirmación pendiente con
la cita de la exclusión.

La regla local reconoce consultas en español sobre la aplicación de un
remolque por avería a un caso concreto. Reconoce una solicitud previa al
movimiento del vehículo y la pregunta de si aplica la cobertura. La póliza
identificada al comienzo de la consulta debe aportar, entre los pasajes
citados, tanto el requisito de solicitud previa como una exclusión explícita
por competencia cronometrada. Si falta el dato de participación durante el
servicio o la consulta declara incertidumbre sobre él, se solicita ese hecho.
La regla no depende del nombre fijo de una póliza, un ID de caso o un ID de
pasaje. Los contextos ambiguos, la falta de coincidencia entre pólizas y
las variantes de la exclusión con salvedades quedan fuera.

Una formulación equivalente que ya pide el mismo hecho, incluso como
solicitud indirecta, se conserva si pregunta por la coincidencia del evento
con la prestación del servicio. Las peticiones indirectas pueden combinar
una fórmula de cortesía o modalidad con un verbo de consulta y una
proposición introducida por «si». Sólo se toma como seguimiento una
petición cuyo contenido completo encaja en una construcción de prestación
del remolque y coincidencia temporal con la competencia. La relación
temporal puede ir antes o después de la prestación, o formularse como
participación en el evento cuando se prestaría el servicio. Una referencia
como «ese evento» requiere que ya se haya identificado la competencia
cronometrada en la consulta o en la respuesta anterior a la pregunta.
Las hipótesis de cobertura y las consultas sobre la póliza, incluso si
mencionan una prestación posible en una subordinada, dejan pendiente el
hecho decisivo. Preguntar por el momento de la solicitud o por la ciudad del
evento también deja pendiente la prestación. Una afirmación del
usuario que ya fija el hecho relevante, afirmativa o negativa, evita
repreguntar. Una afirmación del modelo seguida de una pregunta incidental
deja pendiente el seguimiento. Las consultas sobre montos o términos
documentales y las cláusulas que quedan fuera de esta regla no reciben un
seguimiento determinista. La regla no infiere una decisión de cobertura
ni valida el resto de las afirmaciones del modelo.

El reconocimiento se limita a las construcciones y variantes de español
ejercitadas por las pruebas. Una paráfrasis libre o con cláusulas adicionales
puede quedar fuera y recibir la pregunta canónica, aun si un lector humano
identifica el mismo sentido.

## Validación y límite

La regresión congela la salida literal Q02 del intento cuyo recibo tiene
SHA-256 `7f0534bc0b8d510d4a4bf818ed215ea11e72462fa9560d1dd7ca4e8154e45fa6`.
La hoja de origen y el fixture conservan pregunta y pasajes A02 → A03.
La completación de origen tiene SHA-256
`7117fbc5f4897cdc68b707b2fab759c2bdb3b85bf66a6020c40dd0e2839df8d6`.
La prueba registra el retorno exacto del completador inerte y verifica por
separado la respuesta del resultado tipado y la cita preservada. Los casos de
borde cubren la presencia de una pregunta equivalente, un hecho ya dado,
una consulta por un término documental y la falta de exclusión trazable.

El adaptador G02 sellado requiere igualdad entre completación literal
recortada y respuesta tipada para marcar una captura `COMPLETE`. Si una
futura evaluación adopta esta transformación, necesitará un contrato explícito
para capturar y cotejar ambas capas. Este cambio de producto conserva el arnés,
las capturas, los criterios y el scoring previos. La evidencia usa sólo
completados inertes y no cambia el resultado formal de G02.
