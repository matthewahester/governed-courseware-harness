# v2 → v3 migration completeness audit (semantic + capability)

> **⚠️ SUPERSEDED — HISTORICAL (banner added 2026-07-16, M3 of the final audit).** This is the **Tranche-1-era**
> audit. Its §1 and §8 body verdict ("PARTIAL … the reporting/trace spine is not yet homed … safe to pause")
> was current only at Tranche 1 and is **superseded by this file's own later tranche-completion banners** and by
> the subsequent tranches (the spine, resolver, invariant floor, Intake→Release-Review substrate, and the
> assessment-doctrine family are all now homed). The authoritative later assessments are
> [`final-semantic-migration-audit.md`](final-semantic-migration-audit.md) (the independent final audit — verdict
> `false`, retained UNCHANGED as historical evidence because the assessment-doctrine family was then omitted) and
> the Tranche-5E corrective that homed that family. The body below is retained verbatim for history.

> **Audit artifact — read-only analysis. Not an authorization, not an implementation.** It changes no v3
> record and creates only this report + [`v2-v3-semantic-coverage.yml`](v2-v3-semantic-coverage.yml).
> **Authored:** 2026-07-12. **Standard:** completeness is *semantic*, not file-count parity.

> **✅ TRANCHE 1 COMPLETION UPDATE (2026-07-12).** The reporting/trace/state spine is now homed in v3:
> `contract:run_report` + `check:run_report_structure`; `contract:check_result_trace` +
> `contract:human_decision_trace` + `check:trace_evidence_structure`; and `docs/trace-reporting.md` +
> `docs/state-model.md` (which resolves the durable-state `unclear_human_decision` — `_state/polish/` is
> live state, `examples/**/produced/` are fixtures). Proof 1 now emits a governed six-section run report and
> governed traces that pass their checks; every active/pilot runbook reference resolves to a v3 record, and
> `check:semantic_coverage` enforces exactly that. **B1 is resolved.** The AP repair runbook is explicitly
> deferred (`runnable: false`). **Remaining blockers: B3 (bounded resolver — the Tranche-2 blocker that
> gates any new operational proof) and B2 (AP-Polish substrate — Proof 2).** Updated verdict: **substantially
> complete for the governed public Polish pilot; two named blockers remain (B3 next).**

> **✅ TRANCHE 2 COMPLETION UPDATE (2026-07-12).** The bounded run resolver is homed:
> `contract:selected_control_set` + `contract:resolved_run_plan`; template-profile selection
> (`contract:template_profile` + `contract:template_profile_selection`) + the canonical
> `template_profile:page_anatomy_public_course_page`; `check:template_profile_structure` +
> `check:run_resolution` (the deterministic resolver + its self-test); and `docs/resolver-contract.md`.
> Proof 1's selection is now **resolver-produced** (produced `selected_control_set.yml` +
> `resolved_run_plan.yml`), every resolved object pinned to a real v3 record at a version, and its run
> report names them. **B3 is resolved.** The new-operational-proof gate stays **locked** — enforced by
> `check:semantic_coverage`, which also verifies B3's completion evidence so a status label alone cannot
> claim it; the resolver existing does **not** lift the gate. Updated verdict: **the reporting/trace/state
> spine and bounded resolution are complete; the sole remaining named blocker is B2 (AP-Polish substrate,
> Proof 2), which stays deferred/non-runnable pending its own tranche.**

> **✅ TRANCHE 3 COMPLETION UPDATE (2026-07-12).** The **invariant control floor** and the **control-profile
> model** are homed. Five canonical invariant controls (`control:boundary_public_private_lms`,
> `control:release_human_authority`, `control:source_authority_classification`,
> `control:accessibility_rendered_review`, `policy:narrative_charter_wins`, each `invariant: true`) plus the
> four **document-level invariants** — preserved as document rules and **cited** (not minted as fake controls)
> by the base profile's `requires_doc_rule`. The control-profile mechanism (`contract:control_profile`, the
> base profile `control_profile:base_invariant`, `check:control_profile_structure`, a `control_profiles/`
> record family, and bounded resolver `expand_profile` support) expands the requested profile's inheritance
> chain into a pinned `selected_control_set`, add/tighten-only and authority-safe. **Proof 1 now resolves the
> base floor**: 5 invariant-floor controls (boundary EXERCISED; release/source/accessibility/narrative honest
> `not_applicable`) + 2 operation controls, both shown in its run report; six new resolver negatives reject a
> missing invariant, removal through inheritance, a weakened boundary, settings overriding a control, a
> lowered human-reserved authority, and a bypass of the base profile. `check:semantic_coverage` now records
> **runtime safety and migration closure on separate axes** — Intake, Authoring, Assessment Production, and
> Release Review are runtime-safe yet `migration_closure: required`. **Remaining migration-required blocker
> for a new proof: B2 (AP-Polish substrate, Proof 2).** The new-operational-proof gate stays **locked**.
> Updated verdict: **the authority/run spine, bounded resolution, and the invariant control floor are
> complete; migration remains OPEN (partial) with the runtime-safe families still required for closure.**

