# Register: `polish_repair_handoff` — `REG-polish_repair_handoff`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `REG-polish_repair_handoff`. Record shape:
> `contracts/polish/polish_repair_handoff.yml`. Shape check: `scripts/check_polish_repair_closure.py`.

The typed, digest-sealed edge from a **selected** repairable inspection finding to the owner-scoped repair
that will address it — binding source op + finding, analyzer, profile + version, artifact root, a single
repo-relative target, owner lane + surface, at least one **trusted** required check, and the post-repair
outcome the analyzer must observe (role present + mismatch absent). It **constrains** a repair and
authorizes nothing: it carries a `grants` block whose keys are all exactly `false` and refuses any
writable-scope / preview / grant / ceiling field. Naming both the role that must remain and the mismatch
that must not reappear is what stops a repair that *deletes the section* from counting as a fix.

## Initialization

`build_handoff` (`scripts/polish_closure.py`) is the canonical constructor (requires `finding.finding_id`
and ≥1 resolvable trusted check). `create_handoff` (`scripts/polish_format_consistency.py`) is the guidance
origin — the operation that **observed** the problem creates the handoff. `build_handoff` in
`scripts/polish_external.py` synthesizes an effective handoff (`analyzer_id = external_operation`) when a
repair spec names no `repair_handoff_ref`.

## Readers

`handoff_problems`, `build_check_context`, `build_receipt`, `dispatch_required_checks`, `episode_basis`,
`episode_problems`, `receipt_problems`, `reconcile_closure`, `_repair_handoff` (`scripts/polish_closure.py`
and `scripts/polish_external.py`); `validate_handoff` (`scripts/check_polish_repair_closure.py`).

## Writers

`cmd_handoff` (`scripts/polish_cli.py`) writes it to `<state>/repair_handoff.yml`, or to `--out`; a
relative `--out` or `--state` resolves against the current folder, and the path reported is the absolute
path written (since 2026-12-12; both were joined to the repository root before). `create_handoff`
(`scripts/polish_format_consistency.py`).

## Clearing / reset

**Single-slot file, overwrite-in-place; immutable after creation (digest-sealed, not append-only).** There
is no dedicated clear/reset/rollback path. The record is not part of the append-only episode ledger; its
`handoff_digest` is recomputed on every load, so a post-hoc edit is caught (`does not recompute`) rather
than accepted. No clearing invalidates it, but **re-binding does**: a handoff grounds nothing when its
digest fails to recompute, or when it names a different artifact root, finding, or superseded profile
version than the run honouring it — refusal is disclosed, never silent.

## Persistence

Live: `<state>/repair_handoff.yml` under `_state/`; external ops locate it via the spec key
`repair_handoff_ref` (run-relative, path-guarded). **Git-ignored** live state. Committed synthetic fixtures:
`examples/polish_closure_fixtures/handoff_good.yml` plus the `handoff_*.bad.yml` corpus (edited digest,
grants true/write, no checks, unregistered check, command injection) — synthetic, governing nothing.

## Invariants

- `schema_type == 'polish_repair_handoff'`.
- Required non-empty: `source_operation_id`, `source_finding_ref`, `analyzer_id`, `target`, `owner_lane`,
  `target_surface`, `artifact_root_id`.
- `required_checks`: ≥1, and **each** resolves through the code-defined `TRUSTED_CHECKS`
  (`resolve_check_id`: governed shape `^check:[a-z0-9_]+$`, in registry, no path/command/module form). Zero
  checks is refused ("could never be verified, only asserted").
- `grants` block present and exactly `{write_authorization:false, private_content:false,
  release_authority:false, operating_authorization:false}` — any non-false key refused.
- No authority field may be present (`HANDOFF_FORBIDDEN_FIELDS`: writable scope, write authorized,
  authorized preview id, private-content grant, authorization ceiling, proof id, …) — presence is refused
  outright.
- `handoff_digest` present and recomputes (SHA-256 over canonical JSON of all other fields).
- `target` is a repo-relative path inside the artifact root (no leading `/`, drive letter, `..`, not
  absolute) and not a private path; a public surface may not name a private target.
- **Runtime binding:** `source_finding_ref` equals the finding under repair; `artifact_root_id` equals the
  run's root (derived from the realpath basename, never the record's own value); when a profile is pinned,
  `profile_ref`/`profile_version` must equal it (fail closed if the handoff pins a profile but none is
  supplied).
- **Expectation is about the named finding:** `expected_role_id` matches `finding.expectation_ref` and
  `expected_mismatch_absent` matches `finding.mismatch_kind`.

## Protocol version (reconciled)

The contract's canonical `version` is now `0.2.0`, aligned with the closure protocol, and is explicitly
distinguished from the `protocol_version` field an instance carries (the runtime
`polish_closure.PROTOCOL_VERSION`, also `0.2.0`). `handoff_problems` now **requires** the current
`protocol_version`: a missing, historical (`0.1.0`), or unsupported version is refused (`protocol_problem`),
and the good fixtures carry `0.2.0`. A record recorded under an older protocol is preserved as history and
does not re-derive a current `verified_closed` until a real operation re-records it.

## Known limitation

`validate_handoff` runs with `require_profile=False`, so structural validation of a committed fixture does
not enforce the profile-pin binding (that guard fires only on the runtime path, `handoff_problems` with a
supplied profile).
