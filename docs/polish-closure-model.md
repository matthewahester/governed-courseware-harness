# Polish repair closure — curriculum-agent-v3

> How a Polish repair becomes **verified** rather than merely **applied**, and how the finding that
> motivated it is closed on evidence. Doctrine is
> [`../controls/policy/polish_recheck_and_closure.yml`](../controls/policy/polish_recheck_and_closure.yml);
> the record shapes are `contract:polish_repair_handoff`, `contract:polish_recheck_receipt`,
> `contract:polish_recheck_episode` (the append-only ledger entry), and `contract:polish_finding_closure`;
> the engine is [`../scripts/polish_closure.py`](../scripts/polish_closure.py). Every record instance carries
> the runtime `protocol_version` (currently 0.2.0), distinct from each contract's own canonical `version`.

## 1. The gap this closes

The first real Format-and-Course-Consistency vertical worked end to end: a finding produced a governed
repair, a human approved it, the live file changed, and the analyzer showed the issue gone. But the four
records involved agreed **by convention**, and two things were true at once:

- **A required check never ran.** `required_checks` was carried in the repair record and bound into the
  preview digest — and nothing ever iterated it. `check:format_consistency_page_anatomy_recheck` was
  declared required and never executed; `check:live_artifact_intact` executed and was never required. The
  run report printed *"focused rechecks: 4 passed"* and *"required checks: 4 named"* in adjacent stanzas,
  which reads as satisfaction and was not.
- **Two ledgers disagreed about one finding.** `FC-preferredl-3c7a23e16383` sat `resolved` in the repair
  ledger and `selected` in the inspection ledger, joined only by a shared id string. A reader of the
  inspection concluded the defect was open.

Both are trust standing in for evidence. This protocol replaces the convention with a typed chain:

```text
inspection finding
  → typed HANDOFF            (what must be repaired, and what must be true afterwards)
  → preview-bound repair + Apply    (unchanged: human-approved, digest-bound, atomic, reversible)
  → TRUSTED check dispatch   (only registered internal implementations, every required one executed)
  → durable RECEIPT          (what ran, against what, with what result)
  → APPEND-ONLY EPISODE      (one dispatch, one stated basis, chained to the one before it)
  → reconciled CLOSURE       (one typed current disposition per finding, from ONE derivation)
```

## 2. The handoff constrains; it never authorizes

A handoff is created by the operation that **observed** the problem, so the repair inherits the analyzer's
own account of it rather than a human restating it in a seed file. It binds the source operation and
finding, the analyzer, the profile and its **version**, the artifact root, the single target, the owner lane
and surface, the required checks, and — load-bearing — **what the analyzer must observe afterwards**: the
semantic role that must still be present, and the mismatch that must not reappear. Naming both is what stops
a repair that *deletes the section* from counting as a fix.

It carries no writable scope, no preview id, no grant, and no ceiling, and any such field is refused
outright. Write authority remains exactly where it was: a separate, human-approved, preview-bound
authorization. **Constraining is not permitting.**

## 3. Only code dispatches a check

`required_checks` resolves through `TRUSTED_CHECKS`, a dict defined in `polish_closure.py`. There is no
loader, no entry point, no path, no command, and no hook anywhere in the dispatch path — so an operation
spec, a course file, durable state, a report, or a fixture has **nothing to point at**. It may *name* a
registered check and nothing else.

Two independent guards, because either alone would be weaker than it looks:

- the id must match `^check:[a-z0-9_]+$`, so anything shaped like a path, module, command, or injection is
  rejected for **what it is** rather than merely for being absent from a dict;
- the id must resolve in the registry, and a check that does not resolve is **refused, never skipped** — a
  silently-skipped required check is precisely how "verified" becomes a lie.

`check:polish_repair_closure` re-asserts the registry's own integrity: every id governed in shape, every
entry bound to a callable defined in the closure module itself.

## 4. Receipts are re-derived, not believed

A receipt records the implementation and version, the source finding and handoff digest, the repair
operation and batch, the pinned profile and version, the live target, the live postimage hash, whether it
**executed**, and the typed result. Each binding closes a specific way a check could pass while proving
nothing: the wrong file, the wrong bytes, the sandbox copy, a different approved change, a different
profile, a superseded profile version, a different finding, a different handoff, or a check that never ran.

`checked_live_artifact` is not decoration. Evidence is computed from the artifact **under the artifact
root** — a check that passed against a `_state` working copy proves nothing about the course.

