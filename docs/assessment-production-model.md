# Assessment Production — Core Model — curriculum-agent-v3

> The self-contained semantic home for the **Assessment Production (AP) core**. Migrated (port_with_rewrite)
> from frozen v2 `runbooks/assessment/assessment_production_private.yml` + `contracts/assessment/*`. AP
> includes an **active, resolver-selectable, operator-guided procedure** and one separately named,
> bounded autonomous private-drafts core. Its named `produce_private` grant and all private/release boundaries
> remain mandatory. The separate synthetic private-review render vertical now consumes one resolver-pinned
> PDF-style profile over the one fixed key-free fixture only; it adds no real-assessment rendering, student-final,
> verification, key, rubric, secure-variant, delivery, or LMS semantics. It has bounded synthetic executor
> evidence only; it is not a complete operational proof for the
> broader AP verticals. It **reuses** the shared control model
> ([`control-model.md`](control-model.md)) and the one shared boundary core ([`boundary-model.md`](boundary-model.md)).


> **Status update (2026-08-10): a NORMAL Assessment Draft workflow exists.** The Assessment Draft kernel v0.1
> ([`assessment-draft-model.md`](assessment-draft-model.md); `runbook:assessment_production:assessment_draft`;
> `assessment_production_cli.py draft-plan / draft-approve / draft-produce / draft-revise / draft-render`)
> turns a colloquial request and public course sources into ONE plain-language approval question and ONE private,
> key-free XeLaTeX/Times PDF preview, with standing defaults resolved from an immutable decision epoch. It is
> ADDITIVE: the private-drafts core and the synthetic-only review renderer below are unchanged, and keys,
> scoring, verification, secure variants, student-final, delivery, LMS, and release remain outside it.
> The additive response-presentation v0.2 successor (2026-08-13) adds successor profile records and a
> successor epoch beside the untouched v0.1 ones: the page titles itself with course label, assessment
> title, and term; where students write (on the handout, or on separate paper with compact spacing, no
> working areas, and one printed instruction) is an explicit resolved plan choice the intake previews;
> and plans approved under the pre-v0.2 epoch keep their recorded shape, digest, and approval unchanged
> ([`assessment-draft-model.md`](assessment-draft-model.md), section 5a).
> The additive concise-directions v0.3 successor (2026-08-14) shortens the separate-paper problem set's
> compiler-owned instruction to one sentence and holds authored directions to one concise paragraph,
> under a new epoch pairing the v0.3 anatomy with the unchanged v0.2 appearance; and the governed
> revision moves (displacement, rollback, interrupted-revision restoration) run through one
> assessment-owned seam that repairs the Drive-stamped ReadOnly attribute on exactly the source root,
> so same-plan revision works on Drive-mirrored folders without manual attribute clearing
> ([`assessment-draft-model.md`](assessment-draft-model.md), sections 5b and 8).

> **Status update (2026-08-16): the COURSE-PROGRAM workflow exists — Assessment Program kernel
> v0.1.** The Assessment Program kernel
> ([`assessment-program-model.md`](assessment-program-model.md);
> `runbook:assessment_production:assessment_program`; `assessment_production_cli.py program-plan /
> program-approve / program-produce`) is the RATIFIED normal whole-course path: Matt Hester
> ratified it in-session on 2026-08-18. That ratification settles what the path is; it does not
> authorize integration or a real-course run. The operator interface offers
> it first, ahead of the one-assessment draft-* path and the two earlier specialized paths, but
> that ordering is presentation only: it is selected by an operator running the explicit
> program-* commands, no intent router exists, and nothing reaches it automatically.
> What it does: it byte-binds and deterministically reads the OFFICIAL syllabus
> (extraction digest-bound; every declared family fact verified by verbatim quote), expands the
> declared families against the quote-evidenced calendar into a complete artifact inventory
> (produce / hold-with-reason / defer-with-reason — nothing silently dropped), resolves one child
> Assessment Draft plan per produced artifact through the ESTABLISHED single-document path — whose
> renderer and lifecycle are reused unchanged while its grammar and approval vocabulary were
> extended additively — and binds it by digest, asks ONE plain-language question, and — after the named human answers —
> records per-document child approvals strictly as PROJECTIONS of that one recorded decision and
> produces every child into one private package whose manifest reconciles planned == produced +
> held + deferred exactly. The single-document draft-* path is unchanged and remains the
> one-assessment path, offered second. A dedicated exit-ticket document family and a deliberate
> short-sitting quiz anatomy (two structures, one quiz_exam plan family) arrive with it, under a
> successor standing epoch (2026-08-16) beside the untouched earlier three, whose recorded
> four-family pairings stay recognized by exact path-and-digest. It is ADDITIVE: keys, scoring,
> verification, secure variants, student-final, delivery, LMS, and release remain outside it,
> and program-level revision is not implemented — a materially changed program is a new plan, a
> fresh approval, and a new target. The retained course-level doctrine (ecology, deep practice,
> coverage binding, package accounting) is reconciled through a deterministic projection rather
> than duplicated, and assessment validity is DELIBERATELY NOT PERFORMED here — it needs a
> reviewer's reading of a rendered assessment, so it is declared intentionally_absent with a
> substantive rationale and is never recorded as a pass, until a reviewer vertical supplies
> rendered-semantic-review evidence. All evidence is synthetic; NO real course program has been
> run, and authorizing the first real run remains a separate decision with Matt.

