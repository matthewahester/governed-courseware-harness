# Release Review Model — curriculum-agent-v3

> The self-contained v3 home for the **Release Review seam** (Tranche 5D — the last migration family). Migrated
> (port_with_rewrite) from frozen v2's `release_review` runbook, QA / accessibility / release-checklist reports,
> release-gate reconciliation, and the human-decision / run-report obligations. Release Review **gathers and
> reconciles existing evidence** into a QA report, accessibility report, release checklist, human-decision
> traces, and an honest run report — while remaining **structurally incapable of releasing anything**. It
> performs no release, promotion, deploy, publish, seal, or LMS write; it edits no course content; it produces no
> Assessment Production; and it inspects no private item/key/rubric/secure/LMS/student content. It **reuses** the
> run-report / check-result-trace / human-decision-trace spine and the shared boundary core.

## 1. A lane-less review phase (namespace decision)

Release Review is a **`purpose: review`** phase — read-only verification/audit. v2 used `lane: shared`, which the
v3 two-owner model does not have (the owner lanes are exactly `authoring | assessment_production`). So the v3
home uses the **phase-namespace convention** (like `polish`): [`runbook:review:release_review`](../runbooks/review/release_review.yml)
— **`lane: none`** (lane-less; no production lane), **`authorization: draft`** (it prepares private release
evidence; **release is never a run authorization** — it is human-reserved), **`target_surface: private`**,
**`runnable: true`**. It reintroduces
no `shared` production lane and creates no `release` owner domain; Release Review **owns no course or assessment
artifact domain**.

## 2. The records (four reports + the package bundle)

| Home | Record | Check |
|---|---|---|
| package under review | [`contract:release_review_evidence_bundle`](../contracts/shared/release_review_evidence_bundle.yml) | [`check:release_review_evidence_bundle`](../checks/shared/release_review_evidence_bundle.yml) |
| QA evidence account | [`contract:qa_report`](../contracts/shared/qa_report.yml) | [`check:qa_report_structure`](../checks/shared/qa_report_structure.yml) |
| accessibility evidence + verdict | [`contract:accessibility_report`](../contracts/shared/accessibility_report.yml) | [`check:accessibility_report_structure`](../checks/shared/accessibility_report_structure.yml) |
| release checklist | [`contract:release_checklist`](../contracts/shared/release_checklist.yml) | [`check:release_checklist_structure`](../checks/shared/release_checklist_structure.yml) |
| cross-source reconciliation | — | [`check:release_gate_status_consistency`](../checks/shared/release_gate_status_consistency.yml) |

**Reused, not duplicated:** [`contract:run_report`](../contracts/shared/run_report.yml),
[`contract:check_result_trace`](../contracts/shared/check_result_trace.yml),
[`contract:human_decision_trace`](../contracts/shared/human_decision_trace.yml), and their checkers
(`check:run_report_structure`, `check:trace_evidence_structure`), plus `check:accessibility_static_lint` and
`check:public_boundary_scan`.

## 3. One release bar; three distinct status kinds

There is one release bar, owned by the invariant [`control:release_human_authority`](../controls/release/human_release_authority.yml)
(human-reserved). Release Review keeps three kinds of status **distinct** and never collapses them:

- **automated / structural evidence** — `passed_automated` where an automated condition passed (evidence only);
- **reviewer findings** — a reviewer's recorded finding;
- **human-reserved decisions** — the sign-offs.

A **clean automated suite may move a human-reserved gate only to `ready_for_human_review`; it may never produce
`passed_by_human`.** It reuses the existing gate-status vocabulary and adds no release-readiness ladder.

## 4. Required, separately reported evidence families

The QA report carries each family in a **separate** stream: public/private/LMS **boundary** integrity; **source
provenance** + public-use authority; **structural + render** evidence; **math/stat correctness** review;
**pedagogical acceptance**; **accessibility** evidence + assistive-technology review; **assessment security**
where private/LMS artifacts are involved; and **unresolved** issues / warnings / holds / deferred work. A required
family may not be omitted, and none of these human-reserved verdicts may be inferred from automated evidence:

- **source legality / public-use** is never inferred from citation, public availability, or an unknown/unverified license;
- **math/stat correctness** is never inferred from render, lint, generation, or computational reproduction;
- **verification evidence** is never treated as pedagogical or rubric acceptance;
- **accessibility conformance** is never established by static lint, render success, PDF layout, or alt-text presence — the verdict requires **both** a human review **and** an assistive-technology review.

## 5. The final release decision is human-reserved and un-fabricable

Final release requires a valid [`human_decision_trace`](../contracts/shared/human_decision_trace.yml) entry
(`decision_type: release`, `passed_by_human`) with a **decision_maker + scope + date**. **State, reports, check
results, profiles, delivery records, and prior outputs may not fabricate or inherit that decision.** The four
major sign-offs remain independently visible — **pedagogy; math/stat correctness; source legality/IP + public-use;
accessibility conformance (human + assistive-technology)** — and an ambiguous public/private/LMS or
assessment-security decision also stays human-reserved. In synthetic fixtures, a `passed_by_human` decision must
carry an **unmistakable non-production designation**.

## 6. Reference-only evidence; delivery is not publication

The evidence bundle identifies the package **by path/role/status + permitted metadata only**; Release Review gets
no general authorization to inspect private content, and private-content read is never inferred from review
authority. An AP/private artifact is never referenced as public or placed on a public/export surface. A referenced
Delivery-Preparation plan/manifest, student-final candidate, private-review PDF, or LMS-staging record is
**evidence only** — none may claim publication, release, deployment, or automatic `lms_ready`.

## 7. Reconciliation is evidence, not a release

`check:release_gate_status_consistency` reconciles the QA report, release checklist, and human-decision trace and
reports **drift only** — a `passed_automated` on a human-reserved gate, a gate blocked in one source but passed in
another, a final release decision set by automation or `passed_by_human` without a valid human-decision trace, a
QA report claiming `is_release`, or a synthetic `passed_by_human` lacking its non-production designation. A clean
reconciliation is `passed_automated` **evidence on the release control, never a release**. Checks remain evidence
only; they certify no correctness, accessibility, student-final readiness, LMS readiness, or release.

## 8. Historical semantic closure and current operational state

The paragraph that follows is a historical semantic-tranche statement. It records the then-current closure
scope and locked operational-proof condition; it does not describe the current executor inventory or revise
any historical audit verdict.

Semantic coverage now reports **no family required** for migration closure — every retained v2 obligation
(Intake, Authoring, Assessment Production, verification/keying, secure/student-final/companion/delivery,
PDF-style/pagination, and the Release Review seam) is homed. But **migration completion is not declared here**:
the **new-operational-proof gate stays LOCKED**, and unlocking it requires the separate **final
migration-completeness audit** plus **Matt's explicit authorization** (per `migration_gates.unlock_requires`).
The Release Review **executor** (and autonomous Authoring/Intake/AP/render/delivery executors) are separate,
runtime-deferred missions — not migration-closure blockers.

The current operational source of truth is
[`operational-migration-status.yml`](../migration/operational-migration-status.yml). It distinguishes
resolver-selectable/operator-guided runbooks from bounded autonomous executors. The current v3 tree has
bounded executors for explicit-brief intake diagnosis, draft Authoring records/source generation, a separate
local Quarto candidate render with code execution disabled, and AP's authorized private key-free
student-drafts core. Their receipts retain resolved control/run-plan evidence and run reports; none performs a
release, deployment, publication, LMS write, or human sign-off.

Release Review remains `operator_guided`, and verification/keying, secure variants, student-final, instructor
companion, PDF/render beyond the bounded local candidate render, delivery, LMS, and release remain separately
gated or deferred. A passing executor check is not an operational-release verdict; current audit status and
any later human decision must be read from the current migration records rather than inferred from this
historical semantic-closure discussion.
