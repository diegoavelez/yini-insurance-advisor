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
