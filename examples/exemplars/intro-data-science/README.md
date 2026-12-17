# Introductory Data Science (SYN-DATA-2100): a synthetic exemplar

**Everything in this folder is synthetic.** Example State University, its Department of Mathematics and Data
Science, Dr. K. Example, the course SYN-DATA-2100 and its Spring 2027 term are made up. No real course, student, data
set or copyrighted text is used. The one real person named is Matt Hester, who made the decisions and gave the
approvals quoted below.

This folder takes one lab-led data science course through two of the harness's ordinary routes:

- a **Course Draft** (the public course site, built around three ungraded computer labs), from a syllabus, through
  a saved reading of it, to a plan, an approval, and a produced and rendered draft; and
- one **Assessment Draft** (a private, key-free problem-set PDF over Units 1 to 3), to a plan, an approval, its
  written content and its produced PDF, which is in this folder.

It is the lab-led companion to the lecture-only exemplars: its starting configuration is P4, lab-led, version 0.3.0,
so the course site has a Labs section and no Notes section.

**Where it stands (2026-12-12).** Matt Hester approved both plans on 2026-12-12. Both drafts were produced outside
this repository, in the folders the plans name, and their outputs were copied here byte for byte. The Course Draft's
rendered preview is in [`preview/`](preview/); open [`preview/index.html`](preview/index.html) in a browser. The
problem set's key-free PDF preview (two pages) is
[`assessment-draft/problem-set-units-1-3.pdf`](assessment-draft/problem-set-units-1-3.pdf). The drafts' private run
records stay outside this repository. A produced draft is evidence for the instructor's review, not an acceptance of
it.

## The files