> **Status update (2026-08-20): the ratified visual-stimulus contract v0.2 is the SOLE STANDING
> visual arrangement.** Matt Hester decided explicitly in session on 2026-08-20 (recorded in the
> standing-default epoch
> [`../decisions/assessment_production/assessment_draft_default_epoch.2026-08-20.yml`](../decisions/assessment_production/assessment_draft_default_epoch.2026-08-20.yml)
> and the repointed current-default selector; mission
> CURR-ASSESSMENT-VISUAL-STIMULUS-STANDING-DEFAULT-V01-001) that every newly resolved Assessment
> Draft and Assessment Program plan inherits the ratified contract pair — the technical proposal
> and the separate 2026-08-19 owner activation, each bound by exact path and SHA-256 — before
> final validation and identity calculation. A new plan cannot opt out by omission, null, an
> empty mapping, or a replaced pair; an identical explicit declaration resolves to the same
> plan; the arrangement stays construct-driven (zero figures under a `none` commitment with no
> display demand is legitimate); and a newly resolved program records the exact epoch it
> measured and threads it into every child, so repointing the selector can never invalidate an
> approved program. The intervening real-course fact is recorded plainly: the FIRST real
> Assessment Program run (MATH 21003 Fall 2026) was separately approved in-session and produced
> on 2026-08-18, before this standing selection; that produced program and every other plan
> recorded under the four pre-visual epochs — recognized only by exact path-and-digest —
> validate, re-measure, and recompose byte-for-byte exactly as recorded. Standing selection
> approves no plan, authorizes no run, revises no Fall 2026 assessment, authorizes no
> generator, and certifies nothing.

