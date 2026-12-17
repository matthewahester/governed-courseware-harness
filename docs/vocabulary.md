# Vocabulary — curriculum-agent-v3

> The load-bearing nouns of the v3 control plane. New terminology is introduced only when it **removes**
> an old word. v3 carries the v2 object set forward, retires `refine`/`refinement`, and adds the Polish
> Toolkit vocabulary.

## Primary objects

| Object | Definition |
|---|---|
| **harness** | the human-governed control plane itself — the system |
| **run** | a bounded, authorized operation that extends or improves a governed course object and reports what changed |
| **charter** | the confirmed, narrative design rationale + identity + authorization + first slice (for owner groundwork); governs on conflict |
| **control** | one named, typed obligation or capability a run operates under |
| **selected control set** | the resolved controls (+ tools, artifact contracts, checks, gates) that bind **this** run |
| **runbook** | an ordered, resumable procedure a run follows |
| **artifact contract** | the required shape + provenance + boundary obligations of a produced/repaired artifact |
| **check** | an advisory or structural verification that produces **evidence** (never certifies) |
| **gate** | a **blocking** condition in the run sequence; one typed status, one owner |
| **state** | durable per-course `_state/` — the resumable record (for Polish, the persistent `polish_workspace`) |
| **run report** | the honest end-of-run account, sections kept separate |
| **Polish Toolkit** | the persistent, interactive, writing-capable capability that improves *existing* artifacts; owns no domain — its writes are owner-scoped ([`polish-model.md`](polish-model.md)) |

## Run attributes

```yaml
purpose:        diagnose | author | assess | polish | review   # `polish` REPLACES the retired `refine`
lane:           authoring | assessment_production              # the two owner lanes; `refinement` is RETIRED
review_cadence: continuous | checkpointed | batch
authorization:  diagnose | draft | produce_private | promote_public | release
target_surface: private | public | lms
```

- **purpose** — what the run is *for*. `polish` = an improvement of existing artifacts (inspection is
  lane-less; repair is an owner-scoped write). `review` = read-only verification/audit.
- **lane** — which owner writes. Exactly `authoring | assessment_production`. `diagnose`/`review`/Polish
  inspection may run **without** a lane. Polish is a **purpose**, not a lane.
- **authorization** — escalating left→right; **never self-escalated**. `release` only prepares/stages;
  the flip is human-reserved.
- **target_surface** — where output may land; `public` must pass boundary/source/accessibility controls.

## Three typed vocabularies — reused, no new ladder

v3 reuses the v2 vocabularies unchanged and adds **no** readiness ladder:

```text
# control level          reference · advisory · required_trace · strict_completeness · blocking_gate
# decision authority     automated · reviewer · human_reserved
# gate status            not_applicable · not_started · evidence_missing · warning · blocked ·
#                        ready_for_human_review · passed_by_human · passed_automated · deferred_with_reason
```

## Polish workflow enums — NON-ordinal, distinct from `gate_status`

Finding **disposition** and change-batch **lifecycle** are small **non-ordinal workflow enums**. They
track a record's *position in the Polish process* — they are **not** a readiness ladder and they
**never** overload `gate_status`:

```text
finding_disposition:     open · answered · selected · deferred · suppressed · resolved · rejected · routed
change_batch_lifecycle:  drafted · previewed · authorized · applied · rechecked · rolled_back · superseded · abandoned
```

A finding carries **three orthogonal axes**: `finding_class` (authority routing) · a workflow enum
(process position) · `gate_status` (readiness of a check). They are never collapsed into one.

## Production-path vocabulary — plan, approval, package, and the technical verbs

*(added 2026-09-08; the implemented meanings shared by Course Draft, Assessment Draft/Program, and the
Weekly Instructor Guide/Instructor Guide Program. These are DEFINITIONS of existing behavior; nothing
here adds a state, an enum value, or an interface. What each path currently selects is catalogued in
[`production-profiles.md`](production-profiles.md).)*

