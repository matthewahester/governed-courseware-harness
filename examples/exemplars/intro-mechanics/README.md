# Introductory Physics I: Mechanics (SYN-PHYS-1410): a synthetic exemplar

**Everything in this folder is synthetic.** The course SYN-PHYS-1410, its Spring 2027 term and its instructor, Prof.
Alex Rivera, are made up, and so is every object, measurement and number. No real course, student, or copyrighted
text is used. The one real person named is Matt Hester, who made the decisions, gave the attestation and gave the
approvals quoted below.

This folder takes one algebra-based physics course, from an instructor's informal syllabus, through three of the
harness's ordinary routes:

- a **Course Draft** (a public course notes site with two ungraded companion labs), through a saved reading of the
  syllabus, to a plan, an approval, and a produced and rendered draft;
- one **Assessment Draft** (Midterm 1, a tagged, key-free exam PDF over Parts I and II), to a plan, an approval, its
  written content and its produced PDF, which is in this folder; and
- one **Weekly Teaching Guide** for Week 6, "Forces, free-body diagrams and friction": a plan, an approval, the
  guide's written record and its clean teacher PDF, which is in this folder.

**Where it stands (2026-12-14).** Matt Hester approved all three plans on 2026-12-14. The drafts were produced
outside this repository, in the folders the plans name, and after his review of the rendered outputs he signed off
on all three for this folder. Their outputs were copied here byte for byte. The Course Draft's rendered preview is
in [`preview/`](preview/); open [`preview/index.html`](preview/index.html) in a browser. The exam (three pages) is
[`assessment-draft/midterm-1.v07.pdf`](assessment-draft/midterm-1.v07.pdf), and the guide's clean teacher PDF
(eleven pages) is [`weekly-guide/weekly-guide-week06.pdf`](weekly-guide/weekly-guide-week06.pdf). The private guide
package and the drafts' run records stay outside this repository.

This exemplar replaces an earlier one in this folder, a Fall 2027 Course Draft made on 2026-12-02 under the
presentation records of before version 1.0. The earlier one stays in the Git history.

## The files

