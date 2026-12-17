# Final v2 → v3 semantic-migration completeness audit

> Historical audit record. Its `false` verdict is preserved unchanged; current operational executor posture is
> recorded separately in [`operational-migration-status.yml`](operational-migration-status.yml).

> **Read-only audit artifact — not an authorization, not an implementation.** It changes no v3 semantic,
> canonical, executable, fixture, registry, coverage, or gate record. It creates only this report plus
> [`final-semantic-migration-audit.yml`](final-semantic-migration-audit.yml), and registers those two files
> in [`provenance.v3.yml`](provenance.v3.yml). It does **not** repair the findings it records.
>
> **Authored:** 2026-07-16. **Standard:** completeness is *semantic*, not file-count parity. The retained-
> obligation universe was reconstructed **independently from frozen v2**, not copied from the v3 coverage file.

## Verdict

**`semantic_migration_complete: false`.**

Every runtime, self-containment, deferral-safety, gate-isolation, and validation axis passes. The migration
fails a single, decisive completeness criterion: **one retained-obligation family — the Assessment Production
*doctrine/quality/validity* control + contract + check family — has no v3 home and is silently unaccounted in
the coverage universe.** It is runtime-safe (no active v3 operation depends on it; all AP runbooks are
`runnable: false`), so this is a **migration-closure** gap, not a runtime-safety hole. But the coverage file's
own claim — "accounts for every frozen-v2 canonical record and executable FAMILY … no silent omissions" and
`migration closure: CLOSED; 0 required families` — is **not substantiated**, because the governance checker
(`check:semantic_coverage`) can only test the *enumerated* universe and never reads the v2 tree, so it cannot
see an omitted family.

This is the exact "family omitted / mislabelled-as-runtime" failure mode the audit was charged to hunt.

## Audited baselines

| Root | Commit | State |
|---|---|---|
| `curriculum-agent-v2` (frozen, read-only migration evidence) | `8036db0` (annotated tag `v2-frozen-baseline` → tree `5bc19c34`) | clean; `validate_v2_integrity.py` exit 0 |
| `curriculum-agent-v3` (audited) | `f225aa5` | clean; all validators exit 0 (below) |

The tag `v2-frozen-baseline` is an annotated tag whose object hash is `97b5b9c`; it **dereferences to commit
`8036db0`** (identical tree). The authorization's "`8036db0` / tag `v2-frozen-baseline`" are one and the same.

## Method

1. **Independent obligation-universe reconstruction from frozen v2 (blind to v3).** Nine canonical v2 areas
   were each enumerated for retained semantic obligations by a reader that did **not** consult v3, plus a
   tenth pass over v2's own `FROZEN.md` + `v2-to-v3-disposition.yml` + inception records. Result: **390
   granular obligations**, rolling up to **~32 retained-obligation families**. The universe was derived from
   the primary v2 records, using v2's disposition manifest as corroborating self-assessment — **not** from
   `migration/v2-v3-semantic-coverage.yml`.
2. **Per-family v3 adjudication.** Each derived obligation was mapped to its v3 home and graded on disposition
   (`direct_home` / `consolidation` / `justified_retirement` / `safely_deferred_runtime` / `missing`),
   self-containment, runtime-v2-dependency, and consolidation adequacy, running the relevant checker
   self-tests as evidence.
3. **Cross-cutting audits:** control-plane 1:1 identity + provenance + resolver; deferred-runtime safety;
   Release-Review path + synthetic-fixture isolation + proof-gate lock; adversarial coverage-universe
   challenge (the 8→0 reduction, backing of every `complete`/`not_required` entry); checker-semantic-honesty
   + documentation drift; and an adversarial completeness critic over the union.
4. **Cold-root self-containment test.** An isolated copy of the v3 tracked tree (`git archive HEAD | tar -x`,
   465 files, **no sibling `curriculum-agent-v2`**) ran the entire validation suite and was scanned for any
   runtime dependency on a v2 file.
