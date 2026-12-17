# Operator start — governed-courseware-harness, v0.1

> Non-authoritative (`README.md`). This page orients an operator to what the harness can **actually do
> today** and what it deliberately cannot. It repeats no authority; `OPERATING_RULES.md` governs.

## What the harness is right now

A **human-governed control plane**. Its three normal drafting workflows (Course Draft; Assessment Draft
and Assessment Program; Weekly Instructor Guide and Instructor Guide Program) each turn one plan, once a
named human approves it, into a local draft course site, a private key-free assessment PDF, or a private
weekly instructor guide; they need no grant beyond that one recorded approval. Beside them are the bounded
**Intake**, **Authoring** and **Release Review** runbooks, the **bounded resolver**, and the **interactive
Polish Toolkit**. Nothing here can release, deploy, or write to an LMS. The private Assessment Production
runbooks (for existing private material), verification, delivery, and secure/student-final runbooks are
active, resolver-selectable, operator-guided procedures that still require their named private-operation
grants.

Polish **owns no domain**. Every Polish write channels through exactly one existing owner
(`lane: authoring` or `lane: assessment_production`); a read-only inspection carries no lane. Nothing here
lets Polish become a third owner, and nothing lets a check, a report, or a state file certify a
human-reserved decision (`docs/authority-model.md` §3).

## The four verbs

Polish interaction orients around four actions (an interface concept over the run grammar, not a new
authority — `docs/polish-change-authorization-model.md` §8). The drafting workflows use their own explicit
commands instead (plan, approve, produce, revise, render), each described in its model document under
`docs/`:

| Verb | What it does | Writes? |
|---|---|---|
| **Inspect** | read-only examination of existing artifacts | no |
| **Prepare** | findings + a previewed proposed change (a canonical `_state` postimage); the artifact root is untouched | no (artifact root untouched) |
| **Apply** | write **one approved, preview-bound** change set into the **live artifact-root working tree** | yes — under a preview-bound authorization |
| **Commit / Publish / Deploy** | commit, publish, deploy, release, LMS | **not** part of Apply; separately governed, human-reserved |

## What you can do today

- **Draft course materials** — the three normal drafting workflows, through `scripts/authoring_cli.py`
  (Course Draft, Weekly Instructor Guide, Instructor Guide Program) and
  `scripts/assessment_production_cli.py` (Assessment Draft, Assessment Program). Each one plans, stops for
  one recorded human approval, then produces local or private draft output. The handbook has no behavior
  page for them: start with `docs/instructor-walkthrough.md`, then the model documents in `docs/`.

Each capability below has a source-linked behavior page under `behaviors/`.

- **Resolve an operation** — turn one explicitly requested operation into a version-pinned selected control
  set + resolved run plan, failing loud on anything unsafe. The runbook-driven runtimes (authoring,
  Assessment Production and Polish) resolve through it; kernels such as Course Draft pin their own profile
  records. → `behaviors/bounded-resolution.md`
- **Course Review** — inspect one course's pages against its **own** declarative course-family profile
  (Format and Course Consistency). Read-only: it has no writable scope and `preview`/`approve`/`apply`
  **fail closed** on it. → `behaviors/course-review.md`
- **Curriculum Sweep** — a read-only pass over the public-course **portfolio** (first vertical: Course Shell
  and Profile Health), iterating the authoritative portfolio registry and **writing nothing, ever**. →
  `behaviors/curriculum-sweep.md`
- **Accessibility Readiness** — inspect one course's **public Markdown/Quarto page source** against a
  selected, **active** artifact accessibility profile for a named WCAG target, and prepare typed
  accessibility **evidence**. Requires an operation request plus a resolver request; runs only against a
  profile a **recorded human technical-target selection** activated. Genuinely **lane-less**: its output
  surface is `private` (findings/state under `_state/`), declared separately from the `public` surface it
  inspects, and `preview`/`approve`/`apply` **fail closed** on it. Link-purpose and media-caption reviews are
  prepared for a human and **satisfied only by** a human. It caps at `ready_for_human_review` and reaches
  **no accessibility-conformance verdict** — that stays human-reserved in
  `control:accessibility_rendered_review`, which needs both a human and an assistive-technology review. →
  `behaviors/accessibility-readiness.md`
