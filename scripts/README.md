# What is in `scripts/`

This folder holds more than 200 Python files, but a person running the harness needs only the four command-line
interfaces in the first table. Everything else is something those four use, something that checks them, or an older
specialized path. Run every command from the repository root, for example
`py -3.14 scripts/authoring_cli.py --help`; each command's `--help` lists its subcommands and their arguments.

## The four user commands

| Command | What it runs | Model |
|---|---|---|
| `authoring_cli.py` | Course Draft (`offering-check`, `offering-plan-request`, `draft-plan`, `draft-approve`, `draft-produce`, `draft-revise`, `draft-render`), the Weekly Instructor Guide (`weekly-guide-plan`, `weekly-guide-approve`, `weekly-guide-document-check`, `weekly-guide-produce`, `weekly-guide-revise`, `weekly-guide-render`) and the Instructor Guide Program (`weekly-guide-program-plan`, `-approve`, `-produce`) | [Course Draft](../docs/course-draft-model.md), [guide](../docs/weekly-instructor-guide-model.md), [program](../docs/instructor-guide-program-model.md) |
| `assessment_production_cli.py` | Assessment Program (`program-plan`, `program-approve`, `program-produce`, `program-guide-planning-export`) and Assessment Draft (`draft-plan`, `draft-approve`, `source-check`, `draft-produce`, `draft-revise`, `draft-render`) | [Draft](../docs/assessment-draft-model.md), [Program](../docs/assessment-program-model.md) |
| `polish_cli.py` | The Polish workbench's operator interface, one command surface over its whole lifecycle (`init`, `open`, `inspect`, `findings`, `approve`, `apply`, `rollback` and the rest) | `polish_cli.py --help` |
| `technical_review_cli.py` | Technical Review, a proposed candidate at version 0.3.0 that nothing selects (`check-brief`, `build`, `check-return`, the `ledger-*` commands) | [Technical Review](../docs/technical-review-model.md) |

The worked commands for the first two are in [`docs/instructor-walkthrough.md`](../docs/instructor-walkthrough.md)
and in each exemplar's README under [`examples/exemplars/`](../examples/exemplars/). Every plan these commands write
ends in one approval question, and recording a person's answer (`draft-approve`, `weekly-guide-approve`,
`program-approve`) is that person's step.

## Client seams, not for direct use

| File | What it is |
|---|---|
| `courseware_gateway.py` | The read-only Courseware Context Gateway transport: one strict JSON request on stdin, one JSON answer on stdout, per process ([model](../docs/courseware-gateway-model.md)) |
| `studio_authoring_bridge.py` | The Studio Authoring Bridge transport, the same one-request-per-process shape, through which a drafting client runs the five workflows ([model](../docs/studio-authoring-bridge-model.md)) |

## Checking the repository

| File or group | What it does |
|---|---|
| `validate_v3_bootstrap.py` | The quick check: reads the repository's own records and confirms they are coherent; ends with `VERDICT: OK (foundation skeleton coherent)` |
| `validate_v3_suite.py` | The canonical validation suite: its roster of validators and checks, and its verdict |
| `run_validators.py` | The timed runner for that suite, which writes a manifest of the run; it takes over an hour on the tested desktop |
| `validate_v3_*.py` (39 files) | Validators, each exercising one workflow or record family on the synthetic fixtures under `examples/` |
| `check_*.py` (107 files) | Checks, each reading one kind of record (most take `--path`) and reporting its errors; the suite runs them, and a few are useful by hand, such as `check_course_draft_bundle.py` and `check_assessment_draft_package.py` |

The handbook's freshness check is outside this folder, at `handbook/tools/check_handbook_freshness.py`.

The optional `gch` command (the root `gch/` package, installed by `pip install -e .` from `pyproject.toml`) forwards
to the four commands above and to `validate_v3_bootstrap.py`; nothing in this folder imports it.
`check_gch_cli.py` checks that `pyproject.toml`, `CITATION.cff` and `gch/` carry one version and the PyYAML pin of
`requirements.txt`, that only `gch` is installed, and, with `--self-test`, that `gch` passes arguments and exit codes
through unchanged ([`docs/requirements.md`](../docs/requirements.md)). The canonical suite runs it with
`--self-test` (key `gch_cli`).

## Internal modules

The 45 files whose names begin with an underscore (`_course_draft.py`, `_assessment_draft.py`,
`_weekly_instructor_guide.py`, `_authoring_runtime.py` and the rest) are the kernels and shared runtime the commands
above import. They are not the commands to run.

### `_gch/`: shared code, and the parts moved out of the large kernels

