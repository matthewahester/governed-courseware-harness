# The Polish Toolkit — curriculum-agent-v3

> Polish is a **persistent, interactive, writing-capable** capability that improves artifacts that
> **already exist**. It owns no domain of its own; every Polish write is **owner-scoped** (executes under
> Authoring or Assessment Production). It is **not** advisory-only and **not** merely a route-back queue.
> Field-level record shapes are in [`../contracts/polish/`](../contracts/polish/); the doctrine controls
> are in [`../controls/policy/`](../controls/policy/); the runbooks are in
> [`../runbooks/polish/`](../runbooks/polish/).

## 1. Two entry modes over one lifecycle

- **Discovery-led** — "look over these artifacts." A `purpose: polish` (no lane) inspection runs the
  selected tools, writes **prioritized findings** into the ledger, and returns a ranked worklist. The
  user selects; the rest is **deferred** (not lost).
- **Request-led** — a specific ask ("fix the notation in these pages," "improve these visuals," "repair
  this rubric," "correct the assessment PDF layout"). Inspection is scoped to the named artifacts + tool
  family, then proceeds to a repair.

Both bind to the artifact's **existing baseline + owner + surface** — **neither triggers a new intake or
charter.** Both use `purpose: polish`.

## 2. The iterative lifecycle

```text
select artifact or issue
  → inspect                     (read-only; purpose: polish, no lane; run the selected tools over the baseline)
  → discuss findings / ask targeted questions   (only where a human decision is latent)
  → select fixes                (one issue / one artifact / one tool family / one accepted batch — never "all")
  → preview or describe         (a diff for text/code; an explicit described change for rendered/binary)
  → apply an authorized, bounded, owner-scoped change   (purpose: polish, lane = the owner; single writer)
  → run focused rechecks        (only the checks the change could affect + the boundary guard)
  → record result + remaining work   (change history + recheck history; unselected findings stay deferred)
  → repeat as needed
```

- **Apply** occurs only when every target file's current hash **matches** the batch's recorded
  **preimage hash (SHA-256, per file)** and a **preview** exists and the authorization (+ named private
  grant if AP) is present. A hash mismatch means the artifact changed since the baseline → the batch is
  **stale** (`lifecycle: superseded`) and must be re-previewed. Postimage hashes are recorded.
- **Rollback** is an **inverse patch** or a **bounded corrective batch** — **never a repository-wide
  reset** — re-writing only the batch's own target files.
- **Recheck** re-runs `required_rechecks` over the changed artifact (always including the boundary
  guard). A recheck that regresses a previously-clean check is itself a new finding.
- **Resumption** reads the persistent `polish_workspace` first; deferral loses nothing; a later bounded
  operation continues without a new intake. A resumed process re-derives its pinned plan and **refuses to
  resume against a moved one** — resuming would run today's work under yesterday's controls. That refusal
  is unchanged; what is new is that a plan is now classified into one typed state
  (`current · superseded · tampered · malformed · unsupported`), so a **historically valid but superseded**
  operation is distinguished from damaged state, preserved with its durable evidence and recorded
  outcome unchanged, and offered a bounded **reinspection**
  under current controls — a form of Inspect over a new operation identity, not a new verb
  ([`reinspection-model.md`](reinspection-model.md)).

## 3. Owner-scoped writes preserve the two domains

Polish writes, but **never as itself** — always **as an owner**. **One bounded write operation has: one
owner · one target surface · one artifact baseline · one authorization** (a batch may touch many files,
all sharing that scope). A public-material repair writes under `lane: authoring`; a private-assessment
repair writes under `lane: assessment_production` (plus a named private-content grant); a read-only
inspection has no writer. **Cross-owner changes are split** into sequential single-owner batches (never
one cross-owner batch), linked in the ledger. Removing Polish orphans no artifact — each still has exactly
one owning domain.

## 4. The three durable records (two evolved, one new)

- **`polish_workspace`** (evolves the v2 `course_polish_plan`) — the persistent, resumable workbench:
  target artifacts, selected tools, preferences, allowed scope + no-change boundaries + non-goals,
  authorization, **named private-content grants**, baselines, active questions, current focus.
- **`polish_findings_ledger`** (evolves `refinement_review_report`) — findings with evidence, priority,
  `finding_class`, workflow `disposition`, human answers, linked change groups, and recheck history; the
  no-change ledger; deferred findings are **never silently lost**.
- **`polish_change_batch`** (new) — the owner-scoped write record: selected fixes, the single
  owner/surface/authorization, a baseline manifest (per-file SHA-256), preview, workflow `lifecycle`,
  application result, **bounded rollback info**, required rechecks, and a conformance-evidence reference.

**Reused unchanged, never duplicated:** the run report, the selected control set, durable `_state/`, and
the check-result + human-decision traces. Ordinary conformance evidence rides the **existing check-result
trace**.

**Amended (repair closure).** The claim above originally continued "there is no separate persistent
conformance record", and that is no longer accurate — it is stated here rather than quietly dropped. The
first real repair vertical showed why: a check-result trace records *that a check reported a status*, but
carries no binding to the finding, the handoff, the applied batch, the pinned profile version, or the live
artifact state it was computed from. That is enough to display a result and not enough to **close a
finding on evidence**, which is how a required check came to be declared and never executed while a
different one ran and was never required. **Four** further durable records now exist, governed by
`policy:polish_recheck_and_closure` and described in [`polish-closure-model.md`](polish-closure-model.md):
**`polish_repair_handoff`** (what must be repaired, and what must hold afterwards),
**`polish_recheck_receipt`** (what one required check actually ran against, including the live-artifact
state it saw), **`polish_recheck_episode`** (one dispatch of the required checks, accumulated in an
**append-only ledger** so a repeated recheck's history is never overwritten), and
**`polish_finding_closure`** (the reconciled current disposition). They add evidence and bindings; they add
no authority, and the check-result trace is still written exactly as before.

## 5. Finding classes without a second readiness ladder

A finding's `finding_class` is an **authority-routing tag**, resolved through the existing vocabularies
(control level / decision authority / `gate_status`) — never a new ladder:

| finding_class | Polish may… | …and may NOT | ceiling |
|---|---|---|---|
| **mechanical** (structure, links, headings, formatting, pagination, notation typo) | apply after preview | — | recheck → `passed_automated` |
| **interpretive** (wording, explanation, flow, what a visual should say) | **ask a targeted question**, then apply the human-chosen option | invent intended meaning | human confirms meaning preserved |
| **correctness-sensitive** (a worked example's math, a computed value, key/verification numerics) | fix **presentation/alignment**; **prepare** evidence | **certify** correctness | caps at `ready_for_human_review` |
| **assessment-sensitive** (prompt clarity, rubric consistency, key alignment, secure material) | repair under **AP + a named private grant** | make a secure/exam decision | security stays human |
| **human-reserved** (release, accessibility conformance, source legality, ambiguous boundary, security) | apply a selected mechanical correction; **prepare** evidence | certify the reserved decision | caps at `ready_for_human_review` |

## 6. Targeted questions

Polish asks a **focused** question only when a human decision is *latent* (intended meaning, preferred
presentation, assessment mechanics, security). A question is **required** (blocks apply) for
interpretive / correctness-sensitive / assessment-sensitive / human-reserved findings whose fix depends
on the answer; a mechanical finding needs none. Questions are recorded in `active_questions`; an answer
flips the finding to `disposition: answered`; a resumed session **does not re-ask.**

## 7. Private-content authorization

Private-content access is a **separate, named grant** covering the specific material and purpose. It is
**never inherited** from a general Polish authorization or a write authorization. A general "polish this
course" grant authorizes **public** inspection/repair only. Real private-assessment Polish is a later,
separately-authorized bounded operation; the foundation and its proofs use **synthetic / private-safe**
fixtures.

## 8. The bounded-repair vs greenfield boundary

The threshold is **foundational scope**, not merely whether a change is "semantic," and not merely
whether a new file is created. **Polish may create or replace bounded *supporting* artifacts** (a helper
figure, a split-out page, a regenerated fixture) in service of repairing / completing / aligning /
improving an existing set. The handoff to **Author / AP groundwork** is triggered by **foundational
greenfield scope** — a new course shell, many new weeks, a new assessment package or ecology.

## 9. The minimal resolver + template-conformance chain

A Polish operation traces **selection → minimal resolution → application → conformance evidence → run
report**. The **minimal resolver** resolves the selected tools/controls/profiles to real records at
versions, pins the operation's owner/surface/baseline/authorization, and **fails loud** on an unresolved
ref, an action beyond the granted authorization, or a human-reserved gate a check tries to close. The
**template-conformance** check verifies the *changed* artifact took the shape its selected profile /
standard requires, emitting an existing `gate_status` via the check-result trace — **no new ladder.**

## 10. Initial tool families and obligation-driven checkers

The **initial active tool subset** is **T1 Structure & navigation**, **T3 Visual reasoning & worked
examples**, **T5 Source & boundary hygiene** (Authoring), and **T6 Assessment repair** (AP, named
grant); T2/T4/T7 are deferred.

**The first *implemented* tool family is Format and Course Consistency**
(`T1_format_and_course_consistency`, a specialization of T1), whose first analyzer is **page anatomy**
([`format-consistency-model.md`](format-consistency-model.md)). It is a **read-only inspection** entry
type: a distinct, proof-neutral, file-supplied operation
(`contract:polish_format_consistency_operation`, `runbook:polish:polish_format_consistency`) with **no
writable scope and no write-authorization path at all**, so `preview` / `approve` / `apply` fail closed on
it. It evaluates existing artifacts against a declarative **course-family profile**
(`contract:course_family_page_profile`) so that a course is reviewed against **its own** conventions rather
than a generic profile written for a different family, and it separates four layers that must never
collapse into one exact-string checker:

```text
artifact extraction → structural observation → profile evaluation → findings + questions
```

A profile **packages expectations** (title policy, semantic roles, labels and aliases, applicability,
variants, advisory patterns, permitted exceptions). It **confers no authority**: no write authorization, no
correctness or accessibility certification, no release authority, no operating authorization — enforced
statically by `check:course_family_page_profile` and again at runtime before any evaluation runs. A
`required` expectation is blocking only when **grounded** in an inherited control the run actually pins or
an active human-approved profile; otherwise it is evaluated at advisory posture and the downgrade is
recorded. Repairing anything an inspection finds is a **separate, separately-authorized owner-scoped
operation** under §§2–3 and §11 — a read-only inspection has no writer, and a repair has exactly one owner. The v3 checker set is **obligation-driven, never count-driven**: it is the
union of what the three vertical proofs must run, each executable check keeping the **one-canonical-record
+ one-registry-entry** identity.

## 11. Preview-bound change authorization + the four user-facing verbs

The **apply** step above is refined by a reusable **change-set authorization** layer
([`polish-change-authorization-model.md`](polish-change-authorization-model.md)): every course-writing
`apply` binds to the **exact previewed change set** it was approved for, via an immutable **canonical
preview digest**. The primary interaction is a plain-language **`approve`** — the human supplies the
decision (who + an affirmative response, and the substantive answer if a question is open); the harness
**materializes** the audit-grade authorization record behind it (no hand-written YAML, ids, lanes,
ceilings, or hashes). The **substantive answer** and the **write permission** stay two distinct, linked
events. Hash semantics are explicit (`polish_lineends`): the `_state` sandbox is **canonical LF** and the
**live artifact-root write re-materializes the source's own line endings** (LF / CRLF / no-final-newline
preserved); ambiguous/mixed line endings **fail closed**. **Apply writes the live artifact-root working
tree** (not only `_state`) — TOCTOU-verified, atomic, and reversible by exact governed bytes; it does
**not** commit, publish, deploy, or touch the LMS. Ordinary interaction orients around four verbs —
**Inspect** (read-only), **Prepare** (findings + a previewed change; artifact root untouched), **Apply**
(write one approved, preview-bound change set into the working tree), **Commit / Publish / Deploy**
(separately governed, human-reserved) — an interface concept, **not** a new authority or owner lane.
