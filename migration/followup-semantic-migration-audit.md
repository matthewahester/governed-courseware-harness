# Follow-up v2 → v3 semantic-migration audit (post-corrective)

> Historical audit record. Its `true` semantic verdict is preserved unchanged; current operational executor
> posture is recorded separately in [`operational-migration-status.yml`](operational-migration-status.yml).

> **Read-only audit artifact — not an authorization, not an implementation.** It changes no authority, semantic,
> canonical, executable, fixture, registry, coverage, retained-inventory, gate, or prior-audit record. It creates
> only this report + [`followup-semantic-migration-audit.yml`](followup-semantic-migration-audit.yml) and
> registers those two files in [`provenance.v3.yml`](provenance.v3.yml). It does **not** repair its findings, and
> it does **not** modify the failed audit at `de42474`.
>
> **Authored:** 2026-07-16. **Standard:** semantic completeness, not file-count parity. The retained-obligation
> universe was reconstructed **independently and blind** to the v3 coverage file and the retained-obligation
> inventory before either was relied upon.

## Verdict

**`semantic_migration_complete: true`.**

The prior final audit's sole blocking finding — **F1**, the silently-omitted AP assessment-doctrine family — is
now **fully and faithfully homed, consolidated, checked, accounted in the coverage universe, and machine-reconciled**.
Every other axis (authority self-containment, control plane, deferral safety, gate isolation, cold-root, all
validation suites) was already passing at the prior audit and remains so. Independent re-derivation finds **no
retained semantic obligation still missing, mislabeled, or dropped through consolidation**. The verdict is `true`
with **non-blocking residuals** (below) that concern the *robustness of the anti-omission guard* and minor
documentation/field drift — not the current-state completeness of the migration.

## Audited baselines

| Root | Commit | State |
|---|---|---|
| `curriculum-agent-v2` (frozen, read-only) | `8036db0` (tag `v2-frozen-baseline`, resolves to 8036db0) | clean; `validate_v2_integrity.py` exit 0 |
| `curriculum-agent-v3` (audited, post-corrective) | `478c66d` | clean; full suite exit 0 (below) |
| prior **failed** final audit | `de42474` | present + **unchanged** (verdict `false` preserved; no diff of the two audit records since de42474) |

## Method

1. **Blind universe reconstruction** from frozen v2 — before reading the retained-obligation inventory's grouping
   or the coverage file. Result: **186 granular obligations / 29 families** (71/12 for the AP assessment-doctrine
   family; 115/17 for the rest of the retained universe).
2. **Family-count reconciliation** across the prior audit (390 granular / 32 families @ f225aa5), the new inventory
   (38 families @ 478c66d), and this blind derivation (186 / 29).
3. **F1 corrective audit** — the four migrated controls, the seven consolidated contract obligations, and the six
   checks' severity, each verified against its frozen-v2 original.
4. **Retained-inventory integrity** — hash correctness (all 87 objects, independently), map-exactly-once, backing,
   honest disposition classes, no allowlist, no v2 runtime read; plus **9 adversarial negative-tests** in an
   isolated scratch copy discarded afterward.
5. **Cold-root + dependency** — an isolated v3 tree with no sibling v2, full suite + a v2-runtime-reference scan.
6. **Deferral + gate isolation** — non-runnable + resolver-rejected runbooks, Proof-2/Proof-3 classification, the
   authorized-proof set, and the proof-gate lock.

Fan-out (blind derivation + the five corrective adjudications + a completeness critic) ran as independent
readers; the mechanical/high-integrity checks (hash verification, adversarial inventory tests, cold-root) were
run first-hand. The two lines of evidence converged.

---

## F1 corrective audit (the closure of the prior blocker)

