# Course Draft kernel v0.2 — curriculum-agent-v3

> The NORMAL course-production path, corrected. Course Draft kernel v0.2 was decided by Matt Hester
> in-session on 2026-08-05 (decision_source: `explicit_decision_in_session`, recorded at
> [`../decisions/authoring/course_draft_kernel_v02.yml`](../decisions/authoring/course_draft_kernel_v02.yml)).
> It is a production-model correction of Course Production, not a profile-name swap: the path returns to
> the successful v2 division of labor. Read
> [`course-production-model.md`](course-production-model.md) for the AW-2 grant machinery this
> supersedes on the normal path — AW-2's records, ledgers, and receipts remain valid history and its
> `produce` seam remains for the synthetic regression fixtures.

> **Current standing selection (2026-12-12).** New plans resolve from
> [`course_draft_current_default.yml`](../decisions/authoring/course_draft_current_default.yml) at the
> immutable epoch
> [`course_draft_default_epoch.2026-12-12.yml`](../decisions/authoring/course_draft_default_epoch.2026-12-12.yml):
> the site presentation `template_profile:site_layout_course_family_sections_quiet_math_standing_v2` **0.8.0** and the
> instructional baseline `control_profile:course_draft_baseline` **0.2.0**. A plan resolved under the earlier
> 2026-09-10 epoch keeps that epoch's presentation, 0.6.0. Course identity is selected
> separately per plan and is never a standing default. The available explicit alternatives — including
> the earlier sectioned layouts and the two-credit hybrid baseline — are catalogued in
> [`production-profiles.md`](production-profiles.md).

## 1. The division of labor

- **The model authors** complete, flexibly structured QMD lesson pages and their assets, in the
  operating session, from the approved plan.
- **Structured records govern** the syllabus-derived plan (`contract:course_draft_plan`), the profiles,
  the sources, the target, the approval (`contract:course_draft_approval`), the manifest
  (`contract:course_draft_bundle`), the receipts, and the provenance.
- **The harness constrains, validates, observes, stages, and renders** those pages — and must NOT
  reconstruct substantive teaching prose through one-flat-field-per-heading templates. Staged pages are
  **byte-preserved**: hash-verified against the manifest, grammar-scanned, copied, and re-hashed, never
  flattened or rebuilt.

The old flat compiler (`_authoring_runtime._page_text`) is preserved only for explicitly synthetic
regression fixtures. A real-course plan selecting the generated-draft control profile
(`control_profile:authoring_weekly_course_page_v3_generated_draft`) or the synthetic parity anatomy
(`template_profile:page_anatomy_rich_course_notes_labs`) refuses before any target or lifecycle-state
mutation.

## 2. The base case: a syllabus in, one question out

The ordinary case begins with a **syllabus**, normally for a three-credit college course. The syllabus
determines the actual course — unit count, calendar, topics, outcomes, delivery pattern, labs/projects,
source needs, and appropriate adjustments — and the plan binds it by sha256 so a plan can never silently
drift from the syllabus it derives from.

**Since 2026-09-27 the ordinary entry is a saved reading of that syllabus** (section 13): the session saves
one reading of the syllabus first, a starting configuration is chosen for the course, and
`authoring_cli.py offering-plan-request` derives the complete plan request from them, which the plan then
binds. A plan written directly, without that binding, is still the compatible route for every earlier
plan and the custom route when no starting configuration fits; it resolves exactly as described below.

When the plan's syllabus facts support the base case, two standing selections resolve automatically from
the owner-decision record, without the user choosing profile ids:

- the standing **site presentation**: `template_profile:site_layout_course_family_sections_quiet_math_standing_v2@0.8.0`
  (2026-12-12 epoch). Standing defaults are versioned, so this names whichever profile the CURRENT
  epoch selects; a plan re-measures the epoch it actually resolved from, and the earlier selections —
  `site_layout_course_family_sections_quiet_math_standing@0.6.0` (2026-09-10),
  `site_layout_course_family_sections@0.4.0` (2026-08-09), `site_layout_course_family_live@0.3.0`
  (2026-08-08) and `site_layout_course_site_standard@0.2.0` —
  stay active and keep resolving for the plans that recorded them;
- the standing **instructional baseline**: `control_profile:course_draft_baseline@0.2.0`.

Both remain overridable through the resolved plan, every resolution says whether it was a standing
default or a plan override, and the scoped supersession of the ratified `C_no_default` posture extends
exactly this far: the Course Draft kernel's own plan resolution, and nowhere else.

**The plan's top-level keys are closed (2026-12-12).** A plan with a top-level key that the plan grammar does not
name, for example a hand-added `note:`, is refused by `draft-plan` and by every later step, and the refusal names the
key. A key that begins with `_` is a session note and is ignored. Plans the kernel writes are unaffected.

## 3. One meaningful authorization

`authoring_cli.py draft-plan` resolves the plan and emits a **plain-language approval summary** — course
shape, unit plan, site presentation, production targets, adjustments with reasons, source and
student-access posture, target, local-preview intent, and the no-publication ceiling — ending in exactly
one question:

