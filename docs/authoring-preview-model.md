# Authorization-bound preview authoring (AW-1) — curriculum-agent-v3

> The first **write-path** vertical after RP-1. It adds exactly one human act — a bounded `draft` grant —
> and exactly one operation that consumes it: preparing **one** weekly candidate in an isolated staging
> root, outside the accepted course, and handing it to the existing observer to be judged. Read
> [`authoring-model.md`](authoring-model.md), [`authority-model.md`](authority-model.md), and the RP-1
> contract ([`../contracts/authoring/weekly_authoring_run_plan.yml`](../contracts/authoring/weekly_authoring_run_plan.yml))
> first — this file refines what happens **after** an accepted plan, and nothing above it.

## 1. The gap this closes

RP-1 ends by writing down that a future weekly Authoring run would need `draft` authorization, and by
having no path that grants it. That was the correct posture and it was also a dead end: `runnable()` could
never be true, so nothing downstream of an accepted plan could exist, be exercised, or be tested.

AW-1 opens that door, and only that door:

```text
a RECOMMENDATION is not a SELECTION      RP-1: the harness may say what fits; it may not choose
a SELECTION      is not an AUTHORIZATION RP-1 recorded the gap; AW-1's grant is its only door
an AUTHORIZATION is not an EXECUTION     a valid grant makes a plan runnable; running it is a separate act
an EXECUTION     is not an ACCEPTANCE    the observer decides what the candidate is, not the writer
an ACCEPTANCE    is not an APPLICATION   AW-1 has no path into the course, by construction
```

The last line is the boundary of this tranche. There is no apply, promote, publish, deploy, release, or LMS
capability, and no flag that turns one on.

## 2. The grant

One record, hand-authored, binding one plan to one target to one staging root for one use. Its full field
list and refusal rules live in
[`../contracts/authoring/weekly_authoring_draft_grant.yml`](../contracts/authoring/weekly_authoring_draft_grant.yml).
Three properties carry the weight:

**The harness may never be its author.** `scripts/authoring_draft_grant.py` exposes no function that mints,
issues, forges, upgrades, or self-signs a grant — it loads, measures, and refuses. `authorized_by` passes
the same single human-authorizer gate the Polish write path already uses
(`check_polish_external_operation_structure.non_human_authorizer`), so a harness, a model, a runtime, a
state file, a report, or the operation itself is refused wherever the shared word rule
(`scripts/_name_screen.py`) finds its marker in the name: as a word, a derived form ("scripted"), a
run-together of machine words ("claudebot"), or a several-word marker run together ("selfgrant"). The
rule's stated limits stand: a marker joined to an ordinary word ("authoringharness") passes, and a person
whose name is itself a marker word ("Claude") is refused. `recorded_by` may name the
interface that wrote the file and may never equal `authorized_by`. The **absence** of a minting path is
discharged by source inspection in the validator, in the same style as
`polish_workbench.runtime_purity_problems` — not asserted in prose.

**Binding is by digest, not by name.** `plan_digest` is a SHA-256 over exactly the plan's
authorization-bearing content (selection, resolved composition and chain, bound target evidence, planned
operation, required checks), computed with the same `polish_workbench.canonical_digest` primitive the
preview-bound Polish authorization uses. `target_page_digest` is the artifact as the human saw it. Edit
either and the grant stops matching. A stale grant is never re-pointed at what the world has become: that
would transfer a human's decision onto material they never saw, which is the same error as writing a
recommendation into a selection, one step further downstream.

**The staging root is measured, not promised.** It is refused for a traversal segment, for falling outside a
declared `staging_parent`, for reaching its destination through a symlink or Windows junction, for a real
path differing from its lexical path, for overlapping the accepted course **in either direction**, for
naming a publication / render-output / LMS / private-production segment (the bounded Authoring runtime's own
unsafe-target vocabulary, reused), and for sitting inside a public course/site tree.

## 3. How `runnable()` becomes reachable

`authoring_run_plan.runnable(plan, root=None, grant=None, ledger_root=None)`.

Runnability is a **joint property of a plan, a grant, and the world** — never a field on the plan. Nothing
writes `authorization_status: granted` into a plan record, and the shape AW-1 did *not* take matters as much
as the one it did: such a write would make an authorized plan indistinguishable from a self-authorized one,
and — because the grant binds the plan's own immutable digest — it would break the very binding it claimed
to record.

`grant=None` keeps RP-1's original meaning exactly: a plan that merely *claims* its authorization was
granted is still not runnable, because a claim is a field in a record and a grant is a human act recorded in
a different one. Every plan RP-1 can produce is still false.

With a grant, all of the following must hold, and each is re-derived rather than trusted:

