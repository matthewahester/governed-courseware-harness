# Accessibility Readiness — `BEH-accessibility-readiness`

> Non-authoritative current-behavior note (`../README.md`). Machine-readable entry:
> `../reference/handbook.entries.yml` → `BEH-accessibility-readiness`.

A **read-only, source-level** accessibility inspection of existing **public Markdown/Quarto course pages**
against a selected, **active** artifact accessibility profile for a named WCAG technical target. It prepares
**evidence** and routes what it cannot settle to a human. It writes **no course file**, and it verifies that
fact by hashing every course artifact before the run and re-hashing after (`course_files_written` is always
empty). It is a **sibling** of Format and Course Consistency (`course-review.md`), not a scope of it: the same
Polish machinery, a different concern, its own doctrine control.

**It certifies nothing.** It caps at `ready_for_human_review`. The accessibility **conformance verdict** stays
where it already lives — the human-reserved `control:accessibility_rendered_review`, which requires **both** a
human review **and** an assistive-technology review — and this family only ever *prepares* it. No output says
"accessible", "WCAG/ADA compliant", or "screen-reader certified".

## Governing records

`docs/accessibility-readiness-model.md`; `controls/policy/accessibility_readiness.yml`;
`runbooks/polish/polish_accessibility_readiness.yml`;
`contracts/polish/polish_accessibility_readiness_operation.yml`,
`contracts/authoring/artifact_accessibility_profile.yml`,
`contracts/accessibility/artifact_accessibility_activation_decision.yml`,
`contracts/accessibility/accessibility_source_register.yml`;
`checks/polish/artifact_accessibility_profile.yml`.

## What an operator must supply

Two files, and nothing else:

1. **An operation request** (`contract:polish_accessibility_readiness_operation`, `entry_type:
   accessibility_readiness_operation`) naming: a **named human** authorization of kind
   `read_only_inspection`; the `artifact_root`; the `readable_scope` globs; the `excluded_paths` (which must
   *behaviourally* exclude every private marker, not merely omit it); `operation` with `purpose: polish`,
   `owner_lane: none`, `authorization_ceiling: diagnose`, `target_surface: private`; `analyzers:
   [source_accessibility]`; the `accessibility_profile` id; the `resolver_selection_request`;
   `permitted_checks`; and `inspection_depth` (`normal` | `detailed` | `audit`).
2. **A resolver selection request** pinning the runbook, the control profile, the selected controls, the
   exercised invariants, and the template-profile selection (`expected_kind:
   artifact_accessibility_profile`, `expected_surface: public`).

The entry type has **no** `writable_scope`, **no** `write_authorization_ref`, and **no**
`private_content_grants` field at all, so no edit to a request can turn an inspection into a writer. A request
carrying one is **refused**, not ignored.

## Two surfaces, declared separately

The operation's **output** surface is `private` — it writes findings and state under `_state/` only. The
surface it **inspects** is `public`, carried by the selected profile. For a **lane-less** run these are
**decoupled** (`docs/run-model.md` §§2,5): there is no owner, so there is no owner→surface binding to enforce,
and the write path stays closed regardless because the engine's owner-scope guard accepts only the two owner
lanes. The operator surface prints both, separately, so neither can be read as the other.

## Activation: a profile is a basis only under a recorded human selection

`lifecycle: active` grounds nothing on its own. The operation runs against a profile **only** when a
resolvable `activation_decision_ref` binds a recorded human **technical-target selection** to that profile's
**id and version**. A `proposed` profile is refused; a stale-version or wrong-target decision binds nothing.
That human selection is also what **grounds** the profile's `required` checks — an ungrounded required check is
evaluated at advisory and the downgrade recorded.

Kept separate, and decided by nobody here: **institutional policy** (whether the institution adopts the
target as binding) and **legal applicability** (coverage, population tier, compliance date, exceptions).

## The check set is closed at eight

`page_title_present`, `document_language_declared`, `heading_structure`,
`image_text_alternative_present`, `math_live_text`, `boundary_safety`, `link_text_discernible`,
`media_review_routing`. A ninth check is not a feature but a **wider claim**, and it belongs in
`policy:accessibility_readiness` before it belongs in a profile or in code.

Each check carries **three independent axes**: `posture` (whether the review must happen), `evidence_class`
(how evidence is produced), and `satisfied_by` (who may satisfy it). Posture is independent of
`satisfied_by`, so a **required assisted review stays required and is still satisfied only by a human**.

