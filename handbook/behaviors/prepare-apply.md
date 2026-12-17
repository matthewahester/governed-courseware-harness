# Prepare / Apply — `BEH-prepare-apply`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `BEH-prepare-apply`.

For a file-supplied external Polish operation: **Prepare** (preview) computes findings + a canonical-LF
`_state` postimage and a **canonical preview digest**, leaving the artifact root untouched. **Apply** —
only under a human **write authorization** whose `authorized_preview_id` matches the digest **recomputed
fresh at apply** — materializes the sandbox postimage and then writes the **single** approved file into the
live artifact-root working tree with TOCTOU verification, an atomic temp-sibling `os.replace`, and governed
**exact-byte rollback** of both live and sandbox. Commit / Publish / Deploy / LMS are separate,
human-reserved authority and are **not** part of Apply.

## Governing records

`docs/polish-change-authorization-model.md` (the preview-binding + live-write model);
`contracts/polish/polish_external_operation.yml`; `docs/polish-model.md` §§9–11.

## Principal symbols (`scripts/polish_external.py` unless noted)

`ExternalOperation.preview`, `._preview_digest`, `.approve`, `.apply`, `._apply_live`, `._live_abspath`,
`._load_write_grant`, `.rollback`, `.decision_views`; the shared workbench primitives
`apply_change_batch` / `rollback_change_batch` / `canonical_digest` / `change_batch_coherent`
(`scripts/polish_workbench.py`); the byte model `materialize` / `source_model` (`scripts/polish_lineends.py`);
`atomic_write_bytes` / `verify_preimages` (`scripts/polish_engine.py`); the `non_human_authorizer` gate
(`scripts/check_polish_external_operation_structure.py`).

## The four verbs and the two typed events

`Inspect` (read-only) · `Prepare` (preview only; artifact root untouched) · `Apply` (write one approved,
preview-bound file into the live working tree) · `Commit/Publish/Deploy/LMS` (separate; **not implemented
in this harness at all** — a stated non-goal). A single human "yes" can create **two linked, typed**
`passed_by_human` decisions: the **substantive answer** (`--answer`; only if a finding was
`awaiting_human`) and the **write authorization** (`--by`, with the human's literal answer in `--response`),
linked by the shared preview id. A machine may *materialize* the grant record but may never be its
`authorized_by` / `decision_maker`. The response is recorded exactly as given and is never assumed: since
2026-12-12 `--response` is required (it used to default to "yes").

## Entry points (`scripts/polish_cli.py`)

`open --spec <spec>.yml` (`cmd_open`) · `preview` (`cmd_preview`) · `approve --by "<human>" --response
"<their words>" [--answer "<text>"]` (`cmd_approve`) · `apply` (`cmd_apply`) · `recheck` (`cmd_recheck`) ·
`rollback` (`cmd_rollback`) · `show --level normal|detailed|audit` (`cmd_show`). Focused suites:
`validate_v3_live_apply.py`, `validate_v3_polish_authorization.py`.

## Reads · writes · state effects

- **Reads:** the operation spec, repair record, findings seed, and the materialized write grant; the live
  artifact-root target's raw bytes (TOCTOU, immediately before writing).
- **Writes:** the `_state/polish/<run>/working/` sandbox (always canonical LF, staged — never
  `shutil.copyfile`); the **live** artifact-root file (exactly one approved file per operation, per the
  output line-ending policy, atomically); the materialized `polish_write_authorization` grant (approve
  path); preimage archives under `_state/polish/<run>/preimages/…` (the governed rollback source — never
  `git`); the change batch, ledgers, and traces. **Never** a git commit, publish, deploy, or LMS write.
- **State effects:** change-batch lifecycle `drafted → previewed → applied → rechecked`, or `→ rolled_back`
  on failure; two linked `passed_by_human` decisions (a decline records the decline and writes nothing);
  selected findings `selected/answered → resolved` on a clean recheck, `→ deferred` on rollback (evidence
  retained); append-only session log and recheck receipts (including failing rechecks).

## Checks · fixtures · validation paths

- **Checks:** `check:polish_external_operation_structure` (+ the `non_human_authorizer` gate),
  `check:polish_change_batch`, `check:external_repair_applied`, `check:public_boundary_key_free`,
  `check:live_artifact_intact`.
- **Fixtures:** `examples/polish_external/synthetic_write/` (external operation, repair record, findings
  seed, selection request, write authorization) and `examples/polish_external/synthetic/course/page.qmd`.
- **Validators:** `validate_v3_live_apply.py`, `validate_v3_polish_authorization.py`, `validate_v3_cli.py`.

## Alternate (fail-closed) paths

Apply with no grant → refuse read-only. A grant missing/malformed `authorized_preview_id`, or whose id ≠
the digest recomputed fresh at apply (preview altered / re-previewed after approval), or bound to a
different operation / artifact-root identity / target / lane / surface / ceiling → refuse. Owner scope is
checked as a PERMITTED-SURFACE membership test (`_boundary_terms.lane_may_target`), not a 1:1 map: an
`authoring` batch may target `public` or `private`, `assessment_production` only `private`, and `lms`
no lane. On the now-shared private surface the lanes are kept apart by the PATH guard — an authoring
batch may not name a private ASSESSMENT path, checked against the shared boundary lexicon — and by the
named private-content grant, which stays keyed to the AP LANE and never to the private surface. Live raw-byte or
canonical preimage changed since preview (out-of-band content change) → refuse before writing. The live
target is a symlink, resolves outside the root, or a reparse point redirects to another in-root or
private/excluded path → refuse. Mixed line endings / bare CR / non-UTF-8, or a repair that would introduce
a carriage return → fail closed (never silently normalized). A machine/model/report as `--by` → refuse
(`non_human_authorizer`). `approve` without `--response` → refused by the argument parser (exit 2); a blank
response → refused before the preview is re-derived, so no grant is written. A mandatory recheck fails →
revert live + sandbox to exact governed bytes, resolve nothing. Rollback without the governed preimage
archive, or with wrong bytes → refuse **without** corrupting the live file.

## Known limitations

- **Live Apply is single-target** per operation (explicit + fail-closed: the sandbox manifest is
  hard-bound to one working copy, the live batch to one manifest entry). The general *authorization* model
  stays multi-file/coherent-batch; a coherent multi-file live batch with atomic all-or-nothing restore is
  an explicitly deferred future mission.
- **Reparse-point redirection is closed for the static case, not a concurrent race** — a co-resident
  process with write access could swap a junction in the check-to-write window. Declared **outside the
  operative threat model** (it only defeats attestation on a byte-identical decoy, and the adversary
  already holds write access); fully closing it needs fd-pinned atomic writes `os.replace` does not offer.
  The content TOCTOU always aborts.
- **No cryptographic user identity** — "human" authorship is the `non_human_authorizer` policy gate, not
  authentication.
- **Doc/code drift (fixtures) — noted, unresolved.** `docs/polish-change-authorization-model.md` §11
  pre-registers committed line-ending fixtures at `examples/polish_external/synthetic_write/lineendings/*`
  (LF/CRLF/final-newline/BOM/mixed), but no such directory exists; the validators instead **generate**
  those byte-identity fixtures in memory / under `_state` (explicitly to avoid git autocrlf corruption).
- **Doc layering (Apply scope).** §7/§8 originally described Apply as writing only the `_state` sandbox; §13
  redirects it to the live working tree (what the code does) and §7 is marked "Superseded by §13," but the
  earlier text is retained, so §7/§8 read in isolation understate that Apply performs a live write.
