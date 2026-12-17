# Accessibility Readiness — curriculum-agent-v3

> The governing model for the first **Accessibility Readiness** vertical: a **read-only Polish inspection**
> over **existing public Markdown/Quarto course pages** that prepares accessibility **evidence** and routes
> what it cannot settle to a human. It **certifies nothing**. The rendered-accessibility conformance verdict
> stays exactly where it already lives — the human-reserved invariant
> [`control:accessibility_rendered_review`](../controls/accessibility/rendered_accessibility_review.yml) —
> and this family only ever **prepares** it. This document is the durable design the implementation points
> to: **it is the doctrine, not the code** — it defines what the family may observe and claim, and the
> analyzer implements it. Related governing models:
> [`polish-model.md`](polish-model.md), [`format-consistency-model.md`](format-consistency-model.md),
> [`reinspection-model.md`](reinspection-model.md), [`boundary-model.md`](boundary-model.md),
> [`authority-model.md`](authority-model.md).

## 0. Status, and what "Accessibility Readiness" is not

**Status.** The modelling tranche delivered this document; the implementation tranche (§11) has since landed
the doctrine control record (`policy:accessibility_readiness`), the runbook, the analyzer, the first artifact
accessibility profile and its recorded human activation, the source register, the focused validator, and the
synthetic fixture corpus, with their registry entries. The vertical is **runnable and has been exercised on a
real public course**. This document stays the **doctrine**: it grounds what the family may observe, evaluate,
and claim, and the analyzer implements it — a change to what a check *means* belongs here (and in the control)
**before** it belongs in code. §6a records the one such change made since: technology-aware source semantics.
The Handbook entry remains **non-authoritative** and grounds nothing.

**"Accessibility Readiness" is a product label, not a control-plane noun.** It does **not** become a
canonical enum, an authority level, an owner, a lane, a run purpose, a lifecycle verb, a readiness ladder,
or a `gate_status`. The run is `purpose: polish` (existing); its inspection is lane-less (existing); its
findings use the existing `finding_class` / `disposition` / `gate_status` vocabularies
([`vocabulary.md`](vocabulary.md)). The proof ceiling stays **frozen at three**; no fourth proof is added.

## 1. Product boundary — what the capability is

Accessibility Readiness is a **read-only Polish capability over artifacts that already exist**
([`OPERATING_RULES.md`](../OPERATING_RULES.md) §11b). It runs the ordinary Polish loop
([`polish-model.md`](polish-model.md) §2):

```text
select an existing public course page
  → inspect                 (read-only; purpose: polish, no lane; the source is never modified)
  → prepared readiness findings + targeted questions   (evidence, prioritized; conformance never asserted)
  → route media / meaning judgments to a human         (assisted review; the harness cannot decide them)
  → later: select ONE finding and repair it            (a SEPARATE, separately-authorized owner-scoped op)
```

The inspection has **no writable scope and no write-authorization path**, exactly like the read-only
Format-and-Course-Consistency Course Review ([`format-consistency-model.md`](format-consistency-model.md)
§10): `preview` / `approve` / `apply` fail closed on it. Repairing anything it finds is a later,
separately-authorized, owner-scoped Polish repair under `lane: authoring` (public course pages are an
Authoring-owned surface), preview-bound and rechecked through the closure protocol
(`policy:polish_recheck_and_closure`). A repair is never part of this read-only inspection, and a
read-only inspection has no owner.

## 2. Where it is homed, and why (reuse, not a parallel taxonomy)

Accessibility Readiness is its **own** read-only Polish tool family, governed by its **own** doctrine
control `policy:accessibility_readiness` (a `policy_control`, `owner: polish`, `default_control_level:
advisory`, `decision_authority: reviewer` — the same shape as
[`policy:polish_format_consistency`](../controls/policy/polish_format_consistency.yml)). It is a **sibling**
of Format-and-Course-Consistency, not a third scope of it: the FC doctrine is "structural page/format
anatomy only," and accessibility conditions against a WCAG target are a different concern with a different
profile kind, different typed outcomes, and different non-claims. Folding them together would overload the
FC control; keeping them siblings lets the accessibility family **reuse the FC machinery without forking
its doctrine**.