| Term | Exact implemented meaning |
|---|---|
| **plan** | the governed, digest-scoped statement of ONE operation's material identity — its sources, its scope, its profile pins, its declared destinations, and its ceiling. Its **canonical digest** is what an approval binds, so any material change is a different plan. Three things differ by workflow and are stated in the tables below: how sources are bound, what "resolving" does, and how many destinations the plan declares. |
| **approval** | ONE named human's recorded affirmative answer to ONE plain-language question about ONE resolved plan. The `*-approve` interfaces **record** a decision already made; they never make one, and declining records nothing. An approval authorizes bounded production from that exact plan and nothing else. A **projected child approval** is not a second decision: in both Programs the per-child approvals are strict projections of the one recorded parent decision, carrying the parent question the human actually answered, and may authorize nothing the approved parent plan did not already fix by digest. |
| **guide** | the readable instructor-facing artifact of the Weekly Instructor Guide path: the composed markdown and the clean teacher PDF. |
| **structured guide record** | the canonical validated record the readable guide is composed FROM (`contract:weekly_instructor_guide_document`). The guide is a record first and a document second: the record is validated against the plan and the contract BEFORE anything is composed or rendered. |
| **package** | the closed produced tree of ONE operation — the artifact plus its frozen governed records (plan, approval, record, render evidence, manifest, receipt, run report, revision lineage). Course Draft's model-authored input manifest is a **bundle** (`contract:course_draft_bundle`), a different object: the input, not the produced tree. **What is promoted atomically is not the same unit everywhere** — see the atomic-unit table below. |
| **profile** | a governed record of standing document or presentation defaults, pinned into a plan by identity and version plus, depending on the workflow, a governed path and/or a raw digest — the exact pin fields differ and are tabulated in [`production-profiles.md`](production-profiles.md) §1. Not an approval, not an authorization, not pedagogical authority. |
| **program** | the thin whole-course parent over a per-document kernel: it enumerates a complete inventory, records ONE approval, projects strict per-child approvals from it, orchestrates serial production, and reconciles produced/held/deferred. A program composes and renders nothing itself — the child kernel owns that. |
| **revision** | a CONTENT change swapped into a produced package under its UNCHANGED approved plan and approval. A material plan change is not a revision: it refuses as MATERIAL DRIFT and takes a revised plan and a fresh approval. |
| **rerender** | a technical regeneration of a produced artifact's rendered representations under the LIVE unchanged approval. Render evidence changes; the approved record and its composition do not. |
| **recovery** | deterministic continuation or reconstruction after interruption, under the same unchanged approval. It is re-entry into the existing commands, not a separate authorization: a settled interruption, an exactly reconstructed lost tree, and an idempotent repeat all reuse the approval already recorded. |

### Where the shared words differ in the implementations

*(added 2026-09-09. The definitions above give the shared meaning; these tables carry the
differences, because forcing five kernels and parents into one schema would describe none of them.)*

**How a plan binds its sources.**

| Workflow | Binding |
|---|---|
| Course Draft | the syllabus is bound by path and SHA-256 |
| Weekly Instructor Guide | four authorities — the official syllabus, the canonical schedule, the public course members, and the named instructor input — are bound by path and digest. The fifth, the **optional assessment projection**, is byte-bound ONLY when it is present: its `status` is `available` (then, and only then, `path` + `sha256`, re-read and re-hashed at every seam), `not_applicable` (a week with no assessment, with a reason), or `absent` (with a reason AND an `essential` boolean, which makes absence an unresolved blocker when essential). Absence is represented honestly, never silently, and never reconstructed. |
| Assessment Draft / Program | **not every source is byte-bound.** The plan admits four declared access forms — a local file (path + `sha256`), a local manifest (`manifest_path` + `manifest_sha256`), a **URL reference**, and a **described-only** source. The resolver marks each source's `verification` from its declared access, so a reference or described source is carried explicitly as *unverified* rather than silently treated as bound. |

**What "resolving" actually does.**

Four different operations get loosely called "resolving", and only the first two write nothing:

| Operation | Writes? |
|---|---|
| resolving a **standing default** (all workflows) | **no** — a pure lookup against the selector and its epoch. It yields a plan and never a write, and the Weekly Guide epoch records that explicitly. |
| the pure **plan resolver** — `resolve_plan` in Course Draft, Assessment Draft, and the standalone Weekly Guide | **no** — the resolved plan mapping is returned; no governed surface and no session artifact is written |
| the **`*-plan` command** in every workflow (`prepare_plan`) | **yes, scoped input artifacts.** It emits the digest-scoped resolved plan, the plain-language approval summary, and the UNFILLED approval template beside the plan in the operator's own session input root. Nothing is written under `_state`, no approval exists, and declining afterwards leaves no approval, production, or lifecycle state. |
| **Assessment Program** and **Instructor Guide Program** plan resolution | **yes, scoped input artifacts — inside the resolver itself.** Both Program resolvers derive each child plan, write it into the session input root through the child kernel's own immutable-artifact seam (`ad._write_scoped` into `children/`; `wig._write_scoped` beside the program request), and call the child kernel's `prepare_plan` for each. The Instructor Guide Program's own docstring states the boundary: resolution **writes no course output**, and its only writes are the digest-scoped child working artifacts inside the session input root. A second, differing program in one session folder refuses rather than overwriting what a human already read. |

None of these writes is an approval or a production authorization, and none of them touches a course,
a delivery surface, or `_state`. What separates the two Programs from the standalone kernels is only
that their *resolvers* write, where a standalone kernel's resolver does not and its `*-plan` command
does.

**What one target root means.**

| Workflow | Declared destinations |
|---|---|
| Course Draft, Assessment Draft | one target root |
| Weekly Instructor Guide | **two** — the governed private package root, and a separate clean-PDF delivery path outside it. An internal file standing beside the delivered PDF is a stop-and-flag event. |
| Instructor Guide Program | a program target root **and** a delivery root with distinct per-week directories |

**What is promoted atomically.**

| Workflow | The atomic unit |
|---|---|
| Course Draft, Assessment Draft, Weekly Instructor Guide | the produced package tree, built in owned same-volume staging, validated there, and promoted in one rename |
| Assessment Program, Instructor Guide Program | **the final parent records subtree only.** Children are produced progressively, one at a time, through the child kernel's own promotion. The whole Program package does not appear in a single rename; an owned incompleteness marker stands over the target until the parent records are promoted, and unexplained state is never adopted. |

**Approval is not acceptance.** Production may make an artifact `ready_for_human_review` — the
canonical `gate_status` word, and the ceiling of every normal path. A human's later judgment that an
artifact is fit to teach from, hand to someone, publish, or release is a **separate human decision**
that this repository does not record as a machine state. There is deliberately **no**
`accepted_for_use` and **no** `ready_for_instructor_review` value, in `gate_status` or anywhere else,
and no interface exists to record instructor acceptance. Saying "the plan is approved before
production, and the artifact is accepted by a human afterwards" is accurate prose about two different
kinds of act; it names no new state.

**Product names, and the ones that are documentation aliases only.** *Weekly Instructor Guide* and
*Instructor Guide Program* are the existing identities and are unchanged. "Full-term set of Weekly
Instructor Guides" is explanatory prose for what the Program produces — there is no combined binder,
and `ceiling.no_binder` is exactly true. *Instructor Support* may be used as an umbrella
documentation category; it is never an owner, a lane, or a runtime product. *Restricted Assessment
Materials Package* is a clearly identified DISPLAY ALIAS for the existing
[`contract:instructor_companion_package`](../contracts/assessment_production/instructor_companion_package.yml)
— the Assessment-Production-owned, separately inventoried private collection of keys, worked
solutions, rubric internals, verification references, instructor notes, and secure metadata that pairs
with a student package and is never merged into it. The alias renames no record, changes no id or
title, and supplies no executor capability. *Class Session Brief* is a PROPOSED display alias only; no
product, profile, or contract carries that name, and none is created for it here.

### Registers — how a Weekly Instructor Guide attributes each claim

Every atomic claim in a guide record carries exactly ONE register, and attribution is total and
exclusive **in the record**:

```text
derived            an observation naming the bound source it was read from
selected           a named human's recorded teaching decision, never inferred
guide_suggestion   teaching support the model drafted under the approved plan, reviewed by nobody
common             a course commitment carried by reference from the official syllabus
```

An unresolved decision is not a register: it is an entry in the record's `open_questions`, carrying its
own id, its control reference, and its status, and it is resolved by a human or not at all.

The RENDERED page prints **no register mark, label, or legend** — that is the selected presentation,
and the composed text is screened for the bracketed register tokens so one cannot leak. Attribution
stays available by reading the record. Short explanatory wording such as "suggested pacing" is
ordinary point-of-use prose keeping a drafted claim honest where it is read; it is not a fifth register
and not a new grammar. There is no observed-classroom-note register: post-use observation belongs to a
human-authored record outside the teacher-facing artifact.

