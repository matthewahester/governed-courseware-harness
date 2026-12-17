# Authoring observed-evidence model

> **Status:** the shared artifact-observation layer and its two consuming checks, added 2026-07-29 under the
> Authoring artifact-observation restoration. It is **evidence machinery, not authority**: nothing described
> here grants an authorization, certifies pedagogy, mathematics, accessibility, source rights, or release
> readiness, or lowers a human-reserved decision ([`OPERATING_RULES.md`](../OPERATING_RULES.md) §§8–9).

## 1. The problem this closes

Every page-level property v3 had migrated was read off a **record the runtime wrote from its own inputs**.
`page_visual_ids` was the request's own visual id copied into both sides of a reconciliation;
`page_source_only` was the literal `[]` while a runbook still named it a stop condition; `public_claim_lines`
was author-supplied. Those checks could not observe the failure they were named for, and they read **green**.
[`migration/v2-v3-enforcement-comparison.2026-07-29.yml`](../migration/v2-v3-enforcement-comparison.2026-07-29.yml)
classified the worst of them `TAUTOLOGICAL` and called that the most dangerous class for exactly this reason.

A second, quieter problem sat behind it. The properties that made the live courses good — a complete teaching
spine, substantial extent, a worked example with a visual move, interpretation beside every figure — were
real, reproduced across 120 produced weekly pages, and **written down nowhere a checker could read**. Some
lived as constants inside a v2 checker, some in a page-standard record a build could simply never assert, and
some only in the author's habits. A build that declared nothing drifted with nothing to notice.

## 2. The pipeline

```
artifact bytes
    -> STRUCTURAL observation        scripts/polish_page_anatomy.py        (reused, not duplicated)
    -> INSTRUCTIONAL observation     scripts/_artifact_observation.py      contract:page_instructional_observation
    -> profile-bound ROLE projection scripts/_artifact_observation.py + polish_profile_eval.bind_roles
    -> resolved EXPECTATIONS         scripts/_observed_expectations.py     (control-profile composition)
    -> declared-vs-observed checks   check:page_observed_anatomy
                                     check:page_observed_visual_evidence
```

**One observer, two owner domains.** The structural layer is not reimplemented. `polish_page_anatomy` already
owns fence-aware Quarto/Markdown extraction, the one deterministic label normalisation, the private-path
refusal, and the artifact-root containment rule; the instructional layer calls it and embeds its record
whole. Authoring and Polish therefore share one parser, one normalisation, and one boundary, and there is no
second parser to drift.

**Role binding is reused too.** `polish_profile_eval.bind_roles` and `resolve_variant` do the label/anchor
matching under the same three governed match modes, with the same refusal to silently assign an ambiguous
heading. The projection only carries the instructional measures across the join.

## 3. What is observed

| Group | Evidence |
| --- | --- |
| provenance | path, newline-normalised `source_digest`, character/line counts, front-matter field **inventory** (names and shapes, never values), and an explicit `derived_from: artifact_bytes_only` |
| extent | body and prose words (code fences, table rows, div markers excluded), heading counts, list items, table rows, code blocks |
| sections | per-heading spans with two extent measures — `words_including_subsections` and `own_words`, which answer different questions and are never conflated |
| visuals | every visual construct with its kind, span, identity, target, caption/alt presence; de-duplicated counts; rendered-output status; `source_without_output` rows; interpretation-carrier rows |
| executable | per-chunk language, chunk options, execution posture, whether it draws anything; detected claim lines with category and carrier |

### Three properties worth naming

**Identity cannot be borrowed.** A visual with no anchor or chunk label gets a *positional* identity and is
marked `identified: false`. A synthesised id can never satisfy a declared visual id — an unlabelled figure is
not evidence for a planned one.

**Nested constructs are one visual.** An image inside a `#fig-` div *is* that figure. The image is excluded
from counting, and the div **inherits** the image's rendered-output evidence. Without that inheritance the
counted visual would report `not_evaluated` while the construct that actually resolves sat one line below it,
excluded — understating real evidence, which is as dishonest as overstating it.