| File | What it is | Written by |
|---|---|---|
| `syllabus.md` | The informal syllabus the reading binds, by its SHA-256 | Supplied by Matt Hester for this exemplar, labelled synthetic |
| `offering-reading.r1.yml` | The saved reading of the syllabus (course offering interpretation record, grammar 0.2.0) | Claude Code as a model reading, labelled synthetic; its three decisions are Matt Hester's |
| `run-choices.yml` | The plan id, the folder the Course Draft is built into, and each lab's own details | Claude Code |
| `cdp-syn-phys-1410-spring-2027.yml`, `.provenance.yml` | The plan request derived from the reading, and its private provenance | `offering-plan-request` |
| `cdp-syn-phys-1410-spring-2027.resolved.99d92e94c9a0.yml` | The resolved Course Draft plan | `draft-plan` |
| `approval_summary.99d92e94c9a0.md` | The Course Draft plan's plain-language summary, ending in its one question | `draft-plan` |
| `approval_template.99d92e94c9a0.yml` | The unfilled approval template (refused as an approval until a person's decision fills it) | `draft-plan` |
| `approval.99d92e94c9a0.yml` | The Course Draft approval, with Matt Hester's words | `draft-approve` |
| `course-draft-bundle/bundle.yml` | The Course Draft bundle manifest: each page, data file and figure bound by its SHA-256 | Claude Code |
| `course-draft-bundle/content/notes/unit-0N.qmd` | The four units of lecture notes | Claude Code (an AI model), labelled synthetic on each page |
| `course-draft-bundle/content/labs/unit-01.qmd`, `unit-03.qmd` | The two ungraded companion labs | Claude Code (an AI model), labelled synthetic on each page |
| `course-draft-bundle/content/downloads/unit-0N/*.csv` | The labs' three small data sets | Claude Code, by a script kept outside this repository |
| `course-draft-bundle/content/figures/unit-0N/*.svg` | The sixteen figures of the notes and labs | Claude Code, by the same script |
| `preview/` | The rendered Course Draft preview (Quarto's `_site/`), a byte copy of the produced draft's output; start at `preview/index.html`. Its `site_libs/` holds third-party libraries under their own licenses ([`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md)) | `draft-produce` (Quarto 1.8.26), outside this repository |
| `assessment-draft/midterm-1.v07.yml` | The Assessment Draft plan request | Claude Code, labelled synthetic |
| `assessment-draft/midterm-1.v07.resolved.fb13c35583e4.yml`, `approval_summary.fb13c35583e4.md`, `approval_template.fb13c35583e4.yml` | Its resolved plan, summary and unfilled template | `draft-plan` |
| `assessment-draft/approval.fb13c35583e4.yml` | The approval of the Midterm 1 plan, with Matt Hester's words | `draft-approve` |
| `assessment-draft/midterm-1.v07.source.yml` | The exam's structured, key-free content | Claude Code, labelled synthetic |
| `assessment-draft/midterm-1.v07.pdf` | The key-free exam PDF (three pages, tagged), a byte copy of the produced draft | the Assessment Draft's `draft-revise`, outside this repository |
| `weekly-guide/schedule.yml` | The lecture calendar for weeks 1 to 8 (Monday, Wednesday, Friday) | Claude Code, labelled synthetic |
| `weekly-guide/instructor-input.yml` | The instructor-input record: no teaching decisions, and Matt Hester's privacy attestation | Claude Code, labelled synthetic; the attestation is Matt Hester's |
| `weekly-guide/plan.week06.request.yml` | The Week 6 guide plan request, binding the syllabus, the calendar, the Unit 2 notes page and the instructor-input record by SHA-256 | Claude Code, labelled synthetic |
| `plan.week06.request.resolved.ac02f37146d9.yml`, `approval_summary.ac02f37146d9.md`, `approval_template.ac02f37146d9.yml` | Its resolved plan, summary and unfilled template (the guide's plan step writes them at the top of the input root) | `weekly-guide-plan` |
| `approval.ac02f37146d9.yml` | The approval of the guide plan, with Matt Hester's words | `weekly-guide-approve` |
| `weekly-guide/guide_document.week06.yml` | The guide's written record: every drafted claim, example, check and extra problem, with its source or `drafted` mark | Claude Code, labelled synthetic |
| `weekly-guide/weekly-guide-week06.pdf` | The clean teacher PDF (eleven pages, tagged), a byte copy of the guide's delivered PDF | `weekly-guide-revise`, outside this repository |

## The decisions, and whose they are

The reading records three decisions, each `decided_by: Matt Hester`, `decided_on: 2026-12-14`, `status:
passed_by_human`:

- **The starting configuration** (`D-config`): P5, lecture with companion labs, version 0.3.0, with no modifier.
  Recorded words: "Use P5, lecture with companion labs, version 0.3.0, with Lab 1 on Part I and Lab 2 on Part III."
- **Graded work** (`D-graded-work`): the syllabus's homework, quizzes, lab check-offs and writeups, midterms and
  final exam are not produced by the Course Draft. Recorded words: "Graded homework, quizzes, lab check-offs, exams,
  due dates, keys, and all Canvas logistics stay off the public site."
- **The end of the term** (`D-term-end`): recorded words, "The last day of class is April 30, 2027."

The same day he gave the instructor-input record's privacy attestation in the harness's exact words: "I attest this
record carries no student-identifying information, no individual accommodation detail, and no student performance
data."

He approved each plan separately on 2026-12-14, in reply to its summary; each approval record quotes his words for
that plan.

The reading's facts and readings, the unit plan, the run choices, the notes, labs, data and figures, the exam's
content, the calendar, and the guide's request and record were written by Claude Code (Opus 5.5) on 2026-12-14. No
claim is made that the physics, the pacing or the arithmetic is right; that review is the instructor's.

## How each step was run

Each command was run from the repository root, with `PYTHONDONTWRITEBYTECODE=1`, on Windows with Python 3.14 (`py
-3.14` is the Windows launcher's form). The plans were made, approved and produced with an input root outside the
repository. Its files were then copied here, and the plan steps and checks below were run again with this folder as
the input root:

```text
py -3.14 scripts/authoring_cli.py offering-check --record offering-reading.r1.yml --input-root examples/exemplars/intro-mechanics
py -3.14 scripts/check_course_offering_interpretation.py --path examples/exemplars/intro-mechanics/offering-reading.r1.yml --input-root examples/exemplars/intro-mechanics
py -3.14 scripts/authoring_cli.py offering-plan-request --record offering-reading.r1.yml --run-choices run-choices.yml --input-root examples/exemplars/intro-mechanics
py -3.14 scripts/authoring_cli.py draft-plan --plan cdp-syn-phys-1410-spring-2027.yml --input-root examples/exemplars/intro-mechanics
py -3.14 scripts/check_course_draft_bundle.py --path examples/exemplars/intro-mechanics/course-draft-bundle/bundle.yml
py -3.14 scripts/assessment_production_cli.py draft-plan --plan assessment-draft/midterm-1.v07.yml --input-root examples/exemplars/intro-mechanics
py -3.14 scripts/assessment_production_cli.py source-check --plan assessment-draft/midterm-1.v07.resolved.fb13c35583e4.yml --source assessment-draft/midterm-1.v07.source.yml --input-root examples/exemplars/intro-mechanics
py -3.14 scripts/check_weekly_instructor_guide_schedule.py --path examples/exemplars/intro-mechanics/weekly-guide/schedule.yml
py -3.14 scripts/check_weekly_instructor_guide_instructor_input.py --path examples/exemplars/intro-mechanics/weekly-guide/instructor-input.yml
py -3.14 scripts/authoring_cli.py weekly-guide-plan --plan weekly-guide/plan.week06.request.yml --input-root examples/exemplars/intro-mechanics
py -3.14 scripts/authoring_cli.py weekly-guide-document-check --plan plan.week06.request.resolved.ac02f37146d9.yml --document weekly-guide/guide_document.week06.yml --input-root examples/exemplars/intro-mechanics
```

Each exited 0 and left every file here byte for byte the same. The plan steps were also replayed in a folder holding
only the authored inputs, and they wrote the same plan requests, resolved plans, summaries and templates, byte for
byte. The drafts were produced from the outside input root with:

```text
py -3.14 scripts/authoring_cli.py draft-produce --plan cdp-syn-phys-1410-spring-2027.resolved.99d92e94c9a0.yml --approval approval.99d92e94c9a0.yml --bundle course-draft-bundle/bundle.yml --input-root <the input root>
py -3.14 scripts/assessment_production_cli.py draft-produce --plan assessment-draft/midterm-1.v07.resolved.fb13c35583e4.yml --approval assessment-draft/approval.fb13c35583e4.yml --source assessment-draft/midterm-1.v07.source.yml --input-root <the input root> --tex-toolchain-root <path>
py -3.14 scripts/authoring_cli.py weekly-guide-produce --plan plan.week06.request.resolved.ac02f37146d9.yml --approval approval.ac02f37146d9.yml --document weekly-guide/guide_document.week06.yml --input-root <the input root>
```

The exam and the guide were then corrected before Matt Hester's review, under the same approvals, with
`draft-revise` and `weekly-guide-revise` and the same arguments. The files here are the corrected ones.

The exam needs the pinned TeX Live 2026 tree that the tagged appearance v0.3 names; the intro-biology exemplar's
[README](../intro-biology/README.md) describes it under "The render path". The guide's production ran with
`CURRICULUM_AGENT_V3_PDFTOTEXT` and `CURRICULUM_AGENT_V3_PDFINFO` naming Poppler's `pdftotext.exe` and `pdfinfo.exe`
from a MiKTeX installation, and with Microsoft Edge installed.

**This folder is the input root.** A course's own folder is its input root, as the Course Draft model describes, so
the plan request and the plan step's files are written here and not at the repository root. The plans name draft
folders on the planning machine: to produce a draft elsewhere you choose your own folder, which makes a new plan and
needs a new approval.

## The Course Draft

- **Configuration:** P5, lecture with companion labs, 0.3.0. The plan takes the site layout the configuration names
  (`site_layout_course_family_instructional_labs_offering_v2`, 0.3.0) and resolves under the Course Draft standing
  epoch of 2026-12-12.
- **The four units of notes:** "Motion in One and Two Dimensions", "Forces and Newton's Laws", "Work, Energy and
  Momentum" and "Oscillations and Review", one for each part of the syllabus's topic plan.
- **The two labs:** "Cart on an Inclined Track", with Unit 1, and "Spring Stretch and Energy Conservation", with
  Unit 3. Both are ungraded practice on small synthetic data sets. The script that made the data is not included,
  because its settings are the values the labs ask students to find.
- **What it leaves out:** graded work, points, due dates, answer keys and learning-management-system logistics.

## The Assessment Draft

- **What it is:** a 50-minute midterm over Parts I and II: five questions, work on separate paper, a non-programmable
  scientific calculator allowed. It opens with a table of eight mechanics formulas. Question 3 quotes a student who
  says "Heavier objects always fall faster." The exam prints no figure; students draw their own.
- **Standing defaults:** the owner-decision epoch of 2026-12-09, so the tagged course-handout appearance v0.3 and the
  problem-set structure v0.7, with no override.
- **Why an exam is here:** this copy is public because SYN-PHYS-1410 is wholly synthetic. A real course's exam
  belongs in a private folder. No file here holds an answer, a solution, a key, a rubric or points for it.

## The Weekly Teaching Guide

- **What it is:** one private guide for Week 6 (February 22 to 26, 2027, three lectures), written for whoever teaches
  the course and organized by three learning objectives from the Unit 2 notes page: drawing a free-body diagram,
  applying Newton's second law along chosen axes, and telling static from kinetic friction. It uses the Weekly
  Teaching Guide 0.2.0 content and print profiles (the calm layout), which the owner-decision epoch of 2026-12-09
  names; the request pins none.
- **Why a private-surface guide is here:** a teacher guide belongs to the instructor, not to students or a course
  site. This copy is public because the course is wholly synthetic and a 0.2.0 teaching guide carries ungraded
  teaching examples and reserve practice, not graded assessment keys.
- **What it holds:** a week overview and map, then for each objective the takeaways, a warm-up, the lecture in full
  sentences, two worked examples, likely confusions with what to say, and a quick check that is not graded; then
  seven extra problems, unassigned and ungraded, with full solutions. The third objective's lecture carries a causal
  diagram of whether a crate slides on a ramp, with the arrow from the crate's mass to sliding marked as the one in
  question, because the mass cancels.
- **What it leaves out:** the Thursday lab, by the instructor's choice, and all graded work.

## Findings for readers

- **The syllabus counts fifteen weeks and the calendar holds fourteen.** Its topic plan runs to Week 15, but January
  19 to April 30, 2027, less Spring Break, is fourteen teaching weeks. The syllabus is left as written, by Matt
  Hester's choice.
- **A diagonal arrow's label can be misread in the causal diagram.** The label "scales it", on the arrow from the
  crate's mass to the pull down the slope, prints just under the label of the horizontal arrow above it. Nothing
  overlaps. The layout places the labels, so a fix belongs there and not in the guide's content.
- **The guide says "what exerts it", not "agent".** The guide's check for internal wording refuses the word "agent",
  which is also the standard physics term for the object that exerts a force.

## Note of 2026-12-15: what has changed since

The files here are kept as they were made, and the sections above keep their history. Later harness changes alter some
of what they say:

- **A guide may now name the agent of a force.** The check for internal wording reads "agent", and eleven other words
  that courses also teach with, only inside internal phrases such as "curriculum agent". This guide keeps "what exerts
  it".
- **Two approval summaries would now be written differently.** The Course Draft's counts its four left-out syllabus
  requirements in one line, and the guide's gives each meeting's weekday once. Plans and their digests do not change, so
  the approvals here stand. Run with this folder as the input root, the plan steps still recognize every file and change
  nothing. Replayed from the authored inputs alone, they write these two summaries, and the Course Draft's approval
  template, with other bytes than the ones here.

## License

This folder is under CC BY 4.0, except `preview/site_libs/`, which is third-party code under its own licenses.
[`LICENSE-docs.md`](../../../LICENSE-docs.md) says which license covers which files in this repository, and
[`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md) lists each bundled library with its license.