### Source authority is per field, not one universal precedence rule

Each path names what governs which fields, and the harness enforces what it can mechanically check.
The Weekly Instructor Guide plan carries the fullest version
([`contract:weekly_instructor_guide_plan`](../contracts/authoring/weekly_instructor_guide_plan.yml),
`the_source_authority_hierarchy`): the official syllabus governs obligations, course identity, public
outcomes, and the assessment inventory; the canonical schedule governs dates, meetings, cancellations,
and week boundaries; the live public course governs instructional sequence and available material; the
optional closed assessment projection carries public metadata only; and named instructor input governs
pedagogy, pacing, emphasis, examples, and in-term changes. **A lower authority may supplement but may
never silently override a higher one** — a public page or an instructor decision that declares an
assessment obligation refuses BY NAME, as does a projected family the syllabus inventory does not
carry. A contradiction the harness cannot mechanically refuse is **not discovered**: what is disclosed
as an unresolved conflict, and resolved by nobody, is exactly what the request itself declared as a
known conflict (see "What the conflict posture actually promises" below). Assessment Program states
the same principle for its own scope: the official
syllabus alone determines the assessment inventory, and the plan grammar has no field by which a public
page or a presentation profile could declare a family, weight, cadence, or date.

Two things this is not. It is not a universal precedence rule for the repository — each path declares
its own field map. And it is not a promise that contradictions are discovered. Both limits are worth
stating exactly, because they are the two places where this machinery is easiest to over-read.

### What the quotation checks establish, and what they do not

Quoted-passage membership, token corroboration, source identity, and semantic interpretation are four
different things, and no component performs the last one.

| Check | Component | What it establishes |
|---|---|---|
| **passage membership** | `_weekly_instructor_guide.py` — each fact's `evidence` is whitespace-normalized and required to appear in the bound syllabus text | only that the quoted passage really is in the syllabus. The refusal it produces is `SYLLABUS EVIDENCE MISMATCH`, raised when the **quoted passage is absent from the bound text** — not when the fact's `statement` is untrue. The structural checker validates that a fact carries a `statement` and an `evidence` field of the right shape; **nothing compares the two.** |
| **passage membership + token corroboration** | `_assessment_program.py` — each declared family weight, cadence, excluded date and term boundary carries its own quote, and the structural checker additionally requires the fact's own tokens to appear in that passage | two mechanical things: the passage is in the syllabus, and the fact's tokens are in the passage |
| **source identity** | both — path and SHA-256 binding, plus re-extraction against a recorded text digest in the Program | that the bytes read are the bytes bound, and that the extraction still reproduces the recorded reading |
| **semantic interpretation** | **none** | nothing establishes that the claimed statement FOLLOWS from the quoted passage. A valid quote is not entailment. A cadence that cannot be corroborated mechanically is carried as `human_interpreted` and shown to the human AS an interpretation. |

### What the conflict posture actually promises

The weekly kernel does **not** discover contradictions in general, and its own code says so. It does
exactly two things:

- it **refuses the enumerated contradictions it can measure mechanically** — a public page or an
  instructor decision declaring a course obligation; a projected family absent from the syllabus
  inventory; a meeting hint the schedule week does not meet; an identity that disagrees across
  records;
- it **discloses exactly the conflicts the request already declared**, carried from the plan's
  `declared_known_conflicts` into the resolved plan's `conflicts`, each marked
  `disposition: disclosed_unresolved`.

It never claims an undeclared, unmeasurable contradiction was found, and it resolves nothing in
either direction. **An undeclared conflict is not automatically discovered, and silence is therefore
not evidence of consistency.** Reading the sources against each other stays human.

### Course version and offering are different scopes