| Concern | Decision | Why not otherwise |
|---|---|---|
| Conformance verdict | **Reuse, untouched:** trace to the human-reserved invariant `control:accessibility_rendered_review`; cap at `ready_for_human_review`. | A new accessibility control would be a **second home** for the one human-reserved decision (`control-model.md` §4: `accessibility_control` is human-reserved by nature). |
| Boundary safety | **Reuse:** import the shared boundary core [`scripts/_boundary_terms.py`](../scripts/_boundary_terms.py); trace to `control:boundary_public_private_lms`. | A private-content leak scanner with its own patterns is the "parallel, divergent leak scanner" `check:boundary_model` exists to forbid. |
| Existing hygiene conditions | **Reuse:** the conditions already implemented in `check:accessibility_static_lint` (one-H1 / no-skipped-levels, live-text math, alt on meaning-bearing figures, alt/alternative leak = ERROR). | Re-coding them would create a second, divergent implementation of the same lint. |
| Merged evidence + verdict record | **Reuse by reference, do not emit:** the release-side [`contract:accessibility_report`](../contracts/shared/accessibility_report.yml) already enumerates the accessibility area taxonomy (alt/figures/tables/code/math/navigation/PDF/headings/contrast/keyboard/captions). Reference those areas; **route** readiness evidence toward that contract. | Emitting a rival "accessibility report" double-homes the Release-Review artifact and forks the area taxonomy. |
| Artifact observation | **Reuse:** the FC extraction/observation layer ([`scripts/polish_page_anatomy.py`](../scripts/polish_page_anatomy.py) → `contract:polish_structural_observation`) already reads real course pages for headings/figures/features. | Re-reading pages with a second extractor would fork the observation of what a page *is*. |
| Findings + resumption | **Reuse:** the `polish_findings_ledger` and the read-only inspection entry-type pattern. | No new ledger, no new state record. |
| Freshness / carry-forward | **Reuse:** the superseded-plan reinspection machinery ([`reinspection-model.md`](reinspection-model.md)), specialized, never weakened (§8). | A parallel freshness mechanism would fork the version-pinning and moved-plan guard. |
| Accessibility profile | **New, minimal:** a `template_profile` of a **new `template_kind: artifact_accessibility_profile`**, keyed by artifact type / technology / surface / selected target — **not** by course family (§3). | Accessibility conditions are universal per artifact + target, not a course's own conventions; a selection for this kind cannot resolve the FC page-anatomy kind, so accessibility and anatomy expectations never authorize one another. |

## 3. Accessibility profiles: artifact, technology, surface, and target — not course family

An **accessibility profile** is **not** a per-course record and encodes no course's own conventions.
Accessibility conditions are largely **universal** for a given kind of artifact and technical target — a
meaning-bearing image needs a text alternative, a page needs a declared language, whatever course it belongs
to — so a profile is keyed by **what the artifact is and which target applies**, and is **shared across every
course** whose pages match it. Its key is four things:

- **artifact type** — what is being reviewed (the first: a *public course page*);
- **technology / format** — how the artifact is expressed, and therefore what is observable (the first:
  *Markdown/Quarto source*; rendered HTML, PDF, and slide decks are separate technologies with their own
  profiles later, not a widened one);
- **surface** — `public` / `private` / `lms` (the first vertical is **public only**);
- **selected technical target** — a named WCAG version + level (§4).

It is an ordinary canonical `template_profile` of a **new `template_kind: artifact_accessibility_profile`**,
pinned by the bounded resolver and selected through the existing `contract:template_profile_selection`; a
selection for this kind cannot resolve the FC page-anatomy kind, and vice versa, so accessibility and
structural-anatomy expectations can never authorize one another. (The canonical name is finalized in the
implementation tranche; this model proposes `artifact_accessibility_profile`.)