**Human-assisted items** — automation prepares their evidence and **never** satisfies them:

- `link_text_discernible` — whether a link's **purpose is clear in context**.
- `media_review_routing` — whether captions/transcripts **exist rendered, are accurate, or are synchronized**.

Each is raised as a targeted question against its finding, recorded `awaiting_human`.

**`boundary_safety` is a boundary claim, not an accessibility one.** Private/graded content named in a text
alternative or an accessible-alternative target is a **leak** and a stop-and-flag **ERROR**, detected only
through the shared boundary core and traced to `control:boundary_public_private_lms`. No accessibility
posture, profile, or forward target can weaken it: nothing moves private material to a public surface "for
accessibility".

**Not evaluated at source level**, and recorded as such rather than silently omitted: `contrast_minimum`,
`use_of_color`, `data_table_semantics` — all routed to the human-reserved rendered review.

## Technology-aware source semantics

The source is read **as the technology the pinned profile names defines it**
(`docs/accessibility-readiness-model.md` §6a). For `markdown_quarto`: a front-matter `title` renders the
document H1 and so contributes the **effective** H1; a document language resolves **page → project →
technology default**, and falling through to the implicit default is **one project-level review item** for the
corpus rather than a defect per page; and code the technology renders as a literal example — fenced blocks and
**inline code spans** alike — is not page content. An unmodelled technology gets **no** implicit semantics.
These add no check, posture, evidence class, or claim.

## Entry points

- **`open --spec <accessibility_readiness_operation.yml> --state <run>`** — `cmd_open` dispatches on the
  spec's `entry_type` to `_open_accessibility_readiness`, which prints the resolved runbook, the lane-less
  lane, both surfaces, the pinned profile and target, the human who activated it, the corpus size, the
  human-assisted items, the unevaluated conditions, the claim ceiling, and `artifact-write=NO`.
- **`inspect --state <run>`** — runs the read-only inspection and prints the findings.
- **`findings` / `questions` --state `<run>`** — the ordinary findings ledger
  (`ledger_mode: inspection`) and the assisted-review questions, recorded `awaiting_human`.
- **`answer`** is refused on this entry type: the adapter has no answer step, so `cmd_answer` exits 2 with a
  message naming the entry type (since 2026-12-12; before that it raised an `AttributeError`).
- **`show --state <run> --level normal|detailed|audit`** — the three presentations, rendered from the
  **adapter's** `decision_views` over one durable state. The CLI computes no view of its own.
- **`report --state <run>`** — the six-section run report.
- **`recheck --state <run>`** — read-only **re-inspection**: same analyzers, same corpus, proving the finding
  set is stable (no new, no duplicated ids). It certifies nothing and writes no course file.
- **`python scripts/polish_accessibility_readiness.py --spec <spec> --run <dir> [--report]`** — the same
  adapter driven directly, for validators and non-interactive use.
- **`python scripts/validate_v3_accessibility_readiness.py`** — the focused validator.

## The three presentations

One durable state, three levels, all from `decision_views`:

- **normal** — the decision summary: pages inspected, the pinned profile and target, whether the human
  selection grounded the required posture, findings by check, required-automated findings, boundary ERRORs,
  assisted reviews awaiting a human, posture downgrades, the unevaluated conditions, the conformance verdict
  as `ready_for_human_review`, `course_files_changed: 0`, and the next useful decision.
- **detailed** — one row per finding with `wcag_basis`, declared vs effective posture, the downgrade reason if
  any, `satisfied_by`, `claim_ceiling`, `non_claim`, disposition and message; plus the open questions.
- **audit** — per-file discovery hashes, the corpus digest, live course-source hashes, the pinned profile and
  activation, the technology and the semantics applied, the language resolution by scope, inherited vs
  exercised controls, the finding lifecycle, the authorization record, the session log, and a self-contained
  untouched-verification block (`write_path_present: false`, byte comparison, course git).

`inspection_depth` is a different axis: it governs how much per-page observation evidence is **retained**
(`audit`/`detailed` keep the fired detail and the conforming-check list — the preserved negative evidence;
`normal` keeps a count). All three presentations are produced regardless.

## Reads · writes · state effects

