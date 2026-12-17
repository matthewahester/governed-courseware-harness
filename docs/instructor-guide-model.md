# Instructor Guide — curriculum-agent-v3

> The governing model for the **Instructor Guide** Polish capability: a **compact, private,
> instructor-facing meeting guide** whose shape is declared by a profile, whose facts are **derived** from
> a course that already exists, and whose teaching and presentation choices are **selected** by a named
> human and recorded outside the profile. It **certifies nothing** — not pedagogy, not correctness, not
> pacing, not that a colleague should teach this way. It is a **sibling** of Format and Course Consistency
> and Accessibility Readiness under the Polish Toolkit, not a scope of either. This document is the durable
> design a later implementation points to: **it is the doctrine, not the code**. Related governing models:
> [`polish-model.md`](polish-model.md), [`format-consistency-model.md`](format-consistency-model.md),
> [`accessibility-readiness-model.md`](accessibility-readiness-model.md),
> [`assessment-production-model.md`](assessment-production-model.md),
> [`boundary-model.md`](boundary-model.md), [`authority-model.md`](authority-model.md),
> [`reinspection-model.md`](reinspection-model.md).

## 0. Status, and what "Instructor Guide" is not

**Status.** APPROVED AND ACTIVE, AND — SINCE THE PREPARE TRANCHE — PARTLY RUNNABLE. The profile is
`lifecycle: active` at v0.3.0 under a signed human selection (2026-07-27), so its `required` roles are grounded
rather than advisory. Activation grounds roles and nothing else: it authorizes no write and certifies nothing.

This document remains the **modeling + control + output-design** tranche and is unchanged in substance. It
delivers this document, the doctrine control `policy:instructor_guide`, the profile contract for a new
`template_kind: instructor_guide_profile`, the human-selection contract that activates such a profile, the
first profile instance (`instructor_guide.compact_meeting_notes`), its static checker, a synthetic fixture
corpus, and one **synthetic exemplar** showing the shape.

**What has since been built, and where it is described.** The sentence "It delivers no generator, no analyzer,
no runbook, and no resolver change: nothing here is runnable" was true of this tranche and is **no longer true
of the family**. A separately-authorized implementation tranche added ONE bounded, runnable operation —
Instructor Guide **PREPARE** (`purpose: polish`, `lane: authoring`, `authorization: produce_private`,
`target_surface: private`) — which assembles one private meeting guide and renders a private review PDF of it,
writing only into its own run directory under `_state/`. It is described in
[`instructor-guide-prepare-model.md`](instructor-guide-prepare-model.md), and it discharges the §12
implementation obligations named below. It needed **no resolver change**. The proof ceiling stays **frozen at
three**; no fourth proof was added. Everything this document says about REGISTERS, the closed projection, the
mandatory-empty slots, the claim ceiling, and the boundary is unchanged and is now enforced against produced
guides rather than only against profile records.

**"Instructor Guide" is a product label, not a control-plane noun.** It does **not** become a canonical
enum, an authority level, an owner, a lane, a run purpose, a lifecycle verb, a readiness ladder, or a
`gate_status`. When an operation eventually exists it is `purpose: polish` (existing), its inspection is
lane-less (existing), and its findings use the existing `finding_class` / `disposition` / `gate_status`
vocabularies ([`vocabulary.md`](vocabulary.md)).

**It is not the instructor companion package.** [`contract:instructor_companion_package`](../contracts/assessment_production/instructor_companion_package.yml)
is the Assessment-Production-owned, separately-inventoried companion holding **keys, worked solutions,
rubric internals, verification references, and secure metadata** for a student-final assessment, assembled
under a named `instructor_companion_assembly` grant. An Instructor Guide carries **none of that material,
ever**. The two are kept apart deliberately, and §9 makes the separation structural rather than a matter of
authorial restraint: a guide that acquired key material would be an unregistered second companion package,
sitting outside the separation rule that governs the real one.

**It is not a lesson plan generator and not a full-semester guide.** The unit modeled here is **one class
meeting**. A week-level or term-level rollup is a later, separately-argued widening, not an emergent
property of running this fifteen times.

## 1. Product boundary — what the capability is

The Instructor Guide capability **prepares** a short private document that tells the person standing in the
room what to do in **one meeting** of a course that already exists. Its inputs are artifacts that already
exist ([`OPERATING_RULES.md`](../OPERATING_RULES.md) §11b):

```text
select one meeting of a completed course
  → derive          (read-only: the course's own public pages, sealed syllabus, calendar, and AP metadata)
  → apply the recorded human teaching/presentation selections   (never inferred, never invented)
  → optionally DRAFT teaching support, marked `guide_suggestion` (unreviewed, endorsed by nobody; §3a)
  → shape against the compact meeting-notes profile
  → prepare a guide + targeted questions for what the harness cannot settle
  → hand it to a human                                          (handing it over is a human act, §10)
```

The capability **never decides how to teach**. That sentence stood alone in the first version of this model,
paired with "every pedagogical statement traces to a recorded human selection or it does not appear," and the
second half is no longer true. The capability may now **draft** teaching support — an alternate example, a
pacing suggestion, a likely misconception — provided it is marked `guide_suggestion` and is therefore visibly
nobody's decision (§3a). **Drafting is not deciding**, and the whole weight of the fifth register is holding
that line: a `guide_suggestion` claim is a first draft the harness wrote, unreviewed, endorsed by no one, and
incapable of satisfying anything.

What the harness contributes is therefore **assembly, attribution, drafting, and boundary discipline** —
putting the right derived facts next to the right recorded choices, marking which is which, offering clearly
labelled draft material where a colleague would otherwise face a blank space, and refusing to carry anything
private across a line it may not cross.

## 2. Where it is homed, and why (reuse, not a parallel taxonomy)

Instructor Guide is its **own** Polish tool family, governed by its own doctrine control
`policy:instructor_guide` (a `policy_control`, `owner: polish`, `default_control_level: advisory`,
`decision_authority: reviewer` — the same shape as
[`policy:polish_format_consistency`](../controls/policy/polish_format_consistency.yml) and
[`policy:accessibility_readiness`](../controls/policy/accessibility_readiness.yml)). It is a **sibling**,
not a third scope of either: FC's doctrine is structural page anatomy against a course's own conventions;
Accessibility Readiness evaluates source conditions against a WCAG target; an instructor guide is a
**derived private artifact whose content mixes observed fact with recorded human choice**, which is a
different concern with a different profile kind and different non-claims.

