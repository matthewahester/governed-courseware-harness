# Instructor Guide Program kernel — curriculum-agent-v3

> **STATUS: OWNER-SELECTED, ACTIVE, RUNNABLE, OPERATOR-GUIDED; EVIDENCE STILL SYNTHETIC-ONLY.**
> `runbook:authoring:instructor_guide_program` is `runnable: true`, `lifecycle: active`,
> `execution_classification: operator_guided` at version 0.3.0, reached by exactly three explicit
> commands on [`scripts/authoring_cli.py`](../scripts/authoring_cli.py).
>
> The standing selection is reached through
> [`weekly_instructor_guide_current_default.yml`](../decisions/instructor_guide/weekly_instructor_guide_current_default.yml)
> at the immutable epoch
> [`weekly_instructor_guide_default_epoch.2026-12-09.yml`](../decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml),
> whose `program_authority` block pins Program kernel 0.3.0 and this runbook and
> [`policy:instructor_guide_program`](../controls/policy/instructor_guide_program.yml) by path and
> SHA-256, carried unchanged from the
> [`2026-10-02`](../decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-10-02.yml)
> and
> [`2026-08-29-r1`](../decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-29-r1.yml)
> epochs. Since the 2026-10-02 epoch every week of a NEW Program plan inherits the weekly TEACHING
> FORMAT (one guide per week, organized by learning objective, with no graded work), and since the
> 2026-12-09 epoch its second edition (0.2.0, the calm layout, whose production needs Poppler's
> pdftotext for its render checks), so a produce week
> declares a `not_applicable` assessment projection and no allocation, and a week that binds a
> planning export or declares allocations is refused by name. The r1 record is a CORRECTION-ONLY
> successor: the preserved 2026-08-29 epoch carried the same decision over two unsound digests that
> pinned intermediate draft bytes, so the activation it recorded was in fact unreachable until the
> correction. Every earlier epoch remains immutable history and remains the authority of every guide
> and package produced under it, which keep the first format. A Program plan approved under an earlier
> epoch that still has weeks to produce cannot finish them: its children are re-derived from the
> current default when it is resolved again, so the plan drifts and needs a new plan and approval.
>
> Lifecycle evidence is declared `validation_scope: synthetic_fixture_only`, and selection grants no
> Program-plan approval and no real-course execution. The r1 epoch states that the four-week pilot is
> a separate governed operation requiring its own exact plan and named-human approval. That operation
> was carried out on 2026-08-30: two governed program runs over the real MATH 21003 Fall 2026
> syllabus, weeks 1 to 4, each under Matt Hester's recorded direct approval
> (`igpa-math21003-01-f2026-b04396ad`, settled after the V01-009A package-screen repair, and
> `igpa-math21003-01-f2026-v02-43d93f31`), each with a complete parent record set and four clean
> teacher PDFs in roots outside this repository. The capability matrix records that as this path's
> dated FIRST real-course run. A recorded first run is not a run census, it reviews no produced
> guide, and every further real-course run is its own plan and approval. Since 2026-09-10 the run
> report's Warnings line states that validation scope without claiming an execution history;
> packages produced earlier carry the previous wording, and the package check admits exactly
> those two compositions.
>
> **History.** Originated under mission CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001 (2026-08-28) on
> Matt Hester's recorded authorization to ORIGINATE the proposal, over the decision-complete packet of
> CURR-WEEKLY-INSTRUCTOR-GUIDE-PROGRAM-PRODUCT-RECONCILIATION-V01-022.
>
> Decision basis (design inputs B1–B6, recorded in
> [`../decisions/instructor_guide/instructor_guide_program_kernel_v01_proposal.yml`](../decisions/instructor_guide/instructor_guide_program_kernel_v01_proposal.yml)):
> a THIN reusable Authoring parent over the weekly kernel; the weekly approval grammar widened
> for exact projections without weakening standalone approval; one delivery root with DISTINCT
> PER-WEEK DIRECTORIES; the 2026-08-29 owner decision supersedes B4's earlier sequencing choice by
> activating before the first pilot while keeping execution separately authorized; one
> instructor-input record and attestation PER producible week; parent
> records carry structure and identities only.

## 1. The product

The Instructor Guide Program turns **one exact course offering and term** into the complete,
accounted-for set of **separate private weekly instructor guides and clean teacher PDFs**, plus
a parent manifest and run report. There is **no combined whole-course binder** in v0.1
(`ceiling.no_binder` is exactly true): each week stands alone, on purpose. Everything produced
is private draft material capping at `ready_for_human_review`.

