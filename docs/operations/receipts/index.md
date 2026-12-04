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

- receipt_id: `YINI-MOVILIDAD-C9-VIAJES-NEGACION-C8-C1-2026-12-04`
  date: `2026-12-04`
  work unit: `YINI-MOVILIDAD-C9-VIAJES-NEGACION-C8-C1`
  terminal class: `ordinary`
  evidence ceiling: callback local; 395 salidas preservadas, 12 variantes finales; 807 pruebas afectadas aprobadas y una evaluación de corpus deseleccionada; revisión independiente terminal V2 NARROW_DELTA PASS sin P0–P3 en el delta
  receipt pointer: recibo bajo custodia local, SHA-256 `fb2f626d89331e05b3de5343bb917f920f4422e1cc85abdf2c18cae4a2926dfe`
  retention/access: `UNAVAILABLE`

- receipt_id: `YINI-SALUD-CLASICO-C2-CLOSE-2026-12-04`
  date: `2026-12-04`
  work unit: `YINI-SALUD-CLASICO-C2`
  terminal class: `ordinary`
  evidence ceiling: integración local del callback con completador inerte; brochure red abierta p. física 2 y clausulado condición territorial íntegra p. 6 en ambos corpus; vigencia de ambos PDF no confirmada; dictamen independiente terminal C2 NARROW_DELTA_PASS
  receipt pointer: recibo bajo custodia local, SHA-256 `3afe56cd20174cb546eb08a3d8d7b1b88e61a92139f00ea250b6329aa7396f57`
  retention/access: `UNAVAILABLE`
