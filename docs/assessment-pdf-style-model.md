# Assessment PDF Style + Rendered Pagination Model — curriculum-agent-v3

> The self-contained v3 home for the retained **assessment PDF-style** family and **rendered pagination/layout
> evidence** (Tranche 5C2b — the last Assessment-Production semantic family). Migrated (port_with_rewrite) from
> frozen v2's PDF-style profiles, synthetic showcase, pagination hardening, and private-draft boundary rules.
> Rendering remains **synthetic-only**: the dedicated bounded executor accepts only the one constant key-free
> body and writes a confined private-review PDF plus evidence. It is neither a general renderer nor a real-course
> Assessment Production, delivery, LMS, student-final, or release path; the operational-proof gate stays **locked**.

## 1. Two distinct template kinds

- **`assessment_layout`** describes assessment **ECOLOGY** — component kinds, cadence, weight buckets. Public
  shape. Never page design, never item content ([`assessment_layout.continuous_practice_exams`](../template_profiles/assessment_layout.continuous_practice_exams.yml)).
- **`assessment_pdf_style`** describes **PRIVATE PAGE DESIGN** — page geometry, spacing, chrome, draft marking.
  Private shape. Never ecology, never item content.

Both are authority-safe template profiles ([`contract:template_profile`](../contracts/authoring/template_profile.yml)):
they **grant no** production, correctness, security, accessibility, LMS, or release authority. A recommended
style/layout **pairing is advisory only** — never a default and never a gate (the resolver does not read it).

## 2. The four retained styles

| Style | Profile |
|---|---|
| department standard | [`template_profile:assessment_pdf_style_department_standard`](../template_profiles/assessment_pdf_style.department_standard.yml) |
| compact exam | [`template_profile:assessment_pdf_style_compact_exam`](../template_profiles/assessment_pdf_style.compact_exam.yml) |
| guided worksheet / lab | [`template_profile:assessment_pdf_style_guided_worksheet_lab`](../template_profiles/assessment_pdf_style.guided_worksheet_lab.yml) |
| analytic brief | [`template_profile:assessment_pdf_style_analytic_brief`](../template_profiles/assessment_pdf_style.analytic_brief.yml) |

Each is `surface: private`, `overrides_controls: false`, and lists boundary/release/correctness/source/security
under `does_not_override`; each carries only page-DESIGN `style_params` (font size, margin, line spacing, header
label, draft marking, response-area height) — no item text, keys, points-per-item, rubrics, or dates.

## 3. Resolver-selectable through the SAME chain

Each style resolves through the existing template-selection chain — [`resolve_template_selection`](../scripts/polish_resolver.py)
(shared with `resolve()`): the profile is pinned, its `template_kind` + `surface` must match the selection AND
the operation's target surface, it must be authority-safe, and duplicate/conflicting kinds are rejected. The
resolver self-test resolves all four styles and fails closed on an unresolvable selection, a kind mismatch, a
private-surface mismatch, a surface≠operation mismatch, duplicate kinds, and an authority-claiming style.

The separately bounded [`runbook:assessment_production:render_synthetic_private_review_pdf`](../runbooks/assessment_production/render_synthetic_private_review_pdf.yml)
declares one generic required `{assessment_pdf_style, private}` slot. The **request** chooses the active profile
id; the resolver pins its version/path; [`assessment_production_cli.py`](../scripts/assessment_production_cli.py)
then loads that pin rather than a literal profile path. Its private
[`contract:template_profile_application`](../contracts/shared/template_profile_application.yml) record names the
profile digest, the seven actual page-shape fields consumed by the bounded fixture compiler, and the PDF output
they shape. `code_block` is deliberately fixed to `framed` for this constant fixture and is rejected if changed;
it is not falsely reported as a consumed switch.

## 4. One constant body, four styles, actual rendered evidence

One constant, synthetic, **key-free** body ([`body.tex`](../examples/assessment_pdf_fixtures/body.tex)) is
rendered **byte-identically** through each style (shared `body_hash`; body-content hash drift between styles is
rejected). Rendering uses [`scripts/_pdf_render.py`](../scripts/_pdf_render.py) (pdflatex → isolated temp) and
extracts **page-level positional evidence** from the actual rendered PDF via plain `pdftotext` (the one
[`scripts/_pdf_programs.py`](../scripts/_pdf_programs.py) finds: `CURRICULUM_AGENT_V3_PDFTOTEXT` if it is set,
otherwise the first on PATH; form-feed page
split + reading order) into [`contract:assessment_pdf_layout_evidence`](../contracts/assessment_production/assessment_pdf_layout_evidence.yml).
The legacy `--render` generator writes committed fixture evidence under `examples/assessment_pdf_fixtures/rendered/`;
the new runtime uses the same renderer only for the canonical body, stages output below an explicit private target,
and persists a reproducible fixed-time PDF hash. Neither path accepts a caller-supplied body or real assessment
content.

