# Instructor Guide PREPARE — curriculum-agent-v3

> The **implementation** tranche of the Instructor Guide family: one bounded, runnable **Prepare** path that
> assembles a compact private instructor guide from a course that already exists, renders a
> private review PDF of it, leaves both source repositories byte-unchanged, and stops. It adds **no fourth
> proof**. The doctrine it implements is [`instructor-guide-model.md`](instructor-guide-model.md) and
> [`policy:instructor_guide`](../controls/policy/instructor_guide.yml); this file describes the operation, not
> the family. Where the two disagree, the control governs.
>
> **Sections 1–10 describe the ONE-MEETING vertical as it was built and first run on 2026-07-27, and are kept
> as written.** [§11](#11-the-product-correction-2026-07-28--the-weekly-packet) records the product correction
> of 2026-07-28 and what the ordinary output is now. Where the two disagree about which document is produced,
> §11 governs; where they disagree about a boundary, neither relaxes one.

## 1. What became runnable, and what deliberately did not

The modeling tranche delivered records and nothing executable: a doctrine control, a profile kind, the first
profile instance, its checker, a signed human control selection, and a synthetic exemplar. It stated plainly
that it built "no generator, no analyzer, no runbook, and no resolver change".

This tranche builds exactly one operation:

```yaml
purpose: polish
lane: authoring
target_surface: private
authorization: produce_private
```

It does **not** build a repair path, a second granularity, a week or term rollup, an apply, a promotion, or a
general renderer. The four user-facing verbs stop at **Prepare**
([`polish-change-authorization-model.md`](polish-change-authorization-model.md) §8): Inspect and Prepare exist,
Apply does not, and Commit / Publish / Deploy / LMS remain separately governed and human-reserved.

## 2. Why this is owner-scoped rather than lane-less, and why that is not an escalation

The family's shaping and inspection are lane-less. **Producing** a durable guide is a write, and every write in
this harness has exactly one owner. That owner is **Authoring on a private surface**, and it was **a human
decision already on record** before this tranche existed:
`template_profile:instructor_guide_compact_meeting_notes` v0.3.0 carries
`unresolved_decisions.written_guide_owner_lane` at `status: resolved`, resolved by Matt Hester on 2026-07-27.
[`run-model.md`](run-model.md) §5 already tabulates the row ("private authoring-support repair"), and
`_boundary_terms.LANE_PERMITTED_SURFACES` already permits `authoring → (public, private)`.

So the amendment this tranche made to `policy:instructor_guide` (v0.2.0 → v0.3.0) **transcribes a decision a
human made**; it makes none. That distinction is the whole of the authorization argument, and it is worth
stating rather than assuming: a harness that amended its own governing control to permit an operation it wanted
to run would be self-escalating, which OPERATING_RULES §5 forbids. What happened here is the opposite — a
control had gone stale against its own active profile, and the stale record was catching up to the current one.

**`produce_private` escalates nothing.** It is the authorization floor of the private surface
(`_boundary_terms.SURFACE_MIN_AUTH`), one rung above `diagnose` and one rung **below** `promote_public`.
Permitting a private write is a strictly smaller permission than promoting to public.

**What separates Authoring from Assessment Production on the now-shared private surface** is path, grant, and
the authorization floor ([`run-model.md`](run-model.md) §3a) — never the surface map alone. An Authoring batch
may never write a private *assessment* path; the named private-content grant stays keyed to the **AP lane**;
and this operation holds no grant and needs none, because the only private assessment artifact it touches is
read key-selectively (§4).

## 3. Prepare-only, stated as mechanism rather than as intention

Four independent structural facts, none of which is a flag:

1. **The call graph.** The only byte-mutating primitives in the harness are reached solely through the
   workbench's change-batch application and rollback. The adapter calls neither, and
   `wb.driver_bypass_problems` asserts that from the driver's own source text.
2. **No batch exists.** Nothing assembles a change batch, so there is no manifest, no preimage set, and no
   preview digest over a course path. An apply would have nothing to apply.
3. **No grant can exist.** `contract:polish_instructor_guide_operation` has no `writable_scope`, no
   `write_authorization_ref`, and no `private_content_grants` **field at all**, and the adapter **refuses** a
   spec that names one rather than ignoring it. A field silently dropped is a field a later reader believes was
   honoured.
4. **Refusing stubs, not missing methods.** `approve` / `apply` / `rollback` exist and raise a governed
   message. A missing method would surface as an `AttributeError`; a refusing stub exits 3 with a `FAIL-CLOSED:`
   line naming the separate authorized path.

The write set is the run directory under `_state/` and nothing else.

## 4. The trusted selective reader — a mechanism, not a discipline

`policy:instructor_guide` had recorded, as a future obligation, that no-grant access to an assessment manifest
is permitted **only** through a component that "parses a manifest, returns exactly the nine projected fields,
and structurally cannot return anything else", because *"open the file and then take only nine fields" is a
DISCIPLINE, and a discipline is not a boundary*. `scripts/_ap_projection.py` is that component.

It is **constructive, not filtrative**, and that is the whole difference:

| | A filter | This reader |
|---|---|---|
| What it answers | "we removed the private fields we knew about" | "the private fields were never in the object" |
| A new manifest key appears upstream | arrives by default until someone notices | has no code path to the output |

Concretely: the output is a fresh record keyed by a **frozen** nine-field tuple; values are copied in one at a
time through a **frozen** source-key map; the parsed source mapping is never returned, spread, updated from, or
iterated; a non-scalar value is **refused, never flattened**, so an `items` sequence cannot arrive even through
a widened source map; the content-bearing keys are scrubbed at load as belt-and-braces *on top of* that; and
the built record is re-checked against the shared boundary core before it is returned.

**The one narrow exemption, stated rather than hidden.** `manifest_path` carries a private-workspace path by
design — naming a graded artifact by path on a private-surface document is the sanctioned
bind-do-not-absorb form (OPERATING_RULES §7). The exemption is **one field wide**, and it is implemented by
exempting the field rather than by weakening the scan, because a scan quietly relaxed for convenience protects
nothing. The produced-guide checker applies the same logic one level up: a claim may name a manifest path only
if that exact path is one the guide's own projection declares it read.

**The required negative test is discharged.** A poison-field fixture carries conspicuous answer-adjacent
content in every unprojected field, at several depths. The assertion is deliberately two-sided: the manifest
must **project cleanly** — a constructive reader has nothing to reject, whereas a reader that had to *reject*
it would be a filter that happened to notice — and no poison token may appear anywhere in the output. A
**guard-liveness** negative accompanies it, so the containment assertion can never pass against a post-hoc
guard that has become dead code.

> **A guarantee found by its own test.** The guard was first written against
> `polish_page_anatomy.is_private_path`, which reads the narrow *write-target* marker set and does **not**
> contain `bank/`. The liveness negative failed immediately and the guard now reads the wider boundary lexicon.
> That is the difference the negative test exists to make: without it, the reader would have passed every
> containment assertion while failing to flag an item-bank path in a field that must never carry one.

## 5. Attribution enforced against a produced guide

[`instructor-guide-model.md`](instructor-guide-model.md) §12 deferred one obligation explicitly to this
tranche: enforce attribution against a **produced** guide, not only against the profile record.
`check:instructor_guide_profile` can enforce the *declaration* and never sees a guide.

This is why a guide is a **record first and a document second**. Attribution is not decidable over free prose;
it is decidable over a structure in which every atomic claim is an addressable object carrying exactly one
register. So the guide is assembled as `contract:instructor_meeting_guide`, checked as that record, and only
then rendered — and `check:instructor_guide_output` checks **both halves**. Checking only the record would
leave a guide free to satisfy every structural assertion while rendering a `mixed` role as one undifferentiated
paragraph, or printing a drafted claim wearing a course fact's mark. That would defeat the entire model with
every gate green.

The rendered half asserts, against the document a colleague actually reads: each claim appears **with its own
mark**; a drafted claim never wears `derived`, `selected`, or `common`; a drafted mathematical claim renders
its per-claim `unverified` mark; the legend prints **exactly once** and carries all five registers by display
label; and every section-variable slot is shown.

> **Counting legend entries, not substrings.** The first implementation counted display-label occurrences and
> reported the legend as duplicated — because the `common` register's *gloss* explains why its label reads
> "course commitment" and therefore contains the phrase. The check now counts legend **entry lines** (the
> compact mark and the display label together). A check that fires on its own explanatory prose trains a reader
> to ignore it.

## 6. What the first real run actually produced, and what it refused to produce

The vertical was exercised on the Fall 2026 Week 4 Wednesday MATH 21003-01 meeting. The identity was confirmed
independently against three artifacts (the sealed syllabus schedule, the private content calendar, and the
public page's own subtitle) before the run.

**Three required roles came back UNSATISFIED, and that is the correct product behaviour rather than a defect.**
`meeting_emphasis`, `named_confusion`, and `scope_boundary` are meeting-scope controls the signed selection
deliberately leaves open. Each role is shown as an empty slot with its reason and its targeted question; none
was defaulted, carried forward from a sibling meeting, or filled by drafted content. A `guide_suggestion` draft
sits **beside** each open question, naming the control it stands next to, and the question stays open. That is
the line the fifth register exists to hold: drafting beside a question is support, drafting instead of one is
the harness quietly deciding.

**The meeting's date is derived, and says so.** No artifact in the corpus states "September 16". It follows
from the term-start anchor plus the week's placement, and the guide carries the arithmetic rather than
presenting the date as something it read.

**Two projected fields are reported ABSENT with their reasons.** The manifests declare no structured minutes
and no structured band; the only pacing figures live in free-text prose the projection excludes as content, and
the band thresholds are defined nowhere authoritative. The guide reports absence and does not parse the number
out of prose — which costs it its most useful line, and is exactly what makes the closure real. Making them
obtainable is an upstream change to the manifest schema, recorded as a human decision.

**The sealed-syllabus conflict is disclosed and resolved in neither direction.** The recorded `site_role`
direction and the sealed syllabus disagree. Both positions are printed; the direction is carried as `selected`
(declinable) and never as `common`; and the run additionally re-confirms that the syllabus still carries the
marker the conflict record quotes, so a stale conflict record would surface as a finding rather than as silence.

> **A false absence, caught by reading the output.** The first real run reported `slot` ABSENT — because
> absences were aggregated across every manifest opened, and a *quiz* manifest legitimately carries no
> exit-ticket slot. The guide was therefore telling a colleague that a field was undeclared while displaying
> its value two lines above. Absence is now recomputed from what the guide actually carries.

## 7. Zero-write, and why the two roots are not equally forgiving

*We intended not to write* and *we did not write* are separate claims, and only the second is evidence. Every
declared artifact root is hashed **before the first read** and re-verified after inspection **and** after the
render; a file that **changed, vanished, or appeared** fails the run closed. The public repository's git HEAD is
additionally recorded and re-checked, read-only.

The asymmetry matters and is recorded rather than glossed: the public course repository is version-controlled,
and **the private course workspace is not**. There is no restore there, no reflog, and no undo, so the hash map
is the only safety net that tree has. The render is the new risk surface the read-only siblings never had —
which is why the proof runs again *after* it, and why the LaTeX compile is confined to an isolated output
directory.

## 8. Rendering measures; it does not gate

A private review renderer now exists. It renders one assembled guide into the operation's own run directory,
for human review of the document's shape. It is not a production renderer, not a delivery runtime, not an
export path, and not a publication step — rendering into private state is none of those, and the rendered PDF is
private exactly like the guide it renders.

Measured page extent is **reported as evidence and gates nothing**. The profile's `output_extent` is a
preferred target with `target_is_a_preference_not_a_validity_ceiling: true`; no guide is rejected and **no
finding is raised** for extent or for a source line count. Measuring a preference does not convert it into a
ceiling.

**A missing toolchain FAILS the render rather than skip-passing.** An operation that reported a rendered guide
without rendering one would be claiming evidence it does not have.

## 9. Open human decisions this tranche records and does not make

- **The active profile's background prose is now stale, and is deliberately NOT amended here.**
  `template_profile:instructor_guide_compact_meeting_notes` v0.3.0 says, as background, "Nothing in this
  repository renders anything", and lists among its non-claims "that the rendered extent has been measured".
  Both sentences are now false. **Every substantive rule it states is unaffected and was honoured** — the
  target stays a preference, no finding is raised for extent, and the profile checker still cannot verify that
  any guide meets a target. The profile is left alone because its version is bound two-way to a signed human
  selection: bumping it would invalidate the signature, deactivate the profile, and un-ground its required
  roles, and re-signing is a human act this harness may not perform on Matt's behalf. Trading a false claim of
  tidiness for a real invalidated signature would be the worse error. **Owed to a human: amend the profile's
  background prose and re-sign the selection at the new version.**
- **A structured home for assessment pacing.** Until minutes and band are declared fields with a governed band
  vocabulary, a guide reports them absent. This is an assessment-side decision, not something this family may
  work around by parsing.
- **The `site_role` conflict.** Two honest outcomes, both human: amend and re-seal the syllabus so the
  direction becomes a course commitment, or change the direction so the syllabus stands.
- **Whether to hand any guide to anyone.** Outward-facing, under `control:release_human_authority`, and raised
  in stakes rather than covered by the presence of machine-drafted content.

## 10. Boundaries honoured

Adds **no** owner, lane, run purpose, lifecycle verb, readiness ladder, `gate_status`, operational proof, or
resolver capability — the resolver needed **zero code change**, because owner and surface were already
orthogonal and the lane-bound path was already generic. Adds no new `template_kind`: the review render reads the
extent target from the profile that already exists rather than inventing a presentation profile kind, since
"Instructor Guide" is a product label and not a control-plane noun. Widens nothing about what
`contract:assessment_plan_public_outline` may say publicly. Creates, absorbs, inventories, and duplicates no
instructor companion package. Opens no item content, scenario, key, rubric, secure variant, or LMS/student
material.

## 11. The product correction (2026-07-28) — the weekly packet

### 11.1 What the first real run got right, and what it got wrong

Sections 1–10 describe a vertical that worked. It resolved through the bounded resolver, verified a two-way
activation, read a real completed course read-only, reached private assessment metadata only through a
constructive reader, attributed every atomic claim to exactly one register, proved both repositories
byte-unchanged, and rendered. Every one of those properties is retained unchanged below.

**What it produced was not usable as an instructor-facing product.** Read as a document rather than as a
record, the guide spent its pages narrating the harness's own state: a register mark after each statement, a
five-entry legend, three unselected controls shown as empty slots with their targeted questions, the
arithmetic by which a date was derived, three paragraphs explaining which projected fields the manifests do
not declare, a syllabus-conflict disclosure, seven named section fill-in fields, six general course policies,
and a five-line handling disclaimer. A colleague opening it ten minutes before a meeting would have found one
worked example and one drafted misconception in among all of that.

That is not a rendering defect. It is a **product** defect, and the shape of it is worth naming precisely:
every governance property the family built was made VISIBLE at the point of use, and visibility was mistaken
for accountability. The two are different. Attribution that is enforced against a checked record and reported
in a run report is accountable; attribution printed after every sentence is merely loud.

### 11.2 The decision, and what changed because of it

Matt Hester made the governing product decision on 2026-07-28: guide granularity is **one instructional
week**; section specificity is **none**; the audience is **any instructor teaching the shared course
version**; the ordinary output is **practical teaching support** rather than governance explanation;
attribution and provenance are **retained internally and checked, but not printed** throughout the
instructor-facing PDF; missing metadata and unresolved control details are **disclosed in the run report**
rather than narrated in the guide; and the preferred format is a compact weekly packet with substantial
teaching help, examples, and writable notes.

That decision is transcribed in `policy:instructor_guide` v0.4.0 and bound by a signed selection to a NEW
profile, `template_profile:instructor_guide_weekly_packet` v0.1.0. A new instance rather than a version bump,
for two reasons: the compact meeting profile is bound two-way to a signature this harness may not re-issue on
a human's behalf, and — more importantly — the meeting profile is not wrong. It shapes a different artifact
for a different moment. It stays registered, stays active, and its first real run is retained unmodified as
historical evidence.

### 11.3 Where a suppressed detail went

The single rule that keeps a readable guide from becoming an unaccountable one:

> A detail removed from the ordinary output is **RELOCATED**, never deleted.

Every claim in the record carries `presentation: body` or `presentation: record_only`. A `record_only` claim
is kept in the record, carries its register, is checked exactly like a body claim, and is surfaced in the run
report — it is simply not printed. `check:instructor_guide_output` enforces both directions: at
`body_marks: none` every `body` claim must appear in the document and **no** `record_only` claim may. The
report is then obliged to carry what the page omits, because a detail suppressed from the page and absent
from the report has been answered by silence.

### 11.4 A presentation mode selects which assertion is honest; it never removes one

The rendered half of `check:instructor_guide_output` used to ask one question: does every claim print its
mark? At `body_marks: none` that question has no honest answer, so the checker asks four different ones — no
register mark, display label, or legend reaches the page; every body claim does; no record-only claim does;
and every drafted mathematical claim carries its **point-of-use cue** where it is read. The record half is
identical in both modes.

The three compensating obligations on drafted content survive in the form the correction allows. The
per-claim mark stays a **point-of-use** mark and becomes ordinary instructor language — "Draft — check the
numbers before class." — rather than a register token; the requirement was always that a reader meets the
warning where they read the claim, and a plain-language cue meets it better than a bracket they must look up.
The machine-drafted disclosure and the no-review-event statement compress into one restrained two-sentence
footer.

### 11.5 Section neutrality is a mechanism, not a discipline

The section-variable block existed because a guide prepared from one section and handed to another tempts a
generator to supply a room, an office-hours block, and an LMS link that are plausible, specific, and wrong for
the recipient. Removing the section removes that entire class of failure rather than managing it with empty
slots — but "we wrote it carefully" is a discipline, and a discipline is not a boundary. So every claim the
packet would **print** is scanned before anything is rendered, against a fixed section-logistics lexicon
(section number, office hours, LMS shell, room, clock time, ISO date, due date) plus person tokens taken from
the spec **and** derived from the run's own records, and a hit **fails the run closed**.

> **A guard that was too strict, caught by its own corpus.** The first version also refused any
> weekday-anchored calendar date, on the theory that dates were what the correction removed. It fired on the
> synthetic compressed week — because the term calendar's own row says "Mon Sep 7 holiday — no class", which
> is a course-version fact every section shares and the single most useful line on that week's page. What the
> correction actually removed is **derived** dates, and that is now enforced structurally instead: the weekly
> derivation never calls `derive_meeting_date`, and the record is asserted to carry no meeting-level date,
> weekday, or slot. A structural absence is a stronger claim than a scan, and it does not refuse a fact the
> packet should carry.

### 11.6 What the week packet observes rather than assumes

- **Which meetings the week has.** Declared candidate scopes on the profile, intersected with what the week's
  OWN calendar row carries, through two declared negative probes. A compressed week emits fewer teaching pages
  and records why each was dropped. A packet that emitted three because most weeks have three would have
  invented a class meeting; a packet that dropped one silently would be indistinguishable from a generator
  that failed.
- **Which graded artifact belongs to which meeting.** Two derived routes and no third: the manifest's own
  declared `slot` names the day, or the calendar's own weekly-rhythm sentence for that day names the
  artifact's declared type. Anything else stays at week scope rather than being attached by resemblance.
- **The anchor example.** The CHOICE of which page section anchors a meeting is drafted and marked as such;
  the MATERIAL under it is the page's own, quoted verbatim with its locator. A paraphrase of a statistical
  explanation is a new statistical claim, and this family may not make one.

> **A fabricated quotation, caught by reading the output.** The prose extractor originally skipped list lines
> and kept going, which JOINED the prose on either side of a list into a sentence the page does not contain —
> "…but now you compare: Overlaid histograms are a good companion display" — assembled entirely out of parts
> that do. The excerpt is now the section's contiguous opening prose and stops at the first list, and the list
> is carried separately as what it is.

### 11.7 What this correction did NOT do

It added no owner, lane, run purpose, lifecycle verb, readiness ladder, `gate_status`, operational proof, or
resolver capability; the resolver again needed zero code change. It widened the closed assessment projection
by nothing — still nine fields. It relaxed no boundary, retired no profile, rewrote no historical run, and
made no pedagogical approval: the signed selection records a PRODUCT decision and is explicitly not a claim
that any generated packet has been read by anybody.

**One line:** one bounded Prepare that assembles a private meeting guide from a course that already exists,
attributes every claim to exactly one register and proves it against the produced document, reaches private
assessment metadata only through a reader that structurally cannot over-return, renders for review without
gating on it, proves both source repositories untouched, and stops before anything outward-facing.