- **Prepare / Apply a repair** — the preview-bound change-set authorization and the live artifact-root
  write path: `approve --by "<human>" --response "<their words>"` (the human's literal answer, never
  assumed), exact-preview digest binding, atomic write, exact-byte rollback.
  → `behaviors/prepare-apply.md`
- **Close a finding on evidence** — the typed repair-closure chain (handoff → apply → trusted check
  dispatch → receipt → append-only episode → reconciled closure). → `behaviors/closure.md`
- **Reinspect a superseded operation** — carry a historically valid, read-only inspection forward under
  today's controls by inspecting again, rather than losing it. → `behaviors/reinspection.md`
- **Validate the harness** — the canonical suite (`validate_v3_suite.py`) runs every validator and record
  self-test and asserts its own governance-obligation model. A clean run is **evidence, not
  certification**. → `behaviors/canonical-validation.md`

## Where the surfaces live

- **Operator interface:** `scripts/polish_cli.py` (the four verbs plus `inspect`, `prepare`/`preview`,
  `approve`, `apply`, `recheck`, `rollback`, `reinspect`, `closure`, `report`, `resume`). The exact
  subcommand map is in `behaviors/prepare-apply.md`.
- **The bounded resolver:** `scripts/polish_resolver.py` (its `--self-test` **is** `check:run_resolution`).
- **Read-only inspections:** `scripts/polish_format_consistency.py` (Course Review),
  `scripts/polish_curriculum_sweep.py` (Curriculum Sweep),
  `scripts/polish_accessibility_readiness.py` (Accessibility Readiness). Each is opened from a file-supplied
  request with `open --spec <request>.yml --state <run>`, which dispatches on the request's `entry_type`; none
  of them has a writable scope or a write-authorization path.
- **Closure / reinspection engines:** `scripts/polish_closure.py`, `scripts/polish_supersession.py`,
  `scripts/polish_reinspect.py`.
- **Live durable state:** `_state/polish/<course>/…` — git-ignored; a resumed operation reads it first
  (`docs/state-model.md`). Committed `examples/**/produced/` records are **synthetic** expected-output
  fixtures, not live state.

## Validating

- `.venv\Scripts\python scripts\validate_v3_suite.py` (or any Python 3.12 or later with the pinned requirements) — the **canonical suite**. Run it in the working tree (**live**) and
  from a `git archive` export (**cold**); both must be clean. In a cold export the one v2-dependent tool
  (`verify_inventory_hashes.py`) is reported **N/A**, never OK.
- `.venv\Scripts\python scripts\validate_v3_bootstrap.py` — the read-only bootstrap integrity check alone; must exit 0.
- A clean suite means the harness's own records are coherent and its fail-closed paths still fail closed.
  It does **not** mean any course is correct, any mathematics is right, any accessibility conforms, any
  source is licensed, or anything is releasable.

## Status and limits (honest)

- **The proof ceiling is frozen at three** (`public_course_repair`, `polish_discovery_resumption`,
  `ap_polish_proof_2`). The `AUTHORIZED_PROOFS` constant fails closed above it; there is no fourth proof.
- **Operator-guided modules (status reference only).** Private Assessment Production, verification,
  delivery, and secure/student-final runbooks are `runnable: true` + `active` and resolver-selectable only
  with their compatible private operation and named grant. They do not imply an autonomous executor. Intake,
  Authoring, and Release Review likewise obey their declared boundaries and human-reserved gates.
- **One open drift, left explicitly unresolved** (the handbook records it; it does not fix it): the
  **migration proof-gate** disagreement — `migration/v2-v3-semantic-coverage.yml` records the gate
  *unlocked* (three proofs) while `migration/SEMANTIC-MIGRATION-CLOSURE.md` still says *locked* (one
  proof, human authorization "not yet given"); its gate and proof-set lines now sit under a heading that calls
  them a historical closure baseline, and the "not yet given" line under a separate human-authorization
  heading. Reconciling touches an authorization state and is a human decision. →
  `behaviors/canonical-validation.md`. (The resolver-inheritance wording drift it also recorded was
  reconciled in `docs/resolver-contract.md` on 2026-08-01. → `behaviors/bounded-resolution.md`)
- **Private-assessment Polish** is real only under a **separate, named** private-content grant; the
  foundation and its proofs use synthetic / private-safe fixtures.