## 5. The pagination/layout check — rendered evidence, not source

[`check:pdf_pagination_layout`](../checks/assessment_production/pdf_pagination_layout.yml) inspects the rendered
PDF's page-level evidence. **Successful compilation, source macros, and declared page counts are insufficient.**
It verifies, over each style's render:

- the **prompt heading is retained with its content** (same page, heading above content);
- the **response label is retained with its response area** (same page);
- the **code block and table block are not split** across a page break;
- a **private-review PDF carries its required draft marking**.

It fails closed on a **missing/unreadable/malformed** render, an **orphaned heading**, a **separated
label/area**, a **split block**, a **missing draft marking**, **body-content hash drift**, and a
**source-macro/page-count-only** claim. Its self-test also runs a **live render smoke** (an actual pdflatex
render + inspection) when the toolchain is present. It certifies **no** correctness, accessibility,
student-final readiness, LMS readiness, or release.

## 6. Private-review draft ≠ student-final candidate

The four styles render **private-review** PDFs — instructor review drafts that **may carry draft chrome** (a
draft marking, verified present by the pagination check). This is deliberately distinct from the
**student-final candidate** ([`check:student_final_boundary`](../checks/assessment_production/student_final_boundary.yml)),
which continues to reject keys, solutions, rubric internals, verification evidence, instructor material, and
**draft-only markings**. A private-review draft is therefore never a student-final candidate.

## 7. Namespace note (audited this tranche)

The Delivery-Preparation runbook was renamed `runbook:delivery:prepare_delivery` →
[`runbook:assessment_production:prepare_delivery`](../runbooks/assessment_production/prepare_delivery.yml) so no
`delivery` runbook module implies a third owner. **Assessment Production remains the owner domain.** The
`contracts/delivery/` + `checks/delivery/` directories are AP sub-domain groupings (owner:
assessment_production), exactly like `contracts/verification/` — not a third owner.

## 8. What remains for migration closure

Only **Release** and **Release Review** (`release` + `release_review_seam`) remain migration-required. The AP
**private-drafts core** remains separately profile-free, and this synthetic-only render vertical does not change
that core's deferred PDF/render mission for real assessment content. Delivery remains separately deferred. The
proof ceiling remains frozen. No general PDF generator, real-course renderer, delivery executor, or production
renderer is built here.

## The semantic-tagged renderer foundation (v0.1)

Added by mission CURR-ASSESSMENT-TAGGED-PDF-FOUNDATION-V01-002.

An `assessment_pdf_style` profile may carry one closed `semantic_renderer` block. Its **absence
is the historical XeLaTeX path**, exactly and byte-for-byte, and every profile shipped before this
successor carries no such block. Its **presence** selects a portable LuaLaTeX renderer that emits
document structure generated from the assessment source.

**Selection is by data, never by name.** No code compares a profile id to decide how to render. A
profile that carries a valid block renders tagged; one that does not renders legacy; whatever
either is called. `assessment_pdf_style.course_handout_standard_tagged_v1.yml` is the first such
profile, and its `handout_params` are identical to `course_handout_standard_v2` — it changes how
the document is rendered, not how the handout looks.

The block binds:

| key | meaning |
| --- | --- |
| `engine` | closed; `lualatex_tagged` today |
| `contract_version` | the successor grammar this profile speaks |
| `document_language` | closed; reaches the rendered PDF's catalog |
| `math_setup` | closed; `mathml_se` generates MathML for formulas |
| `toolchain.identity` | the toolchain these digests were measured against |
| `toolchain.executables` | each with an explicit closed `role` (`engine`, `resolver`), a RELATIVE path and a SHA-256 |
| `toolchain.inventory` | the installed-tree record (`texlive.tlpdb`), relative path plus SHA-256 |
| `toolchain.packages` | each with the `kpse_name` the resolver is asked for, a RELATIVE path and a SHA-256 |

**Roles, not list positions.** An executable is identified by its `role`, so reordering or
extending the list can never change which programme runs. Exactly one `engine` and exactly one
`resolver` are required; a missing, duplicated, or unknown role refuses.

**Existence is not resolution.** Verifying that a file with the bound digest exists under the root
proves only that the file is there — not that the engine will read *that* file, because kpathsea
decides and a stray tree or a leaked search variable can point it elsewhere. So the bound
`kpsewhich` is asked, under the same sanitized environment the compile uses, where each
`kpse_name` actually resolves, and every answer must be the contained file whose digest was just
verified. A redirection, an outside-root answer, or a name that resolves to nothing refuses.

