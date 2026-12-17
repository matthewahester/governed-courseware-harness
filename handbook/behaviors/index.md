# Behavior index — curriculum-agent-v3 Handbook v0.1

> Non-authoritative (`../README.md`). Each behavior below is a **runnable** part of the harness today,
> described as current behavior and localized to its governing records, principal source symbols, state
> effects, checks, fixtures, and validation paths. The machine-readable form of every entry is in
> `../reference/handbook.entries.yml`; the symbols are resolved to file:line in
> `../reference/generated/locators.generated.yml`.

Each page identifies, for its behavior: **governing records · entry points · principal symbols · reads ·
writes · state effects · checks · fixtures · alternate (fail-closed) paths · known limitations.**

| id | Behavior | What it does now |
|---|---|---|
| `BEH-bounded-resolution` | [Bounded resolution](bounded-resolution.md) | One requested operation → a version-pinned selected control set + resolved run plan, failing loud. The runbook-driven runtimes resolve through it. |
| `BEH-course-review` | [Course Review](course-review.md) | Read-only inspection of one course's pages against its own course-family profile. No write path. |
| `BEH-curriculum-sweep` | [Curriculum Sweep](curriculum-sweep.md) | Read-only portfolio pass (Course Shell and Profile Health), iterating the authoritative registry. Writes nothing, ever. |
| `BEH-accessibility-readiness` | [Accessibility Readiness](accessibility-readiness.md) | Read-only, source-level accessibility evidence for public Markdown/Quarto pages against a selected WCAG target. Lane-less; no write path; caps at `ready_for_human_review` and reaches no conformance verdict. |
| `BEH-instructor-guide-prepare` | [Instructor Guide Prepare](instructor-guide-prepare.md) | Assembles one compact private instructor guide (a section-neutral weekly packet by default, or the retained one-meeting guide) and renders a private review PDF. Owner-scoped (`authoring` / `produce_private` / private); writes only its own run directory; no change batch, no apply. |
| `BEH-prepare-apply` | [Prepare / Apply](prepare-apply.md) | Preview-bound change-set authorization and the live artifact-root write path (atomic, exact-byte reversible). |
| `BEH-closure` | [Repair closure](closure.md) | Turns an applied repair into a finding closed on evidence: handoff → trusted dispatch → receipt → append-only episode → reconciled closure. |
| `BEH-reinspection` | [Superseded-plan reinspection](reinspection.md) | Carries a historically valid, read-only inspection forward under current controls by inspecting again. |
| `BEH-canonical-validation` | [Canonical validation](canonical-validation.md) | The canonical suite (live + cold) and its governance-obligation model; the frozen proof ceiling; the unresolved proof-gate drift. |

**Not here, by design:** Intake / Authoring / Assessment-Production / verification / delivery / Release-Review
runbooks are active, resolver-selectable, operator-guided procedures and receive a **status reference only** in
`../operator-start.md`. The handbook describes no autonomous executor that does not exist.