| Concern | Decision | Why not otherwise |
|---|---|---|
| The guide's shape | **New, minimal:** a `template_profile` of a new `template_kind: instructor_guide_profile`, keyed by artifact type + granularity + surface + audience (§8). | A prose template inside a doc has no version, no selection, no checker, and drifts silently. A parallel profile system would fork the resolver and the authority-safety rules. |
| The teaching choices | **Reuse the pattern:** an external human record (`contract:instructor_guide_control_selection`) binds a named human's selections to the profile id **and version**, exactly as `contract:polish_course_family_profile_decision` and `contract:artifact_accessibility_activation_decision` do. | A profile that recorded its own approval would be the reviewed artifact writing its own licence ([`format-consistency-model.md`](format-consistency-model.md)). |
| Reference to private assessments | **New, and closed:** a declared **metadata projection** — a named, finite field set over AP manifests (§7) — with the deny side importing the shared boundary core [`_boundary_terms`](../scripts/_boundary_terms.py). | An open-ended "read the manifest" rule absorbs rather than binds. A second leak lexicon is precisely the parallel divergent scanner `check:boundary_model` exists to forbid. |
| Key / solution / rubric material | **Reuse, untouched:** it stays in `contract:instructor_companion_package` under its own named grant. | A guide carrying keys would be a second, unregistered companion package outside the separation rule. |
| What may be said **publicly** about assessment | **Reuse, untouched:** `contract:assessment_plan_public_outline` still owns the public-safe assessment shape. | Widening the public outline to carry assessment ids, paths, timings, or statuses would be a leak, not a feature. |
| Findings, questions, resumption | **Reuse:** the `polish_findings_ledger` and the read-only inspection entry-type pattern. | No new ledger and no new state record. |
| Freshness / carry-forward | **Reuse:** the five-state plan classification and the reinspection carry-forward ([`reinspection-model.md`](reinspection-model.md)), specialized, never weakened (§11). | A parallel freshness mechanism would fork the version-pinning and the moved-plan guard. |
| Certification of anything | **None.** Caps at `ready_for_human_review`. | Teaching quality, statistical correctness, accessibility, and release stay where they already live ([`authority-model.md`](authority-model.md) §3). |

## 3. Five registers, and why every atomic claim carries exactly one

The central discipline of this model is **register attribution**. Every **atomic claim** in a guide belongs
to exactly one of five registers, and the guide **says which**:

| Register | Instructor-facing label | What it is | Where it comes from | If it is wrong |
|---|---|---|---|---|
| **derived** | *from the course* | an observed fact about the course that already exists | the course's own public pages, sealed syllabus, calendar, and the AP metadata projection (§7) | the source is wrong, or the derivation is; fix the source |
| **selected** | *Matt's choice* | a teaching or presentation choice | a recorded human selection bound to the profile id + version (§5) | the choice was made and can be re-made; it is nobody's error |
| **guide_suggestion** | *draft, unreviewed* | teaching support the **harness itself wrote** | nowhere but the harness; endorsed by no one (§3a) | it is a draft; discard it, that is what drafts are for |
| **common** | **course commitment** | a section-invariant expectation fixed for every section | the **sealed syllabus**, restated by reference and never re-decided (§6) | the syllabus is authoritative; the guide is out of date |
| **section_variable** | *yours to fill* | a fact that belongs to the **receiving** instructor and their own section | nowhere in the producing instructor's material; the guide names the slot and leaves it **empty** (§6) | filling it from the producing section is a defect, and a checkable one |

**The instructor-facing label is part of the control, not decoration.** `common` in particular must render as
**course commitment** (or an equivalent naming the sealed syllabus), because the bare word "common" reads as
"the usual thing we both do" — a shared teaching default — when it actually means *the syllabus committed to
this and neither of us may quietly re-decide it*. A colleague who misreads that one label misreads the only
register that binds them.

**Why this matters more than it looks.** A colleague reading a guide needs to know, per claim, whether they
are being told *what the course is*, *what a colleague chose*, *what the syllabus commits both sections to*,
or *what a machine drafted for them to throw away*. Collapsing any two produces this capability's worst
failure mode: something with no authority behind it read as a requirement. Attribution is therefore **total**
(every atomic claim has a register) and **exclusive** (no atomic claim has two).

**`mixed` is a container, not a register, and it may never obscure attribution.** A role whose material
genuinely spans registers is declared `mixed`, and `mixed` obliges the role to expose **separately attributed
child claims**: each atomic claim inside carries its own register mark, and the reader can see which sentence
is a course fact and which is a colleague's preference. A `mixed` role that renders as one undifferentiated
paragraph has defeated the entire model, so the profile must declare both the contributing registers **and**
that child-claim attribution is required.

> **Where that guarantee actually lives, stated honestly.** `check:instructor_guide_profile` can enforce the
> *declaration* — that a `mixed` role names two or more contributing registers and declares child-claim
> attribution required. It **cannot** enforce that a rendered guide actually marks each child claim, because
> this tranche renders nothing. Enforcing attribution against a produced guide is an implementation-tranche
> obligation (§12), and until it exists the property is prompt- and profile-owned, not code-owned. Saying so
> is the point: a guarantee that reads as code-owned but is human-owned at one hop is the recurring soft spot
> in a harness like this.

## 3a. The `guide_suggestion` register — drafting without deciding

The first version of this model let the harness assemble and attribute, and nothing else: a pedagogical
statement came from a recorded human selection or it did not appear. That was safe and it was too narrow. It
meant a colleague opening a guide for a meeting whose emphasis had not yet been selected found an empty
space and a question, when what they needed was something to react to. Reacting to a draft is faster than
authoring from nothing, and it is also *safer*, because a draft on the page can be seen and rejected while an
unstated assumption cannot.

**What may be drafted.** Alternate examples; solution sketches for those examples; pacing suggestions;
likely misconceptions; alternate explanations; optional questions. All of it is teaching *support* around the
meeting, never a claim about the course and never a substitute for a selection.

**What a `guide_suggestion` claim is.** A first draft, written by the harness, **reviewed by nobody**, carrying no
endorsement from the course, the syllabus, or any instructor. It is offered, not recommended. The guide says
so at the point of use, not only in a legend.

**What a `guide_suggestion` claim may never do:**

- **appear as any other register.** It is never `derived` (it is not a fact about the course), never
  `selected` (nobody chose it), and never `common` (the syllabus says nothing about it);
- **satisfy a required role, close a finding, or ground anything.** A required role is satisfied by its own
  register or it is unsatisfied; drafted filler never counts as coverage. An unselected teaching control is
  still **unselected** and still raises its targeted question (§5) — a `guide_suggestion` draft sits *beside* that
  question, never in place of it, and never suppresses it;
- **become `selected` by being used, kept, or left uncorrected.** Promotion requires a real human selection
  event recorded through `contract:instructor_guide_control_selection`. Silence is not selection, and neither
  is a colleague teaching from a draft;
