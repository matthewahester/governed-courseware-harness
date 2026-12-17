# Register: `polish_workspace` — `REG-polish_workspace`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `REG-polish_workspace`. Record shape:
> `contracts/polish/polish_workspace.yml`. Shape check: `scripts/check_polish_workspace_structure.py`.

The persistent, resumable Polish workbench for a course (evolves the v2 `course_polish_plan` concept): a
durable YAML record holding target artifacts, selected tools, scope / no-change boundaries / non-goals,
authorization (never `release`), **named** private-content grants, active questions, current focus, and
refs to the ledger / run report / session log. A resumed operation reads it **first** from disk and
re-derives its pinned plan.

## Initialization

`init_workspace` (`scripts/polish_workbench.py`) builds `workspace.yml` from a caller-supplied spec and
writes it via `save_workspace`, alongside an empty findings ledger and baseline. Every operation adapter
calls it: `polish_scenarios.py`, `polish_external.py`, `polish_format_consistency.py`,
`polish_curriculum_sweep.py`, `polish_accessibility_readiness.py`, and `polish_instructor_guide.py`.

## Readers

`load_workspace`, `open_workspace`, `resume`, `verify_coherence` (`scripts/polish_workbench.py`);
`validate` (`scripts/check_polish_workspace_structure.py`). `open_workspace` reconstructs
workspace + ledger + baseline from disk; resumption never falls back to process memory.

## Writers

`init_workspace`, `save_workspace`, `ask_question`, `record_human_answer`, `finalize_inspection`,
`finalize_corpus_inspection`, `append_session` (`scripts/polish_workbench.py`). Updates are in place via
`save_workspace`.

## Clearing / reset

**Never cleared or restarted** — it persists under `_state/polish/` and is updated in place; there is no
reset/truncate path and it never restarts intake. List-valued fields grow monotonically (`active_questions`,
`human_answers`, `run_report_refs`). The **session-log companion** (`session_log.yml`, referenced by
`session_log_ref`) is strictly append-only (`append_session` sets `session = len+1`, never renumbers).
**Rollback does not touch the workspace record** — `rollback_and_reconcile` resets only the ledger
(reverted findings return to `deferred`) and the baseline (`repaired_hash → None`).

## Persistence

`_state/polish/<run>/workspace.yml` (canonical filename `WORKSPACE`); YAML via `dump_yaml`
(`sort_keys=True`, LF newlines). **Git-ignored** live state. Committed synthetic fixtures:
`examples/polish_proofs/{public_course_repair,polish_discovery_resumption,ap_polish_proof_2}/produced/workspace.yml`.

## Invariants

- **Required non-empty fields** (`REQUIRED` in the shape check): `workspace_id`, `course_ref`,
  `target_artifacts`, `selected_tools`, `authorization`, `current_focus`, `findings_ledger_ref`.
- **Authorization complete and never `release`** — `authorization.value` and `.granted_by` required;
  `value != 'release'` (enforced at `init_workspace` and the structural check).
- **Named private-content grant, not inherited** — every `assessment_production` target artifact requires a
  `private_content_grants` entry whose `material_ref` matches and `read_permission == 'granted'` (read ≠
  write). Missing or non-granted fails closed.
- **Session-log companion** (when `session_log_ref` present): the log must exist, have ≥1 session, and be
  append-only + contiguous `1..n`.
- **Resume-first from durable state** — a missing/corrupt/empty record raises `WorkbenchError`.
- **Refuse a moved plan** — `reresolve_and_verify` re-derives the selected control set + run plan from the
  resolver and refuses to resume when the persisted copy differs.
- **Refuse a moved baseline** — `verify_artifact_baseline` re-hashes each target and raises on mismatch.
- **Inspection is read-only** — `finalize_inspection` / `finalize_corpus_inspection` assert every inspected
  artifact is byte-unchanged and pin `original_finding_ids`.

## Known drift (recorded, not resolved)

The contract enumerates record fields (`preferences`, `allowed_scope`, `no_change_boundaries`, `non_goals`,
`run_report_refs`, `active_questions`, `private_content_grants`) that the structural check does **not**
require non-empty; `init_workspace` defaults them. The check enforces only the 7 required fields plus the
authorization / grant / session-log guards — broader field presence is a contract expectation the code does
not structurally verify.
