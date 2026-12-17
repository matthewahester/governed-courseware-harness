# Canonical validation — `BEH-canonical-validation`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `BEH-canonical-validation`.

Runs the whole v3 validator set plus record-layer check self-tests in one **read-only** pass, reconciles
the check enumeration against the registry (a registered check accounted for in none of
self-test / path-driven / covered-by-validator is an **ERROR**), and asserts a **governance-obligation
model** (each governed surface present on disk must be met by its obliged validators). Because it certifies
nothing, a clean run is **evidence that prepares a human decision**, not a release or a sign-off.

## Governing records

`scripts/validate_v3_suite.py` (the canonical suite); `scripts/validate_v3_bootstrap.py` (bootstrap
integrity); `registries/available_foundation.v3.yml` (the enumeration); `migration/` (provenance + the
proof ceiling); `README.md` §Validation.

## Principal symbols

`main` / `registered_checks` / `GOVERNANCE_OBLIGATIONS` / `ENVIRONMENTAL_NON_APPLICABILITY` /
`_non_applicable` (`scripts/validate_v3_suite.py`); `REQUIRED` (`scripts/validate_v3_bootstrap.py`);
`AUTHORIZED_PROOFS` / `check_proof_gate` / `check_retained_inventory` (`scripts/check_semantic_coverage.py`);
`main` (`scripts/verify_inventory_hashes.py`); `positive_cycle` / `negatives` (`scripts/validate_v3_proofs.py`).

## Live vs. cold

- **Live** — `python scripts/validate_v3_suite.py` in the working tree. The one v2-dependent tool,
  `verify_inventory_hashes.py`, runs for real against the sibling v2 repository.
- **Cold** — the same command from a `git archive` export (no `_state/`, no v2 sibling). There,
  `verify_inventory_hashes.py` is declared `ENVIRONMENTAL_NON_APPLICABILITY` and matches only on exact
  key + script + exit-code 2 + `UNUSABLE:` marker → reported **N/A**, never OK. Its exit 1
  (MISSING/CHANGED/DUPLICATE/UNVERIFIED) stays a hard failure.
- `--changed-since <ref>` names which governed surfaces changed and why each obliged validator ran;
  `--quiet` prints one line per tool.

## Reads · writes · state effects

- **Reads:** every validator's exit status + `RESULT` line; the registry; the governance-obligation map;
  the proof gate.
- **Writes:** none — the orchestrator passes no `--emit` and touches no tracked file; the closure validator
  additionally proves this by hashing the tracked tree before the first case and after the last (C36).
- **State effects:** no tracked file is mutated. Validators built on `scripts/_validator_runtime.py` write only
  inside their own validation world allocated off the repository (e.g. `<world>/_state/polish/proof1_run/`),
  discarded when the tool exits (not audited for every validator); the suite's own docstring still says `_state/`. A cold run has no `_state/` at all.

## Checks · fixtures · validation paths

- **Checks driven / reconciled:** `check:foundation_integrity`, the 51 `CHECK_SELF_TESTS` entries (each run
  with `--self-test`; two of them, `gch_primitives` and `gch_cli`, keep repository tooling in shape and are
  not registered checks), the eight path-driven record checks, and **every** registered check (run its
  self-test, be named, or ERROR). Case-level skips (`SKIPPED[<case_id>]`) are reconciled against
  `registries/expected_skips.v3.yml`.
- **Obligation note:** `decisions/` is an obliged surface; it now obliges twelve keys (`foundation`,
  `instructor_guide_selection` and ten others). It was deliberately left unobliged while every decision record
  was staged; the obligation was added when the first record was signed, because a recorded decision
  ACTIVATES a profile the moment it carries `selected: true`. That is the activation invariant discharged
  rather than merely stated.
- **Obligation note:** `template_profiles/` now obliges twelve keys, including **both** kind-owning
  checkers (`course_family_profile` and `instructor_guide_profile`), because a template profile is
  governance-checked by the checker that owns its `template_kind`, and neither can validate the other's.
- **Fixtures:** `examples/polish_proofs/{public_course_repair,polish_discovery_resumption,ap_polish_proof_2}/`;
  `migration/retained-obligation-inventory.v2.yml` (hash-pinned to v2 `8036db0`).
- **Validators aggregated:** the 36 validators enumerated in `VALIDATORS`, foundation
  (`validate_v3_bootstrap.py`) first; the list is in the machine-readable entry.

## Handbook freshness (non-authoritative documentation-maintenance)

The suite also runs **this handbook's own freshness tool**, so that source drift which invalidates a
handbook entry is surfaced on every canonical run rather than only when someone remembers to check. It is a
distinct, **non-authoritative** step — the handbook is explanatory evidence, not a governed surface (it
obliges no validator and appears in no `GOVERNANCE_OBLIGATIONS`).

