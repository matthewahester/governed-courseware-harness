# Authorization-bound course production (AW-2) — curriculum-agent-v3

> The third **write-path** production vertical, after the Instructor Guide PREPARE operation and AW-1's
> weekly candidate preparation. It adds exactly one human act — a course-scoped, single-use `draft` grant —
> and exactly one operation that consumes it: producing **one** full course draft (the shell plus every
> granted unit × family) in an isolated staging root, outside every accepted or public tree, and handing
> the staged bytes to the existing observers to be judged. Read
> [`authoring-preview-model.md`](authoring-preview-model.md), [`authoring-model.md`](authoring-model.md),
> and the AW-2 contract
> ([`../contracts/authoring/course_production_grant.yml`](../contracts/authoring/course_production_grant.yml))
> first — this file refines what happens **under** a course production grant, and nothing above it.

## 1. The gap this closes

AW-1 authorizes one weekly candidate against one resolved plan. The Instructor Guide path prepares one
meeting record. Neither can produce a course: a course is many units, in the artifact families its class
structure actually has, against a charter a human confirmed. AW-2 is the bounded path that a human — and
only a human — uses to authorize exactly that, decided by Matt Hester in-session on 2026-08-04
(decision_source: `explicit_decision_in_session`).

Every run under it carries the same four attributes, and the grant is refused if it asks for any other:

```text
purpose: author · lane: authoring · authorization: draft · target_surface: public
```

The RP-1 sequence carries to the course level, one rung higher at the top:

```text
a CONFIRMED CHARTER is not an AUTHORIZATION   confirming what a course IS grants no production
a SELECTION         is not an AUTHORIZATION   the pinned compositions record decisions, not permission
an AUTHORIZATION    is not an EXECUTION       a valid grant makes ONE run runnable; running it is separate
an EXECUTION        is not an ACCEPTANCE      a produced draft is observed, never declared adequate
```

The boundary of the tranche is unchanged from AW-1: the four verbs stop at Prepare. What the run produces
are **draft candidates**, and only draft candidates — there is no apply, promote, publish, deploy, release,
or LMS capability, and no flag that turns one on.

## 2. The grant

One record, hand-authored, binding one confirmed charter to one composition per named family to one
enumerated unit list to one staging root for one use. Its full field list and refusal rules live in
[`../contracts/authoring/course_production_grant.yml`](../contracts/authoring/course_production_grant.yml).
The same three properties that carried AW-1's grant carry this one:

**The harness may never be its author.** `scripts/course_production_grant.py` exposes no function that
mints, issues, forges, upgrades, or self-signs a grant — it loads, measures, and refuses. `authorized_by`
(and `decision_maker`, and the charter confirmation's `confirmed_by`) pass the single human-authorship
union AW-1 already built (`authoring_draft_grant.non_human_author` — Polish's `non_human_authorizer`, the
runtime's `AUTOMATION_MARKERS`, and the AP fabrication vocabulary, aliased rather than rebuilt), so a
harness, a model, a runtime, a state file, a report, or the operation itself is refused wherever the shared
word rule (`scripts/_name_screen.py`) finds its marker in the name: as a word, a derived form ("scripted"),
a run-together of machine words ("claudebot"), or a several-word marker run together ("selfgrant"). The
rule's stated limits stand: a marker joined to an ordinary word ("authoringharness") passes, and a person
whose name is itself a marker word ("Claude") is refused. `recorded_by` may name the interface that wrote
the file and may never equal `authorized_by`. The
**absence** of a minting path is discharged by source inspection in
`scripts/validate_v3_course_production.py`, in the same style as `validate_v3_authoring_preview.py` — not
asserted in prose.

**Binding is by digest or by pinned version, never by name.** Where the referent is a file, the binding is
a digest over its content: `charter_digest` is `polish_workbench.canonical_digest` over the whole charter
record (excluding only the two fields the loader itself adds), so a charter edited after confirmation stops
matching and the refusal names it **charter drift** — re-read, re-confirm, re-issue; a grant is never
silently re-pointed. Where the referent is a profile, the binding is exact id **and** exact version, the
same two-way pinning the ratification record uses. The grant also *rests on* the charter's confirmation
rather than substituting for it: `charter_confirmation` must say `human_confirmed` with a named
confirmation reference, source, scope, and human confirmer, and `match_problems` re-reads the charter's own
`human_confirmed_authority_status` from disk besides.

**The staging root is measured, not promised.** `target_root` is refused for a traversal segment, for
falling outside a declared `staging_parent`, for reaching its destination through a symlink or Windows
junction anywhere in its existing lineage, for a real path differing from its lexical path, for overlapping
the charter's own tree **in either direction**, for naming a publication / render-output / LMS /
private-production segment (the bounded runtime's own unsafe-target vocabulary, reused), and for sitting
inside a public course/site tree. A production run that writes inside an accepted or public tree is not
producing draft candidates; it is applying, and this grant grants no apply.

Two further shapes are refused at the door: the negative-authority block must be **present and signed** —
`grants_no_authority` with all seven keys (`apply_to_accepted_course`, `promotion`, `publication`,
`deployment`, `release_authority`, `lms_write`, `private_assessment_access`) exactly `false`, so the
negative space is part of what the human signed rather than an inference from silence — and any field
claiming a capability AW-2 does not have (`may_apply`, `may_promote`, `may_publish`, `may_deploy`,
`may_release`, `may_write_lms`, `may_read_private_assessment_content`, `reusable`,
`authorization_ceiling_override`) is refused rather than silently ignored.

## 3. Class structure decides composition — and there is no default family

Page composition is determined by what the course's **class structure** actually has, not by a house
assumption. The grant names the course's artifact families — weekly notes for every course that has them,
labs only if the course has labs — and each family entry carries a `class_structure_basis` (a statement,
not a guess) and a `composition` with **exactly three slots**, each pinned at exact id and exact version:

```yaml
composition:
  anatomy_profile:  {profile: "template_profile:<id>", version: "<exact>"}
  control_profile:  {profile: "control_profile:<id>",  version: "<exact>"}
  site_layout:      {profile: "template_profile:<id>", version: "<exact>"}
```

The slot **kinds** are enforced (`template_profile:*` for the two shape slots, `control_profile:*` for the
behavior slot), and that is what keeps layout and theme **swappable rather than hardcoded**: the grant
supplies the pins, the resolver resolves them, and neither the grant model nor the executor hard-codes a
profile id or treats a profile as authority. This is a standing design commitment, not a local
convenience — `site_layout` is the swappable surface AW-2 exercises today, and the same
template-profile swappability is intended for assessment surfaces when a bounded path for them exists.

**There is no default family, by ratified decision.** The owner answered
`house_default_for_a_new_weekly_page` with option C (no default; every course records a selection) on
2026-07-30, and confirmed on 2026-08-04 that AW-2 carries the same rule at the family level. An empty
`artifact_families` list authorizes nothing; an omission is a refusal, never an inference. Units are
enumerated the same way: every week or unit the run may touch is listed, each unit names its families
explicitly as a subset of the declared ones, and a unit absent from the list is out of scope however
plausible it looks.

**An unhomed family stops the run; it is not routed.** The executor has a bounded production path for
exactly one family in 0.1.0 (`weekly_notes`, through `author_week_slice`). A granted lab/workshop family is
refused with its own recorded status — `needs_owner_decision_unhomed_artifact_family`, raising the blocking
question `lab_workshop_page_family_is_unhomed`, both taken from `authoring_preflight` as the single source —
because that family is unhomed **by owner decision**, not unsupported by accident. Routing it to the
closest-fit profile would answer an open taxonomy decision by implication, which is the recommendation-into-
selection error one level up. Any other family with no production path is refused as unproducible, and a
grant naming no `weekly_notes` family authorizes no run this executor can honour any part of.

**Worked example.** intro-stats' standing selection is
`control_profile:authoring_weekly_course_page_instructor_supported_lesson`, recorded in the 2026-07-30
ratification
([`../decisions/authoring/weekly_course_profile_ratification.yml`](../decisions/authoring/weekly_course_profile_ratification.yml))
on measured role coverage — 6/7 and 5/7 on the sampled weeks against 1/14 under the assembled default — and
recorded there rather than inferred from the course name or contents. An AW-2 grant for intro-stats pins
that selection (with its anatomy and site-layout profiles) in the `weekly_notes` family's composition; it
does not re-derive it.

## 4. How `runnable()` becomes reachable

`course_production_grant.runnable_verdict(grant, root=None, ledger_root=None)`.

Runnability is a **joint property of a grant and the world** — never a field on any record. All of the
following must hold, and each is re-derived rather than trusted:

- the grant is well formed (`shape_problems` empty) and names a genuine human;
- the charter re-reads from disk, re-digests to `charter_digest`, charters the same course, and carries an
  explicit `human_confirmed` authority status;
- every family's composition resolves against the registry-known profiles at the exact pinned id **and**
  exact version, all three slots;
- the unit list is non-empty and every unit's families are declared families;
- purpose, lane, surface, and authorization are exactly `author` / `authoring` / `public` / `draft`;
- the grant is not revoked and its single use is neither spent nor dangling (and the ledger verifies);
- the authorized target root resolves, is lineage-clean, and is disjoint from every accepted or public tree.

Evaluating runnability writes nothing, mutates nothing, and does not spend the grant. Nothing writes an
authorization status into the charter, the profiles, or the grant itself: a record that *claims* its
authorization was granted is still not runnable, because a claim is a field in a record and a grant is a
human act recorded in a separate one.

## 4a. The effective run-level authorization gate

The operation derives its own gate from the validated grant and records it on the verdict and the receipt
only:

```yaml
effective_run_authorization:
  required: draft
  grant_id: ...
  authorized_by: ...
  status: passed_by_human       # not_started with no grant; blocked when validation fails
  recorded_on_the_charter: false
```

`passed_by_human` is the only passing value, and only a validated human grant produces it. The gate carries
its own caveat on its face (`authorization_is_not_execution`): a passed gate says the operation **may**
run; it does not say it ran, that it succeeded, or that anything it produced is any good.

## 5. Single use, monotonic at the write boundary

The human's grant record is **never edited to say it was used**; use is recorded in a separate ledger at
`<state_root>/_state/authoring_production/grant_exercises/<grant_id>.yml` (schema_type
`course_production_grant_exercise`, schema version 0.1.0). The discipline is AW-1's, carried whole, and the
sequence in `_course_production.produce` is:

```text
reserved        appended immediately before the run may write. Nothing is written.
write_started   THE BOUNDARY — appended BEFORE the course root is created. The grant is SPENT, permanently.
exercised_successfully | exercised_failed   the terminal event, settled in a finally block
released        only when the run stopped BEFORE the boundary; nothing was written, the grant is unused
```

Everything that can refuse before the reservation does so — the grant measure, the request/grant match, the
week pre-composition, the figure verification all run first, so a refused run never opens a reservation at
all. Between `reserve` and the boundary, a refusal (for instance, an already-existing course root) settles
as `released` and the grant is still unused. Past `write_started`, nothing returns it: a run that fails
mid-staging deletes the partial course tree so no fragment survives, **and the grant stays spent anyway**,
because use is crossing the authorized write boundary, not the state the filesystem happens to end in. The
direction of the residual risk is deliberate and unchanged from AW-1: a crash between the boundary event
and the first byte spends a grant that wrote nothing, and the cost of being wrong that way is one re-issued
grant rather than two runs on one approval.

The whole check/reserve/write/settle lifecycle runs under an exclusive per-grant LOCAL lock: two
ordinary concurrent invocations cannot both cross the boundary, a contending or stale lock fails closed
with the holder named and is never auto-released, and ledger writes are atomic whole-file replacements, so
a crash leaves the previous whole ledger rather than a torn one. Under that lock, before anything is
reserved, the grant FILE itself is re-read and its raw source digest must equal the preflight grant's —
a grant edited, revoked, or replaced between preflight and the locked snapshot refuses as **grant
drift**, reserving nothing, spending nothing, creating no target, and touching no ledger or witness
evidence — and the final runnable verdict and every final authorization decision (the fresh charter
read and digest match, the charter-governed content equality, the world measurements, the reservation)
run against that fresh locked object, never the preflight one. The preflight request↔grant match is
deliberately NOT re-derived under the lock: it carries forward because the locked grant is
byte-identical, by raw digest, to the grant the request was matched against — a claim about digest
equality, not a second reading of the request's confirmation fields. At the boundary the run also appends a
row to a local PER-GRANT boundary witness (`<grant>.witness.yml`, beside its ledger — per-grant so
concurrent distinct grants never race on a shared record), so deleting an INDIVIDUAL exercised ledger is
detected and reads as spent. THE CLAIM CEILING, STATED PLAINLY: all of this is a local, single-operator,
honest-operator guarantee. It is not cryptographic identity, not tamper-proof storage, and it does not
survive deletion of ALL local state (ledgers and witness together); a guarantee past that ceiling would
need an external trusted anchor, which is a human decision this model does not invent. Cleanup after a
failed staging removes only a course root this invocation itself demonstrably created (its own
`os.makedirs` succeeded); a pre-existing or rival tree is never deleted. There is likewise no alternate
ledger root a production caller can select: the exercise ledger lives with the world being measured, and
the same base answers runnability, reservation, and settlement.

## 5a. The ledger is an ordered, chained history

Each event carries a contiguous `seq` and a `chain_sha256` covering every one of its own fields and the
previous link; the per-link computation is AW-1's own (`authoring_draft_grant._chain_link`, aliased rather
than re-implemented, so the two ledgers cannot drift in meaning), and only the seed differs —
`course_production_grant_exercise/0.1.0` — so the two ledgers stay distinguishable. `verify_ledger`
recomputes the chain and enforces the ordering rules that make the terminal interpretation monotonic: one
reservation per run, one boundary crossing, one terminal event, no `released` after a crossing, nothing
after a release. A deleted, reordered, duplicated, truncated, or rewritten event is **reported rather than
obeyed**; an unverifiable ledger reads as a spent grant; extending a ledger that does not verify is
refused. There is deliberately no release or recovery command for an exercised or dangling grant —
re-issuing is a human act.

Reading the history yields `not_exercised`, `exercised_successfully`, or `exercised_failed` — operation
outcomes, deliberately not gate statuses and not a lifecycle. Two readings fail closed: an unsettled
reservation (`reserved_unsettled`) and a history that does not verify.

## 6. The executor

`scripts/_course_production.py`, behind `authoring_cli.py`'s bounded `produce` subcommand
(`runbook:authoring:produce_course_draft`). It is a **wrapper around the bounded Authoring runtime, not a
parallel runtime**: it composes one course-production run from exactly the three bounded operations the
runtime already has (`intake_diagnose`, `author_course_shell`, `author_week_slice`), every record it stages
is compiled by `_authoring_runtime`'s own seams, and the record-level verdicts come from the same shared
checks that judge an AW-0 candidate.

It composes `execute()` from its seams rather than calling it whole, for three stated reasons, each of
which would otherwise have to be silently un-decided: `execute` stages beside its target and promotes
atomically, which writes bytes outside the grant's authorized root; its assembled-candidate gate enforces
AW-0's closed source vocabulary, which the AW-2 candidate legitimately exceeds (staged figures, the
produce-level `_state` records); and it has no seam to interleave a verified asset reference into a page
mid-staging. The seams run in `execute`'s own order, inside the authorized root, and the wrapper adds
nothing those seams already decide.

**The request may only ask for exactly what the human granted.** `request_grant_problems` refuses — before
any write, never narrowing to the intersection — a request whose operations are not exactly the three
bounded ones, whose course or deciding human differs from the grant's, whose charter confirmation names a
different record or confirmer, whose weeks are not exactly the grant's enumerated units, whose resolved
profile bindings (re-derived from the resolver's own pins, not from request prose) differ from the grant's
composition pins in id or version, whose declared `output.course_root` is not the grant's authorized root,
or which carries the synthetic fixture vocabulary beside the grant's verified asset path. The shell's Labs chrome
follows the decided posture rather than a refusal: a pinned site layout that selects a Labs navigation
section, with no lab family granted, stages only the shared runtime's honest non-production Labs stub
("no lab drafts are included in this bounded request") — it implies no lab production and silently adds
no family. A grant that NAMES a lab/workshop family still refuses as unhomed
(`needs_owner_decision_unhomed_artifact_family`, blocking question `lab_workshop_page_family_is_unhomed`)
before any write.

**The effective charter is bound to the output, not merely named by it.** The request identifies the
effective charter it was drafted against (`charter_binding`: charter_ref + canonical charter_digest) and
both must match the grant's binding; the executor then re-reads the bound charter and equality-validates
the staged charter-bearing records' governed content — course, course_intent, audience, constraints, and
outcomes where the charter records them — refusing before any write when a request kept the title and the
confirmation but changed what the human actually confirmed. The validation is recorded at
`_state/intake/charter_binding.yml`. A charter may evolve BEFORE grant issuance through an explicit,
bounded, human-confirmed revision record (`contract:course_charter_revision`: base digest, effective
digest, named human, confirmation); the grant binds the revision's EFFECTIVE charter and names the
revision, whose lineage is verified whenever the base record is still on disk. The chronology claim is
EXACT: the revision must be PROVEN to precede grant issuance, never presumed to. A strictly earlier
calendar day proves it at any precision; on the same day only a pair of full timestamps with the
revision strictly earlier proves it — equal timestamps, a later same-day timestamp, or same-day
date-only values (on either record) leave the order unprovable and refuse. There is no interactive
intake, no automatic confirmation, and no post-grant override path. Week-level pedagogical prose remains a
draft input under the grant — the charter governs scope facts, not prose.

**The prose is model-drafted, said honestly.** Under this grant the operating assistant drafted the
substantive pedagogical prose (it arrives in the request's week fields), and every produced page record
carries exactly `model_drafted_under_grant` — the label is a module constant
(`course_production_grant.PROVENANCE_LABEL`) so an honest claim cannot drift in spelling — on
`provenance_owner` and `prose_authorship`, with the grant id on `drafted_under_grant` and human review
recorded as reserved. The page itself carries a compiler-owned "Prose provenance" section stating the same
thing in public view. The shared compiler's default provenance names a human author and would be a
laundered claim on this run, which is why the executor overwrites it, every page, no exception.

Generated pages pass the same scans the assembled-candidate gate applies — no mutable front matter, the
private/graded-content scan, the unsafe-markup scan, the unsafe-directive scan — with exactly one owned
exception: the single bounded figure-reference form the executor itself composes from a verified staged
asset (stripped before the directive scan, and only that form). Request prose still passes the stricter
shared input scan unchanged.

## 7. Session-rendered figures — verified and staged, never rendered and never trusted

Visual production is in scope, split along the harness boundary. Figures are **rendered in the authoring
session** (matplotlib or similar), outside the harness — the stdlib-only rule is not bent. The executor
**verifies and stages**; it renders nothing and trusts no session claim it cannot measure.

The request supplies `session_rendered_assets`: each entry binds one declared `visual_id` to one local
asset file. `verify_session_assets` runs **before the grant is reserved**, and fails closed on every
structural fact: a declared visual with no supplied asset, a supplied asset no visual plan declares, a
second asset for the same visual, a unit mismatch, a non-regular or link-like file, a suffix outside
`.svg`/`.png`, an empty or oversized file (4 MiB bound), and a recorded `sha256` that does not match the
file's bytes — refused, not re-hashed into agreement. These are **structural findings** per the contract,
not advisory ones. `_stage_figure` then copies each verified asset below the target root
(`assets/figures/<unit-id>/`), re-hashes the staged bytes against the verified source, and the page
references it through the one bounded image form — caption, `../assets/figures/...` path, and a mandatory
`fig-alt` text, all length- and charset-bounded. The visual plan learns its staged binding (path, both
digests, alt text) only after the shared assembly runs, so the shared compiler never emits a second,
fig-alt-less image form. An asset is staged because it exists and hashes, not because the session says it
was made.

## 8. Independent observation

After each page is written, the staged bytes are handed to `check:page_observed_anatomy` and
`check:page_observed_visual_evidence` — the same two checks that judge a produced course page and an AW-1
candidate, unmodified, with no privileged path for something this operation wrote. They read the written
page and the staged assets below the target root, never the request and never the session's account of
itself. Where the granted family's pinned composition selects no course-family anatomy profile, each
property is recorded `not_started` **with its reason** rather than dropped — an absent record is
indistinguishable from a passing one, which is why the runbook declares the observed checks instead of
leaving them optional. `check:week_visual_links` reconciles each unit's declared visuals against the
written evidence the same way the bounded runtime's runs are reconciled.

## 9. Advisory bars — warn-only, and surfaced in full

Nothing here re-litigates the ratified measurement doctrine: density, instructional extent, and visual
sufficiency **never gate** — they stay warn-only per the preserved v2 doctrine — and anatomy findings are
structural exactly per the ratified, selected profile pinned in the family's composition, and per that
profile only.

What AW-2 adds is a reporting obligation, not a gate. Every advisory warning and every warning-status
property from every check the run touches is collected — course-scoped checks once, unit-scoped checks with
their unit ids (and deliberately not both, because a doubled list reads as more findings than the run had)
— and surfaced in **three places**: the per-unit production record's `advisory_shortfalls`, the course run
report's Warnings section (each with its unit, check, property, and detail), and the receipt's
`advisory_shortfalls`. None is absorbed by summarization: a draft produced under model-drafted prose
authority is reviewed by a human who needs the whole advisory picture, not the part that survived
summarization.

## 10. The report and the receipt

The course run report carries the six canonical sections of `contract:run_report` with
`authoring_run_scope: full_course` (or `full_course_express`), so `check:visual_decision_summary` binds:
one row per granted unit — decision, rationale, staged-asset status. It names the ledger and states where
the disposition lives (in the ledger, never edited onto the grant), lists every advisory shortfall, and is
itself validated by `check:run_report_structure` — a report that fails its own structural check refuses the
run rather than shipping a malformed account.

The durable receipt (`course_production_receipt`, at `_state/authoring/production_receipt.yml` below the
target root) separates, without blurring: run identity and attributes · grant identity, file digest, and
the effective authorization gate · the exercise ledger and its boundary statement · the family composition
bindings as granted and re-resolved · the granted units and their pages · every staged visual asset with
both digests · the prose-provenance statement · per-unit observations · checks · advisory shortfalls · the
source and state-evidence digests of what was actually staged. The grant-structure obligation is recorded
as it actually ran: the registered `check:course_production_grant_structure` validates the GRANT RECORD'S
STRUCTURE and executes for real inside the locked preflight (`runnable_verdict`), before any reservation,
target creation, or ledger write, and the receipt carries that real result. Dynamic world measurements —
charter digest and content, profile pins against the registry, target boundary, ledger and witness state —
are the RUNTIME preflight's, repeated from fresh state under the per-grant lock; the checker does not
independently re-measure them, and nothing claims it does. The receipt never calls a candidate approved,
promoted, publishable, or release-ready, and carries no field a later step could read as any of those.

## 11. What does NOT exist

Stated as a list because each absence is load-bearing:

- **No apply.** Nothing copies a candidate into an accepted course or overwrites governed material; the
  target root is refused if it even overlaps one.
- **No promotion, no publication, no deployment, no release.** No operation, flag, or field. The only
  local-render exception is the separate bounded `render` command, which accepts a generated draft
  candidate, writes only that candidate's `_site/`, requires disabled code execution, and never deploys.
- **No LMS path.** No LMS write, and no read of private assessment material; assessment appears on a page
  by shape only.
- **No intent routing.** The grant names everything: families from class structure, units enumerated,
  compositions pinned. Nothing infers a family, routes an unhomed one to a closest fit, widens a unit list,
  or treats an omission as "all of them".
- **No grant minting.** `course_production_grant.py` loads, measures, and refuses; there is no function
  that mints, issues, forges, upgrades, or self-signs, and `validate_v3_course_production.py` discharges
  that absence by source inspection.

The `grants_no_authority` block makes the first three part of what the human signed: all seven keys must be
present and exactly `false`, so the negative space is a signed fact rather than an inference from silence.

## 12. The claim ceiling — what AW-2 does and does not demonstrate

**Grant authorship is policy-attributed, not authenticated.** `authorized_by` is checked against the
repository's known automation and fabrication markers. That is a policy gate, not cryptographic identity
authentication: nothing verifies that the person named wrote the file, and anyone who can write the grant
file can write any name into it. The Polish write authorization and AW-1 record the same limitation, and
AW-2 neither improves on it nor pretends to.

**Substantive pedagogical prose is model-drafted under an explicit human grant.** This is a deliberate,
human-decided pivot from AW-1's ceiling — there, every teaching beat came from a human supplement or the
artifact on disk, and the harness refused placeholder text rather than writing any. Here, the grant's
`prose_authority` block explicitly authorizes the operating assistant to draft the lesson prose, and the
pivot was decided by Matt Hester in-session on 2026-08-04, not discovered in an implementation. The
permission is exactly as wide as the grant and no wider, and the provenance is honest by construction:
every page record and every page says `model_drafted_under_grant`, never laundered into human authorship
and never omitted.

**What the harness contributes** is structure, verification, confinement, and independent evaluation: the
granted composition applied per family, the staged bytes confined to the one authorized root, the figures
verified by hash rather than trusted, the observers' findings, and the whole advisory picture on the
report.

**AW-2 does not prove** that a model-drafted course is mathematically or statistically correct, that it
teaches well, that it meets accessibility conformance, or that any of it should ever be applied, promoted,
or released. Those are human-reserved and untested by anything here. A clean observation means the
artifact carries what the resolved composition expects to be able to *see* — and a draft is **never**
reported release-ready, by any record this path writes.

## 13. Known limitations (explicit, not overstated)

- **One producible family in 0.1.0.** `weekly_notes`, through `author_week_slice`. The lab/workshop family
  is unhomed by owner decision and stops the run with `needs_owner_decision_unhomed_artifact_family`; any
  other granted family is refused as unproducible. The grant grammar is wider than the executor on purpose:
  the refusal names the gap instead of a silent skip wearing a pass.
- **One visual per unit.** Each unit's plan declares at most one `visual_id`, and one asset binds to it.
  A multi-figure page needs its own bounded extension.
- **Request prose passes the strict input guard unchanged.** The only figure syntax a page can carry is
  the one bounded, compiler-owned form composed from a verified staged asset.
- **Executable-claims capture is not part of this runbook at 0.1.0** — a recorded determination on the
  runbook, with its re-evaluation trigger, not an omission.
- **Staged figures are source, not render resources.** The generated `_quarto.yml` does not list `assets/`
  as a render resource in 0.1.0; the receipt says so, and the bounded render command remains the only
  local-render path.
- **No cryptographic identity**, as §12 records.
- **Reparse-point redirection is closed for the static case, not for a concurrent race**, exactly as
  `polish-change-authorization-model.md` §"Known limitations" records; that adversary already holds write
  access to the target tree.
- **A dangling reservation is unrecoverable by design**, and a run that fails past the boundary spends the
  grant even though the partial course tree is deleted. Re-issuing is a human act.

**One line:** a named human issues one digest-bound, single-use `draft` grant naming the course's own
artifact families with one pinned composition each; that makes exactly one bounded course-production run
runnable, confined to one staging root, drafting prose the provenance honestly calls
`model_drafted_under_grant` and staging session-rendered figures it verified by hash; the existing
observers judge the staged bytes, every advisory shortfall reaches the report, and there is no path from
there into any course.