**`not_evaluated` is load-bearing.** The observer's vocabulary is `observed` / `absent` / `not_evaluated`, and
`not_evaluated` is deliberately **not** on the `gate_status` ladder. A consuming check must translate it into
`not_started` or `not_applicable` **with a reason**. Forcing that translation is what stops an unobservable
property from drifting into a pass.

## 3a. Two layers of setting, and why the second one exists

*(added 2026-07-30, during the live-course profile calibration)*

Not every setting is a course-style choice. Four of them — the numeric tolerance a claim is matched within,
the shortest anchor a record may cite, how many distinct lines one anchor may blanket, and what happens to a
stale digest — decide **whether a piece of evidence counts**, not what a course looks like. A course that
could set them could decide its own evidence bar.

They now live in an **invariant evidence-policy layer**: a settings group carrying `invariant_layer: true` on
[`control_profiles/base_invariant.yml`](../control_profiles/base_invariant.yml), which **no descendant profile
may name at all**.

The `structural` posture was not sufficient to hold them, and the reason was a live hole rather than a
theoretical one. The resolver's no-weakening guard recognises weakening as *a flag turned off, or a number
lowered*. That is correct for a **floor** and exactly backwards for a **ceiling**: raising
`blanket_anchor_distinct_line_limit` from 3 to 50, or `numeric_tolerance_relative_max` from 0.25 to 0.9,
guts both guards while reading to the direction test as a tightening. Rather than teach the resolver which
numbers are floors and which are ceilings — a per-key table that rots the moment a key is added — a locked
group may not be re-declared **in either direction**, by any child, for any reason.

| Layer | Groups | Who may change it |
| --- | --- | --- |
| **page construction** | anatomy, extent, examples, practice, outcomes, visual frequency, interpretation | any child, subject to the structural no-relax rule |
| **invariant evidence policy** (locked) | `claim_evidence_integrity`, `evidence_observation_policy` | only by editing the base profile |

## 3b. Evidence-policy vocabulary: what the observer actually proves

Seven distinct things were once carried by the phrase "rendered output", and the shorter phrase overstated
the longer one. The setting `rendered_output_required_for_declared_visual` **did not require rendering and
could not have checked it** — nothing in v3 opens a Quarto HTML or PDF, and nothing executes an observed
chunk. What it required was that a **local asset target named in the source resolve to a file inside the
artifact root**. It was also doing double duty: `declared_visual_observed`, a completely different property
about a *plan's* promise appearing in the artifact, cited it as its expectation source.

| Term (`evidence_observation_policy`) | What is true here |
| --- | --- |
| `source_declaration_observed` | **yes** — the artifact's own bytes declare the construct |
| `local_output_asset_probe` | **yes** — existence only, inside the artifact root only |
| `render_time_output_disposition` | **not_evaluated** — a `#! label: fig-*` chunk's output exists only after Quarto runs, and is never reported `absent` |
| `final_rendering_inspected` | **false** — nothing opens a rendered HTML or PDF |
| `code_execution_performed` | **false** — nothing executes an observed chunk |
| `interpretation_evidence_observed` | **structural adjacency only** — carrier presence, kind, distance, length |
| `interpretation_quality` | **human-reserved** — never observed, never scored |

The two renames that followed:

- `visual_evidence.rendered_output_required_for_declared_visual` → **`local_output_asset_must_resolve`**
- a new **`declared_visual_must_be_observed_in_artifact`**, so the declared-versus-observed reconciliation
  cites a setting about itself rather than one about asset files

`final_rendering_inspected: false` and `code_execution_performed: false` are declared as *values* rather than
left implicit, so a future capability change has to edit the layer and say so. A capability that quietly
starts being true is how a limitation becomes a false claim.

**The corpus corroborates the rename.** bayesian-statistics builds all 27 of its figures as `fig-` labelled
executable chunks that name no local target. Every one resolves `not_evaluated` and **none** is `absent` —
correctly. Under the old name a reader could reasonably have concluded the harness had confirmed those
figures render. It has not, and cannot.