- **Invocation.** `_run_root` (in `scripts/validate_v3_suite.py`) runs a read-only tool located relative to
  the repo ROOT rather than under `scripts/` — the runner used for `HANDBOOK_FRESHNESS`
  (`handbook/tools/check_handbook_freshness.py`). It passes no `--emit`; the step **writes nothing**.
- **Fatal mechanism self-test, then a live comparison.** First `check_handbook_freshness.py --self-test`
  runs as a **fatal** check: it proves the scoped-freshness comparison is sound, and a non-zero exit is a
  suite **ERROR**. Then the live comparison (`--quiet`) recomputes each entry's declared source digests and
  compares them to `handbook/reference/source-basis.yml`.
- **Inputs:** `handbook/reference/handbook.entries.yml` (the entries and their declared source locators),
  `handbook/reference/source-basis.yml` (the captured basis), and the live source files themselves.
- **NOTICE, never a suite error.** A stale entry — a source it describes drifted from its captured basis
  (exit 1, `review_required`) — is reported as a **documentation-maintenance NOTICE** and does **not** fail
  the suite. Only a **broken mechanism** (the self-test fails, or the tool or its captured basis is missing)
  is an ERROR. This is deliberate: the handbook may never gain authority over the harness it describes
  (`OPERATING_RULES.md` §§4, 9), so a stale doc entry cannot fail-close the harness's own governance
  validation.
- The step reports **source drift, not prose accuracy.** Keeping the two in sync — and preventing a source
  change from **silently clearing** a `review_required` entry at basis-capture time — is enforced separately
  by the capture guard in `handbook/tools/build_handbook_reference.py` (`--capture`).

## Alternate (fail-closed) paths

A registered check accounted for in none of self-test / path-driven / a named validator is UNACCOUNTED and
becomes an ERROR. A governed surface present on disk whose obliged validator is missing or did not pass is
UNMET → ERROR. An `ENVIRONMENTAL_NON_APPLICABILITY` declaration that names a key any obligation surface
obliges is an ERROR, asserted before anything runs. `check_semantic_coverage` fails closed if
`authorized_proofs` lists anything beyond the frozen `AUTHORIZED_PROOFS` ceiling (in **both** locked and
unlocked gate states) and if a `examples/polish_proofs/*` directory is outside the active authorized set.
A skip line without a case id, a case id emitted by two tools, or an unreadable or invalid expected-skip
inventory is an ERROR; a skipped case declared `permits_clean_verdict: false` makes the verdict
**DEGRADED** (exit 2) when no ERROR occurred.

## Known limitations

- **Proof-gate drift — UNRESOLVED; the handbook records it and does not reconcile it.**
  `migration/v2-v3-semantic-coverage.yml` records `new_operational_proof_gate: unlocked` with **three**
  authorized proofs (`public_course_repair`, `polish_discovery_resumption`, `ap_polish_proof_2`) and
  `unlock_requires` item 3 marked "given 2026-07-16"; `migration/SEMANTIC-MIGRATION-CLOSURE.md` still states
  the gate is **locked**, the authorized set is **`public_course_repair` only**, and human authorization is
  **"NOT yet given."** The two governing records disagree on gate state, authorized-proof count, and whether
  authorization was given. The code's frozen `AUTHORIZED_PROOFS` ceiling is **three** and matches the
  coverage YAML, so `SEMANTIC-MIGRATION-CLOSURE.md` is stale relative to both — but reconciling them touches
  an **authorization state** and is a human decision this handbook does not make. **The proof ceiling stays
  three**; the gate is read only from the YAML and fails closed if `authorized_proofs` widens past the
  constant. In the closure MD the gate and proof-set lines sit under "Standing constraints (historical
  closure baseline)", and the "NOT yet given" line under the separate "Human authorization still required
  before any new proof or runtime work" heading; the MD points to `migration/operational-migration-status.yml` for current execution status; it does not
  restate the current gate. (See `system-map/open-questions.md` §1.1.)
- **Operator-guided modules are resolver-selectable.** Intake, Authoring, Assessment Production, and Release
  Review runbooks are `runnable: true` with `lifecycle: active`; the suite validates their compatible
  selection and bounded semantics. No autonomous executor is implied or exercised, and this handbook does not
  describe one as implemented.
- `verify_inventory_hashes.py` is the suite's INTEGRITY item — it is **not** a registered check (absent from
  `registries/available_foundation.v3.yml`) and **not** in `validate_v3_bootstrap.py`'s `REQUIRED` set.
- `check_semantic_coverage.py`'s `main()` uses no argparse, so the `--self-test` flag the suite passes it is
  silently ignored (harmless: its full governance pass runs regardless).
- The **cold** posture is documented behavior, not asserted by a dedicated cold-environment test inside the
  suite; cold applicability rests on the single `ENVIRONMENTAL_NON_APPLICABILITY` declaration matching at
  runtime.
- A clean suite means the harness's own records are coherent and its fail-closed paths still fail closed —
  **not** that any course is correct, any mathematics right, any accessibility conformant, any source
  licensed, or anything releasable.
