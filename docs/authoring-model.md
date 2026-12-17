# Authoring Model — Shell & Public Outline — curriculum-agent-v3

> The **public-course structural Authoring foundation**: the course site shell + navigation + public syllabus
> stub, and the **public assessment-outline seam**. Migrated (port_with_rewrite) from frozen v2
> `contracts/authoring/*`, `runbooks/authoring/*`, and the site/assessment layout template profiles. This is
> the **structural** slice only; the week/page/visual family is documented separately in
> [`authoring-week-visual-model.md`](authoring-week-visual-model.md). Both shell and public-outline runbooks
> are active, bounded draft-authoring operations. It reuses the invariant floor ([[control-floor]]), the bounded resolver, the reporting/trace spine, and the
> registry rather than duplicating them.

## 1. The shell is structure, not lessons

The [`contract:course_site_shell`](../contracts/authoring/course_site_shell.yml) is the PUBLIC Quarto
course-package shell — **structure, layout, and navigation only**, never lessons, assignments, labs, or
assessments. It carries the project config, house-style stylesheet, landing page, section directories, a
[`contract:course_navigation`](../contracts/authoring/course_navigation.yml) block (navbar + floating sidebar
+ per-page TOC), a **render allow-list that EXCLUDES every private sibling**, and a declared `site_role`. A
private path on the render allow-list is a **stop-and-flag leak**. The rendered `_site/` is generated output,
never source authority. The shell is a **public candidate** — drafted private, promoted only on a human
decision — and the scaffold a later week-authoring run fills.

## 2. The public syllabus is a summary and never seals itself

The [`contract:public_syllabus_stub`](../contracts/authoring/public_syllabus_stub.yml) is a **public-safe
summary** — course identity, high-level outcomes, a policy summary, a descriptive assessment overview, and an
"LMS is authoritative" note. It is **not production authorization** and **never claims to be sealed or
release-authorized** by itself; `sealed_public` and release are human-reserved. No LMS-only due dates,
submission mechanics, locked points, private rubrics, or secure assessment detail reach the public summary.

## 3. The public assessment outline: shape only, Authoring-owned

The [`contract:assessment_plan_public_outline`](../contracts/authoring/assessment_plan_public_outline.yml)
carries **shape, cadence, boundaries, purpose, and preparation path only** — every outcome mapped to a
category with cadence/weighting SHAPE, a public prep path, and the LMS-authoritative note. It carries **no
item stems, keys, rubrics, points, due dates, secure variants, bank content, or LMS mechanics**. It is
**Authoring-owned** (`owner: authoring`) and is a later **Assessment Production planning input** — AP
*consumes* it, never owns it; a record claiming AP ownership is rejected. Governed by
[`control:assessment_before_lessons`](../controls/assessment/assessment_before_lessons.yml): **assessment
structure precedes broad lesson production without authorizing Assessment Production.**

## 4. Controls and template profiles

- [`control:course_site_family_profile`](../controls/profile/course_site_family_profile.yml) (a
  `course_profile`, advisory/reviewer) — public course-**site** family layout + house-style consistency;
  prior courses are read-only layout anchors only.
- [`control:assessment_before_lessons`](../controls/assessment/assessment_before_lessons.yml) (an
  `assessment_control`, strict_completeness/reviewer) — the sequencing + alignment gate over the public
  outline; it authorizes no private AP production.
- Two template profiles extend the governed model:
  [`template_profile:site_layout_quarto_public_course`](../template_profiles/site_layout.quarto_public_course.yml)
  (`site_layout`) and
  [`template_profile:assessment_layout_continuous_practice_exams`](../template_profiles/assessment_layout.continuous_practice_exams.yml)
  (`assessment_layout`). **Template profiles shape artifacts and grant no authority** (`overrides_controls:
  false`, `does_not_override` the boundary/release/correctness/source/security controls); an assessment-layout
  profile carries no private item content.

The active Authoring runbooks bind shape requirements without fixing profile IDs: `author_course_shell`
requires one public `site_layout`, `author_public_assessment_outline` one public `assessment_layout`, and
`author_week_slice` one public `page_anatomy`. The request selects a canonical profile for each slot; the
resolver pins it, and runtime evidence records the fields consumed and output paths materially shaped. This
keeps layout switching user-selectable while controls retain boundary and authority ownership.

## 5. Read-only checks (obligation-driven, evidence only)