**The first intended instance** is *public Markdown/Quarto course pages* — artifact type = public course
page, technology = Markdown/Quarto source, surface = `public`, **proposed** target = WCAG 2.1 AA (§4). This
is a design **proposal**, and three things stay apart: the **proposed first-profile target**; a **confirmed
institutional selection** (a human decision, not made here, §4); and **legal applicability** (human/legal,
never automated, §9). A profile becomes an active basis only once a human **selects** it, and selecting it
still decides nothing about coverage.

**Required vs advisory posture is derived, never hand-set per course.** For each §6 check, whether it is
`required` or `advisory` follows from four inputs:

1. **the selected artifact accessibility profile** — the profile pins the technical target (§4) and declares
   which §6 checks are in scope for this artifact / technology / surface; a check maps to a success criterion,
   and a criterion in the selected target may be `required`, while a criterion only in an *unselected* forward
   target (e.g. a 2.2-only criterion when 2.1 AA is selected) is at most `advisory`;
2. **the recorded human technical-target selection (activation)** — the human selection of the target that
   activates the profile (`activation_decision_ref`, §§3–4) is what **grounds** the profile's `required`
   checks: a check the profile marks `required` for the selected target evaluates as `required`, not
   downgraded. **Institutional policy** (whether the institution *adopts* the target as binding) and **legal
   applicability** (§9) are **separate and unresolved** — they are recorded as human decisions but do **not**
   gate the required posture. (An ungrounded required check — no active selection — is evaluated at advisory
   and the downgrade recorded, as the Format-and-Course-Consistency evaluator does; but an active,
   human-selected profile is grounded.) The boundary-safety check is grounded instead by the *exercised*
   boundary invariant (§7);
3. **artifact applicability** — a condition the artifact/technology cannot express, or that has nothing to
   evaluate (a page with no media; a source that cannot carry the datum), is `not_applicable`, never a
   failure;
4. **who may satisfy the check (`satisfied_by`), which is INDEPENDENT of posture** — an *assisted* check may be
   `required` (its success criterion is required under the selected target), but it is satisfied **only by a
   human**. A **required assisted review** therefore remains required *and* is recorded `awaiting_human`;
   automation prepares its evidence and **never satisfies it**, whatever its posture. A required assisted
   review closing on automated evidence would be the ceiling breach §5 forbids — so no narrow automated result,
   and no assisted review, closes overall accessibility conformance (which stays human-reserved, §5).

**A profile confers no authority** (`grants_no_authority`, all keys `false`) — no write, correctness,
accessibility, or release authority — enforced the way `course_family_page_profile` is. The decisions a
profile may not make for itself are recorded **outside** it as human decisions via the `human_decision_trace`:
the recorded human **technical-target selection** activates the profile *and* grounds its required-check
posture (§3, input 2); whether the institution **adopts** that target as binding (institutional policy) and
whether a law **requires** it (legal applicability, §9) are **separate** decisions that this family does not
make and does not need in order to evaluate the required checks — they remain unresolved and human-reserved.

**Course-specific context is allowed, and bounded.** A specific course or page may record context or an
applicability decision — e.g. that a page legitimately embeds third-party media whose caption accuracy is out
of the operation's scope, or that a condition is `not_applicable` for a stated reason. Such an instance
decision may **narrow applicability with a reason**; it may **not lower the selected baseline** (it cannot
demote a target-and-policy-grounded check below what the target requires) and it may **not confer authority**
(no write, correctness, accessibility, or release authority, and no self-selection of an easier target). This
is the discipline the reinspection decision-carry and the FC profile decisions already enforce
([`reinspection-model.md`](reinspection-model.md) §5): a decision grounds or narrows *within* the target; it
never weakens an inherited baseline or invents authority.

## 4. Required technical target vs optional forward target (three separations)

The model keeps **three things apart** and never lets one stand in for another:

| Layer | What it is | Who decides | In this model |
|---|---|---|---|
| **Technical target** | a named WCAG version + conformance level | recorded data, pinned | **Proposed first-profile target:** `wcag_2_1_AA` (required *within* a profile once selected). **Optional forward:** `wcag_2_2_AA`. A *confirmed* selection is the next row. |
| **Institutional applicability** | whether the institution adopts a target (e.g., a WCAG 2.2 house goal) | **human** | recorded as a human decision; never inferred |
| **Legal applicability** | whether a law requires a target for this entity/content | **human / legal — never automated** | out of scope for every check; §9 |

**Required technical target — WCAG 2.1 Level AA.** W3C Recommendation (originally 5 June 2018; current
editorial republication 6 May 2025 — the success criteria are unchanged, only errata). It is the standard
**incorporated by reference** into the U.S. DOJ ADA **Title II** web/mobile rule (89 FR 31320; RIN
1190-AA79; effective 24 June 2024) at 28 CFR Part 35, Subpart H. The rule's compliance **dates** were
**extended** by DOJ's April 2026 **Interim Final Rule** (FR Doc 2026-07663; 91 FR 20902; effective 20 April
2026; RIN 1190-AA82) to **26 April 2027** (public entity, total population ≥ 50,000) and **26 April 2028**
(total population < 50,000, or any special district government); the IFR changed only the dates, **not** the
WCAG 2.1 AA standard, and is *interim* (comments due 22 June 2026), so the dates may move again.

The model **proposes** WCAG 2.1 AA as the first profile's **technical target** because that is the standard
the DOJ Title II rule incorporates; proposing it **selects nothing** — a profile becomes an active basis only
on a **confirmed institutional selection** (the row above), and the model does **not** decide that any
institution or artifact is legally covered, which population tier applies, or which compliance date governs.
Those are the human/legal calls above.

**Optional forward target — WCAG 2.2 Level AA.** W3C Recommendation (originally 5 October 2023; current 12
December 2024; also approved as ISO/IEC 40500:2025). It **adds** nine success criteria over 2.1 and
**removes** 4.1.1 Parsing, and it does **not** deprecate or supersede 2.1. Because the newest W3C
Recommendation is **not** automatically the operative *legal* standard, WCAG 2.2 AA is offered as an
**optional forward target** an institution may adopt, **never** silently substituted for the 2.1
AA required target. A profile that names a forward target evaluates the delta as **advisory** unless a human
posture decision grounds it.

Evaluation material is separated from the target itself: **ACT Rules Format 1.1** (W3C Recommendation, 5
Feb 2026) formalizes machine-testable conditions and **ACT Rules** are explicitly *informative* ("not
required for determining conformance"); **WCAG-EM 2.0** (W3C Group Note, 23 Jul 2026) is the *human*
evaluation methodology; Techniques and Understanding are *informative*. The check set (§6) may be **informed
by** approved ACT rules; it is never authorized **by** them, and conformance is measured against the
success criteria a human evaluates, not against a technique or an ACT-rule pass.

## 5. Three evidence classes and the claim ceiling

Every observation this family produces falls into exactly one class, and the classes never collapse:

1. **Automated evidence** — a narrow, objectively observable condition a checker can decide reliably from
   the page source (§6, the `automated` rows).
2. **Assisted human review** — the harness collects evidence or points a reviewer at a spot, but **cannot
   decide** the result: whether alt text is a *meaningful* equivalent, whether a link's *purpose* is clear
   in context, whether captions are *accurate*. Recorded as a targeted question / routed finding.
3. **Human-reserved conformance** — the accessibility **verdict**, plus legal applicability, exception
   analysis, and the adequacy of any equivalent-access alternative. Reserved to
   `control:accessibility_rendered_review` and a `human_decision_trace`
   (`decision_type: accessibility_conformance`, `passed_by_human`, with an assistive-technology review).

**The claim ceiling.** A passing automated check may **close a selected mechanical finding** when it proves
that finding's **narrow** condition (e.g., a heading skip repaired, `lang` now declared, an equation image
replaced with live-text math) through a trusted recheck — this is the ordinary Polish `apply → recheck`
under an Authoring owner. It may **never** close, satisfy, or advance the accessibility **conformance**
decision: an Accessibility Readiness operation caps at `ready_for_human_review` and records
`control:accessibility_rendered_review` as `not_applicable`/prepared, exactly as the existing Polish proofs
already do. **No narrow result closes accessibility conformance** — not a passing automated check, and not a
**required assisted review** (a required assisted review is satisfied only by a human and remains
`awaiting_human`; automation prepares its evidence and never satisfies it). No output says "accessible,"
"WCAG/ADA compliant," or "screen-reader certified" ([`authority-model.md`](authority-model.md) §3).

