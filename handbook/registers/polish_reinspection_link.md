# Register: `polish_reinspection_link` — `REG-polish_reinspection_link`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `REG-polish_reinspection_link`. Record shape:
> `contracts/polish/polish_reinspection_link.yml`. Shape check: `scripts/check_polish_reinspection_link.py`.

The canonical durable record in a **new** read-only reinspection run that **binds** it to the **historical**
operation it carries forward after that operation's governing controls were revised (superseded). It states
what moved, that the historical operation was left byte-unchanged, that the live artifact basis was re-read
not inherited, and per-decision whether each prior human answer still binds or is preserved as reopened
historical context. It carries `historical.authorization_recorded` as **history only** plus an all-false
five-key `grants` block, and confers **no authority of any kind**. A named append-only
`reinspection_index.yml` maps historical → reinspection but is a **lookup, never authority**: every entry is
re-verified against the canonical link on read.

## Initialization

`build_link` (`scripts/polish_supersession.py`) assembles the in-memory record. `reinspect`
(`scripts/polish_reinspect.py`) first persists it via `wb.dump_yaml(link, …)` into the new run directory.
`load_index` (`scripts/polish_supersession.py`) materializes the companion append-only index scaffold when
absent.

## Readers

`link_problems`, `index_problems`, `linked_reinspections`, `historical_contrast`, `contrast_lines`
(`scripts/polish_supersession.py`); `_prev_link_digest` (`scripts/polish_reinspect.py`);
`reinspection_contrast` (`scripts/polish_format_consistency.py`, `scripts/polish_curriculum_sweep.py`);
`validate` / `validate_index` / `self_test` (`scripts/check_polish_reinspection_link.py`); the reinspection
validator (`scripts/validate_v3_reinspection.py`).

## Writers

`build_link`, `append_index` (`scripts/polish_supersession.py`); `reinspect`
(`scripts/polish_reinspect.py`).

## Clearing / reset

**Append-only; never cleared.** Written once, into a new run directory; nothing edits an existing link.
`reinspect()` refuses if the target generation run already exists (raising, pointing at the existing link) —
no overwrite, no rollback. The companion `reinspection_index.yml` is strictly append-only (`append_index`
chains each entry to its predecessor's `entry_digest` and refuses to extend an index that does not verify);
`index_problems` re-walks the whole chain **unconditionally**, including an index of one, so a
truncation-to-final-entry is detected. Immutability of the referenced history is actively enforced —
`link_problems` re-hashes `historical.evidence_digest` on every read and `reinspect()` takes a
whole-directory before/after digest of the historical run, raising if a single byte changed. A hand-edit is
self-defeating: `link_digest` stops recomputing.

## Persistence

Link: `_state/polish/<historical_run>_r<generation>/reinspection_link.yml` (`LINK_FILE`). Named index:
`_state/polish/reinspection_index.yml` (`INDEX_FILE`, at the state root). **Git-ignored** live state; live
instances exist for the two real reinspections (`…_r2`). **No committed fixtures** — a link is a statement
about two real run directories, so the shape check's `--self-test` builds its own synthetic two-run world in
a temp dir.

## Invariants

- `schema_type == 'polish_reinspection_link'`.
- **Binds, never grants:** the `grants` block has exactly the five keys (`write_authorization`,
  `private_content`, `release_authority`, `operating_authorization`, `inherited_authorization`) and every
  one is `False`; `FORBIDDEN_LINK_FIELDS` (write-authorization ref, writable scope, private-content grants,
  proof id, `authorization_inherited`, `control_overrides`, `repin`, `reactivate`) are **refused**, not
  ignored.
- `supersession.state` must be `superseded` — `current` / `tampered` / `malformed` / `unsupported` are all
  refused (only a superseded plan may be carried forward).
- `generation` is an int ≥ 2; generation 2 must have `prev_link_digest = None` (a first reinspection may not
  claim a predecessor); generation > 2 must chain via `prev_link_digest`.
- `link_digest` recomputes; `link_id` is derived `RIL-<digest[:12]>`, never human-typed.
- **New identity:** historical and current name **different** run directories (compared via
  `os.path.normpath`) **and** different `operation_id`s (plain equality) — a reinspection is a new internal
  operation, not a second run of the old one.
- **Same entry type:** both sides carry the same `entry_type`, and it must be one the reinspection adapter
  registry accepts — currently exactly two (`format_consistency_operation`, `curriculum_sweep_operation`,
  the keys of `ADAPTERS` in `scripts/polish_reinspect.py`). Write-capable operations are never carried, and
  the entry type is never converted. A read-only inspection family that is **not** in that registry cannot be
  carried forward at all: `accessibility_readiness_operation` is deliberately absent, so a superseded
  accessibility run is not resumable and a fresh operation identity is required
  (`../behaviors/accessibility-readiness.md`).
- **Historical operation unchanged:** the historical side records an `evidence_digest` (over the evidence
  files/dirs, deliberately excluding the append-only session log and regenerable views), re-hashed on every
  read; `reinspect()` additionally proves via a whole-byte before/after digest that it wrote nothing into
  the historical run.
- `historical.authorization_recorded` is history only and never inherited; the reinspection's authorization
  is re-read from its own operation spec (`grants.inherited_authorization` is `False`).
- **Decision carry:** each `decision_carry` row's `carried_as` is `binding` (no `basis_failures`) or
  `historical_context` (≥1 `basis_failure`); an answer binds only when its complete authority basis is
  exactly valid.
- **Artifact basis** records `re_established=True` with the live corpus re-read by the ordinary current
  analyzer (not inherited from the historical staging copy).
- **Index is a lookup, never authority** — `linked_reinspections` re-verifies every entry against the
  canonical link (`link_problems` + matching digest + matching historical run) before believing it,
  returning non-verifying entries as **invalid** rather than following them.
