# Production profiles and standing defaults — curriculum-agent-v3

> **What this document is.** A human-readable catalog of the profiles and standing defaults that the
> three normal drafting workflows actually resolve today: Course Draft, Assessment Draft / Assessment
> Program, and Weekly Instructor Guide / Instructor Guide Program. It states what each workflow
> currently selects, what explicit alternatives exist, what the real consumers make configurable, and
> how a successor is introduced without changing bytes that something already bound.
>
> **It is documentation, not authority.** It selects nothing, activates nothing, and approves nothing.
> Every standing selection lives in an owner-decision epoch record and is reached through that
> workflow's current-default selector; this page links those records rather than restating their
> complete configurations, because a copy here would be a second authority that could drift from the
> first. Where this page and a governed record disagree, **the record wins.**

## 1. What a profile is, in the implemented sense

A **profile** is a governed record carrying standing document and presentation defaults. It is not an
approval, not an authorization, and not pedagogical authority. Three properties matter in practice:

- **A profile is pinned, not merely named** — but the pin's FIELDS differ by workflow, and the
  differences are load-bearing rather than cosmetic:

  | Workflow | Fields the resolved pin carries | Consumer |
  |---|---|---|
  | Course Draft | `profile`, `version`, `resolution`, plus resolver-added `record_path` and `record_sha256` | [`_course_draft.py`](../scripts/_course_draft.py) `resolve_plan` |
  | Assessment Draft / Program | exactly `profile`, `version`, `resolution`, `record_sha256` — the grammar is **closed and rejects `record_path`** | [`check_assessment_draft_plan_structure.py`](../scripts/check_assessment_draft_plan_structure.py) `_pin_problems` |
  | Weekly Instructor Guide | `ref`, `template_kind`, `version`, `record_path`, `record_sha256` — and **no `resolution` marker at all** | [`_weekly_instructor_guide.py`](../scripts/_weekly_instructor_guide.py) `_pin_profile` |

  A same-id, same-version rewrite is a *different object* wherever a digest is bound, and does not
  resolve as the selection. Note that the Assessment resolver still finds the record's path through
  the registry — **a path used during lookup is not a path serialized into the plan.**
- **A profile's kind is closed.** A record of the wrong `template_kind` can never satisfy another
  kind's pin — the legacy `instructor_guide_profile` records cannot satisfy the Weekly Instructor
  Guide kernel's `weekly_instructor_guide_profile` pin, by construction.
- **Kind, title, registration and lifecycle are NOT compatibility.** A record can be registered,
  `lifecycle: active`, of the right `template_kind`, and carry a title that reads like a fit, and
  still refuse at the slot because it does not declare the parameter grammar that slot requires.
  §4 names four such records. Compatibility is established only by resolving the pin at the actual
  consumer.
- **Selecting a profile is not validating it.** Both Weekly Instructor Guide profiles are
  `lifecycle: active` *and* `validation_scope: synthetic_fixture_only`, deliberately. Selection is an
  owner authority decision; it does not relabel synthetic evidence as real-course validation.

Two adjacent record families are often confused with profiles and are not profiles:

| Record | What it is |
|---|---|
| **current-default selector** | a small mutable pointer naming which immutable epoch a NEW plan resolves from. It carries no defaults of its own and its bytes are never bound into a plan. Repointing it is human-reserved. |
| **default epoch** | an IMMUTABLE owner-decision record holding the standing selections themselves. A resolved plan binds it by path and SHA-256, and the kernel re-measures *that* record afterwards. |

The indirection exists for one reason: standing defaults are **versioned, never mutated**, so changing
a default can never invalidate an approval already given.

## 2. The shape every workflow shares

```text
current-default selector -> immutable default epoch -> resolved plan (pins epoch + profiles by digest)
                                                    -> one human approval over that plan digest
                                                    -> production / revision / rerender / recovery
```

**Course Draft and Assessment** record, for each standing slot, whether the value arrived as a
`standing_default` or as a `plan_override`, and the pre-approval summary shows which. **The Weekly
Instructor Guide does not use that marker**, because it has nothing to distinguish: an inherited pair
and an explicitly named pair are required to be the same selected pair and CONVERGE to an identical
resolved pin, checked through one shared invariant (§5). Across all three, nothing resolves silently:
an adjustment a human did not see is not an adjustment this architecture permits.

Two facts hold across all three workflows and are worth stating once:

- **Resolving a default produces a plan, never a write.** The Weekly Instructor Guide epoch records
  that explicitly in its `decision_effects`, and it is the behavior of the other two resolvers.
- **There is no automatic intent selection anywhere in v3.** An operator selects an explicit command.

## 3. Course Draft

**Selector:** [`decisions/authoring/course_draft_current_default.yml`](../decisions/authoring/course_draft_current_default.yml)
· **Current epoch:** [`course_draft_default_epoch.2026-12-12.yml`](../decisions/authoring/course_draft_default_epoch.2026-12-12.yml)
· **Model:** [`course-draft-model.md`](course-draft-model.md)
· **Runbook:** [`runbooks/authoring/course_draft.yml`](../runbooks/authoring/course_draft.yml)
· **Consumers:** [`scripts/_course_draft.py`](../scripts/_course_draft.py), [`scripts/authoring_cli.py`](../scripts/authoring_cli.py)

### Currently selected

| Slot | Standing selection | Where it comes from |
|---|---|---|
| site presentation | `template_profile:site_layout_course_family_sections_quiet_math_standing_v2` **0.8.0** | the 2026-12-12 epoch |
| instructional baseline | `control_profile:course_draft_baseline` **0.2.0** | the 2026-12-12 epoch (unchanged since the first) |
| course identity | **none — never a standing default** | selected per plan, or not at all |

Matt Hester's owner epoch of 2026-12-12 selected the neutral standing presentation 0.8.0. It is the 0.6.0 record with
its wording changed only: the family label reads "Governed Courseware live course-site family", and its stylesheet
carries 0.6.0's rules byte for byte under a neutral header comment. A plan resolved under the 2026-09-10 epoch keeps
0.6.0, and the base case and the baseline are unchanged.