- the plan is resolved and consumable under RP-1's own fail-closed `consume()` (re-observed, re-resolved);
- the target artifact still matches the digest the grant was issued against;
- the plan still digests to the grant's `plan_digest`;
- the grant is well formed and names a genuine human;
- the grant matches the plan's target, composition, emphasis, stage, purpose, lane, surface, authorization;
- the grant is not revoked and its single use is neither spent nor dangling;
- the authorized staging root resolves and is outside the accepted course;
- no gate on the plan is `blocked` or `evidence_missing`.

Evaluating runnability writes nothing, mutates nothing, and does not spend the grant.

## 4. Single use, monotonic at the write boundary

The human's grant record is **never edited to say it was used**. Rewriting the record of a decision to carry
the consequence of that decision destroys the ability to tell what was *authorized* from what *happened*.
Use is recorded in a separate ledger under `_state/authoring_preview/grant_exercises/<grant_id>.yml`.

**Corrected in AW-1A.** The first version derived use from the staging root's final digest. That reads
correctly on the happy path and is wrong exactly where it matters: a run that wrote a candidate and then
cleaned up after itself left the staging root byte-identical, the digest said nothing had happened, and the
grant returned to unused — one approval, two runs. **Use is crossing the authorized write boundary, not the
state the filesystem happens to end in.**

The boundary is an explicit event, appended *before* the first write is attempted:

```text
reserved        the single use is claimed. Nothing is written.
write_started   THE BOUNDARY. From here the grant is SPENT, permanently.
exercised_successfully | exercised_failed   the terminal event, on the far side of the boundary
released        the run stopped BEFORE the boundary; nothing was written and the grant is still unused
```

Reading the history yields one of three **exercise outcomes** — `not_exercised`, `exercised_successfully`,
`exercised_failed` — which are operation outcomes, deliberately not gate statuses and not a lifecycle. Two
readings fail closed: an unsettled reservation (`reserved_unsettled`) and a history that does not verify.

Once `write_started` is recorded, no later event, exception, cleanup, or byte-for-byte rollback returns the
grant to unused. A settlement that contradicts the boundary — `released` after a crossing, or
`exercised_successfully` without one — is refused when written and detected when read. A refusal *before*
the boundary releases the grant unused, and a refusal before the reservation never opens one at all.

The direction of the residual risk is deliberate: the boundary event lands before the write, so a crash
between the two spends a grant that wrote nothing. The cost of being wrong that way is one re-issued grant;
the cost of being wrong the other way is two runs on one approval.

## 4a. The ledger is an ordered, chained history — and the claim is discharged

A file written by append-only code is append-only until somebody opens it in an editor, so "append-only" is
proved rather than asserted. Each event carries a contiguous `seq` and a `chain_sha256` covering **every one
of its own fields** and the previous link. `verify_ledger()` recomputes the chain and additionally enforces
the ordering rules that make the terminal interpretation monotonic (one reservation per run, one boundary
crossing, one terminal event, no `released` after a crossing, nothing after a release).

A deleted, reordered, duplicated, truncated, or rewritten event — including a terminal event rewritten from
`exercised_*` to `released` — breaks the chain or the ordering and is **reported rather than obeyed**. An
unverifiable ledger reads as a spent grant, because the alternative is handing out an approval on the
strength of a record somebody may have edited. Extending a ledger that does not verify is refused.

There is deliberately no release or recovery command for an exercised or dangling grant: such a command is
exactly what would let a second run claim a spent one. Re-issuing is a human act.

## 4b. Candidate lifecycle and gates are separate

**Corrected in AW-1A.** The first version's `staged_ready_for_human_review` and
`staged_with_failed_evidence` read as lifecycle values and were nothing of the kind — they folded the
observer's verdict into the answer to "where is this candidate in the process". Two candidates that were
both written occupied different lifecycle positions purely because of what a check said.

The lifecycle is now three non-ordinal positions describing only what happened to bytes, and it is
**measured** (does the candidate file exist?) rather than inferred from whether a call returned:

```text
not_staged          no candidate exists at the authorized path
staged              a candidate was written and the write completed
partially_staged    the authorized write began and did not complete, leaving a fragment
```

Readiness lives entirely in the canonical `gate_status` words, and the human-review gate is computed **from**
the evidence gate, so the two cannot be set independently:

| Condition | lifecycle | `observed_evidence` | `human_review` |
|---|---|---|---|
| no candidate produced | `not_staged` | `not_started` | `not_started` |
| produced; required evidence passes | `staged` | `passed_automated` | `ready_for_human_review` |
| produced; advisory findings only | `staged` | `warning` | `ready_for_human_review` |
| produced; required evidence fails | `staged` | `blocked` | `blocked` |
| produced; required evidence absent | `staged` | `evidence_missing` | `evidence_missing` |