- **carry or reconstruct private assessment material.** A solution sketch may only ever be for an example the
  guide **itself drafted**. Sketching a solution to a private AP item — or to something recognisably derived
  from one — is the absorption §7 forbids, arriving by a new door. `guide_suggestion` widens what the harness may
  *write*; it widens nothing about what the harness may *read*;
- **assert timing as fact.** A guide_suggestion pacing allocation is a suggestion in the `guide_suggestion` register (§7);
  it is not a declared band and never becomes one.

**The claim ceiling, and what it does not do.** Drafted content is **correctness-sensitive by default**
([`polish-model.md`](polish-model.md) §5): an alternate example's arithmetic, a solution sketch's algebra, or
a misconception's statistical premise may be wrong, and nothing here verifies them. Every `guide_suggestion` claim
therefore caps at `ready_for_human_review`, and no check may advance it. The register introduces no new
ladder; it reuses `gate_status` unchanged.

> **The ceiling bounds the CLAIM, not the artifact's movement, and that gap must be covered by something
> else.** Elsewhere in Polish, `ready_for_human_review` assumes a human eventually closes the finding *inside*
> the harness. A drafted sketch has no such closing event: it leaves in a document a colleague reads as
> teaching material, and handing that document over is an outward-facing human act the harness stops
> governing (§9). Capping the claim makes the harness's self-description accurate; it does not make the
> artifact safe. Three compensating obligations therefore attach, and they are the reason `guide_suggestion` is
> tolerable at all:
>
> 1. a **per-claim `unverified` mark** that renders wherever a `guide_suggestion` claim asserts anything
>    mathematical — not a legend entry, a mark on the claim;
> 2. a line in `provenance_and_limits` stating the guide **contains machine-drafted, unreviewed content**, so
>    the handover decision is made knowing that;
> 3. an explicit statement that **no review event will occur inside the harness** — if nobody checks the
>    sketch, nobody has checked it.

**A required slot is a PRESENCE requirement, and that is not a loophole.** The selected term control `fallback_depth: embedded_example_plus_reference` obliges a guide to carry at least one embedded alternate/fallback example, with deeper practice permitted additionally **by reference**. That sits beside the rule that a `guide_suggestion` role may never be `applicability: required`, and the two are reconciled exactly, not fudged: the `fallback_example` role is **`mixed`** over [`selected`, `guide_suggestion`] with child-claim attribution required. **Requiring the slot obliges the guide to carry an example; it obliges nobody to have checked one.** A child the instructor authored reads `selected`; a child the harness drafted reads `guide_suggestion`, is marked unverified, and satisfies **presence only**. Deeper practice stays by reference so the closed projection is not widened and an instructor-use practice bank stays on the far side of the boundary.

**Every `guide_suggestion` claim binds to the open question it stands beside.** This matters more than it sounds. The
harness already has a mechanism for "we do not know what the human meant": a **targeted question** (§5, §6).
A register that lets the harness *write an answer* instead of *asking* is a route around that mechanism, and
it would be the cheaper route every time. So a `guide_suggestion` claim offered where a control is unselected must
**name the unselected control it stands next to**, and the question must still be raised and still be open.
Drafting beside a question is support; drafting instead of a question is the harness quietly deciding.

**Naming, recorded as an open decision.** The register id `proposed` collides with `lifecycle: proposed` on
the profile record itself — two different axes wearing one word. They never appear in the same field and no
checker reads one for the other, so the collision is cosmetic today. It is still a real readability cost in a
document whose entire job is unambiguous labelling, and renaming the register to `drafted` would remove it
cheaply. That is a human naming call, recorded in §14 and not taken here.

## 4. The derived register — what the guide reads off a completed course

Derivation is **observation**, and it judges nothing. Each derived element names the artifact it is read
from; an element whose source is absent is reported **absent**, never estimated.

| Derived element | Read from | Note |
|---|---|---|
| course + section identity, term | the sealed syllabus and the course registry entry | identity only |
| meeting date, weekday, and slot | the term calendar and the declared weekly rhythm | the *rhythm* is derived; whether this meeting follows it is checked, not assumed |
| calendar irregularity affecting this meeting | the term calendar (holiday, compressed week, exam day, one-meeting week, break) | an irregularity that exists and is unstated in the guide is a finding |
| week theme and the week's driving question | the content calendar and the public page's own title/subtitle | |
| the assigned public page for the week, and its section anchors | the public course site's own source | the guide **links**; it does not restate the page |
| figures the public page carries, by file name and existing alt text | the public page source | alt text is already boundary-scanned on the public surface |
| named reading references | the public page's own "read more" routing | cite-level only, never reproduced material |
| which graded artifacts exist for this meeting | the **AP metadata projection** (§7) | by id, path, role, slot, and status only |
| the declared timing band for each such artifact | the AP metadata projection (§7) | **declared**, never a promise (§10) |
| what the next meeting depends on from this one | the week's own sequence in the calendar | structural adjacency only, no pedagogical claim |

**Absence is data.** Week 7 has a Monday and a Wednesday exit ticket and **no Friday quiz** (the midterm
occupies Friday); Week 3 has no Monday meeting at all. A derivation that quietly emits the usual three
slots for those weeks has invented a class meeting. The profile therefore treats slot coverage as
**observed per meeting**, never as a template filled in from the modal week.

## 5. The selected register — the instructor's explicit teaching and presentation controls

These are the choices the harness may **never** infer, and the finite set it may **carry**. Each is a
named control with a declared option set; a guide may state a selected control only where the recorded
human selection covers it. An unselected control is **omitted from the guide and recorded as an open
question** — it is never defaulted, and never filled from a sibling week. Since §3a the harness may place a
`guide_suggestion` draft **beside** that open question; the question still stands, and the draft is still nobody's
choice.

**Teaching controls** (how the meeting is run):

| Control | Scope | Option set (initial) | Why it cannot be derived |
|---|---|---|---|
| `interaction_model` | term | `quiet_class_fallback` · `discussion_led` · `paired_work` · `instructor_worked` | The room's behaviour is not in any artifact. The existing course material assumes a quiet room and structures around silent individual work; that is a judgment, not an observation. |
| `class_time_stance` | term | `do_not_re_narrate_the_page` · `narrate_the_page` · `mixed_by_section` | Whether class time repeats the reading or works past it is a pedagogical position. |
| `fallback_depth` | term | `none` · `parallel_problem` · `extra_practice_by_reference` | Whether to hold spare work, and how much. |
| `site_role` | term | `shared_instructional_spine` · `instructor_reference_only` · `not_used` | What the public course site *is* for a term. The site's existence is derivable; its **role** is a directive, and it can differ from what a sealed syllabus recorded earlier (§6a). |
| `meeting_emphasis` | meeting | free text, one sentence | The single move the meeting must land. Derivable candidates are many; the choice among them is human. |
| `named_confusion` | meeting | a list of `{confusion, one_line_fix}` | Which error is *likely* is experience, not structure. |
| `scope_boundary` | meeting | `{in_scope[], explicitly_out[]}` | Sequence tells you what has not been taught yet. It does not tell you which adjacent topic a colleague will be tempted to wander into. |

