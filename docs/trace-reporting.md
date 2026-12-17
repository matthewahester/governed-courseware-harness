# Trace & reporting — curriculum-agent-v3

> **Trace reporting prevents governance theater and homes the run report + trace shapes in v3.** A control
> counts as *used* only when it is selected → resolved → invoked → traced → checked → reported. This file
> is the v3 canonical home for the reporting/trace spine; the record shapes live in
> [`../contracts/shared/`](../contracts/shared/) and are checked from v3 (never from frozen v2).

## The chain

```text
canonical record  →  registry entry  →  selected reference  →  (resolution — Tranche 2, not built)
  →  runbook step / contract invocation  →  artifact trace or decision record
  →  check result or reviewer finding  →  run report status
```

A reference claimed as applied without this chain is theatrical and is reported as such. `check:semantic_coverage`
enforces that every active/pilot runbook's `produces` / `governed_by` / `checks` references resolve to a
**v3** canonical record — never to a v2-only one.

## The three shapes (v3 records)

- **`contract:run_report`** — the honest end-of-run account, with **six separated sections**: run identity ·
  changed files · unresolved issues · warnings · gates · human-reserved decisions. Kept separate, never
  blurred; a draft is never reported release-ready. Governed by `check:run_report_structure`.
- **`contract:check_result_trace`** — every check/recheck result + the **conformance evidence** a Polish
  operation produces (each entry: `check_id`, `input_artifacts`, a typed `gate_status`). Conformance evidence
  **rides this trace** — there is no separate conformance record. Governed by `check:trace_evidence_structure`.
- **`contract:human_decision_trace`** — each **human-reserved decision** as its own trace, keeping prepared
  evidence distinct from a human verdict. A missing human decision stays `ready_for_human_review` or
  `blocked`, **never** `passed_automated`; `passed_by_human` requires a `decision_maker`. Governed by
  `check:trace_evidence_structure`.

## Reused typed vocabularies (no new ladder)

Statuses use the single `gate_status` vocabulary ([`vocabulary.md`](vocabulary.md)); the Polish workflow
enums (`finding_disposition`, `change_batch_lifecycle`) track *process position* and are never conflated
with `gate_status`. **Automation prepares; humans certify** — a `passed_automated`/recheck result never
reads as released, published, accessible, verified-correct, or sealed.

**One line:** every v3 run/pilot operation ends in a governed, six-section run report and rides a governed
check-result + human-decision trace — all homed and checked in v3.
