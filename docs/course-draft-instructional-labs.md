# Course Draft instructional labs (curriculum-agent-v3)

> **Status: active for ordinary Course Draft plans since 2026-09-26.** Implemented under mission
> CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-001 (2026-09-25), corrected under CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-002
> (2026-09-25: rerender profile bindings, page-link targets, suite registration, strict CSV quoting), and
> validated on synthetic fixtures only. The proposal
> record is [`../decisions/authoring/course_draft_instructional_lab_v01_proposal.yml`](../decisions/authoring/course_draft_instructional_lab_v01_proposal.yml).
> Matt Hester accepted the reviewed design on 2026-09-26 and activated the family the same day by his owner record
> [`../decisions/authoring/course_draft_instructional_lab_activation.yml`](../decisions/authoring/course_draft_instructional_lab_activation.yml)
> (mission CURR-OFFERING-LAB-INTEGRATION-ACTIVATION-V01-001), which binds the proposal by digest. A plan may now
> declare the family; each real course that does still takes its own plan and its one approval. The evidence is
> synthetic: no real course has produced a lab.

## 1. What the family is, and what it is not

`instructional_labs` is ONE narrowly scoped Course Draft family for **public, ungraded** learning activities,
demonstrations, practice, and reproducible student work, owned by **Authoring** inside the Course Draft
kernel. It keeps the kernel's division of labor: the model authors complete lab pages and student files, the
harness constrains, verifies, stages byte-preserved, and renders with execution disabled.

It is not the general lab/workshop page family. The open weekly-taxonomy question
`lab_workshop_page_family_is_unhomed` (in
[`weekly_course_profile_ratification.yml`](../decisions/authoring/weekly_course_profile_ratification.yml),
unchanged) stays open, and every other lab/workshop-shaped family id — `labs`, `lab_workshop`,
`workshops`, `instructional_lab`, a differently cased spelling — still stops at
`needs_owner_decision_unhomed_artifact_family`. Assessment Production keeps graded prompts, rubrics, points,
deadlines, submission contracts, keys, solutions, and secure material; the family refuses graded-material
names and applies the shared private/graded lexicon to every lab string, page, and download.

## 2. Three course shapes, one lifecycle

| Shape | Unit families | Pages | Navigation |
|---|---|---|---|
| notes only | `[weekly_notes]` everywhere | notes | unchanged: every notes-only plan resolves, summarizes, approves, stages, recognizes and rerenders byte-identically to before (proved against the accepted 45167f9) |
| lab-led | `[instructional_labs]` | one **primary** lab per unit, no notes wrapper | Labs + Resources; no Notes section, no notes scaffold |
| mixed | notes everywhere, `[weekly_notes, instructional_labs]` on the chosen units | notes, plus a **companion** lab for those units | Notes + Labs + Resources |

The syllabus and explicit curation decide where labs belong: no labs by discipline, no weekly lab requirement,
no standing default. The existing plan, the one plain-language approval, the bundle, the receipt, idempotent
recognition, bounded revision, exact recovery, and rerender are the same lifecycle; the lab family adds
optional blocks to them and nothing else.

## 3. The gate: synthetic evaluation versus activation

The kernel reads an admitting authority from exactly two fixed paths (one closed schema,
`course_draft_instructional_lab_authority`, owned by `check:course_draft_instructional_lab`):

- `decisions/authoring/course_draft_instructional_lab_activation.yml` — **ordinary activation**, the owner's
  record: a named human, an explicit in-session decision, status ratified, the proposal bound by path and
  SHA-256, and every negative-authority flag false. **Instantiated on 2026-09-26** as Matt Hester's activation
  for ordinary Course Draft plans; it stands in the committed repository and is read first.
- `decisions/authoring/course_draft_instructional_lab_synthetic_evaluation.yml` — **synthetic evaluation**:
  claims no human decision, admits only exact (syllabus digest, `SYN-` course id) pairs of committed synthetic
  fixtures. **Absent from the committed repository**; its source is the fixture
  `examples/course_draft_lab_fixtures/authority/synthetic_evaluation.yml`, which the lab validator copies into
  its own disposable repository mirror only.