**Presentation controls** (what the document looks like):

| Control | Option set (initial) | Effect |
|---|---|---|
| `granularity` | `one_meeting` · `one_week` | The unit of a guide. This tranche's profile instance is `one_meeting`. |
| `audience` | `self` · `co_instructor` | `co_instructor` makes the `section_variable` block and the register legend **required**; `self` permits their omission. A guide written for oneself may assume context a colleague may not. |
| `output_extent` | a preferred **rendered** target | Compactness is a *selected* constraint, not a house style. It names what the reader holds, not how the source is typed (§8). |
| `role_set` | which of the profile's optional roles appear | |
| `register_legend` | `shown` · `hidden` | Whether the five-register legend prints. Required when `audience: co_instructor`. |

**`selection_scope` is orthogonal to attribution, and conflating them launders a preference into a
commitment.** A `term`-scoped control is chosen once and holds across every meeting — and, where the same
instructor's selection covers both sections, across both sections too. That does **not** make it `common`.
Attribution answers *who is behind this claim*; scope answers *how often it is chosen*. A term-scoped
`selected` choice that applies to both sections is **still `selected`**: a colleague may decline it, and
declining it breaks nothing. Only the **sealed syllabus** makes a claim `common`, and a `common` claim
cannot be declined without amending the syllabus. Reclassifying a wide-reaching teaching preference as
`common` because it happens to apply everywhere is exactly the failure §3 exists to prevent, wearing the
costume of tidiness.

**The option sets are closed at each version, and widening one is a governed act.** A further teaching
control is not a feature but a wider claim about what the harness may carry on a human's behalf, and it
belongs in `policy:instructor_guide` before it belongs in a profile or in code — the same discipline
`policy:accessibility_readiness` applies to its check set. `site_role` is the first exercise of that path:
the set moved from six to seven by amending the doctrine control, then the profile contract, then the profile
instance, then the checker's governed vocabulary, in that order, with the reason recorded (§6a). A widening
that skipped the control would be a new claim smuggled in as a data change.

## 6. Common section expectations vs instructor choice vs section variables

A course taught in two sections from shared material has three kinds of statement about "the course", and
this model refuses to let them blur.

**Common (section-invariant).** Whatever the **sealed syllabus** fixes for every section: category weights,
drop rules, late-work policy, exam dates, the calculator and phone policy, the AI-use policy, the required
and supplementary texts, and the statement that the LMS is authoritative for graded specifics. A guide
**restates these by reference and never re-decides them**. The rule is one line long: *if the sealed
syllabus says it, the guide points at it; if the guide and the syllabus disagree, the syllabus is right and
the guide is stale.* A guide may not introduce a common expectation the syllabus does not carry, and may
not soften one it does.

**Instructor choice.** Everything in §5. It is a colleague's recorded decision, printed as such.

**Section variable.** Room, meeting time, section number, instructor of record, office hours, the section's
own LMS shell, and any date posted in that shell. These belong to the **receiving** instructor.

> **The section-variable rule.** A guide **names the slot and leaves it empty.** It may not fill a
> section-variable field from the producing instructor's section, and it may not omit the slot silently.
> Both failures are defects, and the second is the more dangerous: a colleague who never sees the slot
> never notices the field was theirs to fill.

This is the one place where the capability's failure mode is concrete rather than abstract. A Fall 2026
guide prepared from Section 01's material and handed to a second section's instructor carries an obvious
temptation to fill in a room, an office-hours block, and a Blackboard link that are simply wrong for the
recipient — plausible, specific, and wrong, which is the worst combination a reference document can have.
The profile makes the slot mandatory and its value mandatory-empty, so the guide cannot quietly get this
right by accident or quietly get it wrong by inheritance.

## 6a. When a current direction conflicts with the sealed syllabus

A sealed syllabus is a **point-in-time commitment**, and a term is longer than the moment it was sealed. An
instructor can perfectly reasonably decide, after sealing, that something the syllabus recorded one way will
run another way. That is not a defect and the model must not pretend it cannot happen. What the model must
refuse is letting the harness **resolve** the conflict in either direction.

**The first real instance is `site_role`.** The sealed Fall 2026 syllabus for the motivating course records
the public course site as scaffold, **not promoted as a student-facing surface** for the term, with the LMS
as the operational course home. The current direction is that the public site **is the shared instructional
spine for both sections**. Those cannot both be operative, and this model resolves neither.

**How the conflict is represented:**

- the direction is recorded as a **term-scoped `selected` control** (`site_role`), in the staged human
  selection — a colleague's decision, printed as such, and **declinable**;
- it is **not** recorded as `common`. A `common` claim is a sealed-syllabus commitment (§3, §6), and the
  sealed syllabus says the opposite. Filing the direction under `common` would be the harness asserting an
  amendment nobody made;
- the selection record carries an explicit **`conflicts_with`** block naming the sealed syllabus, quoting
  what it records, and stating that the conflict is unresolved. A binding selection therefore cannot be read
  as evidence that the syllabus agrees;
- the guide, where the direction affects what it says, **discloses both**: the direction and the syllabus
  position, so a colleague is never told one and left to discover the other;
- **nothing in the course repository is touched.** Reconciling the two is a human act with two honest
  outcomes — amend and re-seal the syllabus, or change the direction — and this family performs neither.

**Why not just let the newer statement win.** Because "most recent wins" is a resolution rule, and applying
it would let a harness silently overwrite a sealed institutional document with a working preference. The
syllabus is the artifact students were given. A direction that contradicts it is a live question about what
the course *is*, and live questions belong to a person.

## 7. How the guide references AP exit tickets and quizzes

**The rule is `bind, do not absorb`** ([`OPERATING_RULES.md`](../OPERATING_RULES.md) §7). A guide names a
graded artifact **by path, role, and status**; it never carries what is inside one. The model makes that
operational by declaring a **closed metadata projection**: a finite, named set of fields the guide may read
from an assessment manifest, and nothing else.

**The projection (closed at this version).**

