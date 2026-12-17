# Courseware Product View — model

> Candidate record for `contract:courseware_product_view` (0.1.0), prepared under mission
> GCS-PRODUCED-MATERIALS-WORKBENCH-001 on 2026-09-12. Proposed, not accepted, not activated. It
> changes no kernel, no receipt schema, no gateway, no bridge, no default, no selector, no runbook,
> and no existing check. Read `OPERATING_RULES.md` first.

## 1. What the product view is

An operator who opens a course in the Governed Courseware Studio wants to see the **teaching
products** first — *the produced week-note page for unit 3*, *the produced homework 2 document* —
and only then the QMD sources, assets, receipts and rendered output that stand behind them. The
Studio's existing read model is a **file inventory** (eight artifact groups); it answers "what files
are here?" and cannot answer "what has been produced?" without inventing the answer from filenames.

The Courseware Product View is a **read-only projection** of records the v3 kernels already emit onto
logical products. **The Curriculum Agent owns the meaning**: this document, the contract, and the
conformance cases under `examples/courseware_product_view/cases/` say what a product is, when it is
*produced*, which representation is usable, and which issue is relevant. **The Studio implements the
projection** over its own bounded reader and presents it. The Studio must describe the result as a
projection of curriculum evidence, never as a catalog the kernel emitted or revalidated.

It is not a kernel operation, not a gateway operation, not a render, and not an approval or
publication state. *Produced* means **recorded production** and nothing else.

## 2. Field-by-field evidence mapping

### 2.1 Course root — Course Draft carrier

| Product fact | Record | Field | Notes |
| --- | --- | --- | --- |
| course title | `_state/course_draft/approved_plan.yml` (`course_draft_plan`) | `course.title` | merged with `_quarto.yml` `website.title`; two different values are a conflict (title state *conflict*, agreement *unknown*) |
| unit list, order, titles | approved plan | `units[].unit_id`, `units[].title` | declaration order is `sequence` |
| declared syllabus | approved plan | `syllabus.path` | family `syllabus`, availability `declared` / `declared-missing`, one `source-document` representation (stat only) |
| lesson product | `_state/course_draft/production_receipt.yml` (`course_draft_production_receipt`, kernel `0.2.0`, runbook `runbook:authoring:course_draft`) | `staged_pages[]` rows: `dest`, `sha256`, `unit_id`, `title` | one product per row; key `lesson/<unit_id>`; `title` from the row, else the plan unit, else the id |
| unit binding | receipt row | `unit_id` | the ONLY unit binding; an undeclared unit is listed with `product.unit-not-declared` |
| render performed | receipt | `render.performed`, `render.output_digest` | `render: null` means not performed (`product.render-not-performed`, routine); the digest must be a 64-lowercase-hex string to count at all |
| rendered page inventory | `_state/course_draft/local_render_evidence.yml` (`course_draft_render_evidence`) | `output_digest`, `output_files[]` | both digests must be independently valid, then equal (`product.render-digest-invalid` otherwise); the inventory must list `<dest with .html>` |
| rendered page | `_site/<dest with .qmd → .html>` | stat only | see §3 |
| source page | `<dest>` | stat only | `source-page`, media `text/x-quarto` |
| unsettled lifecycle | `_state/course_draft/render_transaction.yml` | stat only | presence → every lesson `unsettled` |
| revision | receipt | `revision.revision_seq`, `produced_on` | displayed as recorded |

### 2.2 Linked root — Assessment Draft target

| Product fact | Record | Field |
| --- | --- | --- |
| recognition | `_state/assessment_draft/production_receipt.yml` (`assessment_draft_production_receipt`, kernel `0.1.0`, runbook `runbook:assessment_production:assessment_draft`) | schema/kernel/runbook pins |
| family | receipt | `assessment_family` → `problem_set`=homework, `quiz_exam`, `guided_worksheet`, `analytic_project_brief`=project_brief, `exit_ticket`; otherwise `other_assessment` + `product.assessment-family-unrecognized` |
| title | receipt | `assessment_title` |
| course binding | receipt | `course_title`, compared with the course's known title after whitespace normalization: agrees / conflicts / unknown |
| PDF | `assessment.pdf` at the root, only when `preview_ref` is exactly that | stat only; `pdf_sha256` reported as recorded, never verified |
| unsettled | `_state/assessment_draft/staging_marker.yml`, `_state/assessment_draft/render_transaction.yml` | stat only |
| revision | receipt | `revision_seq`, `mode`, `produced_on` |

### 2.3 Linked root — Assessment Program target

