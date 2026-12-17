# Bounded resolution — `BEH-bounded-resolution`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `BEH-bounded-resolution`.

The bounded run resolver turns **one** explicitly requested operation into a version-pinned
`contract:selected_control_set` + `contract:resolved_run_plan`, resolving only from v3 canonical records
and the registry, and **failing loud** (`ResolverError`) on anything it cannot satisfy safely. It is
read-only: it reads no `_state` and writes no course or state. The runbook-driven runtimes (authoring,
Assessment Production and Polish) resolve through it, and the same code path is the executable behind
`check:run_resolution`; kernels such as Course Draft pin their own profile records.

## Governing records

- `docs/resolver-contract.md` — the human-facing spec (inputs, outputs, resolution order, fail-closed list).
- `docs/run-model.md`, `docs/authority-model.md` — the run grammar and the operating-authority ladder the
  resolver enforces (authorization is never raised above the runbook grant; never `release`).
- `checks/shared/run_resolution.yml` — the check record; its executable **is** the resolver's `--self-test`.
- `contracts/shared/selected_control_set.yml`, `contracts/shared/resolved_run_plan.yml`,
  `contracts/shared/control_profile.yml` — the output and profile record shapes.
- `control_profiles/base_invariant.yml` — the invariant control floor the resolver must expand and pin.
- `registries/available_foundation.v3.yml` — the double-entry index cross-checked against the canonical
  records; a registry/record disagreement fails all resolution closed.
- `migration/v2-v3-semantic-coverage.yml` — the proof gate the resolver reads (read-only) to authorize a
  proof-gated pilot runbook.

## Entry points

- `python scripts/polish_resolver.py --self-test` — **is** `check:run_resolution`: resolves the authorized
  Proof-1 request (`examples/polish_proofs/public_course_repair/selection_request.yml`) twice, asserts
  determinism, and asserts every required negative fails closed.
- `python scripts/polish_resolver.py --request <path.yml>` — resolve one request file and print the pinned
  selected control set + resolved run plan.
- `resolve(request, cat, reg, root)` — the library entry other validators import (`import polish_resolver`).

## Principal symbols (`scripts/polish_resolver.py` unless noted)

- `resolve` — the bounded resolution order: runbook pin (+ runnable, proof gate, `selection_scope` gate) →
  operation compatibility → control-profile expansion → runbook-required controls → operation-selected
  controls (pin + model-validate) → required contracts/checks → template profiles plus runbook-required
  template slots → invariant floor and profile selections → full-set conflict check → build outputs →
  verify trace obligations.
- `expand_profile`, `_profile_chain` and `_profile_lineage` — the **one bounded** control-profile
  inheritance expansion into the effective profile-selected set: the invariant floor plus ancestor and
  child additions, merged ancestor-to-child, each pinned and source-attributed. Add/tighten-only,
  authority-safe, cycle- and version-checked; any `excludes` entry is refused. `docs/resolver-contract.md`
  now states that the resolver expands only declared canonical control-profile inheritance.
- `invariant_controls` — derives the invariant floor from canonical records carrying `invariant: true`
  (the floor is data-defined, not hard-coded).
- `_pin` — the fail-closed pin of one id (unknown/unversioned/version-mismatch/kind-mismatch/retired/
  registry-disagreement all raise `ResolverError`, and so does a superseded id selected for new work).
- `resolve_template_selection` — template-profile selection: kind match, authority-safety, no
  duplicate/conflicting kind, and a **surface** rule that depends on whether the run has an owner. A
  **lane-bound** run (`authoring` | `assessment_production`) must have the profile's surface equal the
  operation's `target_surface`, and that surface must be one the lane is PERMITTED to target. Owner and
  surface are **orthogonal**: a lane declares a **set** of permitted surfaces
  (`_boundary_terms.LANE_PERMITTED_SURFACES` — `authoring` → `public` · `private`;
  `assessment_production` → `private`; **`lms` for no lane**, since release is human-reserved), default-deny,
  read once from the shared boundary core by both the resolver and the write engine. This replaced a 1:1
  `SURFACE_FOR_LANE` map that made *not student-facing* imply *assessment-owned*. A **lane-less**
  read-only run (`lane: none`, `docs/run-model.md` §§2,5) has no owner and no owner-scoped write, so there is
  no owner→surface binding to enforce: its output surface must be `private` (findings/state under `_state/`),
  and the profile's surface is the **inspected** surface, validated against the selection's
  `expected_surface` and **decoupled** from the output surface. The lane-bound rules are unchanged
  (`lane_less` defaults false), and the write path stays closed for a lane-less run regardless, because
  `polish_engine.enforce_owner_scope` accepts only the two owner lanes.
- `_proof_authorized` — reads `migration/v2-v3-semantic-coverage.yml` `migration_gates` **only** (never
  from state, reports, or fixtures) to authorize a proof-gated runbook.
- `verify_trace_obligations` — the final guard: every selected control and template must appear in the
  plan's trace obligations or it fails closed.
- `validate_control_record` (`scripts/_control_model.py`) — the shared control-model validator the runtime
  guard delegates to, so static-check and runtime enforcement cannot drift.

## Reads · writes · state effects

- **Reads:** the resolution request; v3 canonical records under `controls/ contracts/ runbooks/ checks/
  template_profiles/ control_profiles/`; the registry; the migration proof gate; the shared control-model
  ranks.
- **Writes:** none.
- **State effects:** none. The resolver mutates no `_state` and introduces **no new readiness/status
  ladder** — statuses reuse `gate_status`. The selected control set and resolved run plan are returned
  in-memory.

## Checks · fixtures · validation paths

- **Checks:** `check:run_resolution` (this resolver's `--self-test`); it also relies on `check:control_model`
  (shared validator) and is co-bounded by `check:semantic_coverage` (the proof ceiling).
- **Fixtures:** `examples/polish_proofs/public_course_repair/selection_request.yml`,
  `control_profiles/base_invariant.yml`.
- **Validators that drive it:** `scripts/validate_v3_proofs.py`, `validate_v3_proof2.py`,
  `validate_v3_proof3.py`, `validate_v3_cli.py`, and the canonical `validate_v3_suite.py`.

## Alternate (fail-closed) paths

Each raises `ResolverError`: unknown / unversioned id, requested `@version` ≠ canonical, kind mismatch;
deprecated or retired lifecycle misuse; registry/canonical path disagreement; selection of a
deferred/non-runnable runbook (`runnable: false`); a proof-gated pilot runbook without the matching
`proof_id` or with a `proof_id` not authorized in the migration gate; a superseded id selected for new
work; a `selection_scope: synthetic_fixture_only` runbook selected without `legacy_runbook_use:
synthetic_fixture_or_history`, or an unrecognized `selection_scope`; a `target_surface` the lane is not
permitted; a control override that lowers authority; any `excludes` entry in a control profile; a
weakened control level or lowered human-reserved authority; a duplicate/conflicting template kind, a
surface mismatch, or a missing or undeclared runbook template slot; a selected control or template
omitted from the trace obligations.

## Known limitations

- The Proof-1 request selects `control_profile:base_invariant` (`inherits: []`), so its positive case
  walks no ancestor. Eight shipped child profiles inherit the floor. Authoring fixtures resolve the
  authoring weekly-page family, and the three Course Draft baselines are pinned by `_resolve_pin` in the
  Course Draft kernel, not by the resolver; the ancestor refusal guards are exercised only by synthetic
  profiles inside `self_test()`.
- The resolver is deliberately **bounded**: no charter inference, no course-family routing, no
  source-registry resolution, no universal planning framework. It resolves only from v3; it imports no v2
  record.
