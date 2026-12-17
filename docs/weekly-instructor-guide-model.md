# Weekly Instructor Guide kernel — curriculum-agent-v3

> **STATUS (current): SELECTED, ACTIVE, RUNNABLE, OPERATOR-GUIDED — AND ITS DECLARED
> LIFECYCLE-VALIDATION EVIDENCE IS STILL SYNTHETIC.** Both profiles declare
> `validation_scope: synthetic_fixture_only`; that is what the records declare about validation scope,
> and it is not an audited history of everything ever executed. Separately, the capability matrix
> records this kernel's FIRST real-course production: the four weekly guides produced as the projected
> children of the Instructor Guide Program pilot of 2026-08-30 (MATH 21003 Fall 2026, weeks 1 to 4,
> approved by Matt Hester). No standalone `weekly-guide-*` run on a real course is recorded, and the
> separate private Week 1-3 product pilot remains acknowledged human product evidence for the
> presentation direction.
> This is the selected normal private path for ONE offering-bound weekly instructor
> guide. Matt Hester selected the first format's profiles and activated the runbook on 2026-08-28, and
> on 2026-10-02 his owner epoch made the TEACHING FORMAT the standing pair (§12n), and on 2026-12-09
> its second edition (§12o). The current default is reached through
> [`weekly_instructor_guide_current_default.yml`](../decisions/instructor_guide/weekly_instructor_guide_current_default.yml)
> at the immutable epoch
> [`weekly_instructor_guide_default_epoch.2026-12-09.yml`](../decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml).
> `runbook:authoring:weekly_instructor_guide` is `runnable: true`, `lifecycle: active`,
> `execution_classification: operator_guided`, and six explicit `weekly-guide-*` subcommands on
> [`scripts/authoring_cli.py`](../scripts/authoring_cli.py) reach it (the sixth, the dry-run
> `weekly-guide-document-check`, since 2026-12-12: §12p). The standing pair is the content
> profile `template_profile:instructor_guide_weekly_teaching_guide_v2` **0.2.0** and the print profile
> `template_profile:instructor_guide_weekly_teaching_guide_print_v2` **0.2.0** — both `lifecycle: active`
> and both deliberately still `validation_scope: synthetic_fixture_only`. The teaching format's first
> edition (`..._weekly_teaching_guide` and `..._weekly_teaching_guide_print`, **0.1.0**), standing
> from 2026-10-02 to 2026-12-09, stays active and on disk as the authority of every plan that bound the
> 2026-10-02 epoch, and a new plan naming it is refused as an unselected profile. The first format's pair,
> `template_profile:instructor_guide_weekly_guide` **0.6.0** and
> `template_profile:instructor_guide_weekly_guide_print` **0.3.0**, stays active and on disk as the
> authority of every plan that bound an earlier epoch; a new plan naming it is refused as an
> unselected profile. See [`production-profiles.md`](production-profiles.md) for the pair rule and the
> refusals.
>
> **What selection did NOT do.** It is an EXTENT AND AUDIENCE decision, not a validation result. Both
> profiles keep `validation_scope: synthetic_fixture_only`, and selection itself authorized **no
> real-course run**: the pilot the capability matrix records ran under its own Program plan and
> approval, and every further real-course run is its own decision. That is a declared validation
> scope and an authorization statement — it is not an audited history, and this documentation makes no
> exhaustive claim about what has ever been executed. The separate private Week 1-3 product pilot is
> human product evidence for the presentation direction only. Selection certifies no statistical,
> pedagogical, accessibility, or timing correctness, and the path caps at
> `ready_for_human_review`. The doctrine control is
> [`policy:weekly_instructor_guide`](../controls/policy/weekly_instructor_guide.yml).
>
> **History.** This kernel was implemented as a bounded candidate under mission
> CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001, REPAIRED IN PLACE under
> CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-002 after independent review returned it (both 2026-08-21),
> PRODUCT-RECONCILED under CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-003 (2026-08-23),
> and REPAIRED AGAIN after independent review under
> CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-004 (2026-08-24). Through all of that it was
> a proposal: the runbook was non-runnable, no operator command reached it, and both profiles were
> `proposed` with no human selection. That was true when written and was ended by the 2026-08-28 owner
> decision. The originating proposal record
> ([`weekly_instructor_guide_kernel_v01_proposal.yml`](../decisions/instructor_guide/weekly_instructor_guide_kernel_v01_proposal.yml))
> is preserved unedited as history. Sections below marked as records of a review finding are likewise
> history and are not rewritten.
>
> This document states exactly what is implemented, what is synthetic evidence, what remains proposed,
> and what is absent.

## 1. What this is

The candidate NORMAL path for one **Weekly Instructor Guide**: a private teaching-support document
for one instructional week of **one actual course offering**, with the architectural shape of the
Course Draft and Assessment Draft kernels:

```text
plan  ->  one plain-language approval  ->  produce  ->  revise  ->  rerender  ->  exact recovery
```

It covers ONE document. Three names are reserved and kept apart: the **Compact Meeting Notes**
profile is the retained specialized legacy one-meeting product; the **Instructor Guide Program** is
a possible future whole-course wrapper and is explicitly outside this kernel; and the Assessment
Production **instructor companion package** (`contract:instructor_companion_package` — keys,
solutions, rubrics, security material) is untouched, unreferenced, and never merged with this
product. A guide records at most that instructor-only material exists somewhere else, never any
part of it.

**Ownership.** Authoring owns the kernel and it writes to a private surface (`purpose: author`,
`lane: authoring`, `authorization: produce_private`, `target_surface: private`) — the owner/surface
orthogonality [`run-model.md`](run-model.md) §3a records. On the shared private surface, path,
grant, and the authorization floor separate it from Assessment Production: its target may never be a
private assessment path, and it holds no private-content grant because it opens no private
assessment material at all (§4).

**Legacy compatibility.** The Polish Instructor Guide PREPARE path —
`runbook:polish:polish_instructor_guide`, `contract:instructor_meeting_guide`, both template
profiles, both signed selections, and their fixtures — is preserved as a working historical and
specialized path, still validated. **Stated exactly** (a V01-004 correction): the shared
section-neutrality lexicon was moved verbatim into `scripts/_ig_week.py` and re-exported by
`scripts/polish_instructor_guide.py` by V01-001, so those two files are **not** byte-identical to
HEAD — they carry that move. What is preserved, and what the validator asserts, is that they are
byte-identical to the V01-003 preflight. Every OTHER legacy Instructor Guide surface **is**
byte-identical to HEAD, asserted separately. This kernel reuses that family's register
grammar (total-and-exclusive attribution, `body` versus `record_only` presentation, point-of-use
warnings) without depending on a Polish run, workspace, resolver selection, or `_state`.

> **What the V01-003 reconciliation changed, and why the legacy lexicon no longer applies.** The
> earlier candidate produced a **section-neutral, course-version** guide and therefore scanned every
> printed byte with the legacy section-logistics lexicon, which refuses clock times and calendar
> dates. The reconciled product is **offering-bound**: it names one actual offering and prints the
> canonical schedule's own dates, weekdays, slots, and times, because a person preparing to teach
> Wednesday needs to know it is Wednesday. So the kernel carries its OWN screens
> (`scripts/_weekly_instructor_guide_screens.py`) and deliberately does not apply
> `scripts/_ig_week.py` — which stays byte-preserved for the legacy family that still needs it. What
> the product screens still refuse in free claim text is unchanged in spirit and enumerated in §6.

## 2. The product

ONE private Weekly Instructor Guide for ONE actual course offering. The plan binds and the document
carries: course identity and display title; term identity and label; the **course-offering
identity**; the week's identity, theme, and actual date boundary; the scheduled meetings for that
week; and each meeting's actual date, weekday, slot, and time **where the canonical schedule
provides them**. An instructor's name is **not required**: the plan may carry one optionally and
explicitly, it is never inferred, and it is the only person the document may print.

The plan also distinguishes two places: the **internal governed package root** and the **private
clean-PDF target**. They are separate fields, separately bound by the approval.

## 3. The source-authority hierarchy

Five sources, in one order, enforced downward:

| # | Source | Controls |
|---|---|---|
| 1 | official syllabus | course obligations, course identity, public learning outcomes, the official assessment inventory |
| 2 | canonical schedule/calendar | actual dates, meetings, cancellations, holidays, breaks, slots, times, week boundaries |
| 3 | live public course | instructional sequence, available student material, examples, public figures |
| 4 | optional Assessment Program projection | closed public metadata only: identity/family, timing, public learning targets, nonsecure preparation needs |
| 5 | named instructor input | pedagogy, pacing, examples selected, misconceptions, classroom decisions, general accessibility strategy, changes made during the term |

**A lower authority may supplement but may never silently override a higher one.** Four refusals are
mechanical: a public page that declares an assessment obligation refuses by name; an instructor
decision that declares one refuses by name; a projected family the syllabus inventory does not carry
refuses; and a meeting hint the schedule week does not meet refuses. A contradiction OUTSIDE that
enumerated set is **not discovered** — the kernel does not search for contradictions in general.
What it discloses as an unresolved conflict, and resolves by nobody, is exactly what the request
itself declared in `declared_known_conflicts`. Silence is therefore not evidence of consistency:
reading the sources against each other stays human.

**The legacy `site_role: shared_instructional_spine` conflict is not imported as authority.** The
public course may govern sequence and available material; it can never override a syllabus
obligation. Structurally, no role in the pinned profile admits a `site_role` selection, so no claim
can ground one — the validator asserts that directly.

Every relied-on syllabus fact is byte-bound and carries a verbatim evidence passage verified against
the bound bytes. The schedule is the only authority for which meetings a week has **and when they
meet**: nothing hard-codes a rhythm, a meeting count, or a time.

## 4. The Assessment Program boundary — constructive and closed

Assessment metadata enters ONLY through
[`contract:weekly_instructor_guide_assessment_projection`](../contracts/authoring/weekly_instructor_guide_assessment_projection.yml):
a closed, byte-bound projection ARTIFACT the kernel consumes as an input. The kernel never opens an
Assessment Program package, child draft, private manifest, or companion package — there is no
manifest read anywhere in this kernel for a field to widen. The allowlist admits only opaque
assessment identity, public label and family, placement relative to the schedule, public learning
targets, non-answer-bearing preparation needs, and declared public resource conditions. Item text,
answer-bearing material, solutions, rubric or scoring content, point values, security instructions,
private paths, companion membership, workflow prose, and LMS/student data all refuse. A week with no
assessment declares `not_applicable`; a missing optional projection is represented honestly and
shown in the approval summary; a plan that declares the metadata **essential** treats absence as a
blocker. A grammar 0.1.0 projection is admitted only under the explicit synthetic-fixture authority
literal — anything else FAILS CLOSED, and that gate is unchanged.