> Approve this Course draft plan and create the local draft and preview?

That one approval covers **charter confirmation, local draft generation, internal checking and repair,
and a disabled-execution local render**. After the human answers affirmatively, **`authoring_cli.py
draft-approve` records the decision already given** — it serializes the response, the approver's
identity, the date, and the plan/summary digests, validates the result against the approval contract,
and writes the digest-scoped immutable `approval.<digest>.yml`. The interface **never decides,
infers, mints, or auto-confirms** an approval: any response other than the exact affirmative refuses
and writes nothing. The approval record binds the resolved plan by canonical digest, the shown
summary by name and byte digest (`summary_ref` + `summary_sha256`), the target root, and the
`local_draft_and_preview` scope, and it distinguishes the human **approver** from the interface that
**recorded** the decision. The harness never decides an approval: `_course_draft.py` loads, measures,
records what a human already decided, and refuses; the template the plan step emits is refused as an
approval until a human decision fills it.

**Declining creates no approval, no production, and no lifecycle state.** The plan step's assessment
packet — the resolved plan, the plain-language summary, and the unfilled template, all under
digest-scoped immutable names that are never overwritten — remains in the session-owned input root as
inert working files; it authorizes nothing.

No user is asked to edit YAML, run PowerShell, propagate digests, sign an unsigned grant, invoke
finalize.py, perform a separate dry run, approve rendering separately, or interpret ledger state. The
hand-authored unsigned-grant/finalize ceremony is **retired from the normal Course Draft path**;
existing grants, receipts, and exercised ledger state remain valid historical records, byte-identical,
and the legacy AW-2 `produce` seam refuses ordinary selection at both the resolver and the CLI unless
a synthetic-fixture scope is explicitly declared.

## 4. The instructional baseline: semantic obligations, visible adjustments

`control_profile:course_draft_baseline` states what an ordinary instructional unit of a standard
three-credit course carries — as **semantic teaching obligations**, not a rigid H2 label list:

- approximately **2,400–4,800 substantive prose words**;
- normally **2–5 meaning-bearing visuals** or representations;
- **at least one complete worked example**, normally two including a transfer example;
- meaningful orientation/question and motivation; outcomes; vocabulary where needed; developed
  conceptual exposition with nested structure; examples, misconception treatment, and low-stakes
  practice; source/read-further guidance; and forward or lateral course navigation.

Obligations are verified through the bundle manifest's `role_evidence` anchors against the staged
bytes — **structurally**: every anchor is a meaningful bounded span (length and word floors), anchors
are pairwise distinct across roles, an anchor must sit in the page's prose (a code fence evidences
nothing), worked examples count by the distinct parsed sections their anchors land in, an ordinary
substantial unit shows nested conceptual development (an approved exception covers genuinely shorter
formats), and only non-decorative assets with a stated instructional purpose count toward the visual
baseline. **These checks measure structural completeness and extent, never pedagogical quality or
correctness** — whether the teaching under the anchors is any good stays entirely with the human.

Recognized modifiers adjust the ranges **visibly, with a recorded reason**, and compose
**deterministically and order-free**: a range field declared by several modifiers resolves to the
intersection of their declared ranges — identical in every declaration order — and a genuinely
conflicting (empty) intersection refuses. There are **no fallback ranges in code**: every range lives
on the selected profile record, validated as numeric, ordered, nonnegative, and bounded, and a
baseline missing its recorded ranges refuses by name. `course.credits` and
`syllabus_facts.credit_hours` must agree numerically end to end; a genuinely **two-credit
hybrid/studio course explicitly selects `control_profile:course_draft_baseline_two_credit_hybrid`**
(never a standing default), whose own recorded ranges carry the hybrid scale. Orientation, exam,
review, bridge, and capstone units may differ when the plan records why. **Silent weakening is
refused at plan resolution.**

These are **production-scope targets, not correctness or release claims**, and nothing invites filler
to satisfy length. The kernel enforces them at the production seam — output below its approved scope
refuses before promotion (the *repair* is the operating session revising the bundle and retrying
under the same approval; the harness itself only measures and refuses), and is never reported as a
clean complete Course Draft — while the observed-evidence measurement doctrine (density/extent/visual
sufficiency advisory, never gating) stays exactly as ratified. The baseline deliberately selects
**no page anatomy**: it is not evaluable for ordinary weekly production and never enters the weekly
family-fit or page-construction menus, so the ratified weekly composition family is untouched.

## 5. The site presentation: a real, versioned successor