**An honest limit.** A receipt is auditable and re-derived, **not cryptographically unforgeable**. Its
digest catches a hand-edited field. The substantive defence is that closure re-checks its claims against
the live artifact, the applied batch, and the pinned profile — facts nobody can fabricate in `_state`
without actually performing the repair. This is the same discipline the preview digest already uses.

## 4a. Rechecks accumulate; they do not overwrite

A recheck is **repeatable** by design — `rechecked` is accepted as an input lifecycle, not just `applied`
— and the durable evidence was nevertheless a single slot that each recheck overwrote. That destroyed
exactly the history closure has to reason about. A repair that **failed once and then held**, and a repair
that **held once and then broke**, both collapsed to *the last thing written*, and nothing left on disk
could tell them apart afterwards. The failing case was worse than it looks: receipts are written before
the rollback decision, so a failed recheck left failing receipts on disk next to a rolled-back batch.

Evidence is now an **append-only ledger of episodes** (`contract:polish_recheck_episode`). One episode is
one dispatch of the required checks, and it records the **basis** it ran against: the handoff, the applied
batch, the pinned profile and version, the live target, and the live postimage hash. The basis is what
makes an episode falsifiable. An episode whose basis no longer matches reality is **stale** — retained as
history, refused as current evidence — because a check that passed against bytes that are no longer on
disk proves nothing about the bytes that are.

Each episode chains to its predecessor's digest, so a rewritten history breaks every later link. Appending
fails closed on: an existing episode that no longer verifies, a sequence that does not advance, a link
that does not match, a first episode claiming a predecessor, or a ledger **whose head already claims one**
— that last because extending a truncated ledger would make the truncation permanent and undetectable.
An episode is recorded when the recheck **fails**, too — the rollback reverts the artifact, not the fact
that the attempt happened.

The chain is re-walked **unconditionally**, including for a ledger of one. Gating it on "more than one
episode" left precisely the hole the chain exists to close: a ledger **truncated to its final episode**
has nothing to compare against, yet that surviving episode still names a predecessor that is gone. A
rewriter who deleted the failing history would otherwise have been handed `verified_closed` with no
disclosure. A legitimate lone episode records `prev_episode_digest: null` and walks clean, so the static
checker and the runtime derivation are the same reading — as `one_canonical_derivation` requires.

Two ordering rules, governing different things:

- **within** one episode, the **worst** receipt for a check governs — a passing duplicate may not mask a
  failing run of the same check in the same dispatch;
- **across** episodes, the **latest applicable** episode governs — a stale pass may not mask a current
  failure, and a stale failure may not veto a current pass.

Neither rule ever deletes an episode. Only the *current reading* moves.

## 5. Closure is reconciled — by exactly one derivation

There is **one** function that turns evidence into a disposition, and every consumer reads its output.
Normal, detailed, and audit reporting differ in how much of that one reconciled state they display, never
in how it was computed. Three readings of one file is the two-ledgers problem in miniature, and the
reports previously had it: only the normal view re-verified the stored closures, so a record that failed
its own integrity check was counted as `closure_unverifiable` in the summary and printed as its own claim
in the detailed and audit views.

| disposition | meaning |
|---|---|
| `verified_closed` | handoff binds · batch applied · every required check executed and passed in the governing episode · live artifact still matches · the analyzer agrees |
| `repair_applied_unverified` | the write happened and verification **answered no**, or was never attempted at all |
| `verification_incomplete` | an episode exists, nothing in it failed, and it still does not satisfy the requirement **against the current basis** |
| `reproduced_after_repair` | the originating analyzer still reports it |
| `closure_invalidated` | it was closed, and the artifact or the evidence no longer holds |
| `not_closed` | no repair evidence at all |

The two middle rows are **disjoint**, and the axis between them is *did verification return an answer?*
They are separated because they demand different human actions: something is known and it is not good
enough, versus the answer is unknown and re-running the recheck is what resolves it. Neither is ever
`verified_closed`, and an unknown is never a pass.

A **required** check that returns `not_applicable` does not satisfy the requirement — otherwise a repair
could require the very check that proves its point and pass because that check could not run. A failure
outranks an incompleteness beside it: if the originating analyzer still reports the defect, the honest
headline is that it reproduced, not that some other check has not run yet.

