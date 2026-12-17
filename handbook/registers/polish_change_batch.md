# Register: `polish_change_batch` — `REG-polish_change_batch`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `REG-polish_change_batch`. Record shape:
> `contracts/polish/polish_change_batch.yml`. Shape check: `scripts/check_polish_change_batch.py`.

The owner-scoped, hash-gated Polish **write** record: exactly one `owner_lane` / `target_surface` /
`authorization`, a per-file SHA-256 `baseline_manifest`, a preview required before authorize, a workflow
`lifecycle`, an `application_result` carrying postimage hashes, **bounded** (never repo-wide)
`rollback_info`, focused `required_rechecks` including the boundary guard, and a `conformance_evidence_ref`
(a check trace, not a new persistent record).

## Initialization

`create_change_batch` (`scripts/polish_workbench.py`) is the primary constructor — a one-owner `drafted`
batch from the workspace authorization + the current on-disk preimages of its declared targets. Its
`target_surface` is read from the declared artifacts' surface, not derived from the lane; targets with
more than one surface, or a surface the lane may not target, are refused. The
external repair path builds a declarative batch dict directly (`scripts/polish_external.py`), and
`_live_batch` builds a **distinct** batch (`batch_id = <op>-live`) rooted at the **artifact root** (not
`_state`) with a single manifest entry.

## Readers

`validate_batch`, `owner_scope_ok`, `load_disk_preimages` (`scripts/polish_workbench.py`);
`enforce_owner_scope`, `verify_preimages` (`scripts/polish_engine.py`); `_chk_change_batch` +
`TRUSTED_CHECKS['check:polish_change_batch']` (`scripts/polish_closure.py`); `validate`
(`scripts/check_polish_change_batch.py`).

## Writers

`create_change_batch`, `preview_change_batch`, `apply_change_batch`, `record_rechecks`,
`mark_rollback_available`, `rollback_change_batch`, `rollback_and_reconcile`, `save_change_batch`
(`scripts/polish_workbench.py`); `apply_batch` (the real hash-gated write) and `rollback_batch` (bounded
byte-exact inverse restore) in `scripts/polish_engine.py`.

## Clearing / reset

**Single per-run record** — `save_change_batch` overwrites `_state/polish/<run>/change_batch.yml` (not
append-only; one live batch per run dir). The lifecycle is advanced **in place** through a monotone enum:
`drafted → previewed → applied → rechecked`, or `→ rolled_back`. **Rollback is bounded, never a
repository-wide reset**: `rollback_change_batch` restores this batch's own targets byte-for-byte from
disk-persisted preimages (verifying each restored file's sha256 == recorded `preimage_hash`) and sets
`rollback_info.method = 'inverse_patch'`; `rollback_and_reconcile` additionally returns every resolved
finding that referenced this batch to `deferred` and clears `baseline.repaired_hash`.

## Persistence

`_state/polish/<run>/change_batch.yml`; preimage archives under
`_state/polish/<run>/preimages/<batch_id>/…` and live-write preimages under `…/preimages/<op>-live/`.
**Git-ignored** live state. Committed synthetic fixtures under
`examples/polish_proofs/{public_course_repair,ap_polish_proof_2,polish_discovery_resumption}/produced/change_batch.yml`.

## Invariants

- **Owner-scope:** `owner_lane` is exactly one of `{authoring, assessment_production}`, and
  `lane_may_target(lane, target_surface)` must hold (authoring: public or private; AP: private; no lane
  may target `lms`) or it fails closed.
- **Authorization:** `.value` and `.granted_by` required; `value != 'release'`; an AP batch requires a
  named `authorization.private_content_grant_ref`.
- **Baseline manifest** non-empty; every entry has a `target_file`, a valid `preimage_hash`
  (`^[0-9a-f]{64}$`), a non-null size, and `owner == lane` (a cross-owner manifest is refused).
- **Path boundary:** on any authoring batch, public or private surface, no manifest target or written
  file may be a private/AP path (`PRIVATE_MARKERS`: `_key.`, `/holds/`, `/assessment_production/`,
  `_secure`, `/lms/`); `enforce_owner_scope` also applies the shared boundary lexicon (`path_leaks`).
- **Preview required** before authorize/apply.
- **Apply is hash-gated:** the current on-disk sha256 of each target must equal its recorded
  `preimage_hash` (`verify_preimages`) — a mismatch is stale and fails closed; the write is atomic
  (temp-sibling + `os.replace`).
- `application_result.files_written` all within the declared manifest, each with a valid postimage hash.
- `rollback_info.method` ∈ `{inverse_patch, bounded_corrective_batch}` — never a repo-wide reset.
- `recheck_result.gate_status` must be an automation-permitted value — automation may prepare evidence but
  never claim a human-reserved certification.

## Known drift (recorded, not resolved)

The lifecycle values `authorized`, `superseded`, and `abandoned` are permitted by the contract enum and the
shape check's `LIFECYCLE`, but **no `scripts/` code path assigns them**. The "lifecycle `superseded` on
stale" behavior described in `docs/polish-model.md` §2 is not implemented on **this** record;
supersession-by-sequence exists only for recheck episodes and for run plans (both separate records).
