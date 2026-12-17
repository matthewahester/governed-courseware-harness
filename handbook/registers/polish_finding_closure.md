# Register: `polish_finding_closure` — `REG-polish_finding_closure`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `REG-polish_finding_closure`. Record shape:
> `contracts/polish/polish_finding_closure.yml`. Shape check: `scripts/check_polish_repair_closure.py`.

The reconciled **current** verification disposition for one finding (one record per finding identity),
produced by the single canonical derivation `reconcile_closure` from the handoff + applied batch +
append-only recheck episode ledger + live artifact + analyzer observation, and persisted as one entry in the
`closures:` list of `finding_closures.yml`. Every consumer reads this one derivation; the reports differ
only in how much of it they display.

## Initialization

`reconcile_closure` (`scripts/polish_closure.py`) is **the** canonical derivation (its nested `_result`
assembles the record + `closure_digest`). `reconcile_closures`
(`scripts/polish_format_consistency.py`) first **persists** the record to disk (iterating the ledger,
calling `pc.reconcile_closure` per finding). `reconcile_many` (`scripts/polish_closure.py`) is the batch
initializer that keeps **one** closure per finding identity.

## Readers

`closure_problems`, `reconcile_closure` (reads `previous_closure` for the `prev_ok` gate and history
inheritance) (`scripts/polish_closure.py`); `cmd_closure` (`scripts/polish_cli.py`); `reconcile_closures`
+ the detailed/audit report projections (`scripts/polish_format_consistency.py`); `validate_closure` +
`validate` (`scripts/check_polish_repair_closure.py`); the closure behavioral tests
(`scripts/validate_v3_closure.py`).

## Writers

`reconcile_closure` (builds the record + `closure_digest`), `reconcile_many` (`scripts/polish_closure.py`);
`reconcile_closures` (persists the `closures:` container) (`scripts/polish_format_consistency.py`).

## Clearing / reset

The `finding_closures.yml` **container file is not append-only** — `reconcile_closures` rewrites it whole
each run. **Per-record history is preserved / append-only**, never overwritten by a later reading:
`closure_history` accumulates every prior reading in order; `original_observation` is retained across every
reconciliation; `historical_verified_closure` preserves the fact of any past `verified_closed` across all
later readings. No delete/rollback of records — one closure per finding identity is refreshed in place; a
closure that no longer holds transitions to `closure_invalidated` (never erased), so a regression stays
distinguishable from a repair that never worked. **The only path that drops prior history:** a
`previous_closure` that fails `closure_problems` (bad digest / wrong schema / ungoverned disposition) or
names a different finding is not carried forward — its history is discarded with a recorded reason, guarding
against a poisoned prior record.

## Persistence

`<run>/finding_closures.yml` (canonically `_state/polish/<run>/`) — a container mapping `{closures: [...],
note: ...}`; YAML (`sort_keys=True`, LF). **Git-ignored** live state. Committed synthetic fixtures:
`examples/polish_closure_fixtures/closure_good.yml` and the `closure_*.bad.yml` corpus (drops history,
edited digest, no required checks, ungoverned disposition, without batch, without receipt).

## Invariants

- `protocol_version` must be the current supported version (`closure_problems` via `protocol_problem`
  refuses a missing, historical `0.1.0`, or unsupported one); the contract's canonical `version` (0.2.0) is
  distinct from the instance's `protocol_version` (also 0.2.0).
- Required fields: `schema_type == 'polish_finding_closure'`, `protocol_version`, `finding_ref`,
  `current_disposition`, `reasons`, `original_observation`, `required_checks`, `receipts`, `closure_digest`.
  `validate_closure` additionally hard-requires `original_observation` ("the finding's history must survive
  its closure").
- `current_disposition` ∈ the six governed values (`verified_closed`, `repair_applied_unverified`,
  `verification_incomplete`, `reproduced_after_repair`, `closure_invalidated`, `not_closed`).
- `closure_digest` recomputes on load; a mismatch means the record was edited and it is not evidence.
- **`verified_closed` requires all five** and is never claimed from the write succeeding: a binding
  handoff; an applied/rechecked change batch; an executed, passing, still-valid receipt for **every**
  required check in the governing episode; the live artifact still holding the approved bytes; and the
  originating analyzer's current observation agreeing. Any shortfall drops to the honest lesser disposition
  with a recorded reason.
- `repair_applied_unverified` and `verification_incomplete` are **disjoint** on the axis "did verification
  return an answer?"; a `not_applicable` required check never counts as satisfied.
- Dispositions are derived from the **latest applicable** episode by this **one** derivation only; a ledger
  whose chain does not re-walk end-to-end (including a truncated tail) yields `closure_invalidated` (chain
  verification is unconditional).
- One closure per finding identity (`reconcile_many` dedups on `finding_id`).
- `required_checks` resolve only through the in-file `TRUSTED_CHECKS`; `verified_closed` with empty
  `required_checks` is rejected ("nothing was verified").
- **Evidence that prepares a human decision, not a certification** — explicitly not a commit, publication,
  release, or correctness/pedagogy/accessibility/source-legality sign-off.
