# What the harness needs

The harness runs from its checkout: clone the repository, install one Python package, and run the
scripts in `scripts/`. Installing the checkout itself is optional: `pip install -e .` (below) adds one
command, `gch`, which runs those same scripts and nothing else.

It was tested on Windows 11 only. It was not tested on macOS or Linux. The browser lookups try
Windows install locations first, and the pinned TeX Live tree below holds Windows programs.

## Python

- Python 3.12 or later; tested on 3.12.5 and 3.14.3.
- `requirements.txt` at the repository root lists the one third-party package the scripts import,
  PyYAML, pinned at 6.0.3. Every other import is the standard library or the harness's own modules.

```
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\validate_v3_bootstrap.py
```

These are the three setup steps of [`instructor-walkthrough.md`](instructor-walkthrough.md), which then runs the
scripts as `.venv\Scripts\python scripts\<script>.py`.

### The optional `gch` command

`pyproject.toml` at the repository root is the packaging metadata. An editable install from the clone puts one
command, `gch`, in the virtual environment:

```
.venv\Scripts\python -m pip install -e .
.venv\Scripts\gch --help
```

`gch` forwards: `gch authoring ...`, `gch assessment ...`, `gch polish ...` and `gch technical-review ...` run
`scripts\authoring_cli.py`, `scripts\assessment_production_cli.py`, `scripts\polish_cli.py` and
`scripts\technical_review_cli.py` with the same arguments and return their exit codes; `gch check` runs the
bootstrap check; `gch doctor` reports the Python, the PyYAML pin, the checkout, Git, and which of the environment
settings below are set and whether each names a path that exists. It also reports whether Quarto is on `PATH`, with
the version it prints, and which `pdftotext` the rule below finds and whether its `-v` output says Poppler or Xpdf;
neither of these two lines is ever a problem, and an Xpdf `pdftotext` is noted because the calm-layout weekly guide
needs Poppler's. It does not look for a TeX distribution or Edge. It writes nothing. The scripts stay the commands:
every rule, refusal and approval is in them, and running them directly works exactly as before. Only the `gch`
package is installed (`scripts/` is not a package), so `gch` runs only from the checkout it was installed from; a
non-editable install refuses with exit 2. The install writes the package's metadata folder,
`governed_courseware_harness.egg-info`, and possibly a `build` folder into the clone; Git ignores both. pip
downloads setuptools (77 or later) to build the editable install, as it downloads PyYAML for the step above.
`pyproject.toml` pins the same PyYAML version as `requirements.txt` and carries the version in `CITATION.cff`;
`scripts/check_gch_cli.py` checks both.

From a fresh clone in a new virtual environment, both versions passed the bootstrap and a focused
subset of the validators (`scripts\run_validators.py --only foundation operational_migration_status
semantic_coverage skip_inventory control_model`), and every script compiles under 3.12. The full
validation suite is run for a release under Python 3.14 only; it is not verified under 3.12.

## Git, and long paths on Windows

Git is needed to clone the repository, and several validators run `git` themselves. Tested with Git
for Windows 2.51.0.

The deepest tracked path is 146 characters long. Without `core.longpaths`, Git for Windows cannot
check out a file whose full path is longer than 259 characters, so the folder you clone into can be
at most 112 characters long (112 + 1 + 146 = 259). Clone into a short folder, such as
`C:\src\governed-courseware-harness`, or turn on Git's long paths for the clone:

```
git clone -c core.longpaths=true <repository URL> <folder>
```

The short folder is the safer choice: the other programs the harness runs were not tested on long paths.

## Outside programs

The harness installs nothing and downloads nothing. A kernel or validator looks for each program on
`PATH`, or at its standard install location, when it needs it. A kernel refuses when a program it
requires is missing. A validator fails or reports a declared skip, with four exceptions that neither
fail nor count as skips: without a tree named in `V3_TAGGED_TOOLCHAIN_ROOT`, the tagged end-to-end
cases print `NOT RUN` lines; without `pdffonts`, Assessment Draft cases AD07 and AD08 fall back to
checking the TeX source (AD07 also without `pdfinfo`); without pdfLaTeX or `pdftotext`, the PDF
pagination check's self-test leaves out its live render and prints no line about it; and with a
`pdftotext` that is not Poppler's, Studio Authoring Bridge cases SAB106 and SAB107 check that the
calm-layout guide production is refused by name with nothing delivered, and print that it was not exercised
(their `SAB106-CALM` and `SAB107-PROGRAM` lines), as SAB104 does for its tagged half without a tree
named in `V3_TAGGED_TOOLCHAIN_ROOT`. The versions
are those of the tested machine, read with each
program's own version flag.