## 2. The division of labor

- **The weekly kernel remains the sole child-document kernel.** Composition, rendering,
  staging, atomic promotion, markers, delivery brackets, cleanup, recognition, revision,
  rerender, exact recovery, settlement, child ledgers, and child receipts are its alone. The
  parent calls `prepare_plan` / `record_approval` / `produce` and reads the child's canonical
  receipt from disk — on idempotent recognition `produce()` returns no receipt, so the receipt
  is ALWAYS read and hashed from the child tree, never trusted from a return value.
- **The parent owns** the complete week-inventory authority, deterministic child derivation
  and digest binding, the one summary/question/approval, truthful projection, serial
  orchestration and idempotent re-entry, the parent records and marker, exact accounting, and
  target/delivery topology.
- **Structured records govern**: `contract:instructor_guide_program_{plan, approval,
  documents, runtime_records, package}`, each with its own registered checker (the family's
  1:1:1 discipline), beside the weekly kernel's twelve.

## 3. Completeness is quote-evidenced, never inferred

The weekly schedule contract deliberately carries no term boundary and no week count, so
"complete" is established at the PROGRAM layer: the plan's `term_calendar` facts are verified
whitespace-normalized against the byte-bound official syllabus, at least one fact is
`week_count` whose evidence itself states the declared count N, and the schedule's own week
set must equal `{1..N}` exactly — a gap, extra, or renumbered week refuses before any child is
derived.

**Two admissible evidence modes, and no third** (V01-007). A syllabus may state its own
completeness in either of the ways syllabi actually state it:

| mode | shape | rule |
| --- | --- | --- |
| contextual phrase | "the term runs fifteen instructional weeks" | the V01-002 rule, unchanged: the count stands within two words of "week"/"weeks", so an unrelated numeral cannot masquerade as one |
| explicit week table | a `Wk`/`Week` first column enumerating rows 1..N | first column ONLY, week heading required, labels exactly 1..N in order and each once, dashed non-week rows ignored |

The table mode exists because a real syllabus commonly carries a *Schedule at a Glance* rather
than a sentence, and the first Intro Statistics pilot stopped on exactly that: the syllabus
enumerated weeks 1–15 completely and unambiguously and the gate still refused it, which would have
forced a syllabus edit made only to satisfy a parser. Two bounded row forms are read — the LaTeX
`1 & ... \\` form and the Markdown `| 1 | ... |` form — and this is not a general table parser.

The mode changes WHICH honest evidence is admissible and nothing else. The evidence is still
verified verbatim against the byte-bound syllabus, the schedule must still independently resolve
to the same `{1..N}`, and `PROGRAM_KERNEL_VERSION` does not move because no program record changed
meaning. Completeness therefore still rests on two independent locks: what the syllabus says, and
what the schedule declares.

Every week then lands in exactly one **plan-time disposition**:

| disposition | how | requires |
| --- | --- | --- |
| `produce` | meetings + every required input resolves | the digest-bound child block |
| `no_instruction` | the schedule's own EXPLICIT empty meeting list beside ≥1 `no_class` reason | the derived reason |
| `hold` | an unresolved required input (e.g. projection absent + essential) or an explicit directive | its reason |
| `defer` | the named human's explicit directive | its reason |

A row whose `meetings` key is **absent** refuses — "this week does not meet" and "the schedule
does not say" are different facts. **`failed` is an attempt outcome, never a disposition**: a
failed child is named in the program attempt history, completed children stand, and NO
manifest is written while a failure stands.

## 4. One approval; children as strict projections

`igp.plan` emits the digest-scoped resolved plan, ONE plain-language summary that enumerates
**every** week and its disposition, and an unfilled template. The summary self-refuses machine
vocabulary and asks exactly one question:

> Approve this Instructor Guide program plan and create the private weekly guides and clean
> teacher PDFs?

`igp.approve` RECORDS an affirmative decision a named human already made — recorder never the
approver, exact affirmative only, digest-scoped and immutable, with a closed all-false
twelve-key negative-authority block including `real_course_execution`.

