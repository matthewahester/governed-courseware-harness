# Control Model — curriculum-agent-v3

> The **self-contained** v3 control model: control types, record fields, lifecycle, levels, decision
> authority, selected-control overrides, conflicts/supersession, required traces, and the invariant that
> **automation prepares evidence but never finalizes a human-reserved decision**. Migrated
> (port_with_rewrite) from frozen v2 `docs/controls.md`. It introduces **no new authority** and **no new
> status/readiness ladder** — the level and authority ladders are exactly the v2 ones
> ([`vocabulary.md`](vocabulary.md)). The machine-checkable home is
> [`scripts/_control_model.py`](../scripts/_control_model.py) (the single source of truth) read by
> [`check:control_model`](../checks/shared/control_model.yml) (static conformance) **and** the bounded
> resolver ([`check:run_resolution`](../checks/shared/run_resolution.yml), runtime fail-closed). This doc adds
> nothing the control floor already covers — [`control-floor.md`](control-floor.md) is the invariant subset.

## 1. Retained control types

A **control** is one named, typed obligation or capability a run operates under (`vocabulary.md`). Every
canonical control record's `kind` is one of the retained types:

| Type (`kind`) | Role |
|---|---|
| `policy_control` | a governance/process rule (Polish change envelope, route/disposition, narrative-charter precedence) |
| `boundary_control` | the public/private/LMS boundary ([`boundary-model.md`](boundary-model.md)) |
| `release_control` | the human-reserved release bar |
| `source_authority` | per-source verified role / license / allowed-operations |
| `accessibility_control` | rendered-accessibility review (human-reserved verdict) |
| `correctness_control` | verification-record → key-audit-trail; the math/stat correctness sign-off (**human-reserved**). **Distinct** from `assessment_control` — correctness evidence is never collapsed into assessment-production policy. No instance in v3 yet (the verification substrate is Tranche 5C); the type is retained so a later correctness control has its home. |
| `course_profile` | course-family layout / house-style consistency (advisory) |
| `assessment_control` | assessment-structure-before-lessons sequencing (**not** correctness) |
| `pedagogy_pattern` | advisory pedagogy patterns (worked examples, multiple representations, stats visual argument) |

A `control_profile` is **not** a control type — it is a reusable *selection template* over controls
(`control-floor.md`). The four document-level invariants are **doc-rules**, cited never minted as controls.

## 2. Control record fields + lifecycle

Every control record carries: `id`, `kind` (a retained type), `version` (pinned), `title`, `owner`,
`default_control_level` (§3), `decision_authority` (§4), `provenance` (`v2_source` or `v3_native`), and
optionally `invariant: true` (floor membership). `lifecycle ∈ {active, deferred, retired, deprecated}`
(absent → `active`). A **retired/deprecated** control may never bind a run (the resolver fails closed).

## 3. Control levels (ordinal ladder — reused, no new ladder)

```text
reference · advisory · required_trace · strict_completeness · blocking_gate
```

The level is the control's default weight; it is **not** a readiness tier and never a second `gate_status`.

## 4. Decision authority (ordinal ladder)

```text
automated · reviewer · human_reserved
```

`automated` = the harness may finalize; `reviewer` = a human reviewer judges; `human_reserved` = only a human
may finalize, never lowerable. Types that are **human-reserved by nature** (`release_control`,
`accessibility_control`, `correctness_control`) may never declare `decision_authority: automated`
(the math/stat correctness sign-off is human-reserved — render/lint is never correctness).

## 5. Selected-control overrides, conflicts, supersession

- **Overrides** are **add/tighten-only.** A `selected_control_set` (or a profile `selected_controls` /
  `control_overrides`) may raise a control's level or authority; it may **never lower** a canonical
  `decision_authority`, weaken an invariant's level, or override a canonical control via `settings`. The
  resolver fails closed on each (`control-floor.md` §2.1).
- **Conflicts.** A control may declare `conflicts_with: [other_control]`; if both are selected, the resolver
  fails closed (no silent precedence).
- **Supersession.** A newer control supersedes an older one only by an explicit lifecycle transition
  (`deprecated`/`retired`) on the old record + a registry re-point; a superseded (retired/deprecated) control
  can never resolve. There is no implicit version shadowing — every reference is version-pinned to the single
  canonical record.

## 6. Required observable traces

A control counts as *used* only when it is **selected → resolved → invoked → traced → checked → reported**
(`trace-reporting.md`). The `selected_control_set` echoes each control's `decision_authority`; every selected
control and template must appear in the run report's `trace_obligations` or the resolver fails closed
(`verify_trace_obligations`). A control with no exercised evidence in an operation is reported
`not_applicable` with a recorded reason — never silently dropped.

## 7. Automation prepares evidence; it never finalizes a human-reserved decision

The load-bearing invariant. A check produces **evidence**; a clean check **prepares** a human decision, it
never **certifies** one (`checks_evidence_not_certification`). No control record may assert automated
finalization (`certifies` / `auto_finalize` / `automated_signoff` / … ), and a human-reserved authority may
never be lowered to automated (`human_reserved_not_lowerable`). This is enforced statically per record
(`check:control_model`) and at resolution (`check:run_resolution`), both reading `_control_model.py`.

## 8. Fail-closed enforcement

`check:control_model` (static, over every control + synthetic fixtures) rejects an unknown type, an invalid
level/authority, a missing version/provenance, and an automated-finalization claim. The bounded resolver adds
the **runtime** fail-closed cases: an unknown control type, an invalid level or authority, a
registry/canonical disagreement, a silent override, a lowered human-reserved authority, a missing required
trace, and a profile/setting weakening a canonical control. Both read the same `_control_model.py`, so the
static model and the runtime model cannot drift.