| Product fact | Record | Field |
| --- | --- | --- |
| recognition | `_state/assessment_program/program_manifest.yml` (`assessment_program_manifest`, `manifest_version` `0.1.0`) | schema/version pins |
| produced children | manifest | `produced[]`: `artifact_id`, `family_key`, `draft_ref`, `receipt_sha256`, `pdf_sha256` |
| child safety | manifest row | `draft_ref` must be exactly `assessments/<artifact_id>` with `artifact_id` in `[A-Za-z0-9][A-Za-z0-9._-]{0,79}`; anything else → `product.manifest-entry-unsafe`, availability `conflict`, and the target is NEVER touched |
| child receipt | `assessments/<artifact_id>/_state/assessment_draft/production_receipt.yml` | read and digest-verified against the manifest's `receipt_sha256` (`metadata_verification: digest-verified`); a mismatch → `product.manifest-receipt-mismatch`, `conflict` |
| child PDF | `assessments/<artifact_id>/assessment.pdf` | stat only |
| held / deferred | manifest | `held[]`, `deferred[]` → availability `held` / `deferred`, no representation |
| titles, families, week for held/deferred/unsafe | `_state/assessment_program/approved_program_plan.yml` | `artifacts[].title`, `artifacts[].family_key` → `syllabus_declarations.families[].document_family`, `artifacts[].occurrence.week` |
| program week | program plan | `occurrence.week` → `program_week`, a displayed PROGRAM-CALENDAR fact, **not** a unit binding |
| course binding for plan-only rows | program plan | `course.title` |

### 2.4 Course root — legacy Quarto declaration (fallback)

When no supported production receipt is readable, pages that `_quarto.yml` **declares** (literal
`project.render` entries, `website.navbar`, `website.sidebar`, `book.chapters`; first appearance
wins) under `notes/` or `units/` (not an `index.*`) and that are present on disk become
`declared_page` products with one `source-page` representation, availability `declared`, and ONE
location-level explanation `location.production-metadata-unsupported` (scope, information). No HTML
is associated: there is no recorded inventory to associate through, and a blanket `.qmd → .html`
guess is exactly what this view refuses. A bare root with neither record yields the same explanation
and no products.

### 2.5 What is never read

`assessment_source.yml`, `document.tex`, `figures/`, `receipts/`, `run_report.md`,
`approval_exercises/`, `page_observations.yml`, approval records, `program_receipt.yml`, `children/`,
and every page, PDF, HTML, asset, instructor or student file. Every one of them is planted as a
sentinel in the fixtures, and the validator proves none is opened.

## 3. The rendered-page association, exactly

The Course Draft kernel writes a Quarto website project with `output-dir: _site` and stages every
unit page under the closed route `notes/<unit_id>.qmd`; Quarto renders a source page to the same
relative path with `.html`. The rendered representation of a staged page is therefore
`_site/<dest with .qmd → .html>`, and it is **usable** only when every step below holds, in order:

1. no `render_transaction.yml` marker stands (else `unsettled`, `product.lifecycle-unsettled`);
2. the receipt records `render.performed: true` (else `not-established`, `product.render-not-performed`);
3. `local_render_evidence.yml` parses with its schema (else `not-established`, `product.render-evidence-missing`);
4. both its `output_digest` and the receipt's `render.output_digest` are present strings of exactly
   64 lowercase hexadecimal characters, checked independently before any comparison (else
   `not-established`, `product.render-digest-invalid`; a missing, null, non-string, empty or malformed
   value on either side establishes nothing, and two absent or two equal malformed values are not
   agreement — repair MW-R1-03, 2026-09-12; "exactly 64 characters" is a FULL-string test: a value of
   64 hexadecimal characters followed by a newline is not a digest, and is never stripped or
   normalized into one — repair MW-R2-02, 2026-09-12);
5. the two valid digests are equal (else `stale-or-uncertain`, `product.render-evidence-mismatch`);
6. its `output_files` lists exactly `<dest with .html>` (else `not-established`, `product.rendered-output-not-in-inventory`);
7. a stat shows a file at `_site/<that path>` (else `absent`, `product.rendered-output-missing`).

The verification level of a usable page is `inventory-and-stat`: *listed in the recorded render
inventory and observed present; its bytes are not hashed against the recorded output digest.* A
rendered file that exists on disk but is absent from the inventory is never associated.

## 4. Identity, availability, ordering

- **Product key** (stable, title-independent): `lesson/<unit_id>`, `syllabus/<path>`,
  `declared/<relpath>`, `assessment/<root_id>/root`, `assessment/<root_id>/<artifact_id>`. The
  consumer's opaque ids derive from (schema, root reference, key) and (product id, representation
  key); they are not part of conformance.
- **Availability**: `produced`, `produced-source-only`, `declared`, `declared-missing`, `held`,
  `deferred`, `unsettled`, `conflict` — rules in the contract.
