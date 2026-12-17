# Instructor walkthrough: your first drafts with the harness

This page is for an instructor who has never used the harness. It takes you, one command at a time, from a fresh
copy of this repository to three finished drafts for a made-up course:

- a **Course Draft**: a local draft course website, with a preview you open in your browser;
- an **Assessment Draft**: one private problem-set PDF with no answers on it;
- a **Weekly Instructor Guide**: one week's private teaching guide, as a PDF for you.

You approve each plan yourself, in your own name. Nothing here is real: the course, its syllabus, its notes and its
problems are synthetic, and they ship in this repository. Plan on about an hour the first time.

Every command below is meant to be copied and pasted as it stands into **Windows PowerShell**, one block at a
time, in the same window. Lines that start with `#` are comments; PowerShell skips them.

If you work through an AI coding assistant instead of typing the commands, read
[`using-with-ai-assistants.md`](using-with-ai-assistants.md) first; the assistant's own map is
[`AGENTS.md`](../AGENTS.md).

## 1. What the harness is, and what it is not

The harness is a set of Python scripts and versioned records. It **drafts**. For each piece of work it:

1. reads your inputs and writes a plan, with a plain-language summary that ends in one question;
2. stops and waits for a person to answer that question;
3. after you approve, checks the written material against the plan and builds the draft;
4. records what it built.

It does not decide anything for you. A person approves every plan, and the harness refuses an approval that names a
model or a program. It publishes nothing, uploads nothing, and writes to no learning management system (LMS). It
does not write course content either: the pages, problems and guide text it checks were written outside it, by a
person or with a drafting tool. A passing check means the material meets the harness's mechanical rules. It is not
a judgment that the teaching is correct, accessible or ready to use. That review stays with you.

## 2. What you need

