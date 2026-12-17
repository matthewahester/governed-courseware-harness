# Quantitative Environmental Modeling (SYN-ENVS-2200): a synthetic exemplar

**Everything in this folder is synthetic.** Example State University, its Department of Environmental Science, Dr.
L. Example, the course SYN-ENVS-2200 and its Spring 2027 term are made up, and so is every lake, stream, watershed
and number. No real course, student, place, study or copyrighted text is used. The one real person named is Matt
Hester, who made the decisions, gave the attestation and gave the approvals quoted below.

This folder takes one lecture course in environmental modeling through two of the harness's ordinary routes:

- a **Course Draft** (a public course reference site of lecture notes), from a prose syllabus, through a saved
  reading of it, to a plan, an approval, and a produced and rendered draft; and
- one **Weekly Teaching Guide** for Week 10, "Tracing causal pathways from watershed runoff to algal blooms": a
  plan, an approval, the guide's written record and its clean teacher PDF, which is in this folder.

Its starting configuration is the reference variant of P1, lecture without labs, so the course site is a course
reference: it states no term, no dates and no meeting pattern, and it can serve any offering of the course.

**Where it stands (2026-12-12).** Matt Hester approved both plans on 2026-12-12. Both were produced outside this
repository, in the folders the plans name, and their outputs were copied here byte for byte. The Course Draft's
rendered preview is in [`preview/`](preview/); open [`preview/index.html`](preview/index.html) in a browser. The
guide's clean teacher PDF (nine pages) is
[`weekly-guide/weekly-guide-week10.pdf`](weekly-guide/weekly-guide-week10.pdf). The private guide package and the
drafts' run records stay outside this repository. A produced draft is evidence for the instructor's review, not an
acceptance of it.

## The files

