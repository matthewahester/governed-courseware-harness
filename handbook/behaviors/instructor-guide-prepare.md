# Instructor Guide Prepare — `BEH-instructor-guide-prepare`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `BEH-instructor-guide-prepare`.

Assembles **one compact private instructor guide** from a course that already exists, and renders a
**private review PDF** of it. The granularity is read from the pinned profile. The ordinary output profile is
a **section-neutral weekly packet** (`template_profile:instructor_guide_weekly_packet` 0.1.0, `one_week`: one
instructional week, one teaching page per scheduled meeting, attribution retained in the record and not
printed on the page); the earlier **one-meeting** guide (`instructor_guide_compact_meeting_notes` 0.3.0,
`one_meeting`) is retained and still resolvable. It is the first **owner-scoped** operation in the Polish
Toolkit that produces an artifact rather than only findings, and it runs at `authorization: produce_private`.

Its whole write set is **its own run directory under `_state/`**. It touches no course repository, assembles no
change batch, holds no write-authorization grant, and has no apply path, so the four verbs stop at **Prepare**.

**It certifies nothing.** It caps at `ready_for_human_review`. Whether the guide is handed to a colleague, and
to whom, stays with the human-reserved `control:release_human_authority`, and this run only ever *prepares* it.
No output says a meeting will fit its time, that a teaching approach is good, that anything on a linked page is
statistically correct, or that the guide is complete.

## Governing records

`docs/instructor-guide-model.md` (the family doctrine); `docs/instructor-guide-prepare-model.md` (this
operation); `controls/policy/instructor_guide.yml`; `runbooks/polish/polish_instructor_guide.yml`;
`contracts/polish/polish_instructor_guide_operation.yml`, `contracts/polish/instructor_meeting_guide.yml`,
`contracts/polish/instructor_guide_assessment_projection.yml`,
`contracts/polish/instructor_guide_control_selection.yml`,
`contracts/authoring/instructor_guide_profile.yml`;
`template_profiles/instructor_guide.compact_meeting_notes.yml`,
`template_profiles/instructor_guide.weekly_packet.yml`;
`decisions/instructor_guide/instructor_guide_control_selection.yml`,
`decisions/instructor_guide/instructor_guide_weekly_packet_selection.yml`;
`checks/polish/instructor_guide_projection.yml`, `checks/polish/instructor_guide_output.yml`.

## Run attributes

```yaml
purpose: polish
lane: authoring            # OWNER-SCOPED — Authoring owns course material, and a teaching guide is course
                           # material that happens not to be student-facing
authorization: produce_private   # one rung above diagnose; one rung BELOW promote_public
target_surface: private
```

## What an operator must supply

Two files, and nothing else:

1. **An operation request** (`contract:polish_instructor_guide_operation`, `entry_type:
   instructor_guide_prepare_operation`) naming: a **named human** authorization of kind
   `prepare_private_guide`; both `public_artifact_root` and `private_artifact_root`; the `meeting` block
   (course, term, week, theme; a one-meeting spec also names the section, weekday and slot, which a
   section-neutral week spec deliberately omits, declaring `section_neutrality` instead); the bounded
   `derivation_sources` (a public course page, the sealed syllabus, the term calendar); `excluded_paths`
   (which must name each of ten required private markers; a derivation source matching an excluded pattern
   is refused); `operation` with `owner_lane: authoring`,
   `authorization_ceiling: produce_private`, `target_surface: private`; the `instructor_guide_profile` id; the
   `control_selection_ref`; the `assessment_projection` manifests and slot; the `resolver_selection_request`;
   `permitted_checks`; and `render`.
2. **A resolver selection request** pinning the runbook, the control profile, the selected controls, the
   exercised invariants, and the template-profile selection (`expected_kind: instructor_guide_profile`,
   `expected_surface: private`).

**Fields the spec may not carry**, refused rather than ignored: `writable_scope`, `write_authorization_ref`,
`write_authorized`, `repair_record`, `private_content_grants`, `proof_id`, `change_batch`, `findings_seed`,
`adapter`. A field silently dropped is a field a
later reader believes was honoured.

## What it does, in order

`ig.scope` → `ig.activation` → `ig.derive` → `ig.project` → `ig.attribute` → `ig.question` → `ig.evaluate` →
`ig.render` → `ig.prove` → `ig.report`.

- **Activation is verified from BOTH ends** before anything is derived: the profile is `lifecycle: active` and
  points at a selection; the selection names that profile id **and its exact version** and points back; it is
  signed by a named human. A stale-version signature binds nothing.
- **Derivation observes and judges nothing.** Each derived element names the artifact it was read from; an
  absent source is reported **absent**, never estimated. Slot coverage is observed per meeting, never filled in
  from the modal week. A week packet also runs the bounded `scripts/_ig_week.py` extractors over the same
  page and calendar text, and derives no meeting date.
