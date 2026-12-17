# Repair closure — `BEH-closure`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `BEH-closure`.

Turns an inspection finding plus its repair evidence into **exactly one typed current disposition** by
**re-deriving** (not believing) a typed handoff, an applied change batch, an **append-only ledger of
trusted-check receipt episodes**, and the live artifact. `verified_closed` therefore means the required
checks **actually executed against the course and still hold** — never that the write merely landed.

## Governing records

`docs/polish-closure-model.md`; `controls/policy/polish_recheck_and_closure.yml`;
`contracts/polish/polish_repair_handoff.yml`, `polish_recheck_receipt.yml`, `polish_recheck_episode.yml`,
`polish_finding_closure.yml`; `checks/polish/polish_repair_closure.yml`.

## The typed chain and its principal symbols (`scripts/polish_closure.py`)

`finding → build_handoff → (preview-bound repair + Apply) → dispatch_required_checks → build_receipt →
build_episode / append_episode → reconcile_closure`.

- `TRUSTED_CHECKS` + `resolve_check_id` — **only code dispatches a check**: an id must match
  `^check:[a-z0-9_]+$` **and** resolve in the registry; both guards are independent, so a path/command/module
  shape is rejected for *what it is* and an unregistered id is refused, never skipped.
- `handoff_problems` — the handoff constrains, never authorizes: any write-authority-shaped field, non-false
  grant, private/escaping target, cross-course/finding/profile-version binding, or non-recomputing digest
  is refused.
- `build_receipt` / `receipt_problems` — receipts are re-derived; `checked_live_artifact` computes evidence
  from the artifact under the artifact root, not a `_state` copy.
- `append_episode` / `verify_ledger_chain` / `latest_applicable_episode` / `episode_basis` — the
  append-only episode ledger: chained by `prev_episode_digest`, re-walked unconditionally (even a ledger of
  one), refusing a rewind, a broken link, an edited prior history, a first episode claiming a predecessor,
  or extension of a truncated-head ledger.
- `reconcile_closure` / `reconcile_many` / `closure_problems` — the **one** derivation every consumer
  reads; `ClosureError` is the fail-closed exception. Reporting differs only in how much of the one
  reconciled state it shows.

The closure engine `scripts/polish_closure.py` is itself **pure** — every builder/verifier returns a record
and none writes to disk (it only reads live artifact bytes); persistence happens in the operator wrappers
(`FormatConsistencyOperation.reconcile_closures`, `ExternalOperation.run_recheck`).

## Entry points

`polish_cli.py handoff --state <dir> --finding <id>` (`cmd_handoff`) · `recheck --state <dir>`
(`cmd_recheck`) · `closure --state <dir>` (`cmd_closure`). Library: `reconcile_closure(...)`. Validation:
`check_polish_repair_closure.py --self-test`; `python scripts/validate_v3_closure.py`.

## Reads · writes · state effects

- **Reads:** the finding, handoff, applied change batch, receipts/episodes, the pinned profile + version,
  and the live artifact bytes.
- **Writes (operator wrappers):** `finding_closures.yml` (one reconciled closure per finding identity); the
  append-only recheck ledger (one episode per dispatch + a flattened receipts projection of the governing
  episode); a session-log line. The engine module writes nothing.
- **State effects:** the ledger grows by exactly one episode per dispatch (chained; never edited, reordered,
  or removed — **including a failed recheck**, since rollback reverts the artifact, not the fact of the
  attempt); each `polish_finding_closure` is refreshed while `original_observation`, `closure_history`, and
  a historical `verified_closed` are preserved append-only. A previewed/rolled-back batch closes nothing.

## The six dispositions (alternate paths)

`verified_closed` · `repair_applied_unverified` (the write landed and a required check answered no, **or
was never attempted at all**) · `verification_incomplete` (an episode exists, nothing failed, but the
requirement is unsatisfied on the current basis — a required check missing, `not_applicable`, or every
episode stale) · `reproduced_after_repair` (the originating analyzer still reports it) · `closure_invalidated`
(was closed; the artifact/evidence no longer holds, or the chain does not re-walk) · `not_closed` (no
repair evidence). The two middle rows are **disjoint** on the axis *did verification return an answer?*.