## 6. The initial check set (source-level, and complete)

The first vertical inspects **page source** (Markdown/Quarto and the structural observation of it) — it does
**not** render, run assistive technology, or measure pixels. These are the **complete** initial set; **a
ninth check is not a feature but a wider claim, and it belongs in `policy:accessibility_readiness` before it
belongs in code** (the same discipline `policy:polish_format_consistency` applies to the sweep's finding
kinds). Each check states the exact thing a **pass does not prove**.

| # | Condition (source-level) | Basis (WCAG SC) | Observation input | Class | Recheck can prove the narrow repair? | A pass does **NOT** prove |
|---|---|---|---|---|---|---|
| 1 | Page declares a title (front-matter `title` or exactly one non-empty H1) | 2.4.2 | headings / front matter | automated | yes | that the title is *descriptive* |
| 2 | Document language is declared (page front matter → project config → the technology's implicit default; §6a) | 3.1.1 | front matter / project config / technology semantics | automated | yes | that the declared language is *correct*, or per-passage language |
| 3 | Exactly one **effective** H1; no skipped heading levels (the effective spine includes a title the technology renders as the H1; §6a) | 1.3.1 / 2.4.6 | `headings[{level}]` + front matter | automated | yes | logical reading order, or that headings are *meaningful* |
| 4 | Every **meaning-bearing** figure has a present, non-empty text alternative | 1.1.1 | `figures[{alt, meaning_bearing}]` | automated (presence) | yes (presence) | that the alternative is *adequate/meaningful* (→ assisted) |
| 5 | Mathematics is live text (MathML), not image-only | 1.1.1 / 1.3.1 | `math_rendering` | automated | yes | that the math is *verbalized correctly* by assistive tech |
| 6 | **Boundary safety:** no private/graded content in alt text or an `accessible_alternative` target | boundary invariant | `figures[].alt`, `accessible_alternative` (via `_boundary_terms`) | automated — **ERROR, not advisory** | yes | that the page is boundary-clean overall (§7) |
| 7 | Link text is discernible and non-generic (not empty, "click here", or a bare URL) | 2.4.4 | link text | **assisted** (automation gives heuristic evidence; link *purpose in context* is a human review) | presence/non-generic evidence only — the review is human | that link *purpose* is clear **in context** |
| 8 | **Media-review routing:** embedded audio/video carries a caption/transcript reference | 1.2.2 / 1.2.3 | media embeds | **assisted** (presence evidence) → **route to human** | presence evidence only — the review is human | that captions/transcripts *exist rendered*, are *accurate*, or are *synchronized* |

**Posture of the eight, once a target is selected.** Because the selected target (WCAG 2.1 AA) makes all eight
success criteria **required** and the human technical-target selection **grounds** that posture (§3), checks
**1–5** are `required` **automated** conditions (narrowly machine-evaluated), check **6** is a `required`
boundary **ERROR**, and checks **7–8** are `required` **assisted** reviews — required, but satisfied only by a
human and recorded `awaiting_human` (`evidence_class: assisted`, `satisfied_by: human`; posture is independent
of who may satisfy it, §3). **Link purpose in context (7) and media caption/transcript adequacy (8) are
assisted reviews**: automation prepares evidence and never decides them, and neither closes conformance.

**Deliberately excluded from the source-level set** (routed to the rendered human + assistive-technology
review, not asserted here): color-contrast ratios (1.4.3/1.4.11) and use-of-color (1.4.1) — they require the
**rendered** artifact and resolved colors, which page source does not carry; and data-table header
*semantics* beyond syntactic presence — a Markdown table's header row is nearly always syntactically present,
so a source-level check would be low-signal. These are **not** silent omissions: an operation records that
they were **not evaluated at source level** and belong to the human-reserved rendered review.

## 6a. Technology-aware source semantics (the check set is unchanged; how the source is *read* is not)

A profile is keyed by artifact type + **technology** + surface + target (§3), so an observation must read the
source **as the named technology defines it**. Reading Quarto source as though it were plain Markdown reports
defects the rendered artifact does not have — and Real Pilot 1 showed exactly that: 76 of 77 required
automated findings on a real public course were artifacts of technology-blind reading, not defects. Honouring
the technology **adds no check, posture, evidence class, `satisfied_by`, severity, or claim**; the set stays
closed at eight (§6) and every non-claim stands. It changes only what the source is observed to *express* —
an observation still judges nothing.

For **`technology: markdown_quarto`**, three semantics apply:

1. **A front-matter `title` renders the document H1.** Quarto emits the declared title as `<h1 class="title">`,
   so the title **contributes the effective H1** that check 3 counts. Without this, the very title source that
   *satisfies* check 1 makes check 3 report "found 0" on a well-formed page — two checks contradicting each
   other on the same front matter. A page carrying a front-matter title **and** its own markdown H1 still has
   two effective H1s and is still reported: the correction removes the false positive without suppressing the
   genuine defect.
2. **Language resolves page → project → technology default.** A `lang` in page front matter or in the project
   configuration is an **explicit declaration** and conforms. Falling through to the technology's implicit
   render-time default is a different thing: it is **one project-level question** — *is the implicit default
   the right document language, and should it be declared explicitly?* — recorded **once, scoped to the
   inspected corpus, naming the affected pages**, never as one defect per page. A technology that supplies no
   implicit default leaves the condition a genuine per-page defect, as before.
3. **Code the technology renders as a literal example is not page content.** Fenced blocks were already
   excluded; **inline code spans are too**. A course site that *teaches* the markup shows `![](figure.png)` and
   `[click here](target.qmd)` in running prose; observing them manufactures a figure and a link the rendered
   page does not have. (Backtick spans are CommonMark, not a Quarto extension, so this holds for any
   Markdown-family technology.)

An **unmodelled** technology gets **no** implicit semantics: nothing is synthesized, nothing is assumed to be
supplied at render, and the source is read literally. Conservative by construction — a technology this model
has not described may not have behaviour inferred for it.

**Where this lives.** These are semantics of the *technology*, universal across every course whose pages match
it (§3), not a course's own conventions and not a per-profile posture. They are therefore stated **here and in
`policy:accessibility_readiness`**, and the analyzer honours the technology the pinned profile **already
names** — exactly as the closed check-id set and the finding-class routing are doctrine-owned constants the
analyzer implements. The profile record's decision-bearing content (its checks, postures, evidence classes,
`satisfied_by`, targets, conformance ceiling, inherited controls) is **untouched**, so a correction here does
**not** move the profile version and does **not** invalidate the recorded human technical-target selection
that activates it (§§3–4, and the `profile_version` binding of
[`contract:artifact_accessibility_activation_decision`](../contracts/accessibility/artifact_accessibility_activation_decision.yml)).
A change that *did* alter the profile's check declarations would move the version and would require a **fresh
human selection** before the profile could be treated as active again.

