# General Chemistry I (SYN-CHEM-1402): a synthetic exemplar

**Everything in this folder is synthetic.** The course SYN-CHEM-1402 and its Spring 2027 term are made up, and so is
every sample, measurement and reading. Constants such as molar masses, standard enthalpies and the gas constant are
ordinary reference values, some of them rounded. No real course, student, or copyrighted text is used. The one real
person named is Matt Hester, who made the decisions, gave the attestation and gave the approvals quoted below. The one
real book named is the required text, OpenStax *Chemistry 2e*, which the site links to and does not copy.

This folder takes one first-semester chemistry course, from a departmental syllabus, through three of the harness's
ordinary routes:

- a **Course Draft** (a public course notes site, with no labs), through a saved reading of the syllabus and one
  revision of that reading, to a plan, an approval, and a produced and rendered draft;
- one **Assessment Draft** (a cumulative midterm, made as a tagged, key-free problem-set PDF over Units 1 to 3 with
  one question on catalysts), to a plan, an approval, its written content and its produced PDF, which is in this
  folder; and
- one **Weekly Teaching Guide** for Week 12, "Chemical equilibrium and Le Chatelier perturbations": a plan, an
  approval, the guide's written record and its clean teacher PDF, which is in this folder.

**Where it stands (2026-12-14).** Matt Hester approved all three plans on 2026-12-14. The drafts were produced
outside this repository, in the folders the plans name, and after his review of the rendered outputs he signed off
on all three for this folder. Their outputs were copied here byte for byte. The Course Draft's rendered preview is
in [`preview/`](preview/); open [`preview/index.html`](preview/index.html) in a browser. The midterm (four pages) is
[`assessment-draft/cumulative-midterm.v07.pdf`](assessment-draft/cumulative-midterm.v07.pdf), and the guide's clean
teacher PDF (ten pages) is [`weekly-guide/weekly-guide-week12.pdf`](weekly-guide/weekly-guide-week12.pdf). The
private guide package and the drafts' run records stay outside this repository.

**Why the reading has two revisions.** Matt Hester approved a first Course Draft plan (`ad1cca0b9479`) the same day,
and `draft-produce` refused it: the constraints sentence in revision 1 of the reading named graded-work details, and
the public home page prints that sentence. Revision 2 changes only that sentence, and it names revision 1 by its
digest. A plan's files are never changed once written, so revision 2 made a new plan (`ac65397c9ff5`), which he
approved separately. Both revisions are here. The first plan, its summary and its approval stay outside this
repository.

## The files

