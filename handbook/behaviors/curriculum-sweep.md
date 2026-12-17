# Curriculum Sweep — `BEH-curriculum-sweep`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `BEH-curriculum-sweep`.

A single bounded, **read-only** pass over the active courses named in `registries/course_portfolio.v3.yml`.
It resolves each course to an explicit machine-local checkout, verifies its identity by site URL, observes
**only the top-level public shell**, and emits **portfolio-native** findings of six governed kinds plus one
aggregated profile-coverage figure. It **never** writes any course file, opens any private path, or
performs any repair. It is the first vertical of the Curriculum Sweep scope (**Course Shell and Profile
Health**) of the Format and Course Consistency family (`docs/format-consistency-model.md` §1b).

## Governing records

`docs/format-consistency-model.md` §§1a–1b; `controls/policy/polish_format_consistency.yml`;
`runbooks/polish/polish_curriculum_sweep.yml`; `contracts/polish/polish_curriculum_sweep_operation.yml`,
`contracts/polish/course_shell_summary.yml`; `registries/course_portfolio.v3.yml`;
`checks/polish/curriculum_sweep_summary.yml`.

## Principal symbols (`scripts/polish_curriculum_sweep.py` unless noted)

`CurriculumSweepOperation`, `run_sweep`, `evaluate_course`, `analyze_shell`; `load_portfolio_registry`
(registry authority), `load_checkout_bindings` + `verify_course_identity` (identity is not a path — a
per-machine binding is cross-checked against the recorded site URL), `public_input_digest` +
`cache_is_reusable` (the cache basis), `verify_exclusions` (behavioural private-path probing),
`profile_binding_health`, `FINDING_KINDS` + `_finding` (the closed six); `validate_finding_kinds` in
`scripts/check_curriculum_sweep_summary.py`.

## Entry points

- Library: `CurriculumSweepOperation.open(run, root, spec_path, identity=None)`; then `run_sweep`.
- Operator: `polish_cli.py open --spec <curriculum_sweep_operation.yml> --state <run>` (`cmd_open` →
  `_open_curriculum_sweep`, since 2026-12-12) opens or reopens the sweep through the same classmethod and
  prints the resolved runbook, lane, authorization and surface, the registry with its active and excluded
  counts, the readable scope and depth, and authorities with no write authority; then
  `polish_cli.py inspect --state <run>` runs the pass. The reinspection adapter drives `op.run_sweep`.
- Validation: `scripts/check_curriculum_sweep_summary.py --self-test`;
  `python scripts/validate_v3_curriculum_sweep.py`.

## Reads · writes · state effects

- **Reads:** the authoritative portfolio registry (and nothing else — membership is a recorded fact, never
  inferred; frequency is not membership); the per-machine checkout bindings; each resolved course's
  top-level public shell files; per-course `course_shell_summary` caches (with a basis).
- **Writes (never a course/private/LMS file — verified):** workspace-local durable state under the run dir
  only — `summaries/<course_id>.yml` (on recompute), `sweep_state.yml`, the run report, `workspace.yml`,
  and appended session-log events.
- **State effects:** initializes the sweep workspace (`course_ref` is the registry, not a path; one target
  per active course; empty private-content grants); records a per-course cache `reused → recompute`
  transition; writes the durable sweep state (resolutions, findings, `profile_coverage`,
  courses reviewed/unavailable). No gate flip, no finding closure, no repair handoff, no change batch.

## The six finding kinds and the aggregated coverage figure

`source_unavailable`, `shell_unresolved`, `discoverability_gap`, `top_level_link_failure`,
`currentness_conflict`, `profile_binding_invalid` — the complete set; `check:curriculum_sweep_summary`
fails if the engine's set grows. Two things are deliberately **not** findings: ordinary profile absence
(one aggregated coverage figure) and a stale cache (recomputed, not reported).

## Checks · fixtures · validation paths

- **Checks:** `check:curriculum_sweep_summary` (validates the spec, summary, and sweep-state records, and
  the closed finding-kind set).
- **Fixtures:** `examples/curriculum_sweep_fixtures/` (good + 13 `*.bad.yml` — deep-scan, inline course
  list, proof id, writable scope, incomplete/edited/unverified summaries, ungoverned finding kind, wrote a
  course file, …); `examples/curriculum_sweep/portfolio_shell_health/` (the operation spec, `local_checkouts.yml`,
  and selection request).
- **Shipped portfolio (synthetic since 2026-12-12):** `registries/course_portfolio.v3.yml` names three
  made-up active courses on example.org and one made-up excluded development course that binds the
  reading-guide unit-note profile, so the active, excluded and present-binding paths all stay exercised.
  `local_checkouts.yml` binds the three active courses to paths on a made-up workstation; on a machine
  without those paths each active course is reported `source_unavailable`. An installation records its own
  portfolio and bindings, by a human decision, in the same shapes.
- **Validators:** `validate_v3_curriculum_sweep.py` (**7 positive + 17 negative** cases over unique temp
  portfolios; hashes the tracked tree before/after and fails on any byte drift); also driven under
  `validate_v3_reinspection.py`.

## Alternate (fail-closed) paths

Registry absent / wrong type / duplicate `course_id` / escaping path → the sweep **stops** rather than
assemble a partial portfolio. A binding that is missing/malformed → error; an active course with no binding
or a non-existent bound path → reported `source_unavailable` (never skipped). A resolved directory whose
`_quarto.yml` site URL ≠ registry → `shell_unresolved`. Declared exclusions that do not *behaviourally*
reject a probe (a decoy pattern, an empty list, a directory-only glob that cannot match a bare listdir
name) → error. A private-shaped top-level file matching readable scope → refused before any read; if a
private path is nonetheless opened, `analyze_shell` raises and discards the observation. A link/nav href
escaping the checkout → reported UNRESOLVED, never probed outside the tree. `preview` / `approve` / `apply`
/ `create_handoff` → `_no_write` raises unconditionally. `answer` → `cmd_answer` exits 2 naming the entry
type (the sweep has no answer step).

## Known limitations

- **Not built** (doc-declared deferrals, `format-consistency-model.md` §1b): cross-course family agreement
  and review-recency / last-review questions. The scope permits them; this vertical does not implement
  them and nothing authorizes them.
- `decision_refs_digest` is a wired cache-basis field that is always `None` in this vertical (pending the
  deferred profile-decision work).
- **Version-citation drift** (cosmetic): `registries/course_portfolio.v3.yml`'s header comment cites
  `policy:polish_format_consistency v0.2.0` while the governing control is `0.4.0`. The runtime reads
  `CONTROL_VERSION` live from the control record, so the operating basis is correct; only the comment is
  stale.
- **Evidence, not certification** — reading a shell proves reachability, not quality. Portfolio membership
  is a recorded human decision the sweep never validates or infers.
