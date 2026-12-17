# Superseded-plan reinspection — curriculum-agent-v3

> How a **historically valid** read-only inspection is told apart from damaged state once its governing
> controls have moved, and how a user revisits it by **inspecting again** under the current controls
> instead of losing it. Doctrine is
> [`../controls/policy/polish_format_consistency.yml`](../controls/policy/polish_format_consistency.yml)
> (§`superseded_plan_reinspection`, §`reinspection_rules`); the record shape is
> `contract:polish_reinspection_link`; the engines are
> [`../scripts/polish_supersession.py`](../scripts/polish_supersession.py) (classify + link) and
> [`../scripts/polish_reinspect.py`](../scripts/polish_reinspect.py) (the driver).

## 1. The gap this closes

Every Polish process reconstructs its run plan from durable state **and** re-derives it from the bounded
resolver, refusing to run if the two differ ([`polish_workbench.reresolve_and_verify`](../scripts/polish_workbench.py)).
That guard is right and is unchanged here: resuming a plan that has moved would run today's work under
yesterday's controls.

What it could not do was **say why it fired**. Two real, completed, read-only operations stopped where they
stood:

- the **Integral Transforms** page-anatomy review, pinned to `policy:polish_format_consistency@0.1.0`,
  which has since been revised;
- the first **Curriculum Sweep** workspace, pinned to the same control at `0.3.0`, superseded by the
  revision this seam itself carries.

Both are intact. Neither is corrupt. But `stale/mismatched selected_control_set on disk` says the same
thing about a completed review, a truncated file, and a hand-edited plan — so a user with real findings,
a real recorded answer, and a real closure had nothing to do next except hand-author a fresh operation and
hope it matched.

## 2. Five typed states, one of which may move

A persisted plan is classified into exactly one state. This is a reading of durable state: it is not a
readiness ladder, never a `gate_status`, never a control level, and it adds no finding disposition.

| state | meaning | what happens |
|---|---|---|
| `current` | the persisted plan re-derives exactly | ordinary resumption |
| `superseded` | historically valid; the governing controls have since been revised | explained, and a reinspection is offered |
| `tampered` | the record fails its **own** integrity, or diverges unexplained | refused |
| `malformed` | missing, empty, corrupt, or not the shape of a plan | refused |
| `unsupported` | a real divergence this seam may not honestly call the same operation | refused |

The order matters, because each refusal answers a different question.

**Tampered is decided without reference to the current controls.** A record written a year ago must still
be able to demonstrate that it is the record the resolver wrote. So the integrity test asks only whether
the persisted plan verifies itself: every pinned control carries a ref, a resolved semantic version, a
canonical path, and a role the resolver actually writes; the recorded invariant floor is a subset of what
is pinned; `resolved_by` is the bounded resolver; the plan's lane, owner, and target surface satisfy the
bindings the resolver enforces; the trace obligations still cover the plan's own selections; and each pin's
canonical path still matches where that record canonically lives — because **revising a control never moves
its record**, so a pin that points elsewhere was re-aimed by hand.

**Unsupported covers two different honesty failures.** If a pinned ref is no longer a canonical record at
all, the historical controls are *unreadable*: what changed cannot be shown, so the earlier operation
cannot be honestly described and is not carried forward. And if the runbook, the control profile, the lane,
the owner, the target surface, or the authorization ceiling changed, this is **not the same operation** —
calling it "the same inspection under current controls" would be false.

**Superseded is what is left**: every pin still names a real record, the persisted plan verifies itself,
the operation's identity is unchanged, and the difference is version movement (or membership change) among
the governing controls, profiles, and registry inputs.

A byte-difference the structured comparison accounts for *nothing* of is classified **tampered**, not
benign. An unexplained divergence is the case the guard exists for.

## 2a. The guard is not softened

Only `superseded` changes what ordinary interaction does. For every other non-current state the ordinary
path runs exactly as before and refuses with exactly the message it always raised. That is deliberate:
the five negatives across the CLI, closure, and proof validators that pin this refusal are pinning a real
property, and a seam that relaxed the guard for damaged state would have removed it while appearing to
explain it. The classification is **additive** — an out-of-band reading, never a replacement.

## 3. What a reinspection is

A reinspection is a **bounded form of the existing Inspect verb**, run over a **new internal operation
identity**. It is not a fifth verb, not an owner lane, not a proof, and not a repair.