| Field | Example | Why it is safe |
|---|---|---|
| `assessment_ref` | `week04_wednesday_exit_ticket` | an identifier, not content |
| `manifest_path` | the manifest's path in the private workspace | a private-surface path on a private-surface document |
| `assessment_type` | `exit_ticket` · `quiz` · `homework` · `midterm` · `project` · `final` · `review` | the declared role |
| `slot` | `monday_brief` · `wednesday_application` | which meeting it belongs to |
| `week` | `4` | placement |
| `declared_minutes` and `declared_band` | `9` in band `8-12` | pacing **as declared** (§10) |
| `companion_exists` | boolean | *that* instructor-only material exists, never any part of it |
| `workflow_status` | `draft` · `ready_for_human_review` · `accepted` | the existing `gate_status` vocabulary, no new ladder |

**Everything else is out**, and the deny side is not a second lexicon: it is the shared boundary core. The
guide may never carry an item stem, an option, a distractor, an answer, a key, a worked solution, a rubric,
a point value, a due date, a submission mechanic, an LMS identifier, or student data — the
`PRIVATE_FIELDS` set that [`_boundary_terms`](../scripts/_boundary_terms.py) already enforces everywhere
else. It may not carry a manifest's free-text `notes`, which describes what an item does and is therefore
content, not metadata.

**Three tiers of assessment reference now exist, and they do not overlap.** Naming them together is the
point; each is legible only against the other two.

| Tier | Surface | Governing record | May name | May never name |
|---|---|---|---|---|
| **Public assessment outline** | public | `contract:assessment_plan_public_outline` | category, cadence, purpose, preparation path | item stems, keys, rubrics, points, due dates, secure variants, bank content, LMS mechanics; and, doctrinally, an assessment's id, path, timing, or workflow status |
| **Instructor guide reference** (this model) | **private** | `policy:instructor_guide` + the projection above | id, path, role, slot, week, declared band, companion existence, workflow status | anything in `PRIVATE_FIELDS`; any manifest prose |
| **Instructor companion package** | private | `contract:instructor_companion_package` | the key / solution / rubric internals themselves | — (but separately inventoried, never merged into a student package) |

**What is enforced, and what is doctrine.** The distinction matters, and over-claiming the first for the
second is the recurring soft spot in a harness like this one. On the public tier, the *content* denials are
code-enforced: `check:public_assessment_outline_structure` refuses a `PRIVATE_FIELDS` key, and
`check:public_boundary_scan` refuses a `bank/`-style private path and the graded-content phrases. That a
public outline should also not name an assessment's **id, declared timing, or workflow status** is
**doctrine here, not an existing enforced predicate** — no current checker rejects a public outline for
carrying an assessment id. It is stated so that a later widening of the public tier is a visible decision
rather than a drift. On the instructor-guide tier, the projection's closure is enforced statically against
the profile record (`check:instructor_guide_profile`); enforcing it against a *produced guide* belongs to
the implementation tranche and does not exist yet (§12).

The middle tier is new, and it is the smallest addition that makes an instructor guide useful at all: a
colleague needs to know *that* a Wednesday exit ticket exists, *where* it is, *how long it is meant to
take*, and *whether it has been accepted yet* — none of which requires seeing a single item.

**A projected field can be declared and still be unobtainable, and that must be said.** Two of the nine are,
today. In the assessment manifests read as design evidence, an artifact's pacing **minutes** and **band**
live only inside each manifest's free-text `notes` — the very field the projection excludes as content — and
the band thresholds themselves are asserted in that prose with no authoritative definition in any schema.
So the projection declares `declared_minutes` and `declared_band`, and a guide **reports them absent**
(§4: absence is data). Lifting the number out of prose because a projection field exists for it would be
precisely the absorption this section forbids, and it would be worse than reporting nothing, because the
field name would make a parsed sentence look like a structured declaration. The fields stay in the
projection because the set declares what a guide **may** carry, not what a corpus happens to supply; making
them obtainable is an upstream change to the manifest schema, recorded in §14. This is the difference
between a projection that is closed and a projection that is merely aspirational: the closure has to bind
even when it costs the guide its most useful line.

**A `guide_suggestion` allocation is not the missing declaration.** Since §3a the harness may draft a **suggested**
allocation for a meeting — "leave roughly the last ten minutes for the exit ticket" — under the `guide_suggestion`
register. That is a draft the harness wrote, and it is emphatically not `declared_minutes` arriving by a
side door: it is not read from the manifest, it does not become the declared band, it never fills the
`declared length` field (which stays *not declared*), and it carries the same unverified marking every
`guide_suggestion` claim does. The two must never be rendered in a way that lets a suggestion be mistaken for a
declaration.

**The no-grant read must go through a trusted selective reader, and that is a future obligation.** The rule
in §7 is a *read* discipline, and today it is doctrine only: no component exists that mechanically enforces
key-selective reading, because this tranche reads nothing at runtime. When one is built, no-grant access is
permitted **only** through a trusted selective-reader interface — a single component that parses a manifest,
returns exactly the nine projected fields, and structurally cannot return anything else — and **never**
through a general open of the manifest followed by a decision about what to keep. That component owes a
**negative test**, recorded here so it cannot be forgotten: a **poison-field fixture**, a synthetic manifest
whose *unprojected* fields carry conspicuous answer-adjacent content, asserting that the reader's output
contains no trace of it. A selective reader without a poison-field test proves only that it returns the
right fields, never that it withholds the wrong ones (§12).

**The projection is a key-selective read, and that distinction is the whole rule.** It is tempting to say
"building a guide from the projection needs no grant, because the projection is just the
by-path-role-and-status reference `OPERATING_RULES.md` §7 already permits." That is half true, and the
missing half matters: a projection governs **what may be carried**, and it does not by itself govern **what
may be opened**. An assessment manifest is a single file whose structured keys are metadata and whose
free-text `notes` are content — and in the corpus read as design evidence, that prose does carry
answer-adjacent material, including at least one worked ratio stated in plain language. An operation that
opened such a file and *then* decided what to keep would already have read the answer.

So the rule is stated as a read discipline, not only as a carry discipline:

- an operation may open an assessment manifest **only to select the projected keys**, parsing the record and
  taking the declared fields. It may not surface, summarize, quote, or reason over the free-text prose, and
  a `notes` value must never reach a finding, a guide, a question, or a log line;
- **no private-content grant is required for that key-selective read** — but only when it is performed by a
  **trusted selective reader** that structurally cannot return anything else. The no-grant permission attaches
  to the *mechanism*, not to an operation's good intentions: "open the file and then take only nine fields" is
  a discipline, and a discipline is not a boundary. Until such a reader exists, no runtime read exists either,
  so nothing is currently permitted under this bullet;