The line runs `site_layout_quarto_public_course@0.1.0` (skeletal, still active for the synthetic paths)
→ `site_layout_course_site_standard@0.2.0` → `site_layout_course_family_live@0.3.0` →
`site_layout_course_family_sections@0.4.0`, each a SUCCESSOR rather than a supersession: every earlier
record stays active and byte-unchanged, so a plan that pinned one still resolves and stages exactly
what it did. A fifth record, `site_layout_course_family_sections_quiet_math@0.5.0`, continues the same
line — 0.4.0 adopted unchanged except for one stylesheet line that suppresses the inline-formula
scrollbar chrome — reached only by an explicit `site_presentation` override, because it names no
epoch back; and a sixth, `site_layout_course_family_sections_quiet_math_standing@0.6.0`, re-issues
it unchanged with the two-way binding to the 2026-09-10 epoch that made it the standing default.
A seventh, `site_layout_course_family_sections_quiet_math_standing_v2@0.8.0`, is 0.6.0 with neutral wording only:
the family label reads "Governed Courseware live course-site family", and its stylesheet carries 0.6.0's rules byte for
byte under a neutral header comment. The 2026-12-12 epoch made it the standing default, and 0.6.0 stays active for
every plan that recorded the 2026-09-10 epoch.
The current standing selection **materially and deterministically** shapes the emitted
bytes: the repository-owned stylesheet (pinned by content hash and verified at
staging and at rerender), typography and spacing, navbar/sidebar behavior, a substantive landing page
(hero, outcomes, how-the-course-runs, start-here), schedule and resources pages, the footer, course
navigation, and responsive behavior. Sections are **conditional on the artifact families actually
present**: a course with no lab family gets no Labs navigation section and no empty Labs scaffold —
in `_quarto.yml`, in the staged tree, and in the rendered site.

**Benchmark correspondence (recorded honestly).** The profile was originally composed from this
repository's own records without opening any published site. During corrective mission 002
(2026-08-06) the published `statistical-inference` course repository was surveyed **read-only, for
site layout, navigation, visual density, page structure, and CSS/presentation conventions only** — no
course prose, examples, data, or assessments were read or carried over. Against that benchmark, this
profile **adopts** these stable conventions: the `cosmo` base theme with one repository-owned CSS
layer; a dark, pinned navbar; a floating sidebar with per-unit links; right-hand page TOCs; an
"LMS remains authoritative" note on schedule/footer surfaces; central `assets/figures/` with
`../assets/figures/` references and universal fig-alt text; a notes hub (`notes/index.qmd`) doubling
as the sidebar section root; a schedule page whose table links each unit's note; and source-relative
`.qmd` internal links. It **intentionally differs** in: a serif body stack (the benchmark uses Inter);
no logo asset and a text-based hero (the benchmark uses an image hero with `pagetitle`); a flat unit
list rather than Part-grouped sidebar sections; no code chunks on generated shell pages; a single
resources page rather than a three-page resources hub; and no per-page machine front-matter
vocabulary (Course Draft pages are complete markdown documents without front matter). **No visual
parity with the benchmark is claimed or demonstrated** — the correspondence above is structural
convention only, and the materiality of profile selection is proven by the validator's synthetic
rendered fixture (a different presentation materially changes the emitted `_quarto.yml`, navigation,
CSS binding, landing structure, and conditional supporting pages).

## 6. The bundle: the real production input

`contract:course_draft_bundle` binds complete model-authored QMD pages and local assets to the approved
plan by digest. The kernel, before the target boundary: verifies every hash (a mismatch is refused,
never re-hashed into agreement); enforces the closed destination vocabulary and path safety on **both
sides** — sources resolve under the input root, and destinations, which are joined onto the approved
target root and written, refuse any traversing, absolute, drive-qualified, or UNC form (a unit id may
not claim a compiler-owned route either); reconciles pages and assets two-way and sweeps the bundle
root for unaccounted files; requires alt text and captions; admits H2/H3+ structure, math, tables,
callouts, plain fenced code blocks (their contents exempt from the raw-markup scan, so ordinary
tag-shaped code output does not refuse a page), HTTPS source links, and internal links; and refuses
front matter, shortcodes/includes/filters, raw HTML, execution enablement in any form,
reference-style links/images and autolinks (Pandoc would resolve those at render time, unmeasured),
remote embedded assets, active or entity-encoded SVG content, private/graded content, and
machine/governance terminology. Code execution stays disabled end to end: the emitted project config
disables it and the render runs `--no-execute`.

Every asset also states its **instructional purpose**; an asset declared `decorative: true` stages but
never counts toward the meaning-bearing visual baseline. The plan's **source posture is structured
evidence**, not titles: each open source records a stable id, title, author/organization, role, access
status, an HTTPS URL when it claims openness, and a licence with its verification status and date.
**Lesson pages may link externally only what the posture approves**: every external HTTPS destination
in a page's prose must correspond to a declared source under one canonicalization rule (lowercase
scheme/host, default port and trailing slash stripped, fragment dropped; a source covers its own
sub-pages at `/` boundaries). A new external source — including one a revision introduces — is a
source-posture change and takes a revised plan and fresh approval; URLs inside fenced code are shown
code and evidence nothing.
Generated resource pages link what has a link; an unverified source is shown with an honest
"availability and licence not yet confirmed" qualification — visible in the approval summary's
"Qualifications and unresolved items" section, approvable by the human, and **never restated as
verified, open, or release-ready**. Final rights and release decisions stay human-reserved. (The student-wording
presentations of 2026-09-29 state access and licence separately instead, so a source whose access was checked and
whose licence is only stated says exactly that; section 13.)