| File | What it is | Written by |
|---|---|---|
| `syllabus.md` | The syllabus the reading binds, by its SHA-256 | Supplied by Matt Hester for this exemplar, labelled synthetic |
| `offering-reading.r1.yml` | Revision 1 of the saved reading of the syllabus (course offering interpretation record, grammar 0.2.0) | Claude Code as a model reading, labelled synthetic; its decisions are Matt Hester's |
| `offering-reading.r2.yml` | Revision 2, which supersedes revision 1 by digest; the Course Draft plan is made from this one | Claude Code, labelled synthetic; its seven decisions are Matt Hester's |
| `run-choices.r2.yml` | The plan id and the folder the Course Draft is built into | Claude Code |
| `cdp-syn-chem-1402-spring-2027-r2.yml`, `.provenance.yml` | The plan request derived from the reading, and its private provenance | `offering-plan-request` |
| `cdp-syn-chem-1402-spring-2027-r2.resolved.ac65397c9ff5.yml` | The resolved Course Draft plan | `draft-plan` |
| `approval_summary.ac65397c9ff5.md` | The Course Draft plan's plain-language summary, ending in its one question | `draft-plan` |
| `approval_template.ac65397c9ff5.yml` | The unfilled approval template (refused as an approval until a person's decision fills it) | `draft-plan` |
| `approval.ac65397c9ff5.yml` | The Course Draft approval, with Matt Hester's words | `draft-approve` |
| `course-draft-bundle/bundle.yml` | The Course Draft bundle manifest: each page and figure bound by its SHA-256 | Claude Code |
| `course-draft-bundle/content/unit-0N-*.qmd` | The five units of lecture notes | Claude Code (an AI model), labelled synthetic on each page |
| `course-draft-bundle/content/figures/unit-0N/*.svg` | The twenty-four figures of the notes | Claude Code, by scripts kept outside this repository |
| `preview/` | The rendered Course Draft preview (Quarto's `_site/`), a byte copy of the produced draft's output; start at `preview/index.html`. Its `site_libs/` holds third-party libraries under their own licenses ([`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md)) | `draft-produce` (Quarto 1.8.26), outside this repository |
| `assessment-draft/cumulative-midterm.v07.yml` | The Assessment Draft plan request | Claude Code, labelled synthetic |
| `assessment-draft/figures/calorimetry-temperature-time.svg` | The graph in question 3, bound in the plan by its SHA-256 | Claude Code (synthetic; the SVG subset admits no comment to say so) |
| `assessment-draft/cumulative-midterm.v07.resolved.05cd49763f0d.yml`, `approval_summary.05cd49763f0d.md`, `approval_template.05cd49763f0d.yml` | Its resolved plan, summary and unfilled template | `draft-plan` |
| `assessment-draft/approval.05cd49763f0d.yml` | The approval of the midterm plan, with Matt Hester's words | `draft-approve` |
| `assessment-draft/cumulative-midterm.v07.source.r2.yml` | The midterm's structured, key-free content, in its second version | Claude Code, labelled synthetic |
| `assessment-draft/cumulative-midterm.v07.pdf` | The key-free midterm PDF (four pages, tagged), a byte copy of the produced draft | the Assessment Draft's `draft-revise`, outside this repository |
| `weekly-guide/schedule.yml` | The lecture calendar for the fourteen teaching weeks (Tuesday, Thursday) | Claude Code, labelled synthetic |
| `weekly-guide/instructor-input.yml` | The instructor-input record: no teaching decisions, and Matt Hester's privacy attestation | Claude Code, labelled synthetic; the attestation is Matt Hester's |
| `weekly-guide/plan.week12.request.yml` | The Week 12 guide plan request, binding the syllabus, the calendar, the Unit 4 notes page and the instructor-input record by SHA-256 | Claude Code, labelled synthetic |
| `plan.week12.request.resolved.c9f26648cc8d.yml`, `approval_summary.c9f26648cc8d.md`, `approval_template.c9f26648cc8d.yml` | Its resolved plan, summary and unfilled template (the guide's plan step writes them at the top of the input root) | `weekly-guide-plan` |
| `approval.c9f26648cc8d.yml` | The approval of the guide plan, with Matt Hester's words | `weekly-guide-approve` |
| `weekly-guide/guide_document.week12.r2.yml` | The guide's written record, in its second version: every drafted claim, example, check and extra problem, with its source or `drafted` mark | Claude Code, labelled synthetic |
| `weekly-guide/weekly-guide-week12.pdf` | The clean teacher PDF (ten pages, tagged), a byte copy of the guide's delivered PDF | `weekly-guide-revise`, outside this repository |

## The decisions, and whose they are

The reading records seven decisions, each `decided_by: Matt Hester`, `decided_on: 2026-12-14`, `status:
passed_by_human`:

- **The meeting length** (`D-contact`): the syllabus gives a start time and no length. Recorded words: "Each
  Tuesday/Thursday lecture meeting is 75 minutes (9:30–10:45 AM)."
- **The weeks** (`D-weeks`): recorded words, "Use the 14 actual teaching weeks with Spring Break (Mar 22–26, 2027)
  unnumbered — Unit 4 covers Weeks 11–13 and Review & Synthesis is Week 14, so Week 12 (Apr 12–16, 2027) is squarely
  Chemical Equilibrium and Le Chatelier perturbations."
- **The starting configuration** (`D-config`): P1, lecture without labs, version 0.3.0, keeping its one modifier,
  `stats_visual_intensive`. Recorded words: "Use P1, lecture without labs, version 0.3.0. Keep the visual modifier
  with your proposed reason: Quantitative course taught through data displays and graphs: mole-ratio and
  limiting-reactant tables, pressure-volume and volume-temperature gas-law plots, calorimetry temperature-time curves
  and enthalpy diagrams, and concentration-time graphs of an equilibrium before and after a disturbance."
- **Graded work** (`D-graded-work`): the syllabus's homework, quizzes, midterms, recitation exercises and final exam
  are not produced by the Course Draft. Recorded words: "All graded homework, quizzes, exams, recitation/lab
  exercises, keys, due dates, and LMS details stay off the public site."
- **The textbook** (`D-sources`): recorded words, "Record OpenStax Chemistry 2e as an open-licensed (CC BY 4.0),
  zero-cost textbook using the official URL https://openstax.org/books/chemistry-2e/pages/1-introduction."
- **The start and end of the term** (`D-term-start`, `D-term-end`): recorded words, "Classes begin January 19, 2027,
  and the last day of class is April 30, 2027."

The same day he gave the instructor-input record's privacy attestation in the harness's exact words: "I attest this
record carries no student-identifying information, no individual accommodation detail, and no student performance
data."

He approved each plan separately on 2026-12-14, in reply to its summary; each approval record quotes his words for
that plan.

The reading's facts and readings, the unit plan, the run choices, the notes and figures, the midterm's content and
graph, the calendar, and the guide's request and record were written by Claude Code (Opus 5.5) on 2026-12-14. No
claim is made that the chemistry, the pacing or the arithmetic is right; that review is the instructor's.

## How each step was run

Each command was run from the repository root, with `PYTHONDONTWRITEBYTECODE=1`, on Windows with Python 3.14 (`py
-3.14` is the Windows launcher's form). The plans were made, approved and produced with an input root outside the
repository. Its files were then copied here, and the plan steps and checks below were run again with this folder as
the input root:

```text
py -3.14 scripts/authoring_cli.py offering-check --record offering-reading.r2.yml --input-root examples/exemplars/general-chemistry
py -3.14 scripts/check_course_offering_interpretation.py --path examples/exemplars/general-chemistry/offering-reading.r2.yml --input-root examples/exemplars/general-chemistry
py -3.14 scripts/authoring_cli.py offering-plan-request --record offering-reading.r2.yml --run-choices run-choices.r2.yml --input-root examples/exemplars/general-chemistry
py -3.14 scripts/authoring_cli.py draft-plan --plan cdp-syn-chem-1402-spring-2027-r2.yml --input-root examples/exemplars/general-chemistry
py -3.14 scripts/check_course_draft_bundle.py --path examples/exemplars/general-chemistry/course-draft-bundle/bundle.yml
py -3.14 scripts/assessment_production_cli.py draft-plan --plan assessment-draft/cumulative-midterm.v07.yml --input-root examples/exemplars/general-chemistry
py -3.14 scripts/assessment_production_cli.py source-check --plan assessment-draft/cumulative-midterm.v07.resolved.05cd49763f0d.yml --source assessment-draft/cumulative-midterm.v07.source.r2.yml --input-root examples/exemplars/general-chemistry
py -3.14 scripts/check_weekly_instructor_guide_schedule.py --path examples/exemplars/general-chemistry/weekly-guide/schedule.yml
py -3.14 scripts/check_weekly_instructor_guide_instructor_input.py --path examples/exemplars/general-chemistry/weekly-guide/instructor-input.yml
py -3.14 scripts/authoring_cli.py weekly-guide-plan --plan weekly-guide/plan.week12.request.yml --input-root examples/exemplars/general-chemistry
py -3.14 scripts/authoring_cli.py weekly-guide-document-check --plan plan.week12.request.resolved.c9f26648cc8d.yml --document weekly-guide/guide_document.week12.r2.yml --input-root examples/exemplars/general-chemistry
```

Each exited 0 and left every file here byte for byte the same. The plan steps were also replayed in a folder holding
only the authored inputs, and they wrote the same plan requests, resolved plans, summaries and templates, byte for
byte. The drafts were produced from the outside input root with the `gch` command, which runs the same scripts:

```text
py -3.14 -m gch authoring draft-produce --plan cdp-syn-chem-1402-spring-2027-r2.resolved.ac65397c9ff5.yml --approval approval.ac65397c9ff5.yml --bundle course-draft-bundle/bundle.yml --input-root <the input root>
py -3.14 -m gch assessment draft-produce --plan assessment-draft/cumulative-midterm.v07.resolved.05cd49763f0d.yml --approval assessment-draft/approval.05cd49763f0d.yml --source <the content's first version> --input-root <the input root> --tex-toolchain-root <path>
py -3.14 -m gch authoring weekly-guide-produce --plan plan.week12.request.resolved.c9f26648cc8d.yml --approval approval.c9f26648cc8d.yml --document <the guide record's first version> --input-root <the input root>
```

The midterm and the guide were then corrected before Matt Hester's review, under the same approvals, with
`draft-revise` and `weekly-guide-revise`, naming the second versions here (`cumulative-midterm.v07.source.r2.yml` and
`guide_document.week12.r2.yml`). The comment at the top of each says what changed. The first versions stay outside
this repository.

The midterm needs the pinned TeX Live 2026 tree that the tagged appearance v0.3 names; the intro-biology exemplar's
[README](../intro-biology/README.md) describes it under "The render path". The guide's production ran with
`CURRICULUM_AGENT_V3_PDFTOTEXT` and `CURRICULUM_AGENT_V3_PDFINFO` naming Poppler's `pdftotext.exe` and `pdfinfo.exe`
from a MiKTeX installation, and with Microsoft Edge installed.

**This folder is the input root.** A course's own folder is its input root, as the Course Draft model describes, so
the plan request and the plan step's files are written here and not at the repository root. The plans name draft
folders on the planning machine: to produce a draft elsewhere you choose your own folder, which makes a new plan and
needs a new approval.

## The Course Draft

- **Configuration:** P1, lecture without labs, 0.3.0, with its `stats_visual_intensive` modifier. The plan takes the
  site layout the configuration names (`site_layout_course_family_offering_v2`, 0.8.0) and resolves under the Course
  Draft standing epoch of 2026-12-12.
- **The five units of notes:** "Matter, Moles and Stoichiometry", "Gases and Kinetic Theory", "Thermochemistry and
  Enthalpy", "Chemical Equilibrium" and "Review and Synthesis", one for each row of the syllabus's schedule.
- **The textbook:** the home page names OpenStax *Chemistry 2e* as the zero-cost required text, and each unit points
  to its matching chapters. The reading records its access and license as stated, not verified.
- **What it leaves out:** graded work, points, due dates, answer keys and learning-management-system logistics.

## The Assessment Draft

- **What it is:** a 50-minute cumulative midterm in the harness's problem-set family: five questions, work on
  separate paper, a non-programmable scientific calculator allowed. Question 1 opens with a table of ten formulas and
  constants for use on any question. Question 3 prints a calorimetry temperature-time graph, and Question 5 quotes a
  student who says "Adding a catalyst shifts equilibrium toward products."
- **Standing defaults:** the owner-decision epoch of 2026-12-09, so the tagged course-handout appearance v0.3 and the
  problem-set structure v0.7, with no override.
- **Why a midterm is here:** this copy is public because SYN-CHEM-1402 is wholly synthetic. A real course's exam
  belongs in a private folder. No file here holds an answer key, a solution, a rubric or points for this midterm.

## The Weekly Teaching Guide

- **What it is:** one private guide for Week 12 (April 12 to 16, 2027, two lectures), written for whoever teaches the
  course and organized by the last two learning objectives of the Unit 4 notes page: predicting how a changed
  concentration, gas volume or temperature shifts an equilibrium, and explaining why a catalyst shortens the wait but
  changes neither K nor the final mixture. It uses the Weekly Teaching Guide 0.2.0 content and print profiles (the
  calm layout), which the owner-decision epoch of 2026-12-09 names; the request pins none.
- **Why a private-surface guide is here:** a teacher guide belongs to the instructor, not to students or a course
  site. This copy is public because the course is wholly synthetic and a 0.2.0 teaching guide carries ungraded
  teaching examples and reserve practice, not graded assessment keys.
- **What it holds:** a week overview and map, then for each objective the takeaways, a warm-up, the lecture in full
  sentences, two worked examples, likely confusions with what to say, and a quick check that is not graded; then
  seven extra problems, unassigned and ungraded, with full solutions. The second objective's lecture carries a causal
  diagram that keeps an equilibrium shift apart from a change in reaction rate. Its arrow from adding a catalyst to an
  equilibrium shift is marked as the one in question, because a catalyst speeds both directions by the same factor.
- **What it leaves out:** all graded work.

## Findings for readers

- **The syllabus counts fifteen weeks and the calendar holds fourteen.** Its schedule runs to Week 15, but January 19
  to April 30, 2027, less Spring Break, is fourteen teaching weeks. By Matt Hester's decision Unit 4 takes Weeks 11 to
  13 and the review takes Week 14. The syllabus is left as written.
- **A plan's constraints sentence is printed on the public home page.** It should say that graded work stays off the
  site without naming its details. Here the first wording named them, and the Course Draft refused to build.
- **The graph's caption gives its readings.** The PDF prints the plan's description of the calorimetry graph as its
  caption, so the page itself states 22.0, 27.7 and 28.0 degrees Celsius. Question 3 asks why the cooling line is
  extended back and what follows from it, not for those readings. A different caption would need a new plan.
- **One claim runs through all three drafts, by design.** The Unit 4 notes discuss the claim that a catalyst shifts an
  equilibrium, the guide marks it as the arrow in question, and the midterm's Question 5 asks about it. The guide also
  shares its sealed syringe of N₂O₄ and NO₂ with practice question 3 of the Unit 4 notes, so a class taught from the
  guide has seen most of that ungraded question's answers. Matt Hester reviewed both overlaps and kept them.

## Note of 2026-12-15: what has changed since

The files here are kept as they were made, and the sections above keep their history. Later harness changes alter some
of what they say:

- **The plan step now refuses wording the public pages may not print.** `draft-plan` checks the same pages that
  `draft-produce` writes, so the first plan here would be refused before anyone was asked to approve it.
- **Two approval summaries would now be written differently.** The Course Draft's counts its four left-out syllabus
  requirements in one line, and the guide's gives each meeting's weekday once. Plans and their digests do not change, so
  the approvals here stand. Run with this folder as the input root, the plan steps still recognize every file and change
  nothing. Replayed from the authored inputs alone, they write these two summaries, and the Course Draft's approval
  template, with other bytes than the ones here.

## License

This folder is under CC BY 4.0, except `preview/site_libs/`, which is third-party code under its own licenses.
[`LICENSE-docs.md`](../../../LICENSE-docs.md) says which license covers which files in this repository, and
[`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md) lists each bundled library with its license.