> **✅ TRANCHE 4B2a COMPLETION UPDATE (2026-07-15).** The CORE **week-plan -> visual-plan -> public-page**
> Authoring chain is homed with execution deferred. Three contracts (`week_plan`, `visual_plan`,
> `public_course_page`); two pedagogy controls (`worked_examples_cognitive_load`,
> `multiple_representations_visual_reasoning`, advisory/reviewer); `runbook:authoring:author_week_slice`
> (**`runnable: false`**, resolver-rejected); four checks — `check:week_plan_structure`,
> `check:visual_plan_structure`, `check:public_page_structure` (blocking) and `check:week_visual_links`
> (**warn-only**, never gates); `docs/authoring-week-visual-model.md`. The public page **reuses** the existing
> page-anatomy profile (no duplicate). Negatives reject malformed week planning, not_needed without rationale,
> a required visual with no linked plan, mismatched/`source_without_output` visuals (advisory), missing page
> anatomy, missing/unsafe source basis, a missing nonvisual alternative, a page boundary leak, and selection of
> the runbook. `check:semantic_coverage` now separates **core week/page/visual (complete)**, **advanced
> visual-argument + full-course reports (required for 4B2b)**, and the **Authoring + Intake executors
> (runtime-deferred, `migration_closure: not_required`)**. **Remaining scope for Tranche 4B2b: the
> statistics-family visual-argument density/role rules, executable-claim evidence, and full-course visual
> summaries.** AP repair (B2), Release Review, and every new operational proof stay **locked**.

> **✅ TRANCHE 4B1 COMPLETION UPDATE (2026-07-15).** The public-course **structural Authoring foundation** and
> the public **assessment-outline seam** are homed with execution deferred. Four Authoring contracts (site
> shell, navigation, public syllabus stub, public assessment outline); two controls (course-site family
> profile, assessment-before-lessons); two Authoring runbooks (`author_course_shell`,
> `author_public_assessment_outline`) that are **`runnable: false`** and resolver-rejected; two template
> profiles (`site_layout`, `assessment_layout`); four read-only checks (`check:course_shell_structure`,
> `check:public_boundary_scan`, `check:public_assessment_outline_structure`, `check:accessibility_static_lint`)
> + `docs/authoring-model.md`. Negatives reject private/LMS content in the public shell, a private path on the
> render allow-list, missing nav/shell structure, a syllabus claiming sealed/release-authorized, item/key/
> point/date content in the outline, a template claiming authority, an assessment-layout carrying private item
> content, selection of either non-runnable Authoring runbook, and a public-outline claiming AP ownership.
> `check:semantic_coverage` marks the `authoring_shell_and_outline` slice **complete for migration closure**
> (backing + non-runnability verified) while keeping the broader **week/page/visual Authoring family + the
> Authoring executor required for Tranche 4B2**. **Remaining scope for Tranche 4B2: the week-plan, public-page,
> visual-plan, visual-argument, and full-course visual-summary families, plus the Authoring executor** (a
> shell/page generation engine). AP repair (B2), Release Review, and every new operational proof stay
> **locked**.

> **✅ TRANCHE 4A COMPLETION UPDATE (2026-07-15).** The **Intake front door** and the **source/security**
> obligations it depends on are homed as self-contained v3 records with **execution deferred**. Five intake
> contracts (`contract:course_brief`, `contract:course_charter`, `contract:derived_course_model`,
> `contract:production_strategy`, `contract:source_authority_map`); the `runbook:intake:intake_diagnose`
> front-door specification, **`runnable: false`** until a separately authorized Intake executor exists; four
> read-only checks with executables + synthetic fixtures — `check:course_brief_structure`,
> `check:derived_model_charter_consistency` (narrative-wins), `check:source_authority_map_structure`,
> `check:instruction_integrity_scan`; and `docs/intake-model.md` + `docs/security-model.md`. Negatives reject
> a missing syllabus, invented authorization, a charter/model contradiction, unknown-license public use,
> poisoned source instructions, and state self-escalation. `check:semantic_coverage` marks **intake,
> source-authority semantics, and instruction integrity complete for migration closure** (backing verified),
> while the broader **Authoring module (shell/weeks/pages/visual) remains required for closure** — migration
> stays OPEN with **10** runtime-safe-but-required families. **B2 (AP-Polish substrate)** and every new
> operational proof remain **locked**. **Remaining scope for Tranche 4B: the Authoring production substrate**
> (course shell + week/page/visual contracts, runbooks, and checks) and, separately, the Intake **executor**
> (a diagnosis engine) — both later, separately-authorized missions.