After that one decision, per-week child approvals are recorded through the weekly kernel's own
recording seam as **strict projections** (weekly approval contract 0.3.0, additive): decision
source `program_approval_projection`, the PROGRAM question verbatim — the question the human
actually answered; recording the per-week question would fabricate a decision — and the closed
`program_authority` block binding the program approval by digest-scoped name and id, the plan
digest, the summary bytes, and the one covered week. **The projection invariant is absolute**:
a projected approval authorizes nothing not already fixed by canonical digest inside the
approved program plan at the human-decision moment; the program approval and its bound summary
are re-read fresh from disk before every child act; a revoked program approval halts further
projection while recorded child approvals keep their own standing. **Standalone weekly
approval is untouched** — both standalone sources, the weekly question, and every other
obligation validate exactly as before, held in regression by the weekly validator.

## 5. Delivery: per-week directories, by owner decision

One approved delivery root holds **distinct per-week delivery directories** —
`<root>/week-NN/<file>.pdf`, both segments derived from the week number by closed one-token
templates — so cross-week overlap is impossible by construction and a stranded `.wig-deliver-*`
residue blocks **only its own week**. Nothing fills in around a pre-existing PDF, foreign
content, or link; the weekly kernel's own destination survey enforces that per child.

## 6. Production, interruption, and re-entry

Serial, in week order, under the program approval lock, with the owned **incompleteness
marker** written before the first child act and removed **last**:

1. marker (cannot be created → no child is produced; matching → resume; foreign/malformed/
   drifted → refuse; uncorroborated target content → never adopted);
2. per produce week: fresh authority re-read → projected child approval (recorded or verified)
   → the week's delivery directory → the weekly kernel's `produce` → the child bound through
   its canonical receipt;
3. only after every produce week completes and the inventory reconciles **exactly** (by count
   and identity): the five parent records assembled in owned staging, promoted by ONE atomic
   rename, the whole package validated, the marker shed, the hash-chained terminal appended.

This is a completion **declaration**, not whole-tree atomicity: a failed run may leave real,
individually governed child packages standing privately; what is guaranteed is that no partial
program validates, is recognized, or is reported complete while the marker stands. A rerun
after full success is idempotent recognition; a terminal missing after the marker shed is
settled exactly once; an interrupted attempt receives its honest terminal before any new one
starts. The program ledger is its **own** record family — schema, version 0.1.0, and chain
seed `instructor_guide_program_approval_exercise/0.1.0` — and **no weekly runtime constant
moves**.

## 7. After completion: revision, rerender, recovery, and the honest report

Per-week revision, rerender, and exact recovery remain the weekly kernel's own acts under the
projected child approvals, never re-consulting the program approval. The manifest therefore
records each child's digests as `observed_at_completion` — an observation, named as one — and
the parent re-measures honestly: **intact** (receipt bytes match, or a recovery-mode receipt
at the observed revision), **child_revised_since_program_completion** (revision_seq strictly
advanced — a reported fact, never an error), **child_broken** (identity mismatch, or the
delivered PDF no longer equal to the standing package's own PDF — the delivered binding
follows the standing package, not the production-era receipt, the weekly family's own V01-008
lesson). The kernel's read-only `report` seam returns the three states; **no CLI command
exposes it in this candidate**.