**The absolute toolchain root is not plan identity.** The profile binds identity — relative paths
and digests — and the absolute root is supplied per run through `--tex-toolchain-root`. Where a
tree happens to sit on a disk is not a property of an approved assessment. The receipt records
the observed root, engine banner, every verified digest, the text-extractor identity, and the host
font the render depended on.

Every bound digest is verified **before** a compile is attempted. A missing, drifted, or
link-backed toolchain is a controlled refusal, and there is **no PATH fallback**: the successor
never quietly renders through whatever engine a shell happens to find.

**Selection history.** Tagged v0.1 remains available through an explicit appearance override.
The 2026-09-07 owner-decision epoch selected its tagged-v2 successor as the standing appearance
for new Draft and Program plans, and the 2026-11-02 epoch selects tagged v0.3; older resolved plans
keep their recorded epochs and profiles.

**Claim ceiling.** The successor records mechanical PDF structure and nothing more. It establishes
no PDF/UA conformance, no accessibility conformance or certification, no Blackboard Ally score or
acceptance, no screen-reader or other assistive-technology usability, no human judgement about
reading-order quality or alternative-text adequacy, and no correctness, student-final, LMS, or
release readiness. The composer deliberately sets no `pdfstandard` key, and the package check
refuses a preview that asserts a conformance level.

## The formula-alternative successor (tagged v0.2, the standing default from 2026-09-07 to 2026-11-02)

Added by mission CURR-ASSESSMENT-FORMULA-ALT-HARNESS-V01-001.

Under tagged v0.1 every formula reaches the PDF as a `Formula` structure element carrying MathML
and **no text alternative**. A consumer that understands MathML is well served; a consumer that
does not meets a formula with nothing to read. `assessment_pdf_style.course_handout_standard_tagged_v2.yml`
is the successor that fills that gap. It renders through the **same pinned toolchain** and
produces a **pixel-identical page**; what changes is what a reader can hear, not what a reader can
see.

**Versioned, not rewritten.** Tagged v0.1 is untouched — its bytes, its recorded digests, its
receipts, and its rerender behaviour. A plan approved against it keeps composing, rendering and
validating exactly as before, and no historical package is retroactively said to carry
alternatives it does not have.

### Two new pieces of renderer data

| key | meaning |
| --- | --- |
| `contract_version: 0.2.0` | the observation contract; it is what the package check reads to decide which checks a package owes |
| `math_alt: source_transcription` | how each alternative is obtained — transcribed from the assessment's own validated notation |

Both directions are closed. A 0.2.0 block that omits `math_alt` refuses, a 0.1.0 block that
declares it refuses, and a contract version outside the recognized set refuses rather than
inheriting the weaker 0.1.0 floor. **Nothing keys off the profile id, path, or file name**, so the
architecture in the section above is unchanged: behaviour still follows validated data.

### Where the transcription comes from

From the author's own constrained notation — the same closed vocabulary the printed equation is
built from — walked a second time and read out in the accessibility field's own terms (MathSpeak's
start/end delimiters for fractions, roots and absolute values, its `superscript … baseline` form,
and its `upper X` for a capital identifier). `frac(1, n)` becomes *start fraction 1 over n end
fraction*; `sum_(i=1)^(n) x_(i)` becomes *summation from i equals 1 baseline to n baseline x
subscript i baseline*. The return to the baseline closes each bound before the next bound or the
expression being summed, so an upper limit of `n` stays distinct from an upper limit of `n x`.

It is derived from the notation and from nothing else: never from the generated TeX, never from
the prose around the formula, never from a per-assessment lookup, and never from a model or a
network service. It can therefore describe nothing the author did not write, and it cannot leak an
answer a prompt does not contain. A literal symbol whose meaning the notation does not encode is
described as the symbol it is — `|` is *vertical bar*, not *given*, because the same glyph is a
conditional bar, a set-builder bar, and a delimiter, and choosing one would be the harness
inventing mathematics. Generated transcriptions pass the same key-free and machine-vocabulary
screens as printed student text, and the approver/recorder name screen applies to them because
they are read aloud.

The vocabulary is closed in exactly the way the translator's is: a notation the translator refuses
is refused here too, unchanged, and a transcription that would leave the closed output alphabet of
letters, digits, spaces and decimal points refuses rather than being silently repaired.

### Selecting it, and what that costs

The recorded owner decision in
[`assessment_draft_default_epoch.2026-09-07.yml`](../decisions/assessment_production/assessment_draft_default_epoch.2026-09-07.yml)
selected tagged-v2 for newly resolved Draft and Program plans that omit an appearance, until the
2026-11-02 epoch selected tagged v0.3 (below). An explicit
selection on a Draft request, or on a Program artifact, remains possible and resolves as
`plan_override`:

```yaml
pdf_appearance:
  profile: template_profile:assessment_pdf_style_course_handout_standard_tagged_v2
  version: "0.2.0"
```

