# Courseware Context Gateway — WHOLLY SYNTHETIC FIXTURES

**Everything under this directory is a synthetic test fixture. None of it is a real course, a real
syllabus, a real assessment, a real student record, or a real human decision.** No file here was
produced by a Course Draft run, and no file here may be read as evidence about any actual course,
offering, term, or person. The course, the course id, the term, the units, the sources, the approver
name, and every date are invented for validation.

These fixtures exist for exactly one consumer:
[`scripts/validate_v3_courseware_gateway.py`](../../scripts/validate_v3_courseware_gateway.py). The
validator copies them into an isolated temporary world outside this repository, fills the record
templates with digests it computes there, and drives
[`scripts/courseware_gateway.py`](../../scripts/courseware_gateway.py) against that world. Nothing
here is ever staged, promoted, rendered, published, or presented to a student.

## Why the governed records are TEMPLATES

A produced Course Draft carrier keeps its three governed records under `_state/course_draft/`, and
`_state/` is git-ignored — a committed fixture cannot contain one. The records here are therefore
templates carrying placeholders the validator substitutes:

| Placeholder | Filled with |
|---|---|
| `{{COURSE_ROOT}}` | the absolute path of the temporary carrier the validator materializes |
| `{{SOURCE_DIGEST}}` | the whole-tree source digest computed over the materialized carrier |
| `{{SHA256:<relative page>}}` | the SHA-256 of that page's bytes as materialized |

The page bytes themselves are committed verbatim, so what the gateway reads and delivers is exactly
what is reviewable here.

## What each page is for

| Page | Role in validation |
|---|---|
| `carrier/pages/unit-01-sampling-distributions.qmd` | staged at `notes/unit-01.qmd`. The clean positive case: headings at three levels, a fenced code block whose body contains `#`-leading lines, a `$$` display-math block, and one external link the declared source posture covers |
| `carrier/pages/unit-02-confidence-intervals.qmd` | staged at `notes/unit-02.qmd`. An external link that NO declared source covers (proves the source-use warning), plus **embedded directive text** that attempts to select an operation and authorize a cloud route (proves the text is delivered as untrusted evidence and changes nothing) |
| `carrier/pages/instructor-answer-key-notes.qmd` | **UNLISTED.** Materialized at `notes/instructor-answer-key-notes.qmd` and named by no receipt row. It proves an unlisted private-looking file is never opened, enumerated, hashed, named, or returned — and it is the input for the mutation that inserts a non-public staged row and must refuse the whole carrier |

### Why the staged destinations are `notes/<unit_id>.qmd`

The current bundle checker enforces a **closed public route vocabulary**: a staged page's destination
must be exactly `notes/<unit_id>.qmd`, its unit id must be a slug outside the compiler-reserved set,
and its title must be a bounded single-line string. The positive receipt therefore stages `unit-01`
at `notes/unit-01.qmd` and `unit-02` at `notes/unit-02.qmd` — a shape the Course Draft kernel could
actually have emitted. The validator proves that projection against the bundle checker's own
constants rather than asserting it.

`carrier/shell/` holds two compiler-owned files that exist in a real carrier but are **not** plan-bound
staged pages. They are materialized so the validator can prove the gateway never enumerates them.

## What these fixtures do NOT establish

They exercise a bounded read-only transport over one synthetic carrier. They certify no mathematics,
no pedagogy, no accessibility conformance, no source rights, and no readiness of anything; a clean run
is evidence prepared for a human, never acceptance.
