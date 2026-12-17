# Superseded-plan reinspection — `BEH-reinspection`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `BEH-reinspection`.

Classifies a completed **read-only** Polish inspection whose pinned controls have moved into exactly one of
**five typed states**, and — only for `superseded` — carries it forward by minting a **new generation-2
operation identity** that re-opens and re-runs the **ordinary current analyzer** under current controls /
profiles / registry against the live artifact basis, carries prior human answers only where their complete
authority basis still holds, and writes a verifiable back-link to the byte-unchanged historical run. It is
not a fifth verb, not an owner lane, not a proof.

## Governing records

`docs/reinspection-model.md`; `controls/policy/polish_format_consistency.yml` (§`superseded_plan_reinspection`,
§`reinspection_rules`); `contracts/polish/polish_reinspection_link.yml`;
`checks/polish/polish_reinspection_link.yml`.

## Five typed states and their principal symbols

`classify` (`scripts/polish_reinspect.py`) / `classify_plan`, `persisted_integrity_problems`
(`scripts/polish_supersession.py`):

- `current` — re-derives exactly → ordinary resumption (reinspection refused: nothing to carry).
- `superseded` — historically valid; governing controls revised → carried forward, including a renamed
  control or template profile whose successor declares the retired id (a renamed runbook or control profile
  is still an identity change, so unsupported).
- `tampered` — fails its **own** integrity, or an unexplained byte divergence → refused.
- `malformed` — missing/empty/corrupt/not a plan → refused.
- `unsupported` — a pinned ref no longer resolves, or the operation's identity moved → refused.

The guard is **not softened**: only `superseded` changes what ordinary interaction does; every other state
refuses with the message it always raised.

Carry-forward symbols: `reinspect` / `next_identity` / `adapter_for` / `ADAPTERS` (`polish_reinspect.py`);
`build_link` / `append_index` / `load_index` / `link_problems` / `index_problems` / `decision_carry` /
`carryable_answer` / `historical_contrast` / `evidence_digest` / `directory_digest`
(`polish_supersession.py`). `ReinspectError` / `SupersessionError` are the fail-closed exceptions.

## Entry points

`python scripts/polish_reinspect.py --state <run> [--classify-only]` (`main` → `reinspect` / `classify` /
`offer_lines`); `scripts/polish_supersession.py --state --selection`; `polish_cli.py reinspect`. Validation:
`check_polish_reinspection_link.py --self-test`; `python scripts/validate_v3_reinspection.py`.

## Reads · writes · state effects

- **Reads:** the historical run's persisted plan, ledger, baseline, traces, and evidence; the current
  controls / profiles / registry; the live artifact basis (re-established, not inherited).
- **Writes (into the NEW run only):** `reinspection_link.yml` (the canonical linkage), `workspace.yml`, and
  the ordinary analyzer's records (findings ledger, control set, run plan, observations, report); one
  appended, digest-chained entry to the **named** `<state root>/reinspection_index.yml`. **Nothing** is
  written into the historical run directory (proven by a `directory_digest` before/after) and **no** course
  file.
- **State effects:** mints `op_id → op_id_r<gen>`, generation N → N+1; creates the durable link carrying the
  typed supersession state, version movements, artifact basis, decision-carry rows, and an **all-false
  grants block**; carries prior human answers only where the six-clause authority basis holds (otherwise
  demoted to historical context and the question reopened). The historical operation undergoes **no** state
  transition and **no** authorization is inherited.

## Decision carry (the six-clause authority basis)

A prior human answer binds only when *every* clause holds: same course identity; same profile, version, and
the profile record's own artifact digest; a scope the current profile still declares; human-supplied,
finding-scoped, non-broadening, claiming no operating/proof/write authority; **every control the run
exercised, at the same ref and the same version**; and the finding is still reported. Anything short → the
answer becomes historical context (preserved verbatim, with reasons) and the question is reopened via the
ordinary `wb.record_human_answer` route.

## Checks · fixtures · validation paths

- **Checks:** `check:polish_reinspection_link`; runtime self-checks (`index_problems` before start,
  `link_problems` on the produced record, `directory_digest` before/after the historical run).
- **Fixtures:** committed synthetic families under `examples/format_consistency/` (the cold-safe R01–R13
  cases); the real gitignored workspaces `_state/polish/integral_transforms_format_consistency_01` and
  `…/sweep_portfolio_shell_health_01` (present only on a machine that keeps them; skipped otherwise).
- **Validators:** `validate_v3_reinspection.py` (R01–R13 synthetic; R20–R23 over copies of the two real
  workspaces; R24, a superseded profile identity resolves for reading but is refused for new selection;
  R25, a renamed pin is reported as an identity supersession, not as removal plus addition; R99
  tracked-tree integrity), `check_polish_reinspection_link.py --self-test`.

## Alternate (fail-closed) paths

`current` → "nothing to carry forward; resume it normally." `tampered` / `malformed` / `unsupported` →
refused, each for its own reason. An unknown or **write-capable** entry type → `adapter_for` raises (a write
approval is preview-bound to bytes that no longer exist). Being read-only is **not** sufficient either: an
entry type must be a registered key of `ADAPTERS`, and `accessibility_readiness_operation` deliberately is
not, so a superseded accessibility run is not carried forward — it needs a fresh operation identity
(`accessibility-readiness.md`). A repeated reinspection → chains
(`_r2 → _r3`) or is refused with a pointer to the one that exists. The index failing to verify at start →
refused before any work. The historical run changing during reinspection → fail closed. An index entry
whose link is missing/mis-aimed/refused → returned as **invalid linkage**, disclosed, never followed.

## Known limitations

- **Real-case coverage is conditional** — the two motivating operations live in gitignored `_state/`, so
  the R04/R20–R23 cases are skipped in a cold export, and R04, R20, R21 and R23 also need the sibling
  `courses/integral-transforms-build-2026-07-10` tree, so they skip when it is absent even where the
  `_state/` workspace exists; the seam's real-world evidence runs only on a working machine that holds
  both.
- **Decision carry is asymmetric:** only `format_consistency_operation` carries human answers;
  `curriculum_sweep_operation` carries none (intended scope). A carried-forward sweep also inherits the
  sweep's own first-vertical limitation.
- **Doc/version drift — noted, unresolved.** `docs/reinspection-model.md` describes the Integral Transforms
  example inconsistently (§1 pins 0.1.0; §5 says "revised twice"; §7 shows `0.1.0 → 0.4.0`; §9 headlines
  `0.1.0 → 0.2.0`). The live control is 0.4.0; validator R20 pins the first revision (0.2.0) and R21 uses
  today's controls (0.4.0). §1's "0.3.0" claim for the first Curriculum Sweep is not independently pinned
  by any committed record.
- `_profile_pin` catches a deliberately broad exception when a historical profile cannot be re-read,
  degrading a would-be binding decision to a reopened one rather than erroring — the breadth is intentional
  but wide.
- **Evidence, not certification** — a reinspection does not make the new inspection right or the historical
  one wrong; it revives no control, repins no plan, grants no authorization, and adds no fourth proof.