## Baselines reverified

- **v2** frozen at `8036db0` (tag `v2-frozen-baseline`); `validate_v2_integrity.py` → **exit 0**; tree clean. Read-only migration evidence only.
- **v3** at `5357a4a`; `validate_v3_bootstrap.py` → **exit 0** (41 files, 14 records, 1:1:1 at 5 checks); `validate_v3_proofs.py` → **exit 0** (cycle + 6 fail-closed negatives). Tree clean.

## Method: four kinds of coverage (the crux of Matt's concern)

The disposition manifest (`v2-to-v3-disposition.yml`) and `provenance.v3.yml` give **complete disposition + provenance coverage** — every v2 record is labelled and every v3 file is sourced. That is necessary but **not** semantic migration. This audit separates four coverage kinds and requires the higher ones where an *active* v3 record/proof depends on the meaning:

1. **Disposition coverage** — the manifest assigns a disposition. *(Complete.)*
2. **Doctrine coverage** — the meaning is stated in a v3 doc. *(Broad.)*
3. **Capability coverage** — a v3 record/executable actually governs/enforces it *from v3*. *(Partial.)*
4. **Operational-proof coverage** — a v3 proof exercises it. *(Only the public Polish path.)*

`reference_only`/`deferred` is judged **insufficient** wherever an active v3 record, runbook, or proof depends on that v2 meaning — because *every active v3 operation must be governed entirely from v3; frozen v2 is evidence, never live authority*.

---

## 1. Overall migration verdict

**PARTIAL — foundation is sound and the public Polish path is operationally proven, but the shared reporting/trace spine is not yet homed in v3.** Matt's concern is **validated**: disposition/provenance completeness was mistaken for semantic completeness. Concretely, a mechanical reference-resolution scan of the v3 canonical records finds exactly one un-homed reference — **`contract:run_report`**, declared `produces:` by *both* active repair runbooks (`polish_repair_authoring`, `polish_repair_assessment`) — and the **check-result trace** + **human-decision trace** that every Polish operation rides are referenced by `contract:polish_change_batch` fields yet have **no v3 schema, record, or check** (they exist only in frozen v2's `docs/trace-reporting.md`). The v3 Polish proof therefore *emits an ungoverned run report and an ungoverned check-result trace*.

Nothing in the migration is unsafe or wrong; the gap is **incompleteness of the reporting/trace/shared-control spine**, which is fine for Proof 1 (self-contained) but blocks generalized and AP-side Polish. Verdict: **safe to pause; one blocking tranche must land before further Polish.**

## 2. What is already COMPLETE (doctrine + capability + proof, governed from v3)

- **Authority + run governance** — `OPERATING_RULES.md` + `authority-model.md` (operating/domain ladders, human-reserved set, no self-escalation).
- **Vocabulary + run grammar** — `vocabulary.md` + `run-model.md`: `purpose: polish` (refine retired), the two-owner lane enum (refinement retired), and the reused `gate_status`/control-level/decision-authority vocabularies + the workflow enums distinct from `gate_status`. Bootstrap enforces the grammar.
- **The Polish public/Authoring path** — controls `policy:polish_*`, contracts `contract:polish_{workspace,findings_ledger,change_batch}` + `contract:course_page_anatomy`, runbooks `polish_{inspect,repair_authoring}`, the four checks, `polish_engine.py`, and **Proof 1** (real bounded write, byte-for-byte rollback, six fail-closed negatives).
- **The 1:1:1 checker-identity invariant** — enforced by the bootstrap over an obligation-driven set (now 5 checks), never count-driven.
- **Registry model** — `available_foundation.v3.yml` rebuilt (not copied); every canonical_path resolves.
- **Template *conformance*** — the v2 "selection-but-no-conformance" gap is closed for Proof 1 (`check:template_conformance`).

## 3. What was safely CONSOLIDATED (complete_by_consolidation)