## 7. Boundary safety — accessibility is never a boundary override

Check 6 is an **error**, not an advisory finding, and it is a **boundary** claim, not an accessibility one:
an alt text or an "accessible alternative" that names or points to private/graded/LMS content is a leak, and
**a leak is a stop-and-flag event** ([`OPERATING_RULES.md`](../OPERATING_RULES.md) §6,
[`boundary-model.md`](boundary-model.md)). It is detected only by importing the shared boundary core
`_boundary_terms` (`PRIVATE_PATHS` + `HIGH_CONFIDENCE_LEAKS`), the single source of truth
`surface_decision()` uses — and that function **deliberately never consults an accessibility need**:
nothing moves private/LMS material to a public surface "for accessibility." The finding traces to
`control:boundary_public_private_lms`, and no accessibility posture, profile, or forward target can weaken
it.

## 8. Source and profile freshness (reuse of reinspection principles)

Four freshness/status kinds are kept **distinct** and never collapsed into one status:

| Kind | Question | Mechanism (reused) |
|---|---|---|
| **Source freshness** | is our record of the external standard/law current? | a small versioned **accessibility source register** with a `maintenance_state` ∈ `active · superseded · watch_only · review_required`, an official-source identity, a retrieval/verification date, a source digest, supersession refs, and a changelog |
| **Control/profile freshness** | has a governing control or the selected profile *version* moved? | the existing five-state plan classification: `current · superseded · tampered · malformed · unsupported` ([`reinspection-model.md`](reinspection-model.md) §2) |
| **Artifact findings** | what did an inspection observe about a page? | the `polish_findings_ledger` dispositions |
| **Conformance** | is it conformant? | human-reserved `control:accessibility_rendered_review` (§5) |