5. **Direct validator + resolver + gate runs** on the committed baselines and the isolated copy.

The independent derivation and the workflow's blind derivation converged; the blocking finding below was
reached **independently by four separate analyses** (the v2-disposition cross-check, the AP-module
adjudication, the coverage-universe challenge, and the completeness critic) and then **re-verified by hand**.

---

## The blocking finding (semantic)

### F1 — The AP assessment-doctrine control/contract/check family is unhomed and unaccounted

**Retained obligation (from frozen v2).** v2 governs its private assessment draft flow with a family of
canonical **authority controls** and their contract + check layer:

- **Controls** — `controls/assessment/{assessment_ecology, assessment_deep_practice_intensity,
  assessment_slice_freshness, assessment_validity}.yml` (four; `assessment_before_lessons` is the fifth and
  *is* homed in v3).
- **Contracts** — `contracts/assessment/{assessment_ecology_plan, assessment_deep_practice_intensity_plan,
  assessment_slice_policy, assessment_stimulus_semantics, assessment_coverage_ledger, assessment_artifact_spec,
  rendered_semantic_review}.yml`, plus the *pre-authoring declaration* semantics of `assessment_delivery.yml`
  (delivery_mode / permitted_resources / response_medium / duration — distinct from the v3 post-authoring
  delivery-**staging** concept).
- **Checks** — `checks/shared/{ap_assessment_ecology, ap_deep_practice_intensity, ap_assessment_validity,
  ap_internal_slice_reuse, ap_public_crib_overlap, ap_answer_leakage_over_scaffold, ap_visual_alignment,
  ap_visual_sufficiency}.yml` (the crib-overlap and answer-leakage detectors were advisory in v2, never
  gates).

**Disposition v2 itself committed to.** In `v2-to-v3-disposition.yml` the four controls and their contracts
are classified **`port_with_rewrite`** — i.e. *retained*, carry-over — the **same disposition** as
`assessment_before_lessons`, which v3 did home. (The checks are `reference_only`; their deferral would be
fine on its own, but "authored into v3 *when* the owner-domain groundwork is built" — and the AP owner-domain
groundwork *was* built and marked complete.) None of these records appears in the manifest's `retire:` list.

**v3 state (verified by hand).**

- `controls/assessment/` in v3 contains **only** `assessment_before_lessons.yml`.
- A grep of every v3 `controls/ contracts/ checks/ runbooks/ docs/ registries/ template_profiles/
  control_profiles/` for 16 doctrine tokens (ecology, deep_practice, slice_freshness, slice_policy, validity,
  stimulus_semantics, coverage_ledger, artifact_spec, rendered_semantic_review, crib, answer_leakage,
  internal_slice_reuse) returns **0 files**.
- `migration/v2-v3-semantic-coverage.yml` mentions **none** of these tokens except one incidental phrase —
  "distinct from the `assessment_layout` ECOLOGY" — which refers to the *public component-mix template
  profile*, a different concept, not the AP `assessment_ecology` control.
- The `assessment_production_module` coverage entry enumerates the AP core (plan / cards / key-free draft /
  private package / PRODUCE-HOLD accounting / private boundary) and names a Tranche-5C **exclusion list**
  (keys, correct answers, rubrics, secure variants, verification, delivery, PDF/pagination, student-final,
  LMS). The doctrine family is in **neither** the core, **nor** the exclusion list, **nor** any other coverage
  entry, retirement, or deferral.