- Windows 11 (the only system the harness was tested on) and Git.
- Python 3.12 or later, with the Windows `py` launcher.
- [Quarto](https://quarto.org), to build the course website preview.
- Poppler's PDF tools (`pdftotext`, `pdfinfo` and `pdffonts`). MiKTeX installs them; a standalone Poppler build
  works too. The weekly guide needs Poppler's own `pdftotext`; the Xpdf one that comes with Git for Windows is
  not enough.
- XeLaTeX, for the problem-set PDF. MiKTeX installs it. Before the first run, install the packages listed under
  "TeX packages" in [`requirements.md`](requirements.md); the harness turns MiKTeX's automatic installer off.
- Microsoft Edge at its standard location, to print the weekly guide.

[`requirements.md`](requirements.md) lists the tested versions and what uses each program.

## 3. Set up

### 3.1 A copy of the repository and its own Python

Clone the repository into a short folder (the full path of the folder should be at most 112 characters), then go
into it. Every later command runs from this folder.

```powershell
git clone https://github.com/matthewahester/governed-courseware-harness.git C:\src\governed-courseware-harness
cd C:\src\governed-courseware-harness
```

Make a virtual environment inside the clone, install the one package the harness needs (PyYAML), and run the
bootstrap check. These are the same three steps as in [`requirements.md`](requirements.md).

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\validate_v3_bootstrap.py
```

The last command reads the repository's own records and should end with
`VERDICT: OK (foundation skeleton coherent)`. If it does not, stop here: something in the copy is wrong.

This walkthrough runs each script directly. If you also install the optional `gch` command
(`.venv\Scripts\python -m pip install -e .`, see [`requirements.md`](requirements.md)), then
`.venv\Scripts\gch authoring ...` does the same as `.venv\Scripts\python scripts\authoring_cli.py ...`, and
`.venv\Scripts\gch assessment ...` the same as `.venv\Scripts\python scripts\assessment_production_cli.py ...`.

### 3.2 Tell the harness where Quarto, Poppler and Edge are

The harness finds Quarto on your `PATH`. Check that this prints a version number:

```powershell
quarto --version
```

If PowerShell says it does not know `quarto`, add Quarto's folder for this window and try again:
`$env:Path = "C:\Program Files\Quarto\bin;$env:Path"`.

The harness reads two environment variables to find the PDF tools. Point them at Poppler's programs. The lines
below are for MiKTeX installed for your user account, its default; if you installed MiKTeX for all users, or a
standalone Poppler, use the folder where its `pdftotext.exe` is. Keep `pdffonts.exe` in that same folder: the
weekly guide looks for it there first.

```powershell
$env:CURRICULUM_AGENT_V3_PDFTOTEXT = "$env:LOCALAPPDATA\Programs\MiKTeX\miktex\bin\x64\pdftotext.exe"
$env:CURRICULUM_AGENT_V3_PDFINFO = "$env:LOCALAPPDATA\Programs\MiKTeX\miktex\bin\x64\pdfinfo.exe"
& $env:CURRICULUM_AGENT_V3_PDFTOTEXT -v
```

The last line should print a version line that mentions Poppler. These settings last only as long as this
PowerShell window; if you open a new window later, run this block again.

Edge is found at its standard install location. If yours is somewhere else, name the program itself (an absolute
path to `msedge.exe`, not a shortcut or link) in `CURRICULUM_AGENT_V3_EDGE`, for example
`$env:CURRICULUM_AGENT_V3_EDGE = "C:\Tools\Edge\msedge.exe"`.

### 3.3 Your name, today's date, and a working folder outside the clone

Each approval records the name of the person who gave it. Put **your own name** in the first line below; the
example name is only a placeholder. Then make a working folder outside the clone. The harness refuses to build a
draft inside the repository, so your inputs, plans, approvals and drafts all live here. (The harness also keeps a
short history of each approval's attempts inside the clone, in its `_state` folder, which Git ignores.)

```powershell
$me = "Robin Okafor"
$today = Get-Date -Format yyyy-MM-dd
$work = "$HOME\gch-walkthrough"
$in = "$work\syn-biol-1400"
$draftsDir = "$work\drafts"
$drafts = $draftsDir -replace '\\', '/'
```

- `$in` is the **input root**: the course's own folder, holding its syllabus, the plans, their summaries and your
  approvals.
- `$draftsDir` is where the drafts are built. `$drafts` is the same folder written with forward slashes, the way
  the plans write folders.

Keep folder names plain. The harness refuses a draft folder whose path has a part named like a publishing or
course-system place, such as `output`, `site`, `public`, `docs`, `render`, `export`, `dist`, `lms`, `canvas`,
`blackboard` or `moodle`.

This walkthrough changes a few lines in the copied files. The small helper below does each change: it reads a file,
replaces the text a pattern matches, and stops with an error if the pattern matched nothing. It keeps the file's
encoding (UTF-8) and its line endings.

```powershell
function Edit-Text([string]$Path, [string]$Pattern, [string]$Replacement) {
    $text = [IO.File]::ReadAllText($Path)
    $new = [regex]::Replace($text, $Pattern, $Replacement)
    if ($new -eq $text) { throw "Nothing matched '$Pattern' in $Path" }
    [IO.File]::WriteAllText($Path, $new)
}
```

## 4. The synthetic course

The course is **Introductory Quantitative Biology, SYN-BIOL-1400**, Fall 2027, at the made-up Example State
University. It is the worked exemplar in
[`examples/exemplars/intro-biology/`](../examples/exemplars/intro-biology/); its README explains every file. This
walkthrough copies only its **inputs** (the syllabus, a saved reading of it, the lecture notes, the problem set's
content, and the week 4 guide's inputs) into your working folder. You then make your own plans, approve them
yourself, and build your own drafts. The exemplar's own plans and approvals stay where they are.

```powershell
$ex = "examples\exemplars\intro-biology"
New-Item -ItemType Directory -Force "$in\assessment-draft\figures", "$in\weekly-guide", $draftsDir | Out-Null
Copy-Item "$ex\syllabus.md", "$ex\offering-reading.r1.yml", "$ex\run-choices.yml" $in
Copy-Item -Recurse "$ex\course-draft-bundle" $in
Copy-Item "$ex\assessment-draft\problem-set-units-1-3.v07.yml", "$ex\assessment-draft\problem-set-units-1-3.v07.source.yml" "$in\assessment-draft"
Copy-Item "$ex\assessment-draft\figures\enzyme-saturation-curve.w370.svg" "$in\assessment-draft\figures"
Copy-Item "$ex\weekly-guide\schedule.yml", "$ex\weekly-guide\instructor-input.yml", "$ex\weekly-guide\plan.week04.request.yml", "$ex\weekly-guide\guide_document.week04.yml" "$in\weekly-guide"
Get-ChildItem -Recurse -File $in | Measure-Object | Select-Object Count
```

The count should be 28 files. If `$in` already existed from an earlier try, see section 11 first.

## 5. Course Draft: from a syllabus to a local course website

### 5.1 Read the syllabus

The harness never reads a syllabus on its own. A person, or a drafting tool working for one, writes a **saved
reading** of it: the facts the syllabus states, each with a short quote, and the decisions only a person can make.
Look at both:

```powershell
Get-Content "$in\syllabus.md" -Encoding UTF8
Get-Content "$in\offering-reading.r1.yml" -Encoding UTF8 | Select-Object -First 40
```

### 5.2 Make the reading's decisions yours

The reading records two decisions. One chooses the **starting configuration** (here P1, a lecture course without
labs). The other says the graded work stays out of the draft. In the exemplar, both were made by the person who
made the exemplar. In your copy they should be yours, so the lines below put your name and today's date on them.

They also move the starting configuration from P1 version 0.2.0 to **P1 version 0.3.0**, the neutral successor
(see section 9). The reading names the configuration file and its SHA-256 fingerprint, so the second line computes
the new file's fingerprint.

```powershell
$reading = "$in\offering-reading.r1.yml"
$p1 = (Get-FileHash starting_configurations\course_draft_p1_lecture_without_labs.0.3.0.yml -Algorithm SHA256).Hash.ToLower()
Edit-Text $reading 'course_draft_p1_lecture_without_labs\.0\.2\.0\.yml' 'course_draft_p1_lecture_without_labs.0.3.0.yml'
Edit-Text $reading '(?<=lecture_without_labs\.0\.3\.0\.yml\n    sha256: )[0-9a-f]{64}' $p1
Edit-Text $reading '\(P1, version 0\.2\.0\)' '(P1, version 0.3.0)'
Edit-Text $reading 'words: X2 uses P1.*' 'words: Use P1, lecture without labs, version 0.3.0, with the stats_visual_intensive reason.'
Edit-Text $reading 'words: Graded work in either syllabus.*' 'words: Graded work stays out of the draft.'
Edit-Text $reading 'decided_by: .*' "decided_by: $me"
Edit-Text $reading 'decided_on: .*' "decided_on: '$today'"
Edit-Text $reading '(?s)notes: SYNTHETIC exemplar reading.*' "notes: A copy of the synthetic exemplar reading, made for the instructor walkthrough; its two decisions are the instructor's.`n"
```

The comment lines at the top of the file still describe the original exemplar; the harness does not read them.

The **run choices** file names the plan and the folder the draft will be built in. Point that folder into your
drafts folder:

```powershell
Edit-Text "$in\run-choices.yml" '(?m)^target_root: .*$' "target_root: $drafts/course-draft"
```

### 5.3 Check the reading and make the plan

First check the reading. This writes nothing:

```powershell
.venv\Scripts\python scripts\authoring_cli.py offering-check --record offering-reading.r1.yml --input-root $in
```

It should say `OFFERING RECORD OK` and that the ordinary Course Draft route admits it.

Next, derive the plan request from the reading and your run choices. This writes
`cdp-syn-biol-1400-fall-2027.yml` into the course folder:

```powershell
.venv\Scripts\python scripts\authoring_cli.py offering-plan-request --record offering-reading.r1.yml --run-choices run-choices.yml --input-root $in
```

Now resolve the plan. This writes the resolved plan, its plain-language summary, and an unfilled approval template,
all beside the request. `--json` makes the command report the files' names so the next steps can use them:

```powershell
$cd = .venv\Scripts\python scripts\authoring_cli.py draft-plan --plan cdp-syn-biol-1400-fall-2027.yml --input-root $in --json | Out-String | ConvertFrom-Json
$cd | Format-List
$cdPlan = Split-Path $cd.resolved_plan -Leaf
$cdApproval = "approval." + $cd.plan_digest.Substring(0, 12) + ".yml"
```

### 5.4 Read the summary and answer its one question

```powershell
Get-Content $cd.approval_summary -Encoding UTF8
```

Read it all. It says how the site will look, how the course is organized, how much each unit should hold, where the
draft will be built, and what one approval covers and does not. It ends with one question:
"Approve this Course draft plan and create the local draft and preview?"

If you want something changed, do not approve: change the inputs, and make a new plan (section 11 explains how to
start over). If you approve, record your answer. `--response approved` is the decision; `--verbatim` keeps your own
words beside it. The harness only writes down the decision you made.

```powershell
.venv\Scripts\python scripts\authoring_cli.py draft-approve --plan $cdPlan --input-root $in --approved-by $me --response approved --verbatim "Yes, approve it."
```

### 5.5 Produce the draft and its preview

The lecture notes in `course-draft-bundle` were written for the exemplar's plan. Their manifest, `bundle.yml`,
names the plan it was written for, so point it at your approved plan:

```powershell
$bundle = "$in\course-draft-bundle\bundle.yml"
Edit-Text $bundle 'plan_ref: .*' "plan_ref: $cdPlan"
Edit-Text $bundle 'plan_digest: [0-9a-f]{64}' "plan_digest: $($cd.plan_digest)"
```

Now produce the draft. The harness checks every page against the plan, builds the site, and renders a local preview
with Quarto. This takes a minute or two.

```powershell
.venv\Scripts\python scripts\authoring_cli.py draft-produce --plan $cdPlan --approval $cdApproval --bundle course-draft-bundle/bundle.yml --input-root $in
```

It should print `COURSE DRAFT CREATED` and the place of the preview. Open it in your browser:

```powershell
Invoke-Item "$draftsDir\course-draft\_site\index.html"
```

### 5.6 Rebuild the preview

If you change nothing but want the preview built again (for example after updating Quarto), this re-checks your
approval and renders again. It never publishes anything.

```powershell
.venv\Scripts\python scripts\authoring_cli.py draft-render --course-root "$draftsDir\course-draft" --input-root $in --approval $cdApproval
```

## 6. Assessment Draft: one key-free problem set, untagged

The standing default appearance for assessment PDFs is **tagged** (it builds an accessible, tagged PDF). It needs a
particular TeX Live 2026 tree, named with `--tex-toolchain-root`, that most computers do not have. Without it, the
harness refuses rather than quietly using another appearance. This walkthrough uses the **untagged** course-handout
appearance instead, `course_handout_standard_v2`, which builds with an ordinary XeLaTeX. Choosing it is a visible
part of the plan, so you see it in the summary and approve it with the rest.

Point the plan at your drafts folder and add the appearance:

```powershell
$adRequest = "$in\assessment-draft\problem-set-units-1-3.v07.yml"
Edit-Text $adRequest '(?m)^target_root: .*$' "target_root: $drafts/problem-set"
[IO.File]::AppendAllText($adRequest, "pdf_appearance:`n  profile: template_profile:assessment_pdf_style_course_handout_standard_v2`n  version: 0.2.0`n")
```

Make the plan and read its summary. Item 9 of the summary, "Appearance on paper", describes the untagged handout.

```powershell
$ad = .venv\Scripts\python scripts\assessment_production_cli.py draft-plan --plan assessment-draft/problem-set-units-1-3.v07.yml --input-root $in --json | Out-String | ConvertFrom-Json
$ad | Format-List
$adPlan = "assessment-draft/" + (Split-Path $ad.resolved_plan -Leaf)
$adApproval = "assessment-draft/approval." + $ad.plan_digest.Substring(0, 12) + ".yml"
Get-Content $ad.approval_summary -Encoding UTF8
```

It ends with "Approve this Assessment draft plan and create the private PDF preview?" If you approve:

```powershell
.venv\Scripts\python scripts\assessment_production_cli.py draft-approve --plan $adPlan --input-root $in --approved-by $me --response approved --verbatim "Yes, approve it."
```

The problem set's content (`problem-set-units-1-3.v07.source.yml`: four questions, no answers) was written for the
exemplar's tagged plan. Three changes fit it to yours. It names its plan, so point it at your approved plan. It also
carries a document language and a figure description (alternative text), which only a tagged PDF can hold; the
untagged appearance refuses them rather than silently dropping them, so remove both.

```powershell
$adSource = "$in\assessment-draft\problem-set-units-1-3.v07.source.yml"
Edit-Text $adSource 'plan_ref: .*' ("plan_ref: " + (Split-Path $ad.resolved_plan -Leaf))
Edit-Text $adSource 'plan_digest: [0-9a-f]{64}' "plan_digest: $($ad.plan_digest)"
Edit-Text $adSource '(?m)^  document_language: .*\n' ''
Edit-Text $adSource '(?m)^        alt_text: .*\n(?:          .*\n)*' ''
```

Check the content against the plan. This writes nothing; it reports each question's wording measures:

```powershell
.venv\Scripts\python scripts\assessment_production_cli.py source-check --plan $adPlan --source assessment-draft/problem-set-units-1-3.v07.source.yml --input-root $in
```

It should begin `SOURCE VALID`. Now build the PDF and open it:

```powershell
.venv\Scripts\python scripts\assessment_production_cli.py draft-produce --plan $adPlan --approval $adApproval --source assessment-draft/problem-set-units-1-3.v07.source.yml --input-root $in
Invoke-Item "$draftsDir\problem-set\assessment.pdf"
```

To build the PDF again later under the same approval:

```powershell
.venv\Scripts\python scripts\assessment_production_cli.py draft-render --draft-root "$draftsDir\problem-set" --approval $adApproval --input-root $in
```

## 7. Weekly Instructor Guide: one week's teaching guide

A weekly guide is private: it is for whoever teaches the course, not for students. New guide plans use the
**teaching format's second edition**, with the calm page layout. One guide serves every section of the
course, so it is organized by the week's learning objectives and never prints a meeting day, a clock time, a
meeting length or a section label. Building it needs Edge (to print) and Poppler (to check where each word landed
on the page).

The guide's inputs are a calendar (`schedule.yml`), the instructor-input record, the plan request and the guide's
written text (`guide_document.week04.yml`). The instructor-input record carries a privacy statement: that it holds no
student-identifying information, no accommodation detail and no student performance data. It is true of this
synthetic record; give it in your own name. The plan request binds that record by its fingerprint, so update the
fingerprint, then point the guide's two folders into your drafts folder:

```powershell
$wgInput = "$in\weekly-guide\instructor-input.yml"
$wgRequest = "$in\weekly-guide\plan.week04.request.yml"
Edit-Text $wgInput 'attested_by: .*' "attested_by: $me"
Edit-Text $wgInput 'attested_on: .*' "attested_on: '$today'"
$inputHash = (Get-FileHash $wgInput -Algorithm SHA256).Hash.ToLower()
Edit-Text $wgRequest '(?<=instructor-input\.yml\n    sha256: )[0-9a-f]{64}' $inputHash
Edit-Text $wgRequest '(?m)^target_root: .*$' "target_root: $drafts/guide-week04"
Edit-Text $wgRequest '(?m)^  clean_pdf_path: .*$' "  clean_pdf_path: $drafts/teacher-pdfs/weekly-guide-week04.pdf"
```

Make the plan and read its summary. A relative `--plan` is read inside the input root.

```powershell
$wg = .venv\Scripts\python scripts\authoring_cli.py weekly-guide-plan --plan weekly-guide/plan.week04.request.yml --input-root $in --json | Out-String | ConvertFrom-Json
$wg | Format-List
$wgPlan = Split-Path $wg.resolved -Leaf
$wgApproval = "approval." + $wg.digest.Substring(0, 12) + ".yml"
Get-Content $wg.summary -Encoding UTF8
```

It ends with "Approve this Weekly Instructor Guide plan and create the private guide package and clean teacher
PDF?" If you approve:

```powershell
.venv\Scripts\python scripts\authoring_cli.py weekly-guide-approve --plan $wgPlan --input-root $in --approved-by $me --response approved --verbatim "Yes, approve it."
```

The guide's text names the plan it was written for. Point it at yours, then check it. The check runs every rule
production runs, lists every problem it finds, and writes nothing:

```powershell
$guideText = "$in\weekly-guide\guide_document.week04.yml"
Edit-Text $guideText 'plan_ref: .*' "plan_ref: $wgPlan"
Edit-Text $guideText 'plan_digest: [0-9a-f]{64}' "plan_digest: $($wg.digest)"
.venv\Scripts\python scripts\authoring_cli.py weekly-guide-document-check --plan $wgPlan --document weekly-guide/guide_document.week04.yml --input-root $in
```

It should say `GUIDE DOCUMENT CHECKS CLEAN`. Below that it lists any text over its word budget; those are warnings and
stop nothing. Now produce the guide. The harness composes it, prints it with Edge, checks the printed pages, and
delivers a clean teacher PDF:

```powershell
.venv\Scripts\python scripts\authoring_cli.py weekly-guide-produce --plan $wgPlan --approval $wgApproval --document weekly-guide/guide_document.week04.yml --input-root $in
Invoke-Item "$draftsDir\teacher-pdfs\weekly-guide-week04.pdf"
```

To print it again later under the same approval, use `weekly-guide-render` with the same `--plan`, `--approval`
and `--input-root`. To replace the guide's text under the same plan, use `weekly-guide-revise` with a revised
`--document`.

## 8. Polish: approving a change in your own words

Polish is the harness's tool for inspecting and repairing material that already exists. It is not part of this
walkthrough, but one rule matters as soon as you use it: when Polish shows you a change and asks "Apply these
changes?", your answer is recorded as you gave it. `approve` requires both your name and your words:

```text
.venv\Scripts\python scripts\polish_cli.py approve --state <the run's state folder> --by "<your name>" --response "<your answer, word for word>"
```

Without `--response` the command refuses. A blank answer is refused too, and a decline is recorded and authorizes
nothing. See [`polish-model.md`](polish-model.md).

## 9. The frozen exemplar

One of the five worked exemplars in [`examples/exemplars/`](../examples/exemplars/), Introductory Quantitative
Biology (`intro-biology`), was made before version 1.0. It stays on the presentation records it was made with: the
Course Draft standing epoch of 2026-09-10, the offering presentation 0.7.0, and the P1 starting configuration 0.2.0.
Its plans and approvals still verify against those records, and it will not be changed.

The other four, Introductory Data Science (`intro-data-science`), Quantitative Environmental Modeling
(`environmental-modeling`), Introductory Physics I: Mechanics (`intro-mechanics`) and General Chemistry I
(`general-chemistry`), were made on the v1.0 records. The mechanics exemplar replaced an earlier one, made before
version 1.0, on 2026-12-14.

New runs use the neutral v1.0 records. A new Course Draft plan that makes no site choice of its own inherits the
standing epoch of 2026-12-12 and the neutral site presentation it selects. A plan built from a starting
configuration takes that configuration's presentation: the P1 to P5 configurations 0.3.0, and the reference
variants, name the neutral presentations. That is why
section 5.2 moves your copy to P1 0.3.0: your site says "Governed Courseware live course-site family" and tells
students that "Your section's meeting days and times are in its syllabus and in your course's learning management
system." A plan that still names an earlier configuration keeps that configuration's earlier wording.

## 10. Where everything landed, and what to look at

| Where | What it is |
|---|---|
| `$in` (the course folder) | Your copies of the inputs, each plan request, each resolved plan (`*.resolved.<12 characters>.yml`), its summary (`approval_summary.*.md`), its unfilled template, and your approvals (`approval.*.yml`). The assessment plan's files are in `$in\assessment-draft`. |
| `$draftsDir\course-draft` | The Course Draft: the site's source pages, and `_site\index.html`, the preview. `_state\course_draft\run_report.md` says what was built and what is still yours to review. |
| `$draftsDir\problem-set` | The Assessment Draft: `assessment.pdf`, the key-free problem set, and its records in `_state`. |
| `$draftsDir\guide-week04` | The guide's private package: the composed guide (HTML, Markdown and a review PDF) and its records in `_state`. |
| `$draftsDir\teacher-pdfs\weekly-guide-week04.pdf` | The clean teacher PDF of the week 4 guide. |
| `_state\` in the clone | The harness's history of each approval's attempts, one small file per approval. Git ignores it. |

What to look at: the preview's three unit pages and their figures; the problem set's two pages; the guide's week
overview, each objective's lecture and worked examples, and the extra problems with their solutions. Read them as a
reviewer. The harness checked their structure, not their biology.

The `_state` folders are the harness's records of each run. Leave them as they are: later steps (rebuilding a
preview, revising) re-check them, and a changed record makes those steps refuse.

**Keep using the clone that made a draft.** Its `_state` folder holds the history of every attempt, so resuming an
unfinished guide program or revising a finished guide must run from that same clone. Another clone has no record of
the draft and refuses. Keep the clone, and its `_state` folder, until you have finished correcting what it made.

## 11. Starting over

Plans, summaries and approvals cannot be overwritten. If you change an input after making a plan from it, making
the plan again refuses with "already exists with different content". To try again from the beginning, delete the
whole working folder (this deletes everything you made in this walkthrough, and nothing in the clone), then go back
to section 3.3:

```text
Remove-Item -Recurse -Force "$HOME\gch-walkthrough"
```

This leaves the attempt histories in the clone's `_state` folder, and you can leave them there. If you go through
the walkthrough again with the same inputs, the same name and the same date, your plans come out identical, and each
production step rebuilds its draft under the earlier history. If anything differs, the plans differ too, and each
starts a new history.

## 12. If it refuses

A refusal starts with `REFUSED:` and the command exits with code 2. It means the harness stopped before doing the
step, and it says why. Nothing half-done is left behind. Refusals a newcomer is likely to meet:

- **A draft folder with a reserved name.** "names a publication, render-output, LMS, or private-production surface
  segment": a part of the draft folder's path is named like `output`, `site`, `public`, `docs`, `render`,
  `export`, `dist`, `lms`, `canvas`, `blackboard` or `moodle`. Choose plain folder names and make a new plan.
- **A draft folder inside the clone or the course folder.** The harness builds drafts only outside the repository
  and outside the input root.
- **Plans cannot be overwritten.** "already exists with different content": see section 11.
- **An extra line in a Course Draft plan.** A plan's top-level fields are a closed list; a field the harness does
  not know (a hand-added `note:`, for example) is refused by name. Fields whose names start with `_` are ignored.
- **Words a public page may not print.** "the site's public pages may not print some of this plan's words": the
  constraints, an outcome, a topic or another field that the site prints names graded-work details, such as due dates,
  points, rubrics or answer keys. `draft-plan` refuses before it writes anything, and names the page, the field and
  the words. Say only that graded work stays off the site, then make the plan again.
- **Quarto, Poppler or Edge not found.** "system Quarto executable is unavailable on PATH": see section 3.2. A
  `CURRICULUM_AGENT_V3_PDFTOTEXT`, `CURRICULUM_AGENT_V3_PDFINFO` or `CURRICULUM_AGENT_V3_EDGE` that names no such
  program is refused by name; the harness never falls back to another copy. A second-edition guide refuses, before
  it starts, when the `pdftotext` it finds is not Poppler's.
- **The tagged toolchain is missing.** An Assessment Draft plan that keeps the standing tagged appearance refuses at
  `draft-produce` without `--tex-toolchain-root`. Either name that folder, or plan the untagged appearance as in
  section 6, which is a different plan and needs its own approval.
- **A missing TeX package.** The untagged appearance asks `kpsewhich` for each package it uses and refuses if one is
  missing. Install it with MiKTeX's console, then run the same command again.
- **Fields only a tagged PDF can hold.** "exist only under a semantic-renderer PDF appearance": an untagged plan's
  content carries `document_language` or `alt_text`. Remove them, as in section 6.
- **Dollar signs in a problem.** A `$` directly before a number is currency (`$40`, `$.50`, `$10 to $20` all pass),
  and the page prints a dollar sign. Any other `$` is read as inline TeX, such as `$x$`, and refused. Write
  mathematics in the content's math form instead.
- **A figure too wide for a tagged appearance.** The tagged appearances draw an SVG figure at its natural size, one
  point per SVG unit, and do not scale it to the plan's `width_fraction`. A figure wider than its box makes the
  render refuse with "horizontal overflow", naming the figure, its width and the room available. Draw it narrower:
  a new figure is a new plan and needs a new approval. The untagged appearance scales figures to the box.
- **Straight quotes in a problem are not a quotation.** For the problem-set wording measures (problem-set structure
  v0.7), a quotation is text between two backquotes and two apostrophes, ` ``like this'' `. Its words are left out of
  a part's 35-word budget, and nothing inside it counts as a task. Text in ordinary straight double quotes is not a
  quotation: its words count, and a task verb inside it counts as a task.
- **A day or a time in a weekly guide.** A second-edition guide is one guide for every section, so no day of the
  week (Monday to Sunday), meeting-pattern code (MWF, TTh), or clock time (9:05, 10 am) may appear anywhere in it,
  extra problems included. In the guide's teaching prose (the lecture, the warm-up, the claims), the words minute
  and hour may not appear at all. In a problem's own data, and in the shared example and figures, minutes and hours
  may appear as units ("a 20-minute commute", "hours of sleep"). The refusal reads "SECTION-SPECIFIC WORDING".
- **An extra problem that repeats another example's numbers.** "NUMBER REUSE": an extra problem may not share
  three or more distinctive numbers with one worked example, the shared example, or the bound notes page. Whole
  numbers up to ten and figures with one significant digit (such as 40 or 0.5) do not count. Give the extra
  problem data of its own.
- **Your name appears in the guide's text.** "names a person (...) the plan does not explicitly carry": the guide's
  approver's full name, and each word of it three letters or longer, may not appear in the guide. If a word of your
  name is an ordinary word the guide uses, the check refuses it. Reword that sentence in the guide's text and check
  again.
- **A guide document written for another plan.** The guide's text names its plan; after a new plan, update
  `plan_ref` and `plan_digest` as in section 7.
- **An approval answer other than `approved`.** Anything else records nothing, by design; nothing is approved by
  default.

When a refusal is unclear, run the same command with `--json` added: it prints the refusal as one `error` field.

## 13. Where to read more

- [`requirements.md`](requirements.md): what the harness needs, and the tested versions.
- The model documents: [`course-draft-model.md`](course-draft-model.md),
  [`assessment-draft-model.md`](assessment-draft-model.md),
  [`weekly-instructor-guide-model.md`](weekly-instructor-guide-model.md) and
  [`production-profiles.md`](production-profiles.md) (the standing defaults and what each epoch selected).
- The exemplar READMEs in [`examples/exemplars/`](../examples/exemplars/), which record how each exemplar was made.
- [`../OPERATING_RULES.md`](../OPERATING_RULES.md): the rules any assistant operating the harness follows.
- [`using-with-ai-assistants.md`](using-with-ai-assistants.md) and [`../AGENTS.md`](../AGENTS.md): working through an
  AI coding assistant.
