# Bounded run resolver — curriculum-agent-v3

> The resolver turns ONE explicitly requested operation into a version-pinned **selected control set** and
> a **resolved run plan**, resolving only from v3 canonical records + registry entries, and failing loud on
> anything it cannot satisfy. It is **bounded and explicit**: no charter inference, course-family routing,
> source-registry resolution, or universal planning framework. It expands only declared canonical
> control-profile inheritance; a profile never routes a course or grants authority.

## Inputs (a resolution request)

`requested_runbook` · `control_profile` · `selected_controls` (ids, optionally `@version`) ·
`template_profile_selection` (each: `template_profile` id, `expected_kind`, `expected_surface`) ·
`operation` (`lane`, `authorization`, `target_surface`, `owner`). When the selected runbook declares
`required_template_profiles`, the selection must fill exactly those `{template_kind, surface}` slots; the
request selects the canonical profile id for each slot. Optional test-injection fields (`control_overrides`,
`state_claim`) exist only to exercise fail-closed guards.

## Outputs

- **`contract:selected_control_set`** — the pinned controls (`ref`, `resolved_version`, `canonical_path`).
- **`contract:resolved_run_plan`** — the pinned runbook, required contracts + checks, selected template
  profiles (kind + surface + version), lane/authorization/target-surface/owner, and **trace obligations**
  (the selected controls + templates + checks that MUST appear in the trace/report evidence).

Every resolved object points to a **real v3 canonical record at a pinned version**; there is **no** import
of any v2 record.

## Template-profile consumption

Resolution records a selected template; it does **not** prove that an executor used it. A production
consumer that materially shapes output from a selected profile must emit
`contract:template_profile_application`: the pinned ref/version/path and digest, only the named
artifact-shape fields it consumed, and the bounded output paths those fields shaped. The shared structural
check rejects using this evidence to customize authority, boundaries, release, correctness, source,
security, private-content/projection, delivery, or LMS behavior. The vertical-specific runtime still proves
its own exact plan-to-output mapping.

## Resolution order (bounded)

runbook → operation compatibility (lane/owner/target-surface; authorization not raised above the runbook
grant; never `release`) → runbook-required controls selected directly or through the expanded control profile →
selected controls (pin + conflicts) →
required contracts + checks (from the runbook) → template profiles (kind + surface + authority-safety +
no duplicate kind; exact required-slot matching when declared) → build the selected control set + resolved
run plan → verify every selected control + template appears in the trace obligations.

**Owner and surface are orthogonal (lane-bound runs).** A lane declares a **set** of permitted surfaces, not
one: `authoring` → `public` · `private`; `assessment_production` → `private`; and **`lms` is permitted to no
lane**, because release and LMS publication are human-reserved. The map is default-deny — an unknown lane or
an unpermitted surface fails closed — and it lives once, in the shared boundary core
(`_boundary_terms.LANE_PERMITTED_SURFACES`), so the resolver and the write engine cannot drift into two
copies as they previously had. This **corrects** an earlier 1:1 binding that made *not student-facing* imply
*assessment-owned*; it is not a widening of the boundary, which has always placed "Authoring/AP planning" on
the private surface ([`boundary-model.md`](boundary-model.md) §1). What keeps the lanes apart on a shared
surface is path, grant, and the authorization floor ([`run-model.md`](run-model.md) §3a) — never the surface
map alone.

**Lane-less runs (read-only inspections).** A run with `lane: none` (`owner: none`) is a read-only Polish
inspection ([`run-model.md`](run-model.md) §§2,5). It has no owner and no owner-scoped write, so the
owner→surface binding is not enforced; its **output** `target_surface` MUST be **`private`** (findings/state
under `_state/`) — a lane-less run may not declare a `public`/`lms` output surface, which would imply a write
path it does not have. A selected profile's `surface` is its **inspected (read)** surface: for a lane-bound
run it must equal the operation `target_surface`; for a lane-less run the inspected surface is **decoupled**
from the private output surface and is validated only against the selection's `expected_surface`. Every
lane-bound compatibility rule is unchanged.

## Fails closed on

unknown or unversioned id · registry/canonical-record disagreement · missing runbook/contract/check
dependency · duplicate or conflicting template kind · template kind or target-surface mismatch ·
authority-unsafe template or attempted control override · deprecated/retired lifecycle misuse · unresolved
control conflict · a human-reserved decision lowered to automated · state attempting to raise authorization
· lane/authorization/owner/target-surface incompatibility · selection of a deferred/non-runnable runbook ·
a missing required template-profile slot · a selected template outside a declared runbook slot · a selected
control-profile removal attempt · a selected control or template omitted from trace/report evidence.

## Where it is homed

`scripts/polish_resolver.py` (the deterministic resolver + its `--self-test`, which is the executable for
`check:run_resolution`). It introduces **no new readiness/status ladder** — statuses reuse `gate_status`
([`vocabulary.md`](vocabulary.md)). **One line:** one explicit request → one pinned selected control set +
resolved run plan, resolved only from v3, failing loud on anything unsafe.