The **generated shell pages and the emitted `_quarto.yml`** pass the same Course Draft-safe grammar
before Quarto ever sees them: shortcodes/includes, HTML comments, executable cells, reference-style
links, autolinks, images (a shell embeds nothing), line-anchored Quarto directive keys (multiline
field injection), raw HTML, and tree-escaping link targets all refuse. The plan strings the shells
interpolate — course title/id/patterns/delivery, term, intent (which sits inside the hero's bracketed
span), audience, constraints, unit titles and topics, outcomes, source titles/authors/roles and
their **URLs** (link targets: https-only, no space/bracket/parenthesis), the supplements note, and
the calendar dates (plain `YYYY-MM-DD`) — are measured for the same classes at plan resolution, so a
hostile field fails before the human is even asked to approve; the compose-time scans then re-check
every finished page as defense in depth. Since 2026-12-15 `draft-plan` also composes these pages in memory and holds
them to every compose-time scan, the private and graded wording included: a plan whose constraints name due dates,
rubrics or answer keys is refused there, before anyone is asked to approve it, with the page, the plan field and the
words named. What still waits for `draft-produce` is the check that no page names the approver, and every check of the
finished draft as a whole. Since 2026-12-16 a unit or lab title may use "Solutions:" for the subject, as in "Solutions:
Concentration" (CD73, CL20). The scans set aside that exact title, wherever a page prints it, and only when it goes on
in words and names nothing an answer key is written for. "Solutions: 42", "Solutions: Practice Problems", "Solution:",
"Worked solutions" and "Answer key" still refuse, and so does a sentence that runs the title into "is" or "=". Since 2026-12-12 the shell-page directive scan matches case exactly, as
Quarto reads its keys, so a prose line such as "Include: goggles" is no longer refused, while a real `include:` line
still is. The render check reads `_quarto.yml`'s keys, at every depth and without regard to case, and never its
values: a site title or footer containing "profile:" or "filters:" is no longer refused, and `Filters:` as a key
refuses.

## 7. The integrated local preview