> **Grammar 0.3.0 — the Assessment Production planning export (2026-09-12, mission
> CURR-ASSESSMENT-GUIDE-METADATA-V01-001, corrected the same day at V01-002; integrated 2026-09-13;
> its producer seam activated by owner record 2026-09-23).** The
> projection contract now carries its own `record_version` (the V01-001 candidate literal 0.2.0
> was never integrated and refuses by name). An export record is produced ONLY by the AP-owned exporter
> ([`assessment-program-model.md`](assessment-program-model.md) §10) from an approved resolved program
> plan, and carries identity, public label, family, TEACHING-week placement resolved from the
> occurrence date against this kernel's own canonical calendar, a PLANNED duration per entry, and
> the provenance a verifier needs (program plan digest, approval id, calendar digest, exporter
> version); the three 0.1.0 free-text list fields are forbidden on it. The kernel admits it only
> under its own authority literal AND when its recorded calendar digest equals the schedule this
> plan binds — a stale or substituted calendar refuses. The guide still opens no program: source
> authority for an export rests with the producer's re-derivation check, which the guide never runs.
>
> **The execution boundary (V01-002, finding 1).** Every export record carries an
> `execution_scope`. The kernel's ORDINARY path — every CLI-reachable plan, approve, produce,
> revise, rerender, and the Program's child resolution — admits ONLY an `ordinary` export, and
> only while the producer seam is ACTIVE (the producer contract's `lifecycle: active` plus a
> recorded owner activation under `decisions/assessment_production/` pinning the contract's and
> check's bytes; `seam_activation_problems`, stated once in the projection checker for both
> sides). Until 2026-09-23 no such record existed and every export refused on the ordinary path
> with `INACTIVE SEAM`. Matt Hester's owner activation of that date
> (`decisions/assessment_production/assessment_program_guide_planning_export_activation.2026-09-23.yml`)
> is now recorded, so the ordinary path admits an ordinary export, and it refuses `INACTIVE SEAM`
> again wherever the seam stops corroborating (a changed lifecycle, a missing or drifted record).
> Activation admits a capability, not a course: each real plan that binds an export is its own
> operator run and approval. The in-process
> `synthetic_export_evaluation=True` keyword (no CLI passes it) is the SYNTHETIC EVALUATION seam:
> it admits ONLY a `synthetic_evaluation` export — the record the producer's synthetic path writes
> from a program whose bound syllabus status is `syllabus_like`, the status the ordinary program
> surface refuses to resolve — so a synthetic evaluation export never feeds an ordinary guide and
> an ordinary export never enters the seam, before or after activation. Grammar 0.1.0 is untouched.
> Since CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 (accepted with its V01-002 corrective on
> 2026-09-23) the Instructor Guide Program's seams take the same keyword in process and hand it
> unchanged to this kernel for each child, so a Program child reaches the evaluation seam only
> when the Program itself was called in process; every Program command still resolves its children
> on the ordinary path, which since the activation admits the week's ordinary export.
>
> **Setting before allocation (V01-002, finding 2).** A date on a meeting day is not a sitting.
> Each export entry carries the `setting` its program plan declared on quoted syllabus words
> (`in_class`, `out_of_class`) or `undeclared`. Only an IN-CLASS entry the calendar places at a
> meeting takes class time under the rule below; an OUT-OF-CLASS entry (an 80-minute homework
> the program places on Friday) is workload that takes none of the meeting's minutes, and an
> allocation naming it refuses (`WORKLOAD, NOT CLASS TIME`); an UNDECLARED entry stays explicit —
> nothing set aside, nothing assumed, an allocation naming it refuses (`SETTING UNDECLARED`).
> Both are derived into `assessment_workload` (one shared derivation), disclosed in the approval
> summary, carried unchanged in the guide record, and printed once on the week overview page as
> "Graded work not scheduled into class time".
>
> **Timing is operational on an export.** The plan gains an optional `assessment_time_allocations`
> block, and resolution derives `meeting_time_plans` through one shared derivation: an in-class
> in-meeting export entry MUST be allocated; `sitting_minutes` must EQUAL the planned duration (12 set aside
> for a planned 15 is a `TIMING CONFLICT`, refused, neither plan changed; so is 20 — a wider
> setting-aside lives only in the bounded `transition_minutes` for handing out and collecting); the
> meeting's allocations may not exceed the schedule's stated span (`OVERFILLED MEETING`); a meeting
> whose span the schedule does not state cannot host an allocation (`UNMEASURABLE MEETING`); an
> `unscheduled` entry takes no meeting minutes. The approval summary discloses each time plan in
> plain words as a planned length, not a measured time; the guide record carries the block
> unchanged (a differing figure on the page is a `TIMING DISAGREEMENT`, refused at production);
> and the composers print it as the "Time set aside for graded work" list on the meeting page.
> **The displayed pacing across every printed text (V01-002, finding 3; the read surface
> corrected at V01-003, 2026-09-13):** the document checker keeps ONE enumeration of every free
> text the composed page will carry (`_printed_surface`: every body claim's text and
> point-of-use cue, every open question the pinned profile renders at its point of use, every
> string a visual carries including the caption, the meeting labels, the week theme, the
> provenance footer, and the profile's unresolved-question lead), and the pacing scan reads that
> same list — the same surface the boundary and clean-output guards read, never a narrower one
> (V01-002 read the flow and the other meeting-scoped claim texts only, so a Friday cue "Quiz
> first, about 12 minutes." and an overview-page claim "Friday's quiz takes 12 minutes" stood
> unread beside a correct 15-minute block while the report said Friday was checked). Each text
> is attributed structurally — the role's or the visual placement's scope when it is one of the
> record's meetings, else guide-level; nothing is attributed from words. On a meeting that carries
> a time plan, a bound sentence that names an allocated assessment (by label or family word) and
> states minutes must state the allocation's own figures (sitting, handling, or their sum; 12
> beside a 15-minute allocation is a `TIMING CONTRADICTION`, refused at production, whether it
> stands in the flow, a cue, a question, or a visual), every other minute figure bound to the
> page is declared teaching time and, with the set-aside minutes, may not exceed the meeting span
> (`OVERFILLED FLOW`), an unreadable claim — a range, "a few minutes", a bare "minute" — is
> `UNVERIFIABLE TIMING` and refuses rather than being reported as checked, a sentence anywhere
> timing an undeclared entry refuses, and untimed prose is never read and stays flexible. A
> GUIDE-LEVEL sentence that names one allocated assessment is held to that allocation under the
> same rule; one that names none has no meeting to be summed into and no allocation to be held
> to, so it is carried in the verdict, with its location and text, as NOT checked against any
> meeting — never refused silently and never reported as checked. **The named rule applies
> uniformly (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001, a candidate):** a sentence bound to a
> meeting WITHOUT a time plan is treated exactly as a guide-level sentence — naming one allocated
> assessment it is held to that assessment's own allocation (a Wednesday cue "Quiz first, about
> 12 minutes." beside Friday's 15-minute allocation now refuses `TIMING CONTRADICTION`; before, it
> was read for `SETTING UNDECLARED` only and the page produced), an unreadable figure or two
> allocated names beside a figure is `UNVERIFIABLE TIMING`, and naming none it is carried, with its
> location, as NOT checked. That checks a named duration only: it neither places the assessment on
> that page nor invents a budget for a meeting that has none. The run report states each meeting's
> verdict — checked, with its figures AND an inventory of what was read (claims, cues, open
> questions, visual strings, the label, timed sentences); or, where no class time is set aside,
> "NOT checked as a meeting" with the same inventory and three separate facts (the meeting's own
> time was not checked; how many named claims agreed with their allocations; which timed sentences
> named none and were not checked), so a meeting is never reported checked because one named claim
> was — plus one guide-level line (what was read; how many timed sentences named an allocated
> assessment and agreed; which named none and were NOT checked against any meeting) and one line
> naming what lies outside the read surface, all only when the record carries a timing block, so
> every report without one is byte-identical. A timing report composed before that mission carries
> the earlier one-sentence NOT-checked line, which the current composer no longer writes. **Its
> compatibility (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002, a corrective candidate):** the
> package check admits exactly two compositions of a package's frozen records, each compared whole
> and byte for byte as the report is read — the current one, or the one earlier composition
> (`compose_legacy_run_report`: the report the kernel composed from
> CURR-ASSESSMENT-GUIDE-METADATA-V01-003 through canonical main eaede8f, identical except that
> every meeting without a time plan carries the earlier sentence). A mixture of the two wordings,
> an edited line, or any normalization refuses; the producer writes only the current composition;
> and every other check still runs on the record itself, so a named timing contradiction refuses
> whichever wording the report carries. It recognizes a wording, not a producer: the report and
> receipt carry no trustworthy format identity, so an earlier-form report never shows that the
> newer named-claim check ran when it was written, and a current package whose report were
> replaced by its own earlier composition would validate too — it would disclose less, while its
> record still passes every current check. Only synthetic evidence packages carry a timing block,
> and none is rewritten.
>
> **Coverage limits of the pacing scan, stated (V01-003; this replaces V01-002's narrower
> "weeks and week-level prose are not read", which is no longer true).** NOT read: the practice
> appendix — each problem's title, use case (the committed fixture's "recover the week's earlier
> moves in three minutes" is such a text), prompt, answer cue, wrong turn, and follow-up, and the
> chooser table — because those are problem texts, not pacing, and a student-facing prompt may
> legitimately carry a time figure; the profile's own presentation strings (the status banner,
> role labels, appendix heading and intro, and the `drafted_point_of_use_cue` fallback the
> composer prints when a claim carries no cue of its own — a governed record, not guide text);
> and the derived time-plan and workload lines, which are projections of blocks the checker holds
> equal to the plan's derivation and agree by construction. A cue field on a non-mathematical
> suggestion claim is enumerated and read though the composer does not print it (a conservative
> superset). A time claim naming no allocated assessment — guide-level, or on a meeting without a
> time plan — is read and reported, not checked; on a meeting without a time plan a claim naming one
> is checked against that assessment's own allocation, and the meeting's own time is not checked.
> Attribution of a sentence to an assessment is by public label or family word at sentence
> granularity, so a sentence naming an in-class assessment and stating teaching minutes refuses
> conservatively and must be split — and since the named rule became uniform this conservatism
> reaches meetings without a time plan too ("review last week's quiz for 10 minutes" on such a page
> is now held to this week's quiz allocation and refuses); the
> parsable time vocabulary is closed (digits, one..sixty, minutes/mins/hours, qualified forms,
> `N-minute`, the hour phrases) and anything else refuses as unverifiable where a check is owed.
> Workload durations stated in prose ("the homework takes 80 minutes") are not checked against
> the workload block: bound to a meeting they count as class activity, guide-level they are
> reported as not checked. A plan that declares no allocation and binds a 0.1.0
> or absent projection gains no key and re-measures exactly as before; `KERNEL_VERSION` stays
> 0.14.0 because the plan checker and every receipt require equality with it and a bump would refuse
> re-measurement of every existing real package. Proof:
> `scripts/validate_v3_assessment_guide_metadata.py` (producer -> serialized export -> this kernel,
> with the printed PDF text asserted).

## 5. Plan, summary, approval

The resolved plan binds: course/offering/term identity and the optional named instructor; the
selected week; every source by path and digest with the syllabus's verified facts; the
schedule-derived ordered meeting instances with their dates, weekdays, slots, and times; the carried
instructor decisions; **both profile pins** (content shape and print presentation, each by exact id,
version, path, and digest); the declared extra-problem reserve target; the internal package root;
the clean-PDF delivery target; the privacy ceiling; and any unresolved blockers. Its **canonical
digest is its material identity** — drift anywhere refuses as MATERIAL DRIFT at every seam.

`prepare_plan` emits three digest-scoped immutable artifacts: the resolved plan, the plain-language
summary, and the unfilled approval template. The summary discloses, in ordinary language and with no
machine vocabulary or file paths: the product and audience; the offering, term, week, and scheduled
meetings with their times; every source named in plain words with a short **fingerprint** of the
exact bytes bound; the source-authority order; the document's three-layer shape and the absence of a
feedback page; the reserve target and what it means for this week; the visual posture; both
governing shapes and the standing owner decision that fixed them; the carried decisions and the
still-open ones; the
graded-work planning status **and whether it is essential**; the internal package location; the
clean-PDF location; and what one yes does and does not grant. It self-refuses on machine vocabulary
and asks exactly one question:

> Approve this Weekly Instructor Guide plan and create the private guide package and clean teacher PDF?

`record_approval` RECORDS an affirmative decision a named human already made. It never decides,
infers, defaults, or auto-confirms; a negative, unclear, missing, or template response writes
nothing; the approver passes the repository's human-authorship gate and is never the recorder. The
approval binds the plan by filename and canonical digest, the summary by name and byte digest,
**both** the internal target and the clean-PDF target, the approved scope, and the explicit all-false
negative-authority block — which now names `distribution` alongside publication, deployment, LMS
write, release, promotion, private-assessment access, companion access, correctness acceptance,
accessibility sign-off, and pedagogical acceptance. **Producing a private PDF is not sending,
emailing, printing for anyone, posting, publishing, releasing, or accepting it.**

## 6. The document grammar — three layers

The guide is a record first and a document second. Every atomic claim carries exactly one register —
`derived`, `selected`, `guide_suggestion`, `common` — and attribution is TOTAL and EXCLUSIVE in the
record. A `selected` claim is an exact deterministic projection of one carried human decision
(whitespace normalization only, never paraphrase). The rendered page prints no register mark, label,
or legend. `section_variable` is structurally unusable: this guide binds one offering and has no
other offering to leave a slot for.

**Week layer:** course/week identity; end-of-week learning goals; the week-level instructional arc;
an optional shared invented example or data object; and concise week-level teaching principles,
cautions, or preparation facts.

**Meeting layer**, instantiated once for every scheduled meeting and no others: exactly one move to
land; an optional opening move; a teaching visual, table, or board object at its intended point of
use; a small profile-bounded set of possible prompts; a flexible lesson flow; an anchor example;
likely confusions; a quiet-room fallback; an explicit in-scope/out-of-scope boundary; a brief closing
check; and an **optional, bounded** notes area — zero notes is valid.

**Appendix layer:** instructor-only extra practice, clearly marked unassigned and ungraded; a
**renderer-derived** chooser; the repeated structured problem cards; and the final privacy/use
disclaimer.

**There is no dedicated feedback or notes page.** Post-use observations belong in an internal
human-authored record outside the teacher-facing artifact; a feedback surface in the visible document
refuses, and the profile refuses any role whose identity names one.

**The offering boundary is a mechanism.** Dates, weekdays, slots, and times reach the page ONLY
through the plan's schedule-derived instances: the document record carries scope ids and labels and
no dates at all, so a date-bearing meeting field refuses, and a raw clock time or ISO date inside
free claim text refuses as a logistics fact arriving outside the schedule authority. Every free text
the document would print is additionally screened for LMS shells, office hours, rooms, due-date
phrases, student-data carriers, email and phone shapes, internal/machine language, and any person the
plan does not explicitly carry.

## 7. The structured extra-problem reserve

Extra problems are never flattened into undifferentiated claims. Every problem carries a stable
identity, a deterministic contiguous order, a title, a kind, an instructional posture, meeting
applicability or flexible status, a use case, a student-facing prompt, an expected reasoning or
answer cue, a common wrong turn, an optional follow-up, and the **exact guide-authored origin
literal** asserting it was authored for the guide and is not an assessment item. Optional arithmetic
evidence is **re-computed** through a closed `+-*/()` grammar over exact rationals and compared to
the declared value; a declaration that does not check refuses.

The plan declares the reserve target and may **raise** the pinned profile's floor but never lower it;
the provisional floor is two problems per scheduled meeting, additional flexible problems are
permitted, and **no total is fixed**. The appendix chooser is derived from the cards themselves, so
it cannot drift from what it routes to.

**Answer cues are admissible precisely because the prompts are guide-authored and ungraded.** Any
problem or cue referencing or derived from a private assessment, an assessment bank, a key, a rubric,
a secure scenario or variant, or student work refuses. The checks verify structural completeness,
arithmetic-consistency evidence, origin declarations, and boundary compliance — and **never** that a
problem is pedagogically viable.

## 8. The print-native visual model

Content authority and print authority are **separate records**. The content profile
([`template_profile:instructor_guide_weekly_guide`](../template_profiles/instructor_guide.weekly_guide.yml))
owns what the guide says; the print profile
([`template_profile:instructor_guide_weekly_guide_print`](../template_profiles/instructor_guide.weekly_guide_print.yml))
owns how it looks and prints. Neither can satisfy the other's pin: each is its own closed template
kind.

The print profile governs US Letter geometry with printable margins; a compact stone/neutral palette
with **exactly one** restrained accent whose every distinction is duplicated by a word or a rule;
body text no smaller than **9.5 pt** and information-bearing visual text no smaller than **8 pt**;
selectable text for meaning-bearing labels and values; the layout-integrity obligations (no clipping,
overlap, orphaned heading, unexpected blank page, or margin escape); no external font, image, script,
stylesheet, or network dependency; a clean teacher-facing title, identification strip, and footer;
and a closed forbidden-language posture — no agent, generation, repository, schema, validator,
pipeline, machine-state, digest, or local-path language anywhere in the visible document, screened
over the composed text **and** the extracted PDF text. A word that a course also teaches with is refused
only inside an internal phrase: the agent of a force, an oxidizing agent, heat generated by friction, a
corn kernel, schema theory, a manifest variable, data governance, the canonical ensemble, and a shift
register all pass, while "curriculum agent", "agentic AI", "AI-generated", "draft kernel", "manifest
schema", "program manifest", "governance record", "canonical record" and "register mark" refuse.

**Refused even alone.** These name this tool's own machinery, and the screen keeps no ordinary sense for
them: `harness`, `validator`, `checker`, `resolver`, `runbook`, `toolchain`, `yaml`, `sha256`,
`template_profile`, `control_ref`, `gate_status`, `_state`, `machine state`, `state directory`,
`run state` and `approval record`. **End of the list.** A guide that needs one in another sense says it
another way: "use the wind's energy" for "harness the wind", "a name server" for "a DNS resolver", "spelling
software" for "a spell checker". `weekly-guide-document-check` quotes the word before production.

Five **general** print-native primitives: an ordered card flow, a semantic table with word-labelled
emphasis, a small classification card grid, a labelled comparison plot, and a claim/reasoning ladder.
They are named by what they do, never by any week's role names. A source visual is never blindly
shrunk into the PDF: it may be **adapted** into a print-native representation only when its record
states the source concept, the information that must be preserved, the print representation kind, its
placement, a textual/semantic description, and — where relevant — its projection/use posture.

**Extent posture is split.** The core prefers one overview page plus one page per scheduled meeting;
the appendix flows separately and may add pages. No universal total-page count is imposed.

## 9. One canonical record, three outputs

There is ONE canonical structured document record. The instructor-facing **Markdown**, the
self-contained **HTML**, and the printed **PDF** are all mechanically composed from it — never
separately hand-maintained, which is exactly what the prototype's own feedback log recorded as a
standing limitation. The package check re-derives both the Markdown and the HTML and refuses a tree
whose bytes do not equal the recomposition.

The governed internal package carries the frozen plan, the approval, the canonical document record,
the composed Markdown, the self-contained HTML, the PDF, the render evidence, the receipt, the run
report, and the preserved revision lineage. **The teacher-facing delivery surface receives only the
clean PDF.**

**Production and delivery are ONE recoverable lifecycle** (repaired under V01-004). Delivery runs
behind an owned bracket, `_state/weekly_instructor_guide/delivery_transaction.yml`, and the order is
the guarantee: the destination is **surveyed before anything is mutated**, the bracket is written
before the destination is touched, the delivered bytes are verified against the package's own PDF,
the bracket is promoted to `delivered`, the terminal is appended, and the bracket is removed last.
So:

- a `produced`, `rerendered`, or `delivery_recovered` terminal means **both** that the complete
  package validates **and** that the approved external PDF exists and hashes to the package PDF —
  and every such terminal binds the destination and the delivered digest, making that one claim;
- **settlement never concludes success from receipt headers and a governed digest alone**: it
  validates the complete package, the runtime records, the PDF and evidence bindings, exact
  membership, and the delivery state, and it completes an interrupted delivery before recording
  anything. The same is true of POST-TERMINAL CLEANUP only from V01-008 onward — see §12e;
- ownership evidence is **two-sourced** — the ledger's last delivery binding and a standing
  bracket — which is what distinguishes *not yet delivered*, *delivered but terminal missing*,
  *prior delivery standing*, and *foreign or ambiguous*;
- **initial production never adopts an existing destination**, even when its bytes match: matching
  bytes are not ownership;
- **revision and rerender replace a delivered PDF only when its current bytes are the ones this
  approval recorded**; a foreign or edited destination is STOP AND FLAG;
- **a missing delivery after a recorded terminal is never ordinary idempotent success** — it is
  recovered as `delivery_recovered`, a governed act with its own event, or refused;
- stray internal files, link-backed state, a stranded partial delivery, and foreign destinations are
  detected **before** any write.

**The zero-mutation claim, stated as a ceiling rather than a universal** (corrected V01-005; the
earlier sentence claimed *every* STOP AND FLAG was proven, which the adversarial matrix did not
cover). What is proven, by cases that snapshot and compare a shared tuple — the package root, the
staging tree, the displaced predecessor, the attempt history, the delivered PDF, and the delivery
surface's whole parent directory — is the ENUMERATED set: a foreign destination or an internal stray
planted after promotion; a damaged promoted PDF, receipt, or governed input; unaccounted membership
in a promoted tree; and a stranded post-terminal bracket naming another run, another destination,
another delivered digest, a foreign record version, or still standing in `delivering`. Each of those
cases additionally proves the staging marker is **still present** after the refusal, which is the
concrete form of "settlement mutated nothing".

What is *not* claimed: that every conceivable STOP AND FLAG path in the kernel has such a proof.
The unenumerated ones are refusals with the same message discipline and no case behind them.

**Rendering** is the locally installed browser, run headless with an isolated user-data directory,
background networking / extensions / sync / component updates disabled, and browser headers and
footers off, printing the composed self-contained HTML to PDF. The sheet count comes from the PDF
itself (`pdfinfo`) and the content-page count from extraction, so a genuinely blank page is caught
rather than counted as content. Byte reproducibility is **measured** by two independent prints and
recorded honestly; no cross-machine or cross-version claim is made, and the browser's own
Creator/Producer metadata strings are an accepted, recorded residue.

## 10. Lifecycle

Unchanged in shape from the sibling kernels, and unchanged by this reconciliation:

- owned same-volume staging (`.<name>.wig-staging`, ownership-marked), full validation in staging by
  the independent package check, then one atomic promotion, then delivery of the clean PDF;
- no overwrite or adoption of unowned, foreign, or link-backed target state — ever;
- a per-approval lock; a dead run's lock is never auto-released;
- an append-only, hash-chained attempt history in the harness repository, one terminal per attempt,
  at most one initial production per approval, corruption reported and left byte-identical;
- idempotent recognition of a matching prior success, validating the COMPLETE standing package;
- modes `initial`, `revision`, `recovery`, `rerender`, `delivery_recovery`; events
  `attempt_started`, `produced`, `attempt_failed`, `recognized_prior_success`, `rerendered`,
  `delivery_recovered`. The attempt history is `ledger_version` **0.4.0** with a matching chain seed
  (`weekly_instructor_guide_approval_exercise/0.4.0`); it moved at V01-009 because the rerendered
  terminal now binds the exact bytes of the render bracket it completed. This document said 0.2.0
  until V01-008 corrected it, while the runtime had written 0.3.0 since V01-007:
  V01-004 changed what a terminal means while leaving the version at 0.1.0, so histories of two
  different grammars declared the same version. Re-versioning re-seeds every chain, which means a
  history of the older grammar is unreadable here and a human archives it — affordable only because
  this candidate is synthetic-fixture-only and no real history exists;
- a **delivery bracket** brackets the clean-PDF delivery, cross-bound to the approval, run, mode,
  plan, target, destination, standing package PDF, standing receipt, governed digest, and the prior
  recorded delivery. A bracket that merely parses is not evidence: a stale or foreign one is STOP AND
  FLAG, and a bracket is removed only by the run that wrote it, only in state `delivered`, and only
  when its delivered digest is the one the terminal binds;
- **a terminal and its cleanup are one recoverable act.** Settlement reads the whole world first,
  then FINISHES an owned post-terminal cleanup — appending nothing, because the terminal already
  stands — and only then derives anything. Entering settlement over a half-finished settlement
  finishes it. Before V01-005 a hard stop between a terminal append and its cleanup left no dangling
  attempt while ordinary package validation refused the leftover transient, and the valid world was
  unrecoverable through every seam;
- the promoted staging marker is shed **last**, so a settlement refusal has genuinely changed
  nothing rather than merely saying so. **Same-plan revision** covers wording and
  prompt corrections, arithmetic repairs, problem refinement or replacement within approved scope and
  coverage, print layout and legibility repair, and recomposition from the unchanged authoritative
  record. **A fresh plan and approval** are required for material changes to course/term/week/meeting
  identity, source snapshots or the authority hierarchy, audience, selected pedagogy, either profile,
  problem coverage outside approved bounds, the assessment-metadata boundary, or either target;
- **a rerender re-prints the standing composed presentation**: it may replace render evidence and the
  delivered PDF, and never the approved guide record or its composition;
- exact recovery reconstructs the governed guide from its bound bytes and refuses a materially
  different rebuild (`RECOVERY MISMATCH`);
- deterministic settlement after interruption wherever the disk evidence permits exactly one answer,
  and **zero-mutation STOP AND FLAG** wherever the state is ambiguous, foreign, malformed,
  link-backed, or digest-inconsistent. The whole-world byte snapshot — target, staging sibling,
  displaced predecessor, ledger, both transaction records, the delivered PDF, and the delivery
  surface's whole parent — proves the ENUMERATED set §9 lists, **not** every such path; the
  unenumerated ones share the message discipline and have no case behind them. (Corrected V01-006:
  this bullet restated the universal claim §9 retracts sixty lines earlier.)

## 11. Human-reserved boundary

The harness may draft labelled suggestions within the approved profile. It may **not** infer a human
choice; treat use, survival, or lack of correction as selection; certify pedagogy or accessibility;
decide which example is best; decide that a problem is pedagogically viable; or carry individual
student accommodation information. General accessibility and presentation strategies appear only when
carried by a named human decision or clearly marked as a suggestion under the profile.
Student-specific accommodation records, identities, communications, grades, performance, and LMS data
are forbidden.

## 12. What is implemented, synthetic, proposed, and absent

**Implemented (as active code and records):** TWELVE contracts, each with its own registered
executable checker (plan, approval, content profile, print profile, schedule, instructor input,
document, extra problems, assessment projection, runtime records, package, and — added by the
V01-019 activation — the owner/default authority). The delivery bracket still EXTENDS the
runtime-records contract rather than adding a family of its own; the twelfth exists because the
default authority is a genuinely separate governed object with its own grammar, its own
immutability rule, and its own two-way binding obligation, not to reach a number. The kernel module
`scripts/_weekly_instructor_guide.py`; this product's own screens
`scripts/_weekly_instructor_guide_screens.py`; the two AUTHORITATIVE profiles under their own closed
template kinds (originated as `proposed`, and `lifecycle: active` and SELECTED since the 2026-08-28
owner epoch — each now naming its `selection_decision_ref` back, while keeping
`validation_scope: synthetic_fixture_only`, because selecting a profile is not validating it); the
runbook (now active — see the status note above); the doctrine control; the dedicated validator; and
the wiring (registry, provenance, bootstrap, suite).

**Synthetic evidence only:** every fixture is wholly invented — a fictional course offering, an
ordinary three-meeting week with real-calendar-valid dates, an assessment-bearing week reached only
through the closed projection, a synthetic human-input record, a seven-problem reserve, and five
print-native visuals. The dedicated validator exercises the complete lifecycle in isolated temporary
directories outside the repository, including real local prints. No real course, real assessment,
active state, or existing worktree was read or touched.

**Selected and active (2026-08-28, mission CURR-WEEKLY-INSTRUCTOR-GUIDE-NORMAL-PATH-ACTIVATION-V01-019):**
both profiles' selection; the runbook's activation (`runnable: true`, `execution_classification:
operator_guided`); and the operator interface — five explicit `weekly-guide-*` subcommands on
`scripts/authoring_cli.py` (a sixth, `weekly-guide-document-check`, was added on 2026-12-12: §12p). What was *proposed* before that date was the architecture, and it was
reviewed across V01-004 through V01-014 before any of this was selected.

**Selected and active since 2026-10-02:** the teaching format's pair (§12n), by Matt Hester's owner
epoch of that day, which the current-default selector names; it is the pair every NEW plan inherits,
and each week of a new Program plan with it. The first format's pair above stays active and on disk
for every plan that bound an earlier epoch.

**Absent, deliberately, and still absent after activation:** any intent routing (v3 has none
anywhere — an operator selects a command deliberately); any apply, promotion, publication,
deployment, release, distribution, or LMS path; any key, solution, rubric, scoring, secure-variant,
or companion capability; and any pedagogy, correctness, accessibility, timing, or completeness
claim. This list formerly ended "and any governed Assessment Program export authority"; since the
2026-09-12 candidate (§4) a grammar 0.3.0 planning export carries the AP-owned producer's own
authority literal, admitted by this kernel only against the exact calendar the plan binds, only
through the execution-scope rule (on the ordinary path an ordinary export, since the owner's
activation of the seam on 2026-09-23; in-process synthetic evaluation otherwise), and no timing
claim follows from it — a planned duration is a declared expectation, never a measurement.

**Not on that list, because it is an authorization boundary rather than an absent capability:** a
real-course run. Both profiles declare `validation_scope: synthetic_fixture_only`, and selection
authorized **no real-course run here**: every one is its own separate human decision, and the one the
capability matrix records (the four Program children of 2026-08-30) ran under exactly such a decision.
Those records state scope and authorization; they are not a census of what has been executed, and
nothing in this repository establishes one.

> **Corrected 2026-09-08, refined 2026-09-09.** This list previously also named "the whole-course
> Instructor Guide Program" as absent, which was true of the 2026-08-28 activation and stopped being
> true on 2026-08-29. The Program is SELECTED and ACTIVE — a thin parent over this kernel, with three
> explicit commands and its own model
> ([`instructor-guide-program-model.md`](instructor-guide-program-model.md)). Its declared
> lifecycle-validation evidence is likewise `synthetic_fixture_only`, and the 2026-08-29-r1 epoch
> records that the four-week pilot is a **separate governed operation requiring its own exact plan
> and named-human approval**. That operation was carried out on 2026-08-30 and is recorded in the
> capability matrix (see [`instructor-guide-program-model.md`](instructor-guide-program-model.md));
> the earlier wording here said it "has not begun", which was a claim about execution history this
> documentation could not support either way.

## 12a. Corrections of record

**From V01-002** (the first packet overstated these; the corrections stand): the kernel module was
approximately 2,263 lines at that review, not ~1,500; "six contracts with five registered checkers"
was not a 1:1:1 identity; "no student data" was never PROVEN by a token scanner — the screens plus
the required human privacy attestation REDUCE RISK and do not prove universal absence; a free-text
provenance sentence never established Assessment Program authority; "the kernel never opens AP
material" is a claim about ABSENT CODE PATHS, which is distinct from documentation that merely names
the separate companion product; and PDF reproducibility is a measured local property, never a
portability guarantee.

**From V01-004** (independent review returned V01-003 for repair; these are the findings, recorded
rather than smoothed over):

- **the delivery gap was real.** V01-003 could promote a package, be interrupted before delivery,
  and then have settlement append a successful terminal from receipt headers alone — with no
  delivered PDF — and its own strengthened case did not check the destination. The rerender path
  had the same post-swap gap, and delivery overwrote the destination before looking for an internal
  stray beside it. Section 9 describes the repaired lifecycle;
- **the offering was bound in the plan and nowhere else.** The schedule and instructor-input
  records carried only course label and term, so a sibling offering's calendar or teaching
  decisions would have validated;
- **the meeting-scoped controls were not meeting-scoped.** The profile declared
  `selection_scope: meeting` for three controls the instructor-input grammar could not express, so
  one meeting's decision could ground another meeting's claim, and the declared `option_set` and
  `value_shape` were decoration nothing validated;
- **three different learning authorities shared one role name**, with incompatible source
  permissions, and `setdefault("conflicts", [])` implied a contradiction-discovery the kernel never
  performed;
- **the print profile was not fully authoritative.** Extra-problem prose printed at 9.0 pt beneath
  the profile's own 9.5 pt floor, several sizes and two colours were hard-coded outside the
  profile, font embedding was a one-time observation rather than a runtime invariant, and the
  ordered card flow admitted 2–6 cards while laying out only 2–4;
- **the separation language overclaimed.** "Proves" was wrong: the mechanisms establish an
  execution boundary and detect declared cases, and a model-authored origin literal is not
  independent provenance;
- **and the V01-003 packet's own claim that its records were internally coherent, and that all
  delivery and STOP states were proven, was false** in exactly the ways above. It is corrected here
  and in `migration/PROVENANCE.md` rather than quietly restated.

**From V01-003**, recorded so the reconciliation is not read as more than it is: the earlier
candidate's section-neutral audience was a **product** mismatch, not a defect in its enforcement —
the old screens did what they said, against the wrong product. The blank-page guard added here caught
a real defect in this mission's own first stylesheet (a break-after plus a break-before claimed an
empty sheet) and then a real defect in this mission's own counting (a trailing form feed read as a
sheet); both are recorded in the mission's failed-attempt account rather than smoothed over. The
five visual primitives are a **generalization** of one successful prototype, not a validated visual
system: no rendered page has been reviewed by the person who would teach from it.