| File | What it is | Written by |
|---|---|---|
| `syllabus.md` | The prose syllabus the reading binds, by its SHA-256, with a grading paragraph ("Quizzes (drop 2): 15%" and three more lines) and a Spring Break of March 22-26, 2027 | Claude Code, labelled synthetic |
| `offering-reading.r1.yml` | The saved reading of the syllabus (course offering interpretation record, grammar 0.2.0) | Claude Code as a model reading, labelled synthetic; its two decisions are Matt Hester's |
| `run-choices.yml` | The plan id and the folder the Course Draft will be built into | Claude Code |
| `cdp-syn-envs-2200-spring-2027.yml`, `.provenance.yml` | The plan request derived from the reading, and its private provenance | `offering-plan-request` |
| `cdp-syn-envs-2200-spring-2027.resolved.7a010b406401.yml` | The resolved Course Draft plan | `draft-plan` |
| `approval_summary.7a010b406401.md` | The Course Draft plan's plain-language summary, ending in its one question | `draft-plan` |
| `approval_template.7a010b406401.yml` | The unfilled approval template (refused as an approval until a person's decision fills it) | `draft-plan` |
| `approval.7a010b406401.yml` | The Course Draft approval, with Matt Hester's words | `draft-approve` |
| `course-draft-bundle/bundle.yml` | The Course Draft bundle manifest: each page and figure bound by its SHA-256 | Claude Code |
| `course-draft-bundle/content/unit-0N-*.qmd` | The three units of lecture notes | Claude Code (an AI model), labelled synthetic on each page |
| `course-draft-bundle/content/figures/unit-0N/*.svg` | The nine figures of the notes, three per unit | Claude Code, by a deterministic script kept outside this repository |
| `preview/` | The rendered Course Draft preview (Quarto's `_site/`), a byte copy of the produced draft's output; start at `preview/index.html`. Its `site_libs/` holds third-party libraries under their own licenses ([`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md)) | `draft-produce` (Quarto 1.8.26, code execution off), outside this repository |
| `weekly-guide/schedule.yml` | The course calendar for weeks 9 to 11 (Tuesday and Thursday, with the Spring Break week unnumbered) | Claude Code, labelled synthetic |
| `weekly-guide/instructor-input.yml` | The instructor-input record: no teaching decisions, and Matt Hester's privacy attestation | Claude Code, labelled synthetic; the attestation is Matt Hester's |
| `weekly-guide/plan.week10.request.yml` | The Week 10 guide plan request, binding the syllabus, the calendar, the Unit 3 notes page and the instructor-input record by SHA-256 | Claude Code, labelled synthetic |
| `plan.week10.request.resolved.e6a390d711c7.yml`, `approval_summary.e6a390d711c7.md`, `approval_template.e6a390d711c7.yml` | Its resolved plan, summary and unfilled template (the guide's plan step writes them at the top of the input root) | `weekly-guide-plan` |
| `approval.e6a390d711c7.yml` | The approval of the guide plan, with Matt Hester's words | `weekly-guide-approve` |
| `weekly-guide/guide_document.week10.yml` | The guide's written record: every drafted claim, example, check and extra problem, with its source or `drafted` mark | Claude Code, labelled synthetic |
| `weekly-guide/weekly-guide-week10.pdf` | The clean teacher PDF (nine pages, tagged), a byte copy of the guide's delivered PDF | `weekly-guide-produce`, outside this repository |

## The decisions, and whose they are

The reading records two decisions, each `decided_by: Matt Hester`, `decided_on: 2026-12-12`, `status:
passed_by_human`, in the words he confirmed on 2026-12-12:

- **The starting configuration** (`D-config`): P1, lecture without labs, in its reference variant, version 0.2.0,
  with the `stats_visual_intensive` reason "Quantitative course taught through data displays and graphs: box-model
  stock-and-flow diagrams, decay and logistic growth curves, and causal pathway diagrams from land use to lake
  oxygen". His words: "SYN-ENVS-2200 uses the P1 reference variant, lecture without labs, version 0.2.0, with the
  stats_visual_intensive reason."
- **Graded work** (`D-graded`): the syllabus's graded work (quizzes, problem sets, a modeling project and a final
  exam, all managed in the LMS) is not produced by the Course Draft. His words: "Graded work in either syllabus stays
  out of the draft."

On 2026-12-12 he gave the instructor-input record's privacy attestation in the harness's exact words: "I attest this
record carries no student-identifying information, no individual accommodation detail, and no student performance
data."

He approved both plans on 2026-12-12 in one reply that also covered the Introductory Data Science exemplar's two
plans: "Yes, I approve all four plans as summarized (e242e4d855a7, 7a010b406401, 5efff0c8c974, and e6a390d711c7),
including the Lab 3 t-interval adjustment and widened bootstrap histogram axis." Each approval record quotes those
words in full. (The Lab 3 and histogram changes belong to the data science exemplar.)

Everything else here (the syllabus, the reading's facts and readings, the unit plan, the run choices, the notes and
their figures, the calendar, the guide plan request and the guide's record) was written by Claude Code (Opus 5.5) on
2026-12-12. No claim is made that the environmental science, the pacing or the arithmetic is right; that review is
the instructor's.

## How each step was run

Each command was run from the repository root, with `PYTHONDONTWRITEBYTECODE=1`, on Windows with Python 3.14 (`py
-3.14` is the Windows launcher's form). The plans were made, approved and produced in a byte-identical copy of this
folder kept outside the repository, so that nothing sat untracked in it before the approvals. The files were then
copied here, and the plan steps and checks below were run again with this folder as the input root:

```text
py -3.14 scripts/authoring_cli.py offering-check --record offering-reading.r1.yml --input-root examples/exemplars/environmental-modeling
py -3.14 scripts/check_course_offering_interpretation.py --path examples/exemplars/environmental-modeling/offering-reading.r1.yml --input-root examples/exemplars/environmental-modeling
py -3.14 scripts/authoring_cli.py offering-plan-request --record offering-reading.r1.yml --run-choices run-choices.yml --input-root examples/exemplars/environmental-modeling
py -3.14 scripts/authoring_cli.py draft-plan --plan cdp-syn-envs-2200-spring-2027.yml --input-root examples/exemplars/environmental-modeling
py -3.14 scripts/check_course_draft_bundle.py --path examples/exemplars/environmental-modeling/course-draft-bundle/bundle.yml
py -3.14 scripts/check_weekly_instructor_guide_schedule.py --path examples/exemplars/environmental-modeling/weekly-guide/schedule.yml
py -3.14 scripts/check_weekly_instructor_guide_instructor_input.py --path examples/exemplars/environmental-modeling/weekly-guide/instructor-input.yml
py -3.14 scripts/authoring_cli.py weekly-guide-plan --plan weekly-guide/plan.week10.request.yml --input-root examples/exemplars/environmental-modeling
py -3.14 scripts/authoring_cli.py weekly-guide-document-check --plan plan.week10.request.resolved.e6a390d711c7.yml --document weekly-guide/guide_document.week10.yml --input-root examples/exemplars/environmental-modeling
```

Each exited 0 and left every file here byte for byte the same. The plan steps were also replayed in an empty folder
holding only the authored inputs, and they wrote the same plan requests, resolved plans, summaries and templates,
byte for byte. The drafts were produced, in the copy, with:

```text
py -3.14 scripts/authoring_cli.py draft-produce --plan cdp-syn-envs-2200-spring-2027.resolved.7a010b406401.yml --approval approval.7a010b406401.yml --bundle course-draft-bundle/bundle.yml --input-root <the copy>
py -3.14 scripts/authoring_cli.py weekly-guide-produce --plan plan.week10.request.resolved.e6a390d711c7.yml --approval approval.e6a390d711c7.yml --document weekly-guide/guide_document.week10.yml --input-root <the copy>
```

Both exited 0. The guide's production ran with `CURRICULUM_AGENT_V3_PDFTOTEXT` and `CURRICULUM_AGENT_V3_PDFINFO`
naming Poppler's `pdftotext.exe` and `pdfinfo.exe` from a MiKTeX installation, and with Microsoft Edge installed:
the calm layout's render checks read each word's position on the page, which Xpdf's `pdftotext` does not give.

**This folder is the input root.** A course's own folder is its input root, as the Course Draft model describes, so
the plan request and the plan step's files are written here and not at the repository root.

## The Course Draft

- **Configuration:** P1, lecture without labs, reference variant, 0.2.0, with its one modifier. The plan takes the
  course-reference site layout the configuration names (`site_layout_course_family_reference_v2`, 0.8.0) and
  resolves under the Course Draft standing epoch of 2026-12-12. Because the site is a course reference, no page
  states a term, a date or a meeting pattern.
- **The three units of notes:** "Stocks, flows and box models" (a lake as one well-mixed box, residence time and the
  approach to steady state), "Rates, decay and feedback" (first-order decay and half-lives, exponential and logistic
  growth, feedback loops), and "Causal pathways in watersheds" (nitrogen loads from land cover and export coefficients, causal
  diagrams, mediators and confounding). Each unit has three figures, two worked examples and a transfer example,
  and carries no graded work, no points and no answer key.

## The Weekly Teaching Guide

- **What it is:** one private guide for Week 10, written for whoever teaches the course and organized by the two
  learning objectives the Unit 3 notes page states for this part of the unit: estimating a watershed's yearly
  nitrogen load from land-cover areas and export coefficients, and tracing a causal pathway from storm runoff to low
  bottom-water oxygen while naming a confounder that could imitate it. It uses the Weekly Teaching Guide 0.2.0
  content and print profiles (the calm layout, `calm_v2`), which the owner-decision epoch of 2026-12-09 names; the
  request pins none.
- **Why a private-surface guide is here:** a teacher guide belongs to the instructor, not to students or a course
  site. This copy is public because SYN-ENVS-2200 is wholly synthetic and a 0.2.0 teaching guide carries ungraded
  teaching examples and reserve practice, not graded assessment keys.
- **Its week:** March 29 to April 2, 2027, with two meetings, Meeting A on Tuesday, March 30 and Meeting B on
  Thursday, April 1, both printed from the calendar. The calendar leaves the Spring Break week (March 22-26, 2027)
  unnumbered, so the week after Week 9 is Week 10.
- **What it binds:** the syllabus (six relied-on statements, each tied to its own words: the four grading lines, the
  causal-pathway outcome and the open-materials commitment), the calendar, the Unit 3 notes page and the
  instructor-input record, each by SHA-256. The record carries no teaching decision, so the guide prints none, and
  the plan records the assessment planning note as not applicable.
- **What it holds:** a week map on page 1, a week overview, then for each objective the takeaways, a warm-up, the
  lecture in full sentences, worked examples set out step by step (the first with a step table), likely confusions
  with what to say, and a quick check that is not graded; then six extra problems, unassigned and ungraded, with full
  solutions, across five kinds of task, two of them in lettered parts (a) to (c). The first objective's lecture
  carries the export-coefficient table, adapted row for row from the Unit 3 page; the second carries a causal
  diagram of six nodes whose six arrows are each labelled, with the arrow from algal biomass to low oxygen marked as
  the one in question.
- **Who wrote it:** Claude Code (Opus 5.5) wrote the guide's record on 2026-12-12 and checked it with
  `weekly-guide-document-check` against the resolved plan before the approval. The extra problems use their own
  watersheds and coefficients, so none reuses the worked examples' or the notes page's numbers.
- **Its own folders:** the guide's private package and its clean teacher PDF each sit in a folder of their own
  outside this repository. The kernel refuses a folder inside the repository or the input root, so only the clean
  PDF is copied here.

## A finding for readers: the in-question marker touches a two-line label

In the guide's causal diagram, the marker the calm layout draws on the arrow in question (a small circled question
mark at the arrow's midpoint) touches the descenders of that arrow's label when the label wraps to two lines: here
"decay uses up oxygen", whose second line "up oxygen" sits just above the marker. The label stays legible and the
render checks pass, so nothing was changed. The overlap comes from where the layout places the marker relative to a
wrapped label, so its fix belongs in the layout, not in the guide's content.

## License

This folder is under CC BY 4.0, except `preview/site_libs/`, which is third-party code under its own licenses.
[`LICENSE-docs.md`](../../../LICENSE-docs.md) says which license covers which files in this repository, and
[`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md) lists each bundled library with its license.