> **Status update (2026-09-02): a PROPOSED, DORMANT existing-governed-source successor exists
> for the Assessment Draft path.** Mission CURR-ASSESSMENT-DRAFT-EXISTING-SOURCE-ORIGIN-V01-002
> built the mechanics through which a plan MAY carry one optional closed `content_origin` block
> that carries an EXISTING governed draft's content forward under a NEW plan, changed only within
> the closed vocabulary plan_binding / document_language / figure_alt_text
> ([`assessment-draft-model.md`](assessment-draft-model.md), "The existing-governed-source
> successor"). The authority carrier is a human-supplied
> [`contract:private_content_access_grant`](../contracts/assessment_production/private_content_access_grant.yml)
> FILE — advanced additively to 0.2.0 (optional dated, sourced, recorded, revocable form, and a
> strict file-record validation entry point beside the untouched inline AP-core acceptance) —
> validated before any prior record is read; the plan binds it by digest and may never carry
> authority fields of its own. Every real plan carrying the block REFUSES: the proposal record
> ([`../decisions/assessment_production/assessment_draft_existing_source_contract_v01_proposal.yml`](../decisions/assessment_production/assessment_draft_existing_source_contract_v01_proposal.yml))
> is `proposed`, no activation record exists, no grant exists, and no plan is approved. Ordinary
> plans, summaries, receipts, and packages are byte-identical; the approval contract, question,
> covers list, and denial keys are untouched; all evidence is synthetic; and the four verbs still
> stop at **Prepare**.

> **Status update (2026-11-01): a read-only `source-check` command exists.** Mission
> CURR-ASSESSMENT-FORMULAS-WORDING-V01-001 added `assessment_production_cli.py source-check --plan
> <prepared plan> --source <content> --input-root <root>`, offered with the one-assessment draft-*
> commands. The plan is a prepared plan (a resolved single-assessment plan, or a resolved Assessment
> Program child). The command makes exactly the calls draft creation makes before any page is set: it
> validates the plan, re-resolves it against the current records (a plan that no longer re-resolves
> refuses, as production does), and runs the kernel's own source validation with the semantic grammar
> exactly when the plan's appearance renders tagged. It prints a plain verdict and, where the document
> structure sets wording budgets (the problem-set v0.5 record, and v0.6, the standing problem-set
> structure since 2026-11-02; [`assessment-draft-model.md`](assessment-draft-model.md)), the wording
> measures and warnings. It
> exits 0 on a valid source, even with warnings, and 2 on a refusal, printing the measures before the
> refusal when they can be taken. **It writes nothing anywhere**: no draft, no state, no working
> folder, no approval history, and it asks nobody to approve anything. A valid source does not mean
> the page will pass its layout checks, which run only when the draft is created.

## 1. AP is explicit and private by construction

AP is invoked **only** under an explicit `produce_private` authorization; its default posture is **held**
(nothing is produced without that authorization). It is **private by construction** — the whole package tree
is off every public render/export surface. It **consumes** the Authoring-owned public assessment outline
([`contract:assessment_plan_public_outline`](../contracts/authoring/assessment_plan_public_outline.yml)) as a
planning input and **never owns** it.

## 2. Content access is separate from write authorization (read ≠ write)

A [`contract:private_content_access_grant`](../contracts/assessment_production/private_content_access_grant.yml)
names the private **material** (by path/role/status), the declared private-root identity and canonical-root fingerprint, and the **purpose** a run may read it for — a
human-granted permission that is **distinct from** any write authorization. `produce_private` is a *write*
authorization; it never implies private-content *read*. [`check:ap_access_grant`](../checks/assessment_production/ap_access_grant.yml)
decides this by **reusing the shared boundary core** (`surface_decision`), so the access model cannot drift
from the boundary model. AP content must stay within the named material; neither state nor a write
authorization may synthesize the grant.

At executor ingress, the request carries the named grant inline and the runtime validates it against the
declared private root and canonical fingerprint before it reads anything. A completed package retains only
grant/root linkage evidence. It is not a source of authority: for standalone validation of any package with
nonempty `private_reads`, the caller must supply an **out-of-package trusted named grant record** and the
declared private root. The bounded checker compares the package evidence to those supplied inputs; it never
accepts a package, receipt, production plan, or `access_grant_ref` as self-authentication and does not inspect
private content.

## 3. The AP core records

| Home | Record |
|---|---|
| production plan | [`contract:ap_production_plan`](../contracts/assessment_production/ap_production_plan.yml) |
| private-content access grant | [`contract:private_content_access_grant`](../contracts/assessment_production/private_content_access_grant.yml) |
| assessment production card | [`contract:assessment_production_card`](../contracts/assessment_production/assessment_production_card.yml) |
| key-free student draft | [`contract:ap_student_draft`](../contracts/assessment_production/ap_student_draft.yml) |
| private package inventory/manifest | [`contract:ap_package_manifest`](../contracts/assessment_production/ap_package_manifest.yml) |
| package-level review checklist | [`contract:ap_package_review_checklist`](../contracts/assessment_production/ap_package_review_checklist.yml) |
| private-package contract | [`contract:ap_private_package`](../contracts/assessment_production/ap_private_package.yml) |
| AP private-production runbook | [`runbook:assessment_production:produce_private_package`](../runbooks/assessment_production/produce_private_package.yml) (**active, operator-guided**) |
| bounded private-drafts executor | [`runbook:assessment_production:produce_private_drafts_core`](../runbooks/assessment_production/produce_private_drafts_core.yml) + [`assessment_production_cli.py`](../scripts/assessment_production_cli.py) (**explicit roots; key-free drafts only**) |
| synthetic private-review render | [`runbook:assessment_production:render_synthetic_private_review_pdf`](../runbooks/assessment_production/render_synthetic_private_review_pdf.yml) + [`contract:assessment_private_review_render_receipt`](../contracts/assessment_production/assessment_private_review_render_receipt.yml) (**fixed synthetic body; resolver-pinned page style only**) |

## 4. PRODUCE / HOLD accounting — a declared hold is complete; a silent gap is a failure

Every planned card is **produced** or **reason-coded held/deferred**. The manifest keeps produced / held /
deferred **distinct**; every produced card is present in the inventory with a member; every hold/deferral
carries a **reason code**. A planned card that is neither produced nor reason-coded held/deferred is a
**silent gap** — a failure. **Every unverified numeric/model answer is HELD with a reason**, never emitted
into a student draft and never silently omitted (verification is Tranche 5C). Enforced by
[`check:ap_package_structure`](../checks/assessment_production/ap_package_structure.yml).

## 5. The private boundary — reuses the one shared core

The whole AP tree stays off every public/render/export surface (`render_excluded`, a private `package_root`).
A student draft is **key-free**: no answer key, correct answer, worked solution, rubric, point value, due
date, secure variant, or LMS mechanic. Item-bank material is **referenced by path/role/status, never copied**.
[`check:ap_private_boundary`](../checks/assessment_production/ap_private_boundary.yml) **reuses** the shared
boundary lexicons + `surface_decision` (`_boundary_terms.py`) — there is **no AP-only competing taxonomy**.

## 6. Checks are evidence — never certification

The AP checks establish **structure, accounting, boundary, and status honesty** only. The repository's
validator fixtures are marked synthetic and key-free; they neither inspect nor create real private assessment
content. A real bounded run may read an existing private file only after the request names that exact path and
a matching named grant binds it to the declared private root. Checks do not infer or synthesize that access.
For a completed private-read package, standalone runtime validation receives the trusted grant/root externally
and validates the package's evidence against them without opening the named private material. It certifies no
assessment validity, difficulty, pedagogy, **correctness**, security, accessibility, or release. Correctness
stays a distinct `correctness_control` type (human-reserved), retained in the control model with its verification
substrate deferred to Tranche 5C.

## 7. Bounded executor and what stays deferred

[`assessment_production_cli.py`](../scripts/assessment_production_cli.py) implements only the initial
private-drafts vertical: exact named-human `produce_private`, explicit `private_reads` (including an explicit
empty list when no existing private material is read), a matching named grant and private-root
identity/fingerprint before any existing private material is read, and key-free student drafts. Student-visible
card/prompt identifiers are opaque ordinals, holds are controlled reason codes, and raw HTML plus
presentation/link/layout TeX is refused rather than treated as safe text.

The command writes only a new `assessment_production/<safe-package-id>` package beneath the explicit target
root, after disjoint-root, path-token, symlink, and detectable-public-project-marker checks. It writes cards,
drafts, manifest/accounting, a neutral checklist, `selected_control_set.yml`, `resolved_run_plan.yml`, a
six-section `run_report.md`, and the runtime receipt in one staged transaction. A neutral directory name alone
does not certify that a target is private; the operator must select an actually private target root. The frozen
v2 generator is behavioral reference only and is never imported or executed.

The runtime's inline grant is an ingress authorization check, not a package-check shortcut. A subsequent
standalone check of a package declaring private reads needs the caller's external trusted grant/root inputs to
validate the retained identity, fingerprint, named material, and grant reference evidence. It does not use that
validation path to inspect private content.

[`validate_v3_assessment_runtime.py`](../scripts/validate_v3_assessment_runtime.py) uses marked synthetic
inputs to prove happy-path generation and boundary, grant, leakage, accounting, target, and cleanup refusals.
It neither reads nor creates real private assessment content during validation.

The **verification / keying / rubric** substrate (answer keys, worked solutions, scored rubrics, the
verification record → key-audit-trail model) is now homed as **Tranche 5C1** —
[`verification-keying-model.md`](verification-keying-model.md) — and is a **separate capability**, not a
prerequisite for the AP core's honestly-held key-free drafts. Secure **variants**, **student-final** output, the
**instructor companion**, and **Delivery Preparation** are now homed as **Tranche 5C2a** —
[`secure-delivery-model.md`](secure-delivery-model.md). The fixed synthetic PDF-style/pagination fixture now has
its own resolver-bound runtime seam, but real assessment **PDF/render** plus **LMS** work remain deferred.
Verification/keying, secure variants, student-final, instructor companion, real-content PDF/render, delivery,
LMS, and release remain separately gated or operator-guided; the bounded private-drafts executor does not
implement them. Release Review remains its own tranche. Synthetic executor evidence is intentionally narrower
than a real-course assessment, security, acceptance, or release proof.
