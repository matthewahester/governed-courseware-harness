# Provenance — curriculum-agent-v3 foundation skeleton

Every file in this root has an auditable v2 source + disposition, or is clearly v3-native. The
machine-readable version the bootstrap validator checks is [`provenance.v3.yml`](provenance.v3.yml).

> Historical tranche chronology. Earlier entries preserve the posture at the time each tranche was authored;
> current resolver/executor status is maintained in
> [`operational-migration-status.yml`](operational-migration-status.yml).

## Migration source

- **v2 frozen baseline:** the sibling `curriculum-agent-v2`, tag **`v2-frozen-baseline`**, commit
  **`8036db0`** — a **read-only migration source**. v3 does **not** depend on it for authority (this root
  is self-contained). The accepted inception package that governs this port lives at
  `curriculum-agent-v2/migration/` (`v3-foundation-decision-record.md`, `v3-foundation-blueprint.md`,
  `v3-foundation-records.md`, `v2-to-v3-disposition.yml`).
- **No wholesale copy.** v2's 16 controls / 35 contracts / 7 runbooks / 51 checks were **not** copied.
  Only what the accepted package requires for the foundation is ported or rewritten; the rest stay
  `reference_only` in the disposition manifest and are authored on obligation.

## Disposition of created files

| File | v2 source | Disposition |
|---|---|---|
| `OPERATING_RULES.md` | `OPERATING_RULES.md` | port_with_rewrite (folder → v3; `refine`/`refinement` removed; Polish writing-capable) |
| `README.md` | — | v3-native |
| `.gitignore` | — | v3-native |
| `docs/architecture.md` | `docs/architecture.md` | port_with_rewrite (two owners + Polish; no stale counts/chronology) |
| `docs/run-model.md` | `docs/run-model.md` | port_with_rewrite (two lanes; `purpose: polish`) |
| `docs/vocabulary.md` | `docs/vocabulary.md` | port_with_rewrite (retire `refine`/`refinement`; add Polish enums) |
| `docs/authority-model.md` | `docs/authority-model.md` | port_with_rewrite (add named private-content grant + Polish owner-scope) |
| `docs/polish-model.md` | `v3-foundation-blueprint.md` + `-records.md` | v3-native |
| `controls/policy/polish_change_envelope.yml` | `controls/policy/refinement_safe_change_envelope.yml` | port_with_rewrite |
| `controls/policy/polish_route_and_disposition.yml` | `controls/policy/refinement_route_back_required.yml` | port_with_rewrite |
| `contracts/polish/polish_workspace.yml` | `course_polish_plan` concept | port_with_rewrite |
| `contracts/polish/polish_findings_ledger.yml` | `contracts/refinement/refinement_review_report.yml` | port_with_rewrite |
| `contracts/polish/polish_change_batch.yml` | — | v3-native (the one new contract) |
| `runbooks/polish/polish_inspect.yml` | `runbooks/refinement/refinement_review.yml` | port_with_rewrite |
| `runbooks/polish/polish_repair_authoring.yml` | `runbooks/refinement/refinement_review.yml` (split) | port_with_rewrite |
| `runbooks/polish/polish_repair_assessment.yml` | `runbooks/refinement/refinement_review.yml` (split) | port_with_rewrite |
| `checks/bootstrap/foundation_integrity.yml` | — | v3-native |
| `registries/available_foundation.v3.yml` | — | v3-native (rebuilt, not copied) |
| `scripts/validate_v3_bootstrap.py` | — | v3-native (NOT v2's `validate_v2_integrity.py`, which was disposition `replace`) |
| `migration/provenance.v3.yml` | — | v3-native |
| `migration/PROVENANCE.md` | — | v3-native |

## Implemented vertical proof (2026-07-12)

**Proof 1 — bounded Authoring-owned public-course repair** is implemented under
`examples/polish_proofs/public_course_repair/` and driven by `scripts/validate_v3_proofs.py` +
`scripts/polish_engine.py`. It adds, by proof obligation: one Authoring artifact contract
(`contract:course_page_anatomy`), four executable evidence checks
(`check:template_conformance`, `check:polish_workspace_structure`, `check:polish_findings_ledger`,
`check:polish_change_batch`) with records + registry entries (the 1:1:1 identity now holds at five checks),
and synthetic fixtures + deterministically-produced records. Every file is covered in
[`provenance.v3.yml`](provenance.v3.yml). The checker set grew by **obligation**, not toward a target count.

## Tranche 1 — reporting / trace / state spine (2026-07-12)

Homed the shared reporting/trace/state spine so every active/pilot Polish operation is governed from v3:
`contract:run_report`, `contract:check_result_trace`, `contract:human_decision_trace` (contracts/shared/);
`check:run_report_structure`, `check:trace_evidence_structure`, `check:semantic_coverage` (records +
registry + executables; the 1:1:1 identity now holds at eight checks); `docs/trace-reporting.md` +
`docs/state-model.md`. Proof 1's produced records now include a governed six-section run report + a
check-result trace + a human-decision trace that pass their checks. The AP repair runbook is explicitly
deferred (`runnable: false`). `_state/polish/` is documented as the live-state location; `examples/**` stay
synthetic fixtures. All files are covered in [`provenance.v3.yml`](provenance.v3.yml).

## Tranche 2 — bounded run resolution + template-profile selection (2026-07-12)

Homed the bounded resolver so Proof 1's selection is resolver-produced, not hard-coded:
`contract:selected_control_set`, `contract:resolved_run_plan`, `contract:template_profile`,
`contract:template_profile_selection` (contracts/), the canonical `template_profiles/page_anatomy.public_course_page.yml`,
`check:template_profile_structure` + `check:run_resolution` (records + registry + executables;
`scripts/polish_resolver.py` is the deterministic resolver and the run_resolution executable), and
`docs/resolver-contract.md`. The bootstrap now indexes `template_profiles/`. The superseded
`page_anatomy_expectation.yml` fixture is retired in favour of the canonical template profile + a
`selection_request.yml`. `check:semantic_coverage` was hardened: it verifies B3's completion evidence
(records + registry + executable + produced plan) and enforces a **locked** new-operational-proof gate
that the resolver's existence does not lift. All files are covered in [`provenance.v3.yml`](provenance.v3.yml).

## Tranche 3 — invariant control floor + control-profile model (2026-07-12)

Homed the canonical invariant control floor every applicable run must resolve, and the control-profile
mechanism that packages invariant + swappable controls: five canonical invariant controls
(`control:boundary_public_private_lms`, `control:release_human_authority`,
`control:source_authority_classification`, `control:accessibility_rendered_review`,
`policy:narrative_charter_wins`, each `invariant: true`); the control-profile model
(`contract:control_profile`, the base profile `control_profile:base_invariant`,
`check:control_profile_structure` + `scripts/check_control_profile_structure.py`); a new
`control_profiles/` record family + registry section + bootstrap indexing; and bounded resolver support
(`expand_profile` in `scripts/polish_resolver.py`) that expands the requested profile's inheritance chain
into the pinned floor, add/tighten-only and authority-safe. The four **document-level invariants**
(no self-escalation; sources are evidence, not authority; checks are evidence, not certification;
human-reserved authority cannot be lowered) are **preserved as document rules** and cited by the base
profile's `requires_doc_rule` — not minted as fake control ids. `docs/control-floor.md` carries the model.
Proof 1 now resolves the base invariant profile into a 5-control floor (boundary EXERCISED; release/source/
accessibility/narrative honest `not_applicable`) merged with its 2 operation controls, shown in its run
report; the resolver's self-test fails closed on a missing invariant, removal through inheritance, a
weakened boundary, settings overriding a control, a lowered human-reserved authority, and a bypass of the
base profile. `check:semantic_coverage` now records **runtime safety and migration closure on separate
axes** — Intake, Authoring, Assessment Production, and Release Review are runtime-safe yet
`migration_closure: required`. The new-operational-proof gate stays **locked**. All files are covered in
[`provenance.v3.yml`](provenance.v3.yml).

## Tranche 4A — Intake front door + source-authority + instruction-integrity (2026-07-15)

Gave v3 a self-contained semantic home for **Intake** and the **source/security** obligations it depends on,
with **execution deferred**. Five intake contracts (`contract:course_brief`, `contract:course_charter`,
`contract:derived_course_model`, `contract:production_strategy`, `contract:source_authority_map` under
`contracts/intake/`); the front-door runbook `runbook:intake:intake_diagnose` — a **complete, resolvable
canonical specification** that is **`runnable: false`** until a separately authorized Intake executor exists;
four obligation-driven read-only checks with executables + synthetic fixtures — `check:course_brief_structure`
(intake structure), `check:derived_model_charter_consistency` (narrative-wins reconciliation),
`check:source_authority_map_structure` (source-map safety, under `checks/source/`), and
`check:instruction_integrity_scan` (poisoned-input/state refusal, under `checks/security/`); and two doctrine
docs `docs/intake-model.md` + `docs/security-model.md`. The synthetic corpora live under
`examples/intake_fixtures/` and `examples/security_fixtures/` (a minimal set — **no wholesale port** of the v2
fixture corpus). The 1:1:1 identity holds at **15 checks**. Every intake runbook reference resolves to a v3
canonical record. **Diagnosis is not production**: intake creates no course page, assessment item, render, or
public artifact, and production stays blocked until human confirmation. `check:semantic_coverage` now marks
**intake, source-authority semantics, and instruction integrity complete for migration closure** (backed by
real records/executables/fixtures), keeps the broader **Authoring module required** for closure, asserts the
intake runbook is non-runnable, and keeps the new-operational-proof gate **locked**. All files are covered in
[`provenance.v3.yml`](provenance.v3.yml).

## Tranche 4B1 — Authoring shell + public-outline structural foundation (2026-07-15)

Homed the public-course STRUCTURAL Authoring foundation + the public assessment-outline seam, with execution
DEFERRED. Four Authoring contracts (`contract:course_site_shell`, `contract:course_navigation`,
`contract:public_syllabus_stub`, `contract:assessment_plan_public_outline`); two controls
(`control:course_site_family_profile` a course_profile, `control:assessment_before_lessons` an
assessment_control); two Authoring runbooks (`runbook:authoring:author_course_shell`,
`runbook:authoring:author_public_assessment_outline`) — complete, resolvable canonical SPECIFICATIONS that
are **`runnable: false`** + `deferred_reason` + `blocked_on` until a separately authorized Authoring executor
exists, and are **rejected by the resolver** if selected; two template profiles extending the governed model
(`template_profile:site_layout_quarto_public_course`, `template_profile:assessment_layout_continuous_practice_exams`);
four obligation-driven read-only checks (`check:course_shell_structure`, `check:public_boundary_scan`,
`check:public_assessment_outline_structure`, `check:accessibility_static_lint`) with executables + synthetic
fixtures; and `docs/authoring-model.md`. `check:template_profile_structure` was extended to reject a template
claiming authority and an assessment-layout carrying private item content. The 1:1:1 identity holds at **19
checks**. The shell is structure/layout only (no lessons); the public syllabus never self-seals; the public
outline is Authoring-owned shape-only (a later AP planning input); assessment structure precedes broad lessons
without authorizing AP; template profiles grant no authority. `check:semantic_coverage` marks the
`authoring_shell_and_outline` structural slice **complete for migration closure** (backing + non-runnability
verified) while keeping the **week/page/visual family + the Authoring executor required for Tranche 4B2**; AP,
Release Review, and every new Polish proof stay **locked**. All files are covered in
[`provenance.v3.yml`](provenance.v3.yml).

## Tranche 4B2a — Authoring week / page / visual core (2026-07-15)

Homed the CORE week-plan -> visual-plan -> public-page chain, execution DEFERRED. Three contracts
(`contract:week_plan`, `contract:visual_plan`, `contract:public_course_page`); two pedagogy controls
(`control:worked_examples_cognitive_load`, `control:multiple_representations_visual_reasoning`, both
`pedagogy_pattern`, advisory/reviewer); the `runbook:authoring:author_week_slice` — a complete, resolvable
canonical SPECIFICATION that is **`runnable: false`** + `deferred_reason` + `blocked_on` and is **rejected by
the resolver** if selected; four obligation-driven checks with executables + synthetic fixtures —
`check:week_plan_structure`, `check:visual_plan_structure`, `check:public_page_structure` (all **blocking**),
and `check:week_visual_links` (**warn-only**, exits 0 even on drift); and `docs/authoring-week-visual-model.md`.
The 1:1:1 identity holds at **23 checks**. The public page **REUSES** the existing governed page anatomy
`template_profile:page_anatomy_public_course_page` (no duplicate profile, no new authority layer);
`check:public_boundary_scan` was extended to scan `public_course_page`.

Severity preserved exactly from v2: structural completeness gates the ARTIFACT (a malformed week plan,
not_needed-without-rationale, a required visual with no plan ref, missing anatomy/source-basis/nonvisual-alt,
image-only math) while a visual reconciliation/quality concern (week<->visual<->page drift,
`source_without_output`) is **advisory and never a release gate**. `check:semantic_coverage` now separates:
`authoring_week_page_visual_core` **complete** for migration closure (backing + non-runnability verified);
`authoring_advanced_visual_and_reports` (stats visual-argument density + executable-claims + full-course
visual summary) **required for Tranche 4B2b**; and `authoring_and_intake_executors` **runtime-deferred,
`migration_closure: not_required`** — an executor is a runtime concern, not a semantic-migration blocker. AP,
Release Review, and every new operational proof stay **locked**. All files are covered in
[`provenance.v3.yml`](provenance.v3.yml).

## What is deferred (not created here)

**Proof 2** (private-assessment repair, under a named private-content grant) and **Proof 3**
(discovery-only iteration); the full Author / AP module groundwork; any production generator, resolver,
renderer, or delivery runtime; and any obligation-driven checkers beyond those the implemented proof
requires. These are later, separately-authorized missions — recorded as `reference_only` /
`port_with_rewrite (on obligation)` in `curriculum-agent-v2/migration/v2-to-v3-disposition.yml`.

## Tranche 6 — Format and Course Consistency Polish tool family (2026-07-18)

The first reusable **Polish tool family**, and the first *implemented* one: a read-only, profile-driven
inspection capability whose first analyzer is **page anatomy**. v3-native throughout — there is no v2
source for it, because v2 had no course-family profile concept and no analyzer layer.

**Four layers, never collapsed:** artifact extraction → structural observation → profile evaluation →
Polish findings and questions (`scripts/polish_page_anatomy.py`, `scripts/polish_profile_eval.py`,
`scripts/polish_format_consistency.py`). The engine is course-agnostic and says so executably
(`family_specific_tokens()` returns the course-family terms found in a module claiming to be generic; the
focused validator asserts it is empty for all three, with a positive control proving the detector works).

**New canonical records:** one policy control (`policy:polish_format_consistency`), one proof-neutral
runbook (`runbook:polish:polish_format_consistency` — no `proof_pilot`, so it adds no operational proof and
does not touch the frozen three-proof ceiling), three contracts
(`contract:polish_structural_observation`, `contract:course_family_page_profile`,
`contract:polish_format_consistency_operation`), one executable checker
(`check:course_family_page_profile`), and two course-family template profiles under the new
`template_kind: course_family_page_anatomy`. **The 1:1:1 identity now holds at 52 checks** (52 registry
check entries == 52 check records == 52 distinct executables, 0 descriptive_only).

`contract:course_family_page_profile` **extends** the existing template/profile architecture rather than
forking a parallel one: a course-family profile is an ordinary canonical `template_profile`, in the same
registry, pinned by the same bounded resolver, selected through the same
`contract:template_profile_selection`. The separate `template_kind` makes a selection asking for a
course-family profile structurally unable to resolve the generic page profile, and vice versa.

**Authority posture.** A profile packages expectations and confers nothing — enforced statically by
`check:course_family_page_profile` and again at runtime by
`polish_profile_eval.profile_authority_escalations` before any evaluation runs. A `required` expectation is
blocking only when grounded in an inherited control the run actually pins, or an active human-approved
profile; otherwise the engine downgrades it to advisory and records why. The engine owns the outcome type
and the finding class; a profile may tune severity only, downward, within a per-kind ceiling.

**Shared-runtime changes (additive, backwards-compatible).** `polish_workbench.py` gained
`finalize_corpus_inspection` (the multi-artifact generalisation of `finalize_inspection`, which is
unchanged and still used by every existing operation), `corpus_digest`, `refresh_finding_evidence`,
`mark_findings_not_reproduced`, and an optional `template_kind` selector on `resolve_plan` /
`reresolve_and_verify` (previously the first pinned profile, unconditionally). Runtime purity is unchanged.
`polish_cli.py` gained a third entry-type branch in `_scenario_of` and a spec-dispatching `open`.

**The read-only entry type has no write path at all** — no `writable_scope` field, no
`write_authorization_ref`, no `write_authorized`; the spec validator rejects any of them, and
`preview`/`approve`/`apply` fail closed. Repairing a finding remains a separate, separately-authorized
owner-scoped operation. The live-Apply and preview-bound-authorization infrastructure is untouched.

**First real instance:** `template_profile:course_family_page_anatomy_reading_guide_unit_note`
(status `proposed`), validated by a real read-only run over the 15 public Integral Transforms lesson notes
— 2 variants recognized, 1 intentional orientation-unit exception, 1 probable preferred-label
inconsistency, 1 unresolved family decision recorded as a targeted question (not answered), 0 false
missing-H1 findings, 0 false generic-vocabulary findings, and 0 course writes (the course tree was verified
byte-identical before and after). A deliberately opposite synthetic contrast family proves the same
analyzer evaluates materially different page families through profile data alone.

**Validation:** `scripts/validate_v3_format_consistency.py` (15 positive + 18 negative cases) and
`scripts/check_course_family_page_profile.py --self-test` (27 bad fixtures, each carrying one intended
governance defect and each rejected for that defect's own reason). All files are covered in [`provenance.v3.yml`](provenance.v3.yml).

## Assessment Draft kernel v0.1 (2026-08-10, CURR-ASSESSMENT-DRAFT-KERNEL-V01-001)

The first NORMAL Assessment Draft workflow, additive beside the AP private-drafts core and the
synthetic-only review renderer (both byte-behaviorally unchanged). A colloquial assessment request
and public course sources resolve into a governed, digest-bound plan; standing defaults (the
course-handout appearance and the per-family document structure) resolve from an immutable
owner-decision epoch through a mutable selector, Course Draft style; the instructor reads ONE
plain-language summary and answers ONE question ("Approve this Assessment draft plan and create
the private PDF preview?"); and the kernel composes the model-authored key-free nested content
through a closed XeLaTeX/Times New Roman course-handout mapping (measured from the Spring 2026
MATH 21003 midterm review PDF — layout, typography, hierarchy, spacing, and page-composition
evidence only), compiles under the no-install posture, screens the rendered text, reconciles
position-mark layout evidence, and promotes the private draft atomically. Same-plan revision and
rerender reuse the one approval (two-move swaps, transaction-marked preview replacement, last good
PDF preserved); a material plan change refuses as MATERIAL DRIFT; a lost tree reconstructs only
byte-exactly. The structured source ports and reconciles the safe nested content approach of the
uncommitted student-document candidate (branch claude/curr-ap-student-documents-001): the closed
block grammar, the constrained mathematics translator with its spelling-run refusal, the rendered
position-mark evidence, and the line-break-collapsed rendered-text re-screening — while the figure
model is NEW (hash-bound local PNG/JPEG/PDF/SVG with a required student-facing description and a
closed SVG-subset translator; the old candidate had no external-asset surface at all). New records:
four contracts, one runbook, three checks with executables, five template profiles (one
assessment_pdf_style course-handout standard + four assessment_document_anatomy families), two
decision records (epoch + selector), the doctrine doc, two kernel modules, and the focused
validator (97 assertions). No key, scoring, secure-variant, student-final, delivery, LMS,
publication, or release capability exists on this path; ratification of the standing appearance
and every produced draft's review remain human-reserved.

### Corrective 002 (2026-08-10, CURR-ASSESSMENT-DRAFT-KERNEL-V01-CORRECTIVE-002)

Independent review of the v0.1 candidate named four commit blockers; all four are closed inside the
same uncommitted tranche, with negative controls.

1. **Public course sources are now byte-bound.** The plan previously described sources by title,
   role, and access while the contract claimed the source set was part of the material identity —
   nothing was actually bound or re-measured. Sources are now evidenced per access mode:
   `local_file` binds one safe relative file by SHA-256, and `local_manifest` binds a closed
   manifest whose own bytes are bound and whose listed files and digests are re-derived from it.
   Every read is link/junction swept on the unresolved path before resolution, resolves under the
   session input root, and is re-measured at plan time AND again under the approval lock before any
   target, ledger, staging, or recovery write. `public_url_reference` and `described_only` are
   labelled `unverified_reference`, shown to the human as unchecked, and may not carry a
   coverage_basis or outcome_basis role; at least one byte-bound alignment source is required.
   Traversal, absolute/UNC paths, missing files, manifest omission, duplicate ids, two entries
   bound to one file, hash drift in a file, in a manifest-listed file, and in the manifest itself
   all refuse. No network access was added and no real course material was read.
2. **Caller-supplied PDF figures are no longer admitted.** The kernel previously accepted an
   arbitrary PDF behind a header check and an active-content token blacklist, while stating it was
   not a PDF parser — which is not a static-picture boundary. `pdf` was removed from the admitted
   caller formats and the token screen deleted rather than extended. PNG and JPEG keep their size,
   dimension, hash, and safe-path controls; SVG keeps the closed subset and the kernel-owned
   deterministic SVG-to-PDF translation, so the only PDF reaching TeX is one this kernel generated.
   The quiz fixture's PDF diagram became an SVG; the two raw PDFs are retained as explicit refusal
   fixtures. No sanitizer, parser, rasterizer, or dependency was added.
3. **Renders are isolated and reproducibility evidence is honest.** `render_document` previously
   derived ONE content-keyed scratch path, deleted it, and compiled twice inside it — so two
   approvals with identical content could destroy each other's compile state, and the two-compile
   comparison measured nothing about path independence. Every compile now allocates its own
   directory through the shared scratch seam (mkdtemp + ownership marker); the two reproducibility
   compiles use two independent directories and are compared after one length-preserving
   trailer-identifier normalization; cleanup proves ownership (under the scratch root, marked, not
   link-backed) and any directory that cannot be proven and removed is named in the receipt and run
   report. `os.environ` is no longer mutated: the subprocess environment is built per invocation
   and passed explicitly, and the parent environment is byte-identical afterwards. A concurrent
   identical-render regression with separate targets proves both runs complete with intact targets
   and internally valid attempt histories.
4. **Student-visible response-space defects are closed.** A working area that directly follows its
   prompt rides in the same unbreakable unit; any other working area carries a compiler-generated
   label naming its question ("Work space for Question 6"). A rendered evidence rule refuses any
   page that would print nothing but the running footer, with a negative control. An item whose
   first block is a callout, figure, or table sets its number beside that block instead of stranding
   it above. The visual re-review additionally found and fixed a third defect: the per-item response
   policy appended the injected area to the item's intro, printing it above the lettered parts it
   served; it now follows the last part.

Also: the ordinary CLI leads with Assessment Draft and labels the two earlier paths as specialized
(their behavior is unchanged); `draft-approve` no longer prints the internal approval id; and a
normal-output scan covers every draft-* subcommand's output and help text for record ids, digests,
ledgers, YAML, and PowerShell. The focused validator grew from 104 to 153 assertions (AD19-AD24).

### Response-presentation v0.2 successor (2026-08-13, CURR-ASSESSMENT-DRAFT-RESPONSE-PRESENTATION-V02-001; corrective -002)

The first organic Assessment Draft run produced good scope, prose, examples, and length, but laid
a practice review out as though students would write in the margins, and its printed page never
showed the term the plan already carried. Additive successor records beside the untouched v0.1
bytes: `assessment_pdf_style.course_handout_standard_v2` (identical geometry and type; the title
becomes a centered course-label / assessment-title / term hierarchy built generically from the
plan's own fields), `assessment_document_anatomy.problem_set_v2` (separate-paper practice: compact
spacing, `declared_only`, work directed onto separate paper by one compiler-owned printed
instruction), and the 2026-08-13 epoch pairing them, with the mutable selector repointed. The
resolved plan gained `response.location` (`on_handout` / `separate_paper`) — WHERE the student
writes, distinct from the physical medium, never inferred from a title string, and material to
the plan identity; under separate paper no working area is laid out and an authored
`response_space` block refuses. The RESOLVED plan's response decisions, not the untouched anatomy
parameter, govern normalization, expected layout marks, recomposition, and package validation
(`effective_anatomy`). The corrective -002 pass closed three review findings: genuine historical
compatibility (a plan resolved under the recorded pre-v0.2 epoch keeps its location-free response
block, original digest, single-line title, and whole lifecycle under its unchanged approval — held
by a historical resolved-plan template generated with the committed v0.1 kernel — the v0.1
resolved-plan shape with exactly two environment-dependent profile digest fields completed from
the canonical records at test time — plus the proof that removing the
seam reproduces the MATERIAL DRIFT refusal), a complete approval summary (every unit, topic, and
outcome enumerated; the condensation that hid coverage behind "and N more" removed), and these
governed-record corrections themselves. The final closeout (-003) tightened historical
recognition to the exact epoch path-and-digest pair with independent filesystem corroboration in
the package check (forged, traversing, absolute, missing, link-backed, and byte-drifted epoch
claims all refuse, proven on disposable copies), and versioned the semantic records honestly:
the plan contract, plan-structure check, and normal runbook are 0.2.0, while the runtime
KERNEL_VERSION, ledger version and chain seed, runtime record shapes, and the interpretation of
existing approvals and receipts remain 0.1.0 — a backward-compatible semantic successor, not a
migration of historical plans. Anatomy and handout grammars grew CLOSED optional key
sets (`response_location`, `separate_paper_instruction_text`; `title_layout`) whose absence
resolves to the v0.1-preserving defaults, so every v0.1 record validates byte-identically.
Runtime and ledger record shapes and versions are unchanged; keys, scoring, secure variants,
student-final, delivery, LMS, publication, and release remain outside the path, and the one
approval question is unchanged.

### Drive-revision repair + concise-directions v0.3 (2026-08-14, CURR-ASSESSMENT-DRAFT-DRIVE-REVISION-AND-DIRECTIONS-007)

Two bounded corrections from the first real separate-paper review. FIRST, the observed Windows
failure: the Google Drive mirror stamps the ReadOnly attribute onto governed directories, and
`draft-revise`'s displacement rename (`os.replace(target, previous)`) failed with WinError 5 until
the attribute was cleared by hand. One assessment-owned governed-directory move seam
(`_move_governed_tree`) now carries the revision displacement, the rollback, and the
interrupted-revision restoration: the source is link/junction-swept and an existing destination
refuses BEFORE any attribute is touched; only the SOURCE ROOT's ReadOnly bit is ever cleared
(never a child, never recursively, never through a shell); the identical atomic rename is retried
exactly once; a retry that still fails restores the original attribute and refuses by name; a
permission failure on a root that does NOT carry the attribute is refused untouched rather than
reinterpreted; and wherever the tree comes to rest after a rollback or restoration, the ReadOnly
disposition it started with is put back, verified. A rollback that cannot complete is named
(`UNRESOLVED ROLLBACK`, its failed terminal saying so in ordinary meaning text) and the next
governed run settles it from disk. The shared `_authoring_runtime` replacement seam is untouched:
its blind retry model fits transient AV locks, not a persistent attribute, and changing it would
alter Course Draft promotion behavior. SECOND, the concise-directions successor: additive records
beside the untouched v0.1/v0.2 bytes — `assessment_document_anatomy.problem_set_v3` (the
compiler-owned instruction shortens to "Complete this review neatly on separate paper.", authored
directions held to ONE paragraph and 240 normalized visible characters) and the 2026-08-14 epoch
pairing it with the UNCHANGED v0.2 appearance, selector repointed, every earlier epoch retained.
The anatomy grammar grew two CLOSED optional keys (`directions_paragraph_limit`,
`directions_visible_char_limit`) whose absence resolves to the historical defaults (4 paragraphs,
2,400 normalized characters — provably identical accept/reject behavior, since the closed ASCII
student charset normalizes without expansion), so every v0.1 and v0.2 record validates
byte-identically, keeps its longer instruction, and re-resolves canonically unchanged at its
recorded digest — held in regression by the new portable v0.2 resolved-plan record
(`plan.problem_set.resolved_v02.template.yml`, digest-stable because every record it binds is
eol-pinned). Moving an existing plan to the new arrangement is a NEW plan identity and takes a
fresh approval. The focused validator grew by the AD55 move-seam battery (platform probe, injected
pre-fix control, root-only chmod proof, non-ReadOnly refusal, restore-on-retry-failure,
link/junction refusals, foreign-destination protection, real-attribute revise, between-moves
restoration, ReadOnly interrupted recovery) and the AD56 concise-directions battery, both also
runnable standalone via `--focus readonly-move` / `--focus concise-directions`. Runtime and
ledger versions, record shapes, and every existing approval's interpretation are unchanged.

### Independent-review corrective (2026-08-15, CURR-ASSESSMENT-DRAFT-DRIVE-REVISION-AND-DIRECTIONS-CORRECTIVE-008)

Three review blockers closed on the uncommitted 007 candidate, its good work retained. FIRST,
displaced-tree ownership: the settlement branch that faced a corroborated target beside a
displaced-previous tree deleted that tree on the target's corroboration alone, which would have
destroyed a foreign directory merely carrying the reserved sibling name. Removal now requires the
whole recorded lineage — target receipt and latest produced event agreeing on `revision_of`, a
link-free displaced tree whose receipt hashes to exactly that digest, that digest recorded as a
receipt by an earlier produced event of the same approval, and receipt agreement on approval id,
plan digest, and target root — with every other shape a STOP AND FLAG that changes no attribute
and moves and removes nothing (the AD57 battery, including the test-local proof that the old rule
would have destroyed the foreign tree). SECOND, ledger compatibility: the two diagnostic event
fields the 007 candidate minted (`displaced_root_readonly_cleared`, `rollback_unresolved`) were
removed without replacement; the evidence lives in the seam's returned move evidence and
validator output, the unresolved-rollback terminal says what happened in its ordinary meaning
text, settlement continues to decide from disk state alone, and a source-level regression proves
neither key can enter an appended event. THIRD, the temporary AD54 skip was withdrawn:
registries/expected_skips.v3.yml is byte-identical to HEAD again, and the v0.3 cross-config
portability case now EXECUTES in both candidate states — real-repository checkout-index when the
record is tracked, an exact-bytes/exact-rule disposable mini-repository when it is not — proving
identical bytes and SHA-256 either way, with the unpinned negative control retained. The repair
was additionally exercised end to end on the actual Drive-mirrored filesystem against a wholly
synthetic disposable root, and the candidate's own ignored `_state/` and `scripts/__pycache__/`
residue was inventoried, link-swept, and removed after validation.

## Assessment Program kernel v0.1 — RATIFIED normal whole-course path (built 2026-08-16/17, ratified 2026-08-18)

The course-program Assessment Production workflow: one official syllabus in, one plain-language
approval question out, and — after a named human answers it — every approved student-facing draft
produced privately through the established Assessment Draft path. Built as candidate work under
mission CURR-ASSESSMENT-PROGRAM-PRODUCTION-V01-001 and committed at `add017ef`, it was put to Matt
as an explicitly scoped question and RATIFIED: he answered "ratify" in-session on 2026-08-18, and
`decisions/assessment_production/assessment_program_kernel_v01.yml` is now his recorded owner
decision (`schema_type: assessment_program_owner_decision`, `decision_source:
explicit_decision_in_session`). What he ratified is what the path IS — the workflow, the
one-family/two-anatomy quiz-exam determination, the two profiles, the 2026-08-16 epoch and its
selector, the marker-based completion declaration, and validity's labelled non-performance. What he
deliberately did NOT authorize: integration, any real-course run, treating the synthetic fixtures'
doctrine floors or depth roles as real-course pedagogy, approval of any individual program plan, or
any keying, scoring, delivery, publication, or release capability. Nothing here has been run on a
real course.

**Official-syllabus authority versus public-content alignment.** The official syllabus is the sole
assessment authority. It is bound by SHA-256 over its raw bytes and read deterministically
(`pdftotext` for a PDF, a strict UTF-8 decode otherwise), and the extracted text is itself
digest-bound, so a changed reading refuses rather than being silently re-read. Every declared
FACT — a weight, a date, a cadence, a term boundary, an excluded date — carries its own quote,
and the quote must both appear in that extraction and mechanically contain the fact's own tokens.
Public course sources carry ALIGNMENT roles only; the plan grammar has no field by which a public
page, a site syllabus, or a presentation profile can declare a family, weight, cadence, or date.
What this proves is exactly two mechanical things — the passage is in the syllabus, and the fact's
tokens are in the passage. It does not prove the passage MEANS what the declaration says, and a
cadence that cannot be corroborated mechanically is carried as `human_interpreted` with its exact
supporting passage and shown to the human as an interpretation.

**Deterministic cadence expansion.** A closed structured cadence model (recurring weekdays,
weekly, approximately biweekly, explicit dates, checkpoints, and declared ambiguity) expands
against the quote-evidenced calendar into the occurrence universe. The caller chooses each
assessment's CONTENT and DISPOSITION and nothing else: it can neither invent nor omit an
occurrence, and the structural checker re-derives the universe and requires exact
one-artifact-per-occurrence correspondence. A cadence that pins nothing down expands to one
explicitly unresolved slot that must be held or deferred with a reason, so an ambiguity occupies
an inventory row instead of vanishing.

**Retained-doctrine reuse, and a labelled non-performance.** The course-level Assessment
Production doctrine is REUSED, not duplicated or superseded: a deterministic projection feeds the
retained checkers their own record shapes and they do the judging. Assessment ecology and
deep-practice intensity run at PLAN TIME — after the universe is derived and before any child file
exists — and again on remeasurement; coverage binding and package accounting run at PACKAGE TIME
over the members actually produced. Assessment validity is DELIBERATELY NOT PERFORMED: it needs a
rendered-semantic review, a reviewer reading each finished assessment, and this drafting path holds
no such evidence and will not manufacture it. It is declared `intentionally_absent` with a
substantive rationale — a labelled absence, never a pass, a success, a clean result, or completed
validation — and the modes that would suppress the gap refuse.

**Marker-based completion declaration.** Completion is declared atomically; this is NOT whole-tree
filesystem atomicity and does not promise that a failed run leaves no partial target. A produced
child draft records its own home and may never be relocated, so the child location contract is left
untouched and a failed run may leave real, individually governed child drafts standing privately.
What is guaranteed is that no partial program can validate, be recognized, or be reported as
complete: an owned incompleteness marker precedes the first child act, the program records are
assembled in an owned staging subtree and promoted by one atomic rename only after every child
exists and the whole package validates, and the marker is removed LAST as the single act that makes
completion visible.

**Reuse, extension, and evidence.** The established renderer and the whole draft lifecycle are
reused unchanged; the single-document grammar and approval vocabulary were extended ADDITIVELY (a
fifth `exit_ticket` family, the 0.2.0 program-projection approval vocabulary, one optional keyword
argument, and a closed historical-family recognition list that keeps every recorded epoch valid).
Every historical epoch and profile record is byte-identical. All evidence is SYNTHETIC: synthetic
syllabi, synthetic sources, synthetic content, and a synthetic full-term fixture that expands to
fifty-five assessments, and those fixtures' doctrine floors and depth roles are TEST INPUTS, not
ratified real-course pedagogy. Ratification settled what this path is; integration, real-course
use, keying, scoring, secure variants, student-final promotion, delivery, LMS writes, publication,
and release all remain outside this path and with Matt.

**Reading the three immutable records (ratification provenance).** Three governed records were
written on 2026-08-16, BEFORE Matt decided, and each reserves ratification to him in its own
creation-time provenance: the compact-quiz anatomy ("It is not a decision the owner has made";
"ratification for real-course use remains with him"), the exit-ticket anatomy ("ratification for
real-course use remains with the owner"), and the 2026-08-16 five-family standing epoch ("ratifying
the exit-ticket anatomy and the short-sitting quiz anatomy for real-course use"; "its ratification
for real-course use remains with Matt"). Those sentences were TRUE WHEN RECORDED. They are
IMMUTABLE CREATION-TIME PROVENANCE, not a statement of current status: Matt's 2026-08-18 owner
decision DISCHARGES them, and all three artifacts are RATIFIED. They stay byte-preserved
deliberately — a resolved plan binds each profile by `record_sha256` over its bytes, and the
selector names the epoch by exact path AND digest, so editing one sentence would mint a different
governed artifact under the same name, break its digest lineage, and invalidate every recorded plan
and approval that measured the original bytes. The correction therefore lives as a closed
`ratification_provenance` overlay inside
`decisions/assessment_production/assessment_program_kernel_v01.yml`, binding each record by path and
SHA-256 and naming the reservation it supersedes. The overlay changes no anatomy parameter, family
pairing, selector value, plan identity, or runtime behavior. One distinction it states explicitly:
ratifying these artifacts FOR REAL-COURSE USE and AUTHORIZING A PARTICULAR REAL-COURSE RUN are
different decisions — the first is made, the second is not, and no real course has been run.

## Tranche: visual-stimulus successor proposal (2026-08-19, missions CURR-ASSESSMENT-PROGRAM-VISUAL-STIMULUS-V01-001 / -CORRECTIVE-002 / -AUTHORITY-CLOSEOUT-003 / -RATIFY-ACTIVATE-005)

| File | v2 source | Disposition |
|---|---|---|
| `scripts/_assessment_visual.py` | — | v3-native (successor contract module; activation-gated, question-local binding) |
| `docs/assessment-visual-stimulus-model.md` | — | v3-native |
| `decisions/assessment_production/assessment_visual_stimulus_contract_v02_proposal.yml` | — | v3-native (implementation proposal; proposed by the operating session, ratification and activation reserved to the owner; corrective-002 renamed it from a file that misstated itself as an owner decision) |
| `examples/assessment_draft_fixtures/course_sources/teaching-figure.svg` | — | v3-native_fixture |
| `decisions/assessment_production/assessment_visual_stimulus_contract_v02_activation.2026-08-19.yml` | — | v3-native (Matt Hester's explicit in-session owner activation of 2026-08-19, ratifying the committed proposal by exact path and digest; grants no epoch, selector, real-course, plan-approval, publication, release, or certification authority) |

## Tranche: visual-stimulus standing default (2026-08-20, mission CURR-ASSESSMENT-VISUAL-STIMULUS-STANDING-DEFAULT-V01-001)

| File | v2 source | Disposition |
|---|---|---|
| `decisions/assessment_production/assessment_draft_default_epoch.2026-08-20.yml` | — | v3-native (Matt Hester's explicit in-session decision of 2026-08-20: the FIFTH immutable standing epoch, reproducing the 2026-08-16 appearance and family pairings unchanged and selecting the ratified visual-stimulus contract v0.2 — proposal and owner activation each pinned by exact path and SHA-256 — as the sole standing visual arrangement for newly resolved plans; grants no plan-approval, real-course, publication, release, or certification authority) |
| `decisions/assessment_production/assessment_draft_current_default.yml` | — | v3-native (the one deliberately mutable selector, repointed at the 2026-08-20 epoch; every earlier epoch retained in known_epochs, 2026-08-16 marked superseded) |

The resolution seams were corrected together with the epoch, because the existing resolvers could
not consume a visual selection: the Assessment Draft resolver inherits the standing pair before
final validation and identity calculation (omission inherits; null, empty, and replaced pairs
refuse; an identical declaration resolves to the same plan; the activation gate corroborates
inherited pairs exactly as declared ones), and the Assessment Program resolver now records the
exact epoch it measured and threads it into every child resolution — the produced 2026-08-18
program keeps its recorded two-field resolution shape, whose epoch is recovered from its own
bound children and corroborated against the CLOSED pre-visual (path, digest) list. Historical
compatibility is a closed-list recognition, never a permissive fallback: plans recorded under the
four pre-visual epochs re-measure byte-for-byte. Semantic versions advanced additively
(assessment_draft_plan contract 0.4.0, assessment_program_plan contract 0.3.0, assessment_draft
runbook 0.3.0, assessment_program runbook 0.2.0); runtime kernel, ledger, and record versions are
unchanged. This tranche opens no authority: no assessment plan is approved, no real-course run is
authorized, the Fall 2026 program is not revised, and no visual generator exists.

## Tranche: Assessment Program summary readability (2026-08-21, mission CURR-ASSESSMENT-PROGRAM-SUMMARY-READABILITY-V01-001)

| File | v2 source | Disposition |
|---|---|---|
| `examples/assessment_program_fixtures/syllabus.synthetic_visual_term.md` | — | v3-native_fixture (the visual-rich readability regression syllabus: a wholly synthetic sixteen-week course whose declared rhythms expand to the reported 58-slot shape — 51 produce, 7 hold, figures in five of six families) |

The Assessment Program plan-intake readability gate was corrected in place: the flat
`80 + artifact_count` summary budget — which refused the first truthful visual-epoch course
shape at 155 lines against 138 and admitted only zero-figure plans at course scale — was
replaced in `scripts/_assessment_program.py` by a CLOSED per-section model computed from the
resolved plan and its digest-bound children, never from the composed text: a 36-line fixed
skeleton, one line per declared family row and per planned assessment row, an explicit bounded
allowance for each disclosure section only when the plan carries it, every allowance capped,
and the whole budget clamped by an absolute 160-line ceiling no formula outcome may exceed. The
composed text is additionally held to the same census, so a hidden or unaccounted disclosure
refuses exactly as an overrun does. The correction changes NO plan vocabulary, NO visual
obligation, and NO existing authority: contract and runbook versions are unchanged, historical
resolved plans, approvals, produced packages, and plan digests remain valid and byte-identical
(nothing recomposes a recorded summary), and the produced 2026-08-18 real program is untouched.
`scripts/validate_v3_assessment_program.py` gained the APG81-84 readability cases — the
synthetic 58-slot visual-rich fixture, exact-equality budget pins, legacy and zero-visual
validity, and mutation controls for every governed defect — plus a `--focus readability` mode
that runs exactly that block; `docs/assessment-program-model.md` documents the formula and why
it is not a weakening of the human approval surface.

Corrective-002 (same mission, same day) closed the remaining enforcement gap without
changing the formula, the caps, the ceiling, or any composed summary byte: the production
seam now enforces runtime EQUALITY (a summary longer than its structural budget refuses as
an overrun; one shorter refuses, in those words, as a missing or structurally unaccounted
disclosure), reconciles both tables EXACTLY (two header rows plus one row per declared
family and per planned assessment, each exactly once, so duplicated, substituted, invented,
or missing rows refuse at constant length), and counts the remaining priced lines exactly
(override explanations, the standing figure-arrangement statement, the warnings line). The
validator gained the APG85 mutation controls for each of those defects.

Corrective-003 (same mission, same day) replaced token-presence table reconciliation
with EXACT ROW PROJECTION: the expected syllabus-family and inventory rows are
re-derived, field by field, from the resolved plan through the same closed display
projections the composer uses, and compared as multisets after the two header rows are
verified exactly. A title drifted into a value another cell legitimately carries (the
Final-sitting/Final-exam teeth case), or a changed share, cadence, date, family,
disposition, or coverage cell, now refuses even though every token is still present
somewhere in the row; legitimate duplicate titles reconcile by multiplicity. No composed
summary byte changed (the visual-rich summary stays pinned at its recorded digests), and
the validator gained the APG86 mutation controls, one per drifted field.

## Weekly Instructor Guide kernel v0.1 CANDIDATE (2026-08-21, CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001)

An operating-session PROPOSAL, not an owner decision: the additive Authoring-owned kernel candidate
for ONE private, section-neutral Weekly Instructor Guide, with the Course Draft / Assessment Draft
architecture (plan -> one plain-language approval -> produce -> revise -> rerender -> exact
recovery) and a field-level source-authority split (official syllabus / schedule / live public
course / a NEW closed byte-bound Assessment Program metadata projection consumed as an input
artifact / instructor input). New v3-native records: `policy:weekly_instructor_guide`, six
`contract:weekly_instructor_guide_*` contracts, five registered `check:weekly_instructor_guide_*`
checks with distinct executables, the non-runnable `runbook:authoring:weekly_instructor_guide`
(lifecycle proposed, ACTIVATION PENDING), the proposed course-neutral
`template_profile:instructor_guide_weekly_guide` (schedule-derived meeting axis; no human
selection exists), the kernel module `scripts/_weekly_instructor_guide.py`, the dedicated
isolated validator `scripts/validate_v3_weekly_instructor_guide.py`, the proposal record
`decisions/instructor_guide/weekly_instructor_guide_kernel_v01_proposal.yml`, the doctrine
`docs/weekly-instructor-guide-model.md`, and the wholly synthetic fixture corpus under
`examples/weekly_instructor_guide_fixtures/` (an irregular non-M/W/F week with a no-class entry,
an assessment-bearing week reached only through the closed projection, a named human's
teaching-decision record, and one committed refusal fixture per named defect, each carrying its
in-band `expect_error_contains`). No tracked file records another tracked file's raw digest, so no
`.gitattributes` pin is obliged.

Modified, ADDITIVELY, with legacy behavior preserved: the section-neutrality lexicon moved verbatim
from `scripts/polish_instructor_guide.py` into the pure module `scripts/_ig_week.py` (the Polish
module re-exports the same objects, so the legacy Prepare path scans the SAME lexicon);
`scripts/check_instructor_guide_profile.py`, `checks/polish/instructor_guide_profile.yml`, and
`contracts/authoring/instructor_guide_profile.yml` (0.4.0 -> 0.5.0) gained the two closed successor
forms — `meeting_scope_derivation` and `assessment_projection.projection_contract` — with every
legacy form, refusal, and fixture unchanged; and the registry, bootstrap REQUIRED list, provenance,
and suite wiring gained the candidate's entries (`weekly_instructor_guide` validator plus the five
`wig_*` check self-tests). The retained Instructor Guide PREPARE path, both legacy profiles, both
signed selections, and their fixtures are byte-compatible; the candidate depends on no Polish run,
workspace, resolver selection, or Polish-owned `_state`. All evidence is synthetic; nothing here is
ratified, activated, or reachable through a normal operator command.

## Weekly Instructor Guide kernel corrective repair (2026-08-21, CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-002)

Independent review returned the V01-001 candidate FOR REPAIR, and this tranche repaired it in
place; the candidate remains an unratified, unactivated, synthetic-only operating-session proposal.
What changed: the three legacy Instructor Guide profile files V01-001 had widened
(`contracts/authoring/instructor_guide_profile.yml`, `checks/polish/instructor_guide_profile.yml`,
`scripts/check_instructor_guide_profile.py`) are RESTORED byte-for-byte to their committed state —
the successor profile now lives under its OWN closed template kind
(`weekly_instructor_guide_profile`, `contract:weekly_instructor_guide_profile` +
`check:weekly_instructor_guide_profile`), is pinned exactly (identity, kind, version, path, digest,
lifecycle, surface), and materially governs document validation and rendering (roles, order,
labels, multiplicity, applicability, presentation policy, registers, source authorities,
human-control relationships, unresolved-question treatment, footer). Selected claims became exact
deterministic projections of the attested instructor-input record (one narrow whitespace
normalization; never paraphrase or model judgment), the schedule and instructor input gained
canonical contracts and distinct executable checkers (`contract/check:weekly_instructor_guide_schedule`,
`contract/check:weekly_instructor_guide_instructor_input`, with a required human privacy
attestation whose limits are stated honestly), the assessment projection lost its
Assessment-Program-internal `workflow_status` field and now FAILS CLOSED outside an explicit
synthetic-fixture authority (with syllabus-inventory family mapping, schedule-valid meeting hints,
and unique deterministic sequences), `contract:weekly_instructor_guide_runtime_records` gained its
own registered checker (`check:weekly_instructor_guide_runtime_records`) with full closed-shape,
hash-chain, and lineage verification (filename prefixes are not lineage proof), idempotent
recognition now validates COMPLETE packages with mandatory PDF and render-evidence integrity
regardless of measured reproducibility, and ambiguous recovery states are proven zero-mutation
STOP AND FLAG by byte snapshot. The candidate now carries NINE contracts with nine registered
distinct executables. Prior-packet overstatements are corrected of record in
`docs/weekly-instructor-guide-model.md` section 7a (the ~2,263-line kernel size at review, the
non-1:1:1 six-contracts/five-checkers state, the limits of token-scanner privacy claims, the
non-authority of free-text provenance, and the code-path-versus-documentation distinction for the
Assessment Program boundary). The broad suite was again wired but NOT run.

## Weekly Instructor Guide PRODUCT RECONCILIATION (2026-08-23, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-003)

The V01-002 candidate was structurally sound and described the WRONG PRODUCT. This tranche
reconciled its product model, document grammar, course-offering identity, extra-problem structure,
and print-rendering boundary against a successful teacher-facing prototype read as external product
evidence (four allowlisted files, verified by SHA-256 at preflight and never copied into the
repository: no prototype prose, data, numbers, or course identity appears in any fixture). The
candidate's repaired lifecycle, recovery, package-integrity, provenance, privacy, and synthetic-only
foundations are preserved unchanged; it remains an unratified, unactivated, synthetic-only
operating-session proposal.

What changed. The AUDIENCE became `course_offering_instructor`: the product is one private guide for
ONE ACTUAL COURSE OFFERING, binding course/offering/term identity, the week's actual date boundary,
and the canonical schedule's own meetings WITH their dates, weekdays, slots, and times — which the
document now prints. An instructor name is optional, explicitly carried, and never inferred. Because
the product is offering-bound, the legacy section-logistics lexicon (which refuses every clock time
and calendar date) no longer fits it: the kernel gained its OWN pure screens
(`scripts/_weekly_instructor_guide_screens.py` — clean output, offering boundary and privacy,
assessment separation, and a closed arithmetic evaluator) and deliberately stopped importing
`scripts/_ig_week.py`, which stays byte-preserved for the legacy family that still needs it. The
five source authorities became a RANKED hierarchy enforced downward, with four mechanical refusals
(a public page or an instructor decision declaring a course obligation; a projected family the
syllabus inventory does not carry; a meeting hint the schedule week does not meet) and disclosure
for anything else; the legacy `site_role: shared_instructional_spine` conflict is NOT imported as
authority, and structurally no profile role grounds a `site_role` claim.

The DOCUMENT gained its three-layer grammar — a week overview; one page per scheduled meeting
(exactly one move to land, an optional opening, a point-of-use visual, a profile-bounded prompt set,
a flexible flow, an anchor example, likely confusions, a quiet-room fallback, an explicit scope
boundary, a brief closing check, and an OPTIONAL bounded notes area where zero is valid); and an
instructor-only extra-practice appendix. There is NO dedicated feedback page and no feedback role:
post-use observations belong to an internal human-authored record outside the teacher-facing
artifact. The EXTRA-PROBLEM RESERVE became a structured channel of its own
(`contract/check:weekly_instructor_guide_extra_problems`): a closed per-problem card grammar with a
stable identity, deterministic order, instructional posture, meeting applicability or flexible
status, use case, prompt, answer cue, wrong turn, optional follow-up, an EXACT guide-authored origin
literal, and optional arithmetic evidence that is RE-COMPUTED through a closed grammar over exact
rationals; a plan-declared per-meeting floor (provisionally two) that a plan may raise and never
lower; no fixed total; and a chooser DERIVED from the cards so it cannot drift from them.

PRINT PRESENTATION moved into its own separately pinned record and closed template kind
(`template_profile:instructor_guide_weekly_guide_print`,
`contract/check:weekly_instructor_guide_print_profile`): US Letter geometry, a stone/neutral palette
with exactly one restrained accent whose distinctions are word- or rule-carried, the 9.5 pt body and
8 pt visual-text floors, selectable text, no external font/image/script/stylesheet/network
dependency, five GENERAL print-native primitives (ordered card flow, semantic table, card grid,
comparison plot, reasoning ladder), an adapted-visual record rule that forbids blindly shrinking a
source figure, a split core/appendix extent posture with no universal total-page count, and a closed
forbidden-language posture screened over the composed text AND the extracted PDF text. Neither
profile can satisfy the other's pin.

COMPOSITION became mechanical from ONE canonical record: the Markdown, the self-contained HTML, and
the PDF are all derived from it and the package check re-derives both text outputs, retiring the
prototype's own recorded limitation that the three were kept in agreement by hand. Rendering moved
from pdflatex to the locally installed browser run headless (isolated user-data directory,
background networking/extensions/sync/component updates disabled, no browser header or footer), with
the sheet count read from the PDF itself via `pdfinfo` and the content-page count from extraction,
so a genuinely blank page is caught rather than counted. DELIVERY was separated from production: the
plan and the approval now bind an internal governed package root AND a private clean-PDF target, the
delivery surface receives the clean PDF and nothing else (an internal file standing beside it is
STOP AND FLAG), and the approval's denial block names `distribution` explicitly — producing a
private PDF sends, publishes, releases, and accepts nothing.

The kernel now carries ELEVEN contracts with eleven registered distinct executables (added:
print_profile, extra_problems). Registry, bootstrap REQUIRED list, provenance, and the suite's
validator/self-test/obligation wiring gained the new records; the broad suite was again wired but
NOT run. Every legacy Instructor Guide surface — both profiles, both signed selections, the
contract, the checker, the models, the runbook, `_ig_week.py`, and `polish_instructor_guide.py` —
is byte-identical to HEAD, and the validator asserts it. (CORRECTED AT V01-004: that sentence
over-reached for two of the files it covered. `scripts/_ig_week.py` and
`scripts/polish_instructor_guide.py` are NOT byte-identical to HEAD — V01-001 moved the shared
section-neutrality lexicon between them and they have carried that change ever since. What is true,
and what V01-003 actually preserved, is that both files remained byte-identical to the V01-003
PREFLIGHT. Every OTHER legacy surface in that list is byte-identical to HEAD.) Two defects in this mission's own work are
recorded rather than smoothed over: the first composed stylesheet emitted a real blank sheet (a
break-after plus a break-before claiming an empty page) and the first sheet count read a trailing
form feed as a sheet; both were caught by the guard added here and corrected.

## Weekly Instructor Guide INDEPENDENT-REVIEW REPAIR (2026-08-24, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-004)

Independent review returned the V01-003 candidate FOR REPAIR. V01-003's product direction was
right; seven findings were not. This tranche repaired them in place without redesigning the
product, adding a whole-course program, creating a second normal profile, or activating anything.
The candidate remains an unratified, unactivated, synthetic-only operating-session proposal.

**A. Production and delivery are now ONE recoverable lifecycle.** V01-003 promoted the package,
then delivered, then appended a terminal — and settlement could append `produced` from receipt
headers and a governed digest alone, so an interruption between promotion and delivery could be
settled as success with no delivered PDF, and the strengthened case did not check. Delivery now
runs behind an OWNED BRACKET (`delivery_transaction.yml`, extending the existing runtime-records
contract rather than adding a family): the destination is SURVEYED before anything is mutated, the
bracket is written before the destination is touched, the delivered bytes are verified against the
package's own PDF, the bracket is promoted to `delivered`, the terminal is appended, and the
bracket is removed last. A produced, rerendered, or delivery-recovered terminal therefore means
BOTH a complete validating package AND a verified delivered PDF, and every such terminal binds the
approved destination and the delivered digest. Settlement validates the COMPLETE package, the
runtime records, and the delivery state — never headers alone — and completes an interrupted
delivery before it may record success. Ownership evidence is two-sourced (the ledger's last
delivery binding AND a standing bracket), which is what makes `not yet delivered`, `delivered but
terminal missing`, `prior delivery standing`, and `foreign or ambiguous` distinguishable from disk.
Initial production never adopts an existing destination even when its bytes match — matching bytes
are not ownership. Revision and rerender replace a delivered PDF only when its current bytes are
the ones this approval recorded. A missing delivery after a recorded terminal is NOT idempotent
success: it is recovered as `delivery_recovered`, its own governed act with its own terminal, or
refused. Stray internal files, link-backed state, and foreign destinations are STOP AND FLAG
detected BEFORE any write, proven byte-for-byte zero-mutation across the package, staging and
displaced trees, the ledger, both transaction records, and the delivered PDF.

**B. One actual course offering is bound through every relevant source.** The official syllabus
carries an evidence-bound COURSE-LEVEL identity (label, title, term) and is not asked to invent
section logistics; the CANONICAL SCHEDULE owns the structured offering and course version and its
meeting facts; the instructor-input record binds the same course, term, version, and offering
exactly. Offering identity is read from a structured field, never parsed from a display label, and
a sibling offering's calendar or decisions refuse by name.

**C. Meeting-scoped human controls are genuinely meeting-scoped.** A meeting control now requires
scope `meeting`, the exact week, and the exact schedule-derived `meeting_scope`; a term control may
carry neither. Decisions carry a TYPED value validated against the control they cite (closed option
sets; the `sentence`, `confusion_list`, and `scope_pair` shapes), and the profile's declarations are
validated against the runtime's own table so none of them is decoration. At the point of use, a
selected claim on a meeting page may cite only a decision bound to THAT meeting, and a week-level
role may not cite a meeting-scoped decision at all.

**D. The three learning authorities are separated.** Official course outcomes (syllabus,
evidence-bound via a new `learning_outcome` fact kind), this week's instructional goals (public
course), and an assessment's own public targets (the closed projection) now live in distinct roles
with distinct source permissions, and the profile refuses their merger. The conflict posture became
honest: the resolver discloses exactly the conflicts the REQUEST declared
(`declared_known_conflicts`) and refuses the enumerated contradictions it can measure, and the
resolution block records `conflict_detection: enumerated_mechanical_refusals_plus_declared_known`.
No claim of general contradiction discovery survives.

**E. The print profile is genuinely authoritative.** Four declared typography categories — prose,
information-bearing visual text, compact chrome, footer — each with its own floor and its own SCOPE
statement. Extra-problem prompts and answer cues are PROSE and print at the prose floor (V01-003 set
the appendix at 9.0 pt, below its own declared 9.5 pt body floor). Every emitted font size derives
from a token and every emitted colour from the closed palette (`#ececec` and `#444` became
`wash` and `rule_strong`). Font embedding is verified at render time with `pdffonts` on every
render, not observed once. The ordered card flow generates its grid from the ACTUAL card count, so
every admitted 2–6 cardinality is laid out.

**F. The assessment-separation claim ceiling is corrected.** The safe claim is now stated
everywhere: no assessment source is an admitted runtime input, the execution boundary and the
enumerated lexical screens detect their declared cases, and the exact origin literal is a
MODEL-AUTHORED declaration rather than independent provenance. None of it proves semantic
non-derivation or universal absence of resemblance, and human review before use is required.

**G. Governance reconciled.** The runbook no longer calls the product section-neutral and no longer
forbids the offering's own dates and times; the document contract's `reuses` block no longer claims
the legacy section-neutrality lexicon (the kernel does not import it); the policy control records
the superseded audience as history rather than rewriting it; the proposal record marks its original
prose historical and records this repair; and the byte-identity claim above is corrected. Claims
that the V01-003 records were internally coherent, or that all delivery and STOP states were proven,
are corrected by this section: they were not, in exactly the ways A–F name.

## Weekly Instructor Guide SECOND INDEPENDENT-REVIEW REPAIR (2026-08-24, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-005)

A second independent review returned the V01-004 candidate. The repair is recorded here because
three of its consequences outlive the mission that made them.

**The lifecycle was not recoverable, and the records said it was.** Every seam appended its terminal
and then removed its cleanup evidence. A hard stop in that window left a terminal in the history —
so no dangling attempt existed and settlement never ran — while ordinary package validation refused
the leftover transaction file. The valid world was unrecoverable through every seam, settlement
included. The kernel now carries a full-state survey, a post-terminal cleanup finisher that appends
nothing, and a re-entrant settlement that finishes a half-finished settlement rather than re-deriving
it. Twenty-five named failure-injection points now bracket the terminal and cleanup boundaries of production, revision, rerender, delivery, delivery recovery, settlement, and the cleanup finisher itself. THIRTEEN of them are exercised by named validator cases; the remaining twelve are instrumentation with no case behind them yet, and WG120 measures both counts from source so this sentence cannot go stale silently.

**The attempt-history grammar was re-versioned, and that strands older histories.** V01-004 changed
what a terminal MEANS — `delivery_recovered` and `delivery_recovery` entered the vocabulary, and the
delivered-PDF bindings became mandatory on every delivery-bearing terminal — while `ledger_version`
stayed `0.1.0`. A history written under the older grammar therefore declared the same version as one
written under the newer and could not be told apart. `LEDGER_VERSION` and the chain seed both moved
to `0.2.0` at V01-005, which re-seeds every chain. **State the consequence plainly: a history of the
older grammar is unreadable by this kernel and has no governed remedy in it — a human archives it.**
The practical blast radius today is zero because the candidate is synthetic-fixture-only, unselected,
and unactivated, and no real history exists. That is why the bump is affordable; it is not a reason
to leave it undocumented. No version-tolerant reader and no re-seeding act were added: either would
weaken the chain guarantee, and either would be a twelfth executable.

**The legacy Instructor Guide family is now fully independent of the successor.** Two successor
checkers still imported `scripts/_ig_week.py`. They route through the successor's own screens module
instead. Exactly one legacy probe was deliberately not carried forward — the SECTION-NUMBER probe —
because a product bound to one course offering legitimately names its own offering; every other
legacy concern is present in the successor screens alongside carriers the legacy screen never had.
`scripts/_ig_week.py` and `scripts/polish_instructor_guide.py` remain byte-identical to their
V01-003 preflight state throughout, and the validator asserts that no successor surface imports the
legacy lexicon so the reroute cannot silently regress.

**One limit is recorded rather than fixed.** Preserved revision archives are corroborated by content
and constrained by numbering, but lineage COMPLETENESS is not claimed: exact recovery legitimately
rebuilds a lost tree without its historical archives, and binding them into the governed digest would
break the recovery it would be protecting. A deleted archive remains invisible to the package check,
and the contract now says so in those words.

Nothing here was selected, ratified, activated, or accepted. The candidate remains `runnable: false`,
lifecycle `proposed`, validation scope `synthetic_fixture_only`, and unreachable through any normal
resolver or CLI route.

### Protected-surface language, stated exactly (V01-006)

`scripts/_ig_week.py` and `scripts/polish_instructor_guide.py` are **byte-identical to the V01-006
preflight hashes** `e6021517dc1ae4261613ff9e2ad1f12ac32a94cfc2412162544a002dabdd85fd` and
`fdf3d6052cee8d5960f001ff7fd01a05b51d14fb569ba83556ea5083ccd9a6e8`. They are **not** byte-identical
to HEAD: V01-001 moved the shared section-neutrality lexicon between them, and every mission since
has preserved that state rather than reverting it. "Preserved" in every Weekly Instructor Guide
mission record means byte-identical to the stated preflight hashes, never byte-identical to HEAD.

Every OTHER protected legacy and Assessment Production surface **is** byte-identical to HEAD, and
that is mechanically demonstrated: validator case WG08 diffs the legacy profile, selection, model,
contract, and checker set against HEAD and exempts exactly those two files by name. The preflight
byte-identity of the two exempted files is a MISSION-RECORD fact; the validator does not re-measure
it, and no record here claims that it does.

## Weekly Instructor Guide THIRD INDEPENDENT-REVIEW REPAIR (2026-08-25, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-007)

Three consequences outlive the mission.

**The transaction grammar is exact, and its version moved again.** `prior_delivery_sha256` accepted
either of two meanings and could be omitted; it is replaced by `prior_recorded_delivery_sha256` and
`prior_standing_destination_sha256`, both always present and independently checked, with a per-mode
table saying which combination each governed mode may record. Every delivery-bearing terminal now
binds `delivery_transaction_sha256`, the exact bytes of the bracket it completed. `DELIVERY_TX_VERSION`,
`LEDGER_VERSION`, the chain seed, and `KERNEL_VERSION` all moved to their next values together.
**A history of any earlier candidate grammar is unreadable by this kernel and has no governed remedy
in it** — a human archives it. The blast radius is zero today only because the candidate is
synthetic-fixture-only and unactivated, and no tolerant reader was added.

**One honest limit is recorded rather than papered over.** The standing prior is verified against the
live destination only while it is still observable — before this run's own write lands. Afterwards it
is corroborated by the per-mode table, by the bracket's package/receipt/governed bindings, and, once
a terminal exists, by that terminal's exact transaction digest. The records say this in those words.

**Failure-injection coverage is now execution, not mention.** The kernel records every boundary it
reaches and every one that fires; the count fell from 25 to 19 because unifying cleanup dissolved six
seam-internal boundaries that genuinely no longer exist, and **all 19 are reached and fired at runtime
by named cases**. Validation is also proven repository-zero-write: the content envelope of all 148
status paths is identical before and after the dedicated validator runs.

## Weekly Instructor Guide FOURTH INDEPENDENT-REVIEW REPAIR (2026-08-25, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-008)

Four consequences outlive the mission.

**Cleanup no longer destroys evidence over a package it never checked.** The V01-007 planner is
described in the section above as validating "the complete package and every object it would touch".
It corroborated each *leftover* against the standing terminal and corroborated nothing about the tree
those leftovers stood inside, so an extra member, an absent member, a tampered frozen record, or
tampered render evidence left the world "explained" and cleanup went on to remove the delivery
bracket, the render residue, the displaced predecessor, and the marker. The package check now runs as
the final gate before the first mutation. The preview binding it measures against is the **standing
terminal's**, not the production-era receipt's, so a legitimately rerendered package is not forced
back to a preview its own receipt never named. The `settling=True` blanket that used to admit the
delivery bracket unconditionally is replaced by an explicit, closed, digest-bound admission set;
where no record binds a member's bytes — the owned staging marker, the render transaction — the
mapping names it with an explicit null and says so, rather than measuring a file against itself and
calling that corroboration.

**A refusal that is written down but unreachable is not a refusal.** The staging sibling and the
foreign or malformed target marker were classified by the read-only survey and then omitted from the
residue census that decides whether the cleanup finisher runs at all. A world whose only anomaly was
one of them produced an empty residue set, the finisher answered "nothing to do", and the two checks
written to refuse those exact states were never reached — after which an ordinary re-entry appended
`recognized_prior_success` over an unexplained staging sibling. A staging sibling now refuses in every
non-absent state: owned, foreign, malformed, unaccounted, and link-backed. An owned one remains **not
removable**, because approval and plan identity say whose it is and never which run made it, and no
deletion authority was widened anywhere to close this.

**Exact membership runs both ways, and one stale case was replaced rather than left to pass.** The
package check swept for unaccounted files and never required declared members to be present, so a
package missing its run report was called closed by every pass in the kernel. Case WG100 mutated
`prior_delivery_sha256` — a field the V01-007 repair above had *retired* — so what it actually proved
was that the closed-shape check rejects an unknown key, while its name claimed a prior-delivery
binding it never touched. Twenty-five cases were added (WG135-WG159) and all 145 earlier cases were
preserved unchanged, taking the dedicated validator from 145 to **170 cases, 0 errors**. Among them
the control-bearing decision-kind rename is now proven end to end — a complete profile world built in
a temporary directory, the kind renamed, the digest recalculated, the plan repinned, and profile
validation, instructor-input loading, carried decisions, document validation, package validation, and
production all driven through the real successor chain — where V01-007 had asserted it.

**Versions moved only where meaning moved.** `KERNEL_VERSION` went 0.5.0 to 0.6.0 because cleanup
semantics changed materially, and the synthetic request fixture was repinned with it. The delivery
transaction and ledger grammars stayed at **0.3.0** with the chain seed aligned, because neither the
record shapes nor the event vocabulary changed; the runtime-records contract and the model document
had said 0.2.0 since V01-007 and were simply stale. The content and print profiles were **not**
bumped: a mission running is not a reason to move a version. Repository-zero-write is again proven by
content envelope over all 148 status paths, identical before and after the dedicated validator run.

## Weekly Instructor Guide FIFTH INDEPENDENT-REVIEW REPAIR (2026-08-26, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-009)

Five consequences outlive the mission.

**Link-before-read became literal.** The package checker recorded a link finding and then read the
package anyway — loading records, digesting, recomposing — and the full-state survey classified
package roots while opening the marker, receipt, render transaction, governed inputs, and preview
without classifying any of them. The gate now sits at the two seams every read passes through, the
checker returns on its first finding, and link-backed directories are pruned so traversal cannot
descend through one. The platform ceiling is unchanged and still stated: real junction creation needs
elevation, so the canonical detector is driven at its seam and its behaviour against a real reparse
point is not claimed.

**Package membership closed over directories, and lineage became attributable.** An unexpected
directory — including an empty one, invisible to every file-level rule — passed as a closed package,
and a directory nested below `receipts/` could carry a receipt-shaped basename that the top-level
lineage rules never reached. Every present archive must now be a direct, regular, non-link file that
parses, hashes to its own name, validates as a receipt of this approval, plan, and target, and,
wherever history is available, was recorded by an earlier produced event. **Completeness is still
deliberately unsupported**, for the same reason it always was: exact recovery legitimately rebuilds a
tree without its historical archives.

**Deletion stopped being able to succeed silently, and private render bytes got an owner.** The
recursive helper suppressed every error and never verified absence, so a child that would not delete
left the caller reporting a completed cleanup — after which refusals said "nothing was removed" over
trees that had been partly destroyed. Removal is now attributed, link-checked, and verified absent,
and a survivor produces a PARTIAL CLEANUP refusal naming it. Separately, the composed HTML, both
printed PDFs, and the browser's own user-data directory had been written into an anonymous
`wig-render-*` directory in the system temporary directory; a hard kill stranded instructor-facing
bytes that no governed record named. Scratch is now attempt-owned, and for a rerender its location is
recorded in a two-phase bracket written before the first byte is printed.

**Every cleanup admission became byte-bound, and one self-measurement was removed.** The render
transaction's expected digest had been derived by hashing that same file at cleanup-plan
construction. The rerendered terminal now binds its bracket's exact bytes, as delivery-bearing
terminals have since V01-007, so `LEDGER_VERSION` and the chain seed moved to **0.4.0** together;
where no external record authors a member's bytes the mapping carries an integrity snapshot labelled
as such rather than dressed as provenance. The run report, required but never inspected, is now
recomposed from the frozen plan, guide record, and receipt and compared byte-for-byte — chosen over
digest binding on architectural merit, and deliberately not added to `GOVERNED_RELS`.

**The evidence, and the counts.** 37 named cases were added (WG160-WG196) and **all 170 earlier cases
were preserved verbatim — none replaced, none lost** — taking the dedicated validator to **207 cases,
0 errors**, with **22** declared failure-injection points all reached and fired at runtime (up from
19, the three new ones bracketing the private render seam). Repository-zero-write is again proven by
content envelope over all 148 status paths, identical before and after the run. `KERNEL_VERSION`
moved 0.6.0 to 0.7.0 and the render transaction became versioned at 0.2.0; `DELIVERY_TX_VERSION`
stayed at 0.3.0 because its shape did not change. The plan contract's `kernel_version` comment had
said "0.4.0" since V01-005 while the runtime imported the constant and moved it three times.

## Weekly Instructor Guide SIXTH INDEPENDENT-REVIEW REPAIR (2026-08-26, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-010)

Four consequences outlive the mission.

**The rerender bracket outlives its scratch.** The V01-009 failure handler inverted its own
fail-closed design: exactly when scratch removal raised PARTIAL CLEANUP, it deleted the
rendering-phase bracket that named the surviving private bytes and appended an attempt_failed event
claiming both were removed. Incomplete cleanup now leaves the exact bracket standing and appends no
terminal; re-entry settles the dangling run truthfully once the obstruction clears; and no event ever
claims a removal that absence did not verify.

**Lineage has one authority, and archives must precede.** validate_package_runtime's independent
archive loop is gone — both consumers delegate to the single authority — and every present archive
must now agree (filename number equals its receipt's own revision_seq; digests unique) and precede
(resolve to a produced event strictly earlier in ledger order than the standing receipt's own,
wherever the standing digest resolves). Completeness remains deliberately unsupported.

**Admissions are closed in the code.** `if want is None: continue` — admission by name, in the very
loop whose contract said no admission carries a null — is gone, with the render-scratch directory
excluded from the admission key set entirely: package closure refuses standing scratch, and only the
exact rendering-phase bracket may remove it. Values are exact 64-lowercase-hex digests, refused
before any member is read or hashed.

**Partial deletion is genuine, and the evidence falls last.** The obstruction seam is consulted per
entry during removal rather than in a pre-scan, so the validator now proves removals that actually
deleted bytes and then failed — with the staging marker, the predecessor's receipt, and the rerender
bracket each preserved until everything they attribute is gone. Absence is classified from lexists
after link classification, so a dangling reparse entry is never reported absent. Re-entry completes a
partially reclaimed staging tree and refuses a partially removed predecessor with zero further
mutation — refusal over guessing, stated deliberately.

**Counts.** 17 cases added (WG197-WG213), all 207 prior cases preserved verbatim, **224 cases at 0
errors**, 22/22/22 failure-injection points. KERNEL_VERSION 0.7.0 to 0.8.0 with the fixture
repinned; no record shape or ledger event grammar moved. Repository-zero-write is again proven by
content envelope over all 148 status paths, identical before and after the dedicated validator run.

## Weekly Instructor Guide SEVENTH INDEPENDENT-REVIEW REPAIR (2026-08-26, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-011)

Four consequences outlive the mission, under one explicit architectural decision: a partially
removed displaced predecessor is recoverable through durable, digest-bound cleanup authority
written before destructive cleanup begins.

**Predecessor destruction gained a durable authority.** A revision writes an immutable
cleanup_transaction.yml — the predecessor validated complete, proven exact, link-classified, and
bound file-by-file into a closed deterministic manifest — BEFORE appending the terminal that binds
the transaction's exact bytes, and therefore before the first predecessor byte can be deleted.
Re-entry over a partial removal now FINISHES the same attributed cleanup (the remainder must be an
exact byte-identical subset of the manifest), where V01-010 refused it; that overturned disposition
stays in the record as history. Every produced terminal now carries cleanup_transaction_sha256 as a
required key — 64-hex for revision, explicit null otherwise, absence refused — so LEDGER_VERSION
and CHAIN_SEED moved to 0.5.0 together and KERNEL_VERSION to 0.9.0.

**The rerender failure handler settles only over exact bytes.** It retains whether its bracket
write completed and the exact written digest; a same-run rewritten bracket, a deleted known-written
bracket, a directory in its place, or a link-classified path refuses with no terminal appended.

**Admission keys are raw, and evidence-last is literal.** The V01-009 separator replacement and
stringification are gone — exact canonical forward-slash spellings only, audited to zero
filesystem calls on malformed input. The removal helper re-verifies the evidence record's exact
identity immediately before deleting it, rescans the tree first, and uses only non-recursive
empty-directory removal afterwards, with the honest ceiling stated: an interruption after evidence
removal can leave only canonical empty directories.

**Counts.** 18 cases added (WG214-WG231); every prior case preserved except WG201's tail, modified
because the disposition it asserted was overturned by this mission's own architecture (reported
exactly in the packet); **242 cases at 0 errors**, 23/23/23 failure-injection points. The stale
plan-contract literal is gone in favour of a reference to the imported authority.
Repository-zero-write is again proven by content envelope over all 148 status paths.

## Weekly Instructor Guide EIGHTH INDEPENDENT-REVIEW REPAIR (2026-08-26, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-012)

Four consequences outlive the mission.

**Transaction identity is exact.** The cleanup transaction is resolved through one deterministic
composer whose byte-exact pre-terminal adoption makes every declared field material at once — a
valid-looking same-run record with any altered field, including the now-canonical meaning literal,
refuses. For the cleanup transaction, both render-transaction phases, and the staging marker, the
expected digest is precomputed from the INTENDED serialized bytes before the atomic write, verified
against the standing bytes afterwards, and rechecked immediately before the terminal append and
before deletion; a digest measured from whatever stands after a write never defines identity, and
mutations in either window refuse with no terminal appended.

**The destructive boundary re-proves the world.** Immediately before the first predecessor
mutation, the terminal-bound transaction is reloaded and the entire standing remainder is freshly
reconciled, closed and link-safe; the receipt, every directory, and the root are classified
immediately before hash/chmod/rmdir; deletion is never recursive.

**Evidence-last cleanup is monotonic.** After the ownership evidence falls, no recursive
enumeration or deletion ever runs again: retries attempt only non-recursive removal of the known
canonical empty ancestors and root, unexpected content survives every retry, and the refusal
reports the evidence absent and the content standing — the prior "interruption at ANY point leaves
the evidence" claim was corrected to its true ceiling in the kernel, contract, and policy. Exact
evidence identity is mandatory, and staging markers carry creation-time intended-bytes identity, so
failure handlers never recover authority by hashing whatever marker happens to stand; ambiguous
identity refuses with the tree standing and no attempt_failed.

**Counts.** 20 cases added (WG232-WG244 and WG249-WG255; the destructive-boundary matrix holds
five sub-cases inside WG244), all 242 prior cases preserved verbatim, **262 cases at 0 errors**,
23/23/23 failure-injection points. KERNEL_VERSION 0.9.0 to 0.10.0 with the fixture
repinned; CLEANUP_TX 0.2.0 with no tolerant reader; ledger, chain seed, render- and
delivery-transaction versions unchanged. The superseded V01-010 refuse-the-remnant prose and the
runbook's complete-package-before-removal claim were narrowed to the exact evidenced behavior.
Repository-zero-write is again proven by content envelope over all 148 status paths.

## Weekly Instructor Guide NINTH INDEPENDENT-REVIEW REPAIR (2026-08-27, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-013)

The independent V01-012 closeout review returned four blocking findings; this targeted repair
implements them without redesign. Everything the V01-012 section above says stands as history —
with this correction of record: its claim that "creation, pre-terminal adoption, terminalization,
and post-terminal verification all resolve through one deterministic composer" OVERSTATED the
mechanism. Post-terminal verification never called the composer, and could not honestly have done
so: the composer operates only over a COMPLETE predecessor, and after an authorized partial
cleanup the missing members' bytes cannot be recomposed as a complete original tree. Likewise its
claim that the removal helper "never re-enters recursive enumeration" after evidence removal was
ahead of the code, which still enumerated the tree once more to describe unexpected content. Both
are now implemented literally.

**Exact identity for every direct marker deletion.** The shedding seam structurally requires a
validated exact SHA-256 identity; successful production and revision now pass the marker's
creation-time intended-bytes digest (their failure handlers already did), and the post-terminal
finisher keeps its survey-bound admission digest. A missing, null, malformed, rewritten,
link-backed, non-regular, or wrong-record marker refuses without deletion and without fabricating
attempt_failed, produced, or delivery-bearing events; the refusal describes the promoted state
truthfully, and a restored exact creation-time marker settles on re-entry.

**Direct-entry kind closure at the destructive boundary.** One canonical classifier (absent |
ordinary regular file | ordinary directory | link/reparse-backed | special) grounds the boundary:
the predecessor root must be an ordinary directory, every standing entry must carry its exact
manifest kind, special entries are never opened or hashed, every entry is reclassified
immediately before its own chmod/unlink/rmdir, and a mid-execution change stops deletion
immediately with honest partial-cleanup reporting. The Windows ceiling is stated: special and
reparse branches are proven through classifier seams.

**Genuinely non-enumerating post-evidence cleanup.** After the in-tree evidence falls, nothing
enumerates the tree again; phase two acts only on the already-known canonical evidence ancestors
and root by kind-reclassified non-recursive rmdir, refusals report only what is known and never
name a child, the hard-interruption ceiling stands, and evidence_sha256 remains mandatory. An
instrumented-primitives case (WG247) proves the absence of enumeration at runtime.

**Composer and post-terminal verifier, distinct.** The complete-world composer serves creation
and pre-terminal adoption only; the terminal binds intended bytes; and one canonical
post-terminal verifier re-establishes the standing authority from durable current context —
exact terminal-bound bytes, grammar and canonical meaning, identities, run and mode, roots,
receipt-and-terminal agreement, the revision_of binding, the earlier-recorded-history
rederivations, the era-exact preview binding, and exact standing-subset reconciliation — at
initial post-terminal settlement and again after every mutation hook immediately before the first
predecessor mutation. WG248 proves settlement completes with the composer structurally forbidden.

**Counts.** 4 cases added (WG245-WG248), all 262 prior cases preserved verbatim, **266 cases at
0 errors**, 23/23/23 failure-injection points (the new marker-shed hook is a test seam, not a
failure point). KERNEL_VERSION 0.10.0 to 0.11.0 with the fixture repinned; CLEANUP_TX stays
0.2.0 (serialized shape and canonical meaning unchanged); runtime-records contract 0.9.0 to
0.10.0; runtime-records check 0.8.0 to 0.9.0; policy 0.11.0 to 0.12.0; runbook 0.10.0 to 0.11.0;
proposal 0.10.0 to 0.11.0; ledger, chain seed, render- and delivery-transaction versions and both
profiles unchanged. Repository-zero-write is again proven by content envelope over all 148 status
paths.

## Weekly Instructor Guide TENTH INDEPENDENT-REVIEW REPAIR (2026-08-27, CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-014)

The independent review of V01-013 returned one remaining defect — link-ancestry authority — and
this targeted repair closes it. V01-013 closed exact FINAL-ENTRY kinds; its ancestry stayed
open: the marker-shed recheck, the post-terminal authority reads, and each per-operation
destruction classified the final path component only, a detector-positive directory recorded a
reconciliation problem while the walk still descended into it, and a root or intermediate
component going link/reparse-backed inside a mutation window was never re-established before
the destructive call.

**Ancestry-closed link authority, one mechanism.** One canonical ancestry-aware chain
classification — grounded in the one canonical detector and the one direct-entry classifier,
deliberately not a second path opinion, with a root's upward ancestry remaining the standing
V01-007 gate — now guards: marker deletion (the promoted tree root, every intervening component,
and the marker itself, before any read and again immediately before chmod/unlink; a
detector-positive component leaves the marker standing byte-for-byte with no fabricated event);
the post-terminal authority carriers (target-root ancestry and the cleanup-transaction and
standing-receipt complete component chains, re-established after every mutation hook, plus
predecessor-root ancestry before reconciliation; a link/reparse-backed carrier refuses with the
terminal and transaction standing and no predecessor byte moved); the reconciliation walk (a
link-, special-, unrecorded-, or wrong-kind directory is pruned before descent — nothing below
it is enumerated, opened, or hashed — with exact manifest-subset recovery unchanged); and every
per-operation destruction (the complete root-to-member chain plus the final direct kind,
immediately before every hash/chmod/unlink/rmdir, stopping deletion at once on an ancestry
change with prior removals reported honestly and the durable authority standing; deletion stays
nonrecursive and receipt/evidence-last).

**Counts.** 4 cases added (WG256-WG259), all 266 prior cases preserved verbatim, **270 cases at
0 errors**, 23/23/23 failure-injection points with no new injection point. KERNEL_VERSION 0.11.0
to 0.12.0 with the fixture repinned; runtime-records contract 0.10.0 to 0.11.0; runtime-records
check 0.9.0 to 0.10.0; policy 0.12.0 to 0.13.0; runbook 0.11.0 to 0.12.0; proposal 0.11.0 to
0.12.0; CLEANUP_TX stays 0.2.0; ledger, chain seed, render- and delivery-transaction versions
and both profiles unchanged. The Windows ceiling stands: real reparse points need elevation, so
these branches are proven through detector seams, stated in each case name.
Repository-zero-write is again proven by content envelope over all 148 status paths.


## 2026-08-28 — Instructor Guide Program kernel v0.1 CANDIDATE (V01-022 successor)

Mission CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001 (authorized by Matt Hester, 2026-08-28:
`program_proposal_origination: AUTHORIZE`) added the PROPOSED whole-course Instructor Guide
Program parent over the integrated Weekly Instructor Guide kernel: five contracts, five checks
with five registered executables, the parent kernel module, the dedicated synthetic validator,
one non-runnable runbook, one proposed policy control, the operating-session proposal record,
the model document, and the wholly synthetic five-week fixture corpus — all v3-native. ONE
standing record family moved additively: contract:weekly_instructor_guide_approval 0.2.0 ->
0.3.0 (its check record 0.1.0 -> 0.2.0) for the `program_approval_projection` decision source
and the closed `program_authority` block, with the standalone weekly approval shape held in
regression (WG285-WG291) and WG274 hardened from exact string membership to a prefix test. NO
weekly runtime constant moved (KERNEL_VERSION 0.14.0, ledger 0.5.0, chain seed, events, modes,
receipt grammar all untouched); no operator CLI command, resolver route, epoch, or selector
exists for the Program; all evidence is synthetic-fixture evidence; and selection, activation,
and every real-course decision remain human-reserved.

## 2026-08-29 — Instructor Guide Program v0.1 candidate: targeted engineering repair (V01-002)

Mission CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-002 (authorized by Matt Hester, 2026-08-29)
repaired the still-uncommitted V01-001 candidate in place, preserving its product architecture,
B1-B6, and its proposed / runnable-false / synthetic-fixture-only / unselected posture, and
holding nine weekly-and-shared files byte-frozen (the .gitattributes, weekly approval contract
and check pair, provenance registry, foundation registry, weekly kernel, weekly approval
checker, canonical suite, and weekly validator). The V01-001 record above stands as history.

The repairs, of record: (A) unmarked adoption REMOVED — the V01-001 corroborated-adoption seam
is deleted; a new run begins only in an absent or exactly empty ancestry-clean ordinary target,
the marker is written and durably bound before weeks/ exists, and any nonempty unmarked target
refuses with zero mutation, valid-looking children included; (B) the weekly kernel's canonical
ancestry/kind mechanism (_assert_root_not_link_backed / _chain_classify /
_classify_direct_entry) now guards every relevant program filesystem act, with a dangling link
never read as absent; (C) the EXACT MARKER TRANSACTION — intended-byte digest before the atomic
write, verification after, a durable marker_sha256 binding in every program_attempt_started
event, and seam rechecks before every child act, before staging/promotion, and immediately
before the shed's unlink; the started-event grammar change moved LEDGER_VERSION and CHAIN_SEED
together to 0.2.0 and PROGRAM_KERNEL_VERSION to 0.2.0, with no tolerant reader because nothing
real ever ran; (D) NONDESTRUCTIVE EXACT STAGING — no recursive deletion anywhere in promotion,
deterministic intended records (the receipt's produced_on derives from the marker's own started
authority), exact-subset resumption only, destination proven absent, one rename; (E) the
CONTEXTUAL COMPLETED-PROGRAM VERIFIER for recognition, missing-terminal settlement,
marker-standing settlement, and the report — both terminal-bound digests rechecked, a different
decision's internally-valid program refused with no event and no byte changed, and no minted
recognition runs; (F) FULL WEEKLY RECEIPT AUTHORITY — every child receipt passes the weekly
family's own canonical validator with the exact expected child target before its bytes are
hashed; (G) truthful governance — the summary reproduces the bound week-count evidence
verbatim, the week-count support rule requires the declared count in a week/weeks context, and
grants_no_authority refuses every unknown key including false-valued ones. Program records
moved to 0.2.0 (four contracts, four checks, policy, runbook, proposal); the documents
contract/check pair is unchanged at 0.1.0. IGP01-IGP40 are preserved at the same run count
(IGP17 reworked to the repaired marker-first doctrine) and IGP41-IGP52 added.

## INSTRUCTOR GUIDE PROGRAM NORMAL-PATH ACTIVATION — 2026-08-29

Matt Hester explicitly selected and activated the Instructor Guide Program and asked that a
separate four-week Intro Statistics test follow after activation. The immutable successor Weekly
Instructor Guide owner epoch dated 2026-08-29 preserves the standing weekly profile pair and adds
an exact Program authority: kernel 0.3.0 plus path/version/raw-digest pins for the active runbook and
active policy. The current-default selector now points to that successor and retains the 2026-08-28
epoch as superseded immutable history.

The Program runbook is runnable, lifecycle active, and operator-guided. Exactly three explicit
commands are exposed: weekly-guide-program-plan, weekly-guide-program-approve, and
weekly-guide-program-produce. The resolved Program posture moved from proposed/none-recorded/
synthetic-validation-only to active/owner-recorded/normal-private-program-path, while its evidence
field remains synthetic_fixture_only. PROGRAM_KERNEL_VERSION moved 0.2.0 to 0.3.0; the ledger
version and chain seed remain 0.2.0 because no event grammar changed.

The earlier B4 sequencing choice is superseded only as to order: activation now precedes the first
pilot. Its authority boundary is preserved. The successor epoch grants neither Program-plan
approval nor real-course execution; planning writes no course output; and publication, LMS action,
release, correctness certification, and accessibility certification remain withheld. No real-course
Program operation occurred in this activation work.

## INSTRUCTOR GUIDE PROGRAM ACTIVATION PIN CORRECTION (r1) — 2026-08-29

The activation recorded above was substantively correct and mechanically unsound. The immutable
2026-08-29 owner epoch pinned its two selected authority records by raw SHA-256, but the digests it
recorded — 11d501a2090b… for the runbook and 7ad9ec7198e2… for the policy — were taken over
intermediate drafts that were edited again before the activation commit was made. The committed LF
bytes hash to 0f41e4cf7269… and 04d849d1d321…, and the recorded pins match no blob of either path in
this repository's history in either LF or CRLF form. This was not working-tree drift and not a
line-ending portability defect: the working tree was clean, both records are pinned `text eol=lf`,
and worktree bytes, HEAD blob bytes, and the LF policy all agree.

The effect was that the activated path could not run. `validate_program_authority` verifies each pin
against the record on disk before parsing it, `check:weekly_instructor_guide_default_authority --live`
reported two drifted-selected-bytes errors, and the Program kernel's `_require_program_activation`
gate — reached from `resolve_plan` — refused every program plan with PROGRAM NOT SELECTED. The defect
was found during the preflight of the requested four-week Intro Statistics pilot, which stopped
without starting.

The repair is a correction-only successor epoch,
decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-29-r1.yml, at the same epoch
grammar 0.3.0 because no grammar changed — only two digest values did. It carries Matt Hester's
decision forward verbatim: the same content and print profile pins at 0.6.0 and 0.3.0, the same
product direction, all nine decision effects, the same evidence posture, the same deferred questions,
the same human-reserved calls, and the same closed nine-key negative-authority mapping. Program
kernel_version stays 0.3.0 and validation_scope stays synthetic_fixture_only. The current-default
selector, still at selector_version 0.1.0, now names the correction as current and lists the
2026-08-29 epoch as superseded with its pin defect stated, beside the 2026-08-28 epoch as earlier
superseded history. The defective record is preserved unchanged on disk, as epochs are versioned
rather than mutated, and no plan was ever approved under it.

Nothing else moved. The Program kernel, runbook, and policy bytes are untouched, as are the weekly
kernel, both profiles, every contract and checker, the CLI, and the ledger, chain-seed, and
transaction versions. Two current-epoch identity assertions in
scripts/validate_v3_instructor_guide_program.py follow the selector to the corrected decision_id.

One residual was recorded rather than repaired at the time: `validate_live` deep-validated every
epoch the selector listed, so it still reported the two drift errors against the superseded
2026-08-29 record, and IGP53 asserts that sweep is empty. The live resolution path was already
sound, because the runtime deep-validates only the one epoch a plan actually binds and that epoch is
now the correction. Resolving whether an immutable superseded record should be held to a pin it can
no longer fix required a checker outside that correction's authority, and is recorded in the
successor section below. No Program plan, approval, production, or real-course operation occurred in
this correction work.

## DEFAULT-AUTHORITY LIVE SCOPE (r1a) — 2026-08-29

The residual above was not a defect in the correction; it was an unstated doctrine question the
correction made visible. An epoch is immutable by construction, and the selector requires a
superseded epoch to stay listed and stay on disk. A superseded record can therefore never be brought
back into agreement with a record that has since changed: the only ways to clear such a finding
would be to edit an immutable record or to stop listing it, and both are forbidden. Holding history
to today's bytes converts a permanent, unfixable fact into a standing error, which trains readers to
ignore the check.

The rule is now keyed to the status the selector records, and to nothing else. Every listed epoch,
current or superseded, is still resolved through the governed route, loaded digest before content,
and required to carry the listed decision id and epoch grammar version, to appear exactly once, and
to satisfy its complete closed internal grammar. Standing cross-record authority — the two-way
profile bindings and, at epoch grammar 0.3.0, the Program runbook and policy pins still resolving
and still matching the records on disk — is required of the current default, and of the pointer's
own target whatever the listing says, so a mislabelled entry cannot lower the bar on the live
default. No special case was added for a decision id, either bad digest, particular error text,
whether a plan ever used a record, or Program epochs specifically, and the status vocabulary stays
exactly current and superseded.

Historical-plan resolution is deliberately unchanged. `_weekly_instructor_guide._load_epoch` is
byte-identical and still calls the contextual form of `validate_owner_decision` against the exact
epoch a plan bound, so a plan bound to an unsound or drifted historical epoch still refuses. What
changed is only what the live sweep claims: `--live` is current-default health, not a promise that
every historical plan remains executable forever.

contract:weekly_instructor_guide_default_authority and check:weekly_instructor_guide_default_authority
moved 0.3.0 to 0.4.0 because the live-check obligation changed; neither record's own grammar changed
and no obligation was dropped. The checker gained a live-scope regression that builds and removes its
own temporary world, proving that a superseded epoch with stale external pins does not fail --live,
that the same epoch still fails on drifted bytes, wrong identity, wrong grammar version, malformed
internal grammar, or an escaping route, that the current default still fails on a stale profile pin
and on a stale Program policy pin, and that the epoch a plan binds is still fully contextually
validated. Nothing else moved: no kernel, runbook, policy, profile, CLI, ledger, transaction version,
or plan grammar, and no Program plan, approval, production, or real-course operation occurred.

## INSTRUCTOR GUIDE PROGRAM WEEK-INVENTORY EVIDENCE REPAIR — 2026-08-30

Mission CURR-INSTRUCTOR-GUIDE-PROGRAM-WEEK-INVENTORY-EVIDENCE-REPAIR-V01-007, authorized by Matt
Hester as one bounded real-course compatibility repair. Candidate worktree
`<withheld>/curriculum-agent-v3-igp-week-inventory-evidence-repair-v01`, branch
`claude/curr-igp-week-inventory-evidence-repair-v01-001`, base 5b3e965. Uncommitted and parked.

The defect the first Intro Statistics pilot found. The Program establishes term completeness at the
plan layer, from a `week_count` fact whose evidence is verified verbatim against the byte-bound
syllabus. `week_count_supported` accepted that count only as a numeral or English word standing
within two words of "week"/"weeks" — a SENTENCE. The MATH 21003 Fall 2026 syllabus states its term
length as a *Schedule at a Glance* longtable instead: a `Wk` first column with rows 1 through 15,
`--` on the Fall break and final-exam rows. That is a complete, unambiguous, explicit inventory,
and the gate refused it. An exhaustive scan of the whole normalized syllabus for N = 1..20 against
the rule's own two regexes returned, for 15, a single match inside a LaTeX revision comment
(`Dec. 9--15, 2026 % - made Week 12 explicitly ...`) — a date, not a week count. The pilot stopped
before creating anything rather than quote a comment as a week-count fact, and the only other
routes were editing the syllabus to satisfy a parser or changing the rule.

The repair. A SECOND admissible evidence mode inside the same string-valued `week_count` fact, and
nothing else. `week_count_supported` is now the disjunction of two named modes:
`week_count_phrase_supported`, the V01-002 rule carried over with its behaviour and its comment
intact, and `week_table_supported`, an EXPLICIT ENUMERATED WEEK TABLE. The table reading is
deliberately narrow, and is not a general table parser: two bounded row forms only, the LaTeX
`1 & ... \\` form (rows split on `\\`, so it does not depend on the evidence carrying newlines)
and the Markdown `| 1 | ... |` form (line-oriented, with a bounded fallback for a folded carrier
that can only ever split a row into more pieces, so it fails toward refusal); a first-column `Wk`
or `Week` heading required, with only labels AFTER the heading read; ONLY the first column read, so
a numeral in a date, theme, note, or percentage column can never count; dashed non-week rows
ignored by name, while `-1` is a negative label and refuses; and the labels exactly `1..N`, in
order, each once. Gap, duplicate, reordering, zero, negative, row above N, partial table, and
headingless numbered list all refuse.

What did not move, and why. The plan's serialized shape, the `week_count` carrier, every runtime
record grammar, `LEDGER_VERSION` 0.2.0, the chain seed
`instructor_guide_program_approval_exercise/0.2.0`, the runbook, the policy, both owner epochs, the
selector, the CLI surface, and the whole Weekly Instructor Guide family are byte-identical.
`PROGRAM_KERNEL_VERSION` stays 0.3.0 under its own declared rule — it "moves only when what a
program record MEANS moves" — and this repair changes only which evidence string the checker
accepts. Holding it is also load-bearing: the active epoch pins `program_authority.kernel_version:
0.3.0` and `_require_program_activation` refuses on mismatch, so moving it would have broken the
selected activation. Versions that did move: `contract:instructor_guide_program_plan` and
`check:instructor_guide_program_plan_structure`, both 0.3.0 -> 0.4.0.

Completeness still rests on TWO independent locks, and the repair loosens neither. The evidence is
still verified verbatim, whitespace-normalized, against the byte-bound UTF-8 syllabus, and the
schedule's own week set must still equal `{1..N}` exactly before any child is derived. The
strict-UTF-8 syllabus requirement is unchanged, so a real course binds its `.tex` source and not
the PDF.

Evidence. `check_instructor_guide_program_plan_structure.py --self-test` OK, carrying the new
paired matrix beside every preserved V01-002 case. One new Program regression case, IGP55, covering
both prose forms, both table forms, the ignored dashed row, the collapsed-carrier form, the nine
refusal shapes, mode separability, the proof that a table does not relax the resolved `1..N`
inventory gate, and — through the existing fixture seam — that a perfectly formed 1..15 table the
bound syllabus does not carry still refuses at TERM CALENDAR EVIDENCE MISMATCH. A temp-only
`resolve_plan`-layer probe confirmed the real syllabus table supports exactly 15, refuses 14 and 16
under the table rule, and is not accepted by the phrase rule alone, with the `.tex` byte-identical
before and after.

Recorded limitation, pre-existing and NOT repaired here. The V01-002 phrase rule, unchanged by this
mission, matches `"...compressed W/F week. \\ 4 & Sep. 14--18..."` in the same syllabus and so
reports 14 as phrase-supported. It is a property of tabular LaTeX meeting a proximity rule, it
predates this repair, and narrowing it is outside this mission's ceiling. It does not establish a
false inventory on its own: a plan declaring 15 weeks is unaffected, and a plan declaring 14 would
still have to produce a schedule whose week set is exactly `{1..14}`, which this course's calendar
is not. Whether the phrase rule should additionally require that the count not sit inside a table
row is left for a separate decision.

## INSTRUCTOR GUIDE PROGRAM WEEK-INVENTORY EVIDENCE REPAIR — V01-007A FALSE-ACCEPTANCE FIX — 2026-08-30

Continuation mission CURR-INSTRUCTOR-GUIDE-PROGRAM-WEEK-INVENTORY-EVIDENCE-REPAIR-V01-007A, in the
same candidate worktree, uncommitted. Independent review of the V01-007 candidate found the new
table mode itself sound and the COMBINED DISPATCHER unsafe. Two defects, both repaired here.

**A — the modes were not exclusive.** V01-007 combined them as
`phrase_supported(...) OR table_supported(...)`. Phrase proximity is a property of running prose,
and a table is not running prose: in the real Fall 2026 syllabus the phrase window crosses a row
boundary, reading `"...compressed W/F week. \\ 4 & Sep. 14--18..."` — the word "week" ending one
row's THEME column and the numeral 14 opening a later row's DATES column — as though it were the
sentence "14 weeks". A complete 1..15 table therefore falsely supported a declared N of 14. The
dispatcher is now explicit: `week_table_present` asks whether either bounded form recognizes a
first-column Wk/Week heading, and if it does, table validation governs EXCLUSIVELY; the phrase rule
never inspects and never rescues table evidence. Only a carrier with no recognized table reaches the
unchanged V01-002 rule. Where more than one bounded representation is recognized in one carrier,
every one of them must read the exact `1..N` inventory, so ambiguity and disagreement refuse rather
than letting the more permissive reading win. Genuine phrase evidence remains fully available, as
its own `week_count` fact with its own quoted passage.

Heading recognition had to become preamble-tolerant for that exclusivity to hold. An evidence
passage that begins above the table carries no row boundary between the quoted prose and the
heading cell, so `"The term runs fourteen weeks. \textbf{Wk}"` is one first cell; matching the
cell's LAST word keeps that a heading. Without it, prepending prose to a table would HIDE the table
and hand the carrier straight back to the phrase rule — reopening the same rescue by another door.
A recognized heading with no row beneath it is not a table, so prose merely ending in the word
"week" still reaches the phrase rule on its own terms.

**B — the first column was not closed.** After a recognized heading, an unrecognized first cell was
passed over in silence, so a table carrying `TBD`, `16a`, `1.5`, `+1`, a repeated heading, or a
blank row could still present itself as a complete inventory. The 0.4.0 contract already admitted
only numbered week rows and dash-marked non-week rows; the runtime now enforces exactly that. A
first cell is an unsigned decimal week number or a dash-only marker (Markdown alignment separators
included), and ONE unknown identity invalidates the whole table candidate. `-1` is a signed label
and refuses; `--` remains an ignored break or exam row.

Versions and authorities. NOTHING moves. Plan contract stays 0.4.0, plan check stays 0.4.0,
`PROGRAM_KERNEL_VERSION` 0.3.0, ledger 0.2.0, chain seed
`instructor_guide_program_approval_exercise/0.2.0`, and the runbook, policy, both epochs, selector,
profiles, CLI, and the whole Weekly family are byte-identical. V01-007A makes runtime behaviour
satisfy the standing 0.4.0 obligation rather than changing it, so the four V01-007 record files are
byte-identical too: only the two scripts and this file received new bytes.

Evidence. `--self-test` OK, carrying the exclusivity, row-crossing, closed-vocabulary, and
disagreeing-carrier assertions beside every preserved V01-007 and V01-002 case. IGP55 extended in
place — no new identifier — and run in isolation, 0 errors, temp world removed, repository
unwritten. A temp-only probe against the actual `.tex` proves the table is dispatched as table
evidence, supports 15, refuses 14 and 16, still refuses 14 with `"The term runs fourteen weeks."`
injected ahead of it, and — the point of the exercise — that the phrase rule ALONE still reports 14
on that text, which is now contained by dispatch rather than disclosed as a limitation. The
syllabus was byte-identical before and after.

Syllabus and schedule remain SEPARATE corroborating authorities, and the tests now prove it rather
than assert it. A planner controls both records, so the gate must not be satisfiable by making them
agree on a false N. Declaring 14 weeks while quoting the real 1..15 table refuses inside
`validate_record`, which reads no schedule at all, so a fabricated 1..14 schedule never gets the
chance to legitimize the wrong count. Completeness still needs both locks, and neither lock can now
be picked with the other's key.

The V01-007 disclosure above stands as history. What it recorded as a known limitation of the
unchanged phrase rule was, on review, a false-acceptance defect of the combined gate; it is
repaired here rather than disclosed. One narrower behaviour is still true and is not a defect: the
phrase rule in isolation continues to match that row-crossing text, and is reachable only for
carriers that present no table at all.

## INSTRUCTOR GUIDE PROGRAM PACKAGE PATH-SCREEN REPAIR — V01-009 — 2026-08-30

Mission CURR-INSTRUCTOR-GUIDE-PROGRAM-PACKAGE-PATH-SCREEN-REPAIR-V01-009, in its own candidate
worktree, uncommitted. ONE narrow runtime repair, in the parent-record path screen and nowhere else.

**The defect.** `check_instructor_guide_program_package.ABS_LEAF_RX` read a bare two-backslash run
as a UNC root. Two backslashes are also LaTeX's row and line separator, so a frozen plan quoting a
`.tex` syllabus verbatim refused as though its table rows were network paths. The collision is
structural rather than incidental: V01-007 admits an explicit first-column week table precisely so
that no syllabus is edited to satisfy a parser, and `_latex_first_cells` splits that table ON `\`,
so the row separator IS the admitted evidence grammar. The two parts were each correct alone and
jointly refused every real LaTeX-syllabus course. Worse, `_screen_parent_record` runs at PACKAGE
validation — after every child guide has been composed, rendered, promoted, and delivered — so the
refusal landed at the end of the work rather than at the plan seam, leaving the incompleteness
marker standing over a fully produced program.

**The repair, in the accepted shape of a UNC path and nowhere else.** The branch `\\` becomes
`\\[A-Za-z0-9._-]+\[A-Za-z0-9._$-]+`: two backslashes, a host, ONE separating backslash, and a
share. A UNC path must now look like one. Two backslashes beside a space, a newline, a bracket, or
another backslash are punctuation in a document, not a root. The reading stays deliberately strict —
exactly one separating backslash, so a doubled control word such as `\hline\hline` cannot present
itself as a host and share, and the branch fails toward refusal rather than toward acceptance.

**NOTHING ELSE MOVES** — true as written at V01-009, and SUPERSEDED IN PART by V01-009A below,
which widens the POSIX and UNC branches after review found this shape under-refusing. The
drive-qualified branch `\b[A-Za-z]:[\/]` and the POSIX-absolute branch
`^/(?:[\w.-]+/)+` are byte-identical. No field is exempted — `evidence` is screened exactly as
before, and the caller still exempts only `target_root` and `clean_pdf_root`. `_screen_parent_record`
keeps its student-data, email, and phone probes unchanged, and `ABS_LEAF_RX` has one use site in one
file, so no other checker's behaviour can shift.

Versions and authorities. NOTHING moves. The package contract stays 0.2.0 and the package check
stays 0.2.0: both state the obligation as no absolute path beyond the two declared roots, and
neither ever stated a double-backslash rule, so this brings runtime into line with a standing
obligation rather than changing one — the V01-007A pattern. `PROGRAM_KERNEL_VERSION` stays 0.3.0,
and the ledger, chain seed, runbook, policy, both epochs, the selector, both profiles, the CLI, and
the entire Weekly family are byte-identical. Only this file and one script received new bytes.

Evidence. `--self-test` OK, carrying a new twenty-one-case path-screen battery asserted in BOTH
directions — seven honest LaTeX evidence shapes plus four ordinary relative shapes that must pass,
and ten genuine UNC, drive-qualified, and POSIX roots that must still refuse — beside three new
end-to-end cases driven through `validate_path` and the real `_screen_parent_record`, so the
guarantee is tested through the screen and not only through the regex. A temp-only differential
against the pre-repair pattern shows that, ACROSS THE TWENTY-ONE ENUMERATED CASES OF THAT BATTERY
AND ONLY THOSE, behaviour changes on the seven LaTeX shapes and matches the pre-repair verdict
everywhere else. That is a statement about the corpus, not a proof of equivalence over all inputs:
the two patterns are not equivalent outside it, and V01-009A below enumerates four rooted shapes
this battery never asked about. The pilot roots were fingerprinted before and after and are
byte-identical; no
delivered PDF, frozen input, Program record, or marker was opened, rewritten, or resumed.

## INSTRUCTOR GUIDE PROGRAM PACKAGE PATH-SCREEN REPAIR — V01-009A UNDER-REFUSAL FIX — 2026-08-30

Continuation mission CURR-INSTRUCTOR-GUIDE-PROGRAM-PACKAGE-PATH-SCREEN-REPAIR-V01-009A, in the same
candidate worktree, uncommitted, inside the same two-file envelope. Independent review of the
V01-009 candidate found the LaTeX-versus-root distinction sound and the ROOTED SIDE too narrow. A
screen that under-refuses is the worse failure, so: three widenings and one honesty repair.

**A — a leading slash is the root.** The POSIX branch was `^/(?:[\w.-]+/)+`, which demands a
trailing slash on every segment, so `/etc`, `/file.txt`, and `/` itself passed as though they were
relative. Worse, V01-009's own battery ASSERTED `/etc` as an acceptable relative shape and thereby
froze the defect into the tests. The contract says ANY absolute path beyond the two declared roots,
and a parent-record relative path never begins with a slash. The branch is now `^/`.

**B — a UNC path is rooted by either separator.** The separator was backslash-only, so
`\\server/share` — which Windows resolves exactly like the backslash form — passed. It is now
`[\\/]`.

**C — extended-length and device roots are their own branch.** `\\?\UNC\server\share` passed: `?`
is not a host character, and no branch described a Windows extended or device root. `\\?\` and
`\\.\` are now matched explicitly. `\\?\C:\...` was already refused, but only because the
drive-qualified branch happened to see `C:\` inside it — luck rather than intent, and it is now
covered twice on purpose.

**D — the differential claim is scoped.** The V01-009 entry above said behaviour changed "on exactly
the seven LaTeX shapes and on nothing else". That reads as equivalence over all inputs, and the two
patterns are NOT equivalent outside the battery — the four shapes repaired here are the proof. That
sentence is now bounded to its enumerated corpus.

**What did NOT move.** The V01-009 achievement is preserved intact: all eight LaTeX shapes still
pass, including the row separator, the rule row, the optional-argument line break, the starred
break, consecutive separators, and a row beside a slash-bearing column. Drive-qualified detection is
byte-identical. No field is exempted — `evidence` is screened exactly as every other leaf, and the
caller still exempts only `target_root` and `clean_pdf_root` by name. `_screen_parent_record` keeps
its student-data, email, and phone probes unchanged, and `ABS_LEAF_RX` still has one use site in one
file.

One accepted narrowing, stated rather than hidden: because either separator now roots a UNC path, a
contrived LaTeX construction of the form `\\X/Y` — two backslashes immediately followed by a word
character, a slash, and another word character, with no intervening space — would refuse. Real LaTeX
puts whitespace, a bracket, a star, or another backslash after a row separator, and the battery
covers all five, so this costs nothing observed; it is recorded because it is a real edge, and
requirement 5 is worth more than it.

Versions and authorities. NOTHING moves, for the same reason as V01-009: the package contract stays
0.2.0 and the package check stays 0.2.0, both state the obligation as no absolute path beyond the
two declared roots, and neither ever described a separator grammar. This makes runtime satisfy that
standing obligation MORE completely, not differently. `PROGRAM_KERNEL_VERSION` stays 0.3.0, and the
ledger, chain seed, runbook, policy, both epochs, the selector, both profiles, the CLI, and the
entire Weekly family are byte-identical. Only this file and one script have new bytes across both
V01-009 and V01-009A.

Evidence. `--self-test` OK. The battery is now twenty-nine cases asserted in both directions —
twelve that must pass (eight LaTeX shapes, two relative paths, a non-drive colon, a mid-string
slash) and seventeen rooted shapes that must refuse (six UNC forms including the mixed separator and
one embedded in prose, three Windows extended/device roots, three drive-qualified forms, and five
POSIX forms including `/etc`, `/file.txt`, and bare `/`). Six end-to-end cases now drive
`validate_path` through the real `_screen_parent_record`. A temp-only three-way matrix over those
twenty-nine cases, guarded by assertions that both historical patterns are reproduced uncorrupted,
shows V01-009A closing five gaps the V01-009 shape left open — the mixed-separator UNC root, the
extended UNC root, `/etc`, `/file.txt`, and `/` — while changing no LaTeX verdict. Zero mismatches
against intent. The pilot roots were not opened, and production was not resumed.

## Courseware Context Gateway — read-only candidate (2026-08-30, GCS-M1.1A-V3-READ-GATEWAY-001)

A new v3-owned surface, added as a CANDIDATE in an isolated linked worktree on
`candidate/gcs-context-gateway-001` from `37ab1c6`. **Nothing here is accepted, integrated, selected,
activated, or connected to any model, and no real course has been inspected through it.**

**Why it exists.** Governed Courseware Studio M1.1 needs a way for a future Studio client to ask this
repository what a course project contains and to obtain the exact bytes of one page a human chose.
Matthew Hester separately authorized this narrow foundation tranche while Studio M1 R3 remains
unaccepted, on the explicit ground that it modifies no Studio product, connects no model, transmits no
course content, and begins no M2.

**What was added.** One versioned protocol identity
(`curriculum-agent-courseware-gateway/v0.1`), three operations (`capabilities`, `inspect_course`,
`prepare_context`), a governed contract (`contract:courseware_gateway`, lifecycle `proposed`), its
model document, an engine, a one-request-per-process transport, a focused validator, and a marked
synthetic fixture carrier. Two new directories were created for it —
`contracts/integration/` and `checks/integration/` — as a place to keep an integration seam's records
together. **They are directories, not domains.** The seam is owned by the AUTHORING lane, exactly as
the contract's `owner: authoring` records, and it introduces **no third owner lane**: `docs/run-model.md`
still has exactly two, `authoring` and `assessment_production`, and nothing here revises that.

**What did NOT move.** No existing Authoring, Assessment Production, Polish, render, approval, or
release behaviour; no existing authority control; no Course Draft contract; no real course root; no
Studio file; and no operational status. `migration/operational-migration-status.yml` is deliberately
untouched: `check:operational_migration_status` is keyed to ACTIVE RUNBOOKS and their executors, and
this candidate declares no runbook, so the status record mechanically requires no entry. Adding one
would have asserted an execution posture nobody granted. The only edits outside the new files are the
two registry rows the 1:1:1 rule requires, the provenance rows the foundation walk requires, this
entry, and the suite enumeration that keeps a registered check from escaping its proof.

**Doctrine choices worth recording, because each could have gone the easy way.**

*The private lexicon was not restated — and the supplements are declared rather than hidden.*
Classification takes its private-assessment, key, rubric, bank, secure, and solutions vocabulary from
`scripts/_boundary_terms.py`, the shared boundary core, so that lexicon keeps one home. But the
instructor / student / LMS / assessment path-token sets **are** provider-specific supplemental terms
living in the gateway, and the records now say so instead of claiming "no parallel scanner". The core
answers a different question — what may sit on a public surface — and does not name those carriers by
path token, which is exactly what a context provider has to screen. The supplements widen refusal
only: a destination the core rejects stays rejected whatever they say.

*The canonical plan digest is NOT recomputed.* Reproducing `polish_workbench.canonical_digest` would
have introduced a second digest implementation, which this repository refuses, and importing the
Polish workbench would have imported a write-capable module into a surface that claims it cannot
write. Instead the three governed records are cross-checked for exact agreement on plan id, plan
digest, approval id, approval scope, course, and target root, and every delivered byte is verified
against the receipt. The limitation is stated in the contract, the model, and every response's
`limitations` list rather than papered over.

*A moved draft refuses.* The receipt's recorded `course_root` must be the selected root, exactly as
the Course Draft kernel's own rerender binding holds. A copied or relocated packet is not the governed
draft its records describe, and a context provider that read one anyway would be the first component
in this repository to disagree with that rule.

*The artifact surface is the receipt, not the filesystem.* The inventory is exactly
`receipt.staged_pages`. Shell pages, generated navigation, assets, `_site`, and every private record
are outside the surface by CONSTRUCTION rather than by exclusion list, because the only enumeration is
the approved plan's own record of what it bound. There is no fallback to directory discovery anywhere,
and an unrecognized root does not leak so much as a filename.

*Three private reads, and no fourth is reachable.* The gateway may open exactly
`_state/course_draft/production_receipt.yml`, `approved_plan.yml`, and `approval_record.yml`, by fixed
relative name. That is enforced by a module constant, by an assertion at the one resolution seam that
can reach `_state`, and by a static check; every record-supplied or caller-supplied destination goes
through the default path, where a `_state` destination is refused as a private carrier. Those three
are Authoring-lane GOVERNANCE records, and they are projected through a fixed field allowlist — bind,
do not absorb — so no human name, approval id, plan digest, absolute path, or record body reaches a
response.

**How "it writes nothing, and discovers nothing" is established.** Four independent levels, all run
by the focused validator. Statically, the engine opens files at exactly **one** call site, in binary
read mode, and carries no mutation, subprocess, socket, network import, environment read,
dynamic-execution, or **directory-enumeration** construct — and the detector is itself proved
non-vacuous by firing it on a probe for every family it claims to catch, so a clean result means
"absent" rather than "unmatchable". By **recorded access**, unlisted private-looking sentinel files
are planted in the synthetic carrier and all three operations are driven under a recording audit hook,
proving no sentinel was opened, no sentinel byte or filename reached a response, no
directory-enumeration event was raised at all, and every file opened inside the carrier is either a
governance record or a receipt-listed artifact. At the interpreter, the
transport installs a `sys.addaudithook` guard that refuses write-mode opens, filesystem mutations,
link operations, subprocesses, native calls, and every network syscall; the ordering is load-bearing
and is asserted, because a guard installed before the imports would correctly refuse the bytecode-cache
write a first import performs. Dynamically, the fixture tree, the candidate's own gateway sources, and
the synthetic carrier are hashed before and after EVERY operation and proved byte-identical.

**The route posture is a ceiling, not a decision.** Cloud inference is denied unconditionally; local
and department inference are `human-review` and drop to `deny` on any unclean source-use, licence, or
drift signal. Public availability, a citation, an open licence label, and a declared site URL are
explicitly not cloud permission. The gateway cannot widen this and does not try; only a later,
separately human-approved contract can.

**Evidence (as corrected in R1; see the correction entry below).** `validate_v3_bootstrap.py` is
0 ERROR. All evidence is SYNTHETIC-FIXTURE evidence: no real course, private assessment, key, rubric,
LMS, or student material was opened at any point, no model was connected, no network call was made,
and nothing was committed.

## Courseware Context Gateway — correction R1 (2026-08-31, GCS-M1.1A-V3-READ-GATEWAY-001-R1)

Independent review of the candidate above found seven repairable defects. All were repaired inside the
same parked worktree, inside the same file envelope, with no new path added and none deleted. The
candidate remains a CANDIDATE: nothing is accepted, integrated, selected, activated, committed, or
model-connected, and the canonical suite was NOT run in this mission.

**A — the whole-root walk is gone.** The first revision recomputed the receipt's whole-tree source
digest by walking the carrier. That is indistinguishable, at the filesystem, from generic discovery:
it opened and hashed every file it reached, including files no governed record lists, whatever they
were named. No exclusion list repairs that, because an exclusion list is a denylist and this surface
owes an allowlist. `source_tree_integrity()` was removed outright, along with the now-dead
`maxRootFiles` limit and the `source_tree_drift` warning code, and the engine now contains no
`os.walk`, `listdir`, `scandir`, `glob`, `rglob`, or `iterdir` at all. It opens exactly one call site,
reaching only the three fixed governance records and receipt-listed artifacts that have already passed
shape, containment, classification, media, and size screening. The absence is REPORTED rather than
disguised: `sourceTreeIntegrity` returns status `unknown`, `matches: null`, `filesHashed: 0`,
`measured: false`, and a basis string saying the walk was declined on purpose — which is explicitly
not drift evidence, because the binding gate is the selected artifact's receipt digest against its
observed byte digest. A screened private/instructor artifact is now classified from receipt metadata
alone and is never opened, hashed, or stat-ed for content.

**B — a hostile destination refuses the operation and is never echoed.** Previously a receipt
destination that could not denote a contained file became a non-selectable inventory row whose label
was the hostile string — putting attacker-chosen text into a client's response. It now makes the
governed record MALFORMED and fails the whole operation; only the staged-page row index and the typed
code leave the gateway. The grammar also grew two shapes it had been catching only by luck: Windows
extended-length (`\\?\`) and device (`\\.\`) prefixes are now matched explicitly, and reserved
device stems (`NUL`, `CON`, `COM1`…) are screened by segment — `nul.qmd` is the device too, so such a
destination denotes no contained file while passing every traversal test.

**C — the authority claim is now exact and bounded.** The gateway never performed canonical Course
Draft validation, and the records now say so. `SAFETY_PROJECTION` is a closed, declared-as-data subset
— published verbatim by `capabilities`, naming the three authoritative validators it does NOT run and
why they are not imported (they would pull write-capable Authoring modules into a read-only surface).
The projection also gained the checks it was missing: the exact approval question, the permitted
decision source, exactly the four `covers`, all ten negative-authority keys **present** as well as
false, the forbidden authority claims, refusal when `revoked` is true, the digest-scoped summary
binding, the receipt's four authority bindings, and complete all-true ceilings in both plan and
receipt. The handful of authoritative constants the gateway restates are proved EQUAL to the owning
checkers' own constants, so they cannot drift.

**C(ii) — the positive fixture is now structurally valid.** It previously failed
`check:course_draft_plan_structure` on two points: a prose `delivery_pattern` where the grammar has a
closed vocabulary, and a `production_scope` using a retired `worked_examples` range instead of
`worked_examples_floor` with `per_unit_exceptions`. Both are corrected, `supplements_note` moved
inside `source_posture` where the contract puts it, and the validator now asserts the materialized
plan, approval, AND receipt against all three authoritative structural validators.

**D — source-use evidence matches current authority.** The posture facts are value-pinned
(`zero_cost_required`, `course_site`), every required source field is required, the access-status and
licence-status vocabularies are enforced, an open source must record an HTTPS address, and a verified
licence must carry its verification date. Each has its own refusal case. An unverified licence stays
visible and closes local, department, and cloud routes together.

**E — JSON and root locality are genuinely strict.** The transport no longer uses `json.loads`: a
duplicate object key at any nesting depth, NaN, Infinity, -Infinity, trailing content, a second value,
and a non-object top level are each refused. UNC (both separator forms), extended-length,
device-namespace, drive-relative, and reserved-device roots are refused ON SHAPE before any `lstat`,
`realpath`, `stat`, or `open` — proved by a recording audit probe showing ZERO filesystem access —
which matters because merely stat-ing a UNC path on Windows would initiate an SMB connection and make
`networkUsed: false` false. Refusals now echo `requestId` and `operation` when both are safely
recoverable, and echo neither when they are not: correlation is worth less than an echo channel.

**F — four overstated claims retracted.** The transport no longer claims stdin data cannot reach a
crash dump (it can; what a closed argument surface buys is narrower and is now stated as such).
Line-boundary truncation is no longer described as sentence-boundary truncation. The "one core, no
parallel scanner" claim is replaced by an exact account of which half is reused and which half is
supplemental. And nothing now claims the gateway establishes full Course Draft validity or authentic
human identity.

**Evidence (superseded by R2 below).** `validate_v3_courseware_gateway.py`: 194 cases, 0 errors,
0 skips at the time.
`validate_v3_bootstrap.py`: 0 ERROR. `git diff --check`: clean. The canonical suite was deliberately
NOT run in this mission and its 19 errors from the prior run remain unresolved and un-attributed; the
suite is not called green. All evidence remains synthetic-fixture evidence: no real course, private
assessment, key, rubric, LMS, or student material was opened, no model was connected, no network call
was made, no baseline worktree was created, and nothing was committed.

## Courseware Context Gateway - correction R2 (2026-08-31, GCS-M1.1A-V3-READ-GATEWAY-001-R2)

Independent R1 review found eight residual defects in identity, projection, and snapshot binding. All
were repaired inside the same parked worktree, inside the same 19-path envelope, with no path added
and none deleted. The candidate remains a CANDIDATE: nothing accepted, integrated, selected,
activated, committed, or model-connected, and the canonical suite was NOT run.

**A - complete path and root identity.** The destination grammar had been leaning on a diagnostic
cleaner that tolerates TAB, LF, and CR. It now screens every C0 control and DEL explicitly, plus the
Windows-invalid filename characters `< > : " | ? *` - the colon being load-bearing, because
`notes/a.qmd:evil` is an NTFS alternate data stream that traverses nothing, escapes no directory, and
still names a different byte stream than the record claims. Duplicate identity moved to an
NFC-normalized, case-folded key, so a case-only alias (one file on Windows, two on Linux) refuses
rather than issuing two artifact ids for one file. Root acceptance on Windows became POSITIVE - only a
fully qualified local drive root - so `\root` and `/root`, which are rooted on the process's current
drive, are refused with UNC, device, extended-length, and drive-relative forms. The selected root's
existing ancestors are now swept for symlink/junction/reparse indirection and the resolved real path
must equal the requested absolute path, mirroring the Course Draft kernel's own target-root rule.

**B - the receipt is validated whole, before anything is displayed.** Validation used to happen inside
the display loop, so `maxInventoryItems` bounded what was CHECKED as well as what was shown - a caller
could hide a malformed or non-public row by asking for fewer items. It is now two passes. Pass one
examines every row with no file opened: a mapping row, a governed slug unit id outside the
compiler-reserved set, a bounded single-line scalar title, a lowercase 64-hex digest, a safe
destination, the exact closed route `notes/<unit_id>.qmd`, deliverable public classification, and no
duplicate. Any defect makes the receipt malformed and refuses the whole operation. Pass one then
computes a receipt-manifest fingerprint over every validated row; pass two applies the limit and opens
only displayed public pages. Because pass one opens nothing, "a private page named in the receipt is
never read" became structural rather than aspirational.

**C - the positive fixture is now output the kernel could actually have emitted.** It previously
staged pages at `notes/unit-01-sampling-distributions.qmd`, which the current bundle checker's closed
route vocabulary (`notes/<unit_id>.qmd`) forbids, and it listed an instructor page among the staged
pages. Unit ids now match their destination stems, the instructor page is UNLISTED - present in the
carrier so the non-access proof has something attractive to find, and inserted by mutation to prove a
non-public row refuses the whole carrier - and the validator proves the staged projection against the
bundle checker's own constants rather than asserting it.

**D - the snapshot binds the whole response.** `courseSnapshotId` covered course identity and the
displayed inventory only, so a change to an omitted row, a source posture, or safe metadata could move
the response while the identity stayed put. It now covers the projected metadata, the full manifest
fingerprint and row count, the declared limit, the displayed inventory with expected and observed
digests and binding/selectability state, normalized source-use evidence, and every route-affecting
warning code. Six mutation regressions prove it moves; a repeated inspection proves it does not drift
on its own.

**E - projection is a typed allowlist, not a serializer.** `_json_safe` was doing duty it was never fit
for: it recurses a nested mapping into a response, which is how a whole record body escapes through a
field meant to hold a short string. Every projected value now passes a typed projector fixing type,
vocabulary, length ceiling, and control/path-shape policy; a mapping or list where a scalar belongs
projects as `unknown` and is never copied. The v0.1 slice dropped `audience`, `courseIntent`, and
`contactPattern` - authored prose that identifies no carrier. The "no human name" claim was too broad
and is now exact: no approval, operator, or recorder identity is returned, while bounded bibliographic
author/organisation attribution IS, as source-use evidence.

**F - source-use and route semantics closed.** The source-id slug grammar is enforced and proved equal
to the plan checker's constant; required fields must be scalars, not merely truthy; URLs are parsed
strictly for HTTPS scheme, a well-formed host, and NO userinfo, because
`https://trusted.example@evil.example/x` displays one host and reaches another. The v0.1 CLEAN posture
is now stated as a rule - every source `open_verified` with a `verified` licence and a usable date, and
no warning at all - and everything softer, including a posture declaring no sources, closes local and
department inference to deny. Cloud stays denied unconditionally.

**G - the two review judgments resolved.** `sourceTreeIntegrity` no longer appears on any per-course
response: nothing about that course was measured, and a field reading `status: unknown` beside real
findings invites a reader to treat an absence as a finding. The limitation is declared once, in
`capabilities`, as `wholeTreeIntegrityMeasured: false` with a basis string. `course_root_mismatch` is
preserved for moved, copied, or relocated drafts: a Studio client must surface that typed refusal, and
the gateway will not silently rebind or fall back.

**H - protocol and documentation accuracy.** `callerSuppliedPathsAccepted` became
`callerSuppliedArtifactPathsAccepted`, because the selected ROOT is caller-supplied and only the
artifact path never is. Protocol identity stays `curriculum-agent-courseware-gateway/v0.1` and
lifecycle stays `proposed`.

**A defect in this session's own tooling, recorded rather than quietly fixed.** Several R2 patch
scripts wrote their line-ending normalization with doubled backslashes, so instead of normalizing
line endings they rewrote the two-character newline escape inside Python string literals into the
four-character carriage-return-plus-newline escape (spelled out here rather than shown, so no future
repair pass can damage this sentence the way it damaged the code) -
42 occurrences across the engine and the focused validator. It was caught by a failing test, not by
inspection: the citation-index case began splitting delivered text on a sequence that no longer
occurred. Every occurrence was reverted, the three literals in the line-ending portability case where
a CR is genuinely meaningful were restored and rewritten as character codes so no future
normalization pass can touch them, and all subsequent patching used byte-level normalization only.
No claim was published from the affected state.

**Evidence.** `validate_v3_courseware_gateway.py`: **276 cases, 0 errors, 0 skips**.
`validate_v3_bootstrap.py`: 0 ERROR. `git diff --check`: clean. The canonical suite was deliberately
NOT run in this mission and its 19 errors from the earlier run remain unresolved and un-attributed;
the suite is not called green. All evidence remains synthetic-fixture evidence: no real course,
private assessment, key, rubric, LMS, or student material was opened, no model was connected, no
network call was made, no baseline worktree was created, and nothing was committed.

## Courseware Context Gateway - correction R3 (2026-08-31, GCS-M1.1A-V3-READ-GATEWAY-001-R3)

Independent R2 review found seven residual defects: a projection escape, a refusal-message leak, a
correspondence rule that had drifted from current v3 authority, three unbounded auxiliary surfaces
with a quadratic among them, an incomplete snapshot basis, an unreachable advertised capability, and
several stale claims. All were repaired inside the same parked worktree, inside a SEVEN-path envelope
(the other twelve pinned paths are byte-identical). The candidate remains a CANDIDATE: nothing
accepted, integrated, selected, activated, committed, or model-connected, and the canonical suite was
NOT run.

**A - one safe course id.** Artifact identity and the delivered context item's `courseId` were derived
from `plan.course.course_id` directly, so a mapping, list, absolute path, control-bearing string, or
oversized value in that field bypassed the typed allowlist that every other field passed through -
including into a successful `prepare_context` response. There is now exactly ONE read of the raw
field, inside `project_metadata`; everything downstream takes `safe_course_id(metadata)`. Five
end-to-end cases poison the field, inspect, then prepare using the artifact id and snapshot the
inspection itself issued, and prove the poison reaches neither response; a static assertion pins the
single read site.

**B - refusal messages echo nothing.** A malformed `schema_type` was reduced through the diagnostic
cleaner and returned. A reducer bounds length and shape; it is not a licence to return a fragment of a
record this gateway has already decided is malformed. The refusal now names only two constants of the
gateway - the fixed record reference and the expected schema - and records `declaredValueEchoed:
false`. Five adversarial declarations (nested body, absolute path, controls, oversized prose, list)
prove nothing reaches stdout, stderr, or the refusal evidence.

**C - correspondence realigned with current v3 authority.** The gateway's rule had drifted from
`scripts/_course_draft.py` in two ways that both mattered. It DISCARDED the query, so `?edition=4` and
`?edition=5` were the same destination and an approved source covered a page nobody approved. And it
did not remove dot segments, so `/book/os/../outside` looked like a descendant of `/book/os` while
addressing something else. The owner's rule is now restated verbatim - tuple form, lowercase scheme
and host, default port stripped, RFC 3986 dot segments removed, one trailing slash removed, query
preserved, fragment dropped, userinfo making a URL correspond to nothing - and still not imported,
because that module is write-capable. Correspondence is decided on canonical TUPLES rather than
display strings, since rendering to a string is how the query was lost. A twelve-case differential
matrix is compared against the owner's own helpers, so a divergence is a test failure.

**D - auxiliary surfaces bounded, and a quadratic removed.** v0.1 now declares three ceilings, all
published in capabilities: 128 declared sources, 2,048 characters in a source URL, 1,024 citation
headings. Each REFUSES rather than truncating, because silently shortening provenance or a citation
index hands a caller something incomplete that looks complete. The deadline is checked while
projecting sources and while scanning citation lines. Duplicate-heading slug assignment restarted its
suffix search at 1 for every duplicate - O(N^2) on caller-influenced content, which is a
denial-of-service shape whether or not anyone means it that way - and is now amortized O(1) with a
per-base counter. A 900-duplicate page indexes completely with unique monotonically suffixed slugs,
and measured scaling across 200/400/900 duplicates is linear.

**E - snapshot completeness and capability accuracy.** `rootRef` is response-visible carrier identity
and moves when the carrier does, so it is now bound into `courseSnapshotId`: two byte-identical
courses at different governed roots produce a different rootRef, artifactId, and snapshot, and an id
issued against one refuses against the other. `text/plain` and `.md` were removed from the advertised
capability: the current Course Draft closed route is exactly `notes/<unit_id>.qmd`, so both described
a capability no carrier could exercise - a promise a client could plan around and never obtain.

**F - the empty source posture is a named ambiguity.** An empty `open_sources` list keeps local,
department, and cloud routes denied, and now raises the closed `no_declared_sources` warning, bound
into the snapshot. v0.1 cannot distinguish a course that intentionally cites nothing from a posture
that was never completed, and the two carry opposite risk. Naming the ambiguity is what lets a later,
separately authorized affirmative completeness declaration resolve it; inventing an upstream
completeness fact here would foreclose that. No Course Draft authority was modified.

**G - stale claims corrected.** "No human name" became the exact claim: no approval, operator, or
recorder identity is returned, while bounded bibliographic attribution is. The description of
per-course responses returning `status: unknown` with zero files hashed was replaced - no per-course
integrity block is returned at all. "Every byte/item/deadline ceiling" now names the source and
citation ceilings too. The source-matching description now states dot-segment and query equivalence.

**The same tooling defect recurred, and is recorded rather than quietly fixed.** In R2 a patch script
wrote its normalization with doubled backslashes and rewrote newline ESCAPES inside string literals
instead of line endings. In R3 the identical mistake was made again, in a bytes literal, damaging
seven escapes in the engine and one in this file. A failing test caught it both times, and no claim
was published from either affected state. The response was structural: all ad-hoc normalization was
replaced with one shared helper that operates on real newline characters and REFUSES to write any file
containing the damaged four-character sequence, so a third occurrence cannot be written to disk.

**Evidence.** `validate_v3_courseware_gateway.py`: **314 cases, 0 errors, 0 skips**.
`validate_v3_bootstrap.py`: 0 ERROR. `git diff --check`: clean. The canonical suite was deliberately
NOT run in this mission and its 19 errors from the earlier run remain unresolved and un-attributed;
the suite is not called green. All evidence remains synthetic-fixture evidence: no real course,
private assessment, key, rubric, LMS, or student material was opened, no model was connected, no
network call was made, no baseline worktree was created, and nothing was committed.

## Courseware Context Gateway - correction R4 (2026-08-31, GCS-M1.1A-V3-READ-GATEWAY-001-R4-DIFF)

Independent R3 review found evidence, contract, and validation-harness discrepancies: claims that
outran what had been measured, an advertised capability the runtime had already withdrawn, a
malformed limitation sentence, an over-broad identity claim, ceiling prose that described every case
as refusing, an inaccurate bytecode claim, an incomplete list of proof inputs, and a root-identity
proof far weaker than the phrase it published. All were corrected inside the same parked worktree,
inside a SIX-path envelope (the other thirteen pinned paths are byte-identical). NO GATEWAY-ENGINE
BEHAVIOR CHANGED: the protocol, gateway version, runtime behavior, classification, routing posture,
recognition rules, snapshot algorithm, and fixture content are all untouched, and
`scripts/_courseware_gateway.py` is byte-identical to its R3 state. The candidate remains a
CANDIDATE: nothing accepted, integrated, selected, activated, committed, or model-connected, and the
canonical suite was NOT run.

**A - advertised media.** The engine had already narrowed to `text/markdown` in R3, but the contract
and the model still advertised `text/plain`. Both are corrected: the closed Course Draft route is
exactly `notes/<unit_id>.qmd`, so `.qmd` is the only extension a recognized carrier can present and
`text/markdown` the only medium reachable in v0.1. A focused static case (CG06M) now pins FIVE places
to one list - the runtime constant, the artifact extension map, the contract, the model, and the live
`capabilities` response - and fails if `text/plain`, any other `text/*` medium, or a bare `.md`
extension returns to an ACTIVE claim in either document. A retired medium may appear only on a line
that says so, with the literal marker RETIRED-MEDIUM. The detector was proved non-vacuous against
each of those re-advertisement shapes, and proved not to fire on ordinary documentation filenames
such as `security-model.md`.

**B - integrity wording.** The model's limitation bullet combined `status: unknown`, `matches`, and
`wholeTreeIntegrityMeasured` into one malformed sentence - a leftover from the revision that removed
the per-course block, spliced onto the sentence that replaced it. The posture is now stated exactly:
whole-tree integrity is NOT measured; `wholeTreeIntegrityMeasured: false` is published ONCE, in
`capabilities`, with an explicit basis; no `inspect_course` and no `prepare_context` response carries
a per-course integrity block at all; and that absence is NOT evidence of drift. `sourceTreeIntegrity`
was not reintroduced, and CG19 still asserts its absence from every response.

**C - identity wording.** CG15 published "no human name", which claimed more than the case tests and
more than this gateway should do. The bounded claim is now stated: no approval, approver, operator,
or recorder identity; no absolute path; no plan digest. Bounded bibliographic attribution - a
source's author or organisation - IS returned as source-use evidence and is MEANT to be visible.

**D - exact ceiling evidence.** The engine ceilings are preserved exactly as R3 set them. What
changed is that every ceiling is now proved INCLUSIVE at both sides of its exact boundary, and the
prose no longer describes every case as refusing: 128 declared sources project completely and 129
refuse; a valid HTTPS declared source URL of exactly 2,048 characters projects and one of exactly
2,049 refuses; 1,024 citation headings index completely and 1,025 refuse. Two of those boundaries
were not previously measured at all - the over-limit URL case used ceiling+8 characters with no
at-limit case beside it, and the over-limit heading case used ceiling+4 - so the exact refusal point
was inferred rather than observed. It is now observed.

**E - WITHDRAWAL: the 200/400/900 scaling claim.** The R3 entry above records that "measured scaling
across 200/400/900 duplicates is linear". THAT STATEMENT IS WITHDRAWN. No scaling was measured. What
R3 actually ran was a single wall-clock reading of one 900-duplicate page against a 60-second
ceiling, which is a hang guard and cannot carry a claim about algorithmic shape - least of all on a
synchronised, virus-scanned filesystem where a timing ratio is dominated by everything except the
algorithm. The R3 text is left standing as history and corrected here rather than edited there.

In its place stands a DETERMINISTIC operation-count proof that consults no clock. `_slugify` is
handed the `used` set it consults, so an instrumented set counts exactly how many membership and add
operations a run of N identical headings costs. The per-base-counter implementation spends at most
three set operations per assignment - one `base not in used`, one `slug in used`, one `add` - so the
documented bound is the linear function f(N) = 3N. Measured: **599 operations at N=200, 1,199 at
N=400, and 2,699 at N=900**, against bounds of 600, 1,200, and 2,700. The restart-at-1 search this
replaced re-walked every suffix already issued, costing about N(N+1)/2 - roughly 20,100, 80,200, and
405,450 operations - so the two shapes are separated by more than two orders of magnitude at N=900
and nothing about machine speed, load, or filesystem can move the counts. The wall-clock check is
retained ONLY as a generous liveness ceiling, and now says so in its own case title.

**F - no bytecode, and three write claims kept apart.** `sys.dont_write_bytecode = True` is now set
in the focused validator before any repository-local import. The validator docstring and the check
record previously ran three different claims together, letting the weakest borrow the force of the
strongest; they are now separated: (1) THE VALIDATOR writes, and is authorized to - one ephemeral
working directory through `_scratch`, outside the repository, discarded in a `finally` block, with
nothing tracked and nothing inside this repository; (2) THE GATEWAY writes nothing at all, anywhere,
which is the load-bearing claim and the one the byte-identity guard, the recorded-access probe, and
the interpreter guard actually prove; (3) THIS FOCUSED INVOCATION leaves no bytecode cache in this
repository.

The transport's comments claimed the guard is installed late because "the guard would (correctly)
refuse the bytecode-cache write a first import performs". That was not true: `courseware_gateway.py`
already sets `sys.dont_write_bytecode` BEFORE it imports the engine, so its first import writes no
cache and the guard is not what prevents one. COMMENTS ONLY were changed there - no code - and the
ordering rationale is restated on its true footing: import and first-use machinery completes before
the hook exists, so the guarded window holds the request path and nothing else, and any refusal
inside it is attributable to the request. The same inaccurate sentence also stands in
`_courseware_gateway.install_read_only_guard`'s docstring; that file is OUTSIDE this mission's write
envelope and was deliberately left untouched, so the defect is recorded here as OPEN rather than
silently corrected.

A 132-entry inventory of `scripts/__pycache__` - path, size, SHA-256, and last-write time - was taken
before Phase A validation and proved IDENTICAL afterwards. Nothing under it was created, updated, or
deleted.

**G - declared proof inputs.** The check record claimed the fixtures, the engine, and the transport
were the only inputs. They are not: the focused validator also imports `scripts/_scratch.py`,
`check_course_draft_runtime_records`, `check_course_draft_plan_structure`,
`check_course_draft_approval_structure`, `check_course_draft_bundle`, and `scripts/_course_draft.py`,
and now reads the contract and the model document for the media-agreement case. All eleven paths are
declared, marked as PROOF INPUTS rather than fixtures, because a change in any one of them can change
this check's verdict.

**H - WITHDRAWAL: the "byte-identical carriers" claim.** CG350 published "the two carriers really are
byte-identical in content and manifest" on the strength of ONE artifact digest and a row count.
Strengthening the test refuted the claim: measured over both whole trees, the two carriers are NOT
byte-identical, and never could be, because the three governed records embed their own carrier root
by construction. THAT CLAIM IS WITHDRAWN. The property that is true, and is now measured, is that the
two carriers are PUBLIC-CONTENT-IDENTICAL at separate roots: they hold the same relative paths; every
public file is byte-identical; the only files that differ at all are the three private governed
records; each of those is proved to differ by its embedded root and by NOTHING else; the complete
public inspection evidence agrees, including the whole projected inventory and the full manifest row
count; and every selectable artifact is delivered from BOTH roots and proved identical in bytes,
digest, media type, and citation index. Measured: 5 public files, 3 governed records, 2 artifacts
delivered from each root. CG351 and CG352 are unchanged - the rootRef, artifactId, and
courseSnapshotId still differ, and an id issued against one still refuses against the other.

**The R2/R3 escape-corruption failure did not recur.** Every edit in this correction was a literal
byte replacement with an exact-occurrence assertion that refuses to write unless the count matches,
performed on file bytes rather than on decoded lines. No normalization pass ran, no whole file was
rewritten, and the CRLF convention of all six files was verified unchanged before and after: every
line ending in every one of them is CRLF, with LF count equal to CRLF count.

**Evidence.** `validate_v3_courseware_gateway.py`: **317 cases, 0 errors, 0 skips** (314 in R3, plus
CG06M, CG342A, and CG348). `validate_v3_bootstrap.py`: 0 ERROR. `git diff --check`: clean. Exactly
six paths differ from their R3 pins; the other thirteen are byte-identical. The canonical suite was
deliberately NOT run in this mission, and its 19 errors from the earlier run remain unresolved and
un-attributed; the suite is NOT called green. Under the same mission a detached baseline worktree is
created at the pinned canonical commit for a DIRECT comparison of the four validators that failed in
that earlier run; that differential is reported in the mission return and nothing is asserted about
it here. All evidence remains synthetic-fixture evidence for this vertical: no real course, private
assessment, key, rubric, LMS, or student material was opened, no model was connected, no network call
was made, and nothing was committed.

## Courseware Context Gateway - correction R5 (2026-09-01, GCS-M1.1A-V3-READ-GATEWAY-001-R5-R1)

Independent review of R4 accepted its behavioral corrections and found a further set of ACTIVE
STATEMENTS that had outlived what they described. **R4's corrections remain valid and stand**; none
is revised here. What follows corrects wording that was still wrong, plus one proof that asserted
less than its title claimed. The candidate remains a CANDIDATE: nothing accepted, integrated,
selected, activated, committed, or model-connected, and the canonical suite was NOT run.

**A - the bytecode and guard-ordering explanation, at its last two sites.** R4 corrected this in the
transport but could not reach `scripts/_courseware_gateway.py`, which was outside that mission's
envelope, and recorded the omission as OPEN. It is now closed. `install_read_only_guard`'s docstring
claimed the guard must be installed late because it would otherwise refuse the bytecode-cache write a
first import performs. That is not the mechanism: the transport sets `sys.dont_write_bytecode` BEFORE
it imports the engine, so no import in that process attempts a cache write, and the guard is not what
prevents this transport's bytecode cache. The ordering is about SCOPE - installed after imports and
warm-up, the guard's protected window holds request processing and nothing else, so a refusal inside
it is attributable to the request rather than to import or first-use machinery. The same docstring
now states the filesystem surface exactly: every path is reached through `_stat`, which inspects and
reads no bytes, and `_read_bytes`, which holds the engine's single binary-read call site; `_read_bytes`
says the same of itself. The identical stale explanation in `docs/courseware-gateway-model.md` §9.2 is
corrected the same way.

**The engine change is DOCUMENTATION ONLY, and that is proved rather than asserted.** The pre-edit
bytes were reconstructed by reversing the two edits and confirmed to hash to the R4 pin
`90a8acbb6741915e22df0395b5613451035cf87091e724750078b3845926df6a`; both versions were then parsed,
every docstring stripped, and the ASTs compared - identical, 257,234 characters each. No executable
behavior, constant, import, control-flow, protocol, classification, recognition, routing, snapshot-
construction, or output difference is possible. `install_read_only_guard` behavior is unchanged, and
the engine still presents exactly ONE `open` call site to the static assertion that counts them.

**B - how the canonical suite actually invokes this validator.** R4's docstring and check record both
contrasted the focused run against "importing this validator as a module from the canonical suite".
The suite does no such thing: it LAUNCHES the validator as a SUBPROCESS,
`subprocess.run([sys.executable, <script>], cwd=ROOT)`. There is no module-import invocation to
contrast against, and the claim is withdrawn. The related implication is also corrected: the suite
does not pass `python -B` and does not export `PYTHONDONTWRITEBYTECODE=1`. Those flags, and R4's
before/after inventory of `scripts/__pycache__`, were ADDITIONAL evidence gathered for the focused
run, not a description of the suite's invocation. What holds in EVERY direct execution, with those
flags or without them, is the `sys.dont_write_bytecode` assignment the validator makes before any
repository-local import.

**C - what counts as an input, and what counts as a leak.** Three statements were too broad. "Every
input is the repository's marked synthetic fixture set" is now "every COURSE-SHAPED input", because
the three Course Draft structural checkers, the bundle checker, the correspondence helpers in
`_course_draft.py`, the `_scratch` helper, and the contract and model documents are genuine PROOF
INPUTS - a change in any of them can change this check's verdict, which is what makes them inputs.
They were already declared in the check record's `inputs` by R4-G; the docstring now agrees with it.
"The candidate's TRACKED gateway paths" is now "the EXPLICITLY ENUMERATED candidate gateway paths",
because several of the paths in `OWNED_PATHS` are untracked in this candidate and "tracked" was simply
the wrong word; the `OWNED_PATHS` comment says so too. And the leakage claim, previously "no absolute
path or course prose leaks into any message", now distinguishes the two cases it was running
together: a SUCCESSFUL `prepare_context` returns the selected public artifact's prose verbatim, which
is the entire point of the operation and is not a leak; what must not reach a refusal or diagnostic
field is an absolute path, a hostile planted value, or UNSELECTED course prose. No response returns
anything it did not return before.

**D - the root-identity property, at the two sites R4 missed.** R4 corrected CG350 and withdrew the
"byte-identical carriers" claim, but the enclosing function's docstring and CG351's description still
said "two byte-identical carriers" and "identical content". Both now state the property CG350
actually proves: PUBLIC-CONTENT-IDENTICAL carriers - same relative paths, byte-identical public files,
the three governed records differing only by the carrier root they embed, identical complete public
inspection evidence - which nonetheless yield a distinct rootRef, artifactId, and courseSnapshotId.
The identity algorithm and CG350's behavior are untouched.

**E - CG342A now proves preservation, not merely success.** The case was strengthened IN PLACE; no
case was added. Asserting that an inspection SUCCEEDED at the inclusive URL ceiling is a weaker
statement than its title made, because a ceiling that silently shortened the address it admits would
satisfy it. CG342A now requires, for a valid HTTPS source URL of exactly 2,048 characters: success;
`declaredSourceCount == 1`; exactly ONE projected source; `declaredUrl` equal to the COMPLETE input
URL; `canonicalUrl` equal to the complete expected canonical URL (this URL is already canonical -
lowercase scheme and host, no default port, no dot segment, no trailing slash, no query, no fragment -
so the two must be equal); and both returned strings at the full 2,048-character length. The
2,049-character refusal is unchanged.

**Scope notes carried from the R5 preflight.** The two `template_profiles/…quiet_math.*` files present
in canonical v3 are PROTECTED CONCURRENT STATE: recognized so this work could proceed, not accepted,
registered, selected, activated, integrated, or committed, and outside this candidate's authority.
They were verified byte-identical and untracked before and after every step and were never modified,
moved, staged, or adopted; the real Course Draft that references the profile was not opened. Separately,
the local checkout of the `matthewhester-site` repository and the governed-courseware-studio root were REMOVED from this
mission's blocking envelope, because neither is an input or an output of this work - no remaining
validator reads the site repository, and the Studio is not part of the R5 implementation or the
differential input set. An earlier R5 attempt stopped correctly, before writing, when that site
repository advanced by one legitimate commit; narrowing the envelope to the four repositories the
validators actually read is what let this correction proceed.

**Evidence.** `validate_v3_courseware_gateway.py`: **317 cases, 0 errors, 0 skips** - the SAME count as
R4, because no case was added and none removed. `validate_v3_bootstrap.py`: 0 ERROR. `git diff
--check`: clean. Exactly five paths differ from their R4 pins; the other fourteen are byte-identical.
`scripts/__pycache__` was inventoried at 132 entries before validation and proved identical after, by
path, size, SHA-256, and last-write time. All six files edited across R4 and R5 remain wholly CRLF,
and every edit was a literal byte replacement with an exact-occurrence assertion - no normalization
pass, no whole-file rewrite, and no recurrence of the R2/R3 escape corruption. The canonical suite was
deliberately NOT run and its 19 errors from the earlier run remain unresolved and un-attributed; the
suite is NOT called green. Validation is EVIDENCE, not acceptance: not integration, not selection, not
activation, not permission to connect a model, and not release.

## Courseware Context Gateway - targeted attribution R6 (2026-09-01, GCS-M1.1A-V3-READ-GATEWAY-001-R6-TARGETED-ATTRIBUTION)

R5 closed the correction work. R6 answered the question the corrections could not: whether the exact
canonical-suite failures recorded before this candidate existed behave any differently BECAUSE of it.
It was a read-only attribution mission. It implemented nothing, repaired nothing, and accepted
nothing, and it does not revise any statement above - the R1-R5 entries described the evidence state
as it stood when each was written, and they are closed through this append rather than edited.

**Bounded seams only.** R6 invoked the validators' OWN existing case functions and bounded battery
functions and nothing else. It did NOT run a complete validator, did NOT run
`validate_v3_run_plan.py`, and did NOT run `validate_v3_suite.py`. No test logic was copied,
rewritten, or patched: each pair imported the validator from the tree under test and called the
existing seam - `_v01_019_battery`, `_v01_019a_battery`, `_v01_008_battery`, the registered
`C1`/`C2`/`D3`/`E5`/`F1` cases, and `aw32()`. One runner of identical bytes drove both halves of every
pair, with the tested root as its only differing argument.

**The result: all eleven historical targets are PRE-EXISTING and NON-REGRESSION.** Each produced the
SAME outcome and the SAME semantic problem text at the clean detached baseline
(37ab1c6d109a1e8b872a82fb65a8102b6821a6c5) and in this candidate: **AW32, C1, C2, D3, E5, WG149,
WG150, WG272, WG280, WG281, WG282**. For gateway causal attribution each is classified
PRE-EXISTING / NON-REGRESSION. None is caused by this candidate. RP09 keeps the attribution it was
already given - PRE-EXISTING / NON-REGRESSION FOR CAUSAL ATTRIBUTION, with the R4 environmental
stop-condition note retained - and was NOT rerun in R6.

**Static causal isolation, computed independently in both trees.** Transitive repository-local import
closures: authoring preview **41** modules, profile calibration **13**, weekly instructor guide **82**.
Baseline and candidate closure SETS matched, every closure file was BYTE-IDENTICAL between the trees,
and NO gateway module appeared in any closure. The causal channel does not exist to be exercised.

**Registry isolation.** The candidate registry adds exactly two records - `contract:courseware_gateway`
and `check:v3_courseware_gateway` - taking it from 304 record ids to 306. Nothing was removed, and
with those two records pruned the candidate registry is structurally IDENTICAL to baseline. A
repository scan excluding the gateway-owned files found NO non-gateway runbook, control, control
profile, template profile, decision, or fixture selecting or referencing either id.

**Two expectations in the R6 mission prompt were inaccurate, and are corrected here rather than
quietly satisfied.** First, profile calibration was expected to carry no registry reference; its sole
`registries/` text hit is a COMMENT about `expected_skips.v3.yml` - a different registry, not one this
candidate modifies, and not a runtime read of anything. Second, authoring preview and the weekly
closure were expected to reach `polish_resolver` only through `_authoring_runtime`; `_authoring_runtime`
is NOT a cut vertex. `polish_resolver` stays reachable through `polish_workbench` in both closures and,
in the weekly closure, additionally through `check_authoring_profile_ratification`. Both facts hold
IDENTICALLY in baseline and candidate over byte-identical files, so neither bears on attribution.

**The Pair E case-set expectation was also inaccurate.** `_v01_008_battery` emitted **WG135 through
WG159 - exactly 25 cases** - in both trees. The mission prompt predicted six. The worker reported the
observed set and did NOT widen the run to reach it.

**Pair E's historical targets matched exactly.** WG149 and WG150 FAILED in both trees with
text-identical problem text after normalization of temporary paths and elapsed time only.

**Two NON-TARGET outcomes differed, and are recorded as neither a gateway regression nor a gateway
improvement.** WG135: baseline FAIL, candidate PASS. WG159: baseline FAIL, candidate PASS. Calling
either a gateway effect would be unsupported. The observed mechanism is a Windows headless-Edge
file-lock race on `render-scratch\b\user-data\Default\Collections\collectionsSQLite`: **23 baseline
cases and 21 candidate cases** carried `[WinError 32] The process cannot access the file because it is
being used by another process` cleanup failures, reported by the validator itself as PARTIAL CLEANUP.
The code and closure bytes under test were identical, and the two differing cases are baseline
failures becoming candidate passes. **No rerun was performed**, so the instability is observed and not
proved, and neither Pair E nor the weekly instructor guide validator is claimed stable, green, or
repaired.

**Nothing was written.** Every protected root and protected byte was re-verified before and after each
of the ten invocations and at mission end and was unchanged: canonical at 37ab1c6d... with its exact
two-file quiet_math sentinel, the detached baseline clean, this candidate's nineteen paths byte-
identical, and the four public input repositories at their pinned commits. NO repository write
occurred during R6 - the candidate's `scripts/__pycache__` held 132 entries before and after, identical
by path, size, SHA-256, and last-write time, and the baseline never had one. Profile calibration's own
F1 case independently PASSED in both trees: every published course tree it read was byte-identical
afterwards. All R6 orchestration and scratch lived in one mission-owned temp directory.

**Evidence identities.** R6 runner `runner.py`, SHA-256
`1d86913b2ce609aeec0e210a716c13f6a6b8a81d6b0a7e543f5c34050d0e0e73`. R6 report `r6_report.json`,
SHA-256 `0538d4380bef217876884b26b653011d1d9b09cf5286be3a5b245ffa1f5ca53d`.

**What R6 does NOT establish.** The canonical suite remains FAIL and was NOT rerun; its earlier errors
stand unresolved. R6 establishes ATTRIBUTION and nothing more: it is not repair, not suite greenness,
not candidate acceptance, not integration, not selection, not activation, not permission to connect a
model, and not release. `contract:courseware_gateway` and `check:v3_courseware_gateway` both remain
`lifecycle: proposed`, and the gateway remains inactive and disconnected from every model route.

## Quiet-math site-layout successor adoption (2026-09-01, GCS-M1.1A-V3-READ-GATEWAY-001-R10-QUIET-MATH-ADOPTION-CANDIDATE)

A SEPARATE governance tranche from the Courseware Context Gateway, stacked on the reviewed gateway
replay commit 2dc3c5220df0d2e00d6b12e99d68d403a8543a6d and touching none of the gateway's paths. It
adopts, as repository-owned and registered records, the two files that had been sitting untracked in
canonical since 2026-08-31:

- `template_profiles/site_layout.course_family_sections_quiet_math.yml` - 22,621 bytes, SHA-256
  `9162a8d5e5ef83d5ac756b8640564abfe8c02abd5c552f3e2d3a0e40407a29ed`, 366 LF / 0 CRLF;
- `template_profiles/style_assets/course_family_sections_quiet_math.css` - 11,079 bytes, SHA-256
  `a2e8c6c9fa1b1b43e0fbab1e14995de0edf512ce2a8e203616b1eaee939741fb`, 300 LF / 0 CRLF.

**Where they came from, and what they were not.** The pair first appeared in the canonical checkout
during the R4 gateway mission, at 20:16 on 2026-08-31, inside the window of a baseline validator run
that wrote nothing. They were NOT validator output: no v3 script references `quiet_math`, the run's
own no-write case passed with zero tracked-file differences, and the files were absent from both
local worktrees. They were protected concurrent state delivered into the Drive-hosted canonical root
from elsewhere, and every gateway mission from R5 onward treated them exactly so - hashed and left
untouched, never modified, staged, or adopted.

**What R8 found.** A read-only audit established that the profile is a coherent, hand-authored
successor record: id `template_profile:site_layout_course_family_sections_quiet_math`, version 0.5.0,
`succeeds` the registered 0.4.0 record, and pins its stylesheet by path AND digest - a binding that
holds exactly against the actual CSS bytes. It also established that the pair carried NO authority in
canonical: untracked, absent from the foundation registry (32 registered template profiles against
33 on disk), named by no epoch, decision, runbook, or plan, and referenced by no tracked file at all.
Its self-declared `lifecycle: active` was unbacked by anything. Its own text was candid about this:
no epoch names it, and it is reachable only by explicit plan override.

**What this mission supplies.** Matthew Hester's explicit adoption authority, and nothing broader. The
pair is copied byte-for-byte from canonical into this candidate (refusing overwrite, verified on size,
SHA-256, and LF/CRLF counts, with the canonical sources re-hashed afterwards and left untracked), the
profile is registered adjacent to its 0.4.0 predecessor, and both paths gain machine provenance. The
profile is now ACTIVE-BUT-UNSELECTED: available only through an explicit plan override. Version 0.4.0
remains active, byte-unchanged, and neither modified nor superseded; every plan that pinned it keeps
resolving exactly what it always did. No selector, epoch, decision record, runbook, control, or
operational-migration record was created or changed, and the standing default did not move.

**Portable identity.** A resolved Course Draft plan binds a template profile's record_sha256 over its
working-tree bytes, and this profile is already referenced through an explicit plan override, so its
byte identity is load-bearing. The exact YAML path is therefore pinned `text eol=lf` in
`.gitattributes`, preserving its existing LF identity across core.autocrlf settings. The rule is
exact-path on purpose: it does not repin the 0.4.0 predecessor, whose recorded digests must stay
valid, and it adds no broad `template_profiles` rule. The stylesheet was already covered by the
existing `style_assets/*.css` rule and is not repeated.

**Boundaries kept.** No real Course Draft and no private, assessment, instructor, LMS, student, key,
rubric, bank, or secure content was opened; the real course that references this profile through a
plan override was not inspected. The Courseware Context Gateway was neither accepted, integrated, nor
touched - this tranche is independent of it and can be disposed of independently.

**Evidence.** Clean-base checks on the untouched 2dc3c522 tree: bootstrap 0 ERROR, 1,457 source files,
308 foundation records; `check:template_profile_structure --self-test` 0 ERROR. After adoption, with
all six authorized paths in final form: the targeted profile check
(`--profile template_profiles/site_layout.course_family_sections_quiet_math.yml`) **0 ERROR**; the
complete template-profile self-test **0 ERROR**; bootstrap **0 ERROR, 1,459 source files, 309
foundation records**; `git diff --check` clean; no bytecode cache before or after. Registry records
308 -> 309 and provenance paths 1,457 -> 1,459, each new identifier present exactly once. The
gateway focused validator was deliberately NOT run - this tranche changes nothing it reads - and the
canonical suite was not run and remains not green. Validation here is EVIDENCE, not selection, not
epoch activation, not publication, not release, and not acceptance of anything beyond what Matthew
explicitly authorized: registration of an available, unselected successor profile.

## Courseware Context Gateway - live status reconciliation R12 (2026-09-01, GCS-M1.1A-V3-READ-GATEWAY-001-R12-STATUS-RECONCILIATION)

A truthfulness correction, not a change of authority. R11 fast-forwarded canonical main STRICTLY through
gateway commit 2dc3c5220df0d2e00d6b12e99d68d403a8543a6d and quiet-math adoption commit
ced52c2af4b3dcf1f4e59affb6ffea561d2357ac, leaving canonical HEAD at ced52c2a with tree
9c58f03a377954ad5122978dc91c9c6f64ce848a. Post-integration focused results in canonical: the gateway
validator ran 317 cases with 0 errors and 0 skips; the targeted quiet-math profile check reported 0
errors; the template-profile self-test reported 0 errors; bootstrap inventoried 1,459 source files and
309 foundation records with 0 errors. The quiet-math profile pair is tracked, active, and UNSELECTED;
version 0.4.0 remains active and byte-unchanged.

After that fast-forward, the live contract and model still carried present-tense statements that the
gateway was "not integrated" and listed integration among future reserved decisions. Those were true
when R1-R10 recorded them and are now false. R12 corrects ONLY that framing, in the contract's opening
comment and `human_reserved` block and in the model's opening status note. Canonical inclusion of the
gateway is REPOSITORY INTEGRATION and nothing more.

What did NOT change, and is not implied: `contract:courseware_gateway` and `check:v3_courseware_gateway`
remain `lifecycle: proposed` / `status: candidate`. No acceptance, selection, activation, real-course
inspection, model or inference route, publication, release, or final M1 acceptance occurred, and none
is recorded here. No gateway code, transport, check, registry entry, machine provenance, suite wiring,
lifecycle value, quiet-math record, decision, runbook, control, or profile was touched. The canonical
suite was NOT run and is not claimed green. R1-R10 provenance above is historical and byte-unchanged;
the original 191,040 bytes of this file are an exact prefix of the file as it stands after this append.

## Quiet-math standing default (2026-09-10, CURR-QUIET-MATH-DEFAULT-V01-001)

Matt Hester's in-session owner decision ("yes - let us go ahead with quiet math") makes the quiet
inline-mathematics presentation the standing Course Draft site selection for new plans. Two records are
added and nothing existing is edited except the mutable selector, the registry, the line-ending pins,
and documentation:

- `decisions/authoring/course_draft_default_epoch.2026-09-10.yml` - the new immutable epoch, succeeding
  the 2026-08-09 epoch by path and digest, with the standing instructional baseline unchanged.
- `template_profiles/site_layout.course_family_sections_quiet_math_standing.yml` - version 0.6.0, the
  0.5.0 quiet-math record re-issued unchanged in every declaration and in the stylesheet digest it pins,
  as a byte-distinct record that carries the two-way standing-default binding to the new epoch.

**Why a re-issued record.** `check:course_draft_plan_structure` verifies the binding two-way: a profile
an epoch pins must name that epoch back. The 0.5.0 record was written override-only and names no epoch,
and two approved plans pin its bytes by `record_sha256`; adding the binding to it would have refused
those plans at revise, produce, and render. The catalogue's rule is add, never edit. The 0.5.0 and 0.4.0
records and the stylesheet stay active and byte-unchanged, and every plan that pinned them keeps
resolving exactly what it did.

**Portable identity.** The new record's exact path is pinned `text eol=lf` before first use; the epoch is
covered by the existing `decisions/**` pin. The selector lists the 2026-08-09 epoch as superseded and
keeps it on disk as the resolution authority for every plan that recorded it.

## Course offering interpretation record - PROPOSED candidate (2026-09-24, CURR-OFFERING-INTERPRETATION-RECORD-V01-001)

Mission revision 1, prepared by Codex after its independent review of CURR-SYLLABUS-CONFIGURATION-DESIGN-V01-001
and Matt Hester's reply "approved" to an amended, synthetic-only record-and-derivation tranche. Implemented by
Claude Code (Opus 5.5) for Codex review. Nothing here is accepted, integrated, selected, or activated, and no
existing consumer, kernel, plan grammar, baseline, profile, epoch, selector, or historical fixture changed.

| File | v2 source | Disposition |
|---|---|---|
| `contracts/shared/course_offering_interpretation.yml` | - | v3-native (proposed contract: the record grammar, named fields, typed rules, precedence, classification, destinations, identity, revisions) |
| `checks/shared/course_offering_interpretation.yml` | - | v3-native (proposed check record) |
| `scripts/_course_offering_interpretation.py` | - | v3-native (the record's rules and the three request-fragment derivations) |
| `scripts/check_course_offering_interpretation.py` | - | v3-native (the registered checker; `--self-test` over the committed fixtures) |
| `scripts/validate_v3_course_offering_interpretation.py` | - | v3-native (the focused synthetic proof) |
| `examples/course_offering_interpretation_fixtures/**` | - | v3-native (synthetic records, cases, README; `inputs/hist-3190-seminar-syllabus.md` and `inputs/data-2990-outline.md` copied byte-identical from the predecessor design record's synthetic inputs; `inputs/hist-3190-schedule.yml` new and synthetic) |

Registration lines were added to `registries/available_foundation.v3.yml` (one contract and one check entry),
`scripts/validate_v3_suite.py` (one validator, one check self-test, four obligation entries), and `.gitattributes`
(three exact-path pins). The machine-readable `migration/provenance.v3.yml` rows for these files are NOT part of
this candidate: that file is outside the mission's allowlist, so the bootstrap validator reports each new file as
missing provenance until an authorized change adds the rows. The proposed rows are returned with the mission's
evidence rather than written here.

## Course offering interpretation record - corrective (2026-09-24, CURR-OFFERING-INTERPRETATION-RECORD-V01-002)

Mission revision 1, prepared by Codex after its independent review of the V01-001 candidate (`9b79c9a`) and Matt
Hester's reply "approved" to a bounded corrective. Implemented by Claude Code (Opus 5.5) for Codex review. Nothing here is
accepted, integrated, selected, or activated; the contract stays lifecycle proposed and the scope synthetic-only.

Corrections, each against executed counterexamples: a weight is corroborated only where its percentage is bound to its
own component, and the grading scheme counts one resolved weight per declared component (R1); a decision that confirms
an unchanged value keeps the facts stating that value as its source support, and a decision's own attached quotes are
never source evidence (R2); a catalog label is refused as carrying its offering only on explicit evidence of
combination, an unresolved relation blocks the derivations that need the label, and nothing is stripped (R3).

The machine-readable `migration/provenance.v3.yml` now carries the 18 rows the V01-001 return proposed, exactly as
returned, and one row for each file the corrective adds:

| File | v2 source | Disposition |
|---|---|---|
| `examples/course_offering_interpretation_fixtures/cases/corrective_cases.yml` | - | v3-native (the corrective's committed negative cases and positive variants) |
| `examples/course_offering_interpretation_fixtures/inputs/math-101-syllabus.md` | - | v3-native (a new synthetic syllabus, pinned `text eol=lf`) |
| `examples/course_offering_interpretation_fixtures/inputs/math-101-schedule.yml` | - | v3-native (a new synthetic course schedule, pinned `text eol=lf`) |
| `examples/course_offering_interpretation_fixtures/records/hist-3190.r3.yml` | - | v3-native (a successor record; revision 2 is preserved unchanged) |
| `examples/course_offering_interpretation_fixtures/records/math-101.r1.yml` | - | v3-native (a new synthetic record) |

`scripts/validate_v3_suite.py` registers the proof's direct dependencies: existing obligation entries were extended by
appending the proof's keys, and exact entries were added for dependencies that had none. Registration only; none of
those dependencies changed. The seven V01-001 records and three V01-001 inputs are unchanged.

## Course offering interpretation record - second corrective (2026-09-25, CURR-OFFERING-INTERPRETATION-RECORD-V01-003)

Mission revision 1, prepared by Codex after its independent review of the V01-002 candidate (`a833bab`) and Matt
Hester's reply "approved" to a bounded corrective and to typed checking of decision-attached syllabus quotes.
Implemented by Claude Code (Opus 5.5) for Codex review. Nothing here is accepted, integrated, selected, or activated; the
contract stays lifecycle proposed and the scope synthetic-only.

Corrections, each against executed counterexamples: the admitted source-support relation is an entry-level dependency
that every derivation-time closure follows, so a value reached through an intermediate confirmation keeps its supporting
facts and their privacy, and a restrictive implicit dependency refuses at derivation (C1); guide calendar rows keep
their resolution's governors and full support apart from the passage they show (C2); a label is section-free only on
affirmative evidence, and combinations are recognized from the recorded components whatever punctuation separates them
(C3); a decision's attached syllabus quote may evidence the decision's own value after the same typed checks a fact's
quote passes, superseding V01-002's blanket exclusion (C4, the one approved evidence-policy expansion).

One file is added, with one machine-readable row in `migration/provenance.v3.yml`:

| File | v2 source | Disposition |
|---|---|---|
| `examples/course_offering_interpretation_fixtures/cases/corrective_v01_003_cases.yml` | - | v3-native (the second corrective's committed negative cases and positive variants) |

No bound input is added, so `.gitattributes` is unchanged. `scripts/validate_v3_suite.py` changes only this proof's two
roster descriptions; no registration changes, because the corrected proof imports and binds nothing new. The nine
returned records and five bound inputs are unchanged.

## Course Draft instructional labs - PROPOSED candidate (2026-09-25, CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-001)

Mission revision 1, prepared by Codex from Matt Hester's instruction of 2026-09-25 (recorded verbatim in the
mission's DISPOSITION.md). Implemented by Claude Code (Opus 5.5) in an independent candidate clone based on the
accepted `45167f9`, for Codex's independent review. Nothing here is accepted, integrated, selected, or activated:
the family is proposed (`decisions/authoring/course_draft_instructional_lab_v01_proposal.yml`), no lab authority
exists in the repository, and every plan declaring the family refuses before any write.

What the candidate adds: one exact Course Draft family, `instructional_labs`, for public, ungraded instructional
labs owned by Authoring; an authority gate that reads only an owner activation (described, not instantiated) or a
synthetic evaluation authority (present only in disposable validation worlds, admitting only committed synthetic
syllabi); a closed plan block, closed bundle entries for lab pages and student downloads, lab obligations and a
candidate lab baseline, a candidate site presentation for courses with labs, a small text-only download allowlist,
downloads carried as copied site resources and never rendered or executed, and optional lab blocks in the receipt
and private records. Every notes-only plan resolves, summarizes, approves, stages, recognizes and rerenders exactly
as before; the historical ratification, the selected profiles, the epochs and the selector are unchanged.

Files added, each with a machine-readable row in `migration/provenance.v3.yml`:

| File | v2 source | Disposition |
|---|---|---|
| `scripts/_course_draft_labs.py` | - | v3-native (the kernel half of the candidate family) |
| `scripts/check_course_draft_lab.py` | - | v3-native (`check:course_draft_instructional_lab`) |
| `scripts/validate_v3_course_draft_labs.py` | - | v3-native (the candidate family's regression, CL01-CL13) |
| `contracts/authoring/course_draft_instructional_lab.yml` | - | v3-native (candidate contract) |
| `checks/authoring/course_draft_instructional_lab.yml` | - | v3-native (candidate check record) |
| `control_profiles/course_draft_instructional_lab_baseline.yml` | - | v3-native (candidate lab baseline) |
| `template_profiles/site_layout.course_family_instructional_labs.yml` | - | v3-native (candidate site presentation, the standing shell and stylesheet re-composed) |
| `decisions/authoring/course_draft_instructional_lab_v01_proposal.yml` | - | v3-native (the proposal; not a decision) |
| `docs/course-draft-instructional-labs.md` | - | v3-native (the candidate family's model document) |
| `examples/course_draft_lab_fixtures/**` | - | v3-native fixtures (synthetic syllabi, plans, bundles, lab pages, notes, figures, downloads, bad bundles, the synthetic authority source, the runnable-check record, and a README) |

Changed in place, additively: the Course Draft kernel and its bundle, plan-structure, public-separation, and
runtime-records checkers (each new path gated on a plan that declares the family); the Course Draft plan, bundle,
and runtime-record contracts and check records (descriptions of the optional lab extension); the Course Draft
model and profile catalog; the Course Draft runbook (descriptive lines only); the registry (four new records);
the suite roster and obligations (registration and direct dependencies only); and `.gitattributes` (exact-path
LF pins for the new byte-bound records and fixtures).

## Course Draft instructional labs - corrective (2026-09-25, CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-002)

Mission revision 1, prepared by Codex from its independent review of the V01-001 candidate `86ef8be` and Matt
Hester's instruction of 2026-09-25 (recorded verbatim in the mission's DISPOSITION.md). Implemented by Claude Code
(Opus 5.5) on the candidate branch `claude/curr-course-draft-lab-production-v01-002`, for Codex's independent
review. Nothing here is accepted, integrated, selected, or activated; no lab authority exists in the repository.

No file is added, so there is no new provenance row and no new `.gitattributes` pin. Changed in place:

- `scripts/_course_draft_labs.py`: the rerender gate also re-resolves the lab baseline and the site presentation a
  lab draft's receipt pins (the kernel's typed resolution, the receipt's digest, the approved plan's record path);
  the plan-bound bundle verification closes internal notes/lab page links against the approved plan; the render
  boundary checks the staged rendered site against the source-to-output route mapping.
- `scripts/check_course_draft_lab.py`: the same page-link closure against the manifest's own pages; CSV parsed
  strictly under the standard dialect.
- `scripts/_course_draft.py`: its two lab-bearing call sites only (the verified live plan passed to the rerender
  gate; the staged pages and source root passed to the render expectations). Notes-only behaviour is unchanged.
- `scripts/validate_v3_course_draft_labs.py`: CL10 and CL11 extended; CL14, CL15, and CL16 added.
- `scripts/validate_v3_suite.py`: lab keys appended to eleven existing obligation rows (the direct dependencies
  of the lab module, checker, and validator, and the records they read); no row added or removed; roster and
  descriptions unchanged.
- `contracts/authoring/course_draft_instructional_lab.yml`, `checks/authoring/course_draft_instructional_lab.yml`,
  and `docs/course-draft-instructional-labs.md`: the corrected behaviour described; versions unchanged (0.1.0,
  proposed).
- `examples/course_draft_lab_fixtures/lab_led/downloads/unit-02/sources.bib`: `{LaTeX}` protected in one title,
  with the clean lab-led manifest and the nine committed bad manifests re-bound to its new digest and size.

## Course Draft instructional labs - owner activation and integration (2026-09-26, CURR-OFFERING-LAB-INTEGRATION-ACTIVATION-V01-001)

Mission revision 1, prepared by the Claude Code session orchestrating in Codex's place, on Matt Hester's reply of
2026-09-26 ("1-accept 2- yes 3-a and bump ...", recorded verbatim in the mission's DISPOSITION.md). Implemented by
Claude Code (Opus 5.5) in an independent stage clone as one commit on the accepted chain `db04bc9..9e9e1a7` (the
course offering interpretation record through `45167f9`, and the lab family through `9e9e1a7`), for independent
review and Matt's disposition.

| Path | v2 source | Disposition |
|---|---|---|
| `decisions/authoring/course_draft_instructional_lab_activation.yml` | - | v3-native (Matt Hester's owner activation of the instructional_labs family for ordinary Course Draft plans; a decision record) |

Changed in place: the lab contract and check record (0.1.0 proposed to 0.2.0 active, descriptions naming the
activation); the lab checker's self-test (the committed owner activation stands and validates, no synthetic
authority stands, degraded copies of the actual record refuse) and its stale explanatory text; the lab regression
(the synthetic-evaluation mirror and the gate world built without the owner activation so every inactive and
synthetic case keeps its meaning, CL01 reconstructed, CL03 made order-independent, CL17 to CL19 added under the
actual activation); explanatory text only, proven by AST comparison, in the lab kernel half, the Course Draft kernel
and three Course Draft checkers; the lab model, the Course Draft model, the profile catalog and README (current
state); two registry comments; the capability matrix (evidence text); `.gitattributes` (one exact-path LF pin for
the new record); and the program board. The offering interpretation record is integrated unchanged and stays
proposed, synthetic-only, with no consumer.

## The ordinary Course Draft path from a saved syllabus reading - candidate (2026-09-26, CURR-SYLLABUS-TO-PLAN-V01-001)

Mission revision 1, prepared by the Claude Code session orchestrating in Codex's place on Matt Hester's replies of
2026-09-26 ("2- yes", adopting the order of work, and "1- yes 2 - yes - 3 - approved", approving the step-2 packet
with its three defaults and the folded-in wording cleanup; recorded verbatim in the mission's DISPOSITION.md).
Implemented by Claude Code (Opus 5.5) in an independent clone of canonical `15b1acd`, as one commit on branch
`claude/curr-syllabus-to-plan-v01-001`, for independent review and Matt's disposition. Inactive: no owner activation of
the route exists in the repository.

| File | v2 source | Disposition |
|---|---|---|
| `starting_configurations/*.0.1.0.yml` (P1-P5) | - | v3-native (the initial starting configurations; chosen per course, never standing) |
| `contracts/authoring/course_draft_starting_configuration.yml`, `checks/authoring/course_draft_starting_configuration.yml` | - | v3-native (the configuration kind's contract and check record, proposed) |
| `scripts/check_course_draft_starting_configuration.py` | - | v3-native (the configuration checker and its self-test) |
| `examples/course_draft_starting_configuration_fixtures/**` | - | v3-native fixture (the checker's refused fixtures and README) |
| `decisions/authoring/course_draft_offering_route_v01_proposal.yml` | - | v3-native (the route's proposal; describes, and does not instantiate, the owner activation) |
| `scripts/validate_v3_course_draft_offering_route.py` | - | v3-native (the route's focused proof, SP01-SP17 and SP20) |
| `examples/course_offering_interpretation_fixtures/route/**` | - | v3-native fixture (five ordinary route records, three synthetic syllabi, run choices, the synthetic evaluation source) |
| `examples/course_offering_interpretation_fixtures/cases/ordinary_route_cases.yml` | - | v3-native fixture (committed cases OR01-OR16 of grammar 0.2.0) |

Changed in place: the offering module (grammar 0.2.0, the ordinary scope, the Course Draft plan fields, the explicit
PDF refusal, the configuration re-measurement, the route gate, the complete plan-request derivation, the plan
binding), its checker (route self-test) and proof (OI56 and the second-edition tables), contract and check record
(0.1.0 to 0.2.0, still proposed); the Course Draft
kernel (the binding at resolution and rerender, and the bound plans' summary only; unbound plans unchanged), the plan
checker, plan contract and check record (the optional `offering_binding` field); the command surface (offering-check,
offering-plan-request); the runbook, the Course Draft model, the profile catalog, the lab model and README (current
state); the suite roster and obligations; the registry, this file, `migration/provenance.v3.yml`, the capability
matrix's evidence note and `.gitattributes` (exact-path LF pins); the stale lab "candidate / not activated" wording of
the plan, bundle and runtime-records contracts, four check records, the runbook, the suite roster, one checker comment
and the lab fixtures README; and the program board.

## The ordinary Course Draft path from a saved syllabus reading - linked-plan repair, owner activation and integration (2026-09-27, CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001)

Mission revision 1, prepared by Codex on Matt Hester's reply of 2026-09-27 ("looks great - approved to proceed with 1
and 2 with a prompt", recorded verbatim in the mission's DISPOSITION.md), which accepted the reviewed candidate
`bdf7663d` (with `2ea651a3` and `0b9cffa6`) and authorized a narrow repair of the locked rerender's linked-plan read,
then the integration and the route's owner activation. Implemented by Claude Code (Opus 5.5) in an independent stage
clone, in two phases: Phase A, the repair commit `bacec1d6`, accepted after Codex's independent review ("approved -
proceed", recorded in the mission's REPAIR_DISPOSITION.md); Phase B, the owner activation as its own commit above it.

| Path | v2 source | Disposition |
|---|---|---|
| `decisions/authoring/course_draft_offering_route_activation.yml` | - | v3-native (Matt Hester's owner activation of the ordinary Course Draft path from a saved syllabus reading; a decision record) |

Changed in place. Phase A: the kernel's locked rerender opens the approved plan only at its permitted path, for bound
and unbound plans (`_approved_plan_path`), with the route proof's SP33 and SP34 and the corrected wording of the model,
the runbook and two contracts. Phase B: the offering contract and check and the starting-configuration contract and
check move from proposed to active, versions unchanged; the offering checker's route self-test (the owner activation
stands, validates and is what the gate reads; no synthetic evaluation authority stands; degraded copies of the actual
record refuse); the offering proof's OI56 (the active records and the actual activation) with the lifecycle clauses of
OI33 and OI34; the route proof's SP01 and its new SP35 to SP37 under the actual activation; explanatory text only in
the offering module and the configuration checker; the suite's descriptions and one added obligation key; the Course
Draft model, runbook, lab model, profile catalog and README (the saved-reading path as the ordinary entry); four
registry comments; the capability matrix's evidence text; `.gitattributes` (one exact-path LF pin); and the program
board. The route proposal, the five starting configurations, every profile, selector and epoch, the lab activation, and
kernel 0.2.0 and ledger 0.4.0 are unchanged.

## Course Draft student presentations - candidate (2026-09-29, CURR-COURSE-DRAFT-PRESENTATION-V01-001)

Mission revision 1, prepared by the Claude Code session orchestrating curriculum-agent-v3 on Matt Hester's instruction
of 2026-09-29 ("1 seems fair - go ahead a draft a prompt for an Opus implementer, once that is done we can move to the
next drafts", recorded verbatim in the mission's DISPOSITION.md). Implemented by Claude Code (Opus 5.5) in an
independent clone of canonical `c705af0`, on branch `claude/curr-course-draft-presentation-v01-001`, for independent
review and Matt's disposition. Nothing is selected: no epoch or selector names the new presentations, and every
configuration is chosen per course.

| File | v2 source | Disposition |
|---|---|---|
| `template_profiles/site_layout.course_family_offering.yml`, `template_profiles/site_layout.course_family_reference.yml` | - | v3-native (0.7.0 successors of the 0.6.0 standing presentation, with offering and course-reference student wording) |
| `template_profiles/site_layout.course_family_instructional_labs_offering.yml`, `template_profiles/site_layout.course_family_instructional_labs_reference.yml` | - | v3-native (0.2.0 successors of the 0.1.0 lab layout, with the same two wordings) |
| `starting_configurations/*.0.2.0.yml` (P1-P5) | - | v3-native (offering successors of P1 to P5, each superseding its 0.1.0 by digest) |
| `starting_configurations/*_reference.0.1.0.yml` (P1, P4, P5) | - | v3-native (course-reference variants; chosen per course, never standing) |
| `scripts/validate_v3_course_draft_presentation.py` | - | v3-native (the presentations' focused proof, PR01-PR13) |
| `examples/course_draft_presentation_fixtures/existing_presentations.compose.yml` | - | v3-native fixture (golden composition digests of every existing presentation, computed with canonical `c705af0`'s kernel; on 2026-12-12, under CURR-HARNESS-V1-AUDIT-FIX-001, 4 entries were recomputed and 28 added for the neutral standing presentation (decision D1), and 40 were recomputed for the synthetic example identity (decision D7b); the file's header lists them) |

Changed in place: the Course Draft kernel (student wording read only for a presentation that declares it: its grammar,
the resolution guards and lifted presentation, the worded landing, schedule, syllabus and resources composition, the
course-reference guards on composed pages, the emitted configuration and authored pages, and the bound summary's
presentation and source lines; every other presentation composes the bytes it did) and the lab module's schedule page;
the suite roster and obligations; the registry, this file, `migration/provenance.v3.yml` and `.gitattributes`
(exact-path LF pins); the profile catalog, the Course Draft model, the runbook and README (current state); and the
program board. Every existing profile and starting configuration, the offering-record grammar, the plan contract, the
route proposal and activation, the lab activation, the selector and epochs, and kernel 0.2.0, ledger 0.4.0 and the
receipt and transaction grammars are unchanged.

## The technical review of a change - PROPOSED candidate (2026-11-13, CURR-TECHNICAL-REVIEW-V01-001)

Mission revision 1, Part A, on Matt Hester's line "Technical review mission: TR1–TR7 as recommended, go, subagent
approved" (2026-11-13). Implemented by Claude Code (Opus 5.5) as a writer subagent of the orchestrating session of v3,
for that session's review. The model-free core of the technical review of a change, generalizing the two reviews of
the Spring 2027 MATH 21003 pages run by hand on 2026-11-12. Nothing here is accepted, integrated, selected, or
activated; nothing is sent to any model; no existing consumer, kernel, command, profile, epoch, selector, runbook or
fixture changed.

| File | v2 source | Disposition |
|---|---|---|
| `contracts/shared/technical_review_brief.yml` | - | v3-native (proposed contract: the brief's closed grammar, its render, its rule codes) |
| `contracts/shared/technical_review_kit.yml` | - | v3-native (proposed contract: the two sets, the edit rule and its proofs, the items and the coding list, the kit's layout and KIT.yml) |
| `contracts/shared/technical_review_return.yml` | - | v3-native (proposed contract: the forms of the return, the check of a return, the comparison of two codings) |
| `checks/shared/technical_review_records.yml` | - | v3-native (proposed check record) |
| `scripts/_technical_review.py` | - | v3-native (the rules) |
| `scripts/technical_review_cli.py` | - | v3-native (the commands: check-brief, build, check-pins, check-return, compare-codings) |
| `scripts/check_technical_review_records.py` | - | v3-native (the registered checker; `--self-test` over the committed fixtures, and the case runner) |
| `scripts/validate_v3_technical_review.py` | - | v3-native (the focused synthetic proof, with the zero-write proof) |
| `docs/technical-review-model.md` | - | v3-native (the model document) |
| `examples/technical_review_fixtures/**` | - | v3-native fixture (synthetic sets as bundle records and as digest lists, two briefs, an earlier findings file, one good return, the committed cases, README) |

Registration lines were added to `registries/available_foundation.v3.yml` (three contract entries and one check
entry), `scripts/validate_v3_suite.py` (one validator, one check self-test, nine new obligation rows, and the two new
keys appended to four existing rows that this candidate depends on: `_course_draft.py`, `check_course_draft_bundle.py`,
`validate_v3_suite.py` and the registry), `.gitattributes` (one `text eol=lf` directory rule for the fixtures), this
file, and `migration/provenance.v3.yml` (one row for each of the 36 new files). Read-only use of two existing helpers:
the Course Draft kernel's prose word counter and the bundle check's fence scanner.

### Corrective before the merge (2026-11-13, CURR-TECHNICAL-REVIEW-V01-002)

Mission revision 1, Part A, on Matt Hester's line "Technical review corrective: CR1–CR6 as recommended, go, subagent
(opus 5.5) approved" (2026-11-13), after the orchestrating session's review of the first mission's Part A.
Implemented by Claude Code (Opus 5.5) as a writer subagent of that session, on the same branch. It repairs the
review's four findings, each as a class: every record is read strictly (a key written twice, and in JSON NaN and the
infinities, are refused); the check of a kit sees a `_state` folder and a link; no input ends in a traceback; the
comparison of two codings counts one text once. It adds that a finding naming an edit is listed by that edit's check,
that a check says what it covered, and that the edit list names a difference that cannot be seen; and the candidate's
validator and self-test now discard the worlds they make through `scripts/_scratch.py`. No file was added: the
changes are to this candidate's own files (its rules, commands, check, validator, three contracts, check record,
committed cases, fixtures README and model document), to the obligation row of `scripts/_scratch.py` in
`scripts/validate_v3_suite.py` (two keys appended, with one sentence), to this section, and to the candidate's board
row. The edit list, the items, the sections and the coding list on the real sets did not change. The version stays
0.1.0; nothing is accepted, integrated, selected, or activated.

## The PDF programs and the scratch name (2026-11-14, CURR-PDF-TOOLS-AND-SCRATCH-V01-001)

Mission revision 1, Part A, on Matt Hester's line "PDF tools mission: FX1–FX6 as recommended, go, subagent approved",
and its addendum 1 on "PDF tools addendum 1: AD1–AD3 as recommended, go" (both 2026-11-14). Implemented by Claude Code
(Opus 5.5) as a writer subagent of the orchestrating session of v3, for that session's review. The scripts find
`pdftotext` and `pdfinfo` one stated way (`CURRICULUM_AGENT_V3_PDFTOTEXT` or `CURRICULUM_AGENT_V3_PDFINFO` if set,
otherwise the first on PATH), and the runner (0.7.0) finds both once, gives every tool the same ones and records them;
two readings that held for Git's Xpdf 4.00 only now hold for MiKTeX's Poppler 24.04.0 too, requiring the same text;
and the page benchmarks find their root through `scripts/_scratch.py`, so `CURRICULUM_V3_SCRATCH` is read by no script.
No case's requirement, fixture, contract, profile, epoch, selector or decision changed.

| File | v2 source | Disposition |
|---|---|---|
| `scripts/_pdf_programs.py` | - | v3-native (the one stated way to find the two programs, their path and version line) |
| `scripts/check_pdf_programs_and_scratch.py` | - | v3-native (the registered check; `--self-test` on planted scripts in a world discarded through `_scratch.py`) |
| `checks/verification/pdf_programs_and_scratch.yml` | - | v3-native (its check record) |

Changed lines: in `scripts/run_validators.py` the programs' finding, setting and recording and the version string; in
the thirteen scripts that started or looked up either program, those lines and their import; two readings, in
`validate_v3_weekly_teaching_guide.py` (WT85, the strip's letter-spaced word) and `validate_v3_assessment_guide_metadata.py`
(AGM33, reading order); in `scripts/_page_benchmarks.py`, how it finds its root; the sentences of three model documents
that said how `pdftotext` is found. Registration lines: one check entry in `registries/available_foundation.v3.yml`;
in `scripts/validate_v3_suite.py` one check self-test, two obligation rows and five keys appended to the
`scripts/_scratch.py` row; this section; and three rows of `migration/provenance.v3.yml`.
`checks/integration/studio_authoring_bridge.yml` keeps its two sentences on "the first pdftotext on the machine": its
bytes are pinned by Matt's activation of 2026-11-06 (addendum 1, AD1).

## The technical review of a change, version 0.2.0 - PROPOSED candidate (2026-11-16, CURR-TECHNICAL-REVIEW-V02-001)

Mission revision 4, Part A, on Matt Hester's line "Review structure mission 2: RS1–RS7 as recommended, go, subagent
approved" (2026-11-16), with RS8 to RS11 approved before it ("RS8 as recommended", 2026-11-15; "RS9-RS11 as
recommended", 2026-11-16). Implemented by Claude Code (Opus 5.5) as a writer subagent of the orchestrating session
of v3, for that session's review. It repairs the corrective review's points R1 to R4 and R7; has the build write the
reviewer's mission file into the kit from one template, with reference records, a list of the lines of other files
that point into a file that lost text, and the rule for the writer's number check; adds the findings ledger of one
offering's revision, in numbered revisions that only add, with one rule for when a finding closes and one derivation
of each finding's disposition; and writes the list of decisions for the human from the ledger. The function's
records are 0.2.0 and it stays a proposed candidate that nothing selects; nothing is sent to any model.

| File | v2 source | Disposition |
|---|---|---|
| `scripts/technical_review_mission_template.md` | - | v3-native (the one template of the reviewer's mission file) |
| `contracts/shared/technical_review_ledger.yml` | - | v3-native (the findings ledger's contract; its words are Polish's and the return's) |
| `examples/technical_review_fixtures/brief.references.yml`, `references/` | - | v3-native fixture (a brief of grammar 0.2.0 and two made-up reference records) |
| `examples/technical_review_fixtures/ledger/` | - | v3-native fixture (a made-up first review, its return and the record of its decisions) |

Changed: the candidate's own files (its rules, commands, check, validator, three contracts, check record, committed
cases, fixtures and fixtures README, and model document). Registration lines: one contract entry in
`registries/available_foundation.v3.yml`; two obligation rows in `scripts/validate_v3_suite.py`; this section; and
twelve rows of `migration/provenance.v3.yml`. `docs/vocabulary.md` is unchanged: the function's words are defined in
its model document and contracts, and the vocabulary takes a new term only where it removes an old one. The edit
lists, the items, the sections and the coding list on the real sets did not change.

## The technical review of a change, version 0.3.0 - PROPOSED candidate (2026-11-17, CURR-TECHNICAL-REVIEW-V03-001)

Mission revision 1, Part A, on Matt Hester's line "Review structure mission 3: RT1–RT9 as recommended, go, subagent
approved" (2026-11-17). Implemented by Claude Code (Opus 5.5) as a writer subagent of the orchestrating session of
v3, for that session's review. It takes up the points R1 and R3 to R6 of that session's review of mission 2's Part A
and the standing case E3 of its check of addendum 1: a recheck recorded only for a finding the review's kit carried
exactly as the ledger holds it; the carry by name, and one brief that carries findings found in more than one set,
each checked against its own set; a find of the change's writer or of the orchestrating session in the ledger,
marked as such; the lines that link to a file the change removed, among the pointers; a case for every rule that had
none; and a standing case against the line-ending class. The function's records are 0.3.0 and it stays a proposed
candidate that nothing selects; nothing is sent to any model.

| File | v2 source | Disposition |
|---|---|---|
| `examples/technical_review_fixtures/ledger/brief.second.yml`, `ledger/carry-second.json` | - | v3-native fixture (the made-up second review's brief of grammar 0.3.0, which carries what the ledger's carry writes, and that carry) |
| `examples/technical_review_fixtures/ledger/own-find.json`, `own-find-2.json`, `own-finds.md` | - | v3-native fixture (two made-up finds of the writer's own and the made-up record that holds them) |
| `examples/technical_review_fixtures/ledger-at-0.2.0/` | - | v3-native fixture (a findings ledger of grammar 0.2.0 made by 0.2.0's own commands from the fixtures, with its decision list and carry) |

Changed: the candidate's own files (its rules, commands, check, validator, template, four contracts, check record,
committed cases, fixtures README and model document). Registration lines: nineteen rows of
`migration/provenance.v3.yml`, each in the commit that adds its file, and this section. No registry entry, suite
row or `.gitattributes` line is needed: no record, tool or surface is new, and every new fixture falls under the
fixtures' directory rule and obligation row. `docs/vocabulary.md` is unchanged. The edit lists, the items, the
sections and the coding list on the real sets did not change.

## Release preparation: internal logs removed (2026-12-01)

The program board and the two dated history files (the early README chronology and the status notes that once
opened `OPERATING_RULES.md`) were removed from this tree, with their three rows of `migration/provenance.v3.yml`.
They are kept, with the full history, in the author's private development repository. One short page says so.

| File | v2 source | Disposition |
|---|---|---|
| `docs/development-history.md` | - | v3-native (where the development history is kept, with the commit counts at the commit this release was prepared from) |

Changed: the opening note of `OPERATING_RULES.md` (sections 1 to 11 are unchanged), the README's pointers, the opening
note of `docs/architecture.md`, this file's table of created files, and the provenance rows named above. No contract,
check, control, profile or tool changed. (Note of 2026-12-12: sections 2 and 3 of `OPERATING_RULES.md` were later
reworded for the public release, with their numbers and meaning unchanged; see the next section.)

## Release preparation: audit fixes and the instructor walkthrough (2026-12-12, CURR-HARNESS-V1-AUDIT-FIX-001)

Mission revision 1, Phase 2, on Matt Hester's approval of 2026-12-12. It acts on a read-only audit of the release
candidate. It fixes defects in the kernels and command lines, adds a neutral Course Draft site presentation and the
epoch that selects it (decision D1), replaces the personal course portfolio, run-register labels and course identity
with synthetic ones (decision D7), and brings the documentation into line with the code. Each commit adds the rows of
`migration/provenance.v3.yml` for the files it creates.

| File | v2 source | Disposition |
|---|---|---|
| `decisions/authoring/course_draft_default_epoch.2026-12-12.yml` | - | v3-native (Matt Hester's owner epoch selecting the neutral standing site presentation 0.8.0) |
| `template_profiles/site_layout.course_family_sections_quiet_math_standing_v2.yml`, `site_layout.course_family_offering_v2.yml`, `site_layout.course_family_reference_v2.yml`, `site_layout.course_family_instructional_labs_offering_v2.yml`, `site_layout.course_family_instructional_labs_reference_v2.yml`, `style_assets/course_family_sections_quiet_math_v2.css` | - | v3-native (neutral successors of the standing, offering, course-reference and lab presentations, and their stylesheet under a neutral header comment) |
| `starting_configurations/*.0.3.0.yml` (P1-P5), `starting_configurations/*_reference.0.2.0.yml` (P1, P4, P5) | - | v3-native (successors that pin the neutral presentations; chosen per course, never standing) |
| `template_profiles/presentation_identity.example_course.yml`, `template_profiles/identity_assets/example_course/` | - | v3-native (a synthetic example course identity and its generated artwork) |
| `examples/assessment_draft_fixtures/evidence_cases/` (nine cases added) | - | v3-native fixture (package-check evidence for the currency rule, the star, double scripts, machinery phrases, everyday words and the SVG subset) |
| `docs/instructor-walkthrough.md` | - | v3-native (a copy-and-paste first run for an instructor: a Course Draft, an untagged Assessment Draft and a weekly instructor guide for the synthetic biology course) |

Removed: `template_profiles/presentation_identity.intro_stats.yml` and its three artwork files, with their rows.

Changed: `OPERATING_RULES.md`. Its title now names governed-courseware-harness, and sections 2 and 3 were reworded for
the public release, with their numbers and meaning unchanged. Section 2, now "Frozen migration sources are
read-only", says that the earlier repository is not distributed and that only
`scripts/verify_inventory_hashes.py --v2-root` consults a copy of it, read-only. Section 3, now "Work only inside your
clone of this repository", no longer names the working folder. Sections 1 and 4 to 11 are unchanged. Also changed: the
README and the documents that describe what the code changes alter, the golden digests of the existing presentations
(its row above), and the provenance rows named above.