## 3c. An unratified anatomy profile may not block

Both `control_profile:authoring_weekly_course_page` and the weekly-note anatomy profile stated that a
`proposed` profile's role expectations "evaluate at advisory posture". **Nothing implemented it.** Preflighting
the published, taught, human-reviewed intro-stats Week 5 against the default returned four *blocking* findings,
including *"0 worked examples, below the minimum of 1"* on a page whose fifth section is headed
"A worked example: meat consumption and life expectancy" — a label the unratified profile's vocabulary does
not contain.

[`check_page_observed_anatomy.py`](../scripts/check_page_observed_anatomy.py) now demotes every
profile-role-derived property (`page_anatomy`, `worked_examples`, `practice`, `learning_outcomes`,
`cross_week_consistency`) to `warning` when the selected anatomy profile is not `lifecycle: active`, records
`posture_downgraded_because_profile_unratified: true` on the row, and appends the reason. **The finding text
is preserved exactly** — the evidence a reviewer sees is identical; only its authority to stop a run changes.
Ratifying the profile is a human act recorded outside it, and it is what turns those findings blocking.

## 4. Where the customization lives

Course-construction choices are **control-profile settings**, resolved by
[`scripts/_observed_expectations.py`](../scripts/_observed_expectations.py), which records for every value
*which profile supplied it*. A setting nobody resolves would be no more visible than the checker constant it
replaced, so the resolver is part of the guarantee rather than a convenience.

```
control_profile:base_invariant                     LOCKED evidence-policy layer; NO page construction
  └─ control_profile:authoring_weekly_course_page   the assembled weekly note
       ├─ control_profile:..._stats_visual_intensive   statistics visual-argument family
       ├─ control_profile:..._derivation_note          the reading-guide family
       ├─ control_profile:..._instructor_supported_lesson  the instructor-supported lesson
       └─ control_profile:..._v3_generated_draft       the bounded runtime's own drafts
```

**A composition that cannot govern a weekly artifact says so.** `control_profile:base_invariant` resolves
cleanly, pins every invariant control, and supplies a complete evidence-integrity floor — and **no
page-construction expectation whatsoever**. An artifact-producing weekly operation resolving only that floor
used to write a page, observe it, and report every observed property `not_started` with an honest reason:
truthful, and indistinguishable at a glance from a run that found nothing to say.
`_observed_expectations.page_construction_capability()` now reports that explicitly and returns a **blocking,
human-reserved SELECTION decision** naming what is missing and listing the compositions that *do* supply a
construction profile. It installs no default: which construction a course is held to is a pedagogical
selection, and assuming one would be the self-escalation `OPERATING_RULES.md` §5 forbids.

**Posture is per group, and one posture per group is why the groups are split the way they are.** An earlier
draft put "a declared visual must be observed" (structural) and "a page should carry 4–8 visuals" (advisory)
in one `visual_posture` group; the family child then had to declare the whole group advisory to set its
counts, which would have silently relaxed the structural property with it. The resolver **refused it**, and
the groups were split instead:

| Group | Posture | What it governs |
| --- | --- | --- |
| `page_anatomy` | structural | which anatomy profile the page is measured against |
| `instructional_extent` | advisory | observed prose extent |
| `worked_examples` / `worked_example_cadence` | structural / advisory | presence / how many |
| `practice` / `practice_volume` | structural / advisory | presence and ungraded marking / item counts |
| `learning_outcomes` / `learning_outcomes_volume` | structural / advisory | on-page presence and declared-vs-observed / counts |
| `visual_evidence` / `visual_frequency` | structural / advisory | a declared visual is observed and output exists / how many |
| `interpretation` | advisory | an explanatory carrier beside each visual |
| `executable_evidence` | structural | a detected numeric promise has a non-stale evidence record |
| `cross_week_consistency` | advisory, corpus-only | role-sequence agreement across a course |

A child may add or tighten. Relaxing an **advisory** value changes what is reported; relaxing a
**structural** posture is refused outright.

## 5. Numbers came from the artifacts, not from v2