## 12b. Corrections of record — V01-005 (second independent review)

Six defects were returned by a second independent review and are corrected here rather than in the
prose above, which stands as history.

**A — production and delivery are now one recoverable lifecycle.** Every seam appended its terminal
and then removed its cleanup evidence; a stop in that window produced a world no seam could recover.
The kernel now carries `_full_state_survey` (read-only), `_owned_cleanup_residue`, and
`_finish_owned_cleanup`, which finishes a standing terminal's own cleanup and appends nothing.
Settlement runs the finisher first and is therefore re-entrant.
TWENTY-TWO named failure-injection points bracket the render, terminal, and cleanup boundaries of
production, revision, rerender, delivery, delivery recovery, settlement, and the unified cleanup
planner itself, and — since V01-009 — the private render seam. **All twenty-two are reached AND
fired at runtime by named cases** — WG120 records
what execution actually touched and compares it to the declared set, so a case that merely mentions
a point name counts for nothing. (V01-007 reduced the count from twenty-five: six seam-internal
boundaries dissolved when the bespoke post-terminal sequences were replaced by the one planner, and
they were removed because those mutation boundaries genuinely no longer exist, not to improve a
percentage.)

**B — settlement is full-state-first.** The whole world is read BEFORE the first mutation (the
earlier phrasing, "nothing is read after the first mutation", said something weaker and different —
reading after a mutation is fine; deciding before reading is not), the staging marker
is shed last, a damaged fresh promoted package STOPs AND FLAGs instead of shedding its marker and
recording `attempt_failed`, a tree carrying no attributable receipt is never reclaimed, and the
displaced predecessor is validated as a complete package before it is moved back.

