# Recuperación local para RC Talleres, Hoteles y Veterinarios

La consulta identifica el producto por una referencia explícita o, para
suscripción de practicantes, por la combinación de actividad, disciplina e
intención de aseguramiento. Una mención a parqueaderos como actividad de un
hotel conserva el alcance del seguro de Hoteles. Una referencia explícita a
una proforma debe resolver un único clausulado compatible con el producto,
el tipo y los filtros. Las referencias desconocidas o contradictorias se
abstienen. Los casos especializados de Renta Diaria y Parqueaderos conservan
sus controles históricos.

Las consultas locales reconocidas distinguen lineamientos de suscripción de
clausulados y recuperan evidencia de un único documento compatible. Un
producto o un código aislado no amplía el alcance a preguntas ajenas al seguro.
Las citas de pasajes verificados siguen usando la página física y el
registro existente. Los textos, corpus y registro se conservan.

La validación usa el callback registrado de Gradio con completer y
recuperación remota inertes. Cada literal del recibo de ingesta debe
encontrar su respaldo en ambos corpus, con página física 3, 3, 5, 4, 4
o 4 según el caso y la proforma cuando corresponda. Cada bloque del payload
y cada cita deben pertenecer al documento esperado. Se comprueba también
el control de Parqueaderos, variantes y negativos, y las rutas históricas
afectadas. La vigencia documental permanece sin confirmar.


## Corrección posterior a la revisión FULL

La proforma vincula un clausulado. Cualquier producto o tipo documental
explícito incompatible detiene la recuperación de evidencia utilizable.
Los filtros de producto y tipo se normalizan antes de esa comparación.
Para Hoteles, preguntar por una espera mínima de un servicio del hotel
queda fuera del alcance de seguros.

En las rutas de estos tres productos, la evidencia de respuesta debe
corresponder al amparo o requisito consultado. Los pasajes registrados se
proyectan con el texto, la sección y la página comprobados de la fuente.
Los pasajes duplicados se muestran una sola vez. Un único pasaje
verificado puede respaldar un borrador de confianza media. Cuando no
existe respaldo registrado para el amparo pedido, la ruta se abstiene.
Se conserva el contexto de las cláusulas que completan un pasaje.
Los controles de Renta y Parqueaderos siguen usando su evidencia aceptada.


## Seguimiento de variantes

Los nombres de producto vinculados a una proforma incluyen su forma canónica
y sus variantes en singular o plural. Pedir una guía de una proforma se
trata como petición explícita de guía. Los requisitos de operación para
asegurar un hotel pertenecen a suscripción. La espera de huéspedes para
usar un servicio sigue fuera del alcance de seguros.

La proyección de pasajes se basa en las preguntas efectivas del turno.
El contexto puede aportar una condición a una pregunta sobre ese amparo.
Las preguntas coordinadas deben poder sustentarse dentro del mismo amparo.
Una mención introductoria a parqueaderos no autoriza responder con su
apartado cuando se pregunta por otro amparo.


## Respaldo de todos los amparos solicitados

Las condiciones de un mismo alquiler se pueden responder juntas cuando
los pasajes respaldan los aspectos pedidos. La mención de un vehículo
sustituto dentro de una pregunta sobre remolque no identifica al alquiler
como el amparo solicitado. Cuando el verbo de cobertura rige dos objetos,
el respaldo de uno solo no habilita citas ni completación. Un segundo
amparo explícitamente pedido después de la condición también requiere
respaldo. Una pregunta sobre en qué condiciones se permite alquilar
conserva el foco en el alquiler. La abstención
se aplica antes de construir el prompt y las citas de respuesta.


En Hoteles, una afirmación con predicado propio dentro de la condición
puede aportar antecedentes, como el vencimiento o la vigencia de otro
amparo. Una pregunta explícita sobre ese amparo o su estado requiere su
propio respaldo. Una coordinación que sólo enuncia el amparo también
se trata como petición, aunque su nombre lleve una descripción con
verbo conjugado. Un modificador relativo o temporal no aporta un
predicado principal al objeto coordinado. Si el predicado principal
ya afirma un hecho, un modificador subordinado puede precisar ese
antecedente.