The **original observation is preserved** across every reconciliation. Closure changes the *current*
disposition; it never overwrites what was originally seen, and a repeated inspection reconciles with the
existing finding identity rather than duplicating it.

**So is every prior reading.** `closure_history` accumulates each disposition the finding has held, and a
historical `verified_closed` survives every later reading. A repair that was genuinely verified and later
broke reports `closure_invalidated` **and still carries the fact that it once held** — without that, a
regression and a repair that never worked are indistinguishable, and recovery cannot be told from a first
success.

Repair runs are **named**, never discovered by scanning: a protocol that went looking for any state
directory claiming to close a finding would let a planted directory close one.

## 6. Findings carry their own subject

A finding now records `expectation_ref`, `mismatch_kind`, and `target_artifact` as typed fields rather than
only as prose. Deriving them from the current observation fails exactly when it matters most — after the
repair, the mismatch is gone and there is nothing left to read.

For a finding raised *before* those fields existed, the subject is recovered **mechanically**:
`finding_identity` is a deterministic function over a small enumerable domain (this profile's declared
expectations × the engine's mismatch kinds), so the pre-image is found by search using the identity
function itself as the authority. A non-unique or absent pre-image stays unrecovered and the handoff fails
closed — the protocol does not guess.

## 7. What a human sees

```text
One format finding is open. Apply the proposed repair?

→ Yes.

The repair was applied, the required recheck passed,
and the finding is verified closed.
```

- **normal** — the open finding, the proposed action, the Apply result, the required-recheck result, and the
  current closure. Nothing else.
- **detailed** — the linked finding, repair, and check evidence, one row per finding.
- **audit** — the complete chain: finding → handoff → preview → authorization → live batch → trusted check
  execution → receipt → closure, plus the trusted registry and the protocol version.

## 8. What closure is not

`verified_closed` means **the approved repair was made and the checks we required passed**. It is evidence
that prepares a human decision. It is **not** a commit, not a publication, not a release, and not a
certification of correctness, pedagogy, accessibility conformance, or source legality. A wrong formula can
survive every check in this protocol. Human write approval, finding selection, profile decisions, check
execution, closure, commit, and publication remain seven distinct acts.

## 9. Validation

`python scripts/validate_v3_closure.py` — synthetic positive and fail-closed coverage for stale findings,
target substitution, cross-course/profile/version handoffs, forged receipts, unregistered checks, command
injection, wrong-postimage checks, closure without Apply, closure without receipt, duplicate reconciliation,
and private-path leakage; a missing, historical, or otherwise unsupported `protocol_version` on the handoff,
receipt, episode, or closure — refused so a closure never rests on evidence produced under a protocol this
code does not implement — and a missing, null, malformed, or mismatched `live_postimage_sha256` that keeps
a receipt from verifying (and, at construction, from being built at all); plus, for the ledger: an
append-only ledger that may not be rewound, rewritten, or unchained (C31); repeated rechecks governing in
**both** directions (C32); a stale basis verifying nothing (C33); a verified repair that breaks and then
**recovers**, with its history intact at every step (C34); the disjointness of "never attempted" from "did
not complete" (C35); and a ledger **truncated to its final episode**, whose surviving entry still names a
vanished predecessor, that cannot reconcile to `verified_closed` (C37).

Every case builds its world in a **unique temporary directory** (`tempfile.mkdtemp`, so concurrent runs
cannot collide), and the suite hashes the **tracked tree before and after every case** and fails if a
single byte moved (C36) — because *we intended not to write* and *we did not write* are different claims
and only the second is evidence. The Integral Transforms replay copies the durable workspaces to a unique
temp directory before reconciling, since reconciliation writes; a validator that mutated the evidence it
replays would make the next run's input depend on this run's output.

`python scripts/check_polish_repair_closure.py --self-test` — record structure over the good and bad
fixture corpus (handoff, receipt, **episode**, closure, and two malformed **ledgers**), with every
validated record required to carry the current `protocol_version` (a missing, historical, or unsupported
version is refused) and a receipt required to carry a valid-SHA-256 `live_postimage_sha256`; the trusted
registry's own integrity; and a **declared-scope-drift** guard asserting the check record names exactly the
four protocol records and the episode-ledger integrity this executable actually validates.

`python scripts/validate_v3_suite.py` — the canonical suite. A change to `scripts/polish_closure.py` is a
change to what `verified_closed` *means*, so the suite obliges control-model validation alongside the
closure validator whenever the closure rules move.