A successful Course Draft run **includes** a bounded local Quarto render — it is part of the approved
operation, not a successor needing another approval. The render writes only the draft tree's `_site`
output and private render evidence, staging its working copy inside the draft's own private state (no
session-scratch copy is required merely because Course Draft produced the source). `draft-render`
re-renders a produced draft under its unchanged approval: it re-measures the target boundary (no
publication surface, no accepted or public course tree, no overlap with this repository), recognizes
the **genuine** production receipt (schema, the recorded `course_root`, the source digest, the
private-records digest, and the attempt history's recorded receipt hash) and verifies source/profile
correspondence; a fabricated receipt, an edited private record, a moved tree, or a drifted source
refuses.

**Bounds on Quarto (2026-12-12).** A local preview render that runs past 30 minutes, or a Quarto version check that
runs past 60 seconds, is stopped, with every process it started, and refused by name; the existing preview, if any, is
left untouched. Quarto's messages are read as UTF-8, so accented text in an error reads correctly in a Windows
console.

## 8. Retries are technical; approvals are decisions

Production **stages the complete draft in an owned same-volume staging directory, validates it there,
and promotes it atomically** — so a failed attempt before promotion removes only its own staging,
leaves no draft tree, and stays retryable under the unchanged approval. A successful matching rerun is
**recognized idempotently** — nothing is re-staged and no second authorization is spent, and
recognition verifies the private governed records (the approved-plan and approval copies, the
observations, the per-unit records) as well as the public source.

The same unchanged approval also covers, deterministically:

- **Revision** (`draft-revise`): a complete revised bundle — revised prose, examples, visuals,
  tables, navigation details — is staged, fully validated, and swapped in atomically; the displaced
  good tree is retained as rollback state until the swap succeeds, and the superseded receipt is
  preserved inside the new tree as recorded lineage (`revision_seq` / `revision_of`). A revision
  rewrites the receipt, and with it the canonical authority binding every later rerender rests on,
  so it runs **only from the bound canonical authority source**: a copied or relocated packet may
  not be revised into the record and cannot re-home the binding on itself. That check runs **before
  any write** — before restoration, transaction recovery, dangling settlement, or staging
  reclamation — so a cloned packet cannot buy even a recovery write; it refuses with the target, the
  displaced tree, the ledger, the transaction state, and the locks byte-identical. The binding is
  read from **whichever tree actually holds the governed draft**: the target normally, and — after a
  revision interrupted between its two moves, which leaves no target at all — the displaced tree
  beside it, link-swept before a byte of it is read. A missing target is therefore not an excuse to
  skip the check, and there is no state in which a clone can buy a restoration.
- **Exact recovery**: if the draft tree is lost, the same inputs reconstruct it under the old
  approval **only when the rebuild verifies byte-identical in its source tree and private governed
  records** (source and private-record digests equal to the recorded ones); a materially different
  rebuild refuses and takes a revised plan and fresh approval. Three files sit honestly outside the
  byte-identity guarantee, exactly as they sit outside the digests: the receipt (its `produced_on`
  stamp is the recovery run's), the render evidence (rewritten by every render), and — for a draft
  that had been revised — the preserved receipt-lineage archive, whose bytes died with the lost tree
  and were already hash-recorded by their own produced events.
- **Terminal settlement**: after a hard interruption, the next invocation reclaims stale owned
  staging, restores a displaced good tree from an interrupted swap, re-verifies a completed
  tree whose terminal history event was never recorded, and settles the history — recording what
  already happened, deciding nothing.
- **Rerender** (`draft-render`): a **governed attempt** under the per-approval lock. The **live
  recorded approval is the authority, and only from where it actually lives** — the production
  receipt binds the *canonical authority source* (the input-root identity plus the exact approval,
  resolved-plan, and summary filenames), and a rerender must resolve to precisely that. A copied or
  relocated packet does not qualify, so a stale clone cannot stand in for a canonical record that has
  since been revoked; the draft's frozen copy is historical evidence and creates no authority at all
  (editing it changes nothing but the refusal). The binding is **not self-certifying**: the receipt
  sits inside the draft tree, so its bytes are corroborated against the produced event's
  `receipt_sha256` in the hash-chained history *before* its `authority_source` is believed — an
  edited receipt cannot re-point the canonical source, and that refusal lands before the substituted
  authority is measured and before recovery is allowed to write. The live record must validate, be unrevoked, agree
  with the frozen copy and the produced history on approval id, plan digest, target, human
  attribution, course, scope, and the summary binding — and its **live resolved plan is parsed and
  digested**, refusing if it no longer equals the approval's plan digest. That plan is opened **only
  as the regular file at its permitted path**: the exact name the canonical authority source records,
  beside the live approval, with no symbolic link or junction at that name or on the way to it. A
  link there is refused under the lock whatever it points at, a byte-identical copy behind it
  included, and nothing behind it is opened; this holds for every plan, bound to a saved syllabus
  reading or not (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001). The tree's `_site` and
  render evidence are verified against the **binding the latest production or rerender event
  recorded**; a preview mutated outside the lifecycle refuses for human inspection.

  The staged site is **scanned before it replaces the previous good preview**. The swap itself is two
  renames, so it is bracketed by an **owned transaction marker** written atomically before the first
  and removed after the last, with deterministic draft-private staged and displaced-preview paths.
  That is what makes recovery real rather than best-effort: **when a process is actually killed
  mid-swap, no `except`/`finally` block runs**, and the next invocation still explains the state from
  disk alone — it takes the right lock from the draft's frozen identity (no `_site` needed), verifies
  the canonical live authority *first*, and only then settles an already-promoted preview, restores
  the previous good preview, removes the remnants of a recovery whose terminal is already recorded,
  or refuses **STOP AND FLAG** when the state is not uniquely explainable.
  It never follows, removes, or overwrites an unowned or link-backed tree, and a prior good preview
  is preserved whenever promotion did not complete.

  **Drive's ReadOnly attribute** (CURR-STUDIO-THREE-STEPS-V01-001): on Windows, when a revision moves
  the earlier draft aside, or a rerender the earlier `_site`, and that rename fails on a root carrying
  the ReadOnly attribute Google Drive stamps on synced folders, the kernel clears the attribute on that
  root alone, verifies it, retries the rename once, and puts the attribute back after a failed retry
  (refusing) or once a rollback brings the tree back, as the Assessment Draft kernel does
  (`docs/assessment-draft-model.md`).

  **Recovery is itself interruptible, and the kernel does not pretend otherwise.** It records its
  terminal before it removes the remnants, so a death *between those two steps* leaves a valid
  terminal with the marker still standing and no unsettled attempt. Earlier kernels called that
  impossible and refused; it is in fact lifecycle-produced. The next invocation recognizes it —
  demanding exactly one rerender-mode attempt and exactly one `rerendered` terminal for the run, and
  exact agreement among the marker, the recorded terminal, the standing `_site`, and the standing
  render evidence — and settles it by **cleanup alone**, appending nothing a second time. So the
  recovery seam is idempotent under repeated interruption. A run with no terminal, several, a
  duplicated or foreign mix, or any digest disagreement still refuses **STOP AND FLAG** with nothing
  removed.

  **When a rerender fails and its rollback fails too (2026-12-12).** A rerender moves the earlier preview aside
  before it promotes the new one. If the render fails and the earlier preview cannot be moved back, the run refuses
  **STOP AND FLAG** and removes nothing. The refusal names where the earlier preview is kept (under the draft's
  `_state/course_draft/`, as `previous-site`) and the rerender transaction marker. To recover, a person moves the kept
  preview back to the draft's `_site`, then deletes the marker. Until then every rerender of that draft stops and
  flags.

A **material change** to the syllabus interpretation, source posture, instructional baseline, site
profile (each selected profile record is digest-bound into the plan), unit plan, or target refuses
with `MATERIAL DRIFT` at every seam and requires a revised plan and fresh approval. Under the
per-approval lock, **production and revision** re-measure the complete approved input world from
fresh reads — plan, approval, summary, syllabus, bundle, decision record, profile records,
stylesheet, and target lineage; a **rerender** re-measures
what exists at its seam — the tree (swept for links before any read), its receipt against the
recorded history, its source and private-record digests, the pinned site profile, the staged
stylesheet, the `_site`/evidence binding of the latest recorded render, and the **live approval
record** from the session input root.

A rerender terminates in history (`rerendered` on success, `attempt_failed` otherwise), so a changed
`_site` can never exist without its history event.

The per-approval attempt history (the **harness repository's**
`_state/course_draft/approval_exercises/<approval_id>.yml` — not the draft tree's; hash-chained at
ledger version 0.4.0, lock-serialized, atomic whole-file replacement, governed by
`check:course_draft_runtime_records`) is implementation evidence: corrupt or foreign-version history
is reported and left byte-identical, never repaired or normalized, and no user is asked to interpret
it. One honest manual step exists in the crash story: a dead run's **lock file** is never
auto-released — a human reads the holder information it records and deletes it.

## 9. Public/private separation

Student-visible QMD, staged SVG figures, and rendered pages carry **none** of: AW-2, grant or ledger
identifiers, hashes or `_state` paths, `model_drafted_under_grant`, grantor/approver names, receipt
terminology, or internal candidate/governance explanations (`check:course_draft_public_separation`, a
closed identifier- and phrase-shaped vocabulary scanned over source and rendered output alike, raw,
normalized, and emphasis-stripped so markdown or entity splitting cannot hide a term a student still
reads whole). Human-readable "draft" labeling
is acceptable and used. Complete provenance — the approved plan, the approval record, per-unit
measurements, observations, the run report, and the receipt with the honest
`model_drafted_under_approved_plan` label — lives in the draft's own private `_state/course_draft/`
sidecars.

## 9b. What a fresh approval can and cannot do (honest limitation, 2026-08-08)

A material change to the syllabus interpretation, source posture, instructional baseline, site
presentation, course identity, unit plan, or target refuses as `MATERIAL DRIFT` and takes a revised plan
and a **fresh human approval**. That much works, and this kernel will create the newly approved plan
**at a new target**.

What it will **not** do yet is replace an existing governed draft **at the same target**. `draft-produce`
refuses a target that belongs to another approval, and `draft-revise` admits only the unchanged original
plan and approval. **Governed same-target material-plan succession is not implemented and refuses.** A
fresh approval is therefore *necessary but not presently sufficient* to replace a draft in place.

No operator is ever told to delete the target by hand, and no path here deletes or overwrites one; that
would discard a governed tree outside the lifecycle that owns it. What remains available under the
existing approval is unchanged-plan content revision, rerender, exact recovery of a lost tree, and
deterministic interruption settlement. Choosing how to proceed when a materially changed plan needs an
occupied target is a human decision.

## 10. What does NOT exist

- **No apply, no promotion, no publication, no deployment, no release, no LMS path.** The approval's
  `grants_no_authority` block signs all of it false, plus correctness acceptance, accessibility
  sign-off, rights determination, and private-assessment access.
- **No approval minting.** The harness loads, measures, and refuses;
  `validate_v3_course_draft.py` discharges the absence of a deciding path by source inspection.
- **No lab/workshop production.** A plan naming that family stops at
  `needs_owner_decision_unhomed_artifact_family` and raises `lab_workshop_page_family_is_unhomed`,
  exactly as everywhere else. The one narrow exception is the exact family `instructional_labs` (public,
  ungraded instructional labs; section 12), activated for ordinary Course Draft plans on 2026-09-26 by Matt
  Hester's owner record; each real course that declares it still takes its own plan and its one approval.
- **No flat rebuilding of authored prose**, and no student-visible governance vocabulary.

## 11. The claim ceiling

Approval attribution is policy-attributed, not cryptographic identity authentication. The attempt
history is local single-operator evidence, not tamper-proof storage. Production-scope verification is a
completeness rule against the approved plan — never a claim that the draft is correct, pedagogically
adequate, accessible, rights-clean, or releasable. Those judgments, and every publication decision,
remain human-reserved, and no record this path writes calls anything release-ready.

## 12. Public instructional labs (proposed 2026-09-25, activated 2026-09-26)

Mission CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-001 added the family `instructional_labs`, for public,
ungraded learning activities, demonstrations, practice, and reproducible student work, owned by Authoring. It is
described in [`course-draft-instructional-labs.md`](course-draft-instructional-labs.md) and proposed in
[`course_draft_instructional_lab_v01_proposal.yml`](../decisions/authoring/course_draft_instructional_lab_v01_proposal.yml).
Matt Hester accepted the corrected design and activated the family for ordinary Course Draft plans on 2026-09-26 by
the owner record [`course_draft_instructional_lab_activation.yml`](../decisions/authoring/course_draft_instructional_lab_activation.yml).
In short:

- a plan declaring it resolves only under an admitting authority read from one of two fixed governed paths:
  the owner's activation (which has stood here since 2026-09-26 and is read first) or a synthetic evaluation
  authority (present only in disposable validation worlds, admitting only committed synthetic syllabi). With
  neither, a lab plan refuses before any write; an invalid owner record never falls through; and no flag or
  parameter relabels work as synthetic. The activation approves no plan: each real course still takes its own
  plan and its one approval, and the evidence behind the family is synthetic;
- it supports a lab-led course (units are labs, with no notes wrapper) and a mixed course (selected notes units
  carry a companion lab), under the same plan, one approval, bundle, receipt, recognition, revision, recovery,
  and rerender; notes pages keep the notes baseline, and labs are measured against a candidate lab baseline;
- student downloads (`.R`, `.csv`, `.qmd`, `.tex`, `.bib`, text only) are bound by digest and size, copied to
  the preview as site resources, and never rendered or executed; the render stays `--no-execute`;
- every notes-only plan resolves, summarizes, approves, stages, recognizes, and rerenders exactly as before, and
  kernel, ledger, receipt, and transaction versions are unchanged.

## 13. The ordinary path from a saved syllabus reading (active since 2026-09-27)

Mission CURR-SYLLABUS-TO-PLAN-V01-001 built step 2 of the order Matt Hester adopted on 2026-09-26: one syllabus, read
once into a saved record, leading to one plan that binds it. Matt Hester accepted it on 2026-09-27 and activated it the
same day by the owner record
[`course_draft_offering_route_activation.yml`](../decisions/authoring/course_draft_offering_route_activation.yml), which
binds the proposal
[`course_draft_offering_route_v01_proposal.yml`](../decisions/authoring/course_draft_offering_route_v01_proposal.yml)
by path and digest (mission CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001). It is now the ordinary way a Course
Draft begins. It changes nothing for a plan without the binding, and the activation approves no plan and makes no
starting configuration a default: each real course still takes its own reading, its own configuration choice, its own
plan, and its own one approval.

1. **Save the reading first.** The session writes one course offering interpretation record
   (`contract:course_offering_interpretation`, grammar 0.2.0, scope `ordinary`) against the syllabus's text: its
   `.tex` when one exists, never a PDF (Matt's default (b)). Facts are quoted verbatim; readings name their basis;
   what the session cannot settle is a question. The record holds what the plan takes from the syllabus and from
   Matt's curation - identity, calendar, outcomes, audience, constraints, the unit plan (units, topics, exceptions,
   and which units carry labs and why), the sources with their access and licence status, the chosen starting
   configuration, and every adjustment - and never content: pages, lab text and downloads are authored per run.
   **Grammar 0.3.0, the syllabus start** (CURR-STUDIO-SYLLABUS-START-V01-001, under Matt's rulings CF3 and CF5 of
   2026-10-24): a syllabus in PDF, Word, TeX, Markdown or plain text is converted to text on the instructor's machine,
   and the record binds that converted text, with its converter and its output recorded in a `conversion` block;
   quotes are checked against it, and a PDF or Word file is never itself the evidence text. A reading's proposed
   answers are `proposal` entries, which are not values; each is disposed of by one decision, in the words the card
   showed, marked kept_as_proposed or changed_by_decider, before a plan request (an undisposed one blocks it as
   PROPOSAL_UNDISPOSED). The Studio Authoring Bridge's six syllabus-start operations make such a record from one
   consented reading (docs/studio-authoring-bridge-model.md, section 7i), in the course's plan folder the Studio
   chooses as the input root (RA4); records written by hand keep grammar 0.2.0 and the `.tex` rule.
2. **Matt's curation becomes decisions.** His choice of a starting configuration (with its reasons completed for
   this course), each adjustment to it, changes to the unit plan, and his answers to open questions are decision
   entries in his own words. A starting configuration (`starting_configurations/`,
   `contract:course_draft_starting_configuration`) is chosen for each course and is never a default (Matt's default
   (c)); the initial five are listed in [production-profiles.md](production-profiles.md).
3. **Check and derive.** `authoring_cli.py offering-check --record R --input-root I` runs the record check and says
   whether the route admits the record. `offering-plan-request --record R --run-choices C --input-root I` derives one
   complete plan request, with its private provenance beside it, from the record, its chosen configuration, and the
   run's own choices (the plan id, the target, and each lab's title, purpose, workload, setup, demonstration,
   files, and any adjusted lab targets with their reason), or refuses naming what is still open. It writes `<plan id>.yml` and `<plan id>.provenance.yml` into the
   input root and never overwrites a different request. With `--json`, a refusal of a blocked derivation also carries
   its blockers as structured codes, `{code, where}`, in the key `blockers` (since CURR-STUDIO-SYLLABUS-START-V01-001).