**The required update behavior** maps directly onto the existing machinery and **does not weaken the
moved-plan guard**: when an official source or the selected target changes, the affected source-register
entry (and any profile pinned to it) becomes **`review_required`**; existing prose and controls are **not
silently rewritten**; a human reviews the delta and **selects/approves a new version**; **prior inspection
evidence remains historical** and untouched; and an affected **read-only** operation is carried forward by a
**reinspection** — a new operation identity that pins the current controls/profiles/source register,
re-reads the live artifact basis, runs the ordinary analyzer, and links back to the historical run without
writing into it. A **prior human answer carries as binding only when its complete authority basis still
holds** — including every control the run exercised **at the same ref *and* version** and the source-register
entry at the same version — otherwise it is preserved as historical context and the question is reopened
([`reinspection-model.md`](reinspection-model.md) §5). Only read-only inspections are carried forward; the
drift guard still refuses to resume any operation against a moved plan. The Handbook stays
**non-authoritative** and grounds nothing here.

## 9. Global non-claims

This family, in whole or in part, **never** asserts: WCAG / ADA / Section 508 / Section 504 conformance;
that an institution or artifact is legally covered; that a population tier or compliance date applies; that a
§35.201-type exception, undue-burden, or fundamental-alteration limit applies; that an equivalent-access
alternative is adequate; a rendered or assistive-technology verdict; or release/publication readiness. A
clean inspection is **evidence that prepares a human decision** ([`OPERATING_RULES.md`](../OPERATING_RULES.md)
§9); it is never certification. Legal, institutional, and conformance determinations remain human-reserved
([`authority-model.md`](authority-model.md) §3).

## 10. Validation obligations (for the implementation tranche)

The implementation tranche must validate the analyzer the way the FC family is validated
([`format-consistency-model.md`](format-consistency-model.md) §13, `validate_v3_format_consistency.py`),
adding no fourth proof:

- **Synthetic fixtures** — a new `examples/accessibility_readiness_fixtures/` corpus of **inert, synthetic**
  pages: a clean page producing **zero** findings, plus one **bad** page per check each carrying a single
  intended defect (`bad_for` / `expect_error_contains`), including the boundary-leak error case. These
  mirror the existing `examples/accessibility_fixtures/` `public_page` records (`headings`, `math_rendering`,
  `figures[{alt, meaning_bearing}]`, `accessible_alternative`, `tables`).
- **Live vs cold** — one **real** acceptance course (the Integral Transforms public notes, whose artifact
  root is a sibling tree **outside the repo**) exercised **live** when present and **skipped in a cold
  export**, where only the synthetic corpus runs — exactly the FC family's live/cold split. The real course
  is named for the future acceptance run; **it is not accessed in this modeling tranche.**