A clean candidate and a deficient one are **both `staged`**; they differ in their gates, which is where the
difference belongs. Advisory findings do not block review — they are exactly what a human decides about.
There is **no stored readiness boolean**: a second place for the answer is a place it can disagree, so
`authoring_preview.is_ready(receipt)` derives it from `gates.human_review`. Property-level results stay
individually visible beneath the aggregate gate.

## 4c. The effective run-level authorization gate

The RP-1 plan is unchanged and keeps saying what is true of it: `downstream_authorization` is `not_started`,
because the planner granted nothing. That statement must stay readable.

The **operation** derives its own gate from the validated grant and records it on the verdict and the
receipt only:

```yaml
effective_run_authorization:
  required: draft
  grant_id: ...
  authorized_by: ...
  status: passed_by_human     # not_started with no grant; blocked when validation fails
```

It is never written back into the plan. Doing so would replace a true statement about the planner with a
claim about somebody else's decision — and, because the grant binds the plan's own digest, the write would
change that digest and break the binding it claimed to record. A passed gate says the operation **may** run;
it does not say it ran, that it succeeded, or that what it produced is any good.

## 5. The writer

`scripts/authoring_preview.py`. The candidate is a **revision of the observed target**, laid out under the
plan's resolved anatomy, using the label dialect the course itself uses.

**It reuses the existing production seam rather than forking one.** `_authoring_runtime.compose_section_block`
/ `compose_page_body` were **extracted** from the bounded runtime's own `_page_text` (byte-identically —
the extraction is a refactor, not a change) and are now the single Markdown page assembly in v3. Only the
assembly is shared; *what* goes in a section stays with each caller, because the two callers answer that
from different places — the runtime assigns supplied week inputs to profile roles, and AW-1 revises an
observed artifact with human-supplied text. Sharing the assembly and not the content is what keeps one page
grammar without pretending the two operations are the same operation. The private/boundary/unsafe-target
guards, the LF-normalizing write, and the automation-marker vocabulary are the runtime's, reused unchanged.