- **Security / instruction-integrity doctrine** folded into `OPERATING_RULES` §4 + `authority-model` §4 (the *checker* is deferred — §4 below).
- **Control-model essentials** (levels, decision authority, `gate_status`) folded into `vocabulary.md`; the full `controls.md`/`contracts.md` model docs are not reproduced.
- **The "automation never certifies correctness" invariant** — enforced by `check_polish_change_batch` (a recheck `gate_status` may not be a human-reserved value); the verification/keying substrate stays with the AP module.
- **Owner-scope / path-level boundary** — inlined in `polish_engine.enforce_owner_scope` + `check_polish_change_batch` and proven by Proof 1's negatives (private-on-authoring, cross-owner).
- **Fail-closed rehearsal** — the v2 rehearsal harness is consolidated into the proof's six negatives for the Polish write path.
- **"Assessment Polish & Delivery" module name** merged into AP ownership; **`refine`/`refinement`** retired.

## 4. What can remain DEFERRED (non-blocking for further Polish)

Each is doctrine-present and not on the near-term Polish path; porting is obligation-driven, **not** wholesale:

- **Intake + the Authoring/AP module groundwork** — Polish repairs *existing* artifacts and needs no intake; only obligation-scoped artifact contracts (like `course_page_anatomy`) are added.
- **Accessibility (T4), source-authority (until T5 touches real sources), instruction-integrity checker (until external content is read)** — deferred until the tool family/op that needs them ships.
- **Release control + Release Review seam** — Polish never releases; whole-package/owner concern.
- **AP real production** (generator, verification/keying/rubrics, secure/student-final, PDF styles, **Delivery Preparation** under separate authorization) — the AP *module*, not the Polish AP *repair*.
- **Control profiles + generalized template-profile selection** — couple with the resolver; Proof 1 hard-coded selection.
- **Discovery + resumption (Proof 3)** — deferral is proven; resumption waits on the durable-state decision.

## 5. What BLOCKS further Polish implementation (incomplete_blocking)

| # | Blocking gap | Why it blocks | Active dependency |
|---|---|---|---|
| **B1** | **Reporting/trace spine has no v3 home** — `contract:run_report` (referenced by two active runbooks), `check:run_report_structure`, and the **check-result trace** + **human-decision trace** shapes. | Every Polish op ends in a run report and rides the check-result trace; `polish_change_batch` records `run_report_ref` + `conformance_evidence_ref`. These are governed only by frozen v2 / prose. | **Yes** — dangling `produces: contract:run_report`; Proof 1 emits an ungoverned report + trace. |
| **B2** | **AP-Polish repair substrate for Proof 2** — no AP artifact contract to repair, no synthetic private-safe fixture, no **content-level** boundary scan (keys/points inside a file, beyond path markers), no pagination/layout check, no named private-content-grant record. | The `polish_repair_assessment` runbook is active but has nothing to operate on and no content-boundary governance; Proof 2 cannot run. | **Yes** — `polish_repair_assessment` awaits substrate. |
| **B3** | **Selected control set + a bounded resolver** — Proof 1 hard-coded its tool/profile selection. | **Corrected classification: NONBLOCKING for the existing fixture pilot** (Proof 1 hard-codes selection) **but BLOCKING for migration completion and any NEW operational proof** — a real op must resolve selections and fail loud on unresolved/unauthorized. | **No active runtime dependency** (the pilot hard-codes); recorded as the **Tranche-2 migration blocker** that gates any new operational proof. |

**B3 classification tension, resolved.** B3 is *two* statements that must not be collapsed: (a) it is **nonblocking for the existing fixture pilot** — Proof 1 runs correctly with a hard-coded selection; and (b) it is **blocking for migration completion and for any new operational proof** — no real Polish operation may select/resolve tools or profiles until the bounded resolver exists. Tranche 1 therefore **records B3 as the next migration blocker and gates new operational proofs on it**, without building the resolver (out of Tranche-1 scope).

*(Also un-homed but folded into the above: durable-state location for produced Polish records — an `unclear_human_decision`, see §6.)*

## 6. Proof-1 dependency test (does Proof 1 rely on a missing / v2-only invariant?)

**Finding: Proof 1 does NOT execute against a missing invariant — it is self-contained and green — but the *runbook it realizes* and the *records it emits* lean on un-homed meanings.**

