# Course Review — `BEH-course-review`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `BEH-course-review`.

A **read-only** inspection of one course's public lesson pages: it observes their structure, evaluates it
against a **declarative course-family profile**, and records typed Polish findings and targeted questions.
It writes **no course file**, and it verifies that fact by hashing every course artifact before the run
and re-hashing after (`course_files_written` is always empty). It is the Course Review scope of the
one-family / two-scope Format and Course Consistency family (`docs/format-consistency-model.md` §1a); the
portfolio scope is a separate behavior (`curriculum-sweep.md`).

Accessibility Readiness (`accessibility-readiness.md`) is a **sibling** family, not a third scope of this
one: it reuses the same Polish machinery — page extraction, the findings ledger, the report spine, the
boundary core — under its **own** doctrine control, and a selection for its profile kind
(`artifact_accessibility_profile`) structurally cannot resolve this one's (`course_family_page_anatomy`), so
neither family's expectations can ever authorize the other's.

## Governing records

`docs/format-consistency-model.md`; `controls/policy/polish_format_consistency.yml`;
`runbooks/polish/polish_format_consistency.yml`; `contracts/polish/polish_format_consistency_operation.yml`,
`contracts/polish/polish_structural_observation.yml`, `contracts/authoring/course_family_page_profile.yml`;
`checks/polish/course_family_page_profile.yml`.

## The four layers (never collapsed)

`extraction → structural observation → profile evaluation → findings`, each a distinct symbol boundary:

- **Extraction / observation** — `observe` / `observe_file` in `scripts/polish_page_anatomy.py` record
  title sources, headings (level, observed + deterministically normalized label, anchor, order, line),
  page features, and shape. `is_private_path` refuses to open a private-marked path (case-insensitively);
  `observation_private_leaks` catches a private path or field name inside an observation.
- **Evaluation** — `evaluate_page`, `resolve_variant`, `bind_roles`, `effective_posture`,
  `decided_posture`, `_grounded` in `scripts/polish_profile_eval.py` produce one typed outcome per
  expectation; `profile_authority_escalations` refuses a profile that tries to authorize itself (statically
  by the check and again at runtime before any evaluation).
- **Findings** — `FormatConsistencyOperation.inspect` in `scripts/polish_format_consistency.py` turns only
  `probable_inconsistency` / `human_decision_needed` / `insufficient_evidence` outcomes into findings;
  everything else is preserved as negative evidence.

## Entry points

- Operator: `polish_cli.py open --spec <format_consistency_operation.yml>` (`cmd_open` →
  `_open_format_consistency`), then `inspect`, `findings`, `questions`, `answer`, `report --level
  normal|detailed|audit`, and later `handoff` / `closure` / `reinspect`.
- Library: `FormatConsistencyOperation.open` / `.from_workspace` / `.inspect`.
- Validation: `python scripts/validate_v3_format_consistency.py`;
  `scripts/check_course_family_page_profile.py --self-test`.

## Reads · writes · state effects

- **Reads:** the operation spec + selected profile; the staged read-only `working/` copy of the corpus.
- **Writes (never a course file):** the durable `_state/<run>` Polish workspace, findings ledger
  (`ledger_mode: inspection`), one `observations/*.yml` per artifact + `evaluation_summary.yml`, and the
  run report; on later steps, `finding_closures.yml` and `check_result_trace.yml`.
- **State effects:** creates/refines findings keyed by stable `finding_identity` (re-inspection refines,
  never duplicates, and marks not-reproduced findings); raises one course-level finding + one
  `awaiting_human` question per still-unresolved profile decision (a resumed session does not re-ask);
  records preserved negative evidence and posture downgrades. No course/proof/release state transition.

## Checks · fixtures · validation paths

- **Checks:** `check:course_family_page_profile`, `check:polish_workspace_structure`,
  `check:polish_findings_ledger`, `check:run_report_structure`; on recheck the read-only integrity guards.
- **Fixtures:** `examples/format_consistency/synthetic_family_b/` (the synthetic end-to-end acceptance
  corpus); `examples/format_consistency/itx_page_anatomy/` (the **real** Integral Transforms read-only
  acceptance spec; its artifact root is a sibling course tree **outside the repo**);
  `template_profiles/course_family_page_anatomy.reading_guide_unit_note.yml` and
  `…synthetic_contrast_family.yml`; `examples/course_family_profile_fixtures/decisions/contrast_family_decision.yml`
  (the independent human decision that grounds the contrast family's requireds — delete or stale it and
  every profile-only expectation returns to advisory); the 27 `*.bad.yml` profile fixtures.
- **Validators:** `validate_v3_format_consistency.py` (**21 positive + 23 negative** cases over the generic
  engine, including the read-only acceptance runs) plus `check_course_family_page_profile.py --self-test`
  (every canonical profile accepted; 27 bad fixtures each rejected for its own defect).

## Alternate (fail-closed) paths

`preview` / `approve` / `apply` all raise `FormatConsistencyError` via `_refuse_write` — this entry type
has no writable scope and no write-authorization path. A spec carrying any `FORBIDDEN_SPEC_FIELDS`
(writable scope, write authorization, proof id, course identity, profile decisions/posture/approval,
selection) is refused, not ignored. An unresolvable/ambiguous variant → `insufficient_evidence`; a heading
matching two roles → `insufficient_evidence`, never silently assigned; a page self-selecting a relaxing
variant → refused and recorded, falling back to the non-relaxing default; an ungrounded `required` → downgraded
to advisory with a recorded reason; a non-binding profile decision → rejected and disclosed; any course
artifact changed during the run → `_assert_course_untouched` raises (this operation has no writer).

## Known limitations

- **Structural page/format anatomy only. Evidence, not certification** — it certifies no pedagogy,
  mathematical/statistical correctness, accessibility conformance, source legality, or release readiness.
- Only one analyzer exists in this tranche (`KNOWN_ANALYZERS = ('page_anatomy',)`); another named analyzer
  is refused. `TEMPLATE_KIND` is fixed to `course_family_page_anatomy`.
- The real Integral Transforms acceptance run is **conditional**: its artifact root is a sibling course
  tree outside the repo, so those cases (P13, P19, P20, P21) are **skipped** in a cold export, where only
  `synthetic_family_b` exercises the full open → inspect → report path.
- By design, no independent human decision for this review is recorded for the Integral Transforms
  profile (renamed on 2026-07-30 to the reading-guide unit note profile; the authoring ratification its
  `selection_decision_ref` names is not read by the review engine), so its profile-only `required` roles
  stay advisory in that case; the only grounded-required acceptance is the
  synthetic contrast family, grounded by an external decision file.
- Repairing anything found is a **separate, separately-authorized** owner-scoped operation
  (`prepare-apply.md`).
