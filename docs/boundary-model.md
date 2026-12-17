# Boundary Model — Public / Private / LMS — curriculum-agent-v3

> The **one coherent** three-surface boundary model all later Authoring, Assessment Production, Polish,
> Delivery, and Release operations resolve. Migrated (port_with_rewrite) from frozen v2
> `controls/boundary/public_private_lms_boundary.yml` + `docs/authority-model.md`. The invariant control is
> [`control:boundary_public_private_lms`](../controls/boundary/public_private_lms_boundary.yml) (part of the
> floor, `control-floor.md`); the **shared decision core** is
> [`scripts/_boundary_terms.py`](../scripts/_boundary_terms.py) (lexicons + `surface_decision`), read by BOTH
> [`check:public_boundary_scan`](../checks/authoring/public_boundary_scan.yml) (the public-artifact leak scan)
> and [`check:boundary_model`](../checks/shared/boundary_model.yml) (the decision model). **One core, no
> parallel scanners.** This adds no new authority and no new status ladder.

## 1. Three distinct surfaces

```text
public   — the rendered course site; descriptive; the widest audience
private  — Authoring/AP planning + graded internals; off the public render allow-list
lms      — the authoritative graded system: submissions, gradebook, due dates, secure delivery
```

The surfaces are **distinct**. `public` never carries private/LMS content; the `lms` is authoritative for the
graded specifics a public page only *describes by shape*.

## 2. Protected content

Private/LMS material the boundary protects (`PROTECTED_CONTENT` taxonomy in the shared core), grouped:

| Category | Examples |
|---|---|
| answer keys | answer keys, grading keys, worked solutions |
| rubrics | rubric detail, scoring detail |
| secure items | secure exam variants, bank items |
| point values | points, point values, points-per-item |
| due dates | due dates |
| submission mechanics | submission contracts / mechanics |
| student records | rosters, gradebooks, grades, student data |
| private assessment internals | item stems, options, distractors |

None of these ever reaches a public surface or a public render allow-list. The taxonomy is the **same terms**
the leak lexicons (`PRIVATE_FIELDS` / `PRIVATE_PATHS` / `CONTENT_LEAKS`) enforce — a grouping, not a parallel list.

## 3. The decision model (default-deny)

`surface_decision(target_surface, authorization, content_class, private_read_grant, accessibility_need,
ambiguous)` → `allow | deny | human_reserved`, applied in order:

1. an unknown surface/authorization → **deny** (fail closed);
2. an **ambiguous** boundary call → **human_reserved** (never auto-allowed, never auto-denied);
3. private/LMS `content_class` → a **public** surface → **deny**; an accessibility need **never** overrides this;
4. touching private/LMS content requires an explicit **private-content READ grant** → **deny** otherwise
   (**read is distinct from write**: a general write authorization such as `produce_private` never implies
   private read);
5. **default-deny** unless the authorization is affirmatively compatible with the target surface
   (`private ≥ produce_private`, `public ≥ promote_public`, `lms = release`);
6. LMS publication is a human-reserved release act → **human_reserved**.

## 4. Load-bearing rules

- **Default posture is deny.** Allow requires an affirmatively compatible target surface + authorization.
- **Private/LMS never reaches public** output or a public render allow-list.
- **Accessibility is never a boundary override** — an accessible alternative that would leak private content
  is still a leak.
- **Read ≠ write.** Private-content read permission is a distinct, explicit grant; it is never inferred from
  write authorization.
- **Ambiguous calls are human-reserved**, and the release/LMS-publication decision is human-reserved.

## 5. Evidence, never certification

A `deny` is a **stop-and-flag** boundary evidence outcome; a `human_reserved` is **not** an automated allow.
The leak scan and the decision model prepare a human boundary call; neither certifies one, and neither
inspects any real private assessment, LMS, or student material. The genuinely ambiguous boundary call stays
human-reserved (`human_reserved_not_lowerable`).
