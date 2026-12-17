# v2 → v3 semantic-migration closure record

**Durable closure record.** This record states the audited lineage, scope, and the standing constraints of the
frozen `curriculum-agent-v2` → `curriculum-agent-v3` **semantic** migration, and the hardening of the
migration-universe guard against silent omission and mislabel. It grants no authority.

> ## ⚠ SUPERSEDED IN PART — closure is OPEN as of 2026-07-29
>
> This record originally opened by calling the semantic migration "complete and independently verified". That
> headline is **withdrawn**; the audited lineage below is not.
>
> A later comparison against the frozen v2 baseline established that **page-observed evidence was never
> carried**. v2's `scripts/check_page_visual_evidence.py` obtained its facts by PARSING the authored page;
> v3 ported the detector (`check:week_visual_links`) but not its input, so the plan-to-page reconciliation
> reads a record the runtime derived from its own request, and `page_source_only` — the
> source-without-output signal — has **no producer anywhere in the tree** and can never fire, even though
> `runbooks/authoring/author_week_slice.yml` still names it as a stop condition.
>
> The obligation is now carried explicitly as `authoring_page_observed_evidence` in
> [`v2-v3-semantic-coverage.yml`](v2-v3-semantic-coverage.yml) at `status: deferred_nonblocking` /
> `migration_closure: required`, with a matching `deferred_not_homed` family in
> [`retained-obligation-inventory.v2.yml`](retained-obligation-inventory.v2.yml). `check:semantic_coverage`
> consequently reports **`migration closure: OPEN (partial migration)`**, which is the truthful state.
> Evidence and the named restoration path:
> [`v2-v3-enforcement-comparison.2026-07-29.yml`](v2-v3-enforcement-comparison.2026-07-29.yml).
>
> **The historical audit verdicts below are NOT edited** — `de42474` stays `false`, `54c983d` stays `true`.
> An audit verdict is a point-in-time fact about what was assessed then, and rewriting one to match a later
> finding would destroy the evidence trail this record exists to keep. What changed is the CURRENT claim,
> and it is changed here rather than inside the audits.

> **Historical semantic-closure record.** This document preserves the closure-era audit basis and its original
> verdicts. Current resolver/executor posture is maintained separately in
> [`operational-migration-status.yml`](operational-migration-status.yml); that current record does not alter any
> historical audit conclusion.

> **Historical post-basis activation update (2026-07-27).** The six Assessment-Production runbooks are now active,
> resolver-selectable, operator-guided procedures. This status correction preserves their named private-operation
> grants and every human-reserved boundary; it does not add an autonomous executor, operational proof, release,
> deployment, or LMS capability.

## Baseline lineage

| Milestone | Commit / tag | What it is |
|---|---|---|
| **Frozen v2 baseline** | `8036db0` · tag **`v2-frozen-baseline`** | the read-only migration source; `validate_v2_integrity.py` exit 0; tree `5bc19c34` |
| **Failed final audit** | `de42474` — verdict **`false`** | the independent audit that found F1 (the AP assessment-doctrine family) silently omitted; **retained unchanged** as historical evidence |
| **AP-doctrine corrective** | `478c66d` | homed the 4 doctrine controls + 7 consolidated obligations + 1 standalone contract + 6 checks; added the hash-pinned retained-obligation inventory + universe-completeness validation |
| **Passing follow-up audit** | `54c983d` — verdict **`true`** | the independent re-audit (blind re-derivation) confirming F1 fully + faithfully homed and the migration complete |
| **Guard hardening** | `984f34b` | closed the follow-up audit's residuals R1–R3 with general fail-closed mechanisms + the R4 checker accounting |
| **Closure** | *this commit* · tag **`v3-semantic-migration-complete`** | this record |

The two prior audit verdicts are **not edited**: `de42474` stays `false`, `54c983d` stays `true`.

## Independently audited scope and counts

- **Retained-obligation universe** reconstructed **blind** from frozen v2 (independent of the coverage file and
  the inventory): **186 granular obligations / 29 families** (follow-up audit). Reconciled with the prior audit
  (390 granular / 32 families) and the retained-obligation inventory (**38 families**) as three roll-ups of one
  universe at different decomposition depth + explicitness; **every v2 object maps exactly once** (machine-enforced).