`_gch/` is a package for code the kernels share and for the parts of the largest kernels that moved out of them
(mission CURR-HARNESS-V1-CODE-CLEANUP-001). A kernel file keeps its name and its place: it imports every moved name
back, so `import _course_draft as cd` finds `cd.NAME` exactly as before, and nothing outside `_gch/` imports from
it except those kernel files, and the self-test of `check_gch_primitives.py`, which imports the shared primitives
to test them.

- `_gch/__init__.py` states the rules every module in the package follows.
- `_gch/guide/`, from `_weekly_instructor_guide.py`: the teaching format, the calm layout and its causal diagram,
  the document record and its HTML, the approval summary, and the package's records and run report.
- `_gch/course_draft/`, from `_course_draft.py`: plan inputs, student wording for the offering and reference
  presentations, the approval summary, and the site materialization helpers.
- `_gch/assessment_content/`, from `_assessment_draft_content.py`: the mathematics translator and describer, the
  semantic renderer, the block grammars, the wording measures, figures and the SVG subset, the composed
  document's marks, and the toolchain helpers. The kernel keeps its CLOSED VOCABULARIES block.
- `_gch/assessment_draft/`, from `_assessment_draft.py`: the record constants and header utilities, the
  existing-governed-source helpers, and the governed-directory move helpers.
- `_gch/locks.py`: the lock file that the approval locks of the Weekly Instructor Guide, Assessment Draft and
  Assessment Program kernels create and remove (`create_exclusive`, `release`).
- `_gch/stamps.py`: the record stamps that were exact copies in several kernels (`_now`, `_today`,
  `_sha256_bytes`). They keep those names, and each kernel imports them under the same names.

`check_gch_primitives.py` checks those rules (`--self-test` first proves each rule on planted files). It also
repeats over `_gch/` the absence scans that validators run on a kernel's own file, and runs
`check_pdf_programs_and_scratch.py` there. The canonical suite runs it with `--self-test` (key `gch_primitives`).

Some code stays in its kernel file by design:

- anything a validator patches on the kernel, and every function that reads it, since moved code would read its
  own module and miss the patch;
- anything a source scan reads in the kernel's own file, the fault points, and everything that reads the
  repository location;
- the names a contract or governed record cites as defined in that file;
- the atomic writers, the tree-swap transactions (move, restore, recover) and the strict YAML loaders. They look
  alike but are not interchangeable:
  - Each kernel's writer has its own temporary-file names, retry count and delay, and refusal text. Validators
    look for those names and that text, and patch the Assessment Draft writer.
  - Each transaction writes its own ledger events and receipts. Validators patch the Assessment Draft and Weekly
    Instructor Guide moves, and count the guide's fault points in its source.
  - Each loader refuses with its own messages, and source scans pin the strict ones.

  One shared version would change what the validators observe. All of the loaders keep pure-Python `SafeLoader`
  semantics; `check_gch_primitives.py` fails if any script names a libyaml loader.
- in each approval lock, everything but creating and removing the lock file: the folder it creates, how it
  reads a contending holder, its payload, when it closes the file, and its refusal. The guide's lock reads the
  holder with `open` and the others with `Path.read_text`, which reach different functions (`builtins.open`,
  `io.open`), and validators replace those functions with spies;
- a copy of a shared helper in a module that does not import `_gch` yet (the authoring runtime, the
  assessment runtime and review renderer, the course production kernel). Importing `_gch` there would make
  47 more scripts import it, among them modules that validators copy, mirror or check for module identity,
  to save a few lines. Helpers that differ in anything but their name, even a docstring, stay as well.

## Older and specialized paths

| Files | What they are |
|---|---|
| `authoring_draft_grant.py`, `authoring_preflight.py`, `authoring_preview.py`, `authoring_run_plan.py`, `course_production_grant.py` | Earlier authoring and production steps from before the ordinary routes: a read-only run plan and preflight, the human-issued grants that made one weekly candidate or one bounded production run runnable, and a preview-only operation. The validators still exercise them on synthetic fixtures; the ordinary routes are the commands above |
| the other `polish_*.py` files (15) and `proof3_polish_resumption.py` | The Polish workbench's engine, resolver and proof drivers, which `polish_cli.py` fronts |
| `verify_inventory_hashes.py` | A migration-provenance audit tool, run only by a person who has the frozen v2 tree; never part of validation |
| `technical_review_mission_template.md` | The one template of a technical reviewer's mission file, which the Technical Review kit fills from the brief |

## License

The Python files here are under MIT ([`LICENSE`](../LICENSE)). This README and
`technical_review_mission_template.md` are under CC BY 4.0; [`LICENSE-docs.md`](../LICENSE-docs.md) says which
license covers which files.
