# Tareas y dependencias de G03

Estas tareas son propuestas para despachos futuros. El dueño fija identidad, autoridad, evidencia y condiciones de parada de cada despacho.

| Tarea | Requisitos | Depende de | Entregable y condición de salida |
|---|---|---|---|
| T01 · Revisión documental | R01–R06 | Candidato fijado por huellas | Revisión independiente y disposición del dueño sobre alcance, umbrales y modo de generación. |
| T02 · Custodia y sellado | R01, R02, R03, R05, R06 | T01 y autoridad documental nueva | Controles de calibración y clave fijados antes de exponer la reserva al evaluador. Inventario, novedad por persona distinta del evaluador, 30 entradas, oráculo, factibilidad REC5 y orden sellados. |
| T03 · Calibrar evaluador y calificar adaptador | R02, R03, R04, R05, R06 | T02 y autoridad propia para preflight | Evaluador calibrado sin acceso a reserva. Adaptador autorizado y probado con Gradio real, `APP_CSS` y `APP_JS` del checkout y material de calibración en arranque, envío, recuperación, completado y guardas. Capturas del estado público visible en navegador durante carga, finalización y error controlado. Falta de preflight conforme bloquea T04 antes de abrir entradas. |
| T04 · Observar offline | R03, R04, R05, R06 | T03 conforme y autoridad de ejecución | Operador abre entradas y orden; registra 30 filas, tres pares, trazas con dependencia por componente y bloqueos. Congela capturas antes del acceso del evaluador. |
| T05 · Puntuar y devolver | R02, R03, R06 | Capturas de T04 fijadas y autoridad de revisión | Evaluador calibrado recibe evidencia exacta y oráculo sin agregados. Entrega dictamen V01–V06 y causas con observaciones a ambos lados del límite atribuido. |
| T06 · Diagnosticar recuperación Qdrant | R03, R05, R06 | Informe T05 y autorización expresa separada | Selección mecánica ciega, autorización por destino, 30 IDs con estados y reglas de comparación V05. Entrega diagnóstico descriptivo y estado de integridad. |
| T07 · Disposición | R05, R06 | T05 y T06 si se seleccionó | Decisión del dueño sobre evidencia y siguiente acción, con autoridad propia para cualquier sucesor. |

Cada requisito cuenta con sus comprobaciones en [validación](validation.md). Cada parada conserva artefactos autorizados, causa, filas pendientes, punto de partida y decisión necesaria. Un hallazgo de privacidad detiene la ventana y limita el recibo a metadatos saneados. Un defecto de producto o una fuente faltante se devuelve como evidencia para disposición del dueño.