- **opening a private assessment artifact in full** — reading its prose, its items, its scenarios, or its
  companion material — is a different act, and it needs a **separate, named private-content grant** over
  that specific material and purpose. That covers summarizing an item, confirming a guide's description of
  a task still matches it, and inspecting an existing hand-authored instructor packet in full (§14). It is
  never inherited from an authorization to prepare guides, from a profile, or from a recorded selection.

A capability that cannot express the difference between "I read nine keys" and "I read the file" has not
actually bounded anything, and the honest place to say so is here rather than in a later incident.

## 8. The compact meeting-notes output design

The first profile instance is `template_profile:instructor_guide_compact_meeting_notes` —
`artifact_type: instructor_meeting_guide`, `granularity: one_meeting`, `surface: private`,
`audience: co_instructor`.

**Why compact is a control and not a preference.** The private workspace already contains hand-authored
instructor packets of roughly 200 to 700 lines per two-week block. They are good documents and this model
does not deprecate them. But a document consulted **before a specific 50-minute meeting** competes against
the ten minutes before class, and a document that loses that competition is not read. The compact guide is a
**different artifact for a different moment**, not a replacement for the packet.

**Compactness is a rendered target, not a source-line gate.** The first version of this profile declared
`max_body_lines: 60` and treated exceeding it as a finding. That was the wrong instrument, and the first
worked example proved it: the guide ran 60 lines until review added the four things a receiving colleague
actually needs, then ran 75, and the only honest readings were "the guide is too long" or "the number was
wrong" — with no way to tell which. A source-line count is also trivially defeated by reflowing prose, and it
measures the thing nobody experiences. What a colleague experiences is **what they hold**.

So the control is now `output_extent`, a **preferred rendered target**: *one two-page meeting spread — a
single double-sided sheet*. Source length remains **advisory guidance** for whoever writes or generates a
guide, and is never a gate: a guide is not rejected, and no finding is raised, for a line count.

> **What may honestly be claimed about this.** Nothing in the repository renders anything, so nothing here
> measures pages. `check:instructor_guide_profile` can verify that the profile **declares** a rendered target
> and a counting basis; it cannot verify that any guide **meets** it. The rendered-extent guarantee is
> therefore human-owned today, and becomes machine-checkable only if and when a renderer exists (§12). This
> is a deliberate trade: a target that is honest and unenforced beats a gate that is enforceable and measures
> the wrong thing.

**The roles.** Each carries a register (§3) and an applicability. `required` roles are grounded only where
`authority_basis` names a control the run actually pins or an active human-approved profile; while the
profile is `proposed`, they evaluate at advisory posture and the downgrade is recorded — the same rule the
Format-and-Course-Consistency evaluator applies.

| # | role | register | required | what it holds |
|---|---|---|---|---|
| 1 | `meeting_identity` | derived | yes | course, section, term, date, weekday, slot, week theme |
| 2 | `section_variables` | section_variable | yes (`co_instructor`) | the named, **empty** slots belonging to the recipient (§6) |
| 3 | `meeting_objective` | selected | yes | `meeting_emphasis`: the one move this meeting must land |
| 4 | `assigned_reading` | derived | yes | the public page for the week, by link, plus the sections in play |
| 5 | `class_flow` | mixed (derived + selected) | yes | the shape of the 50 minutes; declared `mixed` and both registers named |
| 6 | `interaction_model` | selected | yes | what to do when the room does not respond |
| 7 | `named_confusion` | selected | yes | the likely error and its one-line fix |
| 8 | `assessment_reference` | derived | yes | the projection of §7, for this meeting only |
| 9 | `scope_boundary` | selected | yes | in scope, and what to explicitly not wander into |
| 10 | `calendar_irregularity` | derived | conditional | present **iff** the meeting is affected; absence when one exists is a finding |
| 11 | `carry_forward` | derived | advisory | what the next meeting needs from this one |
| 12 | `guide_suggestion_support` | **guide_suggestion** | advisory | drafted teaching support: alternate examples and their sketches, a suggested allocation, likely misconceptions, alternate explanations, optional questions (§3a) |
| 13 | `common_expectations` | common | yes | the sealed-syllabus items relevant to this meeting, **by reference**, rendered as **course commitments** |
| 14 | `register_legend` | — | yes (`co_instructor`) | what the five register marks mean, in their instructor-facing labels |
| 15 | `provenance_and_limits` | — | yes | what this document is, what it is not, and what it does not certify |

Fifteen roles sounds like a lot until they are written: most are one to three lines, and the whole instrument
targets a single double-sided sheet. Roles 10, 11, and 12 are the only ones that vary in presence.

**`guide_suggestion_support` is advisory on purpose, and it is placed last among the content roles.** A guide with no
drafted support is complete; a guide whose drafted support crowds out the derived facts and the recorded
choices has inverted its own priorities. The register exists to remove blank spaces, not to fill the page.

**What is deliberately absent.** No restatement of the public page's explanation (link it), no item content
of any kind (§7), no answer or key material (§9), no due date (the LMS is authoritative), no time-boxed
minute-by-minute **script**, and no claim about how a previous section went.