**Why it is blocking for *completeness* (and only that).** The family is a retained obligation with **no v3
home and no explicit disposition of any kind** in the coverage universe. Under the audit standard — "no
retained semantic obligation is missing," "no status label or coverage declaration may establish completion
without backing," "do not assume the coverage file enumerates everything" — the `CLOSED / 0 required / no
silent omissions` conclusion is unsubstantiated. It is **not** a runtime-safety defect: every AP runbook is
`runnable: false` and resolver-rejected, so nothing active fails or leaks. The AP **core** semantics
(invocation, private boundary, named access grant, plan/cards/draft/package, produce-or-HOLD accounting) are
genuinely and adequately homed; what is missing is the pedagogy-adequacy / validity / stimulus-sufficiency /
crib-overlap doctrine layer that the v2 manifest committed to porting.

**Downstream narrowing (same root, recorded for completeness).** Two v3 AP-core consolidations are materially
narrower than their v2 obligation because the doctrine inputs they should reconcile against are absent:
`ap_production_plan` homes plan-before-authoring but not the sizing/ecology/intensity plan-completeness
prerequisites; `ap_package_manifest` homes distinct-streams/no-silent-gap accounting but drops the
per-member `blueprint_ref`+`spec_ref` binding and the outcome→course/module coverage reconciliation
(`assessment_coverage_ledger` territory). These are facets of F1, not independent gaps.

**Structural enabler (why the checker didn't catch it).** `check:semantic_coverage.check_completion_evidence`
verifies file-existence + registry-registration + runbook-non-runnability only for a **hardcoded allowlist of
~16 family ids**; it never enumerates the frozen-v2 canonical tree, so a retained family that is simply absent
from `v2-v3-semantic-coverage.yml` is invisible to it. The `EXPECTED_REQUIRED` pin-set that would flag a
relabel is now empty. The checker is honest about what it proves (backing for *enumerated* complete entries +
the locked gate + resolvable active references) — it does not, and cannot, prove universe completeness.

---

## What passes (independently verified)

| Axis | Result |
|---|---|
| **Runtime self-containment** | **No v3 file reads any v2 file at runtime.** Every `curriculum-agent-v2` string in the v3 tree is a documentary `v2_source:` provenance citation; no `open`/`join`/`canonical_path`/`executable` targets a v2 path (the "sibling" hits in scripts are comments meaning *sibling checker*). |
| **Cold-root validation** | Isolated 465-file copy with no sibling v2: bootstrap exit 0 · proofs exit 0 · 39 standalone check self-tests exit 0 · resolver self-test exit 0 · `check:semantic_coverage` exit 0 (`CLOSED, 0 required`). |
| **No active v2 operating-authority dependency** | Confirmed: every v3 runbook is `runnable: false` except `polish_inspect` (read-only) and `polish_repair_authoring` (Proof 1); `check:semantic_coverage` errors if an *active* runbook holds an unresolved/v2-only reference. |
| **Deferred-runtime safety** | 12 of 14 runbooks `runnable: false`, each with `deferred_reason` + `blocked_on`, each **resolver-rejected** by the runnable-false guard (`polish_resolver.py`, before any lane/surface check), none on any active path. Intake/Authoring/AP/verification/rendering/delivery/Release-Review executors + Proof 2 + Proof 3 are all deferred with their **semantic substrate homed** (Proof 2 → `assessment_production_module` + `boundary_control_and_scan`; Proof 3 → `polish_workspace` + `polish_findings_ledger` + `state-model`). |
| **Release Review path** | Terminates at `ready_for_human_review`; makes no release; final release rides an un-fabricable `human_decision_trace` (decision_maker + scope + date). |
| **Synthetic-fixture isolation** | `passed_by_human`/released fixtures are inert, unmistakably `NON-PRODUCTION`, cannot seed live state (no active runbook reads them; the review runbook is `runnable: false`); a `passed_by_human` lacking a non-production designation **fails closed**. |
| **New-operational-proof gate** | **LOCKED.** `AUTHORIZED_PROOFS = {public_course_repair}` is a frozen constant; while the gate ≠ `unlocked` the checker rejects any `authorized_proofs` widening or any extra proof directory. The gate cannot be widened by state, coverage, profiles, reports, or this audit — only an explicit human flip of the gate field (the recorded `unlock_requires` ceremony). |
| **Control-plane 1:1 identity** | `N executable == N check record == N registry check entry == 44`, 0 `descriptive_only`; every foundation record indexed; every registry entry resolves; registry indexes but grants no authority. |
| **Provenance coverage** | 465/465 source files provenanced (the two new audit records are added by this commit). |

## The 8 → 0 required-family reduction is genuine (not a relabel)

Reconstructed from git across all 14 coverage-file commits using the checker's own closure logic. The
`migration_closure` axis peaked at **16** required families (initial audit `84c4117`) and descended
monotonically as tranches homed each family: … → **8** at Tranche 4B2b (`55f2ef5`: control_model, boundary,
release, AP core, Proof-2 substrate, secure/delivery, Proof-3 resumption, release_review) → 4 → 4 → 3 → 3 → 2
→ **0** at HEAD (`f225aa5`, Release Review). The coverage map **grew 32 → 37 entries; no entry was ever
dropped.** Each closure is backed (`check_completion_evidence` verifies file-existence + registration +
non-runnability for the homed families; all green). The two required→`not_required` reclassifications at
Tranche 5A were re-verified as **legitimate**: `ap_polish_repair_substrate` (Proof 2) delegated its semantics
to `assessment_production_module`, which itself **stayed required until genuinely homed** at `31d5012`;
`polish_discovery_resumption` (Proof 3) delegated to `polish_workspace` + `polish_findings_ledger` (both
exercised green in Proof 1). No live obligation was hidden by a runtime reclassification.

**The caveat:** this reduction is genuine *for the families the map enumerates*. F1 shows the **enumerated
universe is itself incomplete**, so `0 required` is a true statement about an under-inclusive set.

## Minor / mechanical findings (non-blocking; recorded, not repaired)

These do **not** affect the verdict and none is a semantic-migration gap. They are documentation/label drift
or narrow, dependency-isolated deferrals.

- **M1** — `README.md` and `OPERATING_RULES.md` still carry a "FOUNDATION SKELETON (2026-07-12)" status banner
  stating no resolver / vertical-proof exists and listing only skeleton docs in "where to read next" — but the
  bounded resolver (`polish_resolver.py`), Proof 1, and the full Intake→Release-Review substrate now exist.
  The *authority rules themselves* (OPERATING_RULES §1–11) are accurate and current; only the dated banners
  and the reading table are stale. A cold-start operator can still reach every flow's governing model doc via
  `docs/` + the registry.
- **M2** — `v2-v3-semantic-coverage.yml` `meta.v3_baseline: 5357a4a` is stale vs the audited HEAD `f225aa5`
  (its content covers through Tranche 5D).
- **M3** — `v2-v3-completeness-audit.md` §1/§8 body verdict still reads "PARTIAL … reporting/trace spine not
  yet homed … safe to pause" — a Tranche-1-era verdict superseded by the file's own later tranche banners.
- **M4** — the `template_and_fixture_families` coverage entry's prose still references an "incomplete_blocking
  reporting spine," which has since closed (`durable_state` / `run_report_contract` / `trace_reporting` are
  all complete).
- **M5** — `check_completion_evidence` backing verification is **allowlist-bounded** (~16 families); ~13
  enumerated `complete`/`complete_by_consolidation` families rely on status + prose + transitive Proof-1
  exercise rather than checker-verified backing. This is the same structural limit that let F1 pass unnoticed.
- **M6** — `multiagent-four-justifications`: `docs/run-model.md` homes single-writer write-serialization but
  not the four-justification agent-orchestration decision gate; untracked in coverage, no active dependency
  (a foundation-skeleton future concern, not a fail-closed hole).
- **M7** — `minimum-state-scales-with-authorization`: the monotonic graduated-authorization state rule is not
  yet restated in v3; safely deferred (no active op uses graduated-authorization state) but, like F1, not
  explicitly declared in coverage. Much narrower and lower-stakes than F1.

*(Process note: one workflow cross-cutting agent returned a degenerate placeholder for the checker-semantics /
drift dimension; that dimension was instead covered first-hand — M1–M5 above are the result.)*

## Minimum corrective tranche (do NOT execute under this mission)

A single **"AP assessment-doctrine"** tranche that closes F1 by giving the family an explicit, auditable home
**or** an explicit, declared disposition — the requirement is that the omission stop being *silent*, not that
everything be built now:

1. **Account for the family in the coverage universe.** Add coverage entry(ies) for the AP doctrine controls
   (`assessment_ecology`, `assessment_deep_practice_intensity`, `assessment_slice_freshness`,
   `assessment_validity`), their contracts (`assessment_ecology_plan`, `assessment_deep_practice_intensity_plan`,
   `assessment_slice_policy`, `assessment_stimulus_semantics`, `assessment_coverage_ledger`,
   `assessment_artifact_spec`, `rendered_semantic_review`, the pre-authoring `assessment_delivery` declaration),
   and their advisory/quality checks — with an honest disposition and status.
2. **Home the retained `port_with_rewrite` records** (controls + contracts) as non-runnable v3 semantic
   substrate (mirroring how `assessment_before_lessons` and the AP-core contracts were homed), **or** formally
   re-disposition them as `deferred_nonblocking` / `retired_with_reason` with a stated reason — reconciling the
   internal inconsistency between the manifest's `port_with_rewrite` and v3's de-facto deferral.
3. **Reconcile the two narrowed AP-core consolidations** (`ap_production_plan` plan-completeness prerequisites;
   `ap_package_manifest` per-member blueprint/spec binding + outcome coverage) against the homed doctrine.
4. **(Recommended, not required)** harden `check:semantic_coverage` so an omitted v2 canonical family cannot
   pass silently — e.g. reconcile the coverage entries against the frozen-v2 `port_*`/`merge` disposition
   inventory, so the universe-completeness claim is itself machine-checked rather than allowlist-bounded (M5).

After that tranche, re-run this audit; the remaining migration-completion steps (the AP/verification/rendering/
Release-Review **executors**, Proof 2, Proof 3, and the new-operational-proof-gate unlock ceremony) stay
correctly deferred and **must remain gated** — they are runtime concerns, not semantic-migration obligations.

## Validation results (this mission, read-only)

- v2 `validate_v2_integrity.py` → **exit 0**.
- v3 `validate_v3_bootstrap.py` → **exit 0** (465 files, 128 records indexed, 1:1:1 at 44 checks).
- v3 `validate_v3_proofs.py` → **exit 0** (positive cycle + 6 fail-closed negatives).
- v3 check self-tests → **44/44 green** (39 standalone `--self-test` exit 0; 5 path-driven Proof-1 checks
  exercised green inside `validate_v3_proofs.py` and confirmed directly).
- v3 `polish_resolver.py` self-test (`check:run_resolution`) → **exit 0** (≈40 fail-closed negatives incl.
  all runnable:false rejections + authority-escalation paths).
- v3 `check_semantic_coverage.py` → **exit 0** (`migration closure: CLOSED; 0 required families`; new-proof
  gate `locked`).
- **Cold-root** (isolated 465-file copy, no sibling v2): bootstrap / proofs / 39 self-tests / resolver /
  semantic_coverage all **exit 0**.

All suites are green. Their greenness is consistent with F1: they prove exactly their stated claims (internal
coherence, backing of enumerated entries, runtime self-containment, the locked gate) and **do not** claim to
prove the completeness of the obligation universe — which is the property that fails.

## Boundaries honored

v2 strictly read-only; no private-content inspection; no production, rendering (beyond existing validation
smoke), deployment, release, LMS activity, remote, or push; no existing semantic / canonical / executable /
fixture / registry / coverage / gate record modified; the new-operational-proof gate left **locked**; the
verdict was fixed **before** these records were written and was **not** altered to make any validator or
provenance pass. The only writes are this report, its `.yml` companion, and their two `provenance.v3.yml`
registration rows.