An owner activation, when present, is read first and must validate; an invalid one refuses outright and never
falls through to synthetic authority. The resolved plan binds the admitting record, the proposal, the lab
baseline, and the site presentation by path and digest, so a changed, withdrawn, or swapped one is drift at
production, revision, and rerender. Production and revision catch it by re-resolving the plan. A rerender
re-reads the authority and the proposal, and re-resolves the lab baseline and the site presentation its receipt
pins with the kernel's own typed resolution, comparing each with the receipt's digest and the approved plan's
record path. A comment-only edit, a withdrawal, a same-id/version substitute, or a relocated copy of either
refuses before the rerender attempt begins, with no preview change and no history event; restoring the exact
bytes restores the rerender. Notes-only rerender is unchanged. There is no CLI flag, function parameter, or
environment switch that relabels work as synthetic.

## 4. The plan

A plan that declares the family carries an `instructional_labs` block (closed grammar):

- `baseline` — `{profile, version}`, the explicit lab-baseline selection
  (`control_profile:course_draft_instructional_lab_baseline@0.1.0`); never a default;
- `labs` — at most one per unit: `unit_id`, `role` (`primary`/`companion`, consistent with the unit's
  families), `title`, `purpose`, `basis` (`syllabus`/`curation`) and `basis_note`, `workload`, `setup` (closed:
  none, browser, r, quarto, latex, spreadsheet), `demonstration` (`expected`, or `not_planned` with
  `demonstration_reason`), the `downloads` inventory (`name`, `role`, `purpose`), and optional `adjusted`
  targets with `adjustment_reason`.

The resolver adds `capability` (the proposal), `authority`, the resolved lab `scope`, and plain
`qualifications`. A declared scope that differs from what the baseline and recorded adjustments resolve to
refuses as silent weakening. The plain-language summary shows the note/lab inventory, each lab's purpose,
basis, workload, setup, files and deviations, the lab depth, and — under synthetic evaluation — a qualification
saying so. It still asks exactly one question.

A lab plan must select a presentation with a navigation section for the lab family; the standing presentation's
`labs` section belongs to the unhomed family and is never borrowed. The candidate
`template_profile:site_layout_course_family_instructional_labs@0.1.0` is the standing shell with its stylesheet
unchanged, Notes conditional on `weekly_notes`, Labs conditional on `instructional_labs`, and
`requires_family: instructional_labs`, so a notes-only plan cannot select it.

## 5. The bundle and what a lab page must evidence

A lab-bearing bundle adds `labs` (`labs/<unit>.qmd`) and `downloads` (`downloads/<unit>/<name>`), each closed and
bound by destination, source, digest, size, role, and purpose; its notes pages also declare `bytes`. Lab pages are
complete QMD pages under the same v0.2 grammar as notes. Each declares `obligation_evidence` anchors, located in
prose in a substantive section and pairwise distinct: purpose and outcomes, prerequisites and setup, required
inputs, a worked demonstration (unless not planned), a task sequence, checkpoints, interpretation and
reflection, and the learning artifact.

A heading inventory alone is not evidence that a lab is usable, so the kernel also measures: ordered task steps
of at least three words inside the task section (floor 3), located checkpoints (floor 1, target 2), a located
demonstration when expected, at least three substantial top-level sections, 500-4,000 words of lab guidance,
every download linked from its lab page with at least one link inside the required-inputs section, and every
download link resolving to a manifest download. Below a floor refuses before promotion; above a ceiling is an
advisory. These measure mechanical completeness only. The notes baseline governs notes pages unchanged.

The link grammar admits a route's shape; the route must also name a page the course produces, of the family
whose route it uses. `notes/<unit>.qmd` must be a unit with notes, `labs/<unit>.qmd` a unit with a lab, and
`notes/index.qmd` exists only when the course has notes. `labs/index.qmd`, the composed overview, and the root
routes are compiler-owned; which resources or schedule route the presentation stages is settled against the staged
tree, as for every notes-only draft. The lab check closes every notes and lab page's links against the manifest's
pages, and the kernel closes them against the approved plan, so a link to an absent notes page, an absent
companion lab, or a missing sibling lab refuses before the target boundary and before any attempt begins, naming
the missing page. Same-page anchors are admitted, and fragments are stripped before the route check; a fragment
is not matched against the target page's headings.

