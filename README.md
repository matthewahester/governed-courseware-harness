<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-o1-dark.png">
  <img src="docs/assets/banner-o1-light.png" alt="Governed Courseware Harness (GCH 1.0). Deterministic human-in-the-loop governance for AI-assisted STEM courseware. One plain-English approval before production; zero autonomous publishing. Illustrated with an open coursebook held by a golden human-approval gate bar down its binding.">
</picture>

# governed-courseware-harness

**`governed-courseware-harness` (`GCH 1.0`, release `1.0.0`, command `gch`)** is a deterministic, human-in-the-loop Python harness for building AI-assisted course materials without giving up syllabus fidelity, public/private boundaries, or instructor control.

I built this as a personal project for my own university teaching because ad-hoc AI prompting kept drifting from my syllabus, mixing grading details into student-facing notes, and leaving no clean trail of what changed. I am sharing it openly in case other instructors, or developers building course-authoring tools, find it helpful too. The harness calls no language model itself and never publishes or writes to an LMS: every workflow stops for one plain-English approval from a named instructor and ends at a local folder marked `ready_for_human_review`.

- **See live example courses:** [Intro to Statistics](https://matthewhester.com/intro-stats/) (live Spring 2027), [Introductory Physics I: Mechanics](https://matthewhester.com/intro-physics/), and [General Chemistry I](https://matthewhester.com/general-chemistry/) (details below).
- **New here?** Start with the [instructor walkthrough](docs/instructor-walkthrough.md): copy-and-paste PowerShell steps from a fresh clone to a local course website, a key-free problem-set PDF, and a weekly teaching guide for a synthetic course.
- **Working through an AI coding assistant?** Open your assistant in the clone's root folder: [`AGENTS.md`](AGENTS.md) maps the rules and workflows, and [`docs/using-with-ai-assistants.md`](docs/using-with-ai-assistants.md) covers the settings and habits that keep every approval yours.

## Workflow at a glance

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg">
  <img src="docs/assets/workflow-light.svg" alt="Direct instructor workflow for governed-courseware-harness (GCH 1.0): start from your existing course syllabus, review one plain-English plan summary and give a single approval, let external AI drafting and deterministic harness checks run fenced in between, inspect checked local drafts stopping at ready_for_human_review, and manually publish websites via Git, student PDFs to the LMS, and teaching guides at the podium.">
</picture>

The picture follows one draft. A course website, an assessment PDF, and a weekly guide each have their own plan, summary, and approval; one program approval can cover a whole term's assessments or its weekly guides. "Checked" means the draft met GCH's rules. Whether it is accurate and right for your course is your judgment.

## Architecture at a glance

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img src="docs/assets/architecture-light.svg" alt="Architecture of governed-courseware-harness (GCH 1.0): drafting happens outside the harness through an instructor with an AI coding assistant onboarded via AGENTS.md and five workflow skills, a local or campus model server, or an optional future departmental interface. External tools reach the harness only through explicit versioned seams (the gch CLI and direct scripts, the read-only Courseware Context Gateway, and the Studio Authoring Bridge) with zero intent routing. Inside GCH 1.0, deterministic Python separates Authoring and Assessment Production lanes under four shared guards and stops for one recorded human approval. Every output halts at ready_for_human_review; the instructor alone approves, reviews, and publishes manually, and no software lane writes to a live site or LMS.">
</picture>

Drafting happens outside GCH 1.0, at the top of the diagram. This repository is the deterministic control plane in the middle: the contracts, validators, and kernels that check each plan and approval and stage local drafts. Every output halts at `ready_for_human_review`; below that ceiling, approval, review, release, and LMS publication stay with the instructor. [`docs/architecture.md`](docs/architecture.md) explains the design, and [`system-map/`](system-map/) maps its parts, versions, and files.

## What it does, and what stays human-reserved

Three active workflows:

- **Course Draft:** starts from a saved reading of your syllabus and a chosen starting configuration (P1 to P5), derives a plan, and after your approval checks a complete set of written pages against it and stages a local Quarto course website and preview ([model](docs/course-draft-model.md)).
- **Assessment Draft and Assessment Program:** builds one private, key-free assessment PDF, or a whole term's set of assessments with complete calendar accounting ([Draft](docs/assessment-draft-model.md), [Program](docs/assessment-program-model.md)).
- **Weekly Instructor Guide and Instructor Guide Program:** builds one private weekly teaching guide and its clean teacher PDF, or a whole term's set of them ([guide](docs/weekly-instructor-guide-model.md), [program](docs/instructor-guide-program-model.md)).

A fourth workflow, Technical Review, sits in the tree as an inactive proposed candidate ([model](docs/technical-review-model.md)).

Each run resolves its plan against versioned contracts and profiles, stops for one recorded approval, refuses on any hash or input drift, and writes a provenance receipt. The harness calls no model: all content is written outside it, by hand or through whatever AI assistant or local server you choose. Individual contracts and profiles keep their own internal format revisions apart from release `1.0.0` ([`docs/naming.md`](docs/naming.md#release-version-and-internal-format-revisions) explains why; [`docs/production-profiles.md`](docs/production-profiles.md) lists them).

**Pedagogical defaults and instructor sovereignty.** GCH treats pedagogy patterns as advisory background and mechanical production defaults, never as an override of an instructor's chosen classroom format or teaching style. No control in `1.0.0` cites research or claims a learning effect; [`docs/production-profiles.md`](docs/production-profiles.md) (section 10) records the exact evidence scope and boundaries.

**Validation scope.** Automated validators exercise every workflow on synthetic fixtures under `examples/`, and GCH 1.0 has been tested on **Windows 11 only**. Course Draft, Assessment Draft, and Assessment Program have also been run on real courses; the run register in [`migration/operational-migration-status.yml`](migration/operational-migration-status.yml) logs each run and its approval, and listing a run is not a review of what it produced. Weekly Instructor Guide and Instructor Guide Program records declare `validation_scope: synthetic_fixture_only`, and listing runs in the register does not widen that scope.

**Human-reserved (never automated):**

- publishing, deploying, or sending anything to an LMS;
- approving a plan (GCH records and checks an approval given by a named person, and refuses model, tool, or placeholder approver names);
- choosing a course's starting configuration, making copyright or license calls, granting access to private assessment material, and signing off subject accuracy or accessibility conformance (passing checks are evidence for a human decision, never a certification).

## Quick start

**Requirements** (details and tested versions in [`docs/requirements.md`](docs/requirements.md)):

- **Platform and Python:** Windows 11 (only platform tested), Git, and Python 3.12+ (tested on 3.12.5 and 3.14.3) with `PyYAML==6.0.3` ([`requirements.txt`](requirements.txt)). Clone into a path of at most 112 characters, or enable Git long paths.
- **External renderers:** Quarto (for course websites), a TeX distribution (for assessment PDFs), Poppler `pdftotext` / `pdfinfo` / `pdffonts` (required for calm-layout weekly guides and recommended for assessments; Xpdf lacks `-bbox` word positions), and Microsoft Edge (for printing weekly teaching guides).
- **Tagged vs. untagged assessment PDFs:** The standing default tagged appearance requires the SHA-256-pinned TeX Live 2026 Windows tree named in [`docs/requirements.md`](docs/requirements.md) with no silent untagged fallback. Anyone can still plan and render an Assessment Draft on a standard XeLaTeX install by choosing the documented untagged override in [`docs/production-profiles.md`](docs/production-profiles.md).
- **Standing defaults:** New plans inherit the neutral Course Draft presentation ([2026-12-12 epoch](decisions/authoring/course_draft_default_epoch.2026-12-12.yml)), the current problem-set structure ([2026-12-09 epoch](decisions/assessment_production/assessment_draft_default_epoch.2026-12-09.yml)), and the second-edition calm weekly guide layout ([2026-12-09 epoch](decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml)).

**Install and check** from a fresh clone in PowerShell:

```powershell
git clone https://github.com/matthewahester/governed-courseware-harness.git C:\src\governed-courseware-harness
cd C:\src\governed-courseware-harness
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pip install -e .    # optional: installs the `gch` command
.venv\Scripts\gch doctor                    # checks Python, PyYAML, Git, Quarto, and pdftotext
.venv\Scripts\gch check                     # runs scripts\validate_v3_bootstrap.py -> VERDICT: OK
```

Without the optional editable install, run `.venv\Scripts\python scripts\validate_v3_bootstrap.py` directly (and `scripts\authoring_cli.py`, `scripts\assessment_production_cli.py`, `scripts\polish_cli.py` in place of `gch authoring`, `gch assessment`, `gch polish`). The full validation suite (`.venv\Scripts\python scripts\run_validators.py`) takes about an hour on the tested desktop.

**Try the walkthrough:** [`docs/instructor-walkthrough.md`](docs/instructor-walkthrough.md) walks you step by step through copying a synthetic course (`SYN-BIOL-1400`) into a folder outside the clone and producing a Course Draft site preview, an untagged Assessment Draft PDF, and a calm-layout Weekly Instructor Guide. Keep course inputs, plans, approvals, and drafts outside the clone; untracked files left inside the clone fail `gch check` (the harness keeps approval attempt history inside `_state/`, which Git ignores).

## Example courses

Three full-semester public course sites built with GCH are hosted on [`matthewhester.com/courses.html`](https://matthewhester.com/courses.html) so you can click directly through real finished outputs:

| Course | Type & scope | Live hosted site |
|---|---|---|
| **Intro to Statistics** (`MATH 21003`) | Live Spring 2027 open-source undergraduate statistics course, initially built under GCH governance and iteratively refined from classroom teaching (graded work stays in the LMS) | [matthewhester.com/intro-stats/](https://matthewhester.com/intro-stats/) |
| **Introductory Physics I: Mechanics** (`SYN-PHYS-1410`) | Full 15-week synthetic STEM reference course built with GCH 1.0: 15 weekly units, 5 ungraded CSV practice labs, 67 SVG figures, and 11 datasets at zero textbook cost | [matthewhester.com/intro-physics/](https://matthewhester.com/intro-physics/) |
| **General Chemistry I** (`SYN-CHEM-1402`) | Full 15-week synthetic lecture reference course built with GCH 1.0: 15 weekly units, 75 SVG figures, and 58 live-verified OpenStax *Chemistry 2e* section links (`CC BY-NC-SA 4.0`) | [matthewhester.com/general-chemistry/](https://matthewhester.com/general-chemistry/) |

### Sample assessments, weekly guides, and raw packets (`examples/exemplars/`)

Because the hosted websites above only show public student-facing HTML, five compact synthetic packets are committed directly under [`examples/exemplars/`](examples/exemplars/) so you can inspect rendered key-free student assessments, calm-layout weekly teacher PDFs, SHA-256-bound YAML plans, and recorded approvals right inside this repository (and [`intro-biology`](examples/exemplars/intro-biology/) powers the [instructor walkthrough](docs/instructor-walkthrough.md)):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/exemplar-snippets-dark.png">
  <img src="docs/assets/exemplar-snippets-light.png" alt="Three unedited pages rendered directly from the committed in-repo exemplar PDFs: Introductory Physics I Midterm 1 page 1 showing the mechanics formula table and question 1, General Chemistry I Cumulative Midterm page 3 showing an embedded vector calorimetry cooling-curve figure and four-part problem, and Introductory Physics I Week 6 Instructor Guide page 7 showing a calm-layout causal diagram with a questioned misconception link above a worked board example.">
</picture>

| Synthetic packet (`examples/exemplars/`) | Course site sample | Key-free assessment PDF | Weekly teaching guide PDF |
|---|---|---|---|
| [Introductory Physics I: Mechanics](examples/exemplars/intro-mechanics/) (`SYN-PHYS-1410`) | P5 (4 units + 2 CSV labs) | [Midterm 1 PDF](examples/exemplars/intro-mechanics/assessment-draft/midterm-1.v07.pdf) (tagged, formula table) | [Week 6 Guide PDF](examples/exemplars/intro-mechanics/weekly-guide/weekly-guide-week06.pdf) (causal diagram) |
| [General Chemistry I](examples/exemplars/general-chemistry/) (`SYN-CHEM-1402`) | P1 (5 units) | [Cumulative Midterm PDF](examples/exemplars/general-chemistry/assessment-draft/cumulative-midterm.v07.pdf) (tagged, calorimetry plot) | [Week 12 Guide PDF](examples/exemplars/general-chemistry/weekly-guide/weekly-guide-week12.pdf) (calm layout) |
| [Introductory Quantitative Biology](examples/exemplars/intro-biology/) (`SYN-BIOL-1400`, walkthrough) | 3 units (compat anchor) | [Problem Set PDF](examples/exemplars/intro-biology/assessment-draft/problem-set-units-1-3.v07.pdf) (tagged, v0.7) | [Week 4 Guide PDF](examples/exemplars/intro-biology/weekly-guide/weekly-guide-week04.pdf) (calm layout) |
| [Introductory Data Science](examples/exemplars/intro-data-science/) (`SYN-DATA-2100`) | P4 lab-led (3 labs + data) | [Problem Set PDF](examples/exemplars/intro-data-science/assessment-draft/problem-set-units-1-3.pdf) (tagged, formula table) | Not included |
| [Quantitative Environmental Modeling](examples/exemplars/environmental-modeling/) (`SYN-ENVS-2200`) | P1 reference (3 units, undated) | Not included | [Week 10 Guide PDF](examples/exemplars/environmental-modeling/weekly-guide/weekly-guide-week10.pdf) (calm layout) |

## Repository map

| Path | What it holds |
|---|---|
| [`examples/exemplars/`](examples/exemplars/) | Five compact in-repo synthetic packets holding raw plans, approvals, sources, rendered previews, and sample PDFs |
| [`docs/`](docs/) | Workflow models, [requirements](docs/requirements.md), [production profiles](docs/production-profiles.md), [AI assistant guide](docs/using-with-ai-assistants.md), and [instructor walkthrough](docs/instructor-walkthrough.md) |
| [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`GEMINI.md`](GEMINI.md), [`.agents/skills/`](.agents/skills/) | Onboarding map for AI coding assistants, thin tool pointers, and five progressive-disclosure workflow skills |
| [`scripts/`](scripts/) | The four user commands and the kernels, checks, and validators behind them ([`scripts/README.md`](scripts/README.md)) |
| `contracts/`, `checks/`, `controls/`, `control_profiles/` | Versioned record contracts, registered checks, controls, and control profiles |
| `template_profiles/`, `starting_configurations/` | Versioned content, print, and site presentation profiles, plus starting configurations P1 to P5 |
| `decisions/` | Owner decision records: standing-default epochs, activations, and selectors |
| `registries/`, `runbooks/` | Repository registries (portfolio, accessibility sources, expected skips) and workflow runbooks |
| [`examples/`](examples/) | Besides the exemplars, 52 folders of regression fixtures read by the validators ([`examples/README.md`](examples/README.md)) |
| [`handbook/`](handbook/), [`system-map/`](system-map/) | Operator handbook and GCH 1.0 architecture map (both explanatory, never operating authority) |
| `pyproject.toml`, `gch/` | Optional packaging metadata and the `gch` command dispatcher |
| `migration/` | Tracked-file provenance ([`provenance.v3.yml`](migration/provenance.v3.yml)), operational run register, and migration audits |
| [`CHANGELOG.md`](CHANGELOG.md) | Release notes |

## Integration seams for external and departmental interfaces

GCH calls no model and has no graphical interface of its own. External drafting tools reach it through three versioned, one-way seams:

- the explicit CLI verbs (`gch authoring`, `gch assessment`, or `scripts/authoring_cli.py` and `scripts/assessment_production_cli.py`);
- the read-only Courseware Context Gateway, active since 2026-09-11 ([model](docs/courseware-gateway-model.md));
- the Studio Authoring Bridge ([model](docs/studio-authoring-bridge-model.md), [contract](contracts/integration/studio_authoring_bridge.yml)), covering all five single-draft and whole-term workflows.

Clients depend on a pinned export of the harness; GCH never imports or depends on any client. The owner decision of 2026-12-07 ([record](decisions/integration/studio_authoring_bridge_activation.2026-12-07.yml)) activates revision 0.16.0 of the bridge contract narrowly for one kind of client: a standalone local web application (Governed Courseware Studio, developed separately and not part of this release) run by a single owner on their own machine across three model routes (local CLI subscription, personal HTTPS API key, or a loopback/SSH-tunneled local model server). Any hosted, multi-user, or departmental web interface requires its own owner activation decision under the contract lifecycle.

## License, security, and citation

- **License:** Code under MIT (`LICENSE`); documentation and synthetic examples under CC BY 4.0 (third-party libraries bundled in `examples/exemplars/*/preview/site_libs/` carry their own licenses; see [`LICENSE-docs.md`](LICENSE-docs.md) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)). Four attributed calibration page snapshots in `examples/published_page_snapshots/` are under CC BY-SA 3.0.
- **Security:** Report vulnerabilities privately through GitHub's private vulnerability reporting on this repository (`SECURITY.md`).
- **Citation:** [`CITATION.cff`](CITATION.cff) (or click **Cite this repository** on GitHub).
- **DOI:** None yet; the Zenodo DOI for `1.0.0` will be added here once minted.