- **Retained-obligation inventory** (`migration/retained-obligation-inventory.v2.yml`): 38 families, hash-pinned to
  v2 `8036db0`; all **87** recorded blob hashes independently verified against the frozen source.
- **Coverage universe** (`migration/v2-v3-semantic-coverage.yml`): 38 entries, `migration closure: CLOSED`,
  0 migration-required families; 1:1 with the inventory.
- **Checks:** **50** canonical executable checks with the **1:1:1** identity (50 registry entries == 50 check
  records == 50 distinct executables, 0 descriptive_only). Validation mechanism accounted in
  `migration/check-validation-accounting.yml`: **44** checker-local self-tests + **1** bootstrap/reference
  (`check:foundation_integrity` is `validate_v3_bootstrap.py`) + **5** integration-proof (path-mode, exercised by
  `validate_v3_proofs.py`). No check is silently unexercised.
- **F1 closure:** the 4 doctrine controls migrate faithfully (applicability/level/authority/limitations/trace
  preserved); the 7 contract obligations consolidate adequately (delivery declaration ≠ Delivery Preparation;
  rendered-review ≠ pagination/correctness/LMS/release; artifact-spec + coverage member-complete); the 6 checks
  reproduce the exact v2 severity (blocking / advisory / enforce / integrity-any-mode; never a release gate).

## Migration-universe guard (hardened, general, fail-closed)

`check:semantic_coverage` reconciles the retained-obligation inventory against the coverage universe reading only
v3-local files (never v2 at runtime), and now fails closed on — verified by 11/11 adversarial scenarios:
- a retained v2 obligation **mislabeled** as runtime-only, or a home/consolidation relabeled as a runtime
  deferral (**R3**, disposition_class ↔ obligation_class / migration_closure / runtime_safety / status);
- a **justified retirement lacking a reason**;
- a **duplicate `coverage_ref`**, one family → many coverage families, or an **orphaned** retained-v2 coverage
  family with no inventory source (**R2**, one-to-one ownership);
- a missing, duplicate, unbacked, or unmapped retained family (universal backing — no allowlist).

Frozen-v2 blob-hash verification is the separate, **non-runtime** tool `scripts/verify_inventory_hashes.py`
(**R1**): it detects a modified blob, a missing source path, a wrong frozen commit, and a copied hash. It is **not**
a registered check; normal bootstrap / cold-root / Proof 1 / coverage validation never requires v2.

## Standing constraints (historical closure baseline)

The constraints below describe the closure-era baseline. Where an execution-status statement now differs because
of a later bounded v3 runtime, `migration/operational-migration-status.yml` is the current source of truth; the
semantic closure and audit statements remain historical evidence.

- **Operational-proof gate: `locked`.** Nothing (state, profiles, reports, coverage, the retained inventory, any
  audit or this closure record, or validation) can unlock or widen it without an explicit human flip of the gate
  field via the recorded `unlock_requires` ceremony.
- **Authorized proof set: `public_course_repair` only** (the frozen `AUTHORIZED_PROOFS` constant + `migration_gates`).
- **Runtime-deferred and not migrated:** autonomous Intake / Authoring / Assessment-Production /
  verification-keying / rendering / delivery / Release-Review **executors**. Their semantics are homed; only
  the unattended runtime demonstrations/engines are deferred. The Assessment-Production runbooks are active,
  resolver-selectable, and operator-guided; that does not make an execution engine exist.
- **Checks and audits are evidence, not authority.** A green check or a passing audit prepares a human decision;
  it certifies no correctness, accessibility, source legality, pedagogy, security, or release.
- **Semantic-migration completeness ≠ readiness.** It does **not** imply production, release, deployment, LMS, or
  runtime readiness. Those remain separate, human-authorized acts behind the locked gate.

## Human authorization still required before any new proof or runtime work

Per `migration_gates.unlock_requires`, before ANY new operational proof or executor/runtime build:

1. the full semantic-migration tranche sequence is complete — **satisfied** (this closure);
2. a final migration-completeness audit passes — **satisfied** (`54c983d`, verdict `true`) + this hardening;
3. **Matt explicitly authorizes renewed proof work** — **NOT yet given.**

Until (3) is given and the gate field is flipped to `unlocked`, no executor, production path, new proof, renderer,
delivery action, release, LMS activity, remote, or push is authorized.