```text
historical operation  (preserved, untouched, still linked from)
   -> classify the persisted plan
   -> [only if SUPERSEDED] mint a NEW operation identity      op_id -> op_id_r2, generation 2
   -> open the operation's OWN entry type through the ORDINARY current path
        (current controls · current profiles · current registry inputs · live artifact root)
   -> run the ORDINARY analyzer and produce the ORDINARY report
   -> carry prior human decisions only where the complete authority basis still holds
   -> write the durable linkage record and append the named link index
```

**There is deliberately no legacy checker.** A second engine for old operations would be a second set of
answers that could differ from the real one's — the failure this harness exists to refuse. A reinspection
sees what today's analyzer sees, because it *is* today's analyzer.

**The identity is derived, never typed.** A user asking to look again should not have to know, invent, or
repeat an operation id. Generations chain (`_r2`, `_r3`, …), so repeating a reinspection continues from the
latest generation rather than colliding with it, and re-running it against an already-carried-forward
operation is refused with a pointer to the one that exists.

**The artifact basis is re-established, not inherited.** The ordinary analyzer re-reads the live material,
so a reinspection describes today's artifacts. The Integral Transforms case shows exactly why that matters:
the historical review recorded two findings, one of which was repaired in the course afterwards. The
reinspection reports one, and the linkage records that the other is *no longer reported* — rather than
either quietly dropping it or asserting it still exists.

**Authorization is never inherited.** The new operation's authorization is re-read from the operation spec
through the ordinary path, exactly as a first-time open would. The historical operation's recorded grant is
copied into the link under `historical.authorization_recorded` as **history**, and the link carries an
explicit all-false `grants` block. A field that would turn the binding into a grant — a write
authorization, a writable scope, a private-content grant, a proof id, a control override, a repin, a
reactivation — is **refused**, not ignored.

**Only a read-only inspection is carried forward.** A write-capable operation's authorization is
preview-bound to an exact previewed change set; re-establishing a live artifact basis under it would be
inheriting a write approval given for bytes that no longer exist. The two entry types that can be carried
are named in a dict in code, so an operation spec, a course file, durable state, or a report has nothing to
point at — the same discipline `polish_closure.TRUSTED_CHECKS` uses.

## 4. The historical operation does not move

Two distinct claims, both recorded, because they answer different questions:

- **at reinspection time** — every byte under the historical run directory is hashed before and after, and
  a difference is a fail-closed error. *We intended not to write* and *we did not write* are different
  claims and only the second is evidence.
- **at any later read** — the link carries a digest over the historical run's durable **evidence** (ledger,
  baseline, plan, traces, closures, observations, summaries), re-verified on every read. A link whose
  historical **evidence** has changed since it was written **does not verify**, because its whole claim is
  that the earlier operation was carried forward intact.

The two claims are reported as two claims, and neither is stretched into the other. What survives to a
later reader is the narrower one — *the durable evidence and the recorded outcome are preserved unchanged*
— and that is what ordinary interaction says, because it is what the digest checks.

The evidence digest deliberately excludes the append-only session log (which grows on every later read-only
process) and the regenerable views. Re-rendering a report from unchanged evidence is not a change to the
evidence — and a linkage that cried wolf would teach a reader to ignore it.

Reading a superseded operation's report is a **read**: the stored report is printed as recorded rather than
re-assembled, because re-wording an earlier operation's conclusions under today's code is a quiet form of
rewriting history.

## 5. Decision carry: the complete authority basis, or nothing

A prior human answer carries forward as **binding** only when its complete authority basis is *still
exactly valid*. The basis is not "the answer looks fine" — it is every fact the answer was verified against
when it grounded anything:

1. the **course identity** it named;
2. the **profile** it named, its **version**, and the profile record's own **artifact digest** — a record
   edited underneath an unchanged version pin is a changed basis;
3. a **scope and option the current profile still declares**, re-verified through
   `polish_profile_eval.profile_decision_problems` rather than believed;
4. that it was **human-supplied**, scoped to its finding, non-broadening, and claimed no operating, proof,
   or write authority;
5. **every control the run exercised, at the same ref *and* the same version**;
6. that the finding it is scoped to is **still reported** by the current inspection.