The two standing selections resolve automatically for the recorded base case, and `resolve_plan`
admits **more than the strictly ordinary syllabus**. The admitted conditions, exactly:

| Syllabus facts | Standing defaults resolve? | Additional requirement |
|---|---|---|
| 3 credit hours, `standard_three_credit` delivery | yes | none — this is the ordinary case |
| 3 credit hours, `two_hour_hybrid` or `studio_supported` delivery | **yes** | the plan MUST also carry the recognized `hybrid_studio_supported` baseline modifier, so the adjusted ranges appear in the pre-approval plan with their reason. Without it the plan refuses; the adjustment is never silent. |
| a genuinely TWO-credit hybrid/studio course | no | it explicitly selects `control_profile:course_draft_baseline_two_credit_hybrid`, whose own ranges already carry the hybrid scale. Stacking the modifier on top of that variant is refused as a recording error, and selecting the variant for non-hybrid delivery is refused too. |
| anything else | no | the plan records an explicit selection for the slot, or it is refused with that reason stated: the standing defaults extend exactly as far as the recorded base case and no further |

### Available explicit alternatives

| Slot | Alternative | Note |
|---|---|---|
| site presentation | `site_layout_course_family_sections_quiet_math_standing` **0.6.0** | the standing selection of the 2026-09-10 epoch, until 2026-12-12. Still `lifecycle: active`, still reachable by an explicit `site_presentation` override recorded as `plan_override`, and still the resolution authority for every plan that recorded that epoch, the shipped `intro-biology` exemplar included. |
| site presentation | `site_layout_course_family_sections_quiet_math` **0.5.0** | the override-only record the standing 0.6.0 successor re-issues unchanged (same declarations, same stylesheet digest). Still `lifecycle: active`, still reachable by an explicit `site_presentation` override recorded as `plan_override`, and still the resolution authority for the two plans that pinned it. |
| site presentation | `site_layout_course_family_sections` **0.4.0**, `site_layout_course_family_live` **0.3.0**, `site_layout_course_site_standard` **0.2.0** | earlier standing selections; still `lifecycle: active` and still the resolution authority for every plan that recorded their epochs. 0.4.0 carries the inline-formula scrollbar chrome the 2026-09-10 epoch retires for new plans. |
| instructional baseline | `control_profile:course_draft_baseline_two_credit_hybrid` **0.2.0** | for a genuinely two-credit hybrid/studio course. Never a standing default. The kernel refuses it for non-hybrid delivery, and refuses the redundant `hybrid_studio_supported` modifier stacked on top of it. |
| instructional baseline | the `hybrid_studio_supported` **modifier** | a THREE-credit hybrid/studio syllabus keeps the standing baseline but MUST carry this modifier; the adjusted ranges appear in the pre-approval plan with their reason, and a silent adjustment refuses |
| course identity | `template_profile:presentation_identity_example_course` **0.1.0** | a synthetic example identity (generated artwork, holder "Example Course Team"), optional. A plan selecting none renders a text hero, no navigation mark, and a footer attributing no holder. An identity is selected whole or not at all; a half-selection refuses. |

Two compositions are **refused outright** for a real-course Course Draft, before any target or
lifecycle-state mutation: `control_profile:authoring_weekly_course_page_v3_generated_draft` and
`template_profile:page_anatomy_rich_course_notes_labs`. They exist for the old flat compiler's
regression fixtures.

### Records of the instructional-lab family (activated 2026-09-26)

Two records serve only a plan that declares the family `instructional_labs`
([`course-draft-instructional-labs.md`](course-draft-instructional-labs.md)), which Matt Hester's owner record
activated for ordinary Course Draft plans on 2026-09-26
([`course_draft_instructional_lab_activation.yml`](../decisions/authoring/course_draft_instructional_lab_activation.yml)).
Neither is a standing default: a lab plan selects both explicitly, and each real course still takes its own plan
and approval. Both carry `lifecycle: active` and `validation_scope: synthetic_fixture_only`, unchanged at
activation. The label is not a requirement: the kernel's typed resolution admits a profile whose lifecycle is
`active` or `supported`, and neither label activates anything (the owner activation and the family gate do). An
earlier version of this page, and the two profiles' own header comments, said `active` was needed so the resolver
could read them. This page is corrected; the header comments are left as written, because every lab plan binds
both records' bytes by SHA-256 and editing a comment would be drift.