### Controls (4) — faithfully migrated
`control:{assessment_ecology, assessment_deep_practice_intensity, assessment_slice_freshness, assessment_validity}`
each preserves, verified line-by-line against the v2 original: **applicability + non-applicability** (the full mode
envelopes — full_course/unit/intentionally_light for ecology+intensity; enforce/advisory/legacy for slice;
required-as-default/optional/intentionally_absent for validity); **control level** (ecology/intensity/validity
`strict_completeness`; slice `advisory` — *not lowered*, enforce-mode blocking preserved); **decision authority**
`reviewer`; **limitations** (no release/correctness/pedagogy overclaim); and a **required observable trace** naming
the v3 home + check. All four conform to the shared control model (`check:control_model` exit 0), are registered,
and are resolver-accepted; the AP runbook that governs them stays `runnable: false` + resolver-rejected.

### Contract consolidation (7) — semantically adequate, honest placement
| v2 obligation | v3 home | result |
|---|---|---|
| ecology plan | `ap_production_plan.doctrine_sections.assessment_ecology` | adequate (minor: `artifact_mix` folded into `per_artifact` recompute; `estimated_student_minutes` homed in the delivery section) |
| deep-practice-intensity plan | `ap_production_plan.deep_practice_intensity` + per-card record | adequate |
| slice policy | `ap_production_plan.assessment_slice_policy` + per-card `slice_inventory`/`slice_reuse` | adequate |
| stimulus semantics | `assessment_production_card.stimulus_semantics` (per-figure) | adequate |
| artifact specification | `assessment_production_card.artifact_spec` (per-artifact) | adequate |
| coverage ledger | `ap_package_manifest.coverage_ledger` + `member_binding` | adequate (member-complete) |
| rendered semantic review | **standalone** `contract:rendered_semantic_review` | adequate (honest standalone) |

The three highest-risk items were independently confirmed: **(a)** the AP-planning delivery *declaration*
(`ap_production_plan.assessment_delivery` + per-card override) is **distinct** from the separately-authorized
**Delivery Preparation** capability (`contracts/delivery/*` + `runbooks/assessment_production/prepare_delivery.yml`);
**(b)** `rendered_semantic_review` remains evidence about the rendered assessment's **meaning/completeness**,
`checked_by: check:ap_assessment_validity` (presence/coverage) — **not** `check:pdf_pagination_layout`, correctness,
accessibility, LMS readiness, or release; **(c)** `artifact_spec` + coverage binding are **member-complete** (the
coverage check iterates every produced member; a member with no spec_ref or coverage entry is a SILENT MEMBER GAP).

### Severity (6 checks) — boundary reproduced
Independently reconstructed from the v2 executables and verified against the v3 checks + their fixtures: ecology /
intensity / **required**-validity completeness **block** where applicable; unit / optional modes **WARN**;
slice-freshness **advisory by default**, blocking **only** under `mode: enforce`; **integrity contradictions fail
closed regardless of mode** (dishonest deep-practice claim, `count != distinct refs`, `authors_code` without a
machine-recomputed code count, a non-counted member carrying a record, a generic waiver, a present-but-mode-less
block); `intentionally_absent`/legacy cannot suppress contradictory evidence; **crib-overlap + answer-leakage keep
their advisory/enforcement posture and never become a release gate**; validity-mode governance fails closed on a
missing/placeholder rationale. All six self-test exit 0. (One within-checker mechanical reduction noted below.)

## Family-count reconciliation (32 / 38 / 29)

All three are roll-ups of **one universe at different decomposition depths + explicitness**, not a discrepancy:

- **Inventory 38 == coverage 38** (strict 1:1 by construction; every inventory family maps to exactly one existing
  coverage entry and vice-versa, machine-enforced).
- **32 → 38 (+6):** the prior audit's 32 grouping folded the retirements and runtime deferrals implicitly; the
  inventory *promotes them to explicit named families* (3 `justified_retirement` + 3 `safe_runtime_deferral`) and
  splits a few families along disposition boundaries — plus the new `assessment_doctrine_controls_and_plans` family
  the corrective added. No family content is lost; the split is disposition-driven, not evidence-weakening.