**C — the delivery bracket is cross-bound.** Record version 0.3.0 (V01-007 moved it from 0.2.0 when
the two exact prior facts replaced the single ambiguous one; this line said 0.2.0 until V01-008
corrected it), every key required, and validated
against the live approval, the run and mode being settled, the plan, the target tree, the approved
destination, the standing package and receipt, the governed digest, and — where no terminal shadows
it — the history's latest delivery. Removal is identity-gated exactly as the staging marker's is.

**D — the typed-value side channel is closed.** Every string leaf of every value shape is screened
exactly as the statement is, through one canonical mechanism per concern; the leaf walk is generic,
and a leaf must *be* a string rather than stringify into one. No successor surface imports the legacy
section-neutrality lexicon; only its section-number probe was deliberately not carried forward,
because a course-offering-bound product legitimately names its own offering.

**E — the pinned content profile is the control authority.** Control identities, scopes, option sets,
and value shapes are read from the profile and passed to every consumer as one normalized model; no
second table of control semantics exists. The pin resolves by exact path **and** exact digest, both
required — it previously resolved by scanning for a matching id with the digest optional, so
"digest-verified authority" was not literally true. Materiality is proven in both directions:
tightening a declaration refuses a record the canonical profile admits, and widening an option set
admits a value it refused.

**F — the records were reconciled to the code**, including the honest statement that re-versioning
the attempt history strands older histories with no governed remedy, and the honest statement that
lineage *completeness* is not claimed because exact recovery legitimately rebuilds a tree without its
historical archives.

**What did not happen:** no redesign, no twelfth contract/check/executable/profile, no second normal
profile, no selection record, no Instructor Guide Program, no activation, and no real-course use.

## 12e. Corrections of record — V01-008 (fourth independent review)

A fourth independent review returned two runtime defects, four missing evidence classes, one stale
validator case, and a set of governing statements that had drifted ahead of the code. Everything
above stands as history; these are the corrections.

**A — post-terminal cleanup now proves the package before it destroys the evidence.** The V01-007
planner corroborated each leftover against the standing terminal — the bracket against its digests,
the render transients against their transaction, the predecessor against the revision terminal — and
corroborated *nothing about the package those leftovers stood inside*. So an extra member, an absent
member, a tampered frozen record, or tampered render evidence left the tree "explained", and cleanup
went on to remove the bracket, the render residue, the displaced predecessor, and the marker: the
only surviving evidence of what had happened. The package check now runs as the final gate before
the first mutation. Two consequences are stated exactly: the preview binding it measures against is
the **standing terminal's**, not the production-era receipt's, so a legitimately rerendered package
is not forced back to a preview its own receipt never named; and the former `settling=True` blanket
is replaced by an **explicit, closed, digest-bound admission set** naming each temporarily tolerated
member and the digest the record that explains it carries. Where no record binds a member's bytes —
the owned staging marker, the render transaction — the mapping names it with an explicit null and
says so, rather than measuring a file against itself and calling that corroboration.

**B — "nothing to do" is now a conclusion rather than an early exit.** The survey classified the
staging sibling and the target marker, and the residue census then omitted both. A world whose only
anomaly was a staging sibling — or a foreign or malformed marker on the promoted tree — produced an
empty residue set, the finisher returned "nothing to do", and the two checks written to refuse those
exact states were unreachable. An ordinary re-entry then appended `recognized_prior_success` over
it. A staging sibling now refuses in **every** non-absent state: owned, foreign, malformed,
unaccounted, and link-backed. An owned one is still not removable — approval and plan identity say
whose it is, never which run made it, and after a terminal no dangling attempt remains to claim it.
The existing distinction between an attributable promoted-tree marker and an unattributable sibling
tree is preserved; no deletion authority was widened anywhere.

**C — exact membership runs in both directions.** The package check swept for unaccounted files and
never required declared members to be present, so a package missing its run report was called closed
by every pass in the kernel. Absence is now a refusal, and the checker's own self-test exercises it.

**D — the evidence that was missing is now execution.** Twenty-five named cases were added
(WG135–WG159), taking the dedicated validator from 145 to 170 cases at 0 errors, and all 145 earlier
cases were preserved unchanged: post-terminal closure under a
standing terminal and bracket (extra member, missing member, tampered governed member, tampered PDF,
tampered receipt, tampered render evidence), plus the case where the bracket is already cleared and
the predecessor still owed — the one window where the closure gate is the *only* package validation
on the path; the staging sibling as the sole anomaly in each of its four classifiable states and as a
link-backed root; a foreign target marker and a malformed one, each with nothing standing beside
it; a staged preview and
staged evidence with no render transaction; the full-chain control-bearing-kind rename and the
retired name's refusal in that same world; and the two exact prior facts driven through the real
kernel under revision, rerender, delivery-recovery, and recovery. **Stale case WG100 was replaced**:
it mutated `prior_delivery_sha256`, a field V01-007 had retired, so what it actually proved was that
the closed-shape check rejects an unknown key while its name claimed a prior-delivery binding it
never touched.

**E — the decision-kind rename claim is established rather than asserted.** WG149 builds a complete
profile world in a temporary directory, renames the control-bearing kind, updates that world's own
profile declarations and instructor-input decision, recalculates the profile digest, repins the
temporary plan, and drives profile validation, instructor-input loading, the carried-decision index,
resolved plan decisions, selected-claim document validation, package validation, and production
through the real successor chain. WG150 proves the retired name refuses in that same world. The
repository's canonical profile is never rewritten, even temporarily. The last two consumer
*diagnostics* that still spelled `teaching_control` into a refusal message now name the pinned
profile's own kind.

**F — versions moved only where meaning moved.** `KERNEL_VERSION` went 0.5.0 → 0.6.0 because cleanup
semantics changed materially, and the synthetic request fixture was repinned with it. The delivery
transaction and ledger grammars stayed at **0.3.0** with the chain seed aligned, because neither
shape nor event vocabulary changed; the contract and this document had said 0.2.0 since V01-007 and
were simply stale. The content and print profiles were **not** bumped: a mission running is not a
reason to move a version.

**What did not happen:** no new contract, check, executable, helper module, profile, fixture path, or
artifact category; no selection record; no resolver or CLI route; no path added or removed; no
activation; and no real-course use. `runnable: false`, lifecycle `proposed`, and validation scope
`synthetic_fixture_only` are unchanged.

## 12f. Corrections of record — V01-009 (fifth independent review)

A fifth independent review returned five integrity defects and one stale statement. Everything above
stands as history, including the claims corrected here.

**A — link-before-read is now literal, not positional.** The package checker recorded a link finding
and then carried on into record loading, digesting, and recomposition, so a package reported as
link-backed was read anyway. The full-state survey classified package ROOTS and then opened the
marker, receipt, render transaction, governed inputs, and preview without classifying any of them.
The classification now sits at the two seams every read passes through — the hashing seam and the
YAML seam — plus an explicit member sweep in the survey, and the checker RETURNS on its first
finding with link-backed directories pruned so the walk can never descend through one. The platform
ceiling is unchanged and restated: creating a real junction needs elevation this session does not
have, so the canonical detector is driven at its seam. What is proven is that every consumer
consults the detector before its first read and refuses on a positive result; the detector's own
behaviour against a real reparse point is **not** proven here.

**B — membership is closed over directories, and lineage is attributable.** The sweep classified
files and said nothing about directories, so an unexpected directory — including an empty one, which
no file-level rule can ever see — passed as a closed package, and any directory nested below
`receipts/` could carry a receipt-shaped basename that the top-level lineage rules never reached.
The required directory structure is now exactly what the canonical member paths imply, and every
present archive must be a direct, regular, non-link file that parses, hashes to its own name,
validates as a receipt of this approval, plan, and target, and — wherever attempt history is
available — was recorded by an earlier produced event. Lineage validation lives in ONE authority in
the runtime-records checker, which the package checker delegates to. **Completeness is still not
claimed**, for the same reason as before: exact recovery legitimately rebuilds a tree without its
historical archives.

**C — recursive deletion is fail-closed, and private render scratch is attempt-owned.** The removal
helper suppressed every error and never looked afterwards, so a child that would not delete left the
caller reporting a completed cleanup — and callers then emitted refusals asserting "nothing was
removed" over a tree that had been partly destroyed. Every destructive target is now resolved,
link-classified, and affirmatively attributed before the first byte goes, its absence is verified
after, and a survivor produces a **PARTIAL CLEANUP** refusal naming the exact surviving paths.
Separately, the composed HTML, both printed PDFs, and the browser's own user-data directory were
being written into an anonymous `wig-render-*` directory in the system temporary directory, where a
hard kill stranded instructor-facing bytes that no governed record named. Scratch now lives inside a
tree the attempt already owns: the staging tree for initial, revision, and recovery — its staging
marker *is* the ownership record — and, for a rerender, whose target is a standing package rather
than disposable staging, a reserved path recorded in a two-phase render bracket written **before the
first byte is printed**.

**D — every cleanup admission is byte-bound.** Two admissions carried explicit nulls, the marker was
additionally tolerated by a parallel `staging=True` widening, and the render transaction's expected
digest was derived by hashing that same file at cleanup-plan construction — self-measurement, which
proves only that a file hashes to its own hash. The rerendered terminal now binds its bracket's
exact bytes exactly as a delivery-bearing terminal has bound its delivery bracket since V01-007, so
the ledger version and chain seed moved together. Where no external record authors a member's bytes,
the mapping carries an **integrity snapshot** taken by the pass's own survey, labelled as such: it
proves the object deleted is the object validated, and claims nothing more. The parallel staging
widening is gone from the settlement path, admission keys are constrained lexically to a closed set
of canonical internal paths, and every admitted member is re-checked immediately before its own
deletion — proven by mutating a validated member through a controlled test hook in the instant
between the closure gate and the first mutation.

**E — the run report is verified rather than counted.** It was required to be present and never
checked for what it said, while carrying exactly the five things OPERATING_RULES §10 obliges a run
report to separate. It is now recomposed deterministically from the frozen plan, guide record, and
receipt and compared byte-for-byte. Recomposition was chosen over digest binding on architectural
merit: the report is a pure projection of records the package already validates, so nothing needed a
new grammar or a version move, and it is deliberately **not** added to `GOVERNED_RELS`, which would
change every existing governed digest and bind a derived projection as though it were a source.

**F — versions moved only where meaning moved.** `KERNEL_VERSION` 0.6.0 → **0.7.0**;
`LEDGER_VERSION` and the chain seed 0.3.0 → **0.4.0** together; the render transaction became
versioned at **0.2.0** (it had been unversioned, so 0.1.0 was implicit). `DELIVERY_TX_VERSION` stayed
at 0.3.0 because the delivery bracket's shape did not change. The content and print profiles were
**not** bumped. The plan contract's `kernel_version` comment had said 0.4.0 since V01-005 while the
runtime imported the constant and moved it three times; it is corrected.

