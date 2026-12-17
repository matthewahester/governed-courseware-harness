# Introductory Quantitative Biology (SYN-BIOL-1400): a synthetic exemplar

**Everything in this folder is synthetic.** Example State University, Dr. A. Example, the course SYN-BIOL-1400 and
its Fall 2027 term are made up. No real course, student, or copyrighted text is used. The one real person named is
Matt Hester: as the person who made the decisions quoted below, and in the name of the site appearance the Course
Draft plan selects ("Matt Hester live course-site family"), which the plan takes from the harness's own presentation
record.

This folder takes one small biology course through the harness's ordinary routes:

- a **Course Draft** (the public course notes site), from a syllabus, through a saved reading of it, to a plan, an
  approval, and a produced and rendered draft;
- one **Assessment Draft** (a private, key-free problem-set PDF over Units 1 to 3), to a plan, an approval, its
  written content and its produced PDF, which is in this folder, and the same problem set again under the
  problem-set structure v0.7; and
- one **Weekly Teaching Guide** for Week 4, a synthetic demonstration of the private-surface teacher guide
  workflow: a plan, an approval, the guide's written record and its clean teacher PDF, which is in this folder.

**Where it stands (2026-12-03).** Matt Hester approved both plans, and after his review accepted the rendered Course
Draft and the problem-set PDF as rendered. The Course Draft's rendered preview is copied here byte for byte, in
[`preview/`](preview/); open [`preview/index.html`](preview/index.html) in a browser. The first Assessment Draft
plan's production stopped: its approved figure is too wide for the tagged appearance (see "A second finding" below),
and a narrower figure changes the plan, which needs a new approval. On his answer of 2026-12-02 the same curve was
redrawn 360 units wide and a **second Assessment Draft plan** was made
(`assessment-draft/problem-set-units-1-3.w370.yml`, resolved digest `9e48cf09a21d`). He approved it on 2026-12-02,
and its key-free PDF preview (two pages) is copied here byte for byte, as
[`assessment-draft/problem-set-units-1-3.pdf`](assessment-draft/problem-set-units-1-3.pdf). The first plan, its
summary and its approval stay unchanged, as the record of the refused production. The drafts' private run records
stay outside this repository.

**Added on 2026-12-10.** Two more drafts were made for the harness's release, each from a plan Matt Hester approved
on 2026-12-10. The problem set was planned again under the owner-decision epoch of 2026-12-09, which selects the
problem-set structure v0.7; the request is the second plan's with only its folder changed
(`assessment-draft/problem-set-units-1-3.v07.yml`, resolved digest `0aafd977d257`). v0.7 changes only the padding
of formula tables and this set has none, so its two-page PDF,
[`assessment-draft/problem-set-units-1-3.v07.pdf`](assessment-draft/problem-set-units-1-3.v07.pdf), carries the
same text as the earlier one. The Week 4 Weekly Teaching Guide (resolved digest `f49f43d6fed2`) is described in
"The Weekly Teaching Guide" below; its ten-page clean teacher PDF is copied here byte for byte, as
[`weekly-guide/weekly-guide-week04.pdf`](weekly-guide/weekly-guide-week04.pdf).

## The files

