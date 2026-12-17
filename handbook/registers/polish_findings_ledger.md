# Register: `polish_findings_ledger` — `REG-polish_findings_ledger`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `REG-polish_findings_ledger`. Record shape:
> `contracts/polish/polish_findings_ledger.yml`. Shape check: `scripts/check_polish_findings_ledger.py`.

The durable per-workspace ledger of Polish findings — each with evidence, tool family, `finding_class`,
decision authority, priority, a single workflow `disposition`, `disposition_reason`, human answers, linked
`change_batch_refs`, and append-only recheck history — plus the **no-change ledger** of preserved
negative / no-change evidence. Deferred and not-reproduced findings are **never silently lost**.

## Initialization

`init_workspace` (`scripts/polish_workbench.py`) builds the ledger dict (`ledger_id`, `workspace_ref`,
empty `findings`, `original_finding_ids`, `no_change_ledger`) beside the workspace. (`_run_dir` in
`scripts/check_polish_reinspection_link.py` is a test helper that dumps a minimal inspection-mode ledger
skeleton.)

## Readers

`load_ledger`, `get_finding`, `open_workspace`, `verify_coherence` (`scripts/polish_workbench.py`);
`validate` (`scripts/check_polish_findings_ledger.py`); the format-consistency operation's no-change-ledger
reads; the proof validators (`cfl.validate` over the committed `produced/findings_ledger.yml` for proofs 2
and 3, and over a regenerated copy in each validator's own validation world); and the reinspection
validator (over the new run's ledger).

## Writers

`create_finding`, `transition_finding`, `record_human_answer`, `ask_question`,
`refresh_finding_evidence`, `mark_findings_not_reproduced`, `finalize_inspection`,
`finalize_corpus_inspection`, `save_ledger` (`scripts/polish_workbench.py`);
`FormatConsistencyOperation` (`finalize_corpus_inspection` + `save_ledger`) in
`scripts/polish_format_consistency.py`; `AccessibilityReadinessOperation` (same two, plus `ask_question` for
each assisted review) in `scripts/polish_accessibility_readiness.py`.

## Clearing / reset

**Append-only in the code path; never cleared.** `recheck_history` and `human_answers` are append-only (a
silent overwrite of an existing answer is refused). Findings are never deleted: `original_finding_ids` pins
the discovered set and `verify_coherence` fails closed if an original finding later disappears.
Not-reproduced findings are preserved (negative evidence), never removed. There is no ledger-level reset —
`init_workspace` only creates a fresh empty ledger for a new run directory. `rollback_change_batch` alone
does **not** revert the finding, and `verify_coherence` then flags a resolved finding whose applied batch
was rolled back as incoherent; `rollback_and_reconcile` returns each such finding to `deferred` with a
`disposition_reason`.

## Persistence

`_state/polish/<run>/findings_ledger.yml` (basename `LEDGER`); YAML (`sort_keys=True`, LF).
**Git-ignored** live state. Committed synthetic fixtures under
`examples/polish_proofs/{public_course_repair,polish_discovery_resumption,ap_polish_proof_2}/produced/findings_ledger.yml`.

## Invariants

- Every finding carries exactly one `disposition` from the enum `[open, awaiting_human, answered, selected,
  deferred, suppressed, resolved, rejected, routed]`; transitions are constrained to `LEGAL_TRANSITIONS`
  and illegal edges fail closed. The disposition is a workflow position, **never** conflated with
  `gate_status`.
- `finding_class` ∈ `[mechanical, interpretive, correctness_sensitive, assessment_sensitive,
  human_reserved]`.
- Every finding has non-empty evidence and may never lose it.
- A finding is `resolved` **only** with ≥1 applied `change_batch_ref` **and** non-empty recheck evidence;
  an interpretive finding additionally requires a recorded human answer.
- Reason-bearing dispositions (`deferred/suppressed/rejected/routed`) must carry a `disposition_reason`.
- At least one resumable (non-terminal) finding must remain.
- Human answers stay scoped to their named finding — `human_supplied=True`, a non-blank `answered_by`
  (a name is refused when a model token and the shared name matcher both match), the scope names the `finding_id`, is non-broadening, and claims no
  operating/proof/write authority.
- `ledger_mode` is optional (absent → repair). An **inspection-mode** ledger is held to the stronger
  property that **no finding carries a `change_batch_ref` and none is resolved** (an inspection has no
  writer).

## Known drift (recorded, not resolved)

The contract lists `linked_change_groups` as a record field, but the runtime only initializes it to `[]`
and no writer populates it. Conversely `original_finding_ids` is written and enforced by the runtime but is
not in the contract's `record_fields`. The shape check validates only `findings` + `ledger_mode` and does
not assert the presence of `inspected_artifact_set`, `no_change_ledger`, or `linked_change_groups`; those
are exercised only via `polish_workbench` + `verify_coherence`.
