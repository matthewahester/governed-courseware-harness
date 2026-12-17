<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img src="docs/assets/banner-light.svg" alt="Governed Courseware Harness. Resolves each plan against versioned contracts and profiles. Stops for one recorded approval, and records what it produced.">
</picture>

# governed-courseware-harness

governed-courseware-harness (GCH 1.0, release 1.0.0, command `gch`) is a set of Python scripts and versioned records that turns a course plan, once a named instructor has approved it, into a local draft course website, a private key-free assessment PDF or a private weekly instructor guide; it is for instructors, and for the developers of drafting tools that reach it through its versioned seams.

**New here?** Start with the [instructor walkthrough](docs/instructor-walkthrough.md). It takes you from a fresh clone to a local course website, a problem-set PDF and a weekly teaching guide for a synthetic course, one copy-and-paste command at a time, with every approval yours.

**Working through an AI coding assistant?** Open it in the clone's root folder: [`AGENTS.md`](AGENTS.md) is its map to the rules and the workflows, and [`docs/using-with-ai-assistants.md`](docs/using-with-ai-assistants.md) covers the settings and habits that keep each approval yours.

## Workflow at a glance

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg">
  <img src="docs/assets/workflow-light.svg" alt="Direct instructor workflow for governed-courseware-harness: start from an existing course syllabus, review one plain-English plan summary and give a single approval, let external AI drafting and deterministic harness checks run fenced in between, receive checked local drafts stopping at ready_for_human_review, and manually release websites via Git, student PDFs to the LMS, and teaching guides at the podium.">
</picture>

The picture follows one draft. A course website, an assessment PDF and a weekly guide each have their own plan, summary and approval; one program approval can cover a whole term's assessments, or its weekly guides. "Checked" means the draft met the harness's rules. Whether it is correct, and right for your course, is your judgment.

## Architecture at a glance

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img src="docs/assets/architecture-light.svg" alt="Architecture: drafting happens outside governed-courseware-harness, by an instructor with a coding assistant, a local model server, or a future departmental interface. It reaches the harness only through versioned command-line verbs and the gateway and bridge seams. Every output stops at ready_for_human_review; the instructor alone approves each plan, reviews, releases and publishes, and no software writes to an LMS.">
</picture>

Drafting happens outside the harness, at the top of the diagram. This repository is the harness in the middle: the contracts, validators and kernels that check each plan and approval and stage the draft and its preview. Nothing it makes goes past `ready_for_human_review`; below that line, every approval, review, release and publication is the instructor's. [`docs/architecture.md`](docs/architecture.md) explains the design, and [`system-map/`](system-map/) maps its parts, versions and files.

## What it does, and what stays human-reserved