Clause 5 is the one that does the work here, and it is deliberately stricter than the in-run grounding
test. Within a single run, `polish_profile_eval._grounded` compares control **refs** only — correctly,
because the version is pinned for the life of that run. Across a supersession the version is precisely what
moved, and a control's doctrine can change materially at an unchanged ref. Treating a revised control as
the same authority is exactly the substitution this family exists to remove.

Anything short of all six and the answer becomes **historical context**: preserved verbatim, with the exact
reasons it no longer binds, and the question it answered is **reopened** by the ordinary analyzer. Nothing
is deleted and nothing is silently reused.

A carried decision re-enters through `wb.record_human_answer` — the ordinary route, which refuses a
non-human answerer, refuses an answer that precedes its question, requires the scope to name the finding,
and refuses a silent overwrite. A carried answer is held to exactly the standard a fresh one is; it is
never written straight into the new ledger.

**The Integral Transforms case reopens.** Matt Hester's recorded answer to the family's
`pedagogical_device_posture` decision was given under `policy:polish_format_consistency@0.1.0`, a control
the run exercises and which has since been revised twice. The profile itself has not moved, so the answer
is preserved verbatim as context, the reason is stated in one line, and the question is asked again.

## 6. Linkage

The canonical record is `reinspection_link.yml` in the **new** run. Beside it, a **named** append-only
index (`_state/polish/reinspection_index.yml`) maps a historical run to the reinspection that carries it
forward, so the forward direction is discoverable without scanning and without writing into the historical
run.

The index is a **lookup, never an authority**. Every entry is re-verified against the canonical link record
before it is believed: the link must exist, verify, and name that historical run, and its digest must match
the entry's. An entry that fails is returned as **invalid linkage**, disclosed rather than followed — a
lookup table that could quietly assert a linkage would be a second authority.

The chain is re-walked **unconditionally**, including for an index of one, for the same reason the recheck
episode ledger is: an index truncated to its final entry has nothing to compare against, yet that surviving
entry still names a predecessor that is gone.

## 7. Reporting

Normal, detailed, and audit are derived from **one** reconciled linkage
(`polish_supersession.historical_contrast`), and differ only in how much of it they display. Each keeps the
two outcomes separate, and neither stands in for the other:

- **normal** — which operation is carried forward, whether its **durable evidence and recorded outcome**
  are preserved unchanged (the exact claim the digest supports — not a wider one about the whole
  workspace directory), the historical
  finding count beside the current one, how many findings are still reported / no longer reported / newly
  reported, which earlier decisions were reopened and which still bind;
- **detailed** — the historical operation and its pins, the supersession delta, the re-established artifact
  basis, both outcome snapshots, and every decision-carry row with its reasons;
- **audit** — the whole contrast, the linkage's own re-verification, the operation identity and its
  generation, and the historical evidence digest.

The run report gains one section, `Historical operation carried forward`, under a heading distinct from the
six required separated sections.

On the **historical** side, ordinary interaction leads with the explanation and the offer:

```text
This inspection is HISTORICAL. It is preserved exactly as it ran on 2026-07-18.

It was pinned to controls that have since been revised:
  - control policy:polish_format_consistency was revised 0.1.0 -> 0.4.0

Its findings, answers, and closure are unchanged and will stay unchanged.

Inspect again under the CURRENT controls?
  run:  reinspect --state <this workspace>
```

## 8. What this is not

A reinspection is **evidence, not certification**. It does not make the new inspection right, and it does
not make the historical one wrong: the earlier operation was valid under the controls it ran under, and it
stays exactly as it was. Nothing here revives a superseded control, repins a historical plan, grants an
authorization, adds an owner lane, adds a top-level lifecycle verb, or adds a fourth proof — the ceiling
stays frozen at three. Repairing anything a reinspection finds remains a separate, separately-authorized
owner-scoped operation with its own preview, preview-bound approval, apply, and recheck.

## 9. Validation

`python scripts/validate_v3_reinspection.py` — the real Integral Transforms `0.1.0 -> 0.2.0` supersession
and its full carry-forward; the superseded Curriculum Sweep workspace; tampered, malformed, and unsupported
state each refused for its own reason; missing historical controls; invalid linkage in every shape; a
repeated reinspection chaining rather than colliding; and a verified zero course writes, with the tracked
tree and both real durable workspaces hashed before and after every case.

`python scripts/check_polish_reinspection_link.py --self-test` — the link and index record shapes over a
synthetic world, each bad case carrying one intended defect and each rejected for that defect's own reason.