## Checks · fixtures · validation paths

- **Checks:** `check:polish_repair_closure` (version 0.2.0) validates the **four** protocol record shapes —
  handoff, receipt, **episode**, closure — plus **append-only episode-ledger integrity**, requires the
  current `protocol_version` on every record, and detects **declared-scope drift** between its own check
  record and what the executable validates; plus the repair's own required checks
  (`check:external_repair_applied`, `check:public_boundary_key_free`, `check:live_artifact_intact`,
  `check:format_consistency_page_anatomy`).
- **Fixtures:** `examples/polish_closure_fixtures/` — 4 good (handoff/receipt/episode/closure) plus 28
  `*.bad.yml`, each carrying one intended defect (command injection, edited digest, non-false grants,
  unregistered check, sandbox-only receipt, unchained/rewound ledger, dropped history, ungoverned
  disposition, closure without batch/receipt, **missing/unsupported protocol version, null/malformed
  live_postimage_sha256**, …).
- **Validators:** `validate_v3_closure.py` (positive + fail-closed coverage, the ledger and protocol cases
  **C31–C41** — including protocol-version enforcement, live-hash identity, historical-0.1.0 treatment, and
  declared-scope drift — C42 (a current-protocol repair reconciles to verified_closed through the real
  operator path over a synthetic course) and C43–C45 (the retired C30 evidence does not promote where that evidence is present, else `SKIPPED[C43]`; the C30
  id is not reused, and C29 leaves no workspace behind), and a tracked-tree before/after integrity
  assertion),
  `check_polish_repair_closure.py --self-test`.

## Protocol version and live-artifact identity

- **One runtime protocol.** Every current builder stamps `protocol_version = 0.2.0` (`PROTOCOL_VERSION`);
  `SUPPORTED_PROTOCOLS` accepts only it. Structural validation and runtime re-derivation refuse a record at
  a missing, historical (`0.1.0`), or unrecognized version (`protocol_problem`), so a closure never rests on
  evidence produced under a protocol this code does not implement. The runtime `protocol_version` is
  **distinct** from each contract's own canonical `version` (both 0.2.0 today — a shape change and a
  protocol change are different events).
- **Historical 0.1.0 evidence is preserved, not re-derived.** A real record recorded under an older protocol
  is left byte-for-byte as it is; the current protocol will not produce a fresh `verified_closed` from it
  until a real operation re-records it (C38/C40).
- **Live-artifact receipt identity.** A receipt's `live_postimage_sha256` must be a non-null, valid SHA-256
  at construction (`build_receipt` refuses when the live artifact is missing/unreadable), at structural
  validation, and at runtime re-derivation — a missing, malformed, or mismatched live hash cannot produce a
  valid receipt or a `verified_closed` (C39).

## Known limitations

- **Honest limit (by design):** receipt/episode/closure digests are re-derived, **not cryptographically
  unforgeable**; forgery resistance rests on re-checking claims against the live artifact, applied batch,
  and pinned profile.
- **One registered analyzer surface.** The record shapes and the dispatch do not name a specific analyzer,
  but the one originating analyzer registered today is `check:format_consistency_page_anatomy`
  (`ANALYZER_CHECK_ID`), which `reconcile_closure` treats as the finding's originator (choosing
  `reproduced_after_repair` over `repair_applied_unverified`). The module's earlier "generic,
  analyzer-agnostic" wording is narrowed to this actual surface; the protocol is not exercised against other
  analyzer families.
- **Legacy alias surface.** `LEGACY_CHECK_ALIASES` maps pre-protocol check-id strings to registry keys so
  durable state from earlier runs still resolves; a comment says nothing new should use them, though nothing
  structurally prevents a newly authored record from naming a legacy alias.
- `verified_closed` is **evidence, not certification** — not a commit, publication, release, or correctness
  sign-off; a wrong formula can survive every check in the protocol.