Every new plan still requires human approval. Changing a prior plan's appearance produces new
profile pins and requires a newly resolved plan and fresh approval; existing receipts, revision,
rerender, and recovery keep their recorded identities. The new epoch supersedes only the pinned
profile's historical dormant/default-selection comments. Its bytes, all earlier epochs, and all
other authority boundaries are preserved. Rendering requires `--tex-toolchain-root` with the
profile's pinned toolchain, and source must declare `document_language` and informative-figure
alternatives. Missing prerequisites refuse; no untagged fallback is selected. Decorative figures
remain unauthorable under the unchanged standing visual contract.

The profile binds one package tagged v0.1 does not: `latex-lab-math.ltx`. That is deliberate and
specific. The alternative is placed through that package's own math content template, and the
package's documentation states plainly that it provides no user interface for a formula's
alternative text yet. This renderer therefore depends directly on an internal seam of that exact
file, so that exact file is pinned by digest and effective resolver answer. If a future toolchain
moves the seam, the pin refuses before anything is rendered; if it somehow got past that, the
composed document stops the compile outright, and if it somehow got past *that*, production
compares the rendered alternatives against the source and refuses to write a draft.

### What tagged v0.1 checks do and do not establish

A tagged v0.1 package is checked against **its own** recorded contract. Its checks establish that
the document is marked, carries a structure tree and a declared language, that its informative
figures carry alternative text, that its fonts are embedded, and that its recorded observation
matches its bytes. They establish **nothing** about formula alternatives, because that contract
promises none — a v0.1 package is not failing a check it was never given.

A tagged v0.2 package is additionally checked for formula alternatives, and cannot opt out.

### Four separate claims, deliberately not merged

1. **Generated transcription** — the harness derived a reading from the author's notation. Mechanical.
2. **Mechanically corroborated coverage** — every Formula element in the rendered bytes carries
   exactly the transcription the frozen source produces, in order. Mechanical, and re-derived from
   the PDF by the package check rather than trusted from a record.
3. **Human mathematical review** — that a transcription reads correctly and helpfully *as
   mathematics*. **Not performed.** Human-reserved.
4. **External Ally or assistive-technology observation** — what a checking service or a screen
   reader actually reports. **Not performed and not predicted.** Nothing is uploaded anywhere.

The claim ceiling of the section above stands unchanged in every other respect.

## The wide-table successor (tagged v0.3, standing default since 2026-11-02)

Added by mission CURR-ASSESSMENT-FORMULAS-WORDING-V01-001 (2026-11-01). In the Fall 2026 MATH 21003
Homework 6-8 redraft, a formula table under tagged v0.2 ran about 0.25 in past the right margin, and
no layout gate caught it, because tagged v0.2 does not wrap tables.

The record is `template_profile:assessment_pdf_style_course_handout_standard_tagged_v3` 0.3.0. It
copies tagged v0.2 in every field but its id, version, title, note and provenance, and adds one
handout parameter, `table_overflow: wrap_columns`. That value is the kernel's existing behavior,
already selected by the compact-header record, so no code changed for it:

- a table, or a formula table, whose natural width exceeds the text width is set with wrapping
  paragraph columns;
- every table's rendered right edge is then checked against the margin from the layout marks, and
  under this policy every horizontal-overflow warning refuses, so a table that cannot be wrapped to
  fit (an unbreakable cell, or a displayed formula wider than any column it could have) refuses
  rather than printing into the margin.

Its intake `appearance_summary` keeps the words of tagged v0.1 and v0.2. The one visible change, a
table too wide for the text width wrapping inside the margin, is one those words already cover, and
the comment above them says so.

The semantic renderer block, the observation contract 0.2.0 and the toolchain binding are unchanged,
so every formula still carries its text alternative and the same checks apply. Nothing changes for
any other appearance: under `none`, the default of every older record, no width is checked, as
before.

**The standing appearance since 2026-11-02.** The owner-decision epoch
[`assessment_draft_default_epoch.2026-11-02.yml`](../decisions/assessment_production/assessment_draft_default_epoch.2026-11-02.yml)
selects it for every family, beside the problem-set structure v0.6 (see
[`assessment-draft-model.md`](assessment-draft-model.md)); the epoch supersedes the record's dormant
comments for default selection only, and its bytes are unchanged. A newly resolved plan that names no
appearance inherits it; a plan recorded under an earlier epoch keeps tagged-v2 or whatever it bound.
The standing selection brings a stricter refusal to every family: a table whose rendered right edge
passes the margin, and ANY overfull line anywhere in the compiled document, refuse production, where
tagged v0.2 only recorded them. A figure wider than its figure box is one such line (an SVG figure is
set at its natural size inside a box of its `width_fraction` of the line width). It establishes
nothing about accessibility conformance or readiness.
