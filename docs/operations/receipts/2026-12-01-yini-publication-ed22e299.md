# Receipt Capsule v1 — Yini publication ed22e299

## Receipt Capsule

- receipt_id: `YINI-PUBLICATION-ED22E299-2026-12-01`
- event date: `2026-12-01`
- work unit: `YINI-PUBLICATION-35`
- profile: `provider-eval`
- terminal class: `external-publication`
- receipt gate: `FULL_REQUIRED`
- terminal result: `PUBLICATION_VERIFIED_AND_OWNER_ACCEPTED`
- owner disposition: the owner accepted publication of `ed22e2995990a1f06760ef8d10271ae920a3699f`
- evidence ceiling: exact Git publication and point-in-time remote `main` readback; no tests, provider evaluation, or deployment evidence
- next owner decision: select the next lot; this receipt grants no successor authority

## Sanitized Full Receipt

The source executor receipt reports these publication phases, all tied to the exact commit OID:

- P3 read-only preflight: `MATCH`, 92 complete observations, 168 delta rows and 35 approved staged paths; pinned precommit contract SHA-256 `94c91b08c33f064abec2f0f796d1d94f8a97a8ce66272c830f143c20f0ee9b57`. This contract is historical evidence for the original precommit parent, not the current checkout contract.
- P4: one normal commit produced `ed22e2995990a1f06760ef8d10271ae920a3699f`, parent `25fc9a0d2479f2309fb29e9bce78b120d6987180`, tree `c15bcb58354f240c69fd79cb2d83a040a8962c48`.
- P5 revalidation: `MATCH`; 925 index entries, 168 verified files, 35 approved blobs, zero staged paths after commit. The receipt reports 144 residual rows (15 modified worktree paths and 129 untracked paths); original files and approved creations retained their recorded bytes and modes.
- P6: the authorized push of the exact commit to `refs/heads/main` exited successfully after the exact remote-parent precondition.
- P7: independent remote readback returned exactly `ed22e2995990a1f06760ef8d10271ae920a3699f` for `refs/heads/main`.
- The executor reported that no custom hook or commit signing was configured effectively. The observed Git publication does not establish tests, Hugging Face publication, provider readiness, or deployment.

Immediately before the documentary edits, read-only Git observations confirmed branch `main`, `HEAD` `ed22e2995990a1f06760ef8d10271ae920a3699f`, its single parent `25fc9a0d2479f2309fb29e9bce78b120d6987180`, and tree `c15bcb58354f240c69fd79cb2d83a040a8962c48`. The worktree status then had 144 rows, with 15 ` M` and 129 `??`; those category counts match P5. P5 retains counts rather than a path-by-path residual manifest, so exact identity of the 144 residual rows is not asserted. Those historical observations did not apply the original precommit contract to the post-publication checkout.

## Private Evidence and Retention

The exact source receipt and the P3/P5 result files are preserved in owner-private custody. Each file is mode `0600`; the directory is mode `0700`. SHA-256 values were reread after copying and recorded in the private manifest. No raw logs or evidence payloads are embedded in this repository receipt.

- Exact source receipt — SHA-256 `690f87fa39e5083566338b388b58e1a0380bcb028a3b8a246b43925e81ddd54b`
- P3 result — SHA-256 `3aecb3b715ec7173651bc24e6010c9d4f44a2f887a42589bb143e068b54ddf15`
- P5 result — SHA-256 `ed38318cbf72fafc96fe4985f6db429ba6526e67d6b28397257f5bcc19313a74`
- Private SHA-256 manifest — SHA-256 `ce081305abc45a1f18598793667ce2916bef191f20f2ef50d49c932c56ff71f0`
- Retention/access policy pointer: `UNAVAILABLE` (repository policy requires an approved pointer or this literal; private filesystem permissions are not a retention policy).

## Boundaries

Publication and remote readback are historical facts observed by the publication executor. The source documentary closeout made no Git changes, push, tests, reingestion, provider calls, configuration changes, or new-lot work. `successor_authority=false`.
