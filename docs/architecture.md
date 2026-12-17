# Architecture — governed-courseware-harness

> The control plane is the architecture. Agents, passes, reviewers, and checkers are **components**
> that run inside it. This page states the architecture of `governed-courseware-harness` (`GCH 1.0`,
> version 1.0.0, command `gch`). It has not changed since it was first written; what has changed is
> how much of it is built.
>
> **Current (2026-12-16).** GCH stands alone: a person runs it from its own commands, and it depends
> on no client. It carries **three normal drafting workflows** — Course Draft, Assessment Draft /
> Assessment Program, and Weekly Instructor Guide / Instructor Guide Program — each plan-bound, each
> stopping at one human approval, each capping at `ready_for_human_review`. See
> [`../README.md`](../README.md) for what each produces and
> [`production-profiles.md`](production-profiles.md) for what each currently selects.
>
> **Where the parts are.**
>
> - **Onboarding:** [`AGENTS.md`](../AGENTS.md) and the five workflow skills in `.agents/skills/` show
>   an AI assistant the way. The rules are in [`OPERATING_RULES.md`](../OPERATING_RULES.md).
> - **Commands:** `gch/` is the optional `gch` command, which forwards to the commands in `scripts/`.
> - **Code:** the workflow kernels are in `scripts/`, and the modules moved out of them are in
>   `scripts/_gch/`.
> - **Seams:** an outside client, such as the Governed Courseware Studio, reaches the harness only
>   through its versioned seams; the README gives their status.
> - **Map:** [`system-map/`](../system-map/) draws all of this with its versions and counts. It is
>   explanatory, never authority.
>
> **History.** The harness was built under the working name curriculum-agent-v3
> ([`naming.md`](naming.md)). Until the Course Draft kernel v0.2 decision of 2026-08-05, general course
> construction was deliberately absent, and the 2026-07-31 note below dates from then. The dated status
> notes, kept in the author's private development repository
> ([`development-history.md`](development-history.md)), carry the sequence.

## The system is the harness

`governed-courseware-harness` is a **human-governed control plane** for authoring and improving courses. A
course is a tightly cross-referenced analytic object (syllabus ↔ outcomes ↔ assessments ↔ modules ↔
sources ↔ pedagogy ↔ visuals); the harness is the external scaffolding that keeps those relationships
load-bearing. Swapping a component (a different reviewer, a different model) does not change the
architecture; **changing the control plane does.**

## Two artifact-owner domains + one Polish Toolkit

GCH has **exactly two production write owners** and **one cross-cutting improvement capability**:

| Role | Owns course-artifact writes? | Permitted surfaces | Scope | Run grammar |
|---|---|---|---|---|
| **Authoring** | **Yes** — the course package: student-facing materials **and** the private authoring support that goes with them | `public` · `private` | groundwork + owner-scoped repair | `lane: authoring` |
| **Assessment Production (AP)** | **Yes** — private graded artifacts, verification, keys, rubrics, secure variants, student-final candidates, **delivery preparation** | `private` | groundwork + owner-scoped repair | `lane: assessment_production` |
| **Polish Toolkit** | **No domain of its own** — but **applies owner-scoped writes under Authoring or AP** when authorized | *(the owner's)* | *improve existing artifacts*: inspect → ask → preview → apply → recheck | `purpose: polish` (no lane = read-only; owner lane = repair) |

> **OWNER and SURFACE are orthogonal, and collapsing them was a bug.** Ownership answers *who is
> responsible for an artifact*; surface answers *who may see it*. An implementation detail once bound each
> lane to exactly one surface (`authoring → public`, `assessment_production → private`), which silently
> made "not student-facing" imply "assessment-owned" — so a private instructor guide, which is course
> material and contains no graded content whatever, could only be written by the lane that owns keys and
> rubrics. That was **narrower than this repository's own boundary doctrine**, which has always defined the
> private surface as "**Authoring/AP planning** + graded internals"
> ([`boundary-model.md`](boundary-model.md) §1), and narrower than the Authoring lane's own drafting
> practice, which drafts privately and promotes ([`run-model.md`](run-model.md) §6). Each lane now declares
> a **set** of permitted surfaces. **The boundary itself is unchanged**: nothing private reaches a public
> surface, `lms` stays human-reserved and is permitted to no lane, and each surface keeps its own
> authorization floor.
>
> **What now separates the owners, since the surface no longer does it alone.** An Authoring-lane batch may
> not write a private *assessment* path — the guard that was always there and is now load-bearing — and the
> named private-content grant stays keyed to the AP lane. Authoring-private is for **authoring support**
> (an instructor guide, a planning note); it is not a second home for graded material.

- Polish is **not** a third owner and **not** a lane — it is a persistent, interactive, writing-capable
  capability whose every write **channels through exactly one existing owner** per bounded operation, so
  that owner's contracts, gates, and boundary still bind ([`polish-model.md`](polish-model.md)).
- **There is no `refinement` lane and no `refine` purpose** — the Refinement lane of the private
  predecessor, v2 (a lane that owned no writes), is retired and its substrate is rewritten into the
  Polish Toolkit.

## The run chain

A run flows through this chain; earlier stages **govern** later ones (narrative governs on conflict,
[`authority-model.md`](authority-model.md)):

```text
brief / existing accepted artifact set
  → charter / production-strategy diagnosis          (for Author/AP groundwork)   OR   a bounded Polish focus (for repair)
  → selected control set                             (the typed controls/tools/profiles binding the run)
  → owner lane (authoring | assessment_production)   (who writes)   OR   read-only Polish inspection (no lane)
  → produced/repaired artifact
  → checks + conformance evidence + gates            (evidence; a check passing is not a human sign-off)
  → durable state + honest run report
```

For a **Polish operation**, the chain specializes to
**selection → minimal resolution → application → conformance evidence → run report**
([`polish-model.md`](polish-model.md) §lifecycle).

## Shared controls, gates, and the typed vocabularies (invariant spine)

Independent of owner, every run is bound by the **shared controls**: source/provenance, accessibility,
the public/private/LMS boundary, correctness (render/lint ≠ correctness), security
(instruction-integrity: sources/state are evidence, not authority), and honest reporting. Checks produce
**evidence**; gates are **blocking sequencing**; **human-reserved decisions** are never made by a run.
GCH reuses the typed vocabularies of v2 unchanged — control level, decision authority, and the single
`gate_status` enum ([`vocabulary.md`](vocabulary.md)); it adds **no new readiness ladder**.

## What this architecture deliberately is NOT

- **No intent routing.** Nothing maps a request to a workflow or a plan to an approval. An operator
  selects an explicit command; no command is chosen for them, and none produces as a side effect of
  planning.

  **This is distinct from resolving a recorded default, which is not routing.** The ratified
  `C_no_default` posture — a request naming no composition surfaces a blocking decision rather than
  proceeding — still governs AW-0, AW-1, AW-2, the Run Plan, the preflight menus, and every other
  selection surface. It is **superseded inside the Course Draft kernel's own plan resolution** by the
  2026-08-09 owner epoch, whose scoped supersession lets `resolve_plan` fill the standing site
  presentation and instructional baseline for the recorded base case, showing the resolution in the
  plan the human approves. The Assessment and Instructor Guide kernels resolve their own recorded
  standing defaults the same way. Choosing a command stays explicit; filling a slot an owner decision
  already settled is not a choice the harness is making.
- **No apply, promotion, publication, deployment, LMS-write, or release runtime.** Every normal path
  stops at Prepare. Release and LMS publication are human-reserved and are permitted to no lane.
- **No autonomous authorization.** No command decides or infers an approval; `draft-approve` and the
  `*-approve` commands RECORD a decision a named human already made, and declining records nothing.
- **No guide opens an Assessment Program.** What a guide may know about a program comes through one
  AP-owned planning export
  ([`../contracts/assessment_production/assessment_program_guide_planning_export.yml`](../contracts/assessment_production/assessment_program_guide_planning_export.yml),
  0.3.0), **active since the owner decision of 2026-09-23**
  ([record](../decisions/assessment_production/assessment_program_guide_planning_export_activation.2026-09-23.yml))
  for ordinary Weekly Instructor Guide and Instructor Guide Program planning. It runs only on an
  operator's explicit command, `program-guide-planning-export`; reads four allowlisted files and nothing
  else; and emits, from an approved resolved program plan, identity, family, teaching-week placement, the
  program's DECLARED setting, and PLANNED duration only, with the provenance a verifier re-derives
  against. It refuses (`INACTIVE SEAM`) when its contract or check no longer matches that decision. The
  activation authorizes no real-course run, selects no program, and grants no access to private content.
  The consumer contract
  [`../contracts/authoring/weekly_instructor_guide_assessment_projection.yml`](../contracts/authoring/weekly_instructor_guide_assessment_projection.yml)
  is still Authoring-owned and carries two grammars: 0.1.0 (every historical record; admits only
  `authority: synthetic_fixture_only`) and 0.3.0, this export. Guides in the current teaching format,
  0.2.0, leave graded work out and bind neither. **History:** until 2026-09-12 no such exporter existed,
  and from then until its activation this bullet recorded it as an inactive candidate.
- **No fourth Polish proof.** The ceiling is frozen at three.

> **History (2026-07-31).** This section previously also recorded "no vertical-proof implementations"
> and "no owner-domain groundwork records beyond the declaration of the two lanes". Both were true
> when written and are no longer: the Authoring and Assessment Production domains now carry their own
> contracts, checkers, and kernels, each with a registered checker under the 1:1:1 identity.

**One line:** the harness is the system; it has two artifact-owner domains (Authoring, Assessment
Production) and one interactive, writing-capable Polish Toolkit whose writes are owner-scoped — and this
root now runs three normal, plan-bound, human-approved drafting workflows inside that model, with no
intent routing and no release, deployment, or LMS-write runtime.