**Evidence.** Thirty-seven named cases were added (WG160–WG196) and **all 170 earlier cases were
preserved verbatim — none replaced, none lost** — taking the dedicated validator to **207 cases at 0
errors**, with 22 declared failure-injection points all reached and fired at runtime.

**The zero-mutation ceiling, re-stated exactly.** Whole-world byte snapshots — package root, staging
sibling, displaced predecessor, attempt history, delivered PDF, and the delivery surface's whole
parent directory — back these enumerated refusal classes and no others: a foreign destination or an
internal stray planted after promotion; a damaged promoted PDF, receipt, or governed input;
unaccounted membership in a promoted tree; a stranded post-terminal bracket naming another run,
destination, delivered digest, record version, or still in `delivering`; a tampered member under a
standing terminal and bracket; a staging sibling in any non-absent state; a foreign or malformed
target marker; an orphan staged preview or staged evidence; an unexplained directory at the cleanup
seam; a reserved-prefix directory; and a link-backed member at the detector seam. Refusal paths
outside that list share the message discipline and have no snapshot case behind them. **No universal
zero-mutation claim is made.**

## 12g. Corrections of record — V01-010 (sixth independent review)

A sixth independent review verified four remaining defects. Everything above stands as history,
including the claims corrected here.

**A — the rerender bracket outlives its scratch.** The V01-009 failure handler carried an exact
inversion: the render seam's fail-closed `finally` raises PARTIAL CLEANUP precisely when the private
scratch could *not* be fully removed, and the handler then deleted the rendering-phase bracket — the
only durable record naming that scratch — and appended an `attempt_failed` event claiming both were
removed. Now: incomplete scratch cleanup leaves the exact bracket standing and appends **no**
terminal (the run stays dangling); re-entry recognizes the dangling attempt and the `rendering`
bracket, removes the attributed scratch once the obstruction clears, verifies absence, removes the
verified bracket, and appends exactly one truthful `attempt_failed`; a failure after *successful*
scratch cleanup settles itself only after re-verifying scratch absence and bracket identity; and a
rewritten, foreign, malformed, or wrong-run bracket refuses untouched.

**B — one lineage authority, with predecessor order.** `validate_package_runtime` still carried an
independent archive-opinion loop beside the V01-009 authority; it is gone, and both the package
checker and the runtime cross-checker demonstrably delegate to the single authority. The authority
now also establishes **agreement and order**, not only recording: the filename number must equal the
archived receipt's own `revision_seq`; full archive digests are unique; and wherever the standing
receipt's digest resolves to its own produced event, each archive must resolve to a produced event
strictly earlier in ledger order, with the event's recorded `revision_seq` agreeing. The standing
digest is supplied only where it resolves — settlement validates freshly promoted trees whose
terminal does not exist yet by construction, and for those every recorded event is necessarily
earlier. Lineage **completeness remains deliberately unsupported**.

**C — admissions are closed and non-null in the code, not only in the prose.** The V01-009 checker
documented exact digest admission and then carried `if want is None: continue` — admission by name —
plus an incoherent branch tolerating the render-scratch *directory* through a mapping whose re-bind
loop can only hash a regular file. Now: every admission key belongs to the canonical admission set
(the six temporary **files**; render scratch is deliberately excluded), every value is an exact
64-lowercase-hex digest, malformed values refuse before any member is read or hashed, and each
admitted member must stand as a direct regular non-link file whose bytes match. Render scratch is a
directory governed by rendering-phase recovery: package closure refuses it whenever it stands, and
only the exact rendering-phase bracket may remove it.

**D — genuine partial deletion, with the ownership evidence preserved.** The V01-009 obstruction
seam was consulted in a pre-scan, so every "partial cleanup" test actually proved refusal *before*
removal. The seam is now consulted per entry during removal, and the helper deletes in evidence-last
order: the staging marker falls only after all other staging content, a displaced predecessor's
receipt only after all its other content, and a rerender bracket only after its recorded scratch is
verifiably absent. A partial failure names how many entries were actually removed and never claims
zero mutation after bytes were removed. Absence is classified from `lexists` **after** link
classification, so a dangling link or reparse-point entry is never reported absent, and link posture
is re-checked before every retry. Re-entry completes a partially reclaimed staging tree (its marker
is proof) and **refuses** a partially removed predecessor with zero further mutation: its receipt
proves *which* tree it is, but nothing durable distinguishes this kernel's own interrupted removal
from foreign damage, and the complete-package destruction gate is not weakened to find out — that
asymmetry is deliberate and Matt-reviewable, not hidden.

**Versions.** `KERNEL_VERSION` 0.7.0 → **0.8.0**, with the synthetic request fixture repinned. No
record shape and no ledger event grammar moved, so the render transaction stays at 0.2.0, the
delivery transaction at 0.3.0, and the ledger and chain seed at 0.4.0.

**Evidence.** Seventeen named cases were added (WG197–WG213) and **all 207 earlier cases were
preserved verbatim — none replaced, none lost** — taking the dedicated validator to **224 cases at 0
errors**, with 22 declared failure-injection points all reached and fired at runtime. The partial-
deletion cases prove at least one non-evidence member was genuinely removed before the controlled
failure, which no earlier case did.

## 12h. Corrections of record — V01-011 (seventh independent review)

The central architectural decision of this round was made explicitly: **a partially removed
displaced predecessor must be recoverable through durable, digest-bound cleanup authority written
before destructive cleanup begins.** Everything above stands as history, including the V01-010
disposition this overturns.

**A — the cleanup transaction.** A revision now writes
`_state/weekly_instructor_guide/cleanup_transaction.yml` (record_version 0.1.0, inside the existing
runtime-records family — no twelfth contract, check, or checker) **before** appending its terminal:
the predecessor is validated complete, proven to be the exact recorded predecessor, link-classified
in full, and bound file-by-file into a closed deterministic manifest. The record is immutable,
written atomically outside the predecessor, and the revision terminal binds its exact SHA-256 —
`cleanup_transaction_sha256` is now a **required** key on every produced terminal (64-hex for
revision, explicit null for modes that cannot own predecessor cleanup, absence refused, the key
refused on non-produced events), which changes what a produced terminal means, so `LEDGER_VERSION`
and the chain seed moved to **0.5.0** together. Destruction — uninterrupted or re-entered, one
planner, one executor — reconciles the remainder as an exact byte-identical subset of the manifest
(missing members mean this attributed cleanup already removed them), rechecks each file's digest
immediately before its own unlink, keeps the predecessor's receipt last among files, verifies the
root absent, and clears the transaction only then, its terminal-bound digest rechecked immediately
before the unlink. A pre-terminal transaction authorizes nothing. Anything the manifest or the
terminal does not explain refuses before further mutation. The five interruption states — written
but unterminated, terminated but untouched, partially removed, fully removed with the transaction
standing, and cleared — are each classified from disk and ledger and each proven by a named case.
The V01-010 refuse-the-remnant disposition is history; WG201's tail is the one prior-case
modification, reported as such.

**B — exact render-bracket identity.** The immediate rerender-failure handler retains whether its
atomic bracket write completed and the exact written digest. Settlement over that bracket now
requires: lexical presence, regular non-link classification, the exact retained digest, full
content validation as this approval/run/`rendering` state and scratch identity, and a digest
recheck immediately before the unlink. A same-run rewritten bracket, a deleted known-written
bracket, a directory in its place, or a link-classified path each refuse with **no terminal
appended**; "no bracket was written" is said only when the write genuinely never completed.

**C — raw admission keys.** The V01-009 gate's `str(k).replace(chr(92), "/")` sanitised invalid
keys into valid ones. Keys must now already be strings in the exact canonical forward-slash
spelling; any backslash refuses; non-string keys refuse; nothing is normalized; audited cases prove
malformed keys and values cause zero filesystem calls. `cleanup_transaction.yml` joined the
admission set as a canonical temporary regular file, admitted only under the revision terminal's
authority digest.

**D — evidence-last, literally.** Callers pass the evidence record's exact identity into the
removal helper; the evidence is reclassified (regular, non-link) and digest-reverified immediately
before its own deletion; a **fresh closed rescan** after ordinary-member removal must prove nothing
non-evidence remains or appeared, else the evidence stays; after in-tree evidence falls, only
non-recursive empty-directory removal remains — content discovered later is never recursively
removed. The exact ceiling is stated in the policy: removal is not atomic across OS unlink/rmdir
boundaries; an interruption after evidence removal can leave only canonical empty directories,
never private content attributed solely by a deleted record.

**E — the plan contract's stale literal** is gone: the comment now states the value must equal the
imported runtime-records authority, with no concrete number to go stale a third time. No version
bump for a non-normative comment.

**F — lineage order, completed.** A genuinely later recorded receipt — well-formed, digest-named,
recorded in history, filename-consistent with its own `revision_seq` — planted in an earlier
package refuses through **both** consumers because it is not a predecessor of that standing
receipt. Lineage completeness remains explicitly not claimed.

**Versions.** `KERNEL_VERSION` 0.8.0 → **0.9.0**; cleanup transaction **0.1.0** (new);
`LEDGER_VERSION`/chain seed **0.5.0** together; render transaction 0.2.0 and delivery transaction
0.3.0 unchanged; fixture repinned; content and print profiles unchanged.

**Evidence.** Eighteen named cases added (WG214–WG231), all prior cases preserved with exactly one
tail modification (WG201, reported), taking the dedicated validator to **242 cases at 0 errors**
with **23** declared failure-injection points all reached and fired at runtime.

## 12i. Corrections of record — V01-012 (eighth independent review)

Everything above stands as history. This round made transaction identity exact and cleanup
monotonic, without revisiting the product model.

**A — one exact cleanup-transaction authority.** Creation, pre-terminal adoption, terminalization,
and post-terminal verification all resolve through **one deterministic composer**, and every
declared field is material from an explicit source (enumerated field-by-field in the runtime-records
contract). Pre-terminal adoption is **byte equality** with the composer's output, so a valid-looking
same-run record with any altered field — including `meaning`, which is now the one canonical
literal — refuses. `CLEANUP_TX_VERSION` 0.1.0 → **0.2.0**, no tolerant reader.

**B — authority comes from intended bytes.** For the cleanup transaction, both render-transaction
phases, and the staging marker: compose → serialize once → precompute the SHA-256 from the intended
bytes → write atomically → verify the standing path is a direct regular non-link file equal to the
intended bytes. That precomputed digest is the only identity a terminal may bind, rechecked
immediately before the terminal append and immediately before deletion. A digest measured from
whatever stands after a write never defines identity. Mutations after write-before-verification and
after verification-before-terminal each refuse with **no** terminal appended; "no bracket was
written" is said only when the atomic write genuinely never completed — unverified standing bytes
refuse instead.

**C — closure is rechecked at the destructive boundary.** Immediately before the first predecessor
mutation — after every validation hook — the terminal-bound transaction is reloaded and
re-verified, and a fresh, closed, link-safe reconciliation of the entire standing remainder runs
against its manifest. The receipt is classified regular/non-link before hashing or deletion; every
directory and the root are classified immediately before chmod/rmdir; deletion is never recursive.
After deletion begins, a concurrent change yields honest partial cleanup with the durable
transaction still standing — no filesystem-wide atomicity is claimed.

**D — evidence-last cleanup is monotonic.** After the in-tree evidence falls, the removal helper
never re-enters recursive enumeration or recursive deletion: retries attempt only non-recursive
removal of the known canonical empty ancestors and root, and anything else found is left untouched
and refused with a truthful report — evidence absent, unexpected content standing, never "zero
mutation", never "the evidence still stands". Where `evidence_rel` is supplied, its exact identity
is mandatory. The prior "interruption at ANY point leaves the evidence" phrasing in the kernel
docstring and contract was corrected to its true ceiling.

**E — no false absence.** `_reclaim_staging`, both failure handlers, and `_shed_marker` decide
absence from `lexists` only after consulting the canonical link detector; a standing link-backed,
dangling-link, or non-regular entry refuses rather than reading as "nothing stands here".
Reclamation validates the marker through the **complete** canonical runtime-record checker (identity
fields alone no longer suffice), and a staging tree created by the current attempt is settled only
against the marker's **creation-time intended-bytes identity** — ambiguous identity refuses with the
tree standing and no `attempt_failed` appended. The Windows junction ceiling stands as ever:
detector-seam proofs, not real reparse points.

**Superseded prose corrected (repair F).** The runtime-records contract's V01-010
refuse-the-remnant paragraph, the runbook's complete-package-before-removal claim, and the policy's
universal-evidence-survival phrasing were each narrowed to the exact evidenced behavior;
pre-terminal completeness and post-terminal manifest-subset recovery are described separately.

**Versions.** `KERNEL_VERSION` 0.9.0 → **0.10.0** (fixture repinned); cleanup transaction
**0.2.0**; `LEDGER_VERSION`/chain seed stay 0.5.0 (no event grammar moved); render 0.2.0 and
delivery 0.3.0 transactions unchanged; profiles unchanged.

**Evidence.** Twenty cases added (WG232–WG244 and WG249–WG255; the destructive-boundary matrix
holds five sub-cases inside WG244), all 242 prior cases preserved verbatim and passing, taking the
dedicated validator to **262 cases at 0 errors**, with 23 declared failure-injection points all
reached and fired at runtime.

## 12j. Corrections of record — V01-013 (ninth independent review)

Everything above stands as history. This round repaired the four blocking findings of the V01-012
closeout review; the product model is unchanged.

**What the V01-012 note overstated, precisely.** §12i-A said creation, pre-terminal adoption,
terminalization, and post-terminal verification "all resolve through one deterministic composer."
Creation and pre-terminal adoption do; terminalization binds intended bytes; but post-terminal
verification never called the composer — and could not honestly have done so, because the composer
operates only over a COMPLETE predecessor, and after an authorized partial cleanup the missing
members' bytes cannot be recomposed as a complete original tree. §12i-D said the removal helper
"never re-enters recursive enumeration" after evidence removal; in fact it still enumerated the
tree once more to describe unexpected content. Both claims are now implemented literally, and the
governing records say what the code does.

