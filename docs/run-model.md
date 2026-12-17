# Run Model — curriculum-agent-v3

> A **run** is the unit of work: a bounded, authorized operation that extends or improves a governed
> course object and reports what changed. This file defines the run attributes, the two owner lanes, and
> how a Polish operation is described.

## 1. A run is bounded, not freeform

A run is **not** an open-ended chat and **not** a "make me a course" request. It is a bounded operation
with a stated scope, governed by the selected control set. A **resumed** run's first act is to read the
course's durable `_state/` — for Polish, the persistent `polish_workspace` — not to ask what is going on.

## 2. Every run declares five orthogonal attributes

```yaml
purpose:        diagnose | author | assess | polish | review
lane:           authoring | assessment_production          # the two artifact-owner domains
review_cadence: continuous | checkpointed | batch
authorization:  diagnose | draft | produce_private | promote_public | release
target_surface: private | public | lms
```

- **purpose** is *why*; **lane** is *who writes*; **review_cadence** is *when it stops for review*;
  **authorization** is *what it may create* (never self-escalated); **target_surface** is *where output
  may land*.
- The `lane:` enum is **exactly** `authoring | assessment_production`. **There is no `refinement` lane.**
  A `diagnose`, `review`, or read-only **Polish inspection** run may have **no lane** (it writes findings
  and state, not course artifacts).
- The `purpose:` enum includes **`polish`** (the active improvement purpose) and **no `refine`**.
- The `release` authorization lets a run only **prepare and stage** a release for human sign-off; the
  actual release / seal / deploy / LMS-publish flip stays **human-reserved**.

## 3. The two owner lanes

- **`authoring`** — owns the **course package**: intake, charter, derived model + production strategy,
  source governance, site shell, weeks / notes / labs-as-material / resources, visual planning, and public
  assessment **outlines** (structure-only). Most of what it owns is **public / student-facing**, and some of
  it is deliberately **not** — private authoring support such as an instructor guide or a planning note.
  Authoring therefore writes to **`public` or `private`**, and which one is a property of the ARTIFACT, not
  of the lane. It does **not** create graded items, keys, or rubrics, and an Authoring batch may never write
  a private *assessment* path (§3a).
- **`assessment_production`** — owns the **private** graded machinery: items, verification, keys,
  rubrics, secure variants, student-final candidates, and **delivery preparation** — off the public
  render allow-list. It **holds** every unverified numeric/model answer; verification/keying and delivery
  preparation are **separately authorized**; release and LMS publication remain human-reserved.

## 3a. Owner and surface are orthogonal; what separates the lanes on a shared surface

Both lanes may write `private`. That is not a collapse of the two-owner architecture, it is the removal of a
collapse: an implementation once bound each lane to a single surface, which made *not student-facing* imply
*assessment-owned*. Ownership answers **who is responsible**; surface answers **who may see it**. The
boundary is untouched — nothing private reaches a public surface, and `lms` is permitted to **no** lane
because release and LMS publication are human-reserved.

Since the surface no longer separates the owners by itself, three guards do, and they were always the real
ones:

1. **Path.** An `authoring` batch may not write a private **assessment** path. Authoring-private is for
   authoring support (an instructor guide, a planning note); it is not a second home for items, keys,
   rubrics, secure variants, or bank material.
2. **Grant.** The **named private-content grant** stays keyed to the **AP lane**, not to the private
   surface. An Authoring-private write needs none, because authoring support is not assessment content —
   and the path guard is what makes that statement true rather than merely intended.
3. **Authorization floor.** Each surface keeps its own floor (`private` → `produce_private`,
   `public` → `promote_public`, `lms` → `release`). Writing private under Authoring is therefore a *lower*
   authorization than promoting public, never a higher one; permitting it escalates nothing.

**One line:** a lane declares a **set** of permitted surfaces, an artifact's surface is a property of the
artifact, and the owners are kept apart by path, grant, and authorization rather than by an accident of the
surface map.

## 4. Single-writer rule; reviewers read-only unless authorized

- **One writer at a time per course workspace.** Writing is serialized; reading is parallel; handoff is
  explicit.
- A **reviewer** is read-only **unless a human explicitly authorizes it to write.** An **authorized
  Polish repair is exactly that authorized reviewer-write** — the Polish operation *is* the single
  writer for its bounded batch, operating under the owner lane and authorization.

## 5. A Polish operation

**Every Polish operation uses `purpose: polish`.** It is a bounded run described by the five attributes
plus references into the Polish records — it introduces **no new primary object**:

| Operation | purpose | lane | authorization | target_surface | writer? |
|---|---|---|---|---|---|
| read-only Polish **inspection** | `polish` | *(none)* | `diagnose` | private (findings in `_state/`) | no |
| **public-material repair** | `polish` | `authoring` | `draft` → `promote_public` | `public` (drafted private; promotion human-reserved) | Authoring |
| **private authoring-support repair** | `polish` | `authoring` | `produce_private` | `private` | Authoring |
| **private-assessment repair** | `polish` | `assessment_production` | `produce_private` (+ a **named** private-content grant) | `private` | AP |

Polish is interactive and **writing-capable**, but every write is **owner-scoped, previewed,
preimage-hash-gated, and rechecked** ([`polish-model.md`](polish-model.md)). It is **not** advisory-only
and **not** merely a route-back queue.

## 6. Stop-and-report conditions

A run stops and reports rather than guessing when: the working folder is ambiguous; production or a
private-content edit is requested without the specific named authority; a change would exceed the
bounded owner-scoped batch or reach foundational greenfield scope (hand off to Author/AP groundwork);
a boundary requirement cannot be met; a step would be irreversible outside the bounded-rollback model; or
any human-reserved decision is required.

**One line:** a run is a bounded, single-writer operation described by five orthogonal attributes, with
exactly two owner lanes (`authoring`, `assessment_production`) and a `polish` purpose whose inspection is
lane-less and whose repair is an owner-scoped, authorized write.