- **390 vs 186 granular:** a decomposition-depth difference (the prior audit enumerated more finely). The
  load-bearing invariant — **every v2 object maps exactly once, no duplicate/overlapping family ownership** — is
  machine-enforced at the v2-object level (`check_retained_inventory`) and passes; the blind derivation finds no
  obligation absent from a v3 home.

## Retained-inventory integrity (independently tested, not trusted)

- **Hash-correct:** all **87** `v2_objects` `source_hash` values match the real frozen-v2 git blob hashes at
  `8036db0` (independently recomputed by the auditor); `v2_pin.commit == 8036db0`.
- **Complete + non-overlapping + backed:** every retained coverage family (retained_v2_obligation + complete) has
  exactly one inventory family; every `direct_home`/`complete_consolidation` family has existing backing paths +
  registered backing checks; disposition classes are used honestly.
- **No allowlist, no v2 runtime read:** `check_retained_inventory()` verifies backing **universally** (superseding
  the ~16-family allowlist that let F1 pass in the prior audit) and reads only v3-local files.

### Adversarial negative-tests (9), isolated scratch copy, discarded
| # | Mutation | Rejected? |
|---|---|---|
| 1 | delete the AP-doctrine family | **yes** (silent-omission guard) |
| 2 | delete an unrelated retained family (intake) | **yes** |
| 3 | duplicate family mapping (2 families → same coverage_ref) | **no** — residual R2 |
| 4 | duplicate granular-object mapping | **yes** |
| 5 | incorrect frozen blob hash | **no** — by design (R1): the runtime checker does not read v2; hashes are provenance, auditor-verified out-of-band |
| 6 | nonexistent v3 backing path | **yes** |
| 7 | complete family backed only by a label (empty backing) | **yes** |
| 8 | retained family **mislabeled runtime-only** (disposition flip) | **no** — residual R3 (F1's own class) |
| 9 | break backing of a family **outside the old allowlist** | **yes** (proves universal backing) |

**6/9 rejected.** The guard catches the core silent-omission modes (delete-family, duplicate-object,
missing/label-only backing, and — crucially — backing failures *beyond* the old allowlist). It does **not** catch
three mutations: #5 (deliberate cold-root tradeoff), #3 (minor), and **#8** — a *consistent* mislabel of a retained
family to `safe_runtime_deferral`, which drops the backing requirement. #8 is the same **class** as F1's root cause;
the **current** inventory has no such mislabel (independently verified), so this is a guard-robustness residual, not
a current-state gap — but it is the primary recommended follow-up.

## Cold-root + dependency

Isolated 545-file v3 tree with **no sibling `curriculum-agent-v2`**: bootstrap, `validate_v3_proofs` (Proof 1 + 6
negatives), resolver self-test, `check:semantic_coverage` (incl. the retained-inventory reconciliation), and all 45
standalone check self-tests **all exit 0**. A scan of the isolated `scripts/` finds **no** runtime reference to a
v2 path. No active or migrated v3 capability depends on v2 operating authority or runtime files.

## Deferral + gate isolation

Every production/AP/verification/rendering/delivery/Release-Review runbook is `runnable: false` and
resolver-rejected — including `produce_private_package` after it was wired to the doctrine controls + checks.
**Proof 2** (AP-Polish repair) and **Proof 3** (discovery/resumption) remain `obligation_class:
runtime_proof_or_executor` / `migration_closure: not_required` — runtime work, not migration requirements. The
authorized-proof set is **only** `public_course_repair` (both `migration_gates.authorized_proofs` and the frozen
`AUTHORIZED_PROOFS` constant). The **new-operational-proof gate remains locked**; nothing (state, profiles, reports,
coverage, the retained inventory, this or any audit record, or validation) can unlock or widen it without an
explicit human flip of the gate field — verified by re-reading `check_proof_gate()`.

## Historical integrity

The failed audit at `de42474` is unchanged and still `false` (the two audit records show no diff since de42474).
The corrective tranche is evaluated as a later baseline (478c66d). The stale current-state metadata corrected by
478c66d (M1–M4) is accurate. No historical record is rewritten to imply the first audit passed; the coverage file
records the formal verdict as *pending this follow-up audit*, which this record now supplies.

## Non-blocking residuals (recorded, not repaired; do not affect the verdict)

- **R1** — `check_retained_inventory` does **not** runtime-verify the inventory blob hashes (adversarial #5). This
  is a deliberate cold-root tradeoff: verifying hashes at validation time would require reading the v2 tree. The
  hashes are provenance; the auditor verified all 87 out-of-band. *Recommend:* an OPTIONAL, explicitly-v2-consulting
  `verify_inventory_hashes` tool run out of the normal validation path.
- **R2** — the guard does not reject two inventory families sharing one `coverage_ref` (adversarial #3). Minor; it
  does not corrupt the current universe (both map to a real entry).
- **R3** *(primary)* — the guard's reverse-check catches an **omitted** retained family but not a **consistently
  mislabeled** one (adversarial #8: `disposition_class` flipped to `safe_runtime_deferral`, dropping backing). This
  is F1's own failure class. The current inventory has no such mislabel. *Recommend:* cross-check each inventory
  family's `disposition_class` against its coverage entry's `obligation_class`/`migration_closure` — a
  `retained_v2_obligation` + `migration_closure: complete` family must be `direct_home`/`complete_consolidation`,
  never `safe_runtime_deferral`.
- **R4** — minor consolidation simplifications: v2 `assessment_ecology_plan.artifact_mix` is folded into
  `per_artifact` (recomputed by the check, meaning preserved); `estimated_student_minutes` is homed in the delivery
  section rather than the ecology section. No behavior change.
- **R5** — v2's `mode_signal_incoherent` integrity branch in `check_ap_deep_practice_intensity` has no exact v3
  equivalent (a within-checker mechanical reduction; the obligation — honest per-artifact intensity — is homed).
- **R6** — a residual "foundation skeleton" wording echo remains in the README / bootstrap verdict string (prior
  M1 doc drift; the primary status banner was updated at 478c66d).

## Minimum corrective action (recommended next; not required for the verdict)

A small **checker-robustness hardening** tranche that closes R1–R3: add the `disposition_class` ↔
`obligation_class`/`migration_closure` cross-check (R3), reject a duplicate `coverage_ref` across inventory families
(R2), and provide an out-of-runtime `verify_inventory_hashes` provenance tool (R1). None blocks the current
migration; together they make the anti-omission guard robust against the *mislabel* variant of F1, not only the
*omission* variant. Separately, the AP/Intake/Authoring/verification/rendering/delivery/Release-Review **executors**,
Proof 2, and Proof 3 remain correctly deferred and gated.

## Validation results (this mission, read-only)

- v2 `validate_v2_integrity.py` → **exit 0** (frozen, untouched).
- v3 `validate_v3_bootstrap.py` → **exit 0** (545 files, 139 records, 1:1:1 at **50** checks).
- v3 `validate_v3_proofs.py` → **exit 0** (Proof 1 cycle + 6 fail-closed negatives).
- v3 resolver self-test (`check:run_resolution`) → **exit 0**.
- v3 `check:semantic_coverage` → **exit 0** (CLOSED, 0 required, retained-inventory reconciliation green).
- v3 check self-tests → **50/50 green** (45 standalone + 5 proof-driven).
- **Cold-root** (isolated, no sibling v2) → all of the above **exit 0**.

## Boundaries honored

v2 strictly read-only; no private-content inspection; no production/render/deploy/LMS/remote/push; no existing
authority/semantic/canonical/executable/fixture/registry/coverage/retained-inventory/gate/prior-audit record
modified; the failed audit at `de42474` untouched; the operational-proof gate left **locked**; scratch mutations
for adversarial testing occurred outside the repository and were discarded. The verdict was fixed **before** these
records were written and was **not** altered to make any validator or provenance pass. The only writes are this
report, its `.yml` companion, and their two `provenance.v3.yml` registration rows.