**A — every direct marker deletion carries exact identity.** `_shed_marker` structurally requires
a validated exact SHA-256 identity; successful production and revision pass the marker's
creation-time intended-bytes digest (the same identity their failure handlers already settled
against), and the post-terminal finisher keeps its survey-bound admission digest. Before deletion:
link/reparse classification, `lexists`, direct-regular-file kind, the COMPLETE canonical marker
checker, exact approval and plan identity, and exact standing-byte equality — then
reclassification and an exact digest recheck immediately before chmod/unlink. A missing, null,
malformed, rewritten, link-backed, non-regular, or wrong-record marker refuses without deleting
the marker and without fabricating `attempt_failed`, `produced`, or delivery-bearing events;
because these refusals fire after promotion, they describe the promoted-but-ambiguous state
truthfully rather than claiming the world unchanged, and restoring the exact creation-time marker
lets governed re-entry settle. One inert test seam fires immediately before the final marker
recheck; it is not a failure-injection point and ordinary inputs cannot reach it.

**B — direct-entry kind closure at the destructive boundary.** One canonical classifier
(`_classify_direct_entry`: absent | ordinary regular file | ordinary directory |
link/reparse-backed | special) now grounds the boundary: the predecessor root must be an ordinary
directory (a wrong-kind root no longer yields a vacuously empty walk and a vacuous pass), every
standing entry must carry its exact manifest kind, special entries are never opened or hashed, and
every file, the receipt, every directory, and the root are reclassified immediately before their
own chmod/unlink/rmdir. A wrong-kind or changed entry discovered mid-execution stops deletion
immediately — prior removals are reported as honest partial cleanup and unrelated entries are not
deleted. Where Windows cannot create a real special or reparse object, the proof is a classifier
seam; that ceiling is stated in the case names, not hidden.

**C — post-evidence cleanup is genuinely non-enumerating.** After the in-tree evidence falls,
nothing enumerates the tree again — no walk, no directory listing or scandir, no globbing, no
child discovery, no recursive deletion, no helper that inspects unknown descendants. Phase two
acts only on the already-known canonical evidence ancestors and root, by non-recursive rmdir with
kind reclassification immediately before each chmod/rmdir. Because nothing is enumerated,
refusals no longer name a surviving child; they report exactly what is known: the evidence is
absent, the prior removals really occurred, a known canonical directory or the root remains
non-empty or otherwise unremovable, and unexpected content remains for human inspection. The
hard-interruption ceiling stands: after evidence falls, canonical empty directories can remain.
`evidence_sha256` remains mandatory.

**D — pre-terminal composition and post-terminal verification are distinct mechanisms.** The
complete-world composer serves creation and pre-terminal adoption only (byte-equality adoption
unchanged; a pre-terminal record still authorizes no deletion). The terminal binds the intended
serialized bytes exactly as before. Post-terminal verification is now one canonical verifier
(`_verify_cleanup_tx_post_terminal`) that re-establishes the standing authority from durable
current context — exact transaction bytes against the terminal-bound digest; grammar and the
canonical meaning; approval and plan identity; the terminal's run and revision mode; both roots;
the standing revised receipt's agreement with the transaction and its terminal; the predecessor
receipt digest from `revision_of`; the predecessor revision sequence and governed digest from the
exact earlier recorded history; the era-exact predecessor preview binding; and manifest validity,
closure, and exact standing-subset reconciliation — at initial post-terminal settlement and again
after every mutation hook, immediately before the first predecessor mutation. The manifest is the
frozen terminal-bound original topology; missing members may mean prior authorized cleanup, and
nothing manufactures their bytes or claims to recompose them.

**Versions.** `KERNEL_VERSION` 0.10.0 → **0.11.0** (fixture repinned); cleanup transaction stays
**0.2.0** — its serialized shape and canonical meaning did not move; runtime-records contract
0.9.0 → 0.10.0; runtime-records check 0.8.0 → 0.9.0; policy 0.11.0 → 0.12.0; runbook 0.10.0 →
0.11.0; proposal 0.10.0 → 0.11.0. `LEDGER_VERSION`/chain seed, render and delivery transactions,
and both profiles unchanged — no record shape and no event grammar moved.

**Evidence.** Four named cases added (WG245–WG248: the direct-success marker identity matrix, the
destructive-boundary kind matrix, the instrumented post-evidence no-enumeration proof, and the
post-terminal authority matrix — including a run with the complete-world composer structurally
forbidden during settlement), all 262 prior cases preserved verbatim and passing, taking the
dedicated validator to **266 cases at 0 errors**, with 23 declared failure-injection points all
reached and fired at runtime.

## 12k. Corrections of record — V01-014 (tenth independent review)

Everything above stands as history. This round closed the remaining link-ancestry authority gap;
the product model is unchanged.

**What was still open, precisely.** V01-013 closed exact *final-entry* kinds: every destructive
seam classified the entry it was about to touch. Its ancestry stayed open — the marker-shed
recheck, the post-terminal authority reads, and each per-operation destruction classified the
final path component only, a detector-positive directory recorded a reconciliation problem while
the walk still descended into it, and a root or intermediate component going link/reparse-backed
inside a mutation window was not re-established before the destructive call.

**A — one canonical ancestry-aware mechanism.** `_chain_classify(base, rel)` — grounded in the
one canonical detector and the one direct-entry classifier, deliberately not a second path
opinion — classifies the base and every intervening component down to the member and returns the
first offending component or the member's exact direct kind. The upward ancestry of a root
remains the standing V01-007 gate `_assert_root_not_link_backed`, reused at the new call sites.

**B — marker deletion is ancestry-closed.** `_shed_marker` runs the chain classification before
any marker read or hash, and again immediately after the inert shed seam, immediately before
chmod/unlink. A detector-positive promoted root or intermediate component leaves the marker
standing byte-for-byte, appends no fabricated `attempt_failed`, `produced`, or delivery-bearing
event, and keeps the exact-digest obligation unchanged.

**C — post-terminal authority carriers are ancestry-closed.** The canonical post-terminal
verifier now first re-establishes — and therefore re-establishes after every mutation hook,
because it runs again at the destructive boundary — the target root's upward ancestry, the
cleanup transaction's and the standing receipt's complete root-to-member component chains, and
the predecessor root's upward ancestry, before any of them is read, hashed, or reconciled. A
link/reparse-backed carrier refuses with the terminal and standing transaction untouched and no
predecessor byte moved.

**D — the reconciliation walk prunes.** A link-, special-, unrecorded-, or wrong-kind directory
is recorded as a problem and pruned from the active walk before descent: nothing below it is
enumerated, opened, or hashed. Exact manifest-subset recovery for legitimate partial cleanup is
unchanged.

**E — per-operation destruction is ancestry-closed.** Immediately before every file and receipt
hash and chmod/unlink, and every directory and root chmod/rmdir, the executor reclassifies the
complete root-to-member component chain plus the final direct kind. An intermediate component
that became link/reparse-backed or wrong-kind stops deletion at once — prior removals are
reported honestly, the durable external authority stands, and nothing at or below the reported
component is touched. Deletion remains nonrecursive and receipt/evidence-last.

**Versions.** `KERNEL_VERSION` 0.11.0 → **0.12.0** (fixture repinned); runtime-records contract
0.10.0 → 0.11.0; runtime-records check 0.9.0 → 0.10.0; policy 0.12.0 → 0.13.0; runbook 0.11.0 →
0.12.0; proposal 0.11.0 → 0.12.0. Cleanup transaction stays 0.2.0; `LEDGER_VERSION`/chain seed,
render and delivery transactions, and both profiles unchanged — no record shape and no event
grammar moved.

**Evidence.** Four named cases added (WG256–WG259: the ancestry-closed marker-shed matrix at both
seams, the detector-positive authority-carrier matrix after the final mutation hook, the
instrumented pruned-traversal proof, and the mid-execution ancestry-change stop with honest
partial reporting and subset completion), all 266 prior cases preserved verbatim and passing,
taking the dedicated validator to **270 cases at 0 errors**, with 23 declared failure-injection
points all reached and fired at runtime and no new injection point added. The Windows ceiling
stands as ever: real reparse points need elevation, so these branches are proven through
detector seams, stated in each case name.

## 12l. Normal-path activation — V01-019 (2026-08-28)

Matt Hester recorded the owner decision that had been reserved since V01-001. Two records carry it:
the immutable dated epoch
[`decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-28.yml`](../decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-28.yml)
and the mutable pointer
[`decisions/instructor_guide/weekly_instructor_guide_current_default.yml`](../decisions/instructor_guide/weekly_instructor_guide_current_default.yml),
which pins the epoch by exact decision id, epoch version, governed path, and SHA-256.

**What he decided.** Both profiles are SELECTED — content
`template_profile:instructor_guide_weekly_guide` (0.5.0 → **0.6.0**) and print
`template_profile:instructor_guide_weekly_guide_print` (0.2.0 → **0.3.0**). Both versions moved
because the records' own obligations moved: each is now lifecycle `active` and carries a
`selection_decision_ref`, and leaving the version alone would make "the selected 0.5.0" and "the
proposed 0.5.0" the same string. The accepted direction is compact — one week overview, one page per
scheduled meeting, a variable instructor-only practice appendix — written for instructors as **expert
reviewers**, condensing rather than exhausting.

**What the decision is not.** It is an extent-and-audience decision. It is not permission to fabricate
a fact or to change a source obligation silently, and it certifies no statistical, pedagogical,
accessibility, or timing correctness. It selects and activates **no** whole-course Instructor Guide
Program, and it authorizes **no** real-course run.

**Evidence, labelled honestly and not relabelled.** Every piece of lifecycle evidence behind this
kernel is still SYNTHETIC-FIXTURE evidence from the dedicated validator's isolated temporary worlds —
which is why both profiles deliberately keep `validation_scope: synthetic_fixture_only` even while
active, and why the resolved plan's `resolution` block carries `evidence: synthetic_fixture_only`.
The separate private Week 1–3 product pilot Matt read is **human product evidence** for the
presentation direction and nothing else; the epoch record is required by its checker to say so in
those words.

**The two-way binding.** The epoch pins each profile by exact id AND version; each profile names the
epoch back in `selection_decision_ref`. Neither side may claim a selection alone. The epoch pins the
profiles by id and version rather than by digest on purpose: `decisions/**` is line-ending pinned by
`.gitattributes` and therefore digest-portable, while the two profile records are not, and recording
their raw SHA-256 in a tracked record would make them byte-exact under `check:fixture_line_endings`
and oblige a policy that would rewrite their committed bytes. The digest a plan binds for each profile
is computed at resolution over working-tree bytes, exactly as before.

**Default plan resolution.** The hard-coded dormant posture is gone. `RESOLUTION` now reads
`profile_lifecycle: active`, `activation: owner_recorded`, `kernel: normal_private_authoring_path` —
and gains `evidence: synthetic_fixture_only`, so the resolved form states both what changed and what
did not. A request may omit **both** profile pins and inherit the standing pair, or name that exact
pair and resolve **identically** (proven: the two resolutions differ only in the honest
`pins_supplied` record of how the request was written). Refused: a **half pair**; an **unselected or
conflicting** profile; and a **stale** profile version, path, digest, epoch identity, epoch version,
or selector identity. Every resolved plan durably binds the selector by IDENTITY (path, schema,
`selector_version`) and the epoch by path AND digest — never the selector's bytes, because binding
those would make each repoint invalidate every prior approval, which is the defect the epoch
structure exists to prevent. Re-measurement reads the plan's OWN recorded epoch, so repointing the
selector at a successor changes what new plans resolve and cannot touch one already approved.

**Operator interface.** Six explicit subcommands on `scripts/authoring_cli.py`:
`weekly-guide-plan`, `weekly-guide-approve`, `weekly-guide-produce`, `weekly-guide-revise`,
`weekly-guide-render`, and, since 2026-12-12, the dry-run `weekly-guide-document-check` (§12p). An
operator selects one deliberately. There is no intent routing anywhere in
v3, no command decides or infers an approval, no command produces as a side effect of planning, and
none publishes, delivers to an LMS, or orchestrates a whole course. The kernel's
`WeeklyInstructorGuideError` reaches the operator as the same `REFUSED:` / exit-2 shape every other
Authoring refusal does, uncaught and unrepaired.

**A twelfth contract, on purpose.** `contract:weekly_instructor_guide_default_authority` and
`check:weekly_instructor_guide_default_authority` were added rather than folding epoch and selector
validation into the plan checker (which is how the Course Draft and Assessment Draft families do it).
Those families have one plan checker and no separate profile checker; this family already decomposes
one-contract-one-checker across eleven records, and the default authority is not plan grammar — it is
the authority the plan consumes, it governs both profiles' lifecycle, and the runbook's runnability
rests on it. Eleven was never a target, and nothing was split to reach twelve.

## 12m. Repair of record — V01-019A (independent review of the activation)

Independent review found three blockers in the V01-019 activation. All three are repaired here; the
activation architecture itself was accepted and is unchanged.

**A — the projection freeze was not byte-preserving.** `_projection_copy_record` read the bound
projection in *text* mode and handed the decoded string to a writer pinned to `newline="
"`.
Python's universal newlines turned a CRLF source into LF on the way in, so the frozen copy was not
the source's bytes — while the package check re-hashes that copy against a digest taken over the
source's **raw** bytes. The freeze therefore only happened to verify when the source was already LF,
and an ordinary CRLF projection made a correctly frozen package refuse itself. This is why the
resting V01-019 candidate failed its own validator with 202 errors under `core.autocrlf=true`.

The seam is now binary end to end (`_projection_freeze_bytes` + `_write_atomic_bytes` +
`_freeze_projection_into`): the complete link-safe route and regular-file kind are re-established at
freeze time, the raw bytes are read, the plan-bound SHA-256 is compared **immediately before
staging**, the exact bytes are written atomically with no decode or newline translation, and the
destination is reclassified and re-read to prove the standing bytes. A source changed, replaced,
removed, link-backed, or wrong-kind at that instant refuses **before** promotion and before any
terminal. Composed status records for an absent or not-applicable projection are still deterministic
governed YAML — those are the kernel's own bytes, not a copy of anything.

**B — the standing selection was not exact.** The epoch pinned each profile by id and version only,
so any same-id, same-version **rewrite** resolved silently as the selected record, and inherited
resolution *searched* `template_profiles/` for a matching id — the very "resolve by looking for an
identity" the pin discipline forbids everywhere else. Each selection now carries four facts: id,
exact version, governed record path, and raw SHA-256, with the digest checked before the bytes are
parsed. V01-019 argued *against* digest-pinning the profiles because it would make them byte-exact
and oblige a line-ending policy; that traded the exactness the selection exists for against a small
chore, and it was the wrong call. Both profiles are now pinned `text eol=lf` at exactly their two
paths — exact-path rules, never a directory rule, since `template_profiles/` holds many records that
are not byte-exact and carry CRLF.