4. **One approval, unchanged.** `draft-plan`, `draft-approve` and `draft-produce` run exactly as before. The plan
   carries `offering_binding`, so the kernel re-derives what the plan takes from the record at resolution,
   production, revision and rerender, and refuses any drift or disagreement - an edited record, configuration,
   syllabus, route authority, or record-backed plan field, a malformed one included. Drift already present when an
   operation starts is refused before any write (at rerender, before the per-approval lock is taken). A change that
   lands while an operation runs is refused by the authoritative re-measurement under that lock, after only the lock
   file's own transient write and before any history, target, recovery or preview write; a rerender's path or
   authority refusals (a revoked or disagreeing approval, a linked plan artifact; section 8) are made there too.
   Restoring the exact bytes restores the operation. The one summary adds "Where each setting came from" (the
   syllabus with a short verbatim quote, a reading of it, the starting configuration, or Matt's decision), lists the
   syllabus material the draft does not produce and the open questions that do not block it, and still asks exactly
   one question. Since 2026-12-15, left-out requirements whose lines read the same take one line with their count ("4
   syllabus requirements"); a summary already written for the plan with one line for each is recognized as it stands
   and never rewritten.

**Where a real offering's records live (Matt's default (a)).** A private folder per course and term in the
instructor's own private storage, outside this repository (for example `<withheld>/offering-records/<course>/2026-fall/`),
holding the syllabus copy, the record's revisions, and the offering's plan request, resolved plan, summary and
approval records: the folder is that offering's input root. It is never a class folder (those are laid out for
upload to a learning management system), a course site, this repository, or any public output. No code depends on that folder.