**The report from another clone (2026-12-08, CURR-GUIDE-V02-ASSESSMENT-HARDEN-001).** The report
verifies the program against its attempt history, which lives in the producing clone's harness
state, so a clone that did not produce the program had nothing to verify against. Since this change,
appending the `program_produced` terminal also writes an exact copy of the attempt history, as it
then stands, beside the parent records as `program_completion_history.yml`. The file is optional:
the package check admits it only while its hash chain verifies for the approval and its last
terminal binds the standing manifest and receipt, and refuses any other unaccounted file as before.
The report reads this clone's own history when it holds one, else the program's portable copy, and
says which (`history`: `local` or `portable`); with neither it refuses by name. A program produced
before this change (Spring 2027's included) carries no copy, so the report also takes
`history_path`, the producing clone's history file, opened read-only (`history`: `named`). IGP63
proves each way, including a tampered copy refused and nothing written into the reading clone.

No same-target program succession exists in v0.1: a material program change refuses as
MATERIAL DRIFT and takes a revised plan, a fresh approval, and a NEW target; producing a held
or deferred week later is likewise a new plan and a fresh approval.

## 8. Privacy: the parent is screened, and hoisting is refused

Every content screen in the weekly family dispatches on a weekly record type, so the parent
carries its **own** registered checkers, screening through the SAME shared cores (the weekly
screens module, the boundary core, the key-free lexicon — never a second lexicon). Parent
records carry identities, digests, dates, dispositions, counts, **relative** paths, conflicts,
omissions, and safe structural disclosures only; instructor-decision text, projected
assessment content, practice content, learning-material prose, a course-wide joined assessment
view, an unapproved person, and any absolute path beyond the two roots the frozen plan
declares once all refuse. The per-week privacy design is inherited intact: **one
instructor-input record per producible week, each with its own named-human privacy
attestation** (the record is materially per-week — the checker refuses a sibling week's
decision), and the closed synthetic-only assessment projection consumed per week.

**The approver's own sentence, and when the screen runs (2026-12-16,
CURR-HARNESS-V1-FINAL-TIDY-001).** People approve a program in words such as "save the drafts in
D:/guides/drafts". The approval's `response_verbatim` is that sentence, quoted exactly, so it may
name a folder; no step reads a path from it. Student data, an email address or a phone number in it
still refuses, and so does a path in any other field of the plan, the approval, the manifest or the
receipt. The screen that runs when the program closes now also runs earlier: on the plan when it is
resolved, before anything is written, and on the approval before it is recorded. Until this change
the closing step was the first to ask. It refused both whole-semester programs of December 2026
after every guide had been made, because the sentences approving them named the folders. A program
stopped that way closes when the same `weekly-guide-program-produce` command runs again, in the
clone that holds its attempt history; no guide is made again and no approval changes (IGP65-IGP67).
The exception is written in `contract:instructor_guide_program_package`. The policy control's
one-sentence summary of the rule stays as it was, because the owner epochs bind that record by digest.

## 9. The operator surface

Three explicit subcommands — `weekly-guide-program-plan`, `weekly-guide-program-approve`,
`weekly-guide-program-produce` — with idempotent production re-entry and NO automatic runner.
They are the complete active Program CLI surface. Planning does not approve or produce; approval
records a named-human decision already made; production requires the exact resolved plan,
approval, and documents manifest. No publication, release, delivery-authority, LMS, or Program
report command exists.

## 10. What does NOT exist

- Selection and activation exist only in the 2026-08-29 successor weekly owner epoch and current
  selector; they authorize no plan and no real-course run.
- The activation decision itself authorized no real-course run. The first four-week pilot was a
  separate governed operation under its own plan and approval, carried out 2026-08-30 and recorded in
  the capability matrix; every further real-course run is its own decision.
- No combined binder, no publication, LMS, delivery-beyond-the-private-root, or release path.
- No program-level revision or same-target succession.
- No new attestation schema, no second digest, no second lexicon, no second chain, no second
  calendar authority, and no second document kernel.
- No real-course assessment timing run through the Program. The STANDALONE-WEEKLY LIMITATION that
  V01-001, V01-002, and V01-003 of the planning-export chain retained (the Program's week-input
  grammar carried no `assessment_time_allocations` and the Program had no synthetic evaluation
  seam) is lifted by §13 (accepted 2026-09-23): a Program week may carry the weekly allocation
  list, and the Program hands an in-process keyword to its children. Until the producer seam's
  owner activation of 2026-09-23 the ORDINARY path — every operator command — refused every
  planning export at child plan resolution (`INACTIVE SEAM`); since then it admits the week's
  ORDINARY export, still refuses a synthetic evaluation export (which never feeds an ordinary
  guide), and refuses `INACTIVE SEAM` again wherever the seam stops corroborating. No real course
  has used it: each is its own plan and approval. A Program week bound to a 0.1.0 projection, or
  declaring no allocation, is unchanged.

## 11. The claim ceiling

Approval attribution is policy-attributed, not cryptographic identity authentication. The
attempt histories are local single-operator evidence. A clean validator, a reconciled
manifest, and a closed package prove that the bounded path did what its records say — never
that any guide is statistically or pedagogically correct, well timed, accessible, complete, or
ready to teach from. Reviewing every guide, and every decision beyond it, stays with the
human.

**One line:** one course offering's syllabus-evidenced complete week inventory becomes one
governed program; a human answers one plain-language question; the weekly kernel — unchanged —
makes each week's private guide under a truthfully projected approval; and the parent accounts
for every week exactly, produced, no-instruction, held, and deferred, with nothing anywhere
able to fabricate a guide for a week that does not meet, touch a real course, or publish a
thing.

## 12. The V01-002 engineering repair (2026-08-29), of record

Mission CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-002 repaired the parent's exact-state,
carrier-identity, and contextual settlement authority while changing nothing about the product
or its posture:

- **Unmarked adoption is gone.** V01-001's corroborated-adoption seam
  (`_corroborate_unmarked_target`) is deleted. A new run begins only in an absent or exactly
  empty, ancestry-clean ordinary target; the marker is written, verified, and durably bound
  before `weeks/` exists or any child act happens; ANY nonempty unmarked target — valid-looking
  children included — refuses with zero mutation. Under a standing exact marker a child's own
  transactional siblings remain the weekly kernel's settlement responsibility: the parent
  recognizes their names only to avoid preempting the child and never reads, hashes, deletes,
  or adopts them itself.
- **One canonical ancestry/kind mechanism.** The weekly kernel's own
  `_assert_root_not_link_backed` / `_chain_classify` / `_classify_direct_entry` guard every
  relevant filesystem act, with program-typed refusals. A dangling link is never absent.
- **The exact marker transaction.** Intended-byte digest before the atomic write; verification
  after; a durable `marker_sha256` binding in the attempt's start event (LEDGER_VERSION and
  CHAIN_SEED moved together to 0.2.0; PROGRAM_KERNEL_VERSION 0.2.0; no tolerant reader,
  because nothing real ever ran); seam rechecks before every child act, before staging and
  promotion, and immediately before the shed's unlink; and an explicit human-inspection
  ceiling for the write-to-binding window.