Where v2's declared threshold and the produced pages disagreed, the **artifacts won**.

- v2 declared `chunk_test_minimum_words: 900`, warn-only, and never revisited it. Observed prose extent
  across the corpus is **1554–5259**. The 900 is recorded as an
  `obsolete_implementation_detail` and **not carried**; the base default is 2400, seeded from practice.
- v2's per-page-profile **visual floors** (standard_note 4, derivation_heavy 3, …) *are* corroborated by the
  artifacts and **are** carried forward — as authoring targets, never gates, exactly as v2 classified them.
- v2's `INTERPRETATION_CUES` keyword list is **not** ported. An automated prose-quality verdict is out of
  bounds under `control:multiple_representations_visual_reasoning`. What is observed instead is structural
  adjacency: the presence, kind, distance, and length of an explanatory carrier — never its merit.

The full property-by-property reconstruction, with each property classified `invariant` /
`established_default` / `profile_selectable` / `course_family_specific` / `artifact_specific` /
`obsolete_implementation_detail`, is
[`migration/v2-course-quality-model.2026-07-29.yml`](../migration/v2-course-quality-model.2026-07-29.yml).

## 6. What the checks report

Both checks emit **per-property dispositions** on the canonical `gate_status` ladder, each with a
`status_reason` and an `evidence_ref`. `scripts/_check_accounting.py` validates the block and refuses an
entry whose aggregate status is better than its worst property, so a blocked property cannot hide under a
passing check.

`warning` was added to `RUNTIME_ASSIGNABLE` in this tranche, with its reason recorded in that module: an
advisory expectation the artifact misses is neither "found nothing" nor "found something blocking", and
forcing it into either would have been a false record.

## 7. What it cannot see

It reads authored **source**. It does not render, does not execute an observed chunk, and does not inspect
rendered HTML or PDF. It can therefore observe that a referenced **local asset exists** — a strictly stronger
observation than the frozen v2 reconciler had, which was source-text only by its own declaration — and it can
never certify that a figure renders correctly, is correct, is accessible, or is licensed.

Residuals recorded rather than hidden:

- v2's `claim_not_on_page` and its blanket-anchor refusal are **not** restored; they become meaningful only
  now that claim lines are derived, and are sequenced next.
- No runbook yet declares the two new checks, so no Authoring run reconciles them through the
  declared-versus-discharged ledger. `check:week_visual_links` **is** now discharged from observed evidence.
- Cross-week consistency is observable only over a corpus; a single-page run reports it `not_applicable`
  with that reason.

## 7a. Calibration against the live courses (2026-07-30)

The 2026-07-29 corpus was the author's private `*-build-*` course folders — eight **harness builds**, 120 pages, one 12-beat
spine. The **live** courses are the ten published Git-backed repositories (listed then in `registries/course_portfolio.v3.yml`, which now holds a synthetic portfolio), and reading them
separates the portfolio in the repositories' own words: eight say *"assembled course material"*, two say
they are *"taught by Matt Hester"* at the author's institution. Those pages do not carry the assembled spine.

Three published constructions, measured by role coverage rather than by findings:

| Construction | Courses | Described by |
| --- | --- | --- |
| assembled weekly note | applied-statistics, modern-sas, statistical-design, statistical-modeling, statistical-inference, (intro-probability) | `..._weekly_course_note` |
| reading-guide unit note | nonparametrics, integral-transforms (build only) | `..._integral_transforms_public_notes` |
| instructor-supported weekly lesson | intro-stats, (math-software) | `..._instructor_supported_weekly_lesson` (new) |

Two defects surfaced only by putting proposed profiles in front of pages they did not author:

- the `proposed`-means-advisory rule was **stated in two records and implemented nowhere** (§3c);
- the reading-guide-family anatomy profile declared **ten roles and zero `instructional_function` values**, so
  worked examples, practice, and learning outcomes evaluated against nothing for that whole family while the
  composition looked complete. After the mapping, integral-transforms Week 6 preflights with 8 properties
  passing and **zero findings**.

