# Courseware Product View — synthetic conformance cases

Every file under `cases/` is SYNTHETIC. No course, title, approval, person, digest or path here is
real. The cases are the conformance truth for `contract:courseware_product_view`: the reference
implementation in `scripts/validate_courseware_product_view.py` reproduces each `expected.yml`, and a
consumer (the Governed Courseware Studio's projection) is conformant when it reproduces the same
`expected.yml` from the same `world/`.

## Layout

```
cases/INDEX.yml                     the case list
cases/<case_id>/case.yml            course root, linked roots (opaque root ids), notes
cases/<case_id>/overlay.yml         the base case id; remove / replace / add (world-relative file paths);
                                    the pinned SHA-256 tree digest of the materialized world
cases/<case_id>/world/**            ONLY the files the overlay replaces or adds (course-no-links, the one
                                    base, carries the whole world and says `base: null`)
cases/<case_id>/expected.yml        the normalized projection every implementation must reproduce
```

ONE base plus per-case overlays (CURR-FIXTURE-DEDUPE-V01-001, 2026-09-15): a case's world is the
base minus `remove` plus `replace` plus `add`; the validator composes it in an ephemeral scratch
directory, refuses any disagreement between `overlay.yml` and the tracked files (an unlisted or
missing `world/` file, a `replace` that names no base file or is byte-identical to it, an `add` that
names a base file, a `remove` that names no base file or contradicts a tracked file), and refuses a
composition whose digest differs from the pin. The composed worlds are byte-identical to the per-case
copies the cases carried before this layout. Editing `course-no-links/world/` changes every case that
inherits the file, and every affected pin must then be re-recorded deliberately: the validator's
finding names the composed digest beside the pinned one.

ONE portable-layout rule: inside a composed world, a directory named `__state__` materializes as
`_state` and one named `__site__` as `_site`; everything else is verbatim. The repository ignores
literal `_state/` and `_site/` everywhere (`.gitignore`), so the fixtures could not otherwise be
tracked. Overlay paths are written in the tracked spelling (`__state__`, `__site__`).

## Sentinels

Files whose bytes carry `SENTINEL-` are files the projection must never open: page bodies, the
syllabus body, `assessment_source.yml`, `document.tex`, figures, superseded receipts, observations,
run reports, program receipts, and the `outside/` tree a hostile manifest entry points at. The
validator records every open and asserts none of them was touched.

## Regeneration

The cases were emitted by a generator kept with the mission's work evidence (not in this
repository). A regenerated set must compose byte-identically to be a no-op (each case's
`materialized_sha256`): every file is LF-only and the program manifests bind child receipts by raw
SHA-256.