**C — the authority recorded only refusals.** The epoch said what it withheld and left what it *did*
in prose no checker could measure, which reads as though the activation changed nothing. It now
carries a closed `decision_effects` mapping — content-profile selection, print-profile selection,
profile lifecycle activation, runbook activation, normal-private-authoring default selection — every
value exactly true, beside a closed `grants_no_authority` mapping, every value exactly false, that is
deliberately **not** its inverse: no individual plan approval, no real-course execution, **no write
merely from resolving a default**, no publication, no LMS action, no release, no correctness or
accessibility certification, no whole-course Program. Both mappings refuse an unknown key. Resolving
a default yields a **plan**; production still needs that plan's own named-human approval.

**Versions.** `KERNEL_VERSION` 0.13.0 → **0.14.0** (freeze runtime and plan grammar both moved);
epoch grammar 0.1.0 → **0.2.0**; default-authority contract/check → **0.2.0**; plan contract
**0.6.0** / check **0.5.0**; runtime-records check → **0.12.0**; policy → **0.15.0**. The two profile
records' semantic versions stay **0.6.0** and **0.3.0**: their bytes changed only by line-ending
normalization, and nothing they *declare* moved — moving a semantic version for a byte-representation
change would falsely assert a shape change and invalidate the V01-019 selection for no reason. The
ledger, chain seed, render, cleanup, and delivery transaction versions did **not** move; no
serialized event grammar changed.

## 12n. A second format, the standing default since 2026-10-02 — the teaching format (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, 2026-09-30; revised by its correctives 001 to 003, 2026-10-01; selected and activated 2026-10-02)

**Status (2026-10-02).** SELECTED AND ACTIVE, and its evidence is still synthetic. Matt Hester's owner
epoch
[`weekly_instructor_guide_default_epoch.2026-10-02.yml`](../decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-10-02.yml)
selects and activates both teaching profiles at 0.1.0, pinning each by id, version, path, and raw
SHA-256, carries the Instructor Guide Program's selection forward unchanged, and the current-default
selector names it. A NEW plan, and each week of a new Program plan, inherits the teaching pair; a new
plan naming the first format's pair refuses as `UNSELECTED PROFILE`; every plan bound to an earlier
epoch keeps the first format. It approves no plan and authorizes no run. The account below is the
format's history, with its statements of current state brought up to date.

Matt Hester found the first format's guides hard to teach from: the short wording and the short,
undetailed problems made them harder to use, and the extra problems stayed too close to the text's
examples. This mission builds a **second format** beside the first — a guide an instructor can teach
from as written — and selects nothing. After reading its first demonstration, he asked for one guide
for the whole week instead of a plan for each class: no class minutes, indifferent to the day of the
week so that one guide serves both his Monday/Wednesday/Friday and Tuesday/Thursday sections, and
built around the week's learning objectives. Corrective 001 revised the format in place at 0.1.0,
since it had never been selected, integrated, or used by any plan. After a review pass of the second
demonstration he asked for all twelve of its suggestions ("draft a prompt for all fixes"), and
corrective 002 applied them in place at 0.1.0 again: a week map, places to stop, what students should
leave with, result tables after the work, questions to ask the class, one quick-check statement,
self-contained board problems, descriptive wording about the week's data, an optional real-data
problem, less blank space, the shared example in at most two objectives, and no first-format teaching
control, with every unused instructor decision refused by name. The review of corrective 002 found
the honest-claims screen blind to most inference vocabulary and reading words no author may reword,
a run-report line that claimed more than its screen checked, and a demonstration week with a false
answer and answers that claimed more than their data; on Matt's "approved - proceed", corrective 003
corrected all of it in place at 0.1.0 again. The first format is unchanged:
content profile 0.6.0, print profile 0.3.0, every earlier epoch, the Program runbook and policy,
`KERNEL_VERSION` 0.14.0, the ledger version, and Program kernel 0.3.0 are byte-identical (the
selector moved only when the 2026-10-02 activation repointed it), and golden SHA-256 cases pin the
first format's Markdown, HTML, approval summary, and run report exactly as composed at 639caf7.

**How the format is declared.** The second format uses the same two template kinds as the first. A
content profile switches it on by declaring a `teaching_format` block (`format_id: teaching_guide`,
with its objective spine, its structured blocks, `graded_work: excluded`, and `section_neutral:
true`); a print profile does so by declaring a `layout` block (`flow: flowing_one_column`). The two
halves are a pair: a teaching content profile beside a first-format print profile, or the reverse,
refuses as `MISMATCHED PAIR`. Every consumer that differs — the profile and print-profile checkers,
the document checker, the extra-problem checker, plan resolution, the approval summary, the
composers, and the run report — dispatches on that declaration, and its first-format path reads
exactly as before. The profile grammar gains one role scope, `objective`, only for a profile that
declares the format. The only vocabulary change is additive: two words in the default-authority
check (`one_week_overview_then_one_section_per_learning_objective` and
`teachable_as_written_over_condensation`); no existing word changed meaning, and the 2026-10-02 epoch is
the first to use them.

**The records.** `template_profile:instructor_guide_weekly_teaching_guide` (content) and
`template_profile:instructor_guide_weekly_teaching_guide_print` (print), both 0.1.0, lifecycle
`active` since 2026-10-02 with a `selection_decision_ref` naming that day's owner epoch (which pins
both by id, version, path, and raw SHA-256), validation scope `synthetic_fixture_only`, and both
pinned `text eol=lf` at their exact paths. The pure module `scripts/_weekly_teaching_guide_format.py` holds
the format's section tables and its mechanical rules. The dedicated validator is
`scripts/validate_v3_weekly_teaching_guide.py`, and its demonstration week is
`examples/weekly_instructor_guide_fixtures/teaching_format/guide_document.week05.teaching.yml`, bound
in its test worlds to `teaching_format/teaching_decisions.teaching.yml` (the standard fixture's
instructor-input record carrying only the access decision the format prints). The
document, profile, print-profile, and extra-problem contracts describe the format in a
`teaching_format` entry each, with their versions and first-format meaning unchanged.

**The authoring standard.** The content profile names
`control:weekly_teaching_guide_authoring_standard`
(`controls/pedagogy/weekly_teaching_guide_authoring_standard.yml`): an advisory, reviewer-judged
pedagogy pattern holding the writing rules a guide's author follows and a ten-point reviewer
checklist — the arithmetic, fidelity to the public page, whether the guide is usable as written,
whether it reads correctly for every section, whether every objective is covered, whether the week map
and the places to stop let each section split the week, whether every board problem stands on its
own, whether any claim says more than the week's data show, whether a real-data problem's figures
match its source, and the variety of the extra problems judged as teaching. No code reads it to decide
anything, and it is never a release gate.

**The shape: one guide for the whole week, by learning objective.** The overview runs first: one
identity line (the course, its title, the term, the week, its theme, and the week's date range — no
section), the one review line, and the **week map** — composed by the kernel from the record and
never authored: for each objective in order, its number and statement, then one line each for its
warm-up topic, its worked examples by title, its quick check, and its places to stop, with the end of
every objective always one. It stays on one page and carries, once, the statement that a quick check
is not an exit ticket and is neither handed in nor graded. Then "This week" (what the week is about,
how it builds on the previous week, and where it leads), "Learning objectives" (numbered, as the
public page states what students will be able to do), the example the week shares, materials and
preparation (preparation items only, never a course-policy fact), access preparation, homework
questions, and "Choices for you this week" only when the week has open questions the format uses.
Then one section per learning objective, in the list's order, each headed "Objective n:" with the
objective's own words: what students should leave with (two or three drafted full sentences, required
at every objective), the warm-up (a board question and what to listen for), the lecture in full
sentences, one or two worked examples, the likely confusions (each a thing a student says and the
reply), a quick check (one short question with its expected answer, labeled "Quick check (not
graded)"), and room for notes. A marked place to stop — after the lecture or after a named worked
example — prints in place as one line ("A good place to stop: after Example 1"), naming no day, class
count, or minutes. The objective sections follow the overview directly and flow one after another;
the extra problems follow on a new page, each solution kept on one page with its common wrong turn.
The review line carries the check-the-numbers caution and says the material is drafted and
unreviewed; there is no per-claim cue. The footer is the first format's. The layout is one flowing
column whose table cells wrap, and body type is 11 pt (floor 10.5 pt) against the first format's
9.8 pt.

**One guide for every section.** The plan still derives its meetings from the schedule exactly as for
the first format, and the guide record still mirrors them (and the offering) so it binds its plan;
the format simply neither prints them nor organizes by them. The composers print no meeting, date of
a meeting, weekday, clock time, meeting length, or section label. The record's own words, and the
profile's printed strings, are screened: no weekday name, meeting-pattern code, or clock time
anywhere, and no minute or hour figure outside example or problem data: a worked example, a quick
check, an extra problem, the shared example, or a visual's drawn content may measure its data in
minutes or hours (a commute in minutes, hours of sleep, miles per hour, kilowatt-hours), while class
minutes and meeting timing never print, and the lecture, the warm-up, every other claim, and a
visual's description carry no minute or hour word at all. The format reads none of the first format's
teaching controls — re-narrating the page, spare work, the quiet-room fallback, the site's role, and
the meeting-scoped controls — though its profile keeps declaring them, because the shared control
reader refuses a profile that declares none and so that an instructor-input record reads alike under
both formats. Plan resolution therefore refuses, with one plain message naming each decision, every
carried instructor decision the format does not use, so none is carried and printed nowhere; an open
question may raise only a control the format reads; and the approval summary offers no gloss for a
control the format does not read. The validator's two-pattern identity test composes one
record under a Monday/Wednesday/Friday plan at 50 minutes and a Tuesday/Thursday plan at 75 minutes,
which differ only in section label and meeting pattern, and finds the Markdown and HTML byte-identical
and the rendered PDFs equal in page count and extracted text.

**Graded work leaves the format.** A teaching-format plan declares no class-time allocations and
binds no assessment projection or planning export: resolution refuses either with a plain message
before any source is read, and the request declares the projection `not_applicable`. The guide record
carries no time-plan, workload, or assessment-reference block, and the guide prints no graded-work,
time-set-aside, workload, exit-ticket, or quiz section. The first format's graded-work handling is
unchanged.

**Worked examples, quick checks, and extra problems.** Each worked example carries the statement to
write on the board, every step, the answer, a point to emphasize, and a common error, with arithmetic
evidence the kernel recomputes; an objective has one or two. Its table says whether it is data,
printed with the problem, or a result, printed after the steps and before the answer, and it may
carry one or two questions to ask the class, each with a short expected answer, printed after the
steps or after a named step. Each quick check is exactly one per objective, carries a short topic for
the week map, and is refused if worded as graded work. Each extra problem carries a setting, a task type
from a closed set of seven, a level from a closed set of four, the objective or objectives it
practices (or "any"), a prompt, a full worked solution, and the common wrong turn; every objective has
at least one and the week at least six. The variety rules are mechanical: no two extra problems share
a setting and none uses a worked example's; the set uses at least three task types with none over
half; and no problem shares three or more distinctive numbers with a worked example, the shared
example, or the bound page (whole numbers up to ten and one-significant-digit figures do not count).
An extra problem may name a real data source (a citation and a note), printed under it as "Data:
...", and the standard asks for one such problem a week when the topic allows.

**The writing screens (corrective 002, corrected by corrective 003).** A worked example's statement, a
quick check's question, and an extra problem's prompt use no listed pointer phrase, the words by which
a problem points elsewhere for its data: the shared example (also with words between, plural, or
hyphenated), the example the week shares, "above" (except directly before a number), an objective,
example, or problem by its number, place, or id ("Objective 2", "the first example", "Example 3",
"X2"), "as before", an earlier part of the guide, "the same data" (or a data set, a table, the same
values), the warm-up or the lecture, the course page, and earlier work ("from earlier",
"previously"). The list is narrowed so that self-contained statements pass: "For example 3 of the 12
cups", "Of the 20 problems 15 were right", "the same values on three days, 61, 64, and 67", "the
students in the lecture hall on six days: 98, 102, ...", and x1 notation. Unless a learning objective
names a listed inference term — inference, a p-value, an interval estimate, a margin of error, a
standard error, a hypothesis, a null or alternative claim, value, or distribution, significance (never
significant figures or digits), a bootstrap, meta-analysis, a forest plot, a chi-square statistic or
test, a test in an inferential phrase (a hypothesis, significance, randomization, permutation,
simulation, t, z, or statistical test, a test statistic, testing a claim; never a diagnostic or
screening test), ANOVA, a Type I or II error, or a sampling distribution — no text the guide's author
writes uses a listed overclaiming phrase (significant, statistically, strong evidence, a strong
signal, proof). That screen reads only drafted text that prints: drafted claims with their board
text, subheading, and topic; the worked examples' titles, statements, steps, tables, questions for the
class, answers, and points to emphasize; the quick checks; the extra problems' titles, settings,
tables, solutions, follow-ups, and a data source's note; the open questions; and the author's own
visuals, where an adapted visual's payload, which carries its source's content, is not read but its
description is. It never reads a derived, common, or selected claim or a data source's citation —
a source's or the instructor's own words, which no author may reword — and, as before, not a
student's quoted words, a common error, a wrong turn, or a prompt, each of which may quote the
overclaim the guide corrects. Both screens read curly quotes as straight ones, and the run report's
lines say what each screen checks, a listed phrase, and not the property its list approximates.
Worked examples whose statement and table share three or more distinctive numbers with the shared
example appear in at most two objectives. Each is a word or number screen, not a judgment of the
writing.

**Corrective 003's other rules.** A worked example's result table needs a statement that carries a
numeral of its own, so a statement's data never leave the board. A place to stop after the lecture
needs a lecture that prints, and the week map prints no line for a part with nothing to name (a
warm-up recorded not_applicable). A malformed question for the class or data source is refused by
name, never raised as an error, and a takeaway whose full stop sits inside a closing quote, curly or
straight, is a full sentence. Every carried instructor decision the format uses must print as a
selected claim in a section that allows it; one that prints nowhere is refused by name, so with plan
resolution's refusal of the decisions the format does not use, nothing a plan carries is dropped
silently. The demonstration week was corrected as the format's model: a true answer for its rainfall
problem, its flyer drawn the misleading way, answers that claim no more than their data, its warm-up's
riders counted in riders, the quartile convention on the board, and Objective 3's first example worked
from its own statement.
**These are structural checks over the record, not a judgment of teaching quality** — a guide can
pass every one of them and still fail the standard's checklist — and the run report, the approval
summary, the content profile, the standard, and the validator's verdict each say so.