**The harness writes no pedagogy.** Every substantive beat comes from the human supplement or from the
artifact already on disk. There is no canned section prose and no default that could occupy an anatomy role.
A supplement carrying placeholder text (`TODO`, `TBD`, lorem ipsum, "to be written", "generated by an
assistant", …) or fewer than twelve words is **refused outright** rather than written and then flagged — a
present-but-empty section is the one failure the observed-evidence layer structurally cannot catch, because
presence is what it measures.

**The bounded course context read** is the target plus its public sibling weeks *in the target's own
directory*, opened through the shared observer, which refuses a private-marked path outright. Every file is
listed in the receipt with its digest. Nothing outside the course root, nothing outside that directory, and
no assessment item, key, rubric, point value, due date, or submission contract.

Two edit actions, deliberately: `revise` (replace a bound role's body, heading kept verbatim — a revision
was asked for, not a rename) and `add` (insert an absent role at the position **this course** puts that beat,
derived from the observed page's own role order). Revising a role the artifact does not carry, or adding one
it already has, is a refusal: silently converting between them would let a request that misread the page
still produce a plausible-looking one.

**Course-informed, measurably.** The receipt carries the same supplement composed against an **empty**
starting state with the profile's default labels, and its digest. If the candidate equalled that
counterfactual, the course contributed nothing and this would be a standalone template regardless of what
the prose claimed.

Local assets the candidate references are carried across so its declared visuals stay observable in the
staging root — bounded by extension, size, containment in the course, and containment in the staging root,
with both source and staged digests recorded. Without that, a declared visual would report a **false**
finding: the asset exists, and staging simply had not got it.

## 6. Independent observation

After production, the staged bytes are handed to `check:page_observed_anatomy` and
`check:page_observed_visual_evidence` — the same checks that judge a produced course page, unmodified, with
no privileged path for something this operation wrote. The writer's account of what it did is never an input
to what the candidate *is*.

The candidate's disposition is **derived** from the observer's per-property dispositions through
`_check_accounting`, never asserted beside them. A candidate with a `blocked` property is
`staged_with_failed_evidence` and `ready_for_human_review: false`. Advisory findings produce
`staged_with_advisory_findings`: the harness may not convert a pedagogical judgement into an automated
rejection, and may not convert it into a pass either.

## 7. The receipt

Shape and rules: [`../contracts/authoring/weekly_authoring_preview_receipt.yml`](../contracts/authoring/weekly_authoring_preview_receipt.yml).
It separates, without blurring: plan identity and composition · grant identity and validation · the exact
course context read · the exact staging writes · the source-to-candidate difference · the observer's
results · checks and gates · unresolved warnings · human-reserved decisions · grant-exercise status · the
measured proof that the accepted course is byte-identical · whether the candidate is ready for human review.
Its run report carries the six canonical sections of `contract:run_report`.

It never calls the candidate approved, promoted, publishable, or release-ready, and carries no field a later
step could read as any of those.

## 8. No application path

AW-1 ends after preparation, observation, and the receipt. There is no operation that copies the candidate
into the course, overwrites the target, opens a Polish repair, promotes, changes a release gate, deploys,
publishes, or writes an LMS. `no_application_path` on the receipt states this with every key exactly
`false`, and the validator discharges it two ways: by source inspection of the modules (no such function is
defined; no process launcher or network module is imported; the borrowed surface of `polish_workbench`,
`check_polish_external_operation_structure`, and `_authoring_runtime` is pinned to a named allow-list), and
**dynamically**, by running a full successful preview with every write into the accepted course intercepted
and made to raise.

There is no hidden or undocumented apply flag. The code-execution posture is **declared**, not defaulted:
the only value AW-1 has a path for is `disabled`, and anything else — including an omitted one — is refused
rather than assumed.

## 9. The claim ceiling — what AW-1 does and does not demonstrate

Stated once here, carried on every receipt as `claim_ceiling`, and asserted by the validator, because both
directions are easy to get wrong.

**Grant authorship is policy-attributed, not authenticated.** `authorized_by` is checked against the
repository's known automation and fabrication markers. That is a policy gate. It is **not cryptographic
identity authentication**: nothing verifies that the person named wrote the file, and anyone who can write
the grant file can write any name into it. The Polish write authorization already records the same
limitation, and AW-1 neither improves on it nor pretends to.

**The operation is authorization-bound staged revision assembly.** Under one human grant it reads a bounded
slice of an existing course, applies a human's requested change to one existing page using the human's own
text, lays it out under the resolved anatomy in the course's own vocabulary, stages it outside the course,
and hands the bytes to an independent observer.

**Substantive pedagogical prose is human supplied.** Every teaching beat comes from the supplement a person
wrote or from the artifact already on disk. The harness carries no canned section prose and no default that
could occupy an anatomy role, and it refuses placeholder or sub-threshold text rather than writing it.

**What the harness contributes** is structure, course context, staging, and independent evaluation: where a
beat goes, derived from the page's own observed order; which heading this course uses for it; that the
accepted course is untouched; and what the observer finds.

**AW-1 does not yet prove** autonomous pedagogical authorship, application of a candidate to a course, or
pedagogical suitability. A clean observation means the artifact carries what the resolved composition
expects to be able to *see*. Whether the mathematics is right, whether the week teaches well, and whether
any of it should be applied are human-reserved and untested by anything here.

## 10. Known limitations (explicit, not overstated)

- **Revision only.** The candidate revises an existing target, because that is what an RP-1 plan describes.
  Originating a page from nothing is Author groundwork (OPERATING_RULES.md §11c) and is not built here.
- **Two edit actions.** `revise` replaces a role's whole bound span, including its sub-sections. A finer
  edit (append a worked example beneath an existing heading) needs its own bounded action and is not built.
- **The supplement passes the strict input guard.** Human-supplied prose goes through the bounded runtime's
  request-prose guard unchanged, so a supplement may not introduce raw HTML, images, or render directives.
  Declared visuals reach a page through the runtime's visual-plan path, which AW-1 does not extend.
- **No cryptographic identity.** "Human" authorship is a policy gate, not authentication — the same
  limitation the Polish write authorization records.
- **Reparse-point redirection is closed for the static case, not for a concurrent race**, exactly as
  `polish-change-authorization-model.md` §"Known limitations" records for the live-apply boundary. An
  adversary with write access to the staging tree could in principle swap a junction between the check and
  the write; that adversary already holds write access to the target tree.
- **A dangling reservation is unrecoverable by design.** There is no operator command to release one, since
  such a command is exactly the thing that would let a second run claim a spent grant. Re-issuing is a human
  act.
- **The real-course calibration stops at runnability.** Authoring content in a real course's voice to
  satisfy a test would be the impersonation this harness refuses, so the real-course case proves the
  authorization and read-only halves and authors nothing.

**One line:** a named human issues one digest-bound, single-use `draft` grant; that makes exactly one
resolved plan runnable for exactly one staged candidate outside the accepted course; the existing observer
decides what the candidate is; and there is no path from there into the course.