**Reads** the declared public corpus (globs minus exclusions, resolved inside `artifact_root`), the pinned
profile and its activation decision, the offline accessibility source register, the resolver request and
resolved plan, the spec's human-authorization block, and the course working tree's git HEAD/status (reported,
never touched).

**Writes** nothing to the course. Under `_state/<run>`: the Polish workspace
(`entry_type: accessibility_readiness_operation`, `governed_by policy:accessibility_readiness`), the findings
ledger in `inspection` mode, `observations/*.yml`, `evaluation_summary.yml`, `run_report.md`,
`check_result_trace.yml`, `human_decision_trace.yml`, and staged read-only `working/` copies of the corpus.

**State effects**: creates or refines findings keyed by a deterministic id, so re-inspection refines rather
than duplicates; raises one targeted question per assisted review; records one corpus-scoped
implicit-language-default item when the language falls through; preserves conforming and not-applicable
evaluations as negative evidence; records the standing human-reserved conformance-routing finding as
`deferred`. No course, proof, or release state transition is caused, and no certification is asserted.

## Checks

`check:artifact_accessibility_profile`, `check:accessibility_source_register`,
`check:accessibility_static_lint`, `check:polish_workspace_structure`, `check:polish_findings_ledger`,
`check:run_report_structure`. The register check is **invoked** and its **real verdict** traced — path
existence is not checker execution, and a missing or structurally invalid register can never receive an
unsupported `passed_automated`.

## Alternate (fail-closed) paths

- `preview` / `approve` / `apply` → `AccessibilityReadinessError` via `_refuse_write` (no lane writer, no
  writable scope, no write-authorization path). Repair is a **separate**, separately-authorized owner-scoped
  operation under `lane: authoring`, with its own preview, preview-bound approval, apply, and recheck.
- A spec carrying any forbidden field (`writable_scope`, `write_authorization_ref`, `write_authorized`,
  `repair_record`, `private_content_grants`, `proof_id`, `course_family_profile`, `activation_decision`,
  `profile_posture`, …) → refused, not ignored.
- `owner_lane` other than `none`, `target_surface` other than `private`, or an `authorization_ceiling` above
  `diagnose` → refused.
- `excluded_paths` that does not behaviourally exclude each private probe, or a `readable_scope` reaching a
  private or artifact-root-escaping path → refused.
- A `proposed` profile, a missing/unresolvable `activation_decision_ref`, an activation bound to a stale
  profile version, or one selecting a different technical target → refused; the profile is **not** active.
- A profile that is not an `artifact_accessibility_profile`, or whose surface is not `public` → refused; a
  selection for this kind cannot resolve the sibling page-anatomy kind.
- A private path or field name inside an observation → refused.
- Any course artifact changed or disappeared during the run → `_assert_course_untouched` raises.
- A boundary leak in a text alternative → a required **ERROR**, never advisory.
- An unknown analyzer, an unknown `inspection_depth`, or an unknown `--level` → refused.

## Known limitations

- **Source-level only. Evidence, not certification.** It renders nothing, runs no assistive technology, and
  measures no pixels. A clean inspection prepares a human decision; it never certifies one.
- The conformance verdict, legal applicability, exception analysis, and the adequacy of an equivalent-access
  alternative are **human-reserved** and are never resolved here.
- One analyzer exists (`source_accessibility`); one technology is modelled (`markdown_quarto`). Rendered HTML,
  PDF, and slide decks are separate technologies with their own profiles later, not a widened one.
- `math_live_text` fires only on an image carrying an explicit `.math`/`.equation` class. Across both real
  course pilots it had **no positive case**, and its `mathml_live_text` label describes LaTeX math markup in
  source rather than emitted MathML (Quarto typesets client-side). The **outcome** — math is live text, not an
  image — is sound; the label overstates the observation.
- Content-bearing **tables or statistical output presented as images** receive no routed review item: alt text
  is present so `image_text_alternative_present` is silent, no `.math` class is carried so `math_live_text` is
  silent, and `data_table_semantics` is excluded at source level for a reason that addresses Markdown tables
  rather than images. Whether such an alt text is an *adequate* equivalent therefore reaches no human through
  this operation. Widening that is a doctrine decision, not a patch.
- **No reinspection linkage** for this family in this tranche: a superseded plan is not carried forward, so a
  run whose pinned control or runbook version has moved is not resumable and a fresh operation identity is
  required.
- The Handbook is **non-authoritative** and grounds nothing.
