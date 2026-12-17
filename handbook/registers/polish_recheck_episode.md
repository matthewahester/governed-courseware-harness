# Register: `polish_recheck_episode` — `REG-polish_recheck_episode`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `REG-polish_recheck_episode`. Record shape:
> `contracts/polish/polish_recheck_episode.yml`. Shape check: `scripts/check_polish_repair_closure.py`.

One dispatch of a repair's required checks at one point in time against one stated **basis**. Episodes
accumulate in an **append-only, digest-chained** ledger where a later episode supersedes an earlier one by
sequence and none is ever edited or removed. Closure reads exactly the latest episode that still applies and
reports the rest as superseded / stale with reasons. This record is why a repair that **failed once and then
held** and a repair that **held once and then broke** stay distinguishable on disk.

## Initialization

`build_episode` (`scripts/polish_closure.py`) is the canonical constructor (wraps one dispatch's receipts;
stamps `schema_type = polish_recheck_episode`, protocol version, `episode_seq`, `prev_episode_digest`,
`episode_digest`). `episode_basis` builds the falsifiable basis sub-record. `_synthetic_episode` wraps a
bare pre-ledger receipt list as episode `0`. `ExternalOperation._append_recheck_episode`
(`scripts/polish_external.py`) is the first on-disk creation.

## Readers

`episode_check_results`, `episode_problems`, `latest_applicable_episode`, `reconcile_closure`,
`verify_ledger_chain` (`scripts/polish_closure.py`); `validate_episode` + `validate`
(`scripts/check_polish_repair_closure.py`); `FormatConsistencyOperation._repair_evidence` and
`.reconcile_closures` (`scripts/polish_format_consistency.py`) read the container `recheck_receipts.yml`.

## Writers

`build_episode`, `append_episode`, `_synthetic_episode` (`scripts/polish_closure.py`);
`ExternalOperation._append_recheck_episode` (`scripts/polish_external.py`).

## Clearing / reset

**Append-only; never cleared, never overwritten.** `append_episode` returns `existing + [episode]` and
never edits, reorders, or drops an entry; a stale episode is superseded by sequence in the *current
reading*, not deleted. **Recorded on failure too** — the rollback that follows a failed recheck reverts the
artifact, not the ledger entry. The only destructive operation is wholesale deletion of the git-ignored run
directory by demonstration/validation harnesses (which assert the path is under `_state/polish/` first) —
that destroys the file, not the append-only contract. The current reading moves via
`latest_applicable_episode` without deletion.

## Persistence

`_state/polish/<run>/recheck_receipts.yml` — a **container** holding `episodes:` (the append-only ledger)
plus a projected `receipts:` list (the flattened receipts of the current governing episode).
**Git-ignored** live state; **no committed produced ledger exists** (the `examples/polish_proofs/**/produced/`
sets carry no `recheck_receipts.yml`). Committed synthetic fixtures:
`examples/polish_closure_fixtures/episode_good.yml` and the `episode_*.bad.yml` corpus (no basis, no
receipts, edited digest, rewound / unchained ledgers).

## Invariants

- `schema_type == 'polish_recheck_episode'`; `protocol_version` is the current supported version
  (`protocol_problem` refuses a missing, historical `0.1.0`, or unsupported one), and the basis
  `live_postimage_sha256` is a valid SHA-256. The append-only ledger integrity this record's checker
  verifies is now named in the check record's declared scope, cross-checked against the executable for
  drift (`check:polish_repair_closure` v0.2.0). `version` (the contract shape version, 0.2.0) is distinct
  from the instance's `protocol_version` (also 0.2.0).
- `episode_seq` is a non-negative integer and **strictly increases** within a ledger (a ledger may not
  rewind).
- `prev_episode_digest` chains to the immediately preceding episode's `episode_digest`; `null` **only** for
  the first episode; the first may not claim a predecessor.
- `basis` carries `handoff_digest`, `repair_batch_ref`, `live_target`, `live_postimage_sha256` (also
  `profile_ref`, `profile_version`). Structural checks assert presence; `episode_problems` matches each
  field against reality **now** — a mismatched `live_postimage_sha256` marks the episode **stale** (retained
  as history, refused as current evidence).
- `receipts` is a non-empty list; within one episode the **worst** receipt per `check_id` governs.
- `episode_digest` recomputes on load; a mismatch means the episode was edited.
- **Appending fails closed** (`append_episode` raises `ClosureError`) on: an existing episode that no longer
  verifies, a non-advancing sequence, a broken chain link, or a head episode claiming a predecessor.
- The chain is **re-walked unconditionally** by `reconcile_closure` via `verify_ledger_chain` — not gated
  on `len > 1` — so a ledger truncated to its tail (whose surviving episode still names a vanished
  predecessor) yields `closure_invalidated`.
- **Across episodes the latest applicable trustworthy episode governs** — a stale pass may not mask a
  current failure, and a stale failure may not veto a current pass.
