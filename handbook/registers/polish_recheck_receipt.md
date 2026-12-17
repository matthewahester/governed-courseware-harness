# Register: `polish_recheck_receipt` — `REG-polish_recheck_receipt`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `REG-polish_recheck_receipt`. Record shape:
> `contracts/polish/polish_recheck_receipt.yml`. Shape check: `scripts/check_polish_repair_closure.py`.

Durable, re-derivable evidence that **one** required check actually executed against the **live** artifact
(read from the artifact root, not a `_state` copy), which bytes it saw (`live_postimage_sha256`), whether
it ran (`executed`), and the typed result — auditable and re-checked at closure, **not** cryptographically
unforgeable.

## Initialization

`build_receipt` (`scripts/polish_closure.py`) is the first creation point (stamps
`schema_type = polish_recheck_receipt`, protocol version, and the bindings). Its only caller is
`dispatch_required_checks` (`scripts/polish_closure.py`), which resolves each handoff `required_check`
through `TRUSTED_CHECKS` and executes `entry['impl'](ctx)`.

## Readers

`receipt_problems`, `episode_check_results`, `reconcile_closure` (`scripts/polish_closure.py`);
`validate_receipt` (`scripts/check_polish_repair_closure.py`); the reconcile-closures loader on
`FormatConsistencyOperation.reconcile_closures` (`scripts/polish_format_consistency.py`), which reads
`recheck_receipts.yml`.

## Writers

`build_receipt`, `build_episode`, `append_episode`, `_synthetic_episode` (`scripts/polish_closure.py`);
`ExternalOperation._append_recheck_episode` (`scripts/polish_external.py`) — receipts are wrapped in
episodes and persisted into the append-only episode ledger.

## Clearing / reset

**Append-only; never edited, reordered, or deleted once issued.** `append_episode` enforces append-only at
write time (every prior episode still verifies; `episode_seq` strictly increases; `prev_episode_digest`
chains; the head carries `prev_episode_digest = None`). A **failing** recheck still appends a receipt — the
rollback reverts the live artifact and sandbox, **not** the durable record that the attempt happened. The
pre-ledger design overwrote a single slot; that was replaced precisely because it destroyed the
pass/fail-over-time history. A receipt that goes stale is **superseded by episode sequence**
(`latest_applicable_episode` picks the current governing episode), never cleared.

## Persistence

`_state/polish/<run>/recheck_receipts.yml` (`RECHECK_LEDGER`). Receipts live **nested** under
`episodes[].receipts`; the current governing episode's receipts are **also** projected flat under a
top-level `receipts` key for pre-ledger readers (a projection, not a second source of truth).
**Git-ignored** live state. Committed synthetic fixtures: `examples/polish_closure_fixtures/receipt_good.yml`
and the `receipt_*.bad.yml` / `episode_*.yml` corpus (which embeds receipts).

## Invariants

- **Record shape:** `schema_type`, `protocol_version`, a `check_id` that resolves in the trusted registry,
  `check_impl`, `check_version`, `source_finding_ref`, `source_operation_id`, `handoff_digest`,
  `repair_operation_id`, `repair_batch_ref`, `artifact_root_id`, `live_target`, `live_postimage_sha256`,
  `checked_live_artifact` (must be `True`), `executed` (recorded, never omitted — `false` is stored, not
  dropped), `result ∈ {passed_automated, failed, not_applicable}`, `receipt_digest` (recomputed on load).
- **Live-only evidence:** `build_check_context` reads live bytes from the artifact root (never a `_state`
  copy); a receipt whose `checked_live_artifact` is not `True` is refused (a sandbox result closes
  nothing).
- **Executed is distinct from passed:** a raising check yields `result=failed` with `executed=True`; "ran
  and failed" and "never ran" stay distinguishable.
- **Protocol version + live-hash identity (enforced at all three points):** `protocol_version` must be the
  current supported version (`protocol_problem`) and `live_postimage_sha256` must be a non-null, valid
  SHA-256 — required at **construction** (`build_receipt` refuses when the live artifact is missing/
  unreadable), at **structural validation** (`validate_receipt` presence + format), and at **runtime
  re-derivation** (`receipt_problems`). A missing, malformed, or mismatched live hash cannot produce a valid
  receipt.
- **Runtime re-verification** (`receipt_problems`, fail-closed): stored fields are treated as **claims**
  re-derived against current reality — `check_version` equals the registry's current version (a bump
  invalidates old receipts); `check_impl` matches the registry `__name__`; the handoff/batch/target/profile
  bindings must all still hold; and `live_postimage_sha256` must equal the current live sha or the receipt
  is **stale**.
- **Closure consumption:** only receipts inside the one latest-applicable, chain-verified governing episode
  count; within an episode the **worst** receipt per `check_id` governs; a required check reporting
  `not_applicable` has verified nothing.

## Protocol version (reconciled)

The contract's canonical `version` is now `0.2.0`, distinguished from the `protocol_version` field an
instance carries (the runtime `polish_closure.PROTOCOL_VERSION`, also `0.2.0`). The earlier gap — the
contract listing `live_postimage_sha256` in `required_fields` while the structural check omitted it — is
**closed**: `validate_receipt` now requires a valid `live_postimage_sha256` and the current
`protocol_version`, and the good fixtures carry `0.2.0`. Historical `0.1.0` evidence is preserved as history
and does not re-derive a current `verified_closed`.