- **Runtime:** `validate_v3_proofs.py` imports only v3 modules (`polish_engine`, the four v3 checks); it reads **no** v2 file. Every invariant it exercises — owner-scope, preimage-hash gating, previewed diff, bounded rollback, `gate_status` guard, workflow-enum-vs-gate_status, no-fabricated-answer — is governed **from v3** (docs + the engine/checks). ✅
- **Governance seam:** the runbook `polish_repair_authoring` declares `produces: contract:run_report`, which **has no v3 record**; the proof writes `produced/run_report.md` and `produced/check_result_trace.yml`, which **no v3 check validates**. So Proof 1's *reporting/trace layer is doctrine-only*, and its runbook has a dangling reference. This is the precise sense in which "provenance-complete" ≠ "semantically complete."
- **`unclear_human_decision`:** Proof 1 persisted its durable records under `examples/…/produced/` (committed) rather than the doctrinal `_state/polish/` (gitignored). Which location governs durable Polish records — and thus resumption + observability — is unresolved.

## 7. The minimum migration-completion tranche (ordered)

**Tranche 1 — Reporting/trace spine (unblocks B1; prerequisite for ALL further Polish).**
Author, from v3, obligation-driven and 1:1:1: `contract:run_report` + `check:run_report_structure` (homing the dangling reference and governing the report every op emits); a concise `docs/trace-reporting.md` (the trace chain) + the **check-result trace** and **human-decision trace** shapes; and resolve the durable-record-location decision (`_state/polish/` vs committed `produced/`). Re-run Proof 1 so its report + trace are *governed*, not just emitted.

**Tranche 2 — Bounded selection/resolution (unblocks B3; generalizes Polish).**
A minimal `selected_control_set` + a per-operation bounded resolver (resolve the selected tools/profiles to real records at versions; fail loud on unresolved/unauthorized/human-reserved-claimed-automated), plus governed template-profile *selection* to pair with the existing conformance check. Optionally control profiles.

**Tranche 3 — AP-Polish repair substrate (unblocks B2 = the Proof 2 mission).**
An AP artifact contract (analogous to `course_page_anatomy`), a synthetic private-safe fixture, a named private-content-grant record, a content-level public/private boundary scan (keys never public), and a pagination/layout check — reusing `polish_engine`'s enforcement. This *is* the Proof 2 substrate; it must follow Tranche 1.

**Rationale for order:** Tranche 1 is referenced by active records and needed by every Polish op → first. Tranche 2 generalizes selection (Proof 1 hard-coded it). Tranche 3 is proof-specific and depends on 1. Bring only source-authority / accessibility / instruction-integrity checkers forward the moment a proof touches real sourced/external/accessible content.

## 8. Verdict, blocking gaps, tranche order (summary)

- **Verdict:** PARTIAL — foundation sound, public Polish path proven; the **reporting/trace/shared-control spine is disposition-and-doctrine-covered but not capability-homed in v3**. Safe to pause.
- **Blocking gaps:** **B1** reporting/trace spine (incl. `contract:run_report`); **B2** AP-Polish substrate (Proof 2); **B3** selection/resolution. Plus the durable-state-location `unclear_human_decision`.
- **Recommended tranche order:** **1 → 2 → 3** (reporting spine → selection/resolution → AP-Polish substrate).
- **Proof-1 test:** passes at runtime; its runbook + emitted report/trace lean on un-homed meanings (B1).

---

### Appendix — accounting, validation, boundaries

- **Accounting:** [`v2-v3-semantic-coverage.yml`](v2-v3-semantic-coverage.yml) records every v2 canonical record/executable/fixture **family** (authority, security, vocabulary/grammar, control-plane model + selected-control-set + resolver + registries, contracts/gates/trace/state/run-reports/human-decision-traces, boundary/source/accessibility/correctness/release/instruction-integrity, intake + Authoring, AP + verification/keying/rubrics/PDF-styles/Delivery-Prep, Polish, control/template profiles, checker/generator/template/fixture protection, Release Review + fail-closed rehearsal, retirements) with the nine required fields and one of the six statuses — grouped where the disposition and status are identical, no duplicates, no silent omissions.
- **Validation results:** v2 `validate_v2_integrity.py` exit 0; v3 `validate_v3_bootstrap.py` exit 0; v3 `validate_v3_proofs.py` exit 0 — all on the committed baselines, reverified this mission.
- **Boundaries honored:** v2 strictly read-only; no private-content inspection; no implementation/proof/code/checker/generator/profile/resolver/fixture created; no existing v3 record modified; Proof 2 not begun; nothing committed or pushed. These two audit files are the only additions; being audit artifacts outside the foundation set, they are intentionally **not** added to `provenance.v3.yml` (which the "do not modify existing v3 records" boundary forbids) — so a bootstrap run against the *working tree* would flag them as un-provenanced, which is expected and is **not** a regression of the committed foundation (unchanged and green).