- **Nondestructive, exact parent staging.** No recursive deletion anywhere in promotion; the
  five records are composed deterministically first (the receipt's `produced_on` derives from
  the marker's own `started` authority, so a retry composes identical bytes); a standing
  staging resumes only as an exact byte-subset; the records destination is proven absent
  through canonical classification; promotion remains one rename.
- **The contextual completed-program verifier.** Recognition, missing-terminal settlement,
  marker-standing settlement, and the report verify internal validity AND exact current
  context; BOTH terminal-bound digests are rechecked; a different decision's internally-valid
  program refuses with no event and no byte changed; a missing terminal settles only onto the
  exact dangling marker-bound attempt — never a minted recognition run.
- **Full weekly receipt authority.** Every child receipt passes
  `check_weekly_instructor_guide_runtime_records.validate_receipt` with the exact expected
  child target (in the plan's own spelling) plus the program's identity binds, before its
  bytes are hashed and retained. The subset-only manual validation is retired.
- **Truthful governance.** The summary reproduces the bound week-count evidence verbatim; the
  week-count support rule requires the declared count in a week/weeks context; and
  `grants_no_authority` refuses every unknown key, false-valued strangers included.

At the end of V01-002, B1-B6 were preserved exactly, the nine frozen weekly-and-shared files were
byte-identical, and the candidate remained proposed, runnable-false, synthetic-only, unselected,
and unactivated. The later 2026-08-29 successor epoch changed the selection and activation posture
only; the lifecycle-validation evidence remains synthetic-only, and the first real-course pilot of
2026-08-30 is recorded in the capability matrix rather than implied here.

## 13. Assessment time allocations through the Program (2026-09-22; accepted 2026-09-23)

Mission CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 (Matt's "approved for the Opus option 1";
accepted with its V01-002 corrective on 2026-09-23, Matt: "approved"; its integration and the
producer seam's owner activation were authorized together the same day, Matt: "ok lets integrate
and activate, then summarize for me what we have done and what our next steps should be") carries
a week's class-time allocations for planned graded work from the Program into its weekly children.

> **Since 2026-10-02** every week of a NEW Program plan inherits the weekly teaching format, which
> leaves graded work out of the guide: such a week declares no allocation and binds no planning
> export, and is refused by name if it does (`validate_v3_instructor_guide_program.py` IGP61, IGP62,
> which since 2026-12-09 run in the 2026-10-02 authority world; IGP64 resolves a two-week Program under
> the live 2026-12-09 epoch, every child with the second edition's pair).
> Everything below holds for plans bound to an earlier epoch, whose weeks keep the first format.

- **Grammar** (`contract:instructor_guide_program_plan` 0.5.0). A request week input MAY declare
  the weekly plan's own `assessment_time_allocations` list — `{assessment_ref, meeting_scope,
  sitting_minutes, transition_minutes?}` — validated by the weekly plan checker's one allocation
  grammar, imported rather than copied. The Program adds two rules: the list stands only beside an
  AVAILABLE projection (planned durations exist only on a planning export), and a week held or
  deferred by directive refuses it rather than dropping it.
- **Carried exactly, derived once.** The produce entry and the derived child request carry the
  list byte for byte; the WEEKLY kernel alone derives the child's meeting time plans and workload
  block from it, the bound export, and the schedule, and refuses every disagreement there
  (`TIMING CONFLICT`, `OVERFILLED MEETING`, `UNMEASURABLE MEETING`, `UNALLOCATED ASSESSMENT`,
  `WORKLOAD, NOT CLASS TIME`, `SETTING UNDECLARED`, a reference or week the export does not carry,
  a meeting other than the placement). A week without the list gains no key, so every existing
  plan, summary, approval, package, and report keeps its identity.
- **Bound by the one approval.** The list is part of the plan's canonical identity and of every
  child digest, so an edited allocation, a substituted export, a changed calendar, or a changed
  child is material drift the recorded approval does not bind, refused before any child act.
- **Disclosed without hoisting.** The one program summary states the allocation EFFECT per produce
  week and per meeting in plain words — minutes set aside for planned graded sittings, handling
  minutes, what remains of the meeting's stated length, the meetings with none, and how many
  graded items take no class time or carry no declared setting — read from each child's own
  derived blocks. It names no assessment and prints no identifier: under §8's privacy doctrine a
  per-week label or a course-wide assessment view never enters a parent record, so the names
  appear only inside each week's own guide. Whether the Program approval should name the
  assessments is a doctrine decision reserved to Matt.
- **In-process evaluation, and the ordinary path since the activation.** Every Program seam
  (`prepare_plan`, `record_approval`, `produce`, `report`, and the re-entry verification) takes a
  keyword-only `synthetic_export_evaluation`, default false, never serialized, reachable from no
  command, and hands it unchanged to the weekly kernel's own seam at every child call. It changes
  the admission of a grammar 0.3.0 export only; a program that binds no export resolves
  byte-identically under either value. Until 2026-09-23 the ordinary path refused every export,
  because the producer seam read `lifecycle: proposed` with no activation record; since Matt
  Hester's owner activation of that date the ordinary path admits a week's ORDINARY export, and the
  keyword still admits only a synthetic evaluation export.
- **Activation (2026-09-23).** The owner record
  (`decisions/assessment_production/assessment_program_guide_planning_export_activation.2026-09-23.yml`)
  names this Program's ordinary planning as one of the export's two consumers. The Program policy
  and runbook, pinned by raw SHA-256 in the r1 epoch (and, unchanged, in the 2026-10-02 epoch), and
  §8 above still call the
  per-week projection the closed synthetic-only projection: that is creation-time context for
  grammar 0.1.0, supplemented, not replaced, by the owner activation of grammar 0.3.0 planning
  exports. Parent privacy is unchanged: the parent binds metadata only and hoists no assessment
  name or content.
- **Unchanged identities.** `PROGRAM_KERNEL_VERSION` stays 0.3.0 (the r1 epoch pins it, and the
  2026-10-02 epoch carries that pin unchanged), as do the
  program ledger and chain seed, every weekly runtime constant, the epochs, both profiles, the
  Program policy and runbook, and the producer.
- **Earlier weekly timing reports stay recognizable** (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002,
  the corrective accepted with this chain on 2026-09-23). This mission's revised NOT-checked line
  left the unchanged weekly package check refusing an otherwise unchanged older timing package on
  that line alone. The
  weekly package check now admits the current run-report composition or the one exact earlier
  composition of the same records, never a mixture, and every other check still applies; the
  Program's own records, summary, approval, and accounting are untouched. It recognizes a wording,
  not a producer (the weekly model, §4). Proof: `validate_v3_assessment_guide_metadata.py`
  AGM160-AGM164 and the weekly package check's own self-test.
- **Proof.** `validate_v3_assessment_guide_metadata.py` AGM140-AGM159 drive the ACTUAL producer's
  synthetic exports of an approved synthetic program through the Program into two weekly children
  and real prints (round trip, disclosure, approval binding, drift, parent privacy, the weekly
  refusals through the Program, a failure between the children and its resumption, recognition,
  and the report seam, with the ordinary path refusing); AGM170-AGM171 drive the same two-week
  Program on the ACTIVATED ordinary path over ORDINARY exports of an official-shaped synthetic
  program (plan, one approval, production, recognition, report, parent privacy);
  `validate_v3_instructor_guide_program.py` IGP57-IGP58 hold the historical corpus unchanged and
  the parent's own refusals. Evidence, not certification.