| File | What it is | Written by |
|---|---|---|
| `syllabus.md` | The syllabus the reading binds, by its SHA-256, with its grading table (count and weight columns, decimal weights) and abbreviated term dates | Claude Code, labelled synthetic |
| `offering-reading.r1.yml` | The saved reading of the syllabus (course offering interpretation record, grammar 0.2.0) | Claude Code as a model reading, labelled synthetic; its two decisions are Matt Hester's |
| `run-choices.yml` | The plan id, the folder the Course Draft will be built into, and the three labs with their titles, setup and data files | Claude Code |
| `cdp-syn-data-2100-spring-2027.yml`, `.provenance.yml` | The plan request derived from the reading, and its private provenance | `offering-plan-request` |
| `cdp-syn-data-2100-spring-2027.resolved.e242e4d855a7.yml` | The resolved Course Draft plan | `draft-plan` |
| `approval_summary.e242e4d855a7.md` | The Course Draft plan's plain-language summary, ending in its one question | `draft-plan` |
| `approval_template.e242e4d855a7.yml` | The unfilled approval template (refused as an approval until a person's decision fills it) | `draft-plan` |
| `approval.e242e4d855a7.yml` | The Course Draft approval, with Matt Hester's words | `draft-approve` |
| `course-draft-bundle/bundle.yml` | The Course Draft bundle manifest: each lab page, figure and data file bound by its SHA-256 | Claude Code |
| `course-draft-bundle/content/labs/unit-0N.qmd` | The three lab pages | Claude Code (an AI model), labelled synthetic on each page |
| `course-draft-bundle/content/figures/unit-0N/*.svg` | The six figures of the labs, two per lab | Claude Code, by a deterministic script kept outside this repository |
| `course-draft-bundle/content/downloads/unit-0N/*.csv` | The three synthetic data sets, one per lab | Claude Code, by the same script, from fixed random seeds |
| `preview/` | The rendered Course Draft preview (Quarto's `_site/`), a byte copy of the produced draft's output; start at `preview/index.html`. Its `site_libs/` holds third-party libraries under their own licenses ([`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md)) | `draft-produce` (Quarto 1.8.26, code execution off), outside this repository |
| `assessment-draft/problem-set-units-1-3.yml` | The Assessment Draft plan request | Claude Code, labelled synthetic |
| `assessment-draft/problem-set-units-1-3.resolved.5efff0c8c974.yml` | The resolved Assessment Draft plan | `draft-plan` |
| `assessment-draft/approval_summary.5efff0c8c974.md` | Its plain-language summary, ending in its one question | `draft-plan` |
| `assessment-draft/approval_template.5efff0c8c974.yml` | Its unfilled approval template | `draft-plan` |
| `assessment-draft/approval.5efff0c8c974.yml` | The Assessment Draft approval, with Matt Hester's words | `draft-approve` |
| `assessment-draft/problem-set-units-1-3.source.yml` | The problem set's structured, key-free content | Claude Code, labelled synthetic |
| `assessment-draft/problem-set-units-1-3.pdf` | The key-free problem-set PDF (two pages, tagged), a byte copy of the produced draft | the Assessment Draft's `draft-produce` and `draft-revise`, outside this repository |

## The decisions, and whose they are

The reading records two decisions, each `decided_by: Matt Hester`, `decided_on: 2026-12-12`, `status:
passed_by_human`, in the words he confirmed on 2026-12-12:

- **The starting configuration** (`D-config`): P4, lab-led, version 0.3.0, with no modifiers. His words:
  "SYN-DATA-2100 uses P4, lab-led, version 0.3.0, with no modifiers."
- **Graded work** (`D-graded`): the syllabus's graded work (six problem sets, ten reading quizzes, a midterm exam and
  a final project, all managed in the LMS) is not produced by the Course Draft. His words: "Graded work in either
  syllabus stays out of the draft."

He approved both plans on 2026-12-12 in one reply that also covered the Quantitative Environmental Modeling
exemplar's two plans: "Yes, I approve all four plans as summarized (e242e4d855a7, 7a010b406401, 5efff0c8c974, and
e6a390d711c7), including the Lab 3 t-interval adjustment and widened bootstrap histogram axis." Each approval record
quotes those words in full. The Lab 3 adjustment he names is the change from the z interval first planned for Lab 3
to a t interval for a mean, the usual choice when the standard deviation is estimated from the sample; the widened
axis is the bootstrap histogram's, which now shows all 2,000 resampled means.

Everything else here (the syllabus, the reading's facts and readings, the unit plan, the run choices, the lab pages,
their figures and data, the Assessment Draft plan request and the problem set's content) was written by Claude Code
(Opus 5.5) on 2026-12-12. No claim is made that the statistics is correct; that review is the instructor's.

## How each step was run

Each command was run from the repository root, with `PYTHONDONTWRITEBYTECODE=1`, on Windows with Python 3.14 (`py
-3.14` is the Windows launcher's form). The plans were made, approved and produced in a byte-identical copy of this
folder kept outside the repository, so that nothing sat untracked in it before the approvals. The files were then
copied here, and the plan steps and checks below were run again with this folder as the input root:

```text
py -3.14 scripts/authoring_cli.py offering-check --record offering-reading.r1.yml --input-root examples/exemplars/intro-data-science
py -3.14 scripts/check_course_offering_interpretation.py --path examples/exemplars/intro-data-science/offering-reading.r1.yml --input-root examples/exemplars/intro-data-science
py -3.14 scripts/authoring_cli.py offering-plan-request --record offering-reading.r1.yml --run-choices run-choices.yml --input-root examples/exemplars/intro-data-science
py -3.14 scripts/authoring_cli.py draft-plan --plan cdp-syn-data-2100-spring-2027.yml --input-root examples/exemplars/intro-data-science
py -3.14 scripts/check_course_draft_bundle.py --path examples/exemplars/intro-data-science/course-draft-bundle/bundle.yml
py -3.14 scripts/assessment_production_cli.py draft-plan --plan assessment-draft/problem-set-units-1-3.yml --input-root examples/exemplars/intro-data-science
py -3.14 scripts/assessment_production_cli.py source-check --plan assessment-draft/problem-set-units-1-3.resolved.5efff0c8c974.yml --source assessment-draft/problem-set-units-1-3.source.yml --input-root examples/exemplars/intro-data-science
```

Each exited 0 and left every file here byte for byte the same. The plan steps were also replayed in an empty folder
holding only the authored inputs, and they wrote the same plan requests, resolved plans, summaries and templates,
byte for byte. The drafts were produced, in the copy, with:

```text
py -3.14 scripts/authoring_cli.py draft-produce --plan cdp-syn-data-2100-spring-2027.resolved.e242e4d855a7.yml --approval approval.e242e4d855a7.yml --bundle course-draft-bundle/bundle.yml --input-root <the copy>
py -3.14 scripts/assessment_production_cli.py draft-produce --plan assessment-draft/problem-set-units-1-3.resolved.5efff0c8c974.yml --approval assessment-draft/approval.5efff0c8c974.yml --source assessment-draft/problem-set-units-1-3.source.yml --input-root <the copy> --tex-toolchain-root <path>
py -3.14 scripts/assessment_production_cli.py draft-revise --plan assessment-draft/problem-set-units-1-3.resolved.5efff0c8c974.yml --approval assessment-draft/approval.5efff0c8c974.yml --source assessment-draft/problem-set-units-1-3.source.yml --input-root <the copy> --tex-toolchain-root <path>
py -3.14 scripts/check_assessment_draft_package.py --path <the Assessment Draft plan's target folder>
```

Each exited 0; the package check reported `draft tree: OK` after production and again after the revision. The
revision is described in "A finding for readers" below.

**This folder is the input root.** A course's own folder is its input root, as the Course Draft model describes, so
the plan request and the plan step's files are written here and not at the repository root. The Assessment Draft
plan binds `syllabus.md` relative to this folder, so its commands use this folder as the input root too and name the
plan as `assessment-draft/...`.

## The Course Draft

- **Configuration:** P4, lab-led, 0.3.0, so the plan takes the lab-led offering site layout
  (`site_layout_course_family_instructional_labs_offering_v2`, 0.3.0) and resolves under the Course Draft standing
  epoch of 2026-12-12. Quarto renders with code execution off: each lab shows its R commands, and students run them
  in their own session.
- **The three labs**, one per unit, each ungraded and sized for about one class meeting:
  - Lab 1, "Summarizing bike-share trip durations": a spreadsheet lab on the shape, center and spread of a skewed
    variable and on comparing two groups with box plots, with `bike_trips.csv`;
  - Lab 2, "Fitting a line to apartment rents": an R lab on the least-squares line and its residuals, with
    `apartment_rents.csv`;
  - Lab 3, "Resampling a cafe spending sample": an R lab comparing a 95 percent bootstrap percentile interval with
    a 95 percent t interval for a mean, with `cafe_spending.csv`.
- **Each lab** states its purpose, its setup, the file to download, a worked demonstration, eight numbered steps with
  two checkpoints, what the results mean, and where to go next. It carries no graded work, no points and no answer
  key. The site shows the term and its dates in words and no meeting times.

## The Assessment Draft

- **Plan:** one `problem_set`, four questions, about 45 minutes, a calculator allowed, work on separate paper, no
  figure. The standing defaults of the owner-decision epoch of 2026-12-09 apply with no override: the problem-set
  structure v0.7 and the tagged course-handout appearance v0.3.
- **The four questions** cover Units 1 to 3: the mean and the median of nine cafe purchases (from $4 to $28, with a
  $15 purchase); a salary line with an intercept of $42,500 and a slope of $1,800, its residual and the risk of
  extrapolation; a 95 percent confidence interval for a proportion (92 of 400 riders would buy a $15 pass); and what
  the confidence level means. Question 3 carries a six-row formula table: the sample proportion, its standard error,
  the interval `phat pm z^* SE`, and the critical values `z^*` = 1.645, 1.960 and 2.576. No file here holds an
  answer, a solution, a key, a rubric or points.
- **The render path** is the pinned TeX Live 2026 tree `texlive-2026-assessment-tagging-v01`, named at run time with
  `--tex-toolchain-root <path>`. The produced PDF is tagged. Without that tree you can plan as above but can render
  only under an untagged appearance, which is a different plan and needs its own approval.
- **Its own private folder,** outside this repository and apart from the Course Draft's folder. Both kernels refuse
  a folder inside the repository or the input root, so neither draft can live in this folder; only the outputs are
  copied here.

## A finding for readers: a straight double quote prints as a closing quote

Under the tagged appearance the kernel passes a straight double quote (`"`) from the structured content into the
TeX source unchanged, and LuaLaTeX prints it as a closing curly quote. The first production of this problem set
therefore opened question 4's quoted sentence with a closing quote. The content now uses curly quotes (“ and ”),
which print correctly, and the draft was revised under the same plan with `draft-revise`; the plan did not change,
so the original approval covers the revision. The kernel itself is unchanged. Content for the tagged appearance
should use curly quotes, or the kernel should convert straight quotes.

## License

This folder is under CC BY 4.0, except `preview/site_libs/`, which is third-party code under its own licenses.
[`LICENSE-docs.md`](../../../LICENSE-docs.md) says which license covers which files in this repository, and
[`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md) lists each bundled library with its license.