> **Where the line falls between a script and a drafted allocation.** A `guide_suggestion` allocation ("roughly the
> last ten minutes for the exit ticket") is permitted; a minute-by-minute script is not, and the difference
> is not length. A script *directs* the meeting and reads as instruction; an allocation is one drafted
> suggestion, marked unreviewed, that a colleague accepts or ignores in a second. An allocation that grows
> into a beat-by-beat plan has become a script and is out of scope whatever register it wears.

## 9. Boundary safety, and why a guide can never become a key packet

An instructor guide is a **private** document that sits, by nature, one step away from key material: it
names the artifacts whose keys exist, and it is read by exactly the audience authorized to see those keys.
That adjacency is the hazard, and it is handled structurally rather than by good intentions.

- **The projection is closed** (§7). A field not in the projection is not readable, so there is no gradient
  along which "a bit more detail about the exit ticket" arrives.
- **`companion_exists` is a boolean.** A guide records that instructor-only material exists; it never
  records a member of it, and never inventories one. Inventorying instructor-only members is
  `contract:instructor_companion_package`'s job, under its own named grant.
- **The deny side is the shared core.** `PRIVATE_FIELDS` from [`_boundary_terms`](../scripts/_boundary_terms.py)
  applies to a guide and to its profile, as it already applies to every template profile and every public
  artifact. No accessibility need, no pedagogical need, and no convenience relaxes it.
- **The guide is never promoted.** A guide is a private artifact and has no public render path. Nothing in
  it may be copied to a public course site; that is the same `control:boundary_public_private_lms`
  invariant, not a new rule.

**Handing a guide to a colleague is an outward-facing human act.** The harness prepares a guide; a human
decides whether to share it, with whom, and in what form. That sits under
`control:release_human_authority`, and no clean check, complete profile, or recorded selection advances it.

**`guide_suggestion` content raises the stakes of that handover rather than being covered by it.** A guide carrying
machine-drafted, unreviewed teaching material is a different thing to hand someone than a guide carrying only
observed facts and recorded choices, and the person deciding to share it should know which they have. The
guide's own handling paragraph therefore names the presence of unreviewed drafted content as a condition on
sharing (§3a), rather than leaving the recipient to infer it from a legend.

## 10. The claim ceiling and the global non-claims

An Instructor Guide operation caps at `ready_for_human_review` and introduces **no new ladder**. In whole
or in part, this family **never** asserts:

- that a meeting will fit in the time available. The declared band is **what a manifest declares**, and
  reporting it is not predicting it. A guide that said "this will take nine minutes" would be making a
  claim about a room it has never been in;
- that a teaching approach is effective, appropriate, or better than another. The selected controls are a
  colleague's recorded decisions, not a recommendation the harness endorses;
- that the statistics, worked examples, or interpretations on the linked page are correct. That is
  correctness-sensitive and human-reserved ([`authority-model.md`](authority-model.md) §3);
- that the guide is complete for the meeting. It carries what was derived and what was selected; a meeting
  has more in it than either;
- accessibility conformance of anything it links to (that stays in `control:accessibility_rendered_review`);
- that another instructor should adopt any of it. A guide is a **proposal to a colleague**, and a
  colleague's adoption is their own professional judgment. The guide says so, in `provenance_and_limits`,
  every time.

A prepared guide is **evidence that supports a human's teaching decision** ([`OPERATING_RULES.md`](../OPERATING_RULES.md)
§9). It is never an instruction to a colleague and never a certification of anything.

## 11. Freshness (reuse of reinspection principles, not a parallel mechanism)

Four freshness kinds are kept distinct and never collapsed into one status:

| Kind | Question | Mechanism (reused) |
|---|---|---|
| **Course freshness** | has the public page, syllabus, or calendar moved since the guide was derived? | the derived elements record the source ref they were read from; a moved source makes the guide **stale**, not wrong |
| **Selection freshness** | has the recorded human selection moved, or the profile version it bound to? | the existing profile-decision binding: a selection binds to profile id **and version**, and a stale version binds nothing |
| **Control / profile freshness** | has a governing control moved? | the existing five-state plan classification: `current · superseded · tampered · malformed · unsupported` ([`reinspection-model.md`](reinspection-model.md) §2) |
| **Teaching quality** | was it a good class? | not a harness question at all; human, and outside this model entirely |

A guide derived under superseded controls is **historical evidence**, preserved with its recorded outcome
unchanged and offered a bounded reinspection under current controls — a new operation identity, not a
rewrite of the old one. The drift guard is not weakened: an operation still refuses to resume against a
moved plan.

## 12. Validation obligations (for this tranche and the next)

**This tranche must, and does:**

- keep the **1:1:1 identity** for what it adds: one canonical record, one registry entry, one executable
  check per registered check;
- validate the new profile **statically** — required fields, authority safety, register totality and
  exclusivity, the closed projection, the mandatory-empty section-variable slots, and the absence of any
  `PRIVATE_FIELDS` key anywhere in the record;
- carry a **synthetic fixture corpus**: one clean profile producing zero errors, plus one bad profile per
  failure mode, each with a single intended defect;
- add its check to the **obligation-driven** canonical suite so a registered check cannot escape it;
- write **nothing** outside the repository.

**What this tranche actually read, stated plainly.** It read repository governance records; the course's
public Quarto source; the **sealed syllabus** and the private content calendar; assessment **manifests**
(the recipe records — including their free-text `notes`, which the §7 projection excludes from a *guide*
precisely because they describe what an item does); and the teaching-conduct sections of the existing
private two-week instructor packets. It did **not** open the item bank (`items/*.jsonl`), the scenario
files, builder output, the packets' instructor-use practice-problem sections, or any key, rubric, secure
variant, or LMS/student material. Two things about that list are worth stating rather than glossing.

**It did open manifest prose**, which §7 forbids an *operation* to open. That is not a contradiction, it is
the asymmetry §7 names: a **design read** by a human under an explicit instruction to use the real course as
evidence is a different act from a **harness operation** selecting keys, and from a **guide** carrying
material to a reader. It is precisely because that prose turned out to contain answer-adjacent material that
§7 is written as a read discipline rather than only a carry discipline. **And the packet read was scoped**:
teaching-conduct sections only, with the practice-problem sections left unopened, which is why §14 requires a
grant for an operation that would read a packet *whole*.

**The implementation tranche must additionally** — all five DISCHARGED by the Prepare tranche
([`instructor-guide-prepare-model.md`](instructor-guide-prepare-model.md)), with one honest amendment: the
rendered-extent obligation is met by **reporting** measured extent as evidence and never by gating on it, since
the profile declares the target a preference rather than a validity ceiling:

- exercise the derivation against a **real** completed course, live when present and skipped in a cold
  export, as the FC and accessibility families already do;
- prove **zero-write** by hashing the tracked tree and any real artifact root before and after: *we
  intended not to write* and *we did not write* are separate claims, and only the second is evidence;
- prove the projection **negatively** through the **poison-field test** (§7): a synthetic manifest whose
  *unprojected* fields carry conspicuous answer-adjacent content, asserting the trusted selective reader's
  output contains no trace of it. Proving the reader returns the right nine fields is not the same claim as
  proving it withholds everything else, and only the second one protects anybody;
- enforce **attribution against a produced guide**, not only against the profile record: that every atomic
  claim carries exactly one register, that a `mixed` role actually marks its child claims, and that no
  `guide_suggestion` claim renders in a way that reads as `derived`, `selected`, or `common` (§3);
- enforce the **rendered extent** if and only if a renderer exists (§8); until then the target is honest and
  unenforced, and the tranche may not claim otherwise.

**The activation invariant (a precondition, not a suite widening).** `decisions/` is a governance surface in
practice and obliges no validator in `GOVERNANCE_OBLIGATIONS`. This tranche deliberately does **not** widen
the suite to cover it, because a directory existing is not by itself a reason to oblige a validator, and an
obligation naming a validator that does not yet exist would be worse than the gap. Instead the constraint is
stated where it binds:

> **No decision record may become operative — that is, carry `selected: true` and be treated as activating a
> profile — unless its structure and bindings are covered by a canonical validator that is registered, and
> named in the suite's governance-obligation map for the surface it lives on.**

