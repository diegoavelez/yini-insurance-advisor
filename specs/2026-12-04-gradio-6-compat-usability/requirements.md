# Requisitos y criterios de aceptación

## R1 · Resolución e inicio local

Control con 5.50.0 y candidato con 6.33.0 exactos, Python compatible con
`>=3.11` del proyecto y la misma versión de Python en ambos entornos.
Registrar resolución de dependencias, artefactos verificados, `pip check` y
cambios transitivos. En 6, `gr.Blocks(title=APP_TITLE)` conserva la estructura
y `Blocks.launch(css=APP_CSS, ...)` aplica el CSS en el arranque real. La
guía recomienda usar los avisos de 5.50 antes de migrar. Inventariar los que
afecten al adaptador y resolver incompatibilidades. Verificar también
`main(launch=False)` y el camino de launch con el inicio normal instrumentado
para la prueba local. Revisar las propiedades usadas realmente, incluidas
componentes, evento, valores de actualización y configuración de cola
implícita. [Guía oficial](https://gradio.app/guides/gradio-6-migration-guide).

## R2 · Interacción y estado

El botón registrado ejecuta el callback real con pregunta y selección. Se
conservan el orden y significado de las 13 salidas, la actualización inicial
con carga y limpieza, la actualización final y el tratamiento de errores. El
selector recibe el valor del turno, se limpia durante la carga y la salida final
conserva el valor actual con `gr.skip()`. Un segundo envío sin selección recibe valor vacío.
C comprueba la secuencia mediante el transporte real y dos sesiones activas
con estado distinto. Después de una cita previa, un fallo controlado limpia
la evidencia y muestra un error final sin contaminar otra sesión. Los ejemplos
rellenan la caja sin ejecutar la consulta. Se puede llegar al botón y activarlo
con teclado. C comprueba que el árbol enlaza `Button.click` y carece de
`Textbox.submit`, y que insertar un salto de línea no emite un envío.

## R3 · Evidencia y límites

En cada caso conservar `GroundedAnswerResult`, citas `Citation` y base
`DocumentaryBasisItem` cuando apliquen. Comparar identidad y orden de fuente,
tipo, producto, ID de fragmento, página física, sección y cita, más estado,
confianza y limitaciones. La vista visible conserva su relación con las citas
tipadas e integra completa la vista previa de Salud Clásico p. 6. El contexto
recuperado y los mensajes al completador inerte se comparan íntegros, con sus
conteos. Hay casos deterministas con cero completaciones y aclaraciones antes
de recuperar. Una abstención nunca reutiliza evidencia del turno anterior.
[Contratos tipados](../../contracts/responses.py).

## R4 · Presentación accesible

**C, paridad técnica.** Registrar la jerarquía de respuesta y citas, nombre
y estado del acordeón, activación por teclado, presencia y estilo visible
de la indicación de scroll y mediciones de tabla por superficie. Verificar
scroll local y ausencia de overflow de página, primera columna visible y
tamaño de letra preservado. Verificar gutter estable cuando el navegador
admita la propiedad. Los criterios y medidas comparables están en C9.

**U, uso y accesibilidad.** Observar si el asesor encuentra las citas y
recorre la UI con clic, toque o teclado. Comprobar orden de foco en ambos
sentidos, salida de regiones, percepción de carga, aclaración y error y lectura
con ayuda técnica. A 320 px CSS y a 200 % de zoom en escritorio, exigir
acceso y legibilidad de controles, citas, tablas y textos esenciales.

## R5 · Tareas de asesor y decisión

Cada combinación de entorno y tarea en el gate humano debe permitir terminar
sin ayuda dentro del límite propuesto y con respuesta final correcta. La fuente
y su página se encuentran desde la interfaz, la aclaración se puede resolver
por reenvío y se distingue respaldo documental general de aplicabilidad y
vigencia actuales. Un participante que atribuya cobertura particular o vigencia
sin respaldo produce HOLD. Los criterios de accesibilidad también son
obligatorios.

## R6 · Custodia y regresión

Usar fixtures sintéticos para navegador y controles de layout. Para la paridad
de recuperación, usar copias de sólo lectura de artefactos locales previamente
autorizados, un completador inerte y bloqueos de efectos externos. Evidencia
sensible en custodia privada y reporte versionable agregado, sin rutas
absolutas, secretos, capturas crudas, nombres privados ni pasajes íntegros.
Cero llamadas a proveedores, ingesta o cambios en originales. Cualquier
insumo obligatorio faltante impide PASS.
