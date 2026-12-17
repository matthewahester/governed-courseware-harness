# ap_polish_proof_2 — AP-owned Polish repair (SYNTHETIC private assessment review)

**Operational Proof 2** (authorized 2026-07-16; see [`migration/proof-2-authorization.md`](../../../migration/proof-2-authorization.md)).
A bounded, **Assessment-Production-owned** Polish repair of an EXISTING, clearly-marked **synthetic, key-free**
private assessment-review draft, driven entirely by the shared `scripts/polish_workbench.py` runtime (the same
runtime as Proof 1 and Proof 3) — **not** a second Polish engine and **not** an AP production executor.

## What it demonstrates

- **read != write** — a named private-content grant ([`input/private_content_grant.yml`](input/private_content_grant.yml))
  is verified independently of the `produce_private` write authorization (`check:ap_access_grant`).
- **owner-scoped private writing** — `purpose: polish`, `lane: assessment_production`, `target_surface: private`,
  `authorization: produce_private`, `proof_id: ap_polish_proof_2`, under the proof-gated pilot
  `runbook:polish:polish_repair_assessment` (resolvable only for this authorized proof).
- **a meaning-preserving layout repair** — the unguarded response block in
  [`input/assessment_review.pre.tex`](input/assessment_review.pre.tex) (its label `SENTRLABEL` and response area
  `SENTRAREA` are a raw label + `\vspace`) is replaced with the canonical minipage + `\responsearea` structure so
  the label and area stay together in the rendered PDF.
- **rendered layout recheck** — the repaired body is rendered through a private `assessment_pdf_style` in isolated
  temp output; `check:pdf_pagination_layout` reconciles ACTUAL rendered page evidence (label-with-area, blocks not
  split, private-review draft marking present) — compilation / source macros / page counts alone are insufficient.
- **a deferred sensitive finding** — a scoring-scope ambiguity in the item prompt stays **deferred/human-reserved**
  (Polish repairs layout, not scoring intent; never fabricated).
- **durable history + exact rollback** — the canonical repair is LEFT applied; a separate rollback rehearsal on an
  isolated copy restores the preimage byte-for-byte without undoing the retained repair.

## NON-PRODUCTION

Synthetic + key-free. It contains no real assessment, answer key, correct answer, scored rubric, points-per-item,
due date, secure variant, item bank, LMS field, or student data; it is off every public render/export surface; it
authorizes no production, verification, rendering, delivery, LMS, or release. `produced/` holds the deterministically
regenerated expected-output fixtures; live resumable state lives under the git-ignored `_state/polish/`.