**Student presentations (2026-09-29; neutral successors 2026-12-12).** Mission CURR-COURSE-DRAFT-PRESENTATION-V01-001 added two ways a
course can present itself to students, each through successor site presentations and starting configurations
([production-profiles.md](production-profiles.md), "Student presentations"): the *offering* presentation, for a course
taught in a real term, which words the delivery mode and dates the way people write them, states each source's
access and licence separately, and names no meeting days, times, or number or length of meetings on any page it
composes, because one course site can serve several sections that meet at different times (it says instead, in fixed
words, where a student's own section's meeting days and times are: the 0.7.0 record says that section's syllabus and
Blackboard, and its neutral successor of 2026-12-12 says "Your section's meeting days and times are in its syllabus
and in your course's learning management system."); and
the *course reference* presentation, for a course published as a maintained public reference, which prints no term,
term dates, meeting days or times, delivery mode or calendar year anywhere a student reads and says plainly that it is
a reference. Both declare Quarto's setting that holds a lesson page's contents rail open to the section level; on the
synthetic pages measured it changes nothing a reader sees (production-profiles.md says why). A saved reading selects
one by choosing a configuration (the 0.3.0 successors of P1 to P5, or the 0.2.0 reference variants of P1, P4 and P5,
which pin the neutral successors; the earlier 0.2.0 and reference 0.1.0 configurations still resolve); nothing selects
one by default. The plan keeps the record's calendar and meeting pattern either way, and the one
approval summary says which presentation the plan selects. Matt Hester accepted their design on 2026-09-29 and
returned them for one corrective (the offering's meeting details and the contents rail); the corrected records are in
this repository at the same versions. Every earlier presentation and configuration is unchanged, and the
lesson pages' browser tab titles still come from their file names.

**The plan-only route remains.** A plan written directly, without `offering_binding`, resolves exactly as before:
every historical plan does, and so does the custom route for a syllabus no starting configuration fits (design 6.7),
where each Course Draft slot is chosen explicitly with its reason.

**Syllabus shapes a reading can corroborate (amended 2026-12-12, decision D6).** A weight is bound to its own
component in a sentence or list ("Quizzes 20%"), and now also in a table with a header row that names one weight
column ("Category | Count | Weight"), as a decimal ("12.5%"), and with a short note in parentheses before its
connector ("Quizzes (drop 2): 15%"). A date is an ISO date or "Month D, YYYY", now also with a standard month
abbreviation ("Jan. 19, 2027"), and a day range within one month ("March 22-26, 2027") names its two endpoints. A
weekday before a range belongs to its first day, and both endpoints take the role cue before the range. A date with an
abbreviated month satisfies the Course Draft derivation but not the Assessment Program's own date rule, so an
Assessment Program derivation that has only such a passage for a term boundary or a no-class date blocks with that
reason. Still unsupported: a day inside a range, a range across months, a date without a year, and the weight shapes
the contract's `typed_rules.percent` lists. The contract
([`course_offering_interpretation.yml`](../contracts/shared/course_offering_interpretation.yml)) is the authority.

**Limits.** The evidence is synthetic, plus a read-only fit probe of three real syllabi reported in the mission's
return: real LaTeX text corroborates less than the synthetic fixtures do, so a real reading carries more of the instructor's
decisions. The activation approves no plan and writes no real record, and this repository ships no real offering
record: its exemplars are synthetic. At rerender the approved plan is opened only at its permitted path (section 8),
but that confinement is not claimed for every input artifact: the approval summary's read follows a link (a disclosed,
deferred hardening item), so a real offering keeps its input artifacts regular files.

**One line:** a syllabus becomes a governed plan; a human answers one plain-language question; the model
authors the lesson pages; the kernel verifies, stages byte-preserved, measures against the approved
scope, renders a local preview with execution disabled, and keeps every machine word out of the
student's sight — and nothing anywhere in the path can publish, deploy, or release a thing.