| Slot | Record | Note |
|---|---|---|
| site presentation | `template_profile:site_layout_course_family_instructional_labs` **0.1.0** | the standing 0.6.0 shell and its stylesheet (same digest), with Notes conditional on `weekly_notes` and Labs conditional on `instructional_labs`. `requires_family: instructional_labs`: refused for any plan without the lab family, and a lab plan whose presentation has no section for the family refuses by name. Reached only by an explicit override recorded as `plan_override`; never a standing default. |
| lab baseline (the lab block's own slot) | `control_profile:course_draft_instructional_lab_baseline` **0.1.0** | records `settings.lab_production_scope` (lab guidance 500-4,000 words, at least three substantial sections, three ordered task steps, one checkpoint with a target of two, a worked demonstration unless the plan says why not). Always an explicit selection in the plan's `instructional_labs` block; it cannot fill the notes slot, and the notes baseline cannot fill the lab slot. Selects no page anatomy. |

### Starting configurations (active with the ordinary route since 2026-09-27; chosen per course, never standing)

A starting configuration (`contract:course_draft_starting_configuration`, folder `starting_configurations/`) is a
small, versioned, immutable record that a saved syllabus reading chooses for one course by path and digest
([course-draft-model.md](course-draft-model.md) section 13). It may set only the instructional baseline and the site
presentation by existing profile id and version, modifiers with a reason template the session completes for the
course, the family shape (notes only, lab-led, or notes with companion labs on chosen units, with the lab baseline
where labs are used), proposed per-unit exception kinds, and a unit rule. It never sets a syllabus fact, identity,
term, section, instructor, calendar date, assessment setting or weight, source posture, target or delivery root, or
anything for the Assessment Program or Instructor Guide workflows. No selector or epoch names one, the profile
resolver does not index them, and none is ever a standing default (Matt's default (c)). A successor is a new file
beside the old one, and a changed file is drift for every plan derived through it.

| Configuration | Instructional baseline | Site presentation | Modifiers | Shape | Pilot shape |
|---|---|---|---|---|---|
| P1 lecture without labs, full semester | `course_draft_baseline` 0.2.0 | quiet-math standing 0.6.0 | statistics / visually intensive | notes only | Intro Stats |
| P2 lecture, three-credit hybrid | `course_draft_baseline` 0.2.0 | quiet-math standing 0.6.0 | statistics and hybrid: exactly 3 visuals per unit | notes only | |
| P3 two-credit hybrid studio | `course_draft_baseline_two_credit_hybrid` 0.2.0 | quiet-math standing 0.6.0 | none | notes only | |
| P4 lab-led | `course_draft_baseline` 0.2.0, which governs no page | instructional-labs layout 0.1.0 | none; a hybrid or studio syllabus records the hybrid adjustment as Matt's decision | lab-led | Math Software |
| P5 lecture with companion labs | `course_draft_baseline` 0.2.0 | instructional-labs layout 0.1.0 | none | notes with labs on chosen units | Bayesian |

This table gives the first version, 0.1.0, of each configuration. The later versions, which change only the site
presentation, are in the tables of the next section.

A configuration's selections reach the plan as explicit `plan_override` selections, so the production scope is the
kernel's own resolution of the baseline, the modifiers and the unit exceptions; configurations add no scope rule.
They are active with the route that reads them since Matt Hester's owner activation of 2026-09-27
([`course_draft_offering_route_activation.yml`](../decisions/authoring/course_draft_offering_route_activation.yml)).
The activation made none of them a default: each real course still chooses one in its own saved reading.

### Student presentations: offering and course reference (2026-09-29; neutral successors 2026-12-12)

Mission CURR-COURSE-DRAFT-PRESENTATION-V01-001 added four site presentations that declare `student_wording`, each a new
record beside the unchanged one it succeeds, and eight starting configurations that pin them. Matt Hester accepted
their design on 2026-09-29 and returned it for one corrective, which changed the four records in place, versions kept,
before any reached a plan. They are in this repository at those versions. No epoch or selector names any of them, so
none is a standing default, and a plan reaches one only by an explicit `site_presentation` override (normally through
a configuration, which the saved-reading route admits by path and digest like any other). Their evidence is synthetic.
The neutral successors of 2026-12-12, in the second table below, follow the same rules.

| Record | Succeeds | What students see |
|---|---|---|
| `template_profile:site_layout_course_family_offering` **0.7.0** | quiet-math standing 0.6.0 | the current offering: the delivery mode in words ("In person"), dates as people write them ("August 24 to December 15, 2026"), "How the course runs" in sentences, and each source's access and licence stated separately ("Openly available (access checked); licence stated as CC BY-SA 3.0, not yet confirmed"); no meeting days, clock times, or number or length of meetings anywhere, since one site can serve several sections, and in their place, on the landing, the schedule and the syllabus summary, "Your section's meeting days and times are in its syllabus and on Blackboard." |
| `template_profile:site_layout_course_family_reference` **0.7.0** | quiet-math standing 0.6.0 | a course reference: no term, dates, meeting days or times, delivery mode, or calendar year on any page the kernel composes or in the emitted configuration, and a fixed statement that the site is a reference rather than a current offering |
| `template_profile:site_layout_course_family_instructional_labs_offering` **0.2.0** | instructional-labs layout 0.1.0 | the offering wording, for lab-led and mixed courses (`requires_family: instructional_labs` unchanged) |
| `template_profile:site_layout_course_family_instructional_labs_reference` **0.2.0** | instructional-labs layout 0.1.0 | the course-reference wording, for lab-led and mixed courses |

The same owner decision as the 2026-12-12 epoch accepted a neutral successor of each, a new record beside it. Each
keeps its predecessor's shell and wording rules, takes the neutral family label "Governed Courseware live course-site
family", and, under the offering wording, points students to "Your section's meeting days and times are in its
syllabus and in your course's learning management system." None is a standing default.

| Record | Succeeds |
|---|---|
| `template_profile:site_layout_course_family_offering_v2` **0.8.0** | offering 0.7.0 |
| `template_profile:site_layout_course_family_reference_v2` **0.8.0** | reference 0.7.0 |
| `template_profile:site_layout_course_family_instructional_labs_offering_v2` **0.3.0** | instructional-labs offering 0.2.0 |
| `template_profile:site_layout_course_family_instructional_labs_reference_v2` **0.3.0** | instructional-labs reference 0.2.0 |

The shell of each (stylesheet by the same digest, navigation, page options) is its predecessor's, except one page
option: each declares `toc_expand: 2` (emitted as `toc-expand: 2`), which asks Quarto's page script to hold a lesson
page's contents rail open to the section level at load, and which no earlier presentation declares. Measured on
synthetic lesson and lab pages, it changes nothing a reader sees: served, Quarto's script already opens the sections
under the active page heading at load under every presentation, earlier ones included; opened from disk, the script
(an ES module) does not run, and the rail shows the page heading alone under every presentation, with or without the
setting. The kernel reads `student_wording` and `toc_expand` only for
a presentation that declares them, so a plan pinning any earlier presentation composes the same bytes as before; the
presentation proof (`validate_v3_course_draft_presentation.py`, PR12) holds them to the digests canonical `c705af0`
composed. Under the offering wording a plan whose delivery mode has no wording refuses at resolution, rather than
showing the stored value; so does a plan whose printed wording names its own meeting pattern or contact pattern, or
whose course-level wording (the fields listed below) names a weekday or a clock time, and composed pages and the
configuration are scanned again for the two patterns. The plan, its private records and the one approval summary keep
the meeting pattern, and the summary quotes the sentence students read in its place. Under the reference wording the
plan still carries its term and
calendar (the private records and the one approval summary show them, and the summary says which presentation is
selected); a plan whose course-level wording (title, course number, purpose, audience, constraints, public-site
description, lab workloads) would print the term, a term date, the meeting pattern, a weekday, a clock time or the
calendar year refuses at resolution, as does content wording (outcomes, units, sources, lab titles and files) that
would print the term, a term date or the meeting pattern; composed pages and the configuration are scanned again, and
an authored notes or lab page naming the term, a term date or the meeting pattern refuses at bundle verification. A
lesson page's browser tab title is not changed by any of them (see the mission's return).

| Configuration | Site presentation | Otherwise |
|---|---|---|
| P1 `course_draft_p1_lecture_without_labs` **0.2.0** | offering 0.7.0 | P1 0.1.0 unchanged, which it supersedes by digest |
| P2 `course_draft_p2_lecture_three_credit_hybrid` **0.2.0** | offering 0.7.0 | P2 0.1.0 unchanged, superseded by digest |
| P3 `course_draft_p3_two_credit_hybrid_studio` **0.2.0** | offering 0.7.0 | P3 0.1.0 unchanged, superseded by digest |
| P4 `course_draft_p4_lab_led` **0.2.0** | instructional-labs offering 0.2.0 | P4 0.1.0 unchanged, superseded by digest |
| P5 `course_draft_p5_lecture_with_companion_labs` **0.2.0** | instructional-labs offering 0.2.0 | P5 0.1.0 unchanged, superseded by digest |
| `course_draft_p1_lecture_without_labs_reference` **0.1.0** | reference 0.7.0 | P1's settings otherwise |
| `course_draft_p4_lab_led_reference` **0.1.0** | instructional-labs reference 0.2.0 | P4's settings otherwise |
| `course_draft_p5_lecture_with_companion_labs_reference` **0.1.0** | instructional-labs reference 0.2.0 | P5's settings otherwise |
| P1, P2 and P3 **0.3.0** | offering 0.8.0 | the 0.2.0 configuration's settings otherwise |
| P4 and P5 **0.3.0** | instructional-labs offering 0.3.0 | the 0.2.0 configuration's settings otherwise |
| P1 reference **0.2.0** | reference 0.8.0 | the 0.1.0 reference configuration's settings otherwise |
| P4 and P5 reference **0.2.0** | instructional-labs reference 0.3.0 | the 0.1.0 reference configuration's settings otherwise |

The earlier configurations stay chosen-per-course alternatives, and every saved reading that already chose one keeps
binding it by digest. A new course would normally choose a 0.3.0 configuration or a reference 0.2.0. Choosing any of these for a course, and making any of them a default, stay Matt Hester's.

### What the plan actually makes configurable

Beyond the three slots above, the resolved plan carries course identity facts, the byte-bound
syllabus, the unit list, the artifact families the course actually has, outcomes and constraints, the
source posture, the one target root, and the local-preview mode. `production_scope` is
**resolver-computed** from the baseline plus recorded per-unit exceptions — not a free field.

## 4. Assessment Draft and Assessment Program

**Selector:** [`decisions/assessment_production/assessment_draft_current_default.yml`](../decisions/assessment_production/assessment_draft_current_default.yml)
· **Current epoch:** [`assessment_draft_default_epoch.2026-12-09.yml`](../decisions/assessment_production/assessment_draft_default_epoch.2026-12-09.yml)
· **Models:** [`assessment-draft-model.md`](assessment-draft-model.md), [`assessment-program-model.md`](assessment-program-model.md)
· **Consumers:** [`scripts/_assessment_draft.py`](../scripts/_assessment_draft.py), [`scripts/_assessment_program.py`](../scripts/_assessment_program.py), [`scripts/assessment_production_cli.py`](../scripts/assessment_production_cli.py)

One epoch serves both levels: an Assessment Program records the exact epoch it measured and threads it
into every derived child, so repointing the selector can never invalidate an approved program.

### Currently selected

| Slot | Standing selection |
|---|---|
| PDF appearance | `template_profile:assessment_pdf_style_course_handout_standard_tagged_v3` **0.3.0** |
| problem set | `assessment_document_anatomy_problem_set_v7` **0.7.0** |
| quiz / exam | `assessment_document_anatomy_quiz_exam` **0.1.0** |
| guided worksheet | `assessment_document_anatomy_guided_worksheet` **0.1.0** |
| analytic / project brief | `assessment_document_anatomy_analytic_project_brief` **0.1.0** |
| exit ticket | `assessment_document_anatomy_exit_ticket` **0.1.0** |
| visual-stimulus contract | the v0.2 proposal and the 2026-08-19 owner activation, each pinned by path and SHA-256 |

**What the 2026-12-09 decision changed, and what it did not.** Matt's decision to make "Problem Set
v0.7" a standing default, after the Phase 2 verification and the Week 6 proof inspection, changed one
pairing for **newly resolved** Draft plans and Program children: the problem_set pairing became
the formula-row clearance structure v0.7, v0.6 with each formula in a formula table padded above
and below and the render refusing two adjacent formulas closer than 1.5pt. The appearance, the
other four pairings and the visual contract are copied from the 2026-11-02 epoch unchanged. Prior
approvals keep their own recorded epochs and profile pins, and no profile's bytes changed.

**What the 2026-11-02 decision changed, and what it did not.** Matt's words, "ok yes make this
default" and then "3-tune first", made two changes for **newly resolved** Draft plans and Program
children. The standing PDF appearance became tagged v0.3: tagged v0.2 plus wide tables that wrap,
with the rendered right edge of every table checked, and with any overfull line in the compiled
document refused, in every family. The problem_set pairing became the tuned-wording structure v0.6:
the v0.5 notation, formula table, stem layout and callout rules, with wording measures whose caps
refuse a setup over 120 words, a part over 70 words or with more than 4 tasks, and a hyphen between
two digits inside `text(...)`. The other four pairings and the visual contract are unchanged. Prior
approvals keep their own recorded epochs and profile pins; tagged v0.3's and v0.6's bytes are
unchanged, and the epoch supersedes their dormant comments for default selection only.

**What the 2026-09-07 decision changed, and what it did not.** It changed the standing PDF appearance
for **newly resolved** Draft plans and Program children to tagged-v2. Family pairings and the visual
contract are unchanged. Prior approvals keep their own recorded epochs and profile pins and are never
upgraded by a default change. The pinned toolchain root and the semantic source fields
(`document_language`, informative-figure alternatives) remain required, and there is **no untagged
fallback**.

**Scope of the tagging evidence.** Mechanical tagging and source-derived formula alternatives are
behavior of *this* renderer. They establish no accessibility or PDF/UA conformance, no Ally result,
and no assistive-technology usability — and they say nothing about the separate Instructor Guide
renderer, which is a different component with its own print profile.

### Available explicit alternatives

| Slot | Alternative | Note |
|---|---|---|
| PDF appearance | `assessment_pdf_style_course_handout_standard_tagged_v2` **0.2.0**, `..._course_handout_standard_tagged_v1` **0.1.0**, `..._course_handout_standard_v2` **0.2.0**, `..._course_handout_standard` **0.1.0** | the **verified** modern alternatives: each declares the `handout_params` mapping the normal `pdf_appearance` slot requires, and each resolves at the consumer. tagged-v2 was the standing appearance from 2026-09-07 to 2026-11-02 and still binds every plan resolved then. Reached by a visible `pdf_appearance` override recorded as `plan_override`. |
| quiz / exam structure | `assessment_document_anatomy_quiz_compact` 0.1.0 | the deliberate short-sitting quiz structure; **selectable only as a visible plan override**, never as a standing pairing |
| problem set structure | `assessment_document_anatomy_problem_set_v3` 0.3.0, `..._problem_set_v2` 0.2.0 and the original `..._problem_set` | earlier pairings (v0.3 until 2026-11-02), still resolving for the plans that recorded their epochs |
| problem set structure | `assessment_document_anatomy_problem_set_v5` **0.5.0** | registered 2026-11-01 (CURR-ASSESSMENT-FORMULAS-WORDING-V01-001): the v0.4 problem set plus formulas in the course notes' own notation (upright abbreviations and `text(...)`), the formula table, indented later stem paragraphs, formulas in callouts, wording measures that warn or refuse, and a separate-paper line that names no document type. No epoch pairs it: its tuned successor v0.6 is the standing pairing since 2026-11-02. Reached only by a visible `document_structure` override recorded as `plan_override`. See [`assessment-draft-model.md`](assessment-draft-model.md). |
| problem set structure | `assessment_document_anatomy_problem_set_v7` **0.7.0** | registered 2026-12-08 and **paired by Matt Hester's 2026-12-09 epoch** (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001): v0.6 plus `formula_row_padding_pt` 1.0, so each formula in a formula table is padded above and below and the render refuses two adjacent formulas closer than 1.5pt. A new record: v0.6 is unchanged, and every plan that bound an earlier epoch keeps its v0.6 pin; a v0.6 pairing stays reachable only by a visible `document_structure` override recorded as `plan_override`. See [`assessment-draft-model.md`](assessment-draft-model.md). |

### Four registered appearance records that the normal Draft slot REFUSES

`assessment_pdf_style_compact_exam` 0.1.0, `assessment_pdf_style_analytic_brief` 0.1.0,
`assessment_pdf_style_guided_worksheet_lab` 0.1.0 and `assessment_pdf_style_department_standard`
0.1.0 are registered, `lifecycle: active`, and of the right `template_kind`. They are **not**
available Assessment Draft appearance overrides.

Each declares a `style_params` mapping. The normal `pdf_appearance` slot requires `handout_params`
(`SLOT_EXPECTATIONS` in
[`check_assessment_draft_plan_structure.py`](../scripts/check_assessment_draft_plan_structure.py),
whose grammar is `handout_param_errors` in
[`_assessment_draft_content.py`](../scripts/_assessment_draft_content.py)). Resolving any of the four
at that slot therefore fails with `pdf_appearance: handout_params is not a mapping` — a controlled
refusal on the missing parameter grammar, not a lookup or registration failure.

They are **retained legacy-style records**. This catalog names no implemented consumer for them,
because tracing one would take a source trace this documentation does not have. Do not read their
presence in `template_profiles/` as availability.

### What the plan actually makes configurable

The resolved plan carries course identity and the public source set — **byte-bound only where the
source's declared access is byte-bearing.** A local file (`path` + `sha256`) and a local manifest
(`manifest_path` + `manifest_sha256`) are bound; a **URL reference** and a **described-only** source
are admitted deliberately and are carried with `verification: unverified_reference`, never silently treated as
bound. Beyond the sources it carries assessment family,
title and purpose; coverage (units, topics, outcomes); expectations (student time, item count,
item-type mixture); the intended balance across interpretation, computation, visual reasoning,
explanation and transfer; allowed resources; the response **medium**, the response-space policy, and
the response **location** (`on_handout` or `separate_paper` — a deliberate choice, never inferred from
a title string); the two profile pins; recorded adjustments with reasons; and the one private target
root. Each response decision carries its own resolution word, so an inherited value and a chosen one
stay distinguishable in the record.

## 5. Weekly Instructor Guide and Instructor Guide Program

**Selector:** [`decisions/instructor_guide/weekly_instructor_guide_current_default.yml`](../decisions/instructor_guide/weekly_instructor_guide_current_default.yml)
· **Current epoch:** [`weekly_instructor_guide_default_epoch.2026-12-09.yml`](../decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml)
· **Models:** [`weekly-instructor-guide-model.md`](weekly-instructor-guide-model.md), [`instructor-guide-program-model.md`](instructor-guide-program-model.md)
· **Consumers:** [`scripts/_weekly_instructor_guide.py`](../scripts/_weekly_instructor_guide.py), [`scripts/_instructor_guide_program.py`](../scripts/_instructor_guide_program.py)

### Currently selected

| Slot | Standing selection |
|---|---|
| content shape | `template_profile:instructor_guide_weekly_teaching_guide_v2` **0.2.0** (the teaching format, second edition) |
| print presentation | `template_profile:instructor_guide_weekly_teaching_guide_print_v2` **0.2.0** (the calm layout) |

Matt Hester's owner epoch of 2026-12-09 selected this pair, the teaching format's second edition,
below. It also pins the Program's own authority — `runbook:authoring:instructor_guide_program` 0.3.0
and `policy:instructor_guide_program` 0.3.0 — by path and digest, carried unchanged from the
2026-10-02 and 2026-08-29-r1 epochs, and records Program kernel 0.3.0 with
`validation_scope: synthetic_fixture_only`; every week of a new Program plan inherits the second
edition. Producing a guide under it needs Poppler's pdftotext for the calm render checks.

**Earlier selections.** The teaching format's first edition, `template_profile:instructor_guide_weekly_teaching_guide`
**0.1.0** and `template_profile:instructor_guide_weekly_teaching_guide_print` **0.1.0**, was the
standing pair from 2026-10-02 to 2026-12-09 (the 2026-10-02 epoch), and stays active as the
authority of every plan that bound that epoch; a new plan naming it refuses as `UNSELECTED PROFILE`.
The first format's pair, `template_profile:instructor_guide_weekly_guide`
**0.6.0** and `template_profile:instructor_guide_weekly_guide_print` **0.3.0**, was the standing pair
from 2026-08-28 to 2026-10-02 (the 2026-08-28, 2026-08-29, and 2026-08-29-r1 epochs). It stays active
and on disk as the authority of every plan that bound one of those epochs; a new plan naming it
refuses as `UNSELECTED PROFILE`.

### The pair rule, exactly

A plan may **omit both** pins and inherit the standing pair, or **name that exact pair** and resolve
identically. Everything else refuses, by name:

- a **half pair** (one pin named, the other omitted) — `HALF PAIR`;
- a profile no owner decision names — `UNSELECTED PROFILE`;
- a stale version — `STALE PROFILE VERSION`;
- a same-identity record at a different governed path — `WRONG SELECTED PATH`;
- a same-id, same-version **rewrite** — `WRONG SELECTED BYTES`.

Inherited and explicitly named pins run through the *same* invariant, so "explicit and inherited
converge" is a proven property rather than a hope. **There are no arbitrary Guide profile overrides:**
a changed pair requires a new recorded owner selection — a new epoch and a repointed selector — not a
plan field.

### The legacy records that are deliberately not alternatives

`template_profile:instructor_guide_compact_meeting_notes` 0.3.0 and
`template_profile:instructor_guide_weekly_packet` 0.1.0 are retained and `lifecycle: active`, but they
carry `template_kind: instructor_guide_profile` and therefore cannot satisfy this kernel's pin at all.
They belong to the legacy Instructor Guide PREPARE path
([`instructor-guide-prepare-model.md`](instructor-guide-prepare-model.md)), which is untouched and
separate.

### The teaching format's first edition: the standing pair from 2026-10-02 to 2026-12-09 (candidate 2026-09-30; revised three times 2026-10-01; selected 2026-10-02)

`template_profile:instructor_guide_weekly_teaching_guide` 0.1.0 (content) and
`template_profile:instructor_guide_weekly_teaching_guide_print` 0.1.0 (print) are a **second format**
of the same two kinds: a teaching guide an instructor can teach from as written, authored to the
advisory, reviewer-judged standard `control:weekly_teaching_guide_authoring_standard`. Since its
corrective 001 it is one guide for the whole week, organized by the week's learning objectives: it
names no day, meeting, section, clock time, or class minutes and places no graded work, so one guide
serves every section of a course whatever its meeting pattern; a teaching-format plan binds no
assessment projection and declares no class-time allocations. Since its corrective 002 (in place, at
the same versions) it also opens with a composed week map, marks places to stop, opens each objective
with what students should leave with, keeps result tables after the work, adds questions to ask the
class, screens board problems for listed pointer phrases and the wording the guide's author writes
about the week's data for listed overclaims, may carry one real-data extra problem, keeps the shared
example to two objectives, and reads none of the first format's teaching controls, so a plan carrying
a decision it does not use is refused by name. Since its corrective 003 (in place, at the same
versions) the honest-claims screen switches off when a learning objective names a listed inference
term and never reads a source's or the instructor's own words, a result table keeps a statement's
data on the board, and a carried decision the format uses must print.
Both records are `lifecycle: active`
since Matt Hester's owner epoch of 2026-10-02, which pins them by id, version, path, and raw digest
and which the selector named until the 2026-12-09 epoch; until 2026-10-02 they were proposed, and the
selection gate refused them.
The two formats do not mix: validating a guide record under one format's content profile and the
other's print profile refuses as `MISMATCHED PAIR`. See
[`weekly-instructor-guide-model.md`](weekly-instructor-guide-model.md) §12n.

### The teaching format's second edition, 0.2.0: SELECTED (2026-12-09, CURR-GUIDE-V02-ASSESSMENT-HARDEN-001)

`template_profile:instructor_guide_weekly_teaching_guide_v2` **0.2.0** (content) and
`template_profile:instructor_guide_weekly_teaching_guide_print_v2` **0.2.0** (print) are successors of
the teaching pair, written as new records beside it; the 0.1.0 pair and its bytes are unchanged, and
every plan that bound an earlier epoch keeps it. Matt Hester's owner epoch of 2026-12-09
(`decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml`) selects and
activates both, pinning each by id, version, path, and raw SHA-256, and each names that epoch back in
`selection_decision_ref`; the weekly selector points at it. A new Weekly Instructor Guide plan, and
each week of a new Instructor Guide Program plan, now inherits the second edition.

- **Content.** Four record features: a worked example's `setting` printed in its card, a table
  inside a worked-example step, an extra problem in lettered parts (a to f, each a prompt and its
  walkthrough), and the `causal_diagram` visual primitive. Wording limits counted in words over the
  drafted texts, with table cells never counted: a **budget** per field that only warns (listed in
  the run report), a **cap** per field that refuses at production, counted limits (lecture
  paragraphs, example steps, step-table rows and columns, parts), and a whole-guide budget. No notes
  lines print inside an objective's section by default (`notes_lines: 0`).
- **Print.** The calm layout (`presentation: calm_v2`): the week map as one table on the first page
  (the overview does not list the objectives again), a running header from page 2 (the extra
  problems open on their kicker alone), "Page X of Y" on every page, an extra problem and an
  objective's heading kept whole, a worked example breaking only between its steps
  (`examples_break_between_steps: true`, its opening held with its first step), causal-diagram
  arrows routed clear of every box under a one-line caption, objective headings without a list
  item's trailing semicolon, body type 9.8 pt over a 9.5 pt floor, and an optional trailing notes
  sheet (off). Four render checks
  refuse a production run: the week map and every objective's row on the first page; "Page X of Y"
  on every page; no shrink-to-fit (the body type prints at the profile's size); and no word past a
  side margin. The last two read word boxes with Poppler's `pdftotext -bbox`, and a pdftotext that
  is not Poppler's is refused by name (`CURRICULUM_AGENT_V3_PDFTOTEXT` names one).

The two editions do not mix: one edition's content profile with the other's print profile refuses as
`MISMATCHED PAIR`. See [`weekly-instructor-guide-model.md`](weekly-instructor-guide-model.md) §12o.

### What the plan actually makes configurable

Not the profiles. A Weekly Instructor Guide plan carries the course **offering** and term, the
optional explicitly-carried instructor name, the selected week, the five source authorities — four
of them byte-bound by path and digest, the fifth (the optional assessment projection) byte-bound
only when its `status` is `available`, and otherwise carrying `not_applicable` or `absent` with a
reason — the private target root, the clean-PDF delivery path, and the extra-problem reserve —
which the plan may **raise** above the pinned profile's floor and may never lower. Meeting instances
and dropped meetings are *derived* from the canonical schedule, not declared.

## 6. Content and expectation settings versus presentation settings

The distinction is load-bearing, and the repository enforces it in different places for each workflow.

| | Content / expectation | Presentation |
|---|---|---|
| **Course Draft** | `control_profile:course_draft_baseline` — extent ranges, structural obligations, per-unit exceptions | `template_profile:site_layout_*` — navigation shape, palette, typography, the emitted project config |
| **Assessment** | `assessment_document_anatomy_*` — the document's structure for its family | `assessment_pdf_style_*` — page appearance, title presentation, tagging behavior |
| **Instructor Guide** | `instructor_guide_weekly_teaching_guide_v2` (standing since 2026-12-09) — the guide's parts, wording limits, the extra-problem reserve | `instructor_guide_weekly_teaching_guide_print_v2` — page, the calm layout, typography, print primitives, render checks |

Changing a presentation record changes how the same governed content looks. Changing a content or
expectation record changes what the harness *requires of* the content, so it can turn a previously
conforming artifact into a non-conforming one. They are versioned independently for that reason.

A third, stricter category sits underneath both: the **invariant evidence policy** layer in
[`control_profiles/base_invariant.yml`](../control_profiles/base_invariant.yml). It answers *how
evidence is judged*, not how an artifact is built, and a child composition may not change it **in
either direction** — see [`vocabulary.md`](vocabulary.md) and
[`authoring-observed-evidence-model.md`](authoring-observed-evidence-model.md).

Its `final_rendering_inspected: false` and `code_execution_performed: false` describe **the shared
source-observation layer over Quarto/Markdown course pages**. They are not a claim that no component
in v3 ever renders or inspects a rendered artifact: the Assessment Draft renderer compiles a PDF,
re-screens its extracted text, and records rendered position-mark evidence, and the Weekly Instructor
Guide kernel prints twice and re-screens the extracted text of what it printed. Those are **different
components carrying their own evidence for their own artifacts**. Flipping an invariant
observation-policy value because a newer path renders would make the shared observer claim something
it still does not do.

## 7. Introducing a successor without changing previously bound bytes

This is the procedure the repository has followed for every standing change to date, and the reason no
approval has been invalidated by one.

1. **Add, never edit.** Write a NEW profile record beside the existing one. Editing a selected record
   in place changes its digest and breaks every plan that pinned it.
2. **Decide separately whether the successor is a default.** A successor may exist and be reachable by
   explicit plan override without any epoch naming it — the position the quiet-math site profile
   held from 2026-09-01 until the 2026-09-10 epoch issued its standing successor. Making a
   successor a default is a separate, human-reserved decision.
3. **Record a NEW immutable epoch** carrying the new standing selection, referencing the epoch it
   succeeds by path and digest, and leaving that predecessor unedited.
4. **Repoint the current-default selector** at the new epoch and leave the predecessor **listed** with
   `status: superseded`. A superseded epoch stays listed and stays on disk because a resolved plan
   re-measures the epoch it actually bound.
5. **Pin line endings before first use** wherever a digest is load-bearing. A record whose raw SHA-256
   is recorded elsewhere needs an exact-path `text eol=lf` rule in
   [`.gitattributes`](../.gitattributes), or a fresh Windows clone materializes it as CRLF and its
   pins stop matching. This repository has repaired that class of defect more than once.
6. **Do not move a semantic version for a byte-representation change.** Moving a version for a
   line-ending normalization would falsely assert a shape change and invalidate a live selection.

An epoch that turns out to be defective is corrected the same way — a correction-only successor, with
the defective record preserved, still listed, and its defect stated. The 2026-08-29 → 2026-08-29-r1
Instructor Guide pair is the worked example.

## 8. Supported configuration versus work that needs new behavior

**Supported today, through a plan field or an owner decision:**

- selecting an existing alternative site presentation, instructional baseline, PDF appearance, or
  document anatomy, wherever that slot admits a `plan_override`;
- declaring a recognized baseline modifier with its reason;
- selecting or omitting a course identity;
- raising a floor the pinned profile declares (never lowering one);
- opening a new epoch that selects an existing profile record;
- binding an Assessment Program planning export in a weekly guide plan or a Program week
  (`sources.assessment_projection` plus `assessment_time_allocations`). Since Matt Hester's owner
  activation of 2026-09-23
  ([`assessment_program_guide_planning_export_activation.2026-09-23.yml`](../decisions/assessment_production/assessment_program_guide_planning_export_activation.2026-09-23.yml))
  the ordinary weekly and Program paths admit an ORDINARY export that
  `program-guide-planning-export` wrote from an approved program plan. The consumer contract
  [`weekly_instructor_guide_assessment_projection`](../contracts/authoring/weekly_instructor_guide_assessment_projection.yml)
  stays **Authoring-owned**: a grammar 0.1.0 projection is still admitted only when it declares
  `authority: synthetic_fixture_only`, and a grammar 0.3.0 export only under its own literal,
  against the exact calendar the plan binds, and through the execution-scope rule (a synthetic
  evaluation export enters only through the kernel's in-process seam); anything else fails closed
  at the record and again at the kernel. No profile, selector, or epoch runs or selects an export,
  and no real course has used one: each real program's export and each real guide plan is its own
  approved operation. This entry stood under "NOT supported by configuration" below until the
  activation, as a real-course run of an inactive CANDIDATE exporter; before 2026-09-12 it said the
  exporter did not exist. The Program's standing configuration above is unchanged. **Since
  2026-10-02** the standing weekly format is the teaching format, which binds no export and declares
  no allocation, so a NEW weekly plan or Program week cannot bind one and is refused by name if it
  tries; the export path serves the plans bound to an earlier epoch. Whether graded work ever returns
  to the guide is one of the 2026-10-02 epoch's deferred questions.

**Needs a NEW RECORDED OWNER SELECTION — not new code:**

- a different Weekly Instructor Guide profile pair. A structurally valid successor pair that no
  owner decision currently names refuses as `UNSELECTED PROFILE`; what it needs is a new immutable
  epoch and a repointed selector (§7), which is a human-reserved decision rather than an engineering
  task. A **half pair** is a different case: it is an invalid plan shape and no owner decision could
  make it valid.
- a different standing site presentation, instructional baseline, or PDF appearance among records
  the relevant consumer already accepts.

**NOT supported by configuration — these need new checker or renderer behavior, and are separate
work:**

- a genuinely new document family, anatomy, print primitive, or parameter grammar that no checker
  validates — including making one of the four `style_params` records of §4 usable at the normal
  Draft slot;
- an appearance or anatomy record whose declared parameter grammar the slot does not admit;
- an accessibility or PDF/UA conformance claim of any kind;
- lowering a structural floor, relaxing a blocking role, or weakening an invariant-layer value;
- program-level revision or same-target succession in either Program;
- a combined whole-course Instructor Guide binder (`ceiling.no_binder` is exactly true).

### One proposed successor, named here so it is discoverable

The **existing-governed-source Assessment Draft successor** is `status: proposed` and DORMANT
behind its own activation gate
([`assessment_draft_existing_source_contract_v01_proposal.yml`](../decisions/assessment_production/assessment_draft_existing_source_contract_v01_proposal.yml)).
It is not a standing default, not an available override, and not selectable: it needs both an owner
ratification and a separately authored activation record, and neither exists. Its detailed
description in [`assessment-draft-model.md`](assessment-draft-model.md) is unchanged, and naming it
here activates nothing.

## 9. What no profile does

A profile carries document and presentation defaults. It does not approve a plan, authorize a run,
grant private-content access, certify mathematical or statistical correctness, certify accessibility,
determine source rights, or make anything release-ready. Every selector and every epoch in this
repository carries an explicit `grants_no_authority` block saying so, and every one of those flags is
false.

**One line:** a selector points at an immutable epoch; the epoch holds the standing selections; a plan
pins what it resolved by digest and shows the human which values were standing and which were chosen;
and a successor is always an addition beside the record it succeeds, never an edit of it.

## 10. Pedagogical defaults, instructor sovereignty, and evidence scope

**Pedagogy as supportive background (instructor sovereignty).** This harness treats educational research as advisory background and opt-in scaffolding, never as an override of the instructor's chosen instructional format, cadence, or classroom authority (for example, warm-up, lecture, and quiz versus hybrid studio or flipped active learning). Starting configurations are chosen per course and are never standing defaults. Structural and completeness checks verify only that what the instructor approved in the plan was produced (declared outlines, assessment ecologies, and required section roles), never that the instructor adopted a particular teaching philosophy.

**Evidence scope for v1.0.0.** No pedagogy or assessment control in v1.0.0 cites research or carries an evidence field, and none claims that following it or producing materials with the harness yields a learning effect. The advisory pedagogy patterns are consistent with consensus reports and reviews examined during release preparation, while the following production defaults carry explicit v1.0.0 boundaries:

- **Worked-example counts:** Floor and target counts (such as floor 1, target 2 in `course_draft_baseline`) are production targets; v1.0.0 does not record learner expertise or adapt counts automatically (fading schedules, completion problems, and self-explanation prompts are deferred to v1.1+).
- **Practice cadence:** Weekly quizzes and a cumulative final define a scheduling shape only, not a spaced-retrieval or interleaving dosage schedule.
- **"A common mistake" / `misconception_treatment`:** v1.0.0 checks presence of the section; its internal form (such as refutation structure explaining why a misconception fails) is not grounded in reviewed research for this release.
- **Visual count targets:** Visual floors and targets (ranging from 0 on hybrid/default pages to 2-5 in the notes baseline and 3-8 or 4-8 under statistics-intensive profiles) are production defaults for layout and density, not research-derived minimums.
- **Worked demonstrations in labs:** The instructional-lab family (activated for ordinary Course Draft plans on 2026-09-26 and never a standing default; see section 3) checks for a worked demonstration unless the approved plan records why a lab omits one, without enforcing section ordering; v1.0.0 does not model lab format comparisons or productive-failure sequencing, and lab ranges remain proposed for review.
- **AI-use policy:** AI use is governed by the sealed syllabus and restated by reference in instructor guides; v1.0.0 does not yet carry a per-assessment field distinguishing AI-assisted practice from supervised unaided verification.
- **Disciplinary origin:** Several authoring examples and defaults originated in introductory statistics; broader cross-STEM generalization and evidence-linked controls are planned for v1.1+.