A **course version** is a term-specific, source-bound implementation of a course that may be shared
across sections. An **offering** is one actual scheduled instance of it, with real meetings, dates, and
times. The distinction is load-bearing because the normal Weekly Instructor Guide is
**offering-bound**: dates, weekdays, slots, and times reach the page ONLY through the plan's
schedule-derived meeting instances, and the plan's `course` block names `{label, title, term, version,
offering}` explicitly. An earlier proposal for a section-neutral, course-version-only weekly product
was **superseded** by that decision. The guide still carries no roster, no individual accommodation, no
section LMS detail, and no student record, and the only person it may print is an instructor the plan
explicitly carries.

## Evidence-observation vocabulary — what the source observer proves

*(added 2026-07-30; declared as values in `control_profile:base_invariant` `settings.evidence_observation_policy`,
a locked invariant layer)*

Seven distinct things were once carried by the phrase "rendered output", and the shorter phrase overstated
the longer one. A setting name may **not** imply a stronger observation than the harness performs.

```text
source_declaration_observed        YES  — the artifact's own bytes declare the construct
local_output_asset_probe           YES  — existence only, inside the artifact root only
render_time_output_disposition     NOT EVALUATED — a `fig-` labelled executable chunk's output exists only
                                          after Quarto runs. Reported not_evaluated, NEVER `absent`.
final_rendering_inspected          NO   — nothing opens a rendered HTML or PDF
code_execution_performed           NO   — nothing executes an observed chunk
interpretation_evidence_observed   structural adjacency only — carrier presence, kind, distance, length
interpretation_quality             HUMAN-RESERVED — never observed, never scored
```

The last two are the pair most easily over-read: an interpretation carrier that is present and long enough
looks like "the figure is explained", and what was observed is that some text of an accepted kind sits nearby
and is not too short.

`final_rendering_inspected` and `code_execution_performed` are declared as **values** rather than left
implicit, so a future capability change must edit the layer and say so. A capability that quietly starts
being true is how a limitation becomes a false claim.

**These seven values describe ONE component: the shared source observer over Quarto/Markdown course
pages.** They are not a repository-wide statement that nothing in v3 renders or inspects a rendered
artifact. Other components do, and carry their own evidence for their own artifacts: the Assessment
Draft renderer compiles a PDF, re-screens its extracted text, and records rendered position-mark
evidence; the Weekly Instructor Guide kernel prints twice in independent worlds, compares the two byte
streams without rewriting them into agreement, and re-screens the extracted text of what it printed.
Those paths do not raise this layer's values, and this layer's values do not deny theirs. **A value
here is never flipped because a different component gained a capability** — the layer describes what
the source observer does, and the source observer still does not open a rendered HTML or PDF or
execute an observed chunk.


## Settings layers — page construction vs invariant evidence policy

*(added 2026-07-30)*

A control-profile settings **group** belongs to exactly one of two layers:

| Layer | Answers | May a child change it? |
|---|---|---|
| **page construction** | how an artifact is BUILT — anatomy, extent, examples, practice, outcomes, visual frequency, interpretation | yes, subject to the structural no-relax rule |
| **invariant evidence policy** (`invariant_layer: true`) | how EVIDENCE IS JUDGED — claim tolerance, minimum anchor length, blanket-anchor limits, stale-digest behaviour, and what the observer does and does not inspect | **no**, in either direction |

The `structural` posture is not sufficient for the second layer. The no-weakening guard recognises *a flag
turned off, or a number lowered* — correct for a floor, exactly backwards for a **ceiling**. Raising
`blanket_anchor_distinct_line_limit` from 3 to 50 guts the guard while reading as a tightening. A locked group
removes the question rather than teaching the resolver which numbers point which way.

A composition supplying **no page-construction group** cannot govern an ordinary weekly artifact. That is
reported as a blocking, human-reserved **selection** decision — never resolved by installing a default.

## Retired v2 terms (not active v3 vocabulary)

| v2 term | v3 disposition |
|---|---|
| `rendered_output_required_for_declared_visual` (v3 setting, 2026-07-29 to 2026-07-30) | **retired** — it promised RENDERING, which nothing in v3 performs. Split into `local_output_asset_must_resolve` (a local asset target resolves on disk) and `declared_visual_must_be_observed_in_artifact` (a plan's promised visual appears in the artifact) |
| `refine` (purpose) | **retired** — replaced by `purpose: polish` |
| `refinement` (lane) | **retired** — a lane that owned no writes; Polish is a purpose, not a lane |
| "Assessment Polish & Delivery" (unbuilt v2 module) | **merged** into Assessment Production ownership (assessment side); the separate name retires |
| `course_polish_plan` (static input) | **graduated** to the persistent `polish_workspace` record |
