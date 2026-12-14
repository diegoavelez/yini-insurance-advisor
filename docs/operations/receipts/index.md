# Yini Receipt Index

## Scope

This is the prospective append-only index for sanitized durable Yini receipts.
It is not current semantic state, live Git state, an evidence ledger, or action
authority. `docs/operations/receipt-policy.md` owns the local projection and the
installed universal receipt policy owns classification.

Each future authorized entry must contain a stable receipt identifier, date,
work unit, terminal class, evidence ceiling, repository-relative receipt
pointer, and retention/access policy pointer or `UNAVAILABLE`. Entries never
embed raw sensitive evidence.

## Entries

- receipt_id: `YINI-GOVERNANCE-STABILIZATION-PUBLICATION-2026-08-28`
  date: `2026-08-28`
  work unit: `YINI-GOVERNANCE-STABILIZATION`
  terminal class: `external-publication`
  evidence ceiling: transport observed plus local postflight only
  receipt pointer: `docs/operations/receipts/2026-08-28-yini-governance-publication.md`
  retention/access: `UNAVAILABLE`

- receipt_id: `YINI-RENTA-PROFORMA-02-2026-11-27`
  date: `2026-11-27`
  work unit: `YINI-RENTA-RECEIPT-CLOSE`
  terminal class: `ordinary`
  evidence ceiling: integración local de recuperación y citas mediante el manejador de Gradio con completador inerte
  receipt pointer: [Recibo de Renta Diaria por proforma](local-evidence.md#referencia-4a89831cb0ea6229)
  retention/access: `UNAVAILABLE`

- receipt_id: `YINI-MASCOTAS-LOCAL-CLOSE-2026-11-30`
  date: `2026-11-30`
  work unit: `YINI-MASCOTAS-LOCAL-CLOSE`
  terminal class: `ordinary`
  evidence ceiling: integración local del manejador, citas visibles y rechazo de alcance previo a recuperación; vigencia actual no confirmada
  receipt pointer: [Ingesta](local-evidence.md#referencia-9eeda9539bb78692), [recuperación](local-evidence.md#referencia-462645a0dc4de478), [cierre P2/C1](local-evidence.md#referencia-f960169740dee05d)
  retention/access: `UNAVAILABLE`

- receipt_id: `YINI-LOCAL-CORPUS-REGRESSION-CLOSE-2026-11-30`
  date: `2026-11-30`
  work unit: `YINI-LOCAL-CORPUS-REGRESSION-09`
  terminal class: `ordinary`
  evidence ceiling: evidencia local determinista e integración local del manejador; primera corrida INCOMPLETO preservada y revalidación local de Renta PASS
  receipt pointer: [Regresión acumulativa](local-evidence.md#referencia-31ac1bcbb853e65f), [revalidación de Renta](local-evidence.md#referencia-e3cd15673b080127)
  retention/access: `UNAVAILABLE`

- receipt_id: `YINI-RC-PARQUEADEROS-LOCAL-CLOSE-2026-11-30`
  date: `2026-11-30`
  work unit: `YINI-RC-PARQUEADEROS-LOCAL-CLOSE`
  terminal class: `ordinary`
  evidence ceiling: evidencia local de citas, selección de producto y contexto por envío; revisión independiente PASS del delta residual; P3 de paráfrasis diferido sin ejecución y vigencia actual no confirmada
  receipt pointer: [Ingesta](local-evidence.md#referencia-13b44d1f68ca6da8), [alcance y citas](local-evidence.md#referencia-acfe301c328a8356), [selección de evidencia](local-evidence.md#referencia-89b6b9083ef7c8fc), [contexto y selector](local-evidence.md#referencia-9b74ba0e1382eb89), [selector de producto](local-evidence.md#referencia-e5167984bbc4bf13), [descarte de Autos](local-evidence.md#referencia-0a5ee4fe26efd22f), [cierre residual](local-evidence.md#referencia-8e49a7bd7d61e264)
  retention/access: `UNAVAILABLE`

Historical receipts are intentionally not backfilled.

- receipt_id: `YINI-RC-THV-AMPARO-CONTEXTO-2026-12-01`
  date: `2026-12-01`
  work unit: `YINI-RC-THV-AMPARO-CONTEXTO`
  terminal class: `ordinary`
  evidence ceiling: integración local de selección, citas y prompt inerte; 12 salidas, 16 citas y 16 bloques; vigencia de seis PDF no confirmada, P3 de Q6 diferido
  receipt pointer: [Cierre local](local-evidence.md#referencia-69a3a917f8e27492), [ingesta histórica](local-evidence.md#referencia-27cf7d03d3ede433), [recuperación](local-evidence.md#referencia-ef012182c1fb86ca), [dictamen independiente](local-evidence.md#referencia-b97a73a3b5dc4ce5)
  retention/access: `UNAVAILABLE`
  next owner decision: [seleccionar el próximo lote](../execution-state.md)

- receipt_id: `YINI-PUBLICATION-ED22E299-2026-12-01`
  date: `2026-12-01`
  work unit: `YINI-PUBLICATION-35`
  terminal class: `external-publication`
  evidence ceiling: publicación Git exacta y readback remoto puntual de `refs/heads/main`; aceptación del dueño; sin evidencia de pruebas, proveedores o despliegue
  receipt pointer: [Receipt Capsule v1 y Full saneado](2026-12-01-yini-publication-ed22e299.md)
  retention/access: `UNAVAILABLE`

- receipt_id: `YINI-AGRO-FORESTAL-C5-CLOSE-2026-12-02`
  date: `2026-12-02`
  work unit: `YINI-AGRO-FORESTAL-RETRIEVAL-C5`
  terminal class: `ordinary`
  evidence ceiling: integración local con completador inerte; tres consultas, citas en páginas físicas 4/5/4, abstenciones conservadas; vigencia de dos fuentes no confirmada
  receipt pointer: [Cierre saneado C5](2026-12-02-yini-agro-forestal-c5-close.md)
  retention/access: `UNAVAILABLE`

<a id="yini-agro-planta-close-2026-12-03"></a>
- receipt_id: `YINI-AGRO-PLANTA-CLOSE-2026-12-03`
  date: `2026-12-03`
  work unit: `YINI-AGRO-PLANTA-RETRIEVAL-C1`
  terminal class: `ordinary`
  evidence ceiling: integración local en dos corpus con respuesta determinista Q2 y completador inerte; seis casos PASS, P2 cerrado; vigencia de ambos PDF no confirmada
  receipt pointer: recibo bajo custodia local, SHA-256 `6c78548f40bc83d1f9e2901920a1a5c184bfd9333f27f12af6e5e2400e9040ec`
  retention/access: `UNAVAILABLE`

- receipt_id: `YINI-AGRO-COSECHA-CLOSE-2026-12-03`
  date: `2026-12-03`
  work unit: `YINI-AGRO-COSECHA-CLARIFICATION-C1`
  terminal class: `ordinary`
  evidence ceiling: integración local con completador inerte; siete salidas, lote de 48 fragmentos y acumulado de 3.770; vigencia del PDF no confirmada
  receipt pointer: recibo bajo custodia local, SHA-256 `41794b3f390a5b31fd88c4cf2ff8dcbb5d37a4c237d70e0a67411e265273d273`
  retention/access: `UNAVAILABLE`

<a id="yini-movilidad-viajes-c8-c1-close-2026-12-04"></a>
- receipt_id: `YINI-MOVILIDAD-C9-VIAJES-NEGACION-C8-C1-2026-12-04`
  date: `2026-12-04`
  work unit: `YINI-MOVILIDAD-C9-VIAJES-NEGACION-C8-C1`
  terminal class: `ordinary`
  evidence ceiling: callback local; 395 salidas preservadas, 12 variantes finales; 807 pruebas afectadas aprobadas y una evaluación de corpus deseleccionada; revisión independiente terminal V2 NARROW_DELTA PASS sin P0–P3 en el delta
  receipt pointer: recibo bajo custodia local, SHA-256 `fb2f626d89331e05b3de5343bb917f920f4422e1cc85abdf2c18cae4a2926dfe`
  retention/access: `UNAVAILABLE`

<a id="yini-salud-clasico-c2-close-2026-12-04"></a>
- receipt_id: `YINI-SALUD-CLASICO-C2-CLOSE-2026-12-04`
  date: `2026-12-04`
  work unit: `YINI-SALUD-CLASICO-C2`
  terminal class: `ordinary`
  evidence ceiling: integración local del callback con completador inerte; brochure red abierta p. física 2 y clausulado condición territorial íntegra p. 6 en ambos corpus; vigencia de ambos PDF no confirmada; dictamen independiente terminal C2 NARROW_DELTA_PASS
  receipt pointer: recibo bajo custodia local, SHA-256 `3afe56cd20174cb546eb08a3d8d7b1b88e61a92139f00ea250b6329aa7396f57`
  retention/access: `UNAVAILABLE`

<a id="yini-gradio-umac-close-2026-12-06"></a>
- receipt_id: `YINI-GRADIO-U-MAC-CLOSE-2026-12-06`
  date: `2026-12-06`
  work unit: `YINI-GRADIO-6-U-MAC`
  terminal class: `ordinary`
  evidence ceiling: evaluación local U-Mac independiente aceptada del candidato aislado Gradio 6.33.0; tres P2 cerrados sin hallazgos abiertos; nueve recorridos funcionales reutilizados; contraste mínimo 11,84:1, zoom 200 %, foco en reversa 32/32 con mínimo 9,07:1; U humana, móvil físico y lector real NOT_RUN
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#umac-pass-accepted-2026-12-06)
  private evidence references: dictamen `sha256:14eaadec9acf36103da69eb731ddbc93578ab0c6dee616909b7a9234295708ab`; delta `sha256:d9f52876d3d62ae309ea930c88427df0dc8c6879bdc1e703e157aedca77c0004`; reversa `sha256:acf4b37fed45035dea84d309086cbd039116135ec6fc942da92c9035c1fa8667`
  retention/access: `UNAVAILABLE`

<a id="yini-salud-clasico-s2-2026-12-09"></a>
- receipt_id: `YINI-SALUD-CLASICO-S2-CLOSE-2026-12-09`
  date: `2026-12-09`
  work unit: `YINI-SALUD-CLASICO-S2-REPLAY`
  terminal class: `ordinary`
  evidence ceiling: cierre histórico del replay local con respuesta archivada; texto visible conserva persona asegurada, acuerdo médico tratante/SURA y condición territorial; cita íntegra del numeral 1.8, p. física 6, inalterada; sin nueva llamada a Groq. Separado de la integración posterior por ID.
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#salud-clasico-s2-accepted-2026-12-09)
  correction receipt reference: [SHA-256 `208553f5150fb95f26d1fe3c6bf6c96af1dce1385f02891d43b83976ecebfd7b`](../execution-state.md#salud-clasico-s2-correction-2026-12-09)
  independent review reference: [SHA-256 `16feaa9d668555c70426a3ba449408768d39d390477d23ae140c88095f7dea60`](../execution-state.md#salud-clasico-s2-review-2026-12-09)
  retention/access: `UNAVAILABLE`

<a id="yini-salud-clasico-s2-id-close-2026-12-09"></a>
- receipt_id: `YINI-SALUD-CLASICO-S2-ID-CLOSE-2026-12-09`
  date: `2026-12-09`
  work unit: `YINI-SALUD-CLASICO-S2-HANDLER-ID-IMPL-20261209`
  terminal class: `ordinary`
  evidence ceiling: integración del handler habitual con una lectura Qdrant real por ID y respuesta determinista; cita íntegra §1.8, p. física 6; seis abstenciones sin cita, base, completación o sustitución local; 703 pruebas afectadas y Ruff; sin Groq, reingesta, navegador, despliegue o confirmación de vigencia documental
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#salud-clasico-s2-integrated-2026-12-09)
  integration receipt reference: [SHA-256 `82262cd9a3e42366a2bad305296a131a0dc02de07f53967a71a45579f37c6d85`](../execution-state.md#salud-clasico-s2-integrated-receipt-2026-12-09)
  independent review reference: [PASS, SHA-256 `962a9c97c3ff839d04117c66b74a85186e7c0b071451aed9918d679d8d78eafc`](../execution-state.md#salud-clasico-s2-integrated-review-2026-12-09)
  retention/access: `UNAVAILABLE`

<a id="yini-autos-qdrant-ids-close-2026-12-09"></a>
- receipt_id: `YINI-AUTOS-QDRANT-IDS-CLOSE-2026-12-09`
  date: `2026-12-09`
  work unit: `YINI-AUTOS-QDRANT-IDS`
  terminal class: `ordinary`
  evidence ceiling: integración local del handler para lecturas Qdrant por ID en deducible y remolque; citas físicas 16 y 36–37; 661 pruebas afectadas y Ruff; corrección P2 revisada independientemente con NARROW_DELTA_PASS; sin Groq, reingesta, navegador ni despliegue; vigencia actual no confirmada
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#autos-qdrant-ids-close-2026-12-09)
  integration receipt reference: [SHA-256 `2fa7161dc487e81ca06409daeaf51d5825000fade0e570b670948a80b4af1a27`](../execution-state.md#autos-qdrant-ids-close-2026-12-09)
  correction receipt reference: [SHA-256 `7f70d6281b69fde70372e1f46de627249177658468673b28a30a065020280250`](../execution-state.md#autos-qdrant-ids-close-2026-12-09)
  independent review reference: [SHA-256 `5ac1ac8422cffed8dc5a8bceafcf1bb3c866778744fdcf60955beee93d68c646`](../execution-state.md#autos-qdrant-ids-review-2026-12-09)
  next owner decision: [seleccionar el próximo trabajo](../execution-state.md#salud-clasico-s1-integrated-2026-12-09)
  retention/access: `UNAVAILABLE`

<a id="yini-salud-clasico-s1-close-2026-12-09"></a>
- receipt_id: `YINI-SALUD-CLASICO-S1-CLOSE-2026-12-09`
  date: `2026-12-09`
  work unit: `YINI-SALUD-CLASICO-S1-HANDLER-ID-IMPL-C1-20261209`
  terminal class: `ordinary`
  evidence ceiling: integración del handler habitual con una lectura real Qdrant por ID y completador inerte; cita tipada y visible del brochure, p. física 2; cinco controles en memoria se abstuvieron sin cita, base ni fallback local; 703 pruebas afectadas y Ruff; sin proveedor, reingesta, navegador, despliegue o confirmación de vigencia documental
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#salud-clasico-s1-integrated-2026-12-09)
  integration receipt reference: [SHA-256 `f6b9953bcd513e7692eb4805c8303a4799b74386322f873c8c652348676539d8`](../execution-state.md#salud-clasico-s1-integrated-2026-12-09)
  independent review reference: [PASS, SHA-256 `76eb5c4ada5bd8f1df3a8997ff099edc02bd8bb5f431f472d4c47da449889221`](../execution-state.md#salud-clasico-s1-integrated-review-2026-12-09)
  retention/access: `UNAVAILABLE`

<a id="yini-offline-advisor-c3-close-2026-12-10"></a>
- receipt_id: `YINI-OFFLINE-ADVISOR-C3-CLOSE-2026-12-10`
  date: `2026-12-10`
  work unit: `YINI-OFFLINE-ADVISOR-C3-MATERIALIZATION`
  terminal class: `ordinary`
  evidence ceiling: PASS independiente aceptado del candidato offline C3 (seis turnos, seis variantes, 42 controles, 347 pruebas y Ruff), separado del postflight en principal que verificó por hash y modo cinco postimágenes, preservación de 166 filas ajenas, aplicación inversa y diff-check; sin repetir runtime o pruebas del candidato sobre el árbol aplicado; sin proveedor, reingesta, staging, commit o publicación; evaluación humana y despliegue no acreditados
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#offline-advisor-c3-close-2026-12-10)
  materialization receipt reference: [SHA-256 `3ce8f396dc602c2c7a1d35736a22d81a11722c00403b7c930fc3306636565fc0`](../execution-state.md#offline-advisor-c3-materialization-2026-12-10)
  independent candidate review reference: [`NARROW_DELTA_PASS`, SHA-256 `5b48c336428fd306aef9bccebdf09e9cfef953d310bbb591e3370f9ef2d70f3c`](../execution-state.md#offline-advisor-c3-review-2026-12-09)
  retention/access: `UNAVAILABLE`

<a id="yini-offline-advisor-c2-questions-close-2026-12-10"></a>
- receipt_id: `YINI-OFFLINE-ADVISOR-C2-FOUR-QUESTIONS-CLOSE-2026-12-10`
  date: `2026-12-10`
  work unit: `YINI-OFFLINE-ADVISOR-C2-FOUR-QUESTIONS-MATERIALIZATION`
  terminal class: `ordinary`
  evidence ceiling: PASS independiente aceptado del candidato offline para cuatro preguntas literales, 13 citas visibles y 137 pruebas; por separado, postflight confirmó por identidad de contenido y modo cuatro rutas autorizadas y preservó 169 filas ajenas y 937 entradas de índice; sin repetir ejecución/pruebas, proveedores, reingesta, staging, commit o publicación; evaluación humana, vigencia documental y despliegue no acreditados
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#offline-advisor-c2-questions-close-2026-12-10)
  materialization receipt reference: [SHA-256 `c22b2b8cd0e185a4f4ddbab33673ed98f4127e1065b39af670ad8c5b891fbc94`](../execution-state.md#offline-advisor-c2-questions-materialization-2026-12-10)
  independent candidate review reference: [`NARROW_DELTA_PASS`, SHA-256 `40948347a6f2c992e63c4bade5f489c51fb64547ac72806545e3e2f0a09d34bc`](../execution-state.md#offline-advisor-c2-questions-review-2026-12-10)
  retention/access: `UNAVAILABLE`

<a id="yini-offline-advisor-c2-human-utility-2026-12-10"></a>
- receipt_id: `YINI-OFFLINE-ADVISOR-C2-HUMAN-UTILITY-2026-12-10`
  date: `2026-12-10`
  work unit: `YINI-OFFLINE-ADVISOR-C2-HUMAN-UTILITY`
  terminal class: `ordinary`
  evidence ceiling: evaluación humana recibida de una persona asesora sobre cuatro respuestas archivadas; dos valoraciones de utilidad alta y dos parciales; citas valoradas favorablemente en las cuatro con matices; no es decisión individual de cobertura ni altera el cierre técnico C2
  receipt pointer: [Evaluación humana saneada](2026-12-10-yini-offline-advisor-c2-human-utility.md) (SHA-256 `a9c4f9e7cc6884b90fd6c4f85c0aabe3110aafb9155b96497a20ce4bb42a8460`)
  execution-state summary: [Registro saneado](../execution-state.md#offline-advisor-c2-human-utility-2026-12-10)
  source reference: [Procedencia de la devolución](2026-12-10-yini-offline-advisor-c2-human-utility.md#registro)
  retention/access: `UNAVAILABLE`

<a id="yini-offline-advisor-c2-q2-q4-documentary-2026-12-11"></a>
- receipt_id: `YINI-OFFLINE-ADVISOR-C2-Q2-Q4-DOCUMENTARY-2026-12-11`
  date: `2026-12-11`
  work unit: `YINI-OFFLINE-ADVISOR-C2-Q2-Q4-DOCUMENTARY-GATE`
  terminal class: `ordinary`
  evidence ceiling: PASS independiente aceptado del cotejo documental local de los pendientes de utilidad Q2 y Q4; preguntas para Suscripción y Autorizaciones preparadas, sin envío; aspectos de clasificación del riesgo, carátula, autorización y disponibilidad de red permanecen abiertos con SURA; no cambia el cierre técnico de C2
  receipt pointer: [Resumen saneado](../execution-state.md#offline-advisor-c2-q2-q4-documentary-2026-12-11)
  documentary receipt reference: [SHA-256 `6920f5eeeb0248160d739544db98bb54d2bb7e9ddc12276e7fa840b05b018c3d`](../execution-state.md#offline-advisor-c2-q2-q4-receipt-2026-12-11)
  independent review reference: [PASS, SHA-256 `46b4a0425c96363fccdb4bda8c7da70127eb08abee17514014235ae11c148278`](../execution-state.md#offline-advisor-c2-q2-q4-review-2026-12-11)
  retention/access: `UNAVAILABLE`

<a id="yini-salud-clasico-eight-questions-c3-close-2026-12-11"></a>
- receipt_id: `YINI-SALUD-CLASICO-EIGHT-QUESTIONS-C3-CLOSE-2026-12-11`
  date: `2026-12-11`
  work unit: `YINI-ASESOR-OCHO-CONSULTAS-C3-MATERIALIZACION-20261211`
  terminal class: `ordinary`
  evidence ceiling: el dueño aceptó la aplicación local de C3. El PASS independiente cubre el candidato offline con 18 turnos. En principal, V3 MATCH y postflight acreditan identidad de contenido y modo de dos rutas, 172 filas ajenas preservadas y staging vacío. La matriz corresponde al candidato. El cotejo visual posterior de B1 tiene su propio cierre
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#salud-clasico-eight-questions-c3-close-2026-12-11)
  materialization receipt reference: [SHA-256 `32664ab32367f2773ab91010b2d7a846638865cda3c6b9829eac38bcd729f2d8`](../execution-state.md#salud-clasico-eight-questions-c3-materialization-2026-12-11)
  independent candidate review reference: [PASS, SHA-256 `aede3f2fb7ad77989fe00d89884016fb284623c10c5ffe55775b8e3348454c38`](../execution-state.md#salud-clasico-eight-questions-c3-review-2026-12-11)
  retention/access: `UNAVAILABLE`

<a id="yini-salud-clasico-b1-cover-close-2026-12-11"></a>
- receipt_id: `YINI-SALUD-CLASICO-B1-COVER-CLOSE-2026-12-11`
  date: `2026-12-11`
  work unit: `YINI-SALUD-CLASICO-B1-COVER-DOCUMENTARY-CHECK`
  terminal class: `ordinary`
  evidence ceiling: cotejo visual y textual de solo lectura de dos portadas locales, con citas C3 archivadas. Aceptación del dueño y decisión de mantener la ingesta actual. La edición y la vigencia del brochure local siguen sin confirmar
  receipt pointer: [Resumen saneado](../execution-state.md#salud-clasico-b1-cover-close-2026-12-11)
  documentary evidence reference: [PDF, capturas y citas archivadas por SHA-256](../execution-state.md#salud-clasico-b1-cover-evidence-2026-12-11)
  official source: [Brochure oficial de SURA](https://www.sura.co/documents/d/somos-sura/seguro-salud-clasico)
  retention/access: `UNAVAILABLE`

<a id="yini-gradio-four-turns-close-2026-12-09"></a>
- receipt_id: `YINI-GRADIO-FOUR-TURNS-CLOSE-2026-12-09`
  date: `2026-12-09`
  work unit: `YINI-GRADIO-FOUR-TURNS-QDRANT-20261209`
  terminal class: `ordinary`
  evidence ceiling: secuencia local en una sesión Chrome/Gradio con cuatro lecturas reales por ID y cinco pasajes; A1 p. 16, S1 p. 2, A2 pp. 36–37 y S2 §1.8 p. 6; selector restablecido entre envíos; S1 con completador inerte; dictamen independiente PASS. Intento parcial previo de dos lecturas separado del resultado final; vigencia documental y despliegue no verificados
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#gradio-four-turns-close-2026-12-09)
  integration receipt reference: [SHA-256 `f2c72f42afe41edb7025ae1dbf2a4ed58b6a30fecbed7d5dca26eba960c33996`](../execution-state.md#gradio-four-turns-receipt-2026-12-09)
  four-turn comparison reference: [SHA-256 `96f7e7e4b9bb9d7fe64f1081ee4ba023e92617f8f0208a7caf3b931bd6727688`](../execution-state.md#gradio-four-turns-receipt-2026-12-09)
  independent review reference: [PASS, SHA-256 `91c7f5119fdf75199e58249244e63caa7552ad944fe4b0dd9d19194b8cbb34ab`](../execution-state.md#gradio-four-turns-review-2026-12-09)
  retention/access: `UNAVAILABLE`

<a id="yini-c1-publication-close-2026-12-11"></a>
- receipt_id: `YINI-C1-PUBLICATION-CLOSE-2026-12-11`
  date: `2026-12-11`
  work unit: `YINI-CONCILIADO-C1-PUBLICATION`
  terminal class: `external-publication`
  evidence ceiling: publicación Git aceptada de 35 rutas mediante un único push normal sin forzar y relectura independiente puntual de `refs/heads/main`
  receipt pointer: [Resumen saneado del cierre](../execution-state.md#yini-c1-publication-close-2026-12-11)
  durable evidence reference: [Manifiesto SHA-256 `df850be0cdb6f16b6b36db4275ca4596d81cbcc72c03d120934d12d121827b10`](../execution-state.md#yini-c1-publication-receipt-2026-12-11)
  public commit: [GitHub](https://github.com/diegoavelez/yini-insurance-advisor/commit/be5c8786265ff1ab8528d469b193149788dc76d2)
  retention/access: `UNAVAILABLE`

<a id="yini-lote-documental-v3-c1-publication-close-2026-12-12"></a>
- receipt_id: `YINI-LOTE-DOCUMENTAL-V3-C1-PUBLICATION-CLOSE-2026-12-12`
  date: `2026-12-12`
  work unit: `YINI-LOTE-DOCUMENTAL-V3-C1-PUBLICATION`
  terminal class: `external-publication`
  evidence ceiling: publicación Git del 11 de diciembre aceptada el 12 de diciembre, con un único push normal sin forzar y relectura independiente puntual de `refs/heads/main`. Seis rutas de la skill `yini-lote-documental`, sus precedentes y los controles V3 de modo físico `0600` y nombre exacto `.DS_Store`
  receipt pointer: [Recibo saneado de publicación](../execution-state.md#yini-lote-documental-v3-c1-publication-receipt-2026-12-11)
  execution-state summary: [Aceptación del dueño](../execution-state.md#yini-lote-documental-v3-c1-publication-close-2026-12-12)
  durable evidence reference: [Manifiesto SHA-256 `d6f3b2b0ab83693288040da004d1c037b533f2474f4c768bd72dd47083884e79`](../execution-state.md#yini-lote-documental-v3-c1-publication-receipt-2026-12-11)
  public commit: [GitHub](https://github.com/diegoavelez/yini-insurance-advisor/commit/4c9810ebf331d16aba40272ac402cdccc3931d2b)
  retention/access: `UNAVAILABLE`

<a id="yini-aops-016-001-publication-close-2026-12-14"></a>
- receipt_id: `YINI-AOPS-016-001-PUBLICATION-CLOSE-2026-12-14`
  date: `2026-12-14`
  work unit: `YINI-AOPS-016-001`
  terminal class: `external-publication`
  evidence ceiling: dos documentos de gobernanza aceptados y publicados; V3 P3 observado, transporte Git por un único push normal y relectura independiente puntual de `refs/heads/main`
  receipt pointer: [Recibo saneado](../execution-state.md#yini-aops-016-001-publication-receipt-2026-12-14)
  execution-state summary: [Cierre documental](../execution-state.md#yini-aops-016-001-publication-close-2026-12-14)
  durable evidence reference: [Manifiesto SHA-256 `8e78d1f70dcdcbb9e5e79a11e28304a111c3265652742d4f8c6507edf675b102`](../execution-state.md#yini-aops-016-001-publication-receipt-2026-12-14)
  public commit: [GitHub](https://github.com/diegoavelez/yini-insurance-advisor/commit/73647a1a735897f97f6e2c1fc357633e5aabe3a9)
  retention/access: `UNAVAILABLE`