- **Assessment metadata arrives only through the trusted selective reader** (`scripts/_ap_projection.py`) — a
  constructive, scalar-only, nine-field projection whose output structurally cannot carry a tenth field. A
  manifest's free-text `notes` is content and never reaches a guide, a finding, a question, or a log line.
- **Every atomic claim carries exactly one register.** An unselected teaching control is **omitted** and raises
  a targeted question that stays open; a `guide_suggestion` draft may sit **beside** that question and never in
  place of it.
- **The render measures and does not gate.** Page extent is reported as evidence; no finding is raised for it.

## State effects

Everything under the run directory: `instructor_meeting_guide.yml` (the checked record), `instructor_meeting_guide.md`
(the rendered guide), `render/instructor_guide_review.pdf` + `render_evidence.yml`, `assessment_projection.yml`,
`template_profile_application.yml`,
plus the ordinary `workspace.yml`, `findings_ledger.yml`, `baseline.yml`, `check_result_trace.yml`,
`human_decision_trace.yml`, `session_log.yml`, and `run_report.md`.

**No change batch and no write-authorization record is produced anywhere.**

## Zero-write

Both declared artifact roots are hashed **before the first read** and re-verified after inspection **and**
after the render; a file that **changed, vanished, or appeared** fails the run closed. The public repository's
git HEAD is recorded and re-checked, read-only. The asymmetry is deliberate and reported: a public course
checkout is version-controlled; a private course workspace typically is not, so the hash map is the only safety
net that tree has.

## Alternate (fail-closed) paths

`approve` / `apply` / `rollback` are **refusing stubs**, not missing methods, so the operator surface exits 3
with a governed `FAIL-CLOSED:` line naming the separate authorized path rather than raising an
`AttributeError`. Through the operator surface, `preview` (`cmd_preview` → `_preview_render`) renders the
private review artifact and reports the render's descriptor with `change_batch: null`, since there is no
batch to approve; before 2026-12-12 it raised `KeyError` after the render files were written. `answer` exits
2 naming the entry type, because this operation has no answer step. Resolution refuses a public or LMS
target surface, an authorization above the runbook grant, an owner that does not equal the lane, and a
lane-less operation. The projection refuses a non-scalar value and
raises rather than returning on a private-field hit. A boundary leak in an assembled guide is a **stop-and-flag
error**, never an advisory finding. A week packet that carries a section, section logistics or a forbidden
person token, a conflict disclosure held `record_only` while the page prints a claim carrying its control,
and a pinned profile whose granularity has no assembler all fail closed.

## Checks and fixtures

`check:instructor_guide_profile`, `check:instructor_guide_control_selection`,
`check:instructor_guide_projection`, `check:instructor_guide_output`, and
`check:template_profile_application`: these five are **invoked and their real verdicts traced** — path
existence is not checker execution. The runbook also lists the workspace, ledger and run-report checks.

Fixtures: `examples/instructor_guide_prepare/synthetic_meeting/` and `synthetic_week/` (full synthetic
corpora and specs); `examples/instructor_guide_projection_fixtures/` (including the **required poison-field**
manifest); `examples/instructor_guide_output_fixtures/` (two clean produced guides, meeting and week, plus 21
bad fixtures, 14 meeting and 7 week, each declaring the substring its rejection must contain).

Validation path: `scripts/validate_v3_instructor_guide.py`, and the suite entry `instructor_guide`.

## Known limitations

- **Two granularities, no term rollup.** `one_week` and `one_meeting` are read from the pinned profile; a term
  rollup is a separately-argued widening, not an emergent property of running this fifteen times.
- **Derived facts are limited to what the shared page extraction yields** (headings, links, figure counts) plus
  the bounded, whitelisted syllabus and calendar probes, and for a week packet the bounded `_ig_week`
  extractors. A probe that does not match reports the fact **absent**
  rather than guessing.
- **`declared_minutes` and `declared_band` are reported absent** for the current corpus: the manifests declare
  neither, and the projection refuses to parse the numbers out of prose. Making them obtainable is an upstream
  assessment-side change.
- **The review PDF is not byte-reproducible** (the compile embeds a timestamp). The measured page count is the
  evidence; the file is not treated as a committed fixture.
- **A missing PDF toolchain fails the render** rather than skip-passing, because a rendered-extent claim
  without a render is a claim without evidence. Since 2026-12-12 the toolchain is probed when a render first
  asks (`_pdf_render.toolchain_ok`, cached for the process), never at import: importing `_pdf_render` or
  `_ig_render` probes no PDF program, and `polish_cli.py --help` no longer fails on a misnamed pdftotext. A
  `CURRICULUM_AGENT_V3_PDFTOTEXT` that names no program that runs is refused by name (`PdfProgramError`) when
  the render asks, and is never read as a missing toolchain.
- **The one-meeting profile (`compact_meeting_notes` 0.3.0) carries two now-stale background sentences**
  about nothing rendering. Correcting them
  requires a version bump, which would invalidate the signed selection bound to that version — a human act.
  The staleness is disclosed in the run report rather than silently fixed.
