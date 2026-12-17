# Operational-proof authorization — polish_discovery_resumption (Proof 3)

**Human-recorded authorization ceremony.** This record and the `migration_gates` block of
[`v2-v3-semantic-coverage.yml`](v2-v3-semantic-coverage.yml) together record Matt's explicit, narrow authorization
to unlock the new-operational-proof gate for exactly two proofs. It grants no other authority.

## Decision

- **decision_type:** operational_proof_authorization
- **decision_maker:** Matt (explicit mission authorization)
- **date:** 2026-07-16
- **status:** authorized (human-given)
- **gate change:** `new_operational_proof_gate: locked → unlocked`
- **authorized_proofs (active set):** exactly `public_course_repair` + `polish_discovery_resumption`
- **frozen ceiling:** `AUTHORIZED_PROOFS = {public_course_repair, polish_discovery_resumption}` in
  `scripts/check_semantic_coverage.py`; `authorized_proofs` may not exceed it in any gate state.

## Unlock preconditions (satisfied AS ASSESSED ON 2026-07-16; precondition 1 narrowed 2026-07-29)

1. the full semantic-migration tranche sequence is complete — [`SEMANTIC-MIGRATION-CLOSURE.md`](SEMANTIC-MIGRATION-CLOSURE.md);
2. a final migration-completeness audit passes — [`followup-semantic-migration-audit.yml`](followup-semantic-migration-audit.yml) (`semantic_migration_complete: true`, commit 54c983d);
3. Matt explicitly authorizes renewed proof work — **given here, narrowly for `polish_discovery_resumption`.**

> ### Precondition 1 is narrowed, not withdrawn (2026-07-29)
>
> Semantic migration is **no longer claimed complete**. A later comparison against the frozen v2 baseline
> established that page-OBSERVED evidence was never carried: the detector migrated, its input did not, and
> `page_source_only` has no producer. That obligation is now carried openly as
> `authoring_page_observed_evidence` (`deferred_nonblocking` / `migration_closure: required`), and
> `check:semantic_coverage` now reports `migration closure: OPEN (partial migration)`.
>
> **This authorization stands, and Proof 3's findings remain valid.** Three reasons, each checkable:
>
> - The gate is not derived from coverage completeness. `check_proof_gate` reads
>   `migration_gates.new_operational_proof_gate` from `v2-v3-semantic-coverage.yml` and the frozen
>   `AUTHORIZED_PROOFS` constant; it consults no entry's `status` or `migration_closure`, and
>   `CLOSURE_SUMMARY["closed"]` is printed, never asserted. Reopening closure therefore changes no gate.
> - The deferred obligation is disjoint from what this proof exercises. `polish_discovery_resumption` proves
>   persistent interactive Polish **resumption** across two processes; it neither produces nor inspects an
>   authored page, so no finding of it depends on page-observed evidence.
> - Precondition 3 — the human authorization itself — is untouched, and precondition 2 is a point-in-time
>   audit verdict that is deliberately never rewritten.
>
> What a human is being asked to accept is therefore narrow: that this proof was unlocked against a
> completeness claim now known to have been **overstated for one obligation unrelated to the proof**. If
> that is not acceptable, the remedy is to re-authorize or suspend the proof explicitly — a human-reserved
> act which this record does not perform. Nothing here self-escalates or silently repairs the ceiling:
> `AUTHORIZED_PROOFS` is unchanged and no fourth proof is admitted.

## Explicitly NOT authorized

AP Polish **Proof 2**; any production **executor** (Intake / Authoring / AP / verification / rendering / delivery /
Release-Review); real course or assessment work; private-content inspection; rendering real artifacts; deployment;
release; LMS activity; remote configuration; push. Adding any third proof requires a reviewed change to the frozen
`AUTHORIZED_PROOFS` constant, not a coverage/state/report edit.

## Synthetic-proof human answer (scoped)

For the `polish_discovery_resumption` synthetic proof ONLY, Matt supplied the following answer to the proof's
synthetic terminology/notation finding (the proof records it scoped to that finding id and rejects any unrelated
or over-broad use):

> Use `SE(\bar X)` in explanatory prose, and show `\sigma/\sqrt{n}` when the quantity is first defined.

This answer applies only to the named synthetic terminology finding created by the proof. It grants no authority
over real course content.
