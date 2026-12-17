# Operational-proof authorization — ap_polish_proof_2 (Proof 2, AP-owned Polish repair)

**Human-recorded authorization ceremony.** This record and the `migration_gates` block of
[`v2-v3-semantic-coverage.yml`](v2-v3-semantic-coverage.yml) together record Matt's explicit authorization to
admit a THIRD operational proof — `ap_polish_proof_2` — alongside the already-authorized `public_course_repair`
(Proof 1) and `polish_discovery_resumption` (Proof 3). It grants no other authority.

## Decision

- **decision_type:** operational_proof_authorization
- **decision_maker:** Matt (explicit mission authorization)
- **date:** 2026-07-16
- **status:** authorized (human-given)
- **authorized_proofs (active set):** exactly `public_course_repair` + `polish_discovery_resumption` + `ap_polish_proof_2`
- **frozen ceiling:** `AUTHORIZED_PROOFS = {public_course_repair, polish_discovery_resumption, ap_polish_proof_2}` in
  `scripts/check_semantic_coverage.py`; `authorized_proofs` may not exceed it in any gate state. **No fourth proof.**

## What this authorizes

1. **Adding `ap_polish_proof_2`** to the frozen authorized-proof ceiling and the active proof set. No fourth proof;
   no state / report / profile / fixture / prior-authorization edit may widen the set.
2. **Activating `runbook:polish:polish_repair_assessment` only as a proof-gated PILOT** —
   `purpose: polish`, writing lane `assessment_production`, target surface `private`, authorization ceiling
   `produce_private`, requires the named private-content grant, and resolvable ONLY when the request carries
   `proof_id: ap_polish_proof_2` and that proof is authorized (enforced in `scripts/polish_resolver.py`).
3. **A named synthetic private-content grant** covering ONLY the clearly-marked synthetic private-assessment
   material under `examples/polish_proofs/ap_polish_proof_2/`, for the sole purpose of this proof.
4. **Fixture-bounded LaTeX/PDF rendering** inside this synthetic proof only (isolated temporary output),
   reusing the existing governed assessment-PDF-style + pagination infrastructure.

## Explicitly NOT authorized

Any FOURTH proof; any production / verification / rendering / delivery / Release-Review **executor**; a general
renderer; an AP production, key/rubric, verification, or delivery runner; real course or assessment work; real
private-content inspection (any real answer key, rubric, secure item, item bank, LMS material, or student data);
deployment; release; LMS activity; remote configuration; push. Adding any fourth proof requires a reviewed change
to the frozen `AUTHORIZED_PROOFS` constant, not a coverage / state / report / fixture edit.

## Named synthetic private-content grant (scope)

For the `ap_polish_proof_2` synthetic proof ONLY, Matt grants READ of the clearly-marked, synthetic, key-free
private assessment-review material under `examples/polish_proofs/ap_polish_proof_2/` for the sole purpose of this
proof. This grant does NOT extend to any real assessment, answer key, rubric, scored rubric, secure item, secure
variant, item bank, LMS material, student data, real course, or any other private path. Read is affirmatively
granted here and is NEVER inferred from the `produce_private` write authorization (read != write).