While every decision record is staged (`ready_for_human_review`, `selected: false`), nothing is operative and
the gap costs nothing. The moment a human signs one, an unvalidated record would be grounding real behaviour,
which is precisely when a coverage gap stops being theoretical. So the validator is owed **before the
signature**, not before the next commit, and that ordering is the invariant.

## 13. What the implementation tranche adds (the pointer)

> **DISCHARGED.** The pointer below was written forward-looking and is kept verbatim as the record of what was
> asked for. It has since been built, with two deliberate differences worth naming rather than leaving for a
> reader to notice: the runbook is **owner-scoped** (`lane: authoring`, `produce_private`, private surface)
> rather than read-only and lane-less, because the owner-lane question below was answered by a human on
> 2026-07-27; and the "resolver registration that makes the runbook resolvable" turned out to need **no
> resolver change at all** — owner and surface were already orthogonal and the lane-bound path already generic,
> so only registry entries were required. See
> [`instructor-guide-prepare-model.md`](instructor-guide-prepare-model.md).

A later, separately-authorized mission adds, together and in one place:

- a read-only runbook `runbooks/polish/polish_instructor_guide.yml` (`purpose: polish`, lane-less, **no
  writable scope**), reusing the read-only inspection entry-type pattern;
- the derivation engine, reusing `polish_page_anatomy` extraction for the public page and importing
  `_boundary_terms` for the deny side, plus the AP metadata projection reader;
- the focused validator and a real-course acceptance run;
- the resolver registration that makes the runbook resolvable, and the operator-surface exposure;
- a **non-authoritative** Handbook behavior page, added only after implementation.

**The owner-lane question, and how it was settled.** *Producing* a guide as a durable artifact is an
owner-scoped **write**, and it is owned by **Authoring on a private surface** — a recorded human decision.

When this model was first written the resolver refused that combination: it bound each owner lane to exactly
one surface (`authoring → public`, `assessment_production → private`), which would have forced a written
guide into the Assessment Production lane, inheriting AP obligations and sitting beside the companion package
it must never become. A separate tranche corrected that collapse. **Owner and surface are orthogonal**:
ownership answers who is responsible, surface answers who may see it, and a lane now declares a **set** of
permitted surfaces ([`run-model.md`](run-model.md) §3a). The correction closed a doc/code inversion rather
than relaxing a boundary — [`boundary-model.md`](boundary-model.md) §1 had always defined the private surface
as "Authoring/AP planning + graded internals" — and `lms` remains permitted to no lane at all.

**This changes what is legal, not what exists.** No guide is produced, no runbook resolves, and the modeled
operation is still read-only and lane-less. On the now-shared private surface, Authoring and AP are kept
apart by **path, grant, and the authorization floor**: an Authoring-lane batch may never write a private
*assessment* path, and the named private-content grant stays keyed to the AP lane. Until it is made, the modeled operation is **read-only and lane-less**,
which needs no such decision.

## 14. Decisions: required before implementation vs human-reserved

**Required before the implementation tranche can build** — a finite set of human inputs, none of which this
model makes for itself:

- **the teaching and presentation control selection** — which option each §5 control takes for the first
  real course, recorded as `contract:instructor_guide_control_selection` and bound to the profile id and
  version. Until this exists the profile is `proposed`, its required roles evaluate at advisory, and no
  guide may claim a selected control;
- **the owner lane for a written guide** — the §13 question, if and when guides are to be produced rather
  than only shaped and inspected;
- **the named private-content grant**, if the first operation is to inspect the **existing** hand-authored
  instructor packets **in full**. Those packets embed instructor-use practice problems, so an operation that
  reads a packet whole is reading assessment content, and that needs a grant naming that material and that
  purpose. Two narrower acts are **not** that operation: a key-selective projection read performed by a trusted
  selective reader (§7 — which does not exist yet, so nothing is currently exempt on those grounds), and the
  scoped human-directed design read this tranche itself performed, which took the packets'
  teaching-conduct sections and deliberately did not open their practice-problem sections (§12). The
  distinction is between *an operation the harness runs* and *a human reading their own material under an
  explicit instruction*, and it is written down here so the two are never quietly swapped;
- **a structured home for assessment pacing, if a guide is to report timing at all.** Today the minutes and
  the band sit in manifest prose and the band thresholds are defined nowhere authoritative (§7), so a guide
  reports them absent. Making them projectable is a small upstream change — a declared minutes field, a
  declared band field, and one governed place that says what the bands are — and it is an assessment-side
  decision, not something this family may work around by parsing;
- **the `site_role` conflict, reconciled by a human.** A `site_role` direction now exists
  (`shared_instructional_spine`) and the sealed syllabus records the opposite (§6a). The model represents
  both and resolves neither. A human closes this in one of exactly two honest ways — amend and re-seal the
  syllabus so the direction becomes a `common` course commitment, or change the direction so the syllabus
  stands. Until one happens, a guide affected by it discloses both positions, and no output may present the
  direction as a syllabus commitment;
- **a validator covering the decision-record surface, owed before any signature** — the activation invariant
  of §12. This is listed here rather than treated as an ordinary backlog item because it is the one
  precondition whose deadline is a human act rather than a build step;
- **the register name.** `proposed` collides with `lifecycle: proposed` (§3a). Renaming the register to
  `drafted` is cheap now and expensive after guides exist that use the mark. A naming call, not a design one.

**Human-reserved, and never resolved by implementation:**

- **whether to teach this way.** Every selected control is a professional judgment; recording one does not
  make it advice, and no check may score it;
- **whether a colleague adopts any of it.** A guide is a proposal between colleagues;
- **whether to hand a guide over, and to whom.** Outward-facing, under `control:release_human_authority`;
- **the correctness** of any statistical content on a linked page, and of any assessment named;
- **the boundary call** on anything genuinely ambiguous. A leak is stop-and-flag, not fix-in-passing.

## 15. Boundaries honored

Adds **no** owner, lane, run purpose, lifecycle verb, readiness ladder, `gate_status`, proof, or resolver
capability. Does **not** build a generator, a renderer, or a runnable runbook; does **not** widen what the
public assessment outline may say; does **not** create, absorb, or duplicate an instructor companion
package; and opens no private assessment item content, key, rubric, secure variant, or LMS material. What it
did read is enumerated in §12 rather than summarized, because "read no private material" would be the
convenient claim and not the true one.

**One line:** a compact private instructor guide whose every statement is either derived from a course that
already exists, selected by a named human, carried by reference from the sealed syllabus, or left
deliberately empty for the colleague who receives it — assembled under the boundary rules that already
govern private assessment material, and certifying nothing about teaching, correctness, or anyone's class.