**What the candidate did not do, and what the activation did.** Through corrective 003 nothing was
selected, activated, or made a default: no epoch was opened, the selector did not move, the selection
gate refused the pair as proposed ("lifecycle 'proposed', not active"), and the synthetic lifecycle
evidence ran only inside test worlds, under a test epoch and selector written there. On 2026-10-02
Matt Hester's owner epoch selected and activated the pair and the selector was repointed at it (the
status note above). The dedicated validator's lifecycle cases now run under that actual activation,
with no substituted owner record (WT84-WT92 and WT180-WT182); the first format's cases run in an
authority world where the 2026-08-29-r1 epoch is current. No real course has run in the teaching
format. Approving each plan, authorizing each real-course run, and reviewing each guide against the
standard's checklist are Matt's.

## 12o. The teaching format's second edition, 0.2.0 — SELECTED (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001, 2026-12-08 and 2026-12-09)

**Status: selected and active since Matt Hester's owner epoch of 2026-12-09**
(`decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml`), which the weekly
selector now points at; the 2026-10-02 epoch is superseded and stays the authority for every plan
that bound it. Two successor records stand beside the teaching pair:
`template_profile:instructor_guide_weekly_teaching_guide_v2` 0.2.0 and
`template_profile:instructor_guide_weekly_teaching_guide_print_v2` 0.2.0. The 0.1.0 pair is
unchanged, and the first edition composes byte for byte as it did at 6f1c3d0 (WT195). The second
edition's grammar is the first edition's plus what the records declare, and nothing else:

- **Record features** (`teaching_format.record_features`, exactly
  `[example_setting_printed, step_tables, problem_parts, causal_diagrams]`). A worked example's
  existing `setting` prints in its card. A step may carry a `table` (`{header, rows}`, at most 8
  rows and 5 columns, no cell with a line break or a `|`). An extra problem may carry `parts`, 2 to
  6 of them, lettered a, b, c, ... in order, each exactly `{label, prompt, walkthrough}`; the problem's
  own `walkthrough` then prints as the closing note. (The part's answer is keyed `walkthrough`, as
  the first edition keys a problem's; a key named `solution` is refused by the closed grammar and by
  the private-field boundary.) A `causal_diagram` visual names 2 to 6 nodes (`{node_id, label}`) and
  1 to 8 arrows (`{from, to}`, an optional short `label`, and `in_question: true` for the link the
  class is asked about); an arrow to its own node, a repeated arrow, a cycle, or a node no arrow
  touches refuses. It prints as a left-to-right figure: an arrow between adjacent columns crosses
  the gap between them, and an arrow that skips a column runs along a lane above or below every box,
  leaving and entering by a box's top or bottom where no box of its column is in the way and by its
  side otherwise, so no arrow is drawn through a box; the composer checks every arrow's path against
  every box and refuses a diagram it cannot draw clear (WT218, WT219). Before 2026-12-09 such an arrow
  arced up from its source, and from the lower of two stacked boxes it passed through the box above
  (Week 6 proof B, page 15). Every arrow is written out as a line in the Markdown and in the
  drawing's accessible name and `<desc>`; the printed caption is the visual's description and, when
  an arrow is in question, a one-line key. Each arrowhead is drawn as its own triangle and the
  inline drawing declares no namespace, so the composed HTML carries no `http://` and no `url(`
  reference, which the package check refuses (a guide with a causal diagram could not be produced
  before this was found on 2026-12-09; WT223 now produces one).
  Under the first edition's pair every one of these refuses as outside the closed grammar (WT209).
- **Wording limits** (`teaching_format.wording`), counted as whitespace-separated tokens over the
  texts the guide's author drafts, never over table cells or record-only claims. Each of 20 fields
  has a budget and a cap no looser than the format's ceilings (for example a lecture paragraph 40
  and 60 words, a worked-example step 30 and 45, an extra problem's solution 130 and 190, or 45 and
  65 per part with lettered parts); the whole guide has a budget of 8,000 words and no cap. A cap
  refuses at the document check, and so at production, named with the field, the count, and the
  cap; a budget only warns, and the run report lists every text over its budget. The first
  edition's synthetic week, held to these caps, refuses exactly its 12 over-cap texts (WT198).
- **The calm layout** (`layout.presentation: calm_v2`, with `week_map_table`, `running_header`,
  `page_x_of_y`, and `cards_kept_whole` true, and `examples_break_between_steps` and
  `trailing_notes_sheet` declared true or false): fewer borders and more white space, a 9.8 pt body
  over a 9.5 pt floor, fixed-width columns only on the week map and the extra-problem chooser, and
  author-supplied tables in automatic layout within the column. An extra problem and an objective's
  heading are kept whole. With `examples_break_between_steps: true` (the 0.2.0 profile; Matt's
  option 1, 2026-12-09) a worked example may continue on the next page between two of its steps:
  its title, setting, statement, and first step stay together, each later step and its table stays
  whole, and so does its closing (answer, point to emphasize, common error) (WT221). Three cleanups
  of 2026-12-09 (WT220): the overview does not list the learning objectives when its
  learning-objectives part only restates the statements the week map already prints (a part that
  carries anything more still prints); the extra problems open under the running header with their
  kicker alone; and an objective's heading and map row drop the trailing semicolon or comma a
  statement carries as an item of the syllabus's list (`tfmt.display_objective`), while the record
  keeps it and the first edition prints it as recorded.
- **Render checks**, run on the first print of every calm render and able to stop a production run
  (WT212-WT217): the first page carries the week map's label and every objective's row; every page
  carries "Page X of Y"; the body type prints at the profile's size; and no word reaches past a side
  margin. The shrink check exists because Edge does not clip an over-wide line: it lays the
  document out wider and scales **every** page down to fit (a 0.45 in breach printed the body at 94%,
  a line that cannot wrap at 67%), leaving only a sliver past the margin. The "Page X of Y" footer
  prints in the page margin and is not scaled, so its word boxes calibrate the family's box height
  and the body's printed size is measured against the profile's. The margin and shrink checks read
  word boxes with Poppler's `pdftotext -bbox`; Xpdf's pdftotext has no word boxes and is refused by
  name rather than the check skipped.

Edge's PDFs are not byte-reproducible, as with 0.1.0, and the receipt says so. The evidence is the
synthetic fixture week held to the caps (WT197) and the Week 6 proofs rendered outside the
repository; no real course has run in the second edition. Matt inspected proof B, asked for the
2026-12-09 polish pass above, and selected the second edition with it done and proof B re-rendered.
The real-print render cases (WT213-WT216) stay environment-conditional skips by his decision, so a
run without Poppler's pdftotext still reaches a clean verdict; production under the calm layout
still refuses without Poppler. Approving each plan and reviewing each guide remain Matt's.

**The validation worlds after the selection.** The cases written for the first edition's live
default (the 2026-10-02 epoch) run in the 2026-10-02 authority world: byte copies of the records the
kernel reads, with the weekly selector put back as it stood at 6f1c3d0 and the 2026-12-09 epoch not
copied. The live default itself is checked against the 2026-12-09 epoch's exact bytes (WT05), its
selection gate both ways (WT222), and the fixture week, held to the caps, through the complete
lifecycle with a real print (WT223): with Poppler's pdftotext it produces, passes the calm render
checks and the package check, and delivers; without it, production refuses by name and promotes
nothing.

## 12p. Changes of 2026-12-12 (CURR-HARNESS-V1-AUDIT-FIX-001)

These changes came with Matt Hester's Phase 2 approval of 2026-12-12. The kernel version, the record
grammars and the standing pair did not move.

- **A sixth command, `weekly-guide-document-check`.** `authoring_cli.py weekly-guide-document-check
  --plan P --document D --input-root I` checks one guide document record against its resolved plan
  exactly as `weekly-guide-produce` would, and prints every problem it finds, numbered when there is
  more than one. It exits 0 when the document is clean and 2 when it is not. It writes nothing: no
  approval, ledger, staging or package, and it needs no approval.
- **Where the command line reads its files.** On every `weekly-guide-*` command, a relative `--plan`,
  `--approval`, `--document` or `--documents` path is read under `--input-root`; before, it was read
  from the current folder. An absolute path is used as given. A path that climbs out with `../`, or
  that goes through a link, is refused.
- **Choosing Edge.** The render uses the `msedge.exe` that `CURRICULUM_AGENT_V3_EDGE` names, when
  that variable is set. It must be an absolute path to the program, not a link; anything else is
  refused by name. Without it, the render looks in Edge's two standard install places, then on
  `PATH`.
- **`pdffonts`.** The font check uses the `pdffonts` in the same folder as the `pdftotext` it found,
  before any other, and records that program's path in the toolchain record (`pdffonts_path`).
- **The composer revision.** New 0.2.0 guides draw a causal diagram's arrow labels as visible text,
  and the week map's labels print whole. The receipt of a guide produced this way carries
  `composer_revision: 2`. A receipt without that key means revision 1, and a package produced before
  this change still verifies byte for byte, because the package check recomposes the HTML with the
  revision the receipt names. A render of an existing package keeps that package's revision. The
  first format and the first edition have one composer and ignore the key.
- **Composer revision 3 (2026-12-13).** In a causal diagram, the arrow in question carries a "?" badge
  at its midpoint. When that arrow joins two adjacent columns, revision 2 set its label just above the
  midpoint, so on a flat or gently sloping arrow the label covered the top of the badge. Revision 3
  raises that one label until its clear area stands at least the badge's radius, half its outline and
  the label margin above the midpoint; the badge does not move, and every other label is placed as
  before. New guides record `composer_revision: 3`. Packages at revision 1 or 2 still verify with their
  own revision, and a recovery tries each earlier revision, newest first.
- **Wording.** A 0.2.0 approval summary and the production message say "the subject matter" where
  they said "the statistics". A new plan's summary therefore differs from one written before this
  change for the same plan, and re-planning a plan prepared before it refuses, because plan artifacts
  are immutable. Production, revision and rendering of an approved plan still verify against the
  stored summary.
- **Refusals.** A document with several problems lists them all. A human-gate refusal says in words
  that the approver is not a named human. A record that is not UTF-8 is refused by name. Under the
  calm layout, a `pdftotext` that is not Poppler's is refused before the run starts, and a misnamed
  `pdftotext` or `pdfinfo` during a run closes the attempt.
- **Recorder labels.** A newly recorded approval names its recorder as the recording interface, for
  example "recording interface (authoring_cli weekly-guide-approve)"; a projected child approval of
  an Instructor Guide Program carries the kernel's own label.
- **The extra-problem reserve.** A teaching-format weekly plan may leave out `min_per_meeting`.

## 12q. Changes of 2026-12-15 (CURR-HARNESS-V1-UX-POLISH-001)

These changes came with Matt Hester's Phase 2 approval of 2026-12-15. The kernel version, the record
grammars, the standing pair and the composer revision did not move.

- **The wording screen.** Twelve words that courses also teach with, "agent" among them, are refused
  only inside an internal phrase (section 8).
- **The summary's meeting lines.** When a meeting's label is its weekday, a 0.2.0 approval summary
  gives the weekday once ("Meeting 1: Monday, 2027-02-22."). A summary already written for the same
  plan with the weekday twice is recognized as it stands and never rewritten, so a plan prepared or
  approved before this change can still be planned again, approved and produced. The first format and
  the first edition keep their lines.
- **Word-budget warnings before production.** `weekly-guide-document-check` also lists every text
  over its word budget, as the run report does after production. A warning refuses nothing and never
  changes the exit code, and the check still writes nothing.

## 12r. Changes of 2026-12-16 (CURR-HARNESS-V1-FINAL-TIDY-001)

These changes came with Matt Hester's Phase 2 approval of 2026-12-16. The kernel version, the record
grammars, the standing pair and the composer revision did not move.

- **The wording screen.** Five more words that courses teach with (schema, manifest, governance,
  canonical and register) are refused only inside an internal phrase, in a guide's main text, its extra
  problems and its printed page alike. Until now the first three refused everywhere they stood alone, and
  the last two in the main text. Two kinds of wording are newly refused: phrases such as "register mark"
  and "canonical profile", until now read only in the main text, refuse in extra problems and on the
  printed page too, and identifiers such as `schema_type` and `manifest_entry` refuse everywhere.
- **The words that refuse even alone** are listed in section 8, and the validator holds that list to the
  screen's own (WT258).

## 13. The claim ceiling

Approval attribution is policy-attributed, not cryptographic identity authentication. The attempt
history is local single-operator evidence, not tamper-proof storage. A clean validator run proves the
bounded path does what its records say — never that a guide is pedagogically sound, correct,
complete, accessible, correctly timed, or fit to hand to anyone; no accessibility conformance is
claimed, and no cross-machine PDF byte reproducibility is claimed. **Activation did not raise this
ceiling by one inch.** Selecting the standing profiles is an extent-and-audience decision, not a
validation result: both profiles keep validation_scope `synthetic_fixture_only`, and selection
authorized no real-course run here — a declared scope and an authorization boundary, not an audited
execution history; the first real-course production this kernel has seen, the four Program children
of 2026-08-30, is recorded in the capability matrix under its own approval. The separate
product pilot is human product evidence for presentation only. The path caps at
`ready_for_human_review`; reviewing a guide, adopting anything in it, sending or sharing it,
authorizing any real-course run, opening a successor default epoch, selecting any
whole-course Instructor Guide Program, and every release decision are human-reserved.

**One line:** a syllabus, a canonical schedule, a public course, a closed assessment projection, and
a named human's teaching decisions become one governed plan for one actual course offering; a human
answers one plain-language question; the model drafts the teaching support and its extra practice;
the kernel validates one canonical record, composes it into Markdown, self-contained HTML, and a
clean printed PDF, stages, promotes, and delivers that PDF alone — and nothing anywhere in the path
can open an assessment, decide an approval, print a person the plan does not carry, or send a thing.