Four artifacts are reported as described by **no** profile — bayesian-statistics (a hybrid), math-software
(16 pages that do not agree with each other), the lab/workshop family, and the undeclared closing-review page
— rather than filed under the closest bad fit. Full record:
[`migration/live-course-profile-calibration.2026-07-30.yml`](../migration/live-course-profile-calibration.2026-07-30.yml).
Staged decisions: [`decisions/authoring/weekly_course_profile_ratification.yml`](../decisions/authoring/weekly_course_profile_ratification.yml).

## 8. Evidence

- [`scripts/authoring_preflight.py`](../scripts/authoring_preflight.py) — the **read-only governed preflight**:
  resolves a candidate composition, observes a real course page independently, reports property-level findings
  with provenance, separates what was inherited from what the selected profile customized, compares every
  composition on disk by anatomy fit, and lists the decisions only a human may make. It writes nothing, renders
  nothing, executes nothing, and refuses an `--emit` path inside the course root.
- [`scripts/validate_v3_profile_calibration.py`](../scripts/validate_v3_profile_calibration.py) — 12 cases: the
  evidence-policy layer is locked in **both** directions, a non-evaluable composition blocks on a real page,
  named degradations of **real published pages** are detected on exactly their property set, ratification is
  what turns advisory findings blocking, family fit does not reward the loosest profile, and every published
  course tree is byte-identical afterwards.
- [`scripts/validate_v3_page_observation.py`](../scripts/validate_v3_page_observation.py) — 18 cases:
  observer purity and boundary refusals, the expectation composition, the strong-versus-damaged benchmark
  corpus, three independent proofs that a declaration cannot satisfy a check, a read-only comparison against
  real produced course weeks, and a v3-produced artifact.
- [`examples/page_observation_benchmarks/benchmark_cases.yml`](../examples/page_observation_benchmarks/benchmark_cases.yml)
  — one synthetic strong reference plus 13 damaged derivatives, each a **named mutation** so the diff is the
  record.

## 9. Ratified 2026-07-30

The owner answered all six staged decisions
([`decisions/authoring/weekly_course_profile_ratification.yml`](../decisions/authoring/weekly_course_profile_ratification.yml),
`status: passed_by_human`, validated by `check:authoring_profile_ratification`). Four profiles are now
`lifecycle: active`, so their `required` roles are **grounded** — a page selected onto one of them and missing
a required beat produces a blocking structural finding where it previously produced an advisory report.

Three answers changed the model rather than merely confirming it:

**The family was renamed `instructor_supported`.** "Taught" implied the other eight published courses are not
taught. What actually separates the family is that its pages are read alongside a class meeting an instructor
runs — which is why its exposition is topic-named and why its required practice is delivered by companions.

**Practice is required; companion delivery is permitted** (an option the owner authored, which was not on the
menu offered). `practice.permitted_delivery: [on_page_enumerated, companion_routed]` sits on the **parent**;
`delivery_mode` is a resolver **selector key**, so a family *selects* a blessed mode and may not declare one,
and a mode outside the permitted set is refused. `independent_practice_required` is untouched — a page with no
practice beat of any kind is still a finding. Under `companion_routed` the check records on the row that the
companion was **never opened** and reports item volume `not_counted`: the harness sees routing and stakes, not
practice.

**No default, but a recommendation.** The blocking selection decision now carries
`recommended_selection: control_profile:authoring_weekly_course_page` with an explicit
`recommendation_is_not_a_default` statement. Refusing to default is not a reason to refuse to advise; nothing
reads the recommendation to proceed.

### What ratification exposed

Re-preflighting after activation found one **false blocking finding**: intro-stats Week 12 reported
`worked_examples: 0 instances`. That page has a worked example — from Week 7 the family moves examples inside
day-named topic sections, which is why that role is declared advisory there. A heading observer cannot reach
an example embedded in prose, so "0 instances" was a statement about the instrument reported as a defect in
the course. An **advisory role that does not bind** is now reported `not_started` with its reason — never a
pass, never a block. A role the profile declares **required** still blocks.