- **Ordering**: course-root products first (receipt lessons in `staged_pages` order, then declared
  fallback pages, then the syllabus), then each linked root in link order (manifest `produced`,
  `held`, `deferred`). A duplicate receipt row for a unit keeps the first row's representations,
  sets `conflict`, clears the preferred representation, and raises `product.duplicate-unit-page`.

## 5. Issues and relevance

Every issue carries a **closed code**, a **scope** (`view`, `location`, `product`), a **relevance**
class and a **severity** (contract §issue_codes). Relevance is what a consumer arranges by:

| Relevance | Meaning | Where a consumer shows it |
| --- | --- | --- |
| `scope` | the view is partial or a location could not be trusted | visible in the page context, including when panes are switched or collapsed |
| `actionable` | an item-specific fact calling for a human action | beside the product or location |
| `routine` | a provenance explanation, an optional-metadata gap, a diagnostic | a quiet diagnostics disclosure, severity and reason intact |

One issue per `(code, location)`; repeats add product keys. An unknown code is shown conservatively
as actionable. No issue is manufactured for an optional product that is not recorded (a course
without a linked homework root has no homework warning), and unknown inventory is never an
authoritative absence.

## 6. Limits

Eight roots per course including the course root; 1 MiB per metadata file and 8 MiB per refresh
across every root (never reset per root); 500 staged-page rows; 64 program children; 200 declared
pages; declaration traversal depth 10; **no directory enumeration** — every path is a fixed relative
name from a record. Exceeding a budget yields `product-view.reads-truncated` (scope) and
`scope.complete: false`.

## 7. Linked locations (consumer-owned, governed here)

A product location outside the course root is an **explicit, host-owned binding**: the consumer's own
folder picker supplies the root; the consumer keeps `{course id → opaque root id, root, safe label}`
in its private state; removing the association removes only that metadata. No incoming message may
supply a path. A linked root is read as exactly one of `assessment-program`, `assessment-draft`, or
unsupported (including a Course Draft carrier, which is a course root and not a product location),
through the fixed names in §2, with no parent, sibling, or drive discovery and no automatic following
of a recorded pointer to an input root. The binding is labelled **operator-declared**, and a
contradicted course identity is flagged, never matched on a similar title.

## 8. Conformance

`scripts/validate_courseware_product_view.py` carries the reference implementation and proves every
case; a consumer is conformant when its projection reproduces every case's `expected.yml` from the
same world. The fixtures use one portable-layout rule — `__state__` → `_state`, `__site__` → `_site`
— because this repository ignores those directory names everywhere.

Tracked layout (CURR-FIXTURE-DEDUPE-V01-001, 2026-09-15): the twenty-four worlds are tracked as one
base, the `world/` of case `course-no-links`, plus a per-case `overlay.yml` that names the base,
lists by world-relative path the files the case removes, replaces and adds (replaced and added files
live under the case's own `world/`), and pins the SHA-256 tree digest of the materialized world. The
validator composes each world from base and overlay in its scratch directory and refuses a
composition whose digest differs from the pin. The composed worlds are byte-identical to the former
per-case copies; `case.yml`, `expected.yml` and `INDEX.yml` are unchanged, and a consumer proves
itself against the composed worlds, not against the tracked layout.

The case set holds the original seventeen worlds (unchanged by the 2026-09-12 repair revision) and
five **adversarial render-digest cases** added under finding MW-R1-03 —
`lesson-digest-both-missing`, `lesson-digest-receipt-missing`, `lesson-digest-evidence-empty`,
`lesson-digest-null-or-non-string`, `lesson-digest-equal-malformed` — which, together with the
existing `lesson-render-stale` (valid but unequal) and `course-two-units-produced` (valid and equal),
pin every branch of rule §3 step 4. Each adversarial case fails on the pre-repair reference (two
absent or two malformed digests compared equal and produced a usable page) and passes after it.

Repair revision 2 (MW-R2-02, 2026-09-12) adds two **newline-terminated digest cases**,
`lesson-digest-newline-both` and `lesson-digest-newline-one-side`, cloned from `lesson-render-stale`
with only the two `output_digest` lines rewritten as double-quoted scalars carrying an escaped
trailing newline, so the parsed value is 65 characters ending in LF while the fixture bytes stay
LF-only. The reference had accepted such a value as a digest (Python's `$` anchor matches before a
final newline) and, for the both-sides case, produced a usable page from two equal non-digests; it
now refuses both as `product.render-digest-invalid`, and the validator asserts the parsed fixture
values' length and final character so a serialization change cannot erase the counterexample. The
case set is now twenty-four worlds; the seventeen originals and the five R1 cases are unchanged.

## 9. What this model does not claim

Nothing about any real course, build, or product. It does not accept, integrate, select or activate
anything; it certifies no correctness, pedagogy, accessibility, rights, publication or release; and
the approval attribution inside the records it reads remains policy-attributed, not authenticated.