| Check | Verifies (structural/boundary evidence only) |
|---|---|
| [`check:course_shell_structure`](../checks/authoring/course_shell_structure.yml) | shell required files + navbar/sidebar + a content-spine section; the render allow-list excludes private siblings; nav labels/targets public-safe; the syllabus is summary-only and never claims sealed/release-authorized |
| [`check:public_boundary_scan`](../checks/authoring/public_boundary_scan.yml) | a content sweep over any public artifact — a key/item/rubric/points/dates/LMS-mechanic/private-path/student-data hit is a classified **LEAK** that blocks public promotion |
| [`check:public_assessment_outline_structure`](../checks/authoring/public_assessment_outline_structure.yml) | the outline is Authoring-owned (never AP), covers every outcome with a category/cadence, and carries no private item content |
| [`check:accessibility_static_lint`](../checks/authoring/accessibility_static_lint.yml) | static a11y evidence (headings, alt text, live-text math/code); a boundary leak in alt/caption is an ERROR — accessibility is never a boundary override |

The runbooks resolve their controls via the existing bounded resolver
([`check:run_resolution`](../checks/shared/run_resolution.yml)) and end in the governed
[`contract:run_report`](../contracts/shared/run_report.yml). **Checks are evidence, not certification.**
For an executed bounded operation, the runtime persists its selected control set and resolved run plan at
`_state/resolution/<operation>/`, its six-section report at `_state/run_reports/<operation>.md`, and the
overall Authoring receipt at `_state/authoring/runtime_receipt.yml`. These are execution evidence, not
substitutes for a human authorization, review, or release decision.

## 6. Bounded runtime and human-reserved decisions

Public promotion, accessibility conformance, source legality, sealing, and release remain **human-reserved**;
the runbooks *prepare* these, never finalize them. The bounded v3-native
[`authoring_cli.py`](../scripts/authoring_cli.py) now dispatches only intake diagnosis, a new draft shell,
public assessment outline, and week/page/visual-plan generation below explicit roots. Its separate local
  Quarto command renders only to the candidate's `_site/`, stages and atomically replaces that local output, requires explicit code-execution posture, and currently
  accepts only `disabled` execution; `enabled` is refused until a separate sandboxed evidence workflow exists. It has
  no caller-supplied executable override: it discovers the local system `quarto` program and records its canonical
  path and SHA-256 in local evidence. Its fixed MathML output method avoids a CDN math-script dependency. Trust in that installed local toolchain remains human-reserved. The bounded
  input is text-only: Quarto/Pandoc includes, active HTML, presentation/link/layout TeX, and user-supplied
  asset/resource embeds are refused so the render does not read outside the candidate or depend on remote assets.
  The sole narrow exception is the representative wholly synthetic rich-course fixture: its manifest may copy
  hash-checked inert local SVGs from `assets/` into compiler-owned `assets/` paths and generate static `labs/*.qmd`
  routes. That exception is not an arbitrary embed/import mechanism; it rejects active SVG, remote/external refs,
  traversal, symlinks, non-public source linkage, and enabled execution.
  It never deploys or publishes. A week visual plan becomes a public plan note in this bounded runtime, not a
  fabricated visual artifact; see [`authoring-week-visual-model.md`](authoring-week-visual-model.md).
  [`validate_v3_authoring_runtime.py`](../scripts/validate_v3_authoring_runtime.py) proves the synthetic happy path,
  boundary/escape/authority refusals, resource/embed refusals, and code-disabled reproducibility.

This bounded executor does **not** establish mathematical correctness, accessibility conformance, source
legality, promotion, release, deployment, or LMS authority. General unattended production remains out of scope;
Assessment Production, Release Review, and every new Polish proof retain their own gates.

## 7. Representative wholly synthetic rich-course fixture

[`examples/authoring_rich_course_fixture/`](../examples/authoring_rich_course_fixture/) is the quality-parity
fixture, not a real course or evidence that v2 generated any public course. It selects the existing
`site_layout_quarto_public_course` and `assessment_layout_continuous_practice_exams` profiles through the ordinary
resolver request, and selects the canonical
[`page_anatomy_rich_course_notes_labs`](../template_profiles/page_anatomy.rich_course_notes_labs.yml) profile for
multi-week notes. It contains a site shell, three synthetic notes, two inert static lab routes, a resource index,
two manifest-listed local SVGs, source-authority/linkage records, and a public assessment-outline shape. It retains
disabled code execution and local-only Quarto rendering.

The fixture’s selected site layout is the current default *for this fixture request*; the runtime and runbooks do
not hard-code a global default. A future UI/default-selection policy must emit an ordinary resolver selection, so
profile switching stays synchronized with the pinned plan and profile-application evidence. Its focused validator
checks profile materialization, source linkage, route/link integrity, boundary and active-asset refusals, and
deterministic disabled-code rendering. These are structural/runtime evidence only, never a pedagogy, correctness,
accessibility, rights, or release certification.