| File | What it is | Written by |
|---|---|---|
| `syllabus.md` | The syllabus the reading binds, by its SHA-256 | Claude Code, labelled synthetic |
| `syllabus.tex` | The same syllabus, typeset; not bound and not compiled here | Claude Code, labelled synthetic |
| `offering-reading.r1.yml` | The saved reading of the syllabus (course offering interpretation record, grammar 0.2.0) | Claude Code as a model reading, labelled synthetic; its two decisions are Matt Hester's |
| `run-choices.yml` | The plan id and the folder the Course Draft will be built into | Claude Code |
| `cdp-syn-biol-1400-fall-2027.yml`, `.provenance.yml` | The plan request derived from the reading, and its private provenance | `offering-plan-request` |
| `cdp-syn-biol-1400-fall-2027.resolved.374438219c4f.yml` | The resolved Course Draft plan | `draft-plan` |
| `approval_summary.374438219c4f.md` | The Course Draft plan's plain-language summary, ending in its one question | `draft-plan` |
| `approval_template.374438219c4f.yml` | The unfilled approval template (refused as an approval until a person's decision fills it) | `draft-plan` |
| `assessment-draft/problem-set-units-1-3.yml` | The Assessment Draft plan, from the request below | Claude Code, labelled synthetic |
| `assessment-draft/figures/enzyme-saturation-curve.svg` | The figure for question 1, bound in the plan by its SHA-256 | Claude Code (synthetic; the SVG subset admits no comment to say so) |
| `assessment-draft/problem-set-units-1-3.resolved.60d5f5f689f5.yml` | The resolved Assessment Draft plan | `draft-plan` |
| `assessment-draft/approval_summary.60d5f5f689f5.md` | Its plain-language summary, ending in its one question | `draft-plan` |
| `assessment-draft/approval_template.60d5f5f689f5.yml` | Its unfilled approval template | `draft-plan` |
| `approval.374438219c4f.yml`, `assessment-draft/approval.60d5f5f689f5.yml` | The two approvals, with Matt Hester's words | `draft-approve` |
| `course-draft-bundle/bundle.yml` | The Course Draft bundle manifest: each page and figure bound by its SHA-256 | Claude Code |
| `course-draft-bundle/content/unit-0N-*.qmd` | The three units of lecture notes | Claude Code (an AI model), labelled synthetic on each page |
| `course-draft-bundle/content/figures/unit-0N/*.svg` | The fourteen figures of the notes | Claude Code, by a script kept outside this repository |
| `preview/` | The rendered Course Draft preview (Quarto's `_site/`), a byte copy of the produced draft's output; start at `preview/index.html`. Its `site_libs/` holds third-party libraries under their own licenses ([`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md)) | `draft-produce`, re-rendered by `draft-render` (Quarto 1.8.26), outside this repository |
| `assessment-draft/problem-set-units-1-3.source.yml` | The problem set's structured, key-free content | Claude Code, labelled synthetic |
| `assessment-draft/figures/enzyme-saturation-curve.w370.svg` | The question 1 figure redrawn 360 units wide: same curve, same values | Claude Code |
| `assessment-draft/problem-set-units-1-3.w370.yml` | The second Assessment Draft plan: the first, with only the figure's SHA-256 changed | Claude Code, labelled synthetic |
| `assessment-draft/problem-set-units-1-3.w370.resolved.9e48cf09a21d.yml`, `approval_summary.9e48cf09a21d.md`, `approval_template.9e48cf09a21d.yml` | Its resolved plan, summary and unfilled template | `draft-plan` |
| `assessment-draft/approval.9e48cf09a21d.yml` | The approval of the second plan, with Matt Hester's words | `draft-approve` |
| `assessment-draft/problem-set-units-1-3.w370.source.yml` | The same content bound to the second plan (four values differ: plan reference, plan digest, figure path and figure SHA-256) | Claude Code, labelled synthetic |
| `assessment-draft/problem-set-units-1-3.pdf` | The key-free problem-set PDF (two pages), a byte copy of the second plan's produced draft | the Assessment Draft's `draft-produce`, outside this repository |
| `assessment-draft/problem-set-units-1-3.v07.yml` | The v0.7 Assessment Draft plan: the second, with only its folder changed | Claude Code, labelled synthetic |
| `assessment-draft/problem-set-units-1-3.v07.resolved.0aafd977d257.yml`, `approval_summary.0aafd977d257.md`, `approval_template.0aafd977d257.yml` | Its resolved plan, summary and unfilled template | `draft-plan` |
| `assessment-draft/approval.0aafd977d257.yml` | The approval of the v0.7 plan, with Matt Hester's words | `draft-approve` |
| `assessment-draft/problem-set-units-1-3.v07.source.yml` | The same content bound to the v0.7 plan (two values differ: plan reference and plan digest) | Claude Code, labelled synthetic |
| `assessment-draft/problem-set-units-1-3.v07.pdf` | The key-free problem-set PDF (two pages), a byte copy of the v0.7 plan's produced draft | the Assessment Draft's `draft-produce`, outside this repository |
| `weekly-guide/schedule.yml` | The course calendar for weeks 1 to 5 (Monday, Wednesday, Friday, with Labor Day off) | Claude Code, labelled synthetic |
| `weekly-guide/instructor-input.yml` | The instructor-input record: no teaching decisions, and Matt Hester's privacy attestation | Claude Code, labelled synthetic; the attestation is Matt Hester's |
| `weekly-guide/plan.week04.request.yml` | The Week 4 guide plan request, binding the syllabus, the calendar, the Unit 1 notes page and the instructor-input record by SHA-256 | Claude Code, labelled synthetic |
| `plan.week04.request.resolved.f49f43d6fed2.yml`, `approval_summary.f49f43d6fed2.md`, `approval_template.f49f43d6fed2.yml` | Its resolved plan, summary and unfilled template (the guide's plan step writes them at the top of the input root) | `weekly-guide-plan` |
| `approval.f49f43d6fed2.yml` | The approval of the guide plan, with Matt Hester's words | `weekly-guide-approve` |
| `weekly-guide/guide_document.week04.yml` | The guide's written record: every drafted claim, example, check and extra problem, with its source or `drafted` mark | Claude Code, labelled synthetic |
| `weekly-guide/weekly-guide-week04.pdf` | The clean teacher PDF (ten pages), a byte copy of the guide's delivered PDF | `weekly-guide-produce`, outside this repository |

## The decisions, and whose they are

The reading records two decisions, each `decided_by: Matt Hester`, `decided_on: 2026-12-02`, `status:
passed_by_human`, with his own words from his answer of 2026-12-02 on the exemplar readings:

- **The starting configuration** (`D-config`): P1, lecture without labs, version 0.2.0, with the
  `stats_visual_intensive` reason "Quantitative course taught through data displays and graphs: enzyme-kinetics
  reaction curves, Mendelian inheritance ratios, and exponential versus logistic population growth plots". His words:
  "X2 uses P1, lecture without labs, with the spec's stats_visual_intensive reason."
- **Graded work** (`D-graded`): the syllabus's graded work (four problem sets, a midterm and a final exam) is not
  produced by the Course Draft. His words: "Graded work in either syllabus stays out of the draft."

For the Assessment Draft his words were "For X2's Assessment Draft, I grant it its own private draft folder for this
exemplar." The ordinary Assessment Draft route has no grant or access record (it reads public course material only),
so these words are recorded here and not in a record; the folder they cover is the one the plan names, which he
approves, or changes, with the plan.

He approved both plans on 2026-12-02; each approval record quotes his words for that plan.

On 2026-12-10 he approved the v0.7 problem-set plan, in words that begin "I approve the v0.7 problem-set plan
(digest `0aafd977d257`)", and the Week 4 guide plan, in the words "Yes, approve it". Each approval record quotes
his words in full. The same day he gave the instructor-input record's privacy attestation in the harness's exact
words: "I attest this record carries no student-identifying information, no individual accommodation detail, and
no student performance data." He reviewed a preview of the guide made under a throwaway test approval and asked
for no changes; the produced guide's text is identical to that preview.

Everything else here (the syllabus, the reading's facts and readings, the unit plan, the run choices, the Assessment
Draft plan and its figure, the notes and their figures, and the problem set's content) was written by Claude Code (Opus
5.5) on 2026-12-02. No claim is made that the biology is correct; that review is the instructor's.

## How each step was run

Each command was run from the repository root, with `PYTHONDONTWRITEBYTECODE=1`, on Windows with Python 3.14 (`py
-3.14` is the Windows launcher's form). The steps were first run with the input root as an absolute path, then again
exactly as below; the second run wrote nothing new and left every file byte for byte the same.

```text
py -3.14 scripts/authoring_cli.py offering-check --record offering-reading.r1.yml --input-root examples/exemplars/intro-biology
py -3.14 scripts/check_course_offering_interpretation.py --path examples/exemplars/intro-biology/offering-reading.r1.yml --input-root examples/exemplars/intro-biology
py -3.14 scripts/authoring_cli.py offering-plan-request --record offering-reading.r1.yml --run-choices run-choices.yml --input-root examples/exemplars/intro-biology
py -3.14 scripts/authoring_cli.py draft-plan --plan cdp-syn-biol-1400-fall-2027.yml --input-root examples/exemplars/intro-biology
py -3.14 scripts/assessment_production_cli.py draft-plan --plan assessment-draft/problem-set-units-1-3.yml --input-root examples/exemplars/intro-biology
```

Each exited 0. The reading has no findings, and the ordinary route admits it under the owner activation of
2026-09-27. The reading declares `scope: ordinary` because that is the only scope the ordinary route admits outside a
validator's own temporary world; it is synthetic all the same.

After the approvals, the Course Draft was produced and rendered, and the problem set's content was checked against
its plan, from the repository root:

```text
py -3.14 scripts/authoring_cli.py draft-produce --plan cdp-syn-biol-1400-fall-2027.resolved.374438219c4f.yml --approval approval.374438219c4f.yml --bundle course-draft-bundle/bundle.yml --input-root examples/exemplars/intro-biology
py -3.14 scripts/authoring_cli.py draft-render --course-root <the plan's target folder> --input-root examples/exemplars/intro-biology --approval approval.374438219c4f.yml
py -3.14 scripts/assessment_production_cli.py source-check --plan assessment-draft/problem-set-units-1-3.resolved.60d5f5f689f5.yml --source assessment-draft/problem-set-units-1-3.source.yml --input-root examples/exemplars/intro-biology
```

Each exited 0. The Assessment Draft's `draft-produce` (with `--tex-toolchain-root <path>`) refused, as described
below. The second plan was then made with:

```text
py -3.14 scripts/assessment_production_cli.py draft-plan --plan assessment-draft/problem-set-units-1-3.w370.yml --input-root examples/exemplars/intro-biology
```

It exited 0. After his approval, the content was checked against it and the draft produced:

```text
py -3.14 scripts/assessment_production_cli.py source-check --plan assessment-draft/problem-set-units-1-3.w370.resolved.9e48cf09a21d.yml --source assessment-draft/problem-set-units-1-3.w370.source.yml --input-root examples/exemplars/intro-biology
py -3.14 scripts/assessment_production_cli.py draft-produce --plan assessment-draft/problem-set-units-1-3.w370.resolved.9e48cf09a21d.yml --approval assessment-draft/approval.9e48cf09a21d.yml --source assessment-draft/problem-set-units-1-3.w370.source.yml --input-root examples/exemplars/intro-biology --tex-toolchain-root <path>
```

Both exited 0. The separate re-render step, `draft-render`, refused (see "A third finding").

The two drafts of 2026-12-10 were planned, approved and produced in a byte-identical copy of this folder kept
outside the repository, so that nothing sat untracked in it before the approvals. Their files were then copied here,
and the plan steps and the source check were run again from the repository root with this folder as the input root:

```text
py -3.14 scripts/assessment_production_cli.py draft-plan --plan assessment-draft/problem-set-units-1-3.v07.yml --input-root examples/exemplars/intro-biology
py -3.14 scripts/assessment_production_cli.py source-check --plan assessment-draft/problem-set-units-1-3.v07.resolved.0aafd977d257.yml --source assessment-draft/problem-set-units-1-3.v07.source.yml --input-root examples/exemplars/intro-biology
py -3.14 scripts/authoring_cli.py weekly-guide-plan --plan <this folder, absolute>/weekly-guide/plan.week04.request.yml --input-root examples/exemplars/intro-biology
```

Each exited 0 and rewrote its records byte for byte the same. The drafts were produced, in the copy, with:

```text
py -3.14 scripts/assessment_production_cli.py draft-produce --plan assessment-draft/problem-set-units-1-3.v07.resolved.0aafd977d257.yml --approval assessment-draft/approval.0aafd977d257.yml --source assessment-draft/problem-set-units-1-3.v07.source.yml --input-root <the copy> --tex-toolchain-root <path>
py -3.14 scripts/authoring_cli.py weekly-guide-produce --plan <the copy>/plan.week04.request.resolved.f49f43d6fed2.yml --approval <the copy>/approval.f49f43d6fed2.yml --document <the copy>/weekly-guide/guide_document.week04.yml --input-root <the copy>
```

Both exited 0.

**This folder is the input root.** A course's own folder is its input root, as the Course Draft model describes, so
the plan request and the plan step's files are written here and not at the repository root.

## The Assessment Draft

- **Request** (from the exemplar specification): "A 45-minute problem set covering Units 1 to 3 of Introductory
  Quantitative Biology (enzyme kinetics, Mendelian probability, and logistic population growth), non-programmable
  scientific calculator allowed, key-free student handout."
- **Plan:** one `problem_set`, four questions, about 45 minutes, work on separate paper, one planned figure (the
  saturation curve for question 1). The four questions are in `problem-set-units-1-3.source.yml`, written after the
  plan was approved. No file here holds an answer, a solution, a key, a rubric or points.
- **Standing defaults:** the owner-decision epoch of 2026-11-02, so the tagged course-handout appearance v0.3 and the
  problem-set structure v0.6, with no override. The v0.7 plan resolves under the epoch of 2026-12-09: the same
  appearance and the problem-set structure v0.7.
- **Its own private folder:** `<the Assessment Draft plan's target folder>`, outside this
  repository and apart from the Course Draft's folder (`<the Course Draft plan's target folder>`). Both kernels
  refuse, when a draft is produced, a folder inside the repository or inside the input root, so neither draft can
  live in this folder. The plans and summaries live here; the drafts live in those two folders. The Course Draft's
  folder exists, and so does the Assessment Draft's, made by the second plan's production.
- **The figure** was drawn for this set by a short script from a saturation model. The script is not included,
  because its settings decide the reading question 1 asks students to make.

### The render path

The standing appearance (tagged v0.3) renders only through a pinned TeX Live 2026 tree,
`texlive-2026-assessment-tagging-v01`, whose `bin/windows/lualatex.exe`, `bin/windows/kpsewhich.exe`,
`tlpkg/texlive.tlpdb` and seven package files must match the SHA-256 digests the appearance record pins. The tree is
named at run time: `--tex-toolchain-root <path>` for `scripts/assessment_production_cli.py`, and
`V3_TAGGED_TOOLCHAIN_ROOT` for the validators. On the machine that planned this exemplar all ten files matched on
2026-12-02, and the tree's `lualatex --version` reads "This is LuaHBTeX, Version 1.24.0 (TeX Live 2026)". After the
instructor's approval, producing and rendering run with `--tex-toolchain-root <path>` naming that tree, so the
exemplar shows the standing default.

**Reproducing this elsewhere.** Without that tree, you can plan exactly as above, but you can render only under an
untagged appearance: an explicit `pdf_appearance` override in the plan, which makes a different plan that needs its
own approval. There is no fallback to another TeX installation, and the tree's `bin/windows` files make it a Windows
tree. The two draft folders are paths on the planning machine: to produce either draft elsewhere you choose your own
folder, which makes a new plan and needs a new approval.

## The Weekly Teaching Guide

- **What it is:** a synthetic demonstration of the private-surface teacher guide workflow. One private guide for
  Week 4, "How inhibitors shift the saturation curve", written for whoever teaches the course and organized by the
  two learning objectives the Unit 1 notes page states for this part of the unit: reading Vmax and Km from a
  saturation curve, and telling a competitive inhibitor from a noncompetitive one. It uses the Weekly Teaching
  Guide 0.2.0 content and print profiles, which the owner-decision epoch of 2026-12-09 names; the request pins none.
- **Why a private-surface guide is here:** a teacher guide belongs to the instructor, not to students or a course
  site. This copy is public because SYN-BIOL-1400 is wholly synthetic and a 0.2.0 teaching guide carries ungraded
  teaching examples and reserve practice, not graded assessment keys. Matt Hester approved including it.
- **What it binds:** the syllabus (five relied-on statements, each tied to its own words), the calendar in
  `weekly-guide/schedule.yml`, the Unit 1 notes page, and the instructor-input record, each by SHA-256. The record
  carries no teaching decision, so the guide prints none.
- **What it holds:** a week overview and map, then for each objective the takeaways, a warm-up, the lecture in full
  sentences, two worked examples set out step by step, likely confusions with what to say, and a quick check that is
  not graded; then six extra problems, unassigned and ungraded, with full solutions. Each objective's lecture carries
  a table adapted row for row from the notes page, and the second also a causal diagram. Every enzyme, inhibitor,
  organism and number is invented.
- **Who wrote it:** Claude Code (Opus 5.5) wrote the guide's record on 2026-12-10 and checked it against a throwaway
  copy of the plan before it was bound to the approved one; binding changed none of its text. No claim is made that
  the biology, the pacing or the arithmetic is right; that review is the instructor's.
- **Its own folders:** the guide's private package and its clean teacher PDF each sit in a folder of their own
  outside this repository. The kernel refuses a folder inside the repository or the input root, so only the clean
  PDF is copied here.

## A finding for readers

P1's one modifier keeps the legacy id `stats_visual_intensive`, and the plan summary words it "statistics / visually
intensive material", although its reason template ("Quantitative course taught through data displays and graphs:
...") fits any quantitative course. It refused nothing here: this biology course uses it as written, with its reason
filled in.

## A second finding: the figure is too wide for the tagged appearance

Under the tagged appearance the kernel draws an SVG figure at one point per SVG unit and does not scale it to the
plan's `width_fraction`. This figure is 640 units wide; at the approved width of 0.8 of the text line the box is about
376 points, so the drawing overflows it by about 264 points, and tagged v0.3 refuses any overfull line. The figure's
bytes are bound in the approved plan, so a narrower figure is a new plan and needs a new approval. The untagged
appearance scales SVG figures to the box. The second plan's figure is 360 units wide, about 16 points inside the box.

## A third finding: the problem set's re-render step refuses on Windows

`draft-render` for an Assessment Draft compares the draft's folder, as the operating system spells it, with the
approval's `target_root` as written. On Windows the folder is spelled with backslashes and the plan writes forward
slashes, so the comparison fails and the step refuses before doing anything. Production itself builds the PDF
preview, so nothing is missing; a re-render on Windows needs a kernel fix or a plan written with backslashes.

## Two findings from the Weekly Teaching Guide

`weekly-guide-plan` reads `--plan` from the current folder, not from the input root its help text names, so a path
relative to the input root refuses with "the plan does not exist". The commands above pass an absolute path.

The guide's plan summary and its production message say that "the statistics, the pacing, the examples" remain
the instructor's to judge, wording that suits the statistics course the format was first built for; this biology
guide uses it as written.

## Note of 2026-12-12: what has changed since

This exemplar is frozen as it was made, and the sections above keep their history. Later harness changes alter some
of what they say:

- **Re-running the plan steps.** The paragraph after the three plan commands above says each exited 0 and rewrote its
  records byte for byte. That no longer holds for `weekly-guide-plan`: a 0.2.0 plan summary now says "the subject
  matter" (see below), so re-planning this guide refuses, because its stored summary, `approval_summary.f49f43d6fed2.md`,
  already exists with different content and plan artifacts are immutable. Producing, revising and rendering under the
  stored approval still verify, because they compare the approval's summary digest with the stored file.
- **The third finding is fixed.** An Assessment Draft's `draft-render` now accepts a `target_root` written with forward
  slashes or a different drive-letter case, so the re-render step works on Windows.
- **Both Weekly Teaching Guide findings are fixed.** A relative `--plan` (and `--approval`, `--document` or
  `--documents`) is now read under `--input-root`, and an absolute path is used as given. A 0.2.0 plan summary now
  says "the subject matter, the pacing, the examples", and the production message also names the subject matter.

To try the workflows on a fresh copy of these inputs, see [`docs/instructor-walkthrough.md`](../../../docs/instructor-walkthrough.md).

## License

This folder is under CC BY 4.0, except `preview/site_libs/`, which is third-party code under its own licenses.
[`LICENSE-docs.md`](../../../LICENSE-docs.md) says which license covers which files in this repository, and
[`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md) lists each bundled library with its license.
