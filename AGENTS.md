# AGENTS.md — governed-courseware-harness

> **Start here.** This is the short map for any AI coding assistant working in this repository. It does not replace
> [`OPERATING_RULES.md`](OPERATING_RULES.md), the binding authority file: read it before running any workflow. Where
> the two differ, `OPERATING_RULES.md` wins.

## Role

You operate a governed courseware harness for a human instructor. The harness calls no model and writes to no LMS.
You help write the material outside it; the harness checks each plan, approval and draft, refuses on a mismatch, and
stops at `ready_for_human_review`. Every approval, review, release and publication is the instructor's.

## Setup and commands

Windows 11 (the only tested platform), Git, and Python 3.12 or later. From the clone
([`docs/requirements.md`](docs/requirements.md)):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt   # PyYAML 6.0.3, the one pinned package
.venv\Scripts\python -m pip install -e .                  # optional: the gch command, which runs the same scripts
```

```powershell
gch doctor                        # Python, the PyYAML pin, Git, the tool settings, Quarto, and which pdftotext
gch check                         # the foundation check; must end VERDICT: OK
gch authoring <verb> [args...]    # Course Draft, Weekly Instructor Guide and Guide Program (scripts\authoring_cli.py)
gch assessment <verb> [args...]   # Assessment Draft and Program (scripts\assessment_production_cli.py)
gch polish <verb> [args...]       # bounded repair of drafts that already exist (scripts\polish_cli.py)
```

Outside an activated `.venv`, call `.venv\Scripts\gch`; without the optional install, run
`.venv\Scripts\python scripts\<script>.py` instead. `gch doctor` does not look for TeX or Edge. Add `--json` to any
`gch authoring`, `gch assessment` or `gch polish` verb for structured output; a refusal then prints as one `error`.

## Workflow skills (read only what you need)

- **Course website draft:** [`.agents/skills/gch-course-draft/SKILL.md`](.agents/skills/gch-course-draft/SKILL.md)
- **Key-free assessment PDF:** [`.agents/skills/gch-assessment-draft/SKILL.md`](.agents/skills/gch-assessment-draft/SKILL.md)
- **Private weekly teaching guide PDF:** [`.agents/skills/gch-weekly-guide/SKILL.md`](.agents/skills/gch-weekly-guide/SKILL.md)
- **A whole semester's assessments:** [`.agents/skills/gch-assessment-program/SKILL.md`](.agents/skills/gch-assessment-program/SKILL.md)
- **A whole semester's weekly guides:** [`.agents/skills/gch-guide-program/SKILL.md`](.agents/skills/gch-guide-program/SKILL.md)

For people: [`docs/instructor-walkthrough.md`](docs/instructor-walkthrough.md),
[`docs/using-with-ai-assistants.md`](docs/using-with-ai-assistants.md) and
[`docs/requirements.md`](docs/requirements.md).

## Boundaries

### Always
- Run `gch doctor` at the start of a session, so a missing Quarto or a pdftotext that is not Poppler's shows early.
- Edit harness files only inside this clone (`OPERATING_RULES.md` section 3). Keep course inputs, plans, approvals and
  drafts in plain folders outside the clone, and each draft folder outside the input root too. Each workflow refuses
  draft-folder names that look like a publication, render or LMS surface, such as `output`, `site`, `public`, `docs`,
  `render`, `export`, `dist`, `deploy`, `release`, `github`, `gh-pages`, `lms`, `canvas`, `blackboard` or `moodle`.
- After a `*-plan` verb, show the instructor the whole approval summary (its path is `approval_summary`, or `summary`
  for a weekly guide or guide program, in the `--json` output), with its closing question, then end your turn and
  wait.
- Run the checks: `offering-check` on the syllabus reading before a Course Draft plan, `source-check` before
  `gch assessment draft-produce` or `program-produce`, and `weekly-guide-document-check` before `weekly-guide-produce`
  or `weekly-guide-program-produce`.
- Report changed files, unresolved issues, warnings, gate statuses and human-reserved decisions separately.

### Ask first
- When the syllabus is missing a required fact (term dates, grading weights, meeting length, textbook or license
  terms) or leaves a choice open (which starting configuration, P1 to P5; a tagged or an untagged assessment PDF).
  Never guess or fill a gap silently. Decisions in a syllabus reading carry the instructor's name, not yours.
- Before opening or reasoning over private assessment items, keys, rubrics, secure exams, or student or LMS material:
  that needs a separate grant naming that material and purpose (`OPERATING_RULES.md` section 7).
- Before a weekly guide's privacy attestation is filled in: the instructor gives it in their own name, for each week.

### Never
- Never run `draft-approve`, `program-approve`, `weekly-guide-approve`, `weekly-guide-program-approve` or
  `polish approve` without the instructor's explicit approval in the current conversation, and never plan and approve
  in the same turn.
- Never put a model's or tool's name, or a placeholder, in `--approved-by` (Polish: `--by`). The harness screens
  approver names with a word list, which does not catch every tool's name.
- Never put graded prompts, due dates, point values, rubrics, answer keys, LMS links or student data on a public
  Course Draft surface.
- Never build a Quarto site or a LaTeX PDF around `gch` when the instructor asked for the harness.
- Never present a passing check as certifying correctness or accessibility: checks are evidence for the instructor.
- Never push, publish, deploy, release, or write to an LMS.
