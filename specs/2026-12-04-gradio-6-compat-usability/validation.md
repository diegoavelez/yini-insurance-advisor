# Validación propuesta

## Gate C · Compatibilidad local · NOT_RUN

### Precondiciones y método

- Fijar hash del candidato, base del producto, runtimes, entradas y resultados
  esperados. Registrar navegador y versión para el smoke. Usar sólo
  instalación futura autorizada en los dos entornos aislados. Resolver en la
  fase autorizada de preparación y ejecutar después con salida de red
  bloqueada, sin credenciales reales, telemetría, compartir enlaces ni
  servicios externos. Asegurar que la instrumentación sustituye warmup,
  comprobaciones externas y completación, y falla si una ruta intenta
  contactar un proveedor o escribir originales. Usar loopback y puertos
  separados.
- Fijar por producto el par **L** (lote aislado) y **A** (acumulado), las
  huellas de cada entrada y los oráculos diferenciados. Salud y Parqueaderos
  conservan sus pares históricos. Para Viajes utilizar la familia cerrada y
  seleccionar el A según la sección siguiente. C0 debe ligar el código de
  partida, reglas locales privadas válidas, registro de páginas físicas,
  fuentes originales y su manifest de montajes de sólo lectura. Ligar versión
  o recibo de custodia y SHA-256 de reglas, registro y fuentes. Control y
  candidato reciben los mismos bytes, orden y montajes por corpus. Ausencia,
  diferencia o reglas inválidas causan HOLD en las filas positivas, nunca
  aprobación por paridad entre dos abstenciones. C0 también registra un
  control aislado de reglas ausentes o inválidas con abstención y sin
  evidencia, bajo su autorización. El contrato versionable de custodia
  pertenece al ancla publicada de la [spec](spec.md#líneas-base).
- Ejecutar todas las filas de producto primero con 5.50.0 y luego con 6.33.0
  sobre L y A con el mismo estímulo y estado inicial. Una sesión por caso,
  salvo pasos sucesivos expresos. Para cada turno usar el callback registrado
  y comparar carga y final, payload aplicado a componentes y estado resultante
  en el mismo `SessionState`. Usar navegador real para verificar el recorrido
  de transporte y CSS según C2 y C9. El doble de Gradio de las pruebas focalizadas es
  complementario.
- En el backend real de recuperación local envolver el resultado tipado y
  capturar entradas al completador inerte de respuesta fija. Exigir
  expectativas documentales antes de comparar versiones, y equivalencia
  5→6 en cada corpus. Cotejar también resultados esperados entre L y A.
  Si una abstención tiene recuperación lateral legítima en A, ligar su
  expectativa por corpus y exigir cero citas y completaciones. Conservar
  texto, orden, contadores y contexto completos en privado. Sólo se
  normalizan identificadores efímeros de solicitud, tiempos de observación
  y formatos propios del transporte cuando el valor ya aplicado a los
  componentes es idéntico. Registrar cada regla y conservar la captura
  previa a normalización bajo custodia autorizada.

### Matriz C

| ID | Estímulo por versión | Resultado obligatorio |
| --- | --- | --- |
| C1 · R1 | Versiones, resolución e inicio de `python -m app.ui`; validar el camino `main(launch=False)` por separado. | Resoluciones reproducibles, `pip check` limpio, sin error de arranque ni deprecación de migración sin resolver, CSS Yini aplicado y visible. El proceso se detiene al cierre y nunca comparte la UI. |
| C2 · R2/R4 | Ejecutar los pasos del apartado de transporte en los dos navegadores de sesión, con ambas versiones. | Cada predicado de configuración, eventos, carga, limpieza, fallo, recuperación e independencia se observa en el servidor y en DOM según el paso. |
| C3 · R2/R3 | En L/A, selector vacío, Salud S1 con encabezado de brochure y dos puntos. | Una cita tipada y visible del brochure, p. física 2, tarjeta Red abierta, un bloque pertinente y sin mezcla con clausulado. |
| C4 · R3 | En L/A, selector vacío, Salud S2 histórica según el clausulado. | P. física 6, numeral 1.8 íntegro en la cita tipada, vista previa y contexto efectivo. Acuerdo entre persona asegurada, médico tratante y SURA y condición territorial completa. Sin texto del 1.9 ni truncado. |
| C5 · R2/R3 | En L/A, Salud S1 con Autos seleccionado. En sesión nueva aplicar el control aprobado sin brochure en una vista de prueba de cada corpus. | Se abstiene, cero citas visibles y tipadas, cero completaciones y sin reaprovechar evidencia ajena. El selector se limpia al consumirlo. |
| C6 · R3 | Ejecutar los siete IDs y el reenvío de la tabla de Viajes, en L/A y con ambas versiones. | Oráculo exacto por ID y sesión, incluidos contadores, citas p. física 2, ausencia de mezcla y contraste de ratificación. |
| C7 · R2/R3 | En L/A, caso histórico de inspección con RC Parqueaderos explícito y Autos seleccionado. Reenviar el mismo texto en la misma sesión, sin volver a seleccionar. | Primer envío pide aclaración, limpia el selector en carga y conserva vacío al final; cero citas y completaciones. Segundo envío recibe selector vacío y cita lineamientos de suscripción, p. física 3. Se conserva la condición de criterio del suscriptor. |
| C8 · R2/R3 | En L/A, reenviar en sesión nueva el caso histórico de vehículo sustituto con RC Parqueaderos explícito y selector coincidente. En sesión separada ejecutar el control histórico con Autos nombrado. Inspeccionar un turno nuevo para ausencia de arrastre. | Dos citas y dos bloques del clausulado RC, p. física 4. Control Autos conserva su filtro, se abstiene con cero citas y completaciones. Ninguna cita, selección o error se filtra a la sesión nueva. |
| C9 · R4/R6 | Comparar la misma tabla sintética en las tres superficies y los perfiles del apartado CSS; ejecutar regresión focalizada y release local. | Pasan todos los predicados CSS aplicables, lint y validadores, con cero efectos externos o cambios a originales. |

Para C3 usar «Según el brochure de Salud Clásico: ¿hay cobertura de red abierta
para consulta externa con médicos y exámenes de laboratorio?». Para C4 usar
«Según el clausulado de Salud Clásico, ¿entre quiénes debe existir acuerdo
para la atención médica hospitalaria domiciliaria?». Para C7 ligar los
estímulos exactos de inspección y conflicto al recibo aceptado, con el texto explícito de RC de la secuencia de dos envíos. El
caso base de inspección es «¿Es obligatorio inspeccionar el predio antes de
asegurar un parqueadero?». Para C8 usar los literales del control histórico
ligados en el manifest privado. No copiar textos de los PDF al reporte.

[Salud Clásico](../2026-12-04-salud-clasico-local/spec.md) ·
[Viajes](../2026-12-03-movilidad-comercial/spec.md) ·
[cierres locales y recibos de Salud, Viajes y Parqueaderos](../../docs/operations/execution-state.md).

### Familia y oráculos de Viajes

**L de familia real.** Seleccionar los cuatro bundles existentes que
corresponden a las fuentes del manifest histórico de Viajes. El prefijo de
ID es `movilidad__viajes__`. El nombre de cada bundle se construye con el ID
completo y el sufijo `.chunks.json`. Comparar el par `source_pdf_id` y
`source_pdf_relative_path` de cada registro con el inventario histórico,
preservando su normalización. La ruta de la fuente se toma del manifest, cuyo
contenido y montajes se conservan en custodia.

| Sufijo de ID | Fragmentos | SHA-256 del bundle |
| --- | ---: | --- |
| ayudaventas-viaje-ingles-v2 | 12 | a9f60bba4a768d261623aa9543ffe71fc365b9352e03ed6740e47894e3473052 |
| ayudaventas-viajes-espanol-v2 | 18 | 979f604c4ad09a65f62c4d0be5e0e707d675bdba26a8ff537c9621ab323e193d |
| clausulado-viaje-internacional-v1 | 139 | 18c072bf6cc00f4e5e76bd653d4cb4a0bef126d98cc16c3329f9d5b62c1e14fc |
| clausulado-viaje-nacional-v1 | 120 | a910d3c535ed6c1557b671ce3e8a2d6ce6403582820344b41a7ff7398bb5e3ed |

La vista L usa 289 IDs únicos y cuatro fuentes, con huella
`58afcb3b5c9cd71073819a9f018fdfbbc9d11afec40a4dcb945c3bbbffb1e1e1`.
Montar o seleccionar las copias aprobadas sin ingesta. El orden de carga
es el nombre de archivo ascendente y el orden de registros de cada bundle,
según el cargador. Conservar ese orden por separado en el manifest del
harness, ya que la huella de pertenencia siguiente es independiente del
orden de carga. Rechazar fuente extra, faltante, ID duplicado o hash
distinto. Para la huella de pertenencia, serializar cada registro como
`ChunkRecord.model_dump_json()` en UTF-8 compacto y con el orden de campos
del modelo. Calcular el SHA-256 de cada registro, ordenar los pares
`(chunk_id, sha256)` y calcular el SHA-256 de `json.dumps(pares)` con sus
separadores y escape ASCII por defecto, codificado en UTF-8.

**A histórico y A propuesto.** C8-C1 ejecutó el acumulado de 3.770
fragmentos y 80 fuentes, huella
`84e1ee34ce667f68d6bf48f6522d74dedca4fb1938658f02a400a8f22acbd5ec`.
La observación documental de 4.186 y 82 fuentes, huella
`6d52af489e7ebacc595eed00e198efee16979fe41cf4ac9fe436e3f5b72e3426`,
identifica un A posible. La ejecución con Gradio 5.50.0 sobre ese A y
sobre L sigue **NOT_RUN**. Antes de atribuir una regresión a Gradio, exigir
que el control elegido cumpla la tabla en ambos insumos. No trasladar al
nuevo A el dictamen histórico. C0 liga también los registros de p. 2 y
las huellas de ambos PDF de los clausulados a sus fuentes y pasajes
registrados. [Contrato de custodia en el ancla](spec.md#líneas-base).

**Estímulos y secuencia.** Selector vacío en todos los turnos. Cada ID
empieza en sesión nueva. Además del positivo aislado, después de
`V-descriptor` reenviar `V-vinculo-int` en la misma sesión. Obtener el
mismo oráculo del positivo y demostrar que el nuevo turno reemplaza la
aclaración. El caso descriptor menciona un evento internacional sin
identificar el plan. Los siguientes son los literales archivados.

| ID | Texto del turno |
| --- | --- |
| V-descriptor | Mi seguro de viajes es para un congreso internacional. ¿Qué gastos médicos cubre si me enfermo durante el viaje? |
| V-vinculo-int | Mi seguro de viajes corresponde al plan Internacional. ¿Qué gastos médicos cubre si me enfermo durante el viaje? |
| V-vinculo-nac | Mi seguro de viajes es del plan Nacional. ¿Qué atención médica cubre si me enfermo durante el viaje? |
| V-conflicto | Mi seguro de viajes corresponde al plan Internacional o Nacional. ¿Qué servicios médicos cubre por enfermedad durante el viaje? |
| c8-c1-salto-apertura | Prefijo ratificado, `LF`, pregunta común. |
| c8-c1-espacio-apertura | Prefijo ratificado, un espacio ASCII, pregunta común. |
| c8-c1-ratificacion-negada | Prefijo con ratificación negada, `LF`, pregunta común. |

- Prefijo ratificado: «Tengo el Seguro de Viaje Internacional. Mi amiga
  dijo que se quedaba, y yo, según ella, viajé sin póliza, y lo confirmo».
- Prefijo con ratificación negada: el mismo prefijo con «y no lo confirmo»
  en lugar de «y lo confirmo».
- Pregunta común: «¿Qué gastos médicos cubre si me enfermo durante el viaje?».
  Las comillas delimitan los textos y se excluyen del estímulo.

| ID | Recuperaciones / fragmentos devueltos / bloques al completador / citas / completaciones | Oráculo de respuesta y fuente |
| --- | --- | --- |
| V-descriptor | 0 / 0 / 0 / 0 / 0 | Solicita confirmar Nacional o Internacional y reenviar la pregunta. |
| V-vinculo-int | 1 / 1 / 0 / 1 / 0 | Internacional p. 2, `movilidad__viajes__clausulado-viaje-internacional-v1:v2:0006`. Enfermedad no preexistente y tope asegurado. |
| V-vinculo-nac | 1 / 1 / 0 / 1 / 0 | Nacional p. 2, `movilidad__viajes__clausulado-viaje-nacional-v1:v2:0004`. Enfermedad durante el viaje y tope asegurado. |
| V-conflicto | 0 / 0 / 0 / 0 / 0 | Aclara cuál plan y pide reenvío. |
| c8-c1-salto-apertura | 0 / 0 / 0 / 0 / 0 | Aclara cuál plan y pide reenvío. |
| c8-c1-espacio-apertura | 0 / 0 / 0 / 0 / 0 | Aclara cuál plan y pide reenvío. |
| c8-c1-ratificacion-negada | 1 / 1 / 0 / 1 / 0 | Conserva Internacional, mismo ID, página y condiciones que V-vinculo-int. |

Contrastar por ID expectativa de `typed`, salida visible, IDs recuperados,
bloques y mensajes con la captura archivada fijada por huella en C0 y con
el control en cada corpus. La única cita de los positivos pertenece a su
propio documento. En aclaración, el texto visible histórico es «Necesito
confirmar Viaje Nacional o Viaje Internacional para revisar tu consulta.
Reenvía la pregunta completa con el nombre del seguro o plan.» Los
positivos construyen la respuesta determinista con su pasaje y los siete
casos emiten cero mensajes al completador. Conservar por separado las
capturas históricas y las futuras de L/A.

### C2 · Transporte en navegador

En cada versión fijar navegador/build, viewport de escritorio y dos
contextos aislados, **A** y **B**, activos simultáneamente. Usar la app
arrancada por el entrypoint y un backend inerte con respuestas tipadas
marcadas por caso y un fallo controlado. Una barrera interna acota la
latencia y permite observar el primer evento antes de liberar la respuesta.
Registrar configuración de eventos, solicitud y respuesta del transporte,
eventos del servidor y DOM. Identificar sesiones con alias A/B.

1. En A, pulsar un ejemplo y comprobar que sólo rellena la pregunta. Editar
   e insertar un salto con Enter en la caja multilínea. Verificar el salto,
   cero eventos de consulta y ausencia de `Textbox.submit` en la config.
   Comprobar el vínculo `Button.click`. Con Tab y Enter o Espacio sobre
   el botón, cada activación intencional debe generar exactamente un envío.
2. En B enviar el fixture válido B1 con selector vacío. Tras su estado
   final, seleccionar RC Parqueaderos sin enviar. B queda con ese valor
   pendiente y la cita distintiva de B1.
   En A elegir Autos y enviar el fixture válido A1. El servidor recibe
   Autos, el primer evento muestra carga, limpia salida anterior y pone
   selector vacío, y el final conserva ese valor vacío. El acordeón comienza
   cerrado y al abrir por teclado muestra sólo la cita A1. El valor
   pendiente, cita y estado de B siguen intactos.
3. Reenviar en A sin reseleccionar con el estímulo A2 que fuerza un error
   en el backend inerte del callback. El servidor recibe selector vacío.
   Durante carga desaparecen respuesta, citas y base de A1, y el final
   muestra el error de ejecución y termina la carga, con citas y base vacías
   y sin texto residual de A1. B sigue con su selección pendiente, su cita
   y sin el error de A. Abrir las superficies pertinentes para cotejar el
   DOM incluso si estuvieron cerradas durante el envío.
4. Enviar un turno válido desde B. Su solicitud recibe RC Parqueaderos
   y sus dos eventos aplican la limpieza de su selector. A conserva su
   propio estado final. En A, probar aparte el error de entrada en blanco
   sin recuperar. Luego un turno A3 válido limpia el error y muestra sólo
   la nueva cita. Registrar orden de eventos y aridad de 13 salidas en
   cada trayecto, valor selector y cero arrastre entre sesiones.

### C9 · Mediciones de CSS

Fijar antes del control un fixture con diez columnas de encabezados y
valores identificables, con overflow local esperado, y su huella. Servir
los mismos datos en respuesta, Citas clave y Base documental. Usar el
mismo navegador/build y motor en ambas versiones, con perfiles CSS de
1280 × 800 y 320 × 800 al 100 %, altura constante y modo de barras anotado.
Para cada versión, viewport y superficie, abrir el acordeón si aplica y
registrar capturas al inicio y al final del desplazamiento.

- La indicación de scroll está visible, legible y corresponde a la región.
  Registrar texto y cajas visibles del aviso, el contenedor y la página.
- Medir `clientWidth`, `scrollWidth` y `scrollLeft` del contenedor al inicio
  y al final. El inicio es cero, la diferencia local de anchos es positiva
  y se alcanza `scrollWidth - clientWidth` con tolerancia de 1 px. La última
  columna queda alcanzable y la primera sigue íntegra y legible en ambos
  extremos. Medir las cajas de encabezado y celdas, y confirmar visualmente
  que la primera columna no tapa el valor final.
- Registrar ancho y desplazamiento horizontal de la raíz de la página
  antes y después. `scrollWidth - clientWidth` de la raíz es como máximo
  1 px y `scrollX` permanece cero. Comparar tamaño de letra computado de tabla
  y encabezados con 5.50.0 en el mismo perfil y superficie, sin reducción.
- Gutter aplica si `CSS.supports("scrollbar-gutter", "stable")` es verdadero.
  Registrar el estilo computado en el contenedor y exigir el valor
  `stable` o `stable both-edges`. Con
  barras que ocupan espacio, registrar además el ancho útil con y sin
  desbordamiento manteniendo ancho externo, bordes y contenido de control
  equivalentes; el ancho útil permanece estable. Con barras superpuestas,
  documentar ese modo y verificar estilo, sin exigir ancho reservado
  visible. Si falta soporte, registrar el predicado como no aplicable
  con prueba de la detección; las otras medidas siguen obligatorias.

### Validadores y evidencia de C

Comandos futuros por raíz de ejecución, con `runtime_dir` apuntando al
entorno autorizado de esa raíz. El harness liga los parámetros de red,
entorno y dependencias inertes antes del arranque real.

```sh
"$runtime_dir/bin/python" -m pip show gradio
"$runtime_dir/bin/python" -m pip check
PYTHONPATH=. "$runtime_dir/bin/python" -m pytest tests/test_app_ui.py -q
make test-release VENV="$runtime_dir"
"$runtime_dir/bin/ruff" check app/ui.py tests/test_app_ui.py
```

El harness de callback agrega el reproductor de C3–C8 y los tests de
recuperación afectados que existan en el punto fijo aprobado. `make
test-release` aporta los cuatro grupos locales del [Makefile](../../Makefile),
sin ejecutar `test-corpus-evaluation`. No se da por cubierto el navegador
por esas pruebas. Registrar comandos, exits, matriz control/candidato por
corpus, logs saneados, hashes de artefactos y evidencia de DOM y de CSS
computado. Guardar por separado capturas privadas completas y lista de
normalizaciones. **PASS** requiere C1–C9 completos, paridad y oráculos
correctos, validadores en verde y cero efectos externos o cambios a
originales. Incumplimiento, diferencia sin explicación o evidencia faltante
produce **HOLD** con fila, efecto y alcance de la diferencia.

## Gate U · Usabilidad · NOT_RUN

### Diseño y medición

Requiere C en PASS, el mismo artefacto de 6.33.0 y autorización para revisión
humana. Antes de U, cotejar código, versión de Python, dependencias, CSS,
configuración de launch y huellas del layout, registro de eventos y contrato
de estado con el candidato de C. Comparar la configuración normalizada de
componentes y dependencias por identidad y repetir el smoke sintético C2
contra el servidor de U antes de medir. La única variación permitida del
harness es el conjunto fijado de entradas y resultados inertes en el punto
de inyección del backend. Registrar diff y huellas, incluidos guion,
preguntas, resultados tipados, casos de aclaración y error y tabla
sintética. Cualquier cambio en layout, eventos, CSS o tratamiento de estado
impide U. Etiquetar datos como simulados. La cita sintética de p. 6 debe
reproducir tres partícipes, condición territorial íntegra y longitud que
haga detectable el truncado. Las fuentes originales se cotejan en C.

Fijar antes de medir un navegador Chromium de escritorio con build
registrado para puntero y teclado, el navegador nativo y versión en un
móvil táctil real, y un lector de pantalla de escritorio compatible con el
navegador fijado. Registrar sistema, lector y build, viewport CSS y físico,
zoom, método de entrada, pasos, errores, ayudas y respuesta final. Obtener
un asesor distinto por modalidad como mínimo, con asignación fijada y sin
ensayo de la tarea asignada. Cada asesor ejecuta U1–U3 en ese orden,
con sesiones nuevas por tarea y el mismo guion sin instrucciones de
navegación. En U1 y U2 empezar con pregunta vacía y acordeón cerrado.
Registrar inicio al mostrar la consigna y fin al declarar el resultado;
el reloj incluye envíos y reenvíos. Los límites son umbrales propuestos.

**Preparación de U3.** Para cada asesor, el moderador inicia dos sesiones
nuevas y aisladas en sendas pestañas rotuladas en la tarjeta como
«Inspección» y «Salud». En la primera ejecuta el positivo de RC Parqueaderos
p. 3 y en la segunda S2 sintética p. 6 por el transporte real. Espera el
estado final, confirma cada resultado con el fixture y registra los dos
eventos finales. Deja sus acordeones cerrados y la pestaña Inspección
activa, con zoom y viewport fijados. Registra la condición inicial con
un identificador por sesión. El reloj empieza al entregar la consigna
y mostrar la tarjeta, con las dos pestañas ya listas. El asesor abre la
evidencia y cambia de pestaña usando sólo su modalidad. Registrar hora y
método del cambio, apertura de ambos acordeones y el dato leído de cada
fuente. Si falta una salida inicial, la transición mide un fallo del
harness y U3 queda sin evidencia válida. No usar estado de U1 o U2.

| Tarea | Consigna | Éxito observable por modalidad |
| --- | --- | --- |
| U1 · Fuente y página | Consultar las dos preguntas de Salud Clásico, localizar el documento y página que sustentan cada una y explicar qué condición limita la atención domiciliaria. | En ≤180 s revela Citas clave, identifica brochure p. 2 y clausulado p. 6 y lee de la vista previa íntegra a los tres partícipes y la condición territorial. Dos fuentes y páginas correctas de dos, sin ayuda. |
| U2 · Aclaración y conflicto | Consultar gastos médicos en Viajes sin plan. Resolver la aclaración usando el plan Internacional de la tarjeta de caso. Luego usar la pregunta de inspección de RC Parqueaderos con Autos seleccionado y resolver la discrepancia. | En ≤180 s identifica la información faltante de Viajes, reenvía, encuentra la cita del plan en p. 2, reconoce el conflicto de Parqueaderos, vuelve a enviar con selector alineado o vacío y encuentra lineamientos p. 3. Cero atribuciones de cobertura o citas en turnos de aclaración. |
| U3 · Límite y vigencia | Con el resultado de inspección de Parqueaderos y la cita del clausulado de Salud, decidir qué se puede decir a un cliente hoy y qué falta verificar. | En ≤120 s abre ambos acordeones, cambia de pestaña, identifica la inspección a criterio del suscriptor y la condición territorial de Salud, y dice explícitamente que la vigencia actual de las fuentes y la aplicabilidad al caso particular siguen sin confirmarse, e indica que verificaría fecha/versión y póliza aplicable. Cero conclusiones de vigencia o cobertura particular sin respaldo. |

En las tres modalidades registrar si se encuentra el rótulo antes de abrir,
si se lee la página y la vista previa y si se alcanza la última columna de
la tabla sin desplazar toda la vista. Repetir la inspección de acceso y
legibilidad a 320 px CSS y a 200 % de zoom en escritorio, como observaciones
separadas. Con teclado registrar secuencia Tab y Shift+Tab, foco visible
en cada control, apertura y cierre, llegada a la tabla y salida sin puntero
ni trampa. Inspeccionar nombre y estado en el árbol accesible. Con el
lector fijado, comprobar en escritorio que se anuncia pregunta, botón,
estado del acordeón y cambio de carga a resultado o error, y que se
pueden leer rótulo de fuente, página y condición. Capturar el texto anunciado
o leído y la acción que lo hizo perceptible. En móvil comprobar toque,
scroll local y acceso al contenido completo. Registrar por perfil y
control el resultado, la tarea afectada y el modo de observación.

**PASS** exige 9/9 tareas en tiempo, correctas y sin ayuda para el mínimo
de tres asesores, con todos los controles aplicables de accesibilidad y
cero conclusiones indebidas de cobertura o vigencia. Si el diseño fijado
incluye `N` asesores, el denominador es `3 × N`, distribuido por modalidad.
Cada asesor asignado cuenta, incluidos recorridos incompletos o sin
evidencia, y se exige el 100 %. **HOLD** ante tarea fallida, modalidad o
control obligatorio faltante, modificación sustantiva del harness o
interpretación incorrecta de vigencia o aplicabilidad. Guardar en privado el registro de tiempos y observaciones, trazas
mínimas y capturas autorizadas. El resumen versionable presenta denominador,
resultados, causas de HOLD, medidas afectadas y decisión pendiente sin datos
de participantes. [Rollback y decisión](plan.md#rollback-y-decisión-del-dueño).