Reconciliation runs three ways: the plan's inventory against the manifest (a new or missing download is a plan
change and takes a fresh approval), the manifest against the supplied files (digest, size, bundle-root sweep),
and the staged tree against the manifest (no missing or extra file under `labs/`, `downloads/`, or `notes/`).

## 6. Downloads are data

The allowlist is small and text only: `.R`, `.csv`, `.qmd`, `.tex`, `.bib`; lowercase stems; at most 1 MiB each
and 16 MiB per bundle; strict UTF-8, no byte-order mark, NUL, other control characters, or bare carriage return;
executable, archive, and binary-document signatures refused by name; well-formed CSV under the standard dialect,
parsed strictly, so an unterminated quoted field or a closing quote followed by other text refuses while quoted
commas, doubled quotes, embedded line breaks, and CRLF files stay admitted, and the bytes are refused as
supplied, never repaired; https the only address scheme, and every address corresponding to the plan's approved
sources; the private/graded lexicon, the closed governance vocabulary, and the approver's and recorder's names
refused.

Downloads reach the site only as copied Quarto `resources`; no render-list entry covers `downloads/`, and the
kernel refuses a configuration whose render list could match one. The render remains `quarto render
--no-execute` under a config that disables execution. Before a staged preview replaces anything — at production
and at rerender — every lab page must be rendered, every download copied byte-identical, nothing rendered from a
download, nothing unmanifested beside one, and every copy clean under the governance scan. The rendered site must
also agree with the source-to-output route mapping: every staged notes and lab page rendered to its `.html`,
every page it links rendered and reached by a rendered link, and no navigation link on those pages reaching a
file the staged site does not carry. The harness never executes student code; the synthetic runnable examples
are verified by a separate, named validation action.

## 7. Records

Only for a lab plan: the receipt's `instructional_labs` block (authority, capability, lab baseline, staged lab
pages and downloads by digest and size, measurements, the no-execution statement) and one
`course_draft_lab_record` per lab under `_state/course_draft/labs/`, both validated by
`check:course_draft_runtime_records` before they are written. Kernel 0.2.0, ledger 0.4.0, and the receipt and
transaction grammars are unchanged.

## 8. Limits

Synthetic evidence only: the family was activated without any real-course run, and no real course has produced a
lab. One lab per unit. Mechanical completeness and boundary evidence, never
pedagogy or correctness: whether a lab teaches well, and whether its code, data, and mathematics are correct and
fit for students, stay with the human reviewer. The download scans are lexical: a dataset whose contents trip
the shared lexicons (a long hexadecimal identifier, a `points =` assignment) is refused rather than judged. Under
the standard CSV dialect a lone quote inside an unquoted field is read literally, not refused. The candidate
layout's narrow-viewport protections are the standing stylesheet's, not re-measured for its composition.

Both lab profiles carry `lifecycle: active`, unchanged at activation (the activation decision did not address the
label). The kernel's typed resolution admits a profile whose lifecycle is `active` or `supported`, so `active` is a
choice, not a requirement, and neither label activates anything: the owner activation and the family gate do. The
profiles' own header comments still say `active` is needed so the resolver can read them; those comments are part
of bytes every lab plan binds by digest, so they stay as written. Approving each real-course plan, withdrawing or
amending the activation, publication, LMS work, release, accessibility sign-off, and rights stay with Matt Hester.

## 9. Labs from a saved syllabus reading (active since 2026-09-27)

Under the ordinary path from a saved syllabus reading ([course-draft-model.md](course-draft-model.md) section 13,
active since Matt Hester's owner activation of 2026-09-27), the lab block's fields come from three places. The
chosen starting configuration sets the family shape and the lab baseline (P4 lab-led; P5 notes with companion labs on
chosen units).
The saved reading says which units carry labs and why (each lab's `basis` and `basis_note`), and the role follows
from the shape (`primary` when lab-led, `companion` otherwise). The session supplies, per run, each lab's title,
purpose, workload, setup, demonstration (and its reason), downloads, and any adjusted targets with their reason. The
kernel re-derives the record-backed part at every seam; the lab gate, the lab grammar, and every rule above are
unchanged, and each real course that declares labs still takes its own plan and its one approval.