- **Course Draft** starts from a saved reading of a syllabus and a chosen starting configuration, derives a plan, and after that plan's approval checks a complete set of written pages against it and stages a local draft course website with a local preview ([model](docs/course-draft-model.md)).
- **Assessment Draft** and **Assessment Program** build one private, key-free assessment PDF, or a whole course's set of them with complete accounting ([Draft](docs/assessment-draft-model.md), [Program](docs/assessment-program-model.md)).
- **Weekly Instructor Guide** and **Instructor Guide Program** build one private weekly instructor guide and its teacher PDF, or a term's set of them ([guide](docs/weekly-instructor-guide-model.md), [program](docs/instructor-guide-program-model.md)).
- Each run resolves its plan against versioned contracts and profiles, stops for one recorded approval, refuses when an input does not match the approved plan, and records what it produced. Nothing it makes goes past `ready_for_human_review`. The harness calls no model: the content it checks is written outside it, by a person or through an outside drafting tool. The contracts and profiles keep their own internal format revisions, apart from the release number: [`docs/naming.md`](docs/naming.md#release-version-and-internal-format-revisions) says why, and [`docs/production-profiles.md`](docs/production-profiles.md) lists them.
- A fourth workflow, Technical Review, is in the tree as a proposed candidate. Nothing selects it, and it is not one of the workflows above ([model](docs/technical-review-model.md)).
- **Pedagogical defaults and instructor sovereignty.** The harness treats pedagogy patterns as advisory background and mechanical production defaults, never as an override of an instructor's chosen classroom format or teaching style. No control in 1.0.0 cites research or claims a learning effect for what the harness produces; [`docs/production-profiles.md`](docs/production-profiles.md) (section 10) records the exact evidence scope and boundaries of 1.0.0.

**Validation scope.** The validators exercise each workflow on synthetic fixtures under `examples/`, and the harness was tested on Windows 11 only. Course Draft, Assessment Draft and Assessment Program have also been run on real courses: the run register in [`migration/operational-migration-status.yml`](migration/operational-migration-status.yml) lists each such run with the approval it ran under, and listing a run is not a review of what it produced. The Weekly Instructor Guide and Instructor Guide Program records declare `validation_scope: synthetic_fixture_only`; the register lists runs for them too, and those runs do not change that declared scope.

Human-reserved; the software never does these:

- publishing, deploying, or sending anything to an LMS;
- approving a plan: Course Draft, Assessment Draft and Program, and the two instructor-guide workflows each take one approval of their plan, given by a named person. The harness records and checks that approval but never makes it, and it refuses an approval whose approver is a model or a program;
- choosing a course's starting configuration, every license and source-rights call, granting access to private assessment content, and signing off correctness and accessibility. A passing check is evidence for a person's decision, not a certification.

## Quick start

**Requirements.** Windows 11 (the only platform tested), Git, and Python 3.12 or later (tested on 3.12.5 and 3.14.3) with PyYAML 6.0.3, pinned in [`requirements.txt`](requirements.txt). Clone into a folder whose full path is at most 112 characters long, or turn on Git's long paths for the clone. Rendering needs outside programs (Quarto, a TeX distribution, Xpdf or Poppler, Microsoft Edge); [`docs/requirements.md`](docs/requirements.md) lists what uses each one and the tested versions. Anyone can plan an Assessment Draft, and its PDF renders with a standard XeLaTeX install when the plan chooses an untagged appearance, a visible override listed in [`docs/production-profiles.md`](docs/production-profiles.md). Rendering the standing default, the tagged appearance, needs the SHA-256-pinned TeX Live 2026 Windows tree named in [`docs/requirements.md`](docs/requirements.md); there is no untagged fallback. Since the owner epoch of 2026-12-12, a new Course Draft plan that makes no site choice of its own takes the neutral standing site presentation ([epoch](decisions/authoring/course_draft_default_epoch.2026-12-12.yml)), and the current starting configurations P1 to P5 name its neutral siblings. Since the owner epochs of 2026-12-09, a new Assessment Draft plan pairs a problem set with the current problem-set structure ([epoch](decisions/assessment_production/assessment_draft_default_epoch.2026-12-09.yml)), and a new weekly instructor guide plan takes the teaching format's second edition, with the calm layout ([epoch](decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml)). [`docs/production-profiles.md`](docs/production-profiles.md) gives the exact version of each. Producing a guide in that edition needs Poppler's `pdftotext`: the layout's render checks read each word's position on the page, which Xpdf's `pdftotext` does not give, and the render refuses without it.

**Install** from a fresh clone, in a virtual environment inside the clone (`py` is the Windows Python launcher; any Python 3.12 or later works; these are the steps in [`docs/requirements.md`](docs/requirements.md)):

```
git clone https://github.com/matthewahester/governed-courseware-harness.git C:\src\governed-courseware-harness
cd C:\src\governed-courseware-harness
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Optionally, `.venv\Scripts\python -m pip install -e .` also installs one command, `gch`, which runs the same scripts: `gch authoring ...` runs `scripts\authoring_cli.py ...`, and `gch doctor` reports what the harness finds on the machine ([`docs/requirements.md`](docs/requirements.md)).

**A synthetic walkthrough.** [`docs/instructor-walkthrough.md`](docs/instructor-walkthrough.md) continues from here in PowerShell. It copies the inputs of a made-up course (Introductory Quantitative Biology, SYN-BIOL-1400) into a folder outside the clone, then takes you through a Course Draft and its local preview, an untagged Assessment Draft, and a Weekly Instructor Guide in the teaching format's second edition. It stops wherever a person decides: each plan's summary ends in one question, and recording your answer (`draft-approve`, `weekly-guide-approve`) is your step. Its drafts, plans and approvals go only into that folder (the harness keeps each approval's attempt history in the clone's `_state` folder, which Git ignores); a file the repository neither tracks nor ignores, left inside the clone, would fail the check below.

Five worked, synthetic exemplars are in [`examples/exemplars/`](examples/exemplars/), listed in the repository map below. Each holds the plan for each of its drafts with Matt Hester's approval, the authored sources, and the rendered preview of its draft course site. [Introductory Quantitative Biology](examples/exemplars/intro-biology/) was made before 1.0.0 and stays on the presentation records it was made with, under the Course Draft standing epoch of 2026-09-10; it also holds the key-free PDFs of its problem set, in an earlier and the current problem-set structure, and the clean teacher PDF of a synthetic Week 4 Weekly Teaching Guide, a demonstration of the private-surface teacher guide workflow. The other four were made under the neutral epoch of 2026-12-12, which new runs inherit. [Introductory Data Science](examples/exemplars/intro-data-science/), made on 2026-12-12, is a lab-led course with a tagged problem set; [Quantitative Environmental Modeling](examples/exemplars/environmental-modeling/), made the same day, is a course reference site with a Week 10 Weekly Teaching Guide; [Introductory Physics I: Mechanics](examples/exemplars/intro-mechanics/), made on 2026-12-14, is a lecture course with two companion labs, a tagged, key-free midterm and a Week 6 Weekly Teaching Guide; and [General Chemistry I](examples/exemplars/general-chemistry/), made the same day, is a lecture course without labs, with a tagged, key-free cumulative midterm and a Week 12 Weekly Teaching Guide.

**Check that it works.** From the clone:

```
.venv\Scripts\python scripts\validate_v3_bootstrap.py
```

It reads the repository's own records, checks that they are coherent, and ends with `VERDICT: OK (foundation skeleton coherent)`. The full validation suite, `.venv\Scripts\python scripts\run_validators.py`, takes over an hour on the tested desktop.

## Repository map

| Path | What it holds |
|---|---|
| [`examples/exemplars/`](examples/exemplars/) | Five worked, synthetic courses, each with its plans, approvals, authored sources and rendered draft site; start here to see what the harness produces (table below) |
| [`docs/`](docs/) | The model of each workflow, the [requirements](docs/requirements.md), the [production profiles](docs/production-profiles.md) and the [instructor walkthrough](docs/instructor-walkthrough.md) |
| [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`GEMINI.md`](GEMINI.md), [`.agents/skills/`](.agents/skills/) | The map for AI coding assistants, the two files that point to it, and one skill for each of the five workflow paths |
| [`scripts/`](scripts/) | The four user commands, and the kernels, checks and validators behind them; [`scripts/README.md`](scripts/README.md) says which is which |
| `contracts/`, `checks/`, `controls/`, `control_profiles/` | The versioned contracts each record must meet, the registered checks, and the controls and control profiles a plan resolves against |
| `template_profiles/`, `starting_configurations/` | The versioned content, print and site presentation profiles, and the Course Draft starting configurations P1 to P5 |
| `decisions/` | The owner decision records: standing-default epochs, activations and selectors |
| `registries/`, `runbooks/` | The repository's registers (course portfolio, accessibility sources, expected skips) and the runbooks of each workflow |
| [`examples/`](examples/) | Besides the exemplars, 52 folders of regression fixtures read by the validators; [`examples/README.md`](examples/README.md) points the way |
| [`handbook/`](handbook/), [`system-map/`](system-map/) | An operator handbook and the GCH 1.0 architecture map, both explanatory and never operating authority |
| `pyproject.toml`, `gch/` | The packaging metadata, and the optional `gch` command, which forwards to the four commands and the bootstrap check |
| `migration/` | The provenance of every tracked file ([`provenance.v3.yml`](migration/provenance.v3.yml)), the run register and the audits of the move from the earlier version |
| [`CHANGELOG.md`](CHANGELOG.md) | What each release contains |

The five exemplars:

| Exemplar | Discipline and syllabus format | Drafts it holds |
|---|---|---|
| [Introductory Physics I: Mechanics](examples/exemplars/intro-mechanics/) (SYN-PHYS-1410) | Physics; an informal Markdown syllabus | Course Draft (P5): four units of lecture notes and two companion labs with their data sets; Assessment Draft: a tagged, key-free midterm with a formula table; a Week 6 Weekly Teaching Guide with a causal diagram |
| [Introductory Quantitative Biology](examples/exemplars/intro-biology/) (SYN-BIOL-1400) | Biology; a Markdown syllabus | Course Draft: three units of lecture notes; Assessment Draft: a key-free problem set, in an earlier and the current problem-set structure; a Week 4 Weekly Teaching Guide |
| [Introductory Data Science](examples/exemplars/intro-data-science/) (SYN-DATA-2100) | Statistics and data science; a syllabus with a three-column grading table and abbreviated dates | Course Draft (P4, lab-led): three computer labs with their data sets; Assessment Draft: a tagged, key-free problem set with a formula table |
| [Quantitative Environmental Modeling](examples/exemplars/environmental-modeling/) (SYN-ENVS-2200) | Environmental science; a prose syllabus | Course Draft (P1 reference): three units of lecture notes on a course reference site; a Week 10 Weekly Teaching Guide with a causal diagram |
| [General Chemistry I](examples/exemplars/general-chemistry/) (SYN-CHEM-1402) | Chemistry; a departmental Markdown syllabus | Course Draft (P1): five units of lecture notes; Assessment Draft: a tagged, key-free cumulative midterm with a formula table and a calorimetry graph; a Week 12 Weekly Teaching Guide with a causal diagram |

**Hosted course sites.** Three full-semester course sites built with GCH are hosted outside this repository. [Intro to Statistics](https://matthewhester.com/intro-stats/) is an open-source statistics course for Spring 2027, built with GCH and refined by the instructor from classroom teaching. [Introductory Physics I: Mechanics](https://matthewhester.com/intro-physics/) and [General Chemistry I](https://matthewhester.com/general-chemistry/) are synthetic 15-week reference courses built with GCH 1.0, the full terms of the physics and chemistry exemplars above.

## Integration seams for external and departmental interfaces

The harness calls no model and has no graphical interface of its own. A drafting tool reaches it in three ways, each versioned and gated in this repository:

- the explicit command-line verbs of `scripts/authoring_cli.py` and `scripts/assessment_production_cli.py`, which the quick start above uses;
- the read-only Courseware Context Gateway, active since 2026-09-11 ([model](docs/courseware-gateway-model.md)), which tells a client whether this repository can serve a course project, what a recognized course draft holds, and the exact bytes and provenance of one page a person chose;
- the Studio Authoring Bridge ([model](docs/studio-authoring-bridge-model.md), [contract](contracts/integration/studio_authoring_bridge.yml)), through which a drafting client runs five workflows: Course Draft, Assessment Draft, Assessment Program, Weekly Instructor Guide and Instructor Guide Program.

A client depends on a pinned release of the harness, and the harness never imports or depends on a client. An installed client runs a sealed, pinned export of a harness commit, not a checkout of this repository.

The bridge's activation is narrow. The owner decision of 2026-12-07 ([record](decisions/integration/studio_authoring_bridge_activation.2026-12-07.yml)) activates revision 0.16.0 of the bridge's contract for one kind of client: the Governed Courseware Studio, a standalone local web application that each installation's owner runs on their own computer and uses alone, on three model routes. Route A is the owner's own local official command-line subscription, Claude Code or Codex CLI; route B is the owner's own key for a cloud HTTPS API; and route C is the owner's own model server at a loopback address, on the owner's computer or reached through the owner's own SSH tunnel to a department or campus server. The Studio is developed separately and is not part of this release. A hosted or multi-user web service, the public web site, and any other client, a departmental interface included, are outside that activation: such a client needs its own owner decision under the contract's lifecycle before the bridge serves it. The record pins that revision's bytes, so a revised contract needs its own owner decision too.

## License, security and citation

- License: the code under MIT (`LICENSE`); the documentation and the synthetic examples under CC BY 4.0 (the third-party libraries bundled in the exemplars' rendered previews, `examples/exemplars/*/preview/site_libs/`, are under their own licenses: see [`LICENSE-docs.md`](LICENSE-docs.md) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)).
- The pinned copies of published course pages in `examples/published_page_snapshots/` are under CC BY-SA 3.0; two of those pages are adapted in part from OpenIntro textbooks ([`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)). [`LICENSE-docs.md`](LICENSE-docs.md) gives the paths each license covers.
- Security: report a vulnerability privately, through GitHub's private vulnerability reporting on this repository (`SECURITY.md`).
- Citation: `CITATION.cff`.
- DOI: none yet. The Zenodo DOI for 1.0.0 is added here once it is minted.
