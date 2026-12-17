# Authoring Model — Week / Page / Visual Core — curriculum-agent-v3

> The **week-plan → visual-plan → public-page** chain plus the **advanced visual-argument, executable-claims
> evidence, and full-course visual-summary** layer (Tranche 4B2b). Migrated (port_with_rewrite) from frozen v2
> `contracts/authoring/{week_plan,visual_plan,public_course_page}`, the pedagogy controls, the stats
> visual-intensive page standard, the `author_week_slice` runbook, and the week/visual/page/visual-argument/
> executable-claims/visual-decision-summary checks. `author_week_slice` is an active bounded draft-authoring
> runbook. It reuses the invariant floor, the bounded resolver, the
> reporting/trace spine, and — for page anatomy — the existing governed page-anatomy profile.

## 1. Plan before drafting

The [`contract:week_plan`](../contracts/authoring/week_plan.yml) is authored **before** the public page:
examples, misconceptions, source pointers (section titles only — *map, don't mine*), low-stakes practice, and
the compact **visual-reasoning decision**. `visual_need_decision ∈ {required, recommended, optional,
not_needed}`; `not_needed` is a first-class answer but **requires a recorded rationale**; required/recommended/
optional **require a `visual_plan_ref`** to a detailed visual plan.

## 2. Each visual earns its place (four pillars)

Where a visual is decided, the [`contract:visual_plan`](../contracts/authoring/visual_plan.yml) records four
pillars: a teaching **purpose**, a provenance **posture** (`original`/`synthetic` — no mined third-party
figures), an artifact **relationship** (which example it supports + what to notice + placement), and an
accessibility **strategy**. A **meaning-bearing** visual requires an `essential_message` plus at least one
**nonvisual equivalent** (data-table fallback / adjacent explanation / text-equivalent steps); `short_alt`
alone is not enough, and a clean schema is **not** accessibility conformance.

## 3. The public page

The [`contract:public_course_page`](../contracts/authoring/public_course_page.yml) carries the required
**anatomy** from the selected, resolver-pinned public `page_anatomy` template profile (the existing
[`template_profile:page_anatomy_public_course_page`](../template_profiles/page_anatomy.public_course_page.yml)
is one canonical choice — no duplicate profile, no new authority layer), a **source basis** + provenance, **live-text** mathematics
and code (never an image/screenshot), a lead **worked example**, a **nonvisual equivalent** for every
meaning-bearing visual, and the public/private **boundary**. No item stems, keys, rubrics, points, dates,
secure variants, LMS mechanics, or private paths reach the public page.

### Current bounded-runtime visual posture

The ordinary `author_week_slice` executor writes the private week and visual-plan records plus a public QMD
with a **Visual plan note**: the planned caption and its nonvisual equivalent. It deliberately writes no image,
SVG, widget, screenshot, generated table-as-visual, or rendered/static visual artifact, and its reconciliation
records the visual as planned-but-not-inserted. The sole exception is the wholly synthetic rich-course parity
fixture, whose separately checked manifest may copy an inert local SVG and records that actual bounded insertion.
A plan note is therefore neither rendered visual evidence nor evidence that a visual-sufficiency target was met.
It keeps the intended relationship and accessibility text
visible for later human/authorized production work without fabricating an artifact. The advisory drift,
density, and quality signals in the next section remain advisory.

## 4. Severity — advisory vs blocking (load-bearing)

| Check | Severity | What it does |
|---|---|---|
| [`check:week_plan_structure`](../checks/authoring/week_plan_structure.yml) | **blocking** | structural completeness gates the *artifact* (missing beat; not_needed without rationale; required without a visual_plan_ref) |
| [`check:visual_plan_structure`](../checks/authoring/visual_plan_structure.yml) | **blocking** | four pillars present; a meaning-bearing visual has its accessibility strategy |
| [`check:public_page_structure`](../checks/authoring/public_page_structure.yml) | **blocking** | anatomy (reused profile), source basis, live-text, nonvisual equivalent |
| [`check:week_visual_links`](../checks/authoring/week_visual_links.yml) | **warning (advisory)** | week↔visual↔page **drift** + `source_without_output` — **exits 0 even on drift; never a release gate** |
| [`check:visual_argument_plan`](../checks/authoring/visual_argument_plan.yml) | **mixed** | stats-family visual-argument RECORD (block) + density TARGETS (warn) — see §5 |
| [`check:executable_claims_evidence`](../checks/authoring/executable_claims_evidence.yml) | **mixed** | evidence integrity (block, every mode) + coverage (mode-governed) — see §6 |
| [`check:visual_decision_summary`](../checks/authoring/visual_decision_summary.yml) | **blocking** | full-course visual_decision_summary completeness — see §7 |
| reused: `check:public_boundary_scan` | blocking | a private/LMS/assessment leak on the public page |
| reused: `check:accessibility_static_lint`, `check:template_conformance` | evidence | page a11y hygiene + rendered-anatomy conformance |

**Structural completeness may gate the artifact; pedagogical depth, visual quality/density, and visual
reconciliation remain reviewer/human judgments.** A concern that was advisory in v2 (drift,
`source_without_output`, density) does **not** silently become a release gate here — `check:week_visual_links`
exits 0 even on drift. Public promotion, accessibility conformance, source legality, sealing, and release stay
**human-reserved**.

## 5. Statistics-family visual-argument standard (Tranche 4B2b)

[`control:statistics_visual_argument_standard`](../controls/pedagogy/statistics_visual_argument_standard.yml)
is the canonical home for the stats visual-intensive page standard — advisory/reviewer, `invariant: false`, no
new authority layer. It **composes** with the page-anatomy profile and the visual-plan model rather than
restating them, and [`check:visual_argument_plan`](../checks/authoring/visual_argument_plan.yml) **reads** it
(family stems, honest evidence categories, page-profile floors, required-role vocabulary) as the single source
of truth, exactly as `check:public_page_structure` reads the page-anatomy profile.

A statistics-family week (`course_family` matching a family stem) carries the conditional **`visual_argument_plan`
block** inside [`contract:visual_plan`](../contracts/authoring/visual_plan.yml) — visual intensity, page
profile, counted-artifact + per-example targets, required roles, honest per-artifact `evidence_category`, and
one `worked_examples` row per major worked example (visual ids **or** a substantive rationale). **BLOCK**: the
block absent without a substantive exemption; a required role carried only by a `code_scaffold` /
`decorative_image` / off-profile `notation_table` / contrast-less `comparison_table`; a worked example with
neither a visual nor a rationale. **WARN only** (`unmet_visual_standard`): counted artifacts below the profile
target/floor. Density is an **authoring target**, never a release gate; a rationale is first-class.

## 6. Executable-claims evidence (Tranche 4B2b)

[`contract:executable_claims_evidence`](../contracts/authoring/executable_claims_evidence.yml) is a **private**
capture record: a public page's executable/numeric claims reconciled to captured execution evidence.
[`check:executable_claims_evidence`](../checks/authoring/executable_claims_evidence.yml) **executes no code**
and **certifies no correctness** — a passing record evidences *reproduction*, never that the statistics are
right (the sign-off stays human-reserved). **BLOCK in every mode** (false accounting): a claim marked matching
while captured/claimed disagree; a standing mismatch; `computed_and_reproduced` with no captured evidence or no
claim rows (theater); a not_run/computation_failed record carrying a matched claim; an automated correctness
sign-off; the private record leaked onto a public surface. **Coverage** is mode-governed
(`executable_claims_mode`): `required` → an uncovered claim / stale evidence is a **block**; `optional` /
legacy → **warn**; `intentionally_unverified` → coverage skipped but the posture needs a **substantive
rationale** and integrity still runs (a recorded mismatch/theater is never excused).

## 7. Full-course visual-decision-summary (Tranche 4B2b)

[`contract:run_report`](../contracts/shared/run_report.yml) carries two conditional projections: a per-page
**visual-argument** row (stats-family pages) and, for a full-course/express build, the **`visual_decision_summary`**
(one row per scheduled week). [`check:visual_decision_summary`](../checks/authoring/visual_decision_summary.yml)
**BLOCKS** a full-course run report that carries no summary, omits a scheduled week/decision/rationale, or
counts an `eval:false` **source** chunk as a rendered figure. A week-slice run may carry only the relevant week.
See [`examples/run_reports/author_week_slice.visual_projections.md`](../examples/run_reports/author_week_slice.visual_projections.md).

## 8. Bounded runtime and what stays deferred

The bounded Authoring executor writes draft shell/page source and private planning/evidence records below an
explicit new target root. For every selected operation it persists a selected control set, resolved run plan,
and six-section run report; week runs additionally persist the visual reconciliation, visual-argument projection,
and (only when explicitly supplied/selected) executable-claims evidence. The deterministic validator exercises
synthetic happy-path, authority, boundary, target-escape, and local-render behavior. It does not make a
real-course, correctness, accessibility, source-rights, or human-decision proof.

The separate local Quarto command renders only a generated draft candidate to that candidate's separated
`_site/`; code execution must be explicit and is currently `disabled` only. `enabled` is refused until a
separately authorized sandboxed execution-evidence workflow exists. Rendering the Visual plan note does not
turn it into a rendered/static visual artifact or visual evidence. The wholly synthetic parity fixture's
manifest-listed inert SVG insertion remains bounded structural evidence only, not visual-quality or accessibility
evidence. Actual visual production/insertion beyond that fixture,
rendered accessibility review, correctness review, source-rights review, promotion, deployment, LMS, and
release remain human-reserved or separately gated. AP later verticals and Release Review retain their own
execution classifications and gates.