- **Zero-write proof** — every fixture run hashes the tracked tree (and any real artifact root) **before and
  after** and fails on any byte drift: *we intended not to write* and *we did not write* are separate claims,
  and the read-only inspection must evidence the second (`_assert_course_untouched`, as Course Review does).
- **Identity + suite** — keep the **1:1:1 registry↔record↔executable** identity for the new check(s) and the
  analyzer, and add the new validator to the **obligation-driven** (never count-driven) canonical suite.

## 11. What the implementation tranche adds (the pointer)

A later mission implements the vertical by creating, together and in one place (so the registry — and thus
the resolver's available index — is touched **once**, when there is runnable behavior to back it):

- `controls/policy/accessibility_readiness.yml` (`policy_control`) **+ its registry entry**;
- a read-only runbook `runbooks/polish/polish_accessibility_readiness.yml` (`purpose: polish`, lane-less, **no
  writable scope**), reusing the FC read-only inspection entry-type pattern;
- the analyzer source reusing `polish_page_anatomy` extraction and importing `_boundary_terms`, plus the new
  `template_kind: artifact_accessibility_profile` and its first instance (public Markdown/Quarto course pages,
  WCAG 2.1 AA);
- the source register (§8) and the check(s) for the §6 set, each `also_checked_by`/traced without emitting a
  rival `accessibility_report`;
- `scripts/validate_v3_accessibility_readiness.py` + the `examples/accessibility_readiness_fixtures/` corpus;
- a **non-authoritative** Handbook behavior page, added only after implementation.

This model and the Tranche 1 discovery report are the design that mission points to; it restates none of it.

## 12. Decisions: required before implementation vs human-reserved

Two kinds of decision gate this vertical, and they must not be confused.

**Required before the implementation tranche can build** — a finite set of human **selection / policy**
inputs, none of which the model makes for itself, and none of which decide coverage, conformance, or law:

- **the confirmed institutional target selection** — WCAG 2.1 AA as the selected target, and whether WCAG
  2.2 AA is additionally adopted as a forward target; this turns the *proposed* first-profile target of
  §§3–4 into a *confirmed selection*;
- **the required-vs-advisory posture policy** — which §6 checks the institution grounds as `required` within
  the selected target (the posture inputs of §3), recorded outside the profile;
- **confirmation of the first artifact type, technology, and surface** — public Markdown/Quarto course pages,
  `public` surface;
- **any institutional accessibility policy** to encode as a source-register entry (§8).

Supplying these unblocks the implementation tranche (§11) and nothing more.

**Human-reserved, and never resolved by implementation** — a standing set no check, profile, or report may
close; the model **prepares** each and stops:

- **legal applicability** — whether the institution/artifact is legally covered, which population tier
  applies, which compliance date governs, and whether a §35.201-type exception, undue-burden, or
  fundamental-alteration limit applies (§9);
- **the accessibility conformance verdict** — reserved to `control:accessibility_rendered_review`, requiring
  **both** a human review **and** an assistive-technology review;
- **reviewer determinations the automation only prepares** — whether an alt text is a meaningful equivalent,
  whether a link's purpose is clear in context, whether captions are accurate, and whether an
  equivalent-access alternative is adequate (the *assisted* class of §5).

The first set is finite and unblocks build; the second is standing and is never unblocked. A confirmed
institutional **selection** (first set) remains distinct from **legal applicability** (second set): selecting
a target adopts a standard; it does not decide that the law requires it — and neither decides conformance.

## 13. Boundaries honored

Adds **no** owner, lane, run purpose, lifecycle verb, readiness ladder, `gate_status`, proof,
legal-applicability decision, or conformance verdict. Does **not** broaden the resolver (no registry change),
build a renderer, or read course/private/assessment/LMS/v2 material — only repository governance records and
inert synthetic fixtures were consulted. The conformance verdict stays human-reserved in
`control:accessibility_rendered_review`. **One line:** a read-only Polish inspection that prepares
source-level accessibility **evidence** for existing public course pages, reuses the accessibility, boundary,
reinspection, and Polish substrate rather than forking it, and leaves every conformance, legal, and
institutional call to a human.
