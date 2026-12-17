# Intake Model — curriculum-agent-v3

> The **Authoring front door**: how a run reads a course brief and **diagnoses** it into a provisional
> charter, derived course model, production strategy, and source authority map. Migrated (port_with_rewrite)
> from frozen v2 `docs/intake-user-guide.md` + the `contracts/intake/*` records. **Intake is diagnosis, not
> production** — and in v3 it is an **active bounded diagnostic runbook** (the
> [`runbook:intake:intake_diagnose`](../runbooks/intake/intake_diagnose.yml) is `runnable: true`; it writes
> only the private intake records defined here). Repairing an existing artifact uses the **Polish Toolkit**
> ([`polish-model.md`](polish-model.md)), not a new intake.

## 1. The front door and its one hard requirement

A run enters through a **course brief** ([`contract:course_brief`](../contracts/intake/course_brief.yml)):
human-supplied material — a syllabus (or syllabus-like artifact), the request, a materials inventory
(listed by path/role only — *map, don't mine*), context/constraints/unknowns, source-access limits, and the
authorization a human granted. The **one hard requirement** to begin diagnostic intake is a **syllabus-like
artifact**; its absence is a hard blocker. Everything else is ideal-not-required.

## 2. Diagnosis, not production

The bounded `authoring_cli.py execute` command accepts intake only through an explicit `intake_brief` in an
[`authoring_execution_request`](../contracts/authoring/authoring_execution_request.yml). The brief must itself
be a valid `contract:course_brief`; the command does not search a course tree, infer a syllabus from a title or
outcomes, mine sources, or invent charter confirmation. An intake-only operation set requires explicit
`diagnose` authorization. When intake is deliberately combined with draft Authoring operations, the overall
request is draft-authorized while the separately resolved intake operation remains a diagnosis, not an
authority upgrade.

`intake_diagnose` writes these private records below the new generated course root:

| Record | Role | Runtime path |
|---|---|---|
| supplied `contract:course_brief` copy | exact intake evidence supplied to this bounded run | `_state/intake/course_brief.yml` |
| [`contract:course_charter`](../contracts/intake/course_charter.yml) | the governing narrative (provisional until a human confirms it) | `_state/intake/course_charter.yml` |
| [`contract:derived_course_model`](../contracts/intake/derived_course_model.yml) | a machine-checkable coherence compression (regenerable) | `_state/intake/derived_course_model.yml` |
| [`contract:production_strategy`](../contracts/intake/production_strategy.yml) | an analyzed paragraph + first safe slice + confidence | `_state/intake/production_strategy.yml` |
| [`contract:source_authority_map`](../contracts/intake/source_authority_map.yml) | per-source role + license + allowed operations | `_state/intake/source_authority_map.yml` |

It also retains the selected control set and resolved run plan at
`_state/resolution/intake_diagnose/`, and a six-section report at
`_state/run_reports/intake_diagnose.md`. Diagnosis may summarize, flag gaps, and propose next steps. The
intake operation itself **creates no course page, assessment item, render, or public artifact**, and promotes
nothing; pages can arise only from separately selected draft Authoring operations in the same bounded request.

## 3. The invariants Intake preserves

- **A syllabus-like artifact is required** to start; its absence is a hard blocker.
- **Sparse information becomes explicit unknowns and targeted questions** — gaps are recorded as `unknown`
  and raised as questions, never invented or silently resolved. Sparse input is fine for *diagnosis*.
- **Authorization is supplied by the human and never inferred** or self-escalated from the brief (a brief's
  `production_authorized` is always false; only a human-confirmed charter authorizes production).
- **The narrative charter governs derived records on conflict** ([[control-floor]] `policy:narrative_charter_wins`):
  a charter↔model contradiction is the **derived artifact's** error, recompiled to match the charter — the
  charter is never edited to fit a model. Low/unknown-confidence strategy raises a **question**, not a
  guessed label.
- **Production remains blocked until a human confirms the charter** with sufficient authorization
  (`human_confirmed_authority_status: human_confirmed`). A provisional charter supports diagnosis only.

## 4. Human-reserved at the front door

Sealing a syllabus, charter confirmation, the production/release authorization + IP decision, source-license
confirmation, and the public/private/LMS boundary call are all **human-reserved** (see
[`authority-model.md`](authority-model.md) §3). Intake **prepares** them; it never finalizes them.

## 5. Historical semantic-tranche statement and current bounded runtime

The earlier semantic-only tranche statement that there was "No Intake production engine" was accurate at the
time it was recorded. It is historical evidence, not the current operational classification. The current source
of truth is [`operational-migration-status.yml`](../migration/operational-migration-status.yml):
`intake_diagnose` is a bounded `autonomous_executor`, while `runnable: true` elsewhere still needs its own
execution classification.

The implemented intake vertical is deliberately narrow. It accepts only explicit request/brief data, creates
private structured records under an explicit new target root, writes resolver and report evidence, and makes no
human confirmation, source-rights, correctness, accessibility, promotion, deployment, LMS, or release claim.
It does not perform generalized source ingestion or inspect real course/private material on its own. The
runtime validator uses deterministic synthetic fixtures; its coverage is execution/boundary evidence, not a
real-course or human-decision proof. Rendering is a separate Authoring command that accepts only a generated
draft course candidate and currently refuses code execution.