| Program | What uses it | When it is missing | Tested version |
|---|---|---|---|
| Quarto | Course Draft and the other authoring kernels render the local draft site with it (`scripts/_authoring_runtime.py`); so do the authoring, course-draft and course-production validators. | The render refuses ("system Quarto executable is unavailable on PATH"), and the validator cases that render fail. No skip is declared. | 1.8.26 |
| XeLaTeX (MiKTeX or TeX Live) | Assessment Draft and Assessment Program build their PDFs with it in the appearances that are not tagged; the `assessment_draft` and `assessment_program` validators. | The build refuses, and both validators exit with a failure that says the toolchain is unavailable. | MiKTeX 26.5 (MiKTeX-XeTeX 4.18) |
| pdfLaTeX | The private review render of an assessment, the instructor guide's review PDF, and Polish proof 2's rendered layout recheck. | Each refuses; the `assessment_review_render` validator reports an error. | MiKTeX 26.5 (MiKTeX-pdfTeX 4.27) |
| LuaLaTeX in a pinned TeX Live 2026 tree | The tagged Assessment Draft appearances, including the current default (tagged v0.3). The tree is named at run time: `--tex-toolchain-root` for `scripts/assessment_production_cli.py`, `V3_TAGGED_TOOLCHAIN_ROOT` for the validators. | The render refuses: there is no fallback to a `PATH` engine or to an untagged appearance. The validators print `NOT RUN` for their tagged end-to-end cases; these lines are not counted as skips. | Pinned as `texlive-2026-assessment-tagging-v01`; LuaHBTeX, Version 1.24.0 (TeX Live 2026) |
| `pdftotext`, `pdfinfo` (Xpdf or Poppler) | Every kernel that builds a PDF reads it back with them. One rule finds them (`scripts/_pdf_programs.py`): the file `CURRICULUM_AGENT_V3_PDFTOTEXT` or `CURRICULUM_AGENT_V3_PDFINFO` names, otherwise the first on `PATH`. The runner records which it used. **Point `CURRICULUM_AGENT_V3_PDFTOTEXT` at Poppler's program for assessments as well as guides:** Xpdf's 4.00 can split a printed formula, so that "solution" beside an "=" reads as an answer label and a sound page is refused. Since 2026-12-16 that refusal, and `check_assessment_program_package.py --path`, name a `pdftotext` that is not Poppler's. The Weekly Instructor Guide's standing default since 2026-12-09, the teaching format's second edition (the calm layout), also reads each printed word's position with Poppler's `pdftotext -bbox`, which Xpdf's `pdftotext` does not have. | The kernels refuse, and the validators that build PDFs fail. With a `pdftotext` that is not Poppler's, a second-edition guide render refuses, and `weekly_teaching_guide` cases WT213 to WT216 are declared skips that permit a clean verdict. | `pdftotext` 4.00 (Xpdf, from Git for Windows) and 24.04.0 (Poppler, from MiKTeX, for the calm layout); `pdfinfo` 24.04.0 (Poppler, from MiKTeX) |
| `pdffonts` (Poppler or Xpdf) | The Weekly Instructor Guide checks font embedding on every render, with the `pdffonts` in the same folder as the `pdftotext` it found (otherwise the first on `PATH`), and records that program's path; two Assessment Draft cases. | The guide render refuses; a second-edition guide refuses before it starts. Assessment Draft cases AD07 and AD08 fall back to checking the TeX source. | 24.04.0 (Poppler, from MiKTeX) |
| Microsoft Edge | The Weekly Instructor Guide prints its PDF with headless Edge (its own temporary profile, no network). It uses the program `CURRICULUM_AGENT_V3_EDGE` names, when that is set (an absolute path to `msedge.exe`, not a link), and otherwise looks at Edge's standard install locations, then on `PATH`. | The render refuses; a second-edition guide refuses before it starts. A `CURRICULUM_AGENT_V3_EDGE` that names no such program is refused by name. | Not read: see below |
| Microsoft Edge or Google Chrome | The render probe (`scripts/_render_probe.py`) measures the layout of a rendered Course Draft page: `course_draft` cases CD55 and CD60. | CD55 and CD60 are declared skips in `registries/expected_skips.v3.yml`. They do not permit a clean verdict, so a full suite run reports `DEGRADED`. | Not read: see below |

Neither browser prints its version to a console on Windows, so no version was read for this page.
Both were installed at their standard locations under `C:\Program Files (x86)\`. Each guide render
records the Edge version it used in its receipt.

### TeX packages

- XeLaTeX path: before each compile the kernel asks `kpsewhich` for `fontspec`, `geometry`,
  `fancyhdr`, `setspace`, `amsmath`, `amssymb`, `enumitem`, `booktabs` and `graphicx`, and refuses
  if one is missing. The document asks the operating system for the Times New Roman font. On MiKTeX
  the kernel passes `-disable-installer`, so install these packages before the first run.
- pdfLaTeX path: `geometry`, `fancyhdr`, `setspace`, `enumitem`, `parskip` and `array`.
- Tagged path: each tagged appearance in `template_profiles/` binds, by SHA-256, the tree's
  `bin/windows/lualatex.exe`, `bin/windows/kpsewhich.exe` and `tlpkg/texlive.tlpdb`, and the package
  files `tagpdf.sty`, `pdfmanagement-init.sty`, `documentmetadata-support.ltx`, `luamml.sty`,
  `tikz.sty` and `hyperref.sty` (and `latex-lab-math.ltx`, except in tagged v0.1). A tree whose files
  differ from these digests refuses with `TOOLCHAIN DRIFT`; a changed tree needs a revised profile.
  For maintainers: the first LuaTeX compiles with the tree populate its `texmf-var` lookup caches, while
  the pinned files above stay unchanged.
