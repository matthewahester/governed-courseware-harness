#!/usr/bin/env python3
"""validate_v3_suite — the CANONICAL v3 validation suite.

Runs every v3 validator and the record-layer check self-tests in one pass, and reports each result
honestly and separately. It builds nothing and certifies no human-reserved decision; a clean suite is
EVIDENCE THAT PREPARES A HUMAN DECISION, never a release, a sign-off, or a certification of correctness
(OPERATING_RULES.md §9).

THE CHECK ENUMERATION IS RECONCILED AGAINST THE REGISTRY, NOT HAND-MAINTAINED. Every check registered in
`registries/available_foundation.v3.yml` must be accounted for here in exactly one of three ways: it runs
its self-test in this suite (`CHECK_SELF_TESTS`); it is path-driven with no self-test and is exercised
inside a named validator (`PATH_DRIVEN_CHECKS`); or it is covered by a validator that drives it
(`COVERED_BY_VALIDATOR`). A registered check in NONE of them is an ERROR. Without that reconciliation the
lists would silently rot the moment a check was added — which is the same "somebody remembered to type
it" failure this file exists to remove, one level up.

WHAT "READ-ONLY" MEANS HERE, PRECISELY. This orchestrator writes nothing itself, passes no `--emit`, and
touches no course. It is not, however, true that nothing is written: the proof and operator-CLI
validators it invokes exercise the real Polish lifecycle, and doing so creates synthetic workspaces under
`_state/` (gitignored durable state). No TRACKED file is written by any tool in this suite — the closure
validator additionally proves that for itself by hashing the tracked tree before and after every case.
Claiming the suite "writes nothing" would be the kind of imprecision this harness exists to refuse.

WHY THIS EXISTS. The validators were complete and the SUITE was not: nine `validate_v3_*.py` scripts and
forty-odd check self-tests existed as separate commands, enumerated nowhere, so "the full suite passed"
was a claim about what somebody remembered to type. Control-model validation was the sharpest instance —
`check:control_model` is the static conformance gate for every control record, nothing invokes it
automatically, and a change to a control, a policy, a contract, a registry, or a closure rule could
therefore land with the model that governs it never re-checked.

THE OBLIGATION MODEL. `GOVERNANCE_OBLIGATIONS` maps each governance surface in the repository to the
validators that must run when it changes. The suite always runs the whole set, and then ASSERTS the
mapping holds: a governance surface present on disk with no obligated validator in the run set is an
ERROR, not an omission somebody might notice. `--changed-since <ref>` additionally names which governance
surfaces actually changed, so the reason a given validator was obliged is on the record rather than in
somebody's memory.

ENVIRONMENTAL NON-APPLICABILITY IS DECLARED, NOT INFERRED. Exactly one tool here depends on something
outside this repository — the frozen v2 root — and its own header says normal v3 validation must never
need it. A cold `git archive` cannot contain a separate repository, so that tool cannot run there.
`ENVIRONMENTAL_NON_APPLICABILITY` names the one executable, the one exit code (its documented "could not
be used" code), and the marker it must print, and the suite asserts the declaration cannot name anything a
governance surface obliges. Such a tool is reported N/A with its reason and is never counted as clean:
"we could not run it" and "we ran it and it was clean" are different claims. Every other non-zero exit,
including that tool's own "a frozen object is MISSING/CHANGED/DUPLICATE/UNVERIFIED" exit, stays a failure.

A CLEAN EXIT MAY CONCEAL UN-RUN CASES, SO SKIPS ARE HOISTED (added 2026-07-30). The N/A rule above operates
at TOOL granularity, via the exit code. A validator that exits 0 while SKIPPING cases internally was reported
as plain `OK`, and its skips lived only in output nobody reads on a green run. The gap became live when an
owner-ratified profile rename retired an id a real durable workspace pins: three reinspection cases stopped
being runnable and began skipping, where before the rename they had FAILED loudly. Either way the suite would
have printed `reinspection OK`. Every validator's `SKIPPED:` lines are now hoisted to suite level and counted
in the summary. A skip is honest and is never an error; it is surfaced because the number of cases a green
suite actually exercised must not be able to fall silently.

WHAT A CLEAN RUN DOES NOT MEAN. It does not mean the courses are correct, the mathematics is right, the
accessibility conforms, the sources are licensed, or anything is releasable. It means the harness's own
records are internally coherent and its fail-closed paths still fail closed — over the cases it actually
ran, which the skip summary names.

HANDBOOK FRESHNESS IS RUN, BUT IS NON-AUTHORITATIVE. This suite also runs the operator Handbook's
read-only freshness tool (handbook/tools/check_handbook_freshness.py) as a documentation-maintenance step.
The Handbook is explanatory evidence, NOT a governed surface — it obliges no validator and appears in no
GOVERNANCE_OBLIGATIONS. A stale handbook entry (a source it describes drifted from its captured basis) is
reported as a NOTICE and never fails the suite; only a broken freshness mechanism — its self-test fails,
or the tool / captured source basis is missing — is an error. The step writes nothing.
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_skip_inventory as skipinv  # noqa: E402  (the case-level skip reconciler)

# A skip line a validator emitted WITHOUT a stable case id. It cannot be reconciled against anything,
# so it is an error rather than a note: an unmatched skip is how the pre-inventory skips drifted.
UNTAGGED_SKIP = re.compile(r"^SKIPPED(?!\[)")
# A per-case result line, e.g. `  ok   negative C30 ...` / `  FAIL positive P13 ...`. Used ONLY to
# learn which cases EXECUTED, so an inventory entry for a case that is now running can be called stale.
CASE_RESULT = re.compile(r"^\s*(?:ok|OK|PASS|FAIL|fail)\b[^\n]*?\b(?P<case_id>[A-Z]{1,3}\d{2,3})\b")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


# --- the suite ----------------------------------------------------------------------------------
# Every validator, in the order a reader should think about them: foundation first, then the engines it
# supports, then the operator surface, then the frozen proofs.
VALIDATORS = [
    ("foundation", "validate_v3_bootstrap.py", "the foundation skeleton is internally coherent"),
    ("authoring_runtime", "validate_v3_authoring_runtime.py",
     "the bounded draft-only Authoring runtime, explicit local Quarto render, and refusal paths"),
    ("authoring_rich_course_fixture", "validate_v3_authoring_rich_course_fixture.py",
     "the representative wholly synthetic rich-course fixture: profile materialization, local assets/labs, source linkage, route integrity, boundary refusals, and disabled-code rendering"),
    ("run_plan", "validate_v3_run_plan.py",
     "RP-1: the read-only weekly Authoring Run Plan — a recommendation is never written into the "
     "selection, an unhomed target blocks instead of defaulting, emphasis binds by explicit selection "
     "only, a non-active construction cannot enter ordinary production, and the inspected course is "
     "byte-identical afterwards"),
    ("authoring_preview", "validate_v3_authoring_preview.py",
     "AW-1: the authorization-bound preview-only weekly Authoring operation — a selection is not an "
     "authorization and a grant is not an execution, a human-issued `draft` grant is bound to one plan "
     "digest, one target digest and one staging root, its single use is spent once and never ambiguously, "
     "the writer cannot escape the authorized root or reach the accepted course, the INDEPENDENT observer "
     "and not the writer decides the candidate's verdict, and no apply, promotion, publication, "
     "deployment, release, or LMS path is reachable"),
    ("course_production", "validate_v3_course_production.py",
     "AW-2: the authorization-bound course-production operation — a course-scoped human grant binds ONE "
     "confirmed charter, class-structure-named families with fully pinned compositions, enumerated units, "
     "and ONE target root; its single use is spent at the write boundary and never returned; prose "
     "provenance is model_drafted_under_grant and never anything quieter; session-rendered visuals are "
     "verified against their declared visual_ids before staging; refusals fail closed; and no apply, "
     "promotion, publication, deployment, release, or LMS path is reachable"),
    # --- Course Draft instructional labs (proposed 2026-09-25, mission CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-001;
    # ACTIVATED for ordinary plans on 2026-09-26 by Matt Hester's owner record). Enumerated so its surfaces cannot
    # change without their proof re-running. The proof keeps its synthetic evaluation authority in its own
    # disposable mirror only. ---
    ("course_draft_labs", "validate_v3_course_draft_labs.py",
     "the Course Draft instructional-lab family, active for ordinary plans since 2026-09-26 (synthetic evidence): "
     "the owner activation is read first and admits only as a sound record, with no fall-through; the synthetic "
     "evaluation authority admits exactly its synthetic pairs; closed plan grammar and site gate; plain-language "
     "summaries with the note/lab inventory and one question; lab-led and mixed courses end to end with "
     "byte-preserved lab pages and downloads, closed routes, working links, recognition, bounded revision, exact "
     "recovery, and governed rerender; rendering executes no student code; bundle refusals and drift before any "
     "write; and a closed surface with no synthetic relabelling switch"),
    ("course_draft", "validate_v3_course_draft.py",
     "Course Draft kernel v0.2 (displaced-revision authority 006): the ONE normal course-production path — a "
     "syllabus-derived plan resolves typed digest-bound profiles (standing defaults for the ordinary "
     "case, an explicit two-credit hybrid baseline variant, deterministic order-free modifier "
     "composition, credits reconciled end to end), silent weakening refuses, ONE plain-language "
     "approval is RECORDED through the draft-approve interface (never decided; declining records "
     "nothing; artifacts digest-scoped and immutable), the model-authored manifest-bound QMD bundle "
     "stages BYTE-PRESERVED with structural role/example evidence and shell-injection-safe generated "
     "pages, production builds in owned staging and promotes atomically with deterministic "
     "interruption settlement — the preview swap is bracketed by an owned transaction marker with "
     "deterministic draft-private paths, so recovery survives REAL process death (os._exit at the "
     "mid-swap seams, no except/finally) with one honest manual step, the dead run's lock; recovery "
     "is itself interruptible and idempotent about it, recording its terminal before it cleans up so "
     "a death between those steps settles by cleanup alone with no duplicate terminal — "
     "same-approval revision/recovery/rerender work while material drift "
     "refuses, rerender authority is bound to the CANONICAL source the receipt recorded and "
     "corroborated against the hash-chained history before it is believed (a clone, an edited "
     "receipt, and a clone-driven revision each refuse — the revision before any recovery, restoration, "
     "or settlement write, resolving its binding from the target or, when a revision was interrupted "
     "between its two moves, from the link-swept displaced tree; the live plan is parsed and its digest "
     "proven), runtime records self-validate against their governed shapes, the site presentation "
     "materially changes emitted bytes with no Labs chrome for a no-labs course, student-visible "
     "surfaces carry no machine/governance vocabulary, the legacy AW-2 route refuses ordinary "
     "selection, and the historical AW-2 records stay byte-identical"),
    ("profile_calibration", "validate_v3_profile_calibration.py",
     "the live weekly-course Authoring profile calibration: the invariant evidence-policy layer is locked in "
     "both directions, a composition that cannot govern a weekly artifact produces a blocking human-reserved "
     "selection decision, named degradations of REAL published pages are detected on exactly their property "
     "set, ratifying an anatomy profile is what turns advisory findings blocking, family fit does not reward "
     "the loosest profile, and every published course tree is byte-identical afterwards"),
    ("page_observation", "validate_v3_page_observation.py",
     "the shared artifact-observation layer and the two restored observed-evidence checks: observer purity "
     "and boundary refusals, the control-profile expectation composition, the strong-versus-damaged benchmark "
     "corpus, the proof that a declaration cannot satisfy a check, the read-only comparison against real "
     "produced course weeks, and a v3-produced artifact"),
    ("assessment_runtime", "validate_v3_assessment_runtime.py",
     "the bounded private key-free Assessment Production drafts core, grants, accounting, and cleanup"),
    ("assessment_review_render", "validate_v3_assessment_review_render.py",
     "the synthetic-only private-review PDF render: resolver-pinned style consumption, rendered evidence, and boundary refusals"),
    ("assessment_draft", "validate_v3_assessment_draft.py",
     "the normal Assessment Draft workflow: byte-bound public course sources re-measured under the "
     "approval lock, standing-default resolution, the one plain-language approval, the closed figure "
     "formats, isolated per-compile scratch with honest reproducibility evidence, the shared scratch "
     "seam's unique writability probes, atomic allocation, and thread-safe ownership registry under "
     "cross-module concurrency, its linearizable lifecycle (allocation, explicit discard, retention, "
     "and the process-exit sweep each serialized across filesystem and registry, every "
     "registration-failure path, and the refusal of destructive shared-root purge), closed XeLaTeX/Times "
     "composition, rendered screening/layout evidence, and the draft lifecycle — plus the v0.2 "
     "response presentation (term-bearing title, on-handout versus separate-paper enforcement, the "
     "resolved plan governing rendering and package validation, the complete coverage-enumerating "
     "intake, and pre-v0.2 plan compatibility against the historical v0.1 resolved-plan template, with forged-epoch corroboration refusals)"),
    ("assessment_program", "validate_v3_assessment_program.py",
     "the course-program Assessment Program workflow: byte-bound deterministic syllabus reading "
     "with fact-level verbatim-quote corroboration, the STRUCTURED CADENCE MODEL and its EXACT "
     "occurrence-universe expansion against the quote-evidenced calendar (a deleted, invented, "
     "reordered, or redispositioned sitting refuses), the complete inventory with exact "
     "planned/produced/held/deferred reconciliation, child plans digest-bound into the one "
     "program approval, per-child approvals derived only as projections of that recorded "
     "decision, the RETAINED-DOCTRINE GATES (ecology and deep practice at plan time and again on "
     "remeasurement, coverage binding and package accounting at package time, and assessment "
     "validity deliberately NOT performed and never recorded as a pass), source-role separation "
     "(the syllabus alone is assessment authority; profiles control appearance only), the "
     "exit-ticket family with historical-epoch recognition, the COMPACT FULL-TERM INTAKE that "
     "keeps a fifty-five-assessment course inside its declared readable budget with every "
     "assessment still listed, the INCOMPLETENESS-MARKER LIFECYCLE across every crash window "
     "(marker before the first child, staged records promoted only after validation, marker "
     "removed last, terminal settled exactly once, foreign or unexplained state never adopted), "
     "child-production failure recovery with honest terminals, and the synthetic end-to-end "
     "program"),
    ("assessment_guide_metadata", "validate_v3_assessment_guide_metadata.py",
     "assessment metadata feeding instructor-guide planning (CANDIDATE, mission "
     "CURR-ASSESSMENT-GUIDE-METADATA-V01-001; all evidence synthetic): a REAL Assessment "
     "Production-owned planning export over a planned-and-approved synthetic program — its "
     "four-file read allowlist proven by intercepting every file-open and directory-enumeration "
     "primitive over a sentinel-planted program root — consumed by the ACTUAL weekly guide kernel, "
     "which derives per-meeting time plans, discloses them in the approval summary, composes them "
     "onto the page, and prints them (the printed text is asserted); the fall-break mapping "
     "(program calendar week 5 exported as teaching week 4 from the occurrence date); and the "
     "named regressions — wrong course/term, stale or substituted plan, approval, calendar, and "
     "edited export, calendar conflicts, missing duration, absent optional and required "
     "metadata, forbidden fields, TIMING CONFLICT (12 set aside for a planned 15), OVERFILLED and "
     "UNMEASURABLE meetings, a page whose displayed pacing disagrees with the plan, and the "
     "untouched 0.1.0 corpus resolving with no timing key — plus the zero-write proof; every guide here "
     "is a first-format guide, planned and produced under an authority world where the 2026-08-29-r1 "
     "epoch is current"),
    ("closure", "validate_v3_closure.py", "the repair closure protocol and its append-only recheck ledger"),
    ("format_consistency", "validate_v3_format_consistency.py",
     "the generic format/course-consistency engine over materially different course families"),
    ("accessibility_readiness", "validate_v3_accessibility_readiness.py",
     "the read-only source-level accessibility inspection: the eight checks, the activation gate, the "
     "evidence-class routing, and the zero-write proof"),
    ("instructor_guide", "validate_v3_instructor_guide.py",
     "the Instructor Guide PREPARE vertical: resolution at authoring/private/produce_private, register "
     "attribution against a PRODUCED guide, the closed nine-field projection with its poison-field "
     "containment, the prepare-only closure, and the zero-write proof over both source repositories"),
    ("instructor_guide_profile_binding", "validate_v3_instructor_guide_profile_binding.py",
     "the isolated synthetic Instructor Guide selector/assertion, profile-application, and executable "
     "presentation-grammar binding"),
    ("weekly_instructor_guide", "validate_v3_weekly_instructor_guide.py",
     "the Weekly Instructor Guide kernel (ACTIVATED 2026-08-28; all evidence synthetic), in its first "
     "format, under an authority world where the 2026-08-29-r1 epoch is current (the selector as at "
     "639caf7): the complete synthetic lifecycle in one isolated temporary world — schedule-derived meeting "
     "inventory, byte-bound five-authority plan resolution, the one recorded approval, "
     "staging-validated atomic production, idempotent recognition, same-plan revision with "
     "predecessor lineage, rerender that never changes the approved record, exact recovery, "
     "deterministic interruption settlement with STOP-AND-FLAG on ambiguity, and the closed "
     "assessment-projection boundary — plus the zero-write proof over this repository"),
    ("weekly_teaching_guide", "validate_v3_weekly_teaching_guide.py",
     "the Weekly Instructor Guide TEACHING FORMAT, selected by the 2026-10-02 owner epoch, and its "
     "second edition (0.2.0, the calm layout), the standing default since the 2026-12-09 owner epoch "
     "(CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001 and its correctives 001 to 003, and "
     "CURR-GUIDE-V02-ASSESSMENT-HARDEN-001; evidence synthetic-fixture-only): the content and print "
     "profiles of both editions, each active under its epoch, and the "
     "advisory authoring standard, one guide for the week organized by learning objective, the "
     "worked-example, quick-check, extra-problem, no-graded-work, and neutral-wording rules "
     "(structural checks, not a judgment of teaching quality), the composed guide, the complete "
     "lifecycle and the two-pattern identity test under the 2026-10-02 activation (in its authority "
     "world), the selection gate both ways, a standalone week end to end, a first-format plan refused "
     "as unselected, an r1-bound plan that still verifies, the first format's golden byte-identity "
     "against 639caf7, and under the live 2026-12-09 default the second edition's gate and complete "
     "lifecycle"),
    ("instructor_guide_program", "validate_v3_instructor_guide_program.py",
     "the Instructor Guide Program kernel (owner-selected and active since 2026-08-29; "
     "synthetic-fixture-only evidence; its first-format corpus under an authority world where the "
     "2026-08-29-r1 epoch is current, a two-week teaching-format Program with its two by-name "
     "refusals under the 2026-10-02 activation, in its authority world, and a two-week Program "
     "resolved under the live 2026-12-09 default): quote-evidenced complete-inventory "
     "resolution with produce/no_instruction/hold/defer accounting and failure only "
     "ever an attempt outcome, planning that writes no course output, the one "
     "program approval, truthfully PROJECTED child approvals accepted by the weekly "
     "kernel through produce, revise, rerender, exact recovery, and settlement, "
     "serial production into per-week delivery directories, marker-first completion "
     "with restart-safe resumption at every named interruption window, honest "
     "child-failure accounting with NO manifest, idempotent recognition, the closed "
     "reconciled parent package with its three-state child report, and the "
     "repository-zero-write proof"),
    ("curriculum_sweep", "validate_v3_curriculum_sweep.py",
     "the read-only portfolio sweep: registry authority, cache basis, and the governed finding kinds"),
    ("reinspection", "validate_v3_reinspection.py",
     "superseded-plan classification, the reinspection linkage, and the decision-carry rules"),
    ("authorization", "validate_v3_polish_authorization.py",
     "preview-bound change authorization and the canonical byte model"),
    ("live_apply", "validate_v3_live_apply.py", "live artifact-root Apply, rollback, and escape guards"),
    ("operator_cli", "validate_v3_cli.py", "the operator interface across the full lifecycle"),
    ("proofs", "validate_v3_proofs.py", "the frozen operational proofs"),
    ("proof2", "validate_v3_proof2.py", "the AP-owned Polish repair proof"),
    ("proof3", "validate_v3_proof3.py", "persistent interactive Polish resumption"),
    # --- Governed Courseware Studio M1.1 tranche A (2026-08-30): the read-only Courseware Context
    # Gateway CANDIDATE. Enumerated so the registered check reconciliation below accounts for it and
    # so the gateway surfaces cannot change without their proof re-running. Enumeration is NOT
    # acceptance, integration, selection, or activation. ---
    ("courseware_gateway", "validate_v3_courseware_gateway.py",
     "the read-only Courseware Context Gateway candidate (R1/R2-corrected): exactly one recognized "
     "Course Draft carrier and a typed refusal for everything else, enforced as a CLOSED safety "
     "projection that never claims full Course Draft validation; the inventory is the receipt's "
     "plan-bound pages and there is NO enumeration construct anywhere, so an unlisted file is "
     "unreachable however it is named; EVERY staged row is validated before any display limit and "
     "before any file is opened, so a malformed row beyond maxInventoryItems still refuses; a "
     "hostile receipt destination refuses the operation and is never echoed; artifact and snapshot "
     "identity are deterministic; a caller may never supply a path; source-use evidence matches "
     "current authority and an unverified licence closes every route; JSON is strict about "
     "duplicate keys, the non-JSON constants, and trailing values; UNC, device, extended-length, "
     "drive-relative, and reserved-device roots refuse with zero filesystem access; embedded "
     "instruction text is reported and never obeyed; every message is free of absolute paths and "
     "course prose; and NOTHING IS WRITTEN — proved statically over the engine source, at the "
     "interpreter through the audit guard, by a recording access probe over planted unlisted "
     "sentinels, and by hashing the fixtures, the gateway sources, and the synthetic carrier before "
     "and after every operation"),
    # --- Course offering interpretation CANDIDATE (2026-09-24, mission
    # CURR-OFFERING-INTERPRETATION-RECORD-V01-001): the proposed shared record and its three request-fragment
    # derivations. Enumerated so its surfaces cannot change without their proof re-running. Enumeration is NOT
    # acceptance, integration, selection, or activation; no consumer reads a fragment. ---
    ("course_offering_interpretation", "validate_v3_course_offering_interpretation.py",
     "the course offering interpretation record (grammar 0.2.0 admits ordinary records, which feed the ordinary "
     "Course Draft route under Matt Hester's owner activation of 2026-09-27, corroborated in OI56 with the contract "
     "and check active; every case here is synthetic): the closed grammar and one "
     "negative case per rule code, quote occurrence identical to both kernels' rule, bounded typed "
     "corroboration with wrong-value and wrong-association refusals, mechanical conflicts over named "
     "fields, the committed Course Draft, Assessment Program, and Instructor Guide Program fixture "
     "requests reproduced through their own validators' preparation and receiving checkers and resolvers, "
     "one section-free label across three outputs, privacy that survives derivation (direct, paraphrased, "
     "transformed, and a shared number that no scan decides), workflow-specific blockers, deterministic "
     "derivation, immutable revisions, and the zero-write proof; corrected by V01-002: weights bound to their own "
     "components with one resolved weight per component, source support kept through confirming decisions, and "
     "catalog and offering identity judged from explicit components, each against its counterexamples; "
     "corrected again by V01-003: source-support privacy carried through intermediate confirmations, "
     "calendar rows that keep their governors and full support, section-free only on affirmative "
     "evidence, and decision-attached syllabus quotes admitted only after typed checks"),
    # --- The ordinary Course Draft path from a saved syllabus reading, CANDIDATE (2026-09-26, mission
    # CURR-SYLLABUS-TO-PLAN-V01-001). Enumerated so its surfaces cannot change without their proof re-running.
    # Enumeration is NOT acceptance, integration, or activation. ACTIVATED on 2026-09-27 by Matt Hester's owner record
    # (mission CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001): the proof corroborates that record at the actual
    # root and produces under it only in a byte-verified copy, and its other worlds replace or remove it in their own
    # disposable copies (a TEST activation, the synthetic evaluation authority, or none). ---
    ("course_draft_offering_route", "validate_v3_course_draft_offering_route.py",
     "the ordinary Course Draft path from a saved syllabus reading (active since Matt Hester's owner activation of "
     "2026-09-27): the committed repository holds that owner activation, no synthetic evaluation authority and no "
     "relabelling switch; the owner activation read first, an invalid one never falling through; synthetic "
     "evaluation admitting only its exact synthetic pairs; starting configurations P1-P5 chosen per course, never "
     "standing, refusing forbidden settings and drift; one complete, deterministic, private-safe plan request per "
     "configuration or a blocked result naming what is open; the plan binding refusing drift and disagreement at "
     "resolution, production, revision and rerender (drift present when an operation starts before any write; a "
     "change landing during it under the lock, after only the lock's own writes); a rerender opening the approved "
     "plan only at its permitted path; unbound plans unchanged; bound summaries saying where each value came from "
     "with one question; P1, P4 and P5 end to end; and, under the ACTUAL owner activation, its corroboration at the "
     "actual root, P1, P4 and P5 end to end in a byte-verified copy, and degraded, edited or withdrawn copies of it "
     "refusing without fall-through"),
    # --- Course Draft student presentations, CANDIDATE (2026-09-29, mission CURR-COURSE-DRAFT-PRESENTATION-V01-001).
    # Enumerated so its surfaces cannot change without their proof re-running; enumeration is not acceptance,
    # selection, or activation. ---
    ("course_draft_presentation", "validate_v3_course_draft_presentation.py",
     "the offering and course-reference student presentations (synthetic evidence): four successor site presentations "
     "and eight starting configurations beside unchanged predecessors, never standing; the student-wording grammar; "
     "no raw stored value or ISO date, worded dates and delivery, and source access and licence stated separately "
     "under the offering wording, which names no section's meeting days, times, or number or length of meetings and "
     "points students to their section's syllabus and Blackboard instead (corrective 001); no term, term date, meeting "
     "pattern, delivery mode or year on any student-visible surface of a course reference, which says so plainly, with "
     "the plan still carrying them and the summary naming the presentation; the contents-rail setting (toc-expand 2) "
     "in all four and in no earlier presentation; notes-only, lab-led and mixed drafts end to end; the "
     "saved-reading route reaching all eight configurations; every existing presentation composing byte-identically "
     "to canonical c705af0; zero writes"),
    # --- The technical review of a change, CANDIDATE (2026-11-13, mission CURR-TECHNICAL-REVIEW-V01-001): the model-free
    # core (two pinned sets, the computed edit list, the items and the coding list, the brief, the kit, the forms and
    # the check of a return). Enumerated so its surfaces cannot change without their proof re-running. Enumeration is
    # NOT acceptance, integration, selection, or activation; no runbook selects it and no consumer reads it. ---
    ("technical_review", "validate_v3_technical_review.py",
     "the PROPOSED technical review of a change (synthetic only): every committed case of its check, one negative "
     "case per rule code with a positive twin; the edit rule on LF, CRLF and a missing final newline, with "
     "insertions, deletions, neighbors, rewrites and blank lines, and files added, removed and binary files replaced, "
     "proven by the round trip, no overlap and coverage; every stated place found again in the kit; the brief "
     "rendered verbatim; the four statuses, the coding rule and the D1 regression; a coding list with no trace of the "
     "version, the seed and the key; the kit's layout, determinism, check-only mode and no time or machine path; the "
     "good return and its summary; the comparison of two codings; the command line; the registration; and the "
     "zero-write proof around every case"),
]

# Check self-tests that are NOT reached through a validator above and that govern the record layer. The
# control model leads because it is the one every control record is measured against.
CHECK_SELF_TESTS = [
    ("control_model", "check_control_model.py", "every canonical control conforms to the shared model"),
    ("repair_closure", "check_polish_repair_closure.py", "closure-protocol record shapes + trusted registry"),
    ("course_family_profile", "check_course_family_page_profile.py", "course-family profile governance"),
    ("instructor_guide_profile", "check_instructor_guide_profile.py",
     "instructor-guide profile governance + register attribution"),
    ("authoring_profile_ratification", "check_authoring_profile_ratification.py",
     "a SIGNED Authoring profile ratification: named human decider, every answer referencing one of its own "
     "declared options, an owner-authored option attributed as such, and a two-way id-and-version binding to "
     "every profile it activates"),
    ("fixture_line_endings", "check_fixture_line_endings.py",
     "byte-exact material keeps an EXPLICIT portable policy — `text eol=lf` for text, or `binary` for "
     "an actual binary, which git never newline-converts — so a recorded SHA-256 stays reproducible "
     "across checkouts; measured over the commit candidate (committed, staged, and nonignored "
     "untracked) so staging cannot change the answer"),
    ("skip_inventory", "check_skip_inventory.py",
     "the expected-skip inventory: every case a run did NOT execute is declared, classified, "
     "attributed, drift-checked and counted, and required evidence that did not run cannot permit a "
     "clean verdict"),
    ("course_draft_plan_structure", "check_course_draft_plan_structure.py",
     "Course Draft plan structure: syllabus binding, unit inventory, visible adjustments, the "
     "draft-only ceiling, and the synthetic-profile refusal"),
    ("course_draft_approval_structure", "check_course_draft_approval_structure.py",
     "Course Draft approval structure: one human decision, approver never the recorder, the one "
     "question, the local-draft-and-preview scope, and the complete negative-authority block"),
    ("course_draft_bundle_check", "check_course_draft_bundle.py",
     "the Course Draft bundle: manifest shape, hashes, path safety, the v0.2 QMD grammar, asset "
     "inertness, and two-way page/asset reconciliation — everything refusing before the target boundary"),
    ("course_draft_runtime_records", "check_course_draft_runtime_records.py",
     "the Course Draft runtime-emitted records: receipt shape with pinned kernel version and revision "
     "lineage, disabled-execution render evidence, measured unit records, reasoned observations, and "
     "the complete 0.3.0 attempt-history validation (vocabulary, modes, chain, one initial "
     "production) — the kernel refuses its own malformed output"),
    ("course_draft_public_separation", "check_course_draft_public_separation.py",
     "no machine/governance terminology on a student-visible Course Draft surface, source or rendered, "
     "over a closed identifier- and phrase-shaped vocabulary"),
    ("course_draft_instructional_lab", "check_course_draft_lab.py",
     "the instructional-lab family's record shapes (active since 2026-09-26): the closed plan block, lab pages and "
     "student downloads bound by digest and size with the text-only download allowlist, lab obligation evidence, "
     "the proposal and both authority grammars — and exactly the owner activation, no synthetic authority, in the "
     "committed repository"),
    ("instructor_guide_selection", "check_instructor_guide_control_selection.py",
     "instructor-guide control-selection structure, binding, and conflict disclosure"),
    ("instructor_guide_projection", "check_instructor_guide_projection.py",
     "the closed nine-field assessment projection, its scalar-only construction, and the REQUIRED "
     "poison-field containment plus guard-liveness negatives"),
    ("instructor_guide_output", "check_instructor_guide_output.py",
     "register attribution enforced against a PRODUCED guide and its rendered document"),
    ("boundary_model", "check_boundary_model.py", "the public/private/LMS boundary model"),
    ("semantic_coverage", "check_semantic_coverage.py", "v2->v3 semantic coverage + the frozen proof ceiling"),
    ("operational_migration_status", "check_operational_migration_status.py",
     "current runnable/executor classification and capability-status matrix"),
    ("authoring_runtime_check", "check_authoring_runtime.py",
     "the Authoring runtime output/evidence checker is sound"),
    ("synthetic_rich_course_manifest", "check_synthetic_rich_course_manifest.py",
     "the wholly synthetic rich-course manifest rejects unsafe sources, routes, assets, and enabled execution"),
    ("ap_private_draft_runtime_check", "check_ap_private_draft_runtime.py",
     "the AP runtime filesystem/Markdown checker is sound"),
    ("template_profile_application", "check_template_profile_application.py",
     "the shared profile-application envelope rejects unsafe fields and unbound paths"),
    ("assessment_private_review_render_check", "check_assessment_private_review_render.py",
     "the synthetic Assessment private-review render checker fails closed on malformed application evidence"),
    ("assessment_draft_plan_structure", "check_assessment_draft_plan_structure.py",
     "the Assessment Draft plan grammar, private-material refusals, and standing-default machinery are sound"),
    ("assessment_draft_approval_structure", "check_assessment_draft_approval_structure.py",
     "the Assessment Draft approval record refuses templates, machine approvers, and hidden grants"),
    ("assessment_draft_package", "check_assessment_draft_package.py",
     "the Assessment Draft evidence-case battery (math, text, source, figure, layout) is sound"),
    ("assessment_program_plan_structure", "check_assessment_program_plan_structure.py",
     "the Assessment Program plan grammar: source-role separation, fact-level quote-evidenced "
     "declarations, the arithmetic calendar, the EXACT occurrence-universe correspondence "
     "(every derived sitting filled once, nothing invented or dropped), and the closed "
     "human-declared DOCTRINE IDENTITY (ecology floors, one depth role per family with its "
     "deep-practice flag agreeing with its depth, exam-support relationships, substantive "
     "waivers, coverage intentions, and the intentionally_absent validity disposition) are "
     "sound"),
    ("assessment_program_approval_structure", "check_assessment_program_approval_structure.py",
     "the Assessment Program approval record refuses templates, machine approvers, hidden grants, and "
     "the projection vocabulary misapplied to itself"),
    ("assessment_program_guide_planning_export", "check_assessment_program_guide_planning_export.py",
     "the producer-side check of a guide planning export: grammar 0.2.0 obligations, the calendar "
     "mapping rules over in-memory records (teaching week from the occurrence date, the "
     "no-class conflict, the reported gap, unscheduled placement, the family words), the "
     "missing-duration and unexportable-title refusals, held and deferred artifacts never "
     "exported, and the committed export fixtures"),
    ("assessment_program_package", "check_assessment_program_package.py",
     "the Assessment Program manifest reconciliation battery (silent gaps, phantom production, "
     "double dispositions, count fudges), the RECOMPUTED DOCTRINE EVIDENCE (projections "
     "re-derived from the frozen plan and the produced members, so missing, malformed, "
     "fabricated, or drifted evidence refuses and a validity pass is never accepted), and the "
     "MARKER-FIRST completion refusal (a package carrying its incompleteness marker is reported "
     "as an incomplete private program, safe to resume, never as complete) are sound"),
    ("page_observed_anatomy", "check_page_observed_anatomy.py",
     "observed anatomy/extent/examples/practice/outcomes distinguishes the strong benchmark reference from "
     "each damaged derivative on exactly its declared property set"),
    ("page_observed_visual_evidence", "check_page_observed_visual_evidence.py",
     "observed visual/executable evidence distinguishes declared-but-absent visuals, missing rendered "
     "output, unrendered plotting source, missing interpretation, and unevidenced or stale numeric claims"),
    ("wig_plan_structure", "check_weekly_instructor_guide_plan_structure.py",
     "the Weekly Instructor Guide plan grammar: the five-authority sources block, schedule-derived "
     "meeting inventory shape, disclosed conflicts, the privacy ceiling, and every committed bad "
     "fixture refused for exactly its declared defect"),
    ("wig_approval_structure", "check_weekly_instructor_guide_approval_structure.py",
     "the Weekly Instructor Guide approval grammar: the one exact question, the named-human gate, "
     "recorder/approver distinctness, digest-scoped bindings, the all-false negative-authority "
     "block, and template refusal"),
    ("wig_document", "check_weekly_instructor_guide_document.py",
     "the Weekly Instructor Guide document record: total and exclusive register attribution, "
     "per-register bindings, body/record_only presentation against the composed page, section "
     "neutrality, and open questions that stay open"),
    ("wig_projection", "check_weekly_instructor_guide_assessment_projection.py",
     "the closed assessment metadata projection: unknown fields, private paths, answer/key/rubric/"
     "security leakage, point values, and item-length content all refused"),
    ("wig_package", "check_weekly_instructor_guide_package.py",
     "the produced-tree closure: exact layout, digest cross-bindings, deterministic markdown "
     "recomposition, render-evidence binding, and neutrality screens over the standing package"),
    ("wig_profile", "check_weekly_instructor_guide_profile.py",
     "the AUTHORITATIVE Weekly Instructor Guide profile of its own closed template kind: the exact "
     "identity block, the closed role/register/control/condition vocabularies, and the material "
     "shape constraints document validation and rendering are governed by"),
    ("wig_schedule", "check_weekly_instructor_guide_schedule.py",
     "the canonical schedule record: identity binding, week boundaries, weekday/date agreement, "
     "deterministic order, unique meeting identities, and collision refusal"),
    ("wig_instructor_input", "check_weekly_instructor_guide_instructor_input.py",
     "the canonical instructor-input record: identity binding, the required human privacy "
     "attestation, closed decision kinds, named-human authorship, and the honestly stated "
     "high-risk screens"),
    ("wig_print_profile", "check_weekly_instructor_guide_print_profile.py",
     "the SEPARATE print-presentation authority of its own closed kind: US Letter geometry, one "
     "restrained accent with grayscale survival, the 9.5 pt body and 8 pt visual-text floors, the "
     "closed print-native primitive vocabulary, the adapted-visual rule, and the clean-output "
     "boundary with no dedicated feedback page and no universal total-page ceiling"),
    ("wig_extra_problems", "check_weekly_instructor_guide_extra_problems.py",
     "the structured instructor-only reserve: the closed problem-card grammar, stable identity and "
     "deterministic order, per-meeting coverage against the profile floor, re-computed arithmetic "
     "evidence, the exact guide-authored origin literal, and the assessment-separation boundary"),
    ("wig_default_authority", "check_weekly_instructor_guide_default_authority.py",
     "the owner/default authority: the immutable dated epoch's closed grammar and named-human "
     "decider, the current-default selector's exactly-one-current epoch list and governed "
     "digest-pinned route, and the TWO-WAY selection binding to both standing profiles"),
    ("wig_runtime_records", "check_weekly_instructor_guide_runtime_records.py",
     "the runtime records as closed shapes and a cross-consistent set: receipts, evidence, "
     "markers, transactions, and the hash-chained attempt ledger with exactly one terminal per "
     "attempt and digest-proven lineage"),
    ("course_offering_interpretation_check", "check_course_offering_interpretation.py",
     "the course offering interpretation checker: every committed synthetic record validates, "
     "one record id and revision carry one content, and every committed case refuses with exactly its "
     "declared finding codes (positive variants validate), the V01-002 and V01-003 corrective cases included; "
     "and the ordinary route's fixture records, proposal and synthetic source validate, Matt Hester's owner "
     "activation of the route (2026-09-27) stands, validates and is what the gate's own read returns, no synthetic "
     "evaluation authority stands in the committed repository, and degraded authorities refuse, degraded copies of "
     "the actual owner activation among them"),
    ("course_draft_starting_configuration", "check_course_draft_starting_configuration.py",
     "the Course Draft starting configurations (active with the ordinary route since 2026-09-27; chosen per course, "
     "never standing): each committed configuration's closed grammar, chosen "
     "per course and never standing, its profiles resolved at their exact versions, and every forbidden setting "
     "and degraded shape refused"),
    ("technical_review_records_check", "check_technical_review_records.py",
     "the PROPOSED technical review records' checker: the committed synthetic briefs, both forms of the build and "
     "the good return are clean, and every committed case refuses with exactly its declared rule codes while its "
     "positive twin is clean, with every rule code covered"),
    ("pdf_programs_and_scratch", "check_pdf_programs_and_scratch.py",
     "every script of scripts/ starts and looks up pdftotext and pdfinfo only through scripts/_pdf_programs.py and "
     "reads a scratch folder's name only as CURRICULUM_AGENT_V3_SCRATCH: each rule fails on a planted script and "
     "passes on its clean twin, the module's exemption holds for its own name only, and the repository passes"),
    # --- Two checks that are NOT registered in registries/available_foundation.v3.yml (2026-12-13, mission
    # CURR-HARNESS-V1-FINAL-POLISH-001, decisions D7 and D8). Every row above is a registered check; these two keep
    # repository tooling in shape and govern no record or contract, so they have no check record, and the registry
    # (pinned by seven handbook entries) is left as it is. The reconciliation below runs registered checks only, so
    # without these rows nothing would run them. ---
    ("gch_primitives", "check_gch_primitives.py",
     "scripts/_gch/ keeps the rules that let it hold kernel code safely (regular packages, no location state, "
     "absolute imports without cycles, no unused import, every moved name imported back by its facade, the kernels' "
     "absence scans repeated over the moved modules, the PDF-program and scratch rules, no libyaml loader): each "
     "rule fails on a planted tree, the repository passes, and the shared lock file and record stamps keep their "
     "contracts"),
    ("gch_cli", "check_gch_cli.py",
     "pyproject.toml, CITATION.cff and gch/ carry one version and requirements.txt's PyYAML pin, only the gch package "
     "is installed, every forward target exists and no script imports gch: each rule fails on a planted tree and the "
     "repository passes; gch, run as python -m gch, passes arguments and exit codes through unchanged, refuses "
     "outside a checkout, and its doctor reports every setting"),
]

# Registered checks that are PATH-DRIVEN by design and carry no self-test: they validate a specific record
# instance, so there is nothing to run them against without one. They are exercised inside the proof and
# operator-CLI validators above, and are named here so their absence from the self-test list reads as a
# recorded fact rather than an oversight.
PATH_DRIVEN_CHECKS = [
    ("control_profile", "check_control_profile_structure.py", "exercised via validate_v3_proofs"),
    ("external_operation", "check_polish_external_operation_structure.py", "exercised via validate_v3_cli"),
    ("findings_ledger", "check_polish_findings_ledger.py", "exercised via validate_v3_proofs"),
    ("change_batch", "check_polish_change_batch.py", "exercised via validate_v3_proofs"),
    ("workspace", "check_polish_workspace_structure.py", "exercised via validate_v3_proofs"),
    # Found by the registry reconciliation below rather than by memory — which is the point of having it.
    ("run_report", "check_run_report_structure.py", "requires --path; exercised via validate_v3_proofs"),
    ("template_conformance", "check_template_conformance.py",
     "requires --page/--expected; exercised via validate_v3_proofs"),
    ("trace_evidence", "check_trace_evidence_structure.py",
     "requires --path; exercised via validate_v3_proofs / proof2 / proof3"),
]

def registered_checks():
    """Every check the registry declares, as {check_id: executable}. The registry is the enumeration."""
    import yaml
    with open(os.path.join(ROOT, "registries", "available_foundation.v3.yml"), encoding="utf-8") as f:
        reg = yaml.safe_load(f) or {}
    out = {}
    for entry in (reg.get("checks") or []):
        if isinstance(entry, dict) and entry.get("id") and entry.get("executable"):
            out[entry["id"]] = os.path.basename(str(entry["executable"]))
    return out

# Non-validator integrity tools that must also be clean.
INTEGRITY = [
    ("frozen_v2_inventory", "verify_inventory_hashes.py", "the frozen v2 objects still match their pins"),
]

# --- governed environmental NON-APPLICABILITY -----------------------------------------------------
# Exactly one tool in this suite depends on something OUTSIDE the v3 repository, and it says so itself:
# `verify_inventory_hashes.py` is "the ONLY v3 command that consults v2", and its own header states that
# "Bootstrap / cold-root / Proof 1 / semantic-coverage validation must NEVER need the frozen v2 root."
# A cold `git archive` of this repository therefore cannot run it, and the suite reporting that as a
# FAILURE was the suite contradicting the tool's own governing statement — an environmental fact dressed
# up as a defect.
#
# The declaration below is deliberately narrow, and it is a DECLARATION rather than a rule the suite
# infers:
#
#   * it names ONE executable, ONE exit code, and ONE stdout marker, and all three must match;
#   * the exit code is the tool's own documented "the frozen root / commit could not be USED" code (2).
#     Exit 1 — the code it returns when an object is MISSING, CHANGED, DUPLICATE, or UNVERIFIED — is a
#     real finding and stays a hard failure here, so nothing this tool exists to catch can hide behind
#     an environment;
#   * it may not name a tool that any governance surface obliges (asserted below), so it can never open
#     a hole in the obligation model;
#   * a non-applicable tool is REPORTED as N/A with its reason, never as OK. "We could not run it" and
#     "we ran it and it was clean" are different claims and only the second is evidence.
#
# On a working machine the sibling v2 repository is present, the tool runs for real, and this
# declaration does nothing at all.
ENVIRONMENTAL_NON_APPLICABILITY = [
    {
        "key": "frozen_v2_inventory",
        "script": "verify_inventory_hashes.py",
        "exit_code": 2,
        "stdout_marker": "UNUSABLE:",
        "reason": ("the frozen curriculum-agent-v2 repository is not reachable from this checkout. It is "
                   "a SEPARATE, frozen root that a `git archive` of v3 cannot contain, and this tool is "
                   "the only v3 command that consults it"),
        "still_fatal": ("exit 1 — a MISSING, CHANGED, DUPLICATE, or UNVERIFIED frozen-v2 object — is a "
                        "real provenance finding and still fails this suite"),
    },
]

# --- the governance obligation model --------------------------------------------------------------
# A change anywhere in one of these surfaces obliges the named validators. The suite proves the mapping
# is satisfiable and then satisfies it; it never lets a governance surface exist with nothing checking it.
GOVERNANCE_OBLIGATIONS = [
    ("controls/", ["control_model", "foundation"],
     "a control record is measured against the shared control model, and indexed by the foundation"),
    ("control_profiles/", ["foundation", "course_draft_presentation", "proofs", "profile_calibration", "course_draft_labs",
                           "course_draft_offering_route", "course_draft_starting_configuration",
                           "course_offering_interpretation", "course_offering_interpretation_check"],
     "a control profile is a selection template over controls, not a control; its record check is "
     "path-driven and is exercised through the proof validator. A change is ALSO re-checked against the "
     "calibration validator, because these records now carry the invariant evidence-policy layer and the "
     "page-construction expectations that real live-course pages are preflighted against — a profile edit "
     "can silently stop describing the courses it was calibrated on. The candidate lab proof reads this "
     "surface directly: it names the standing notes baseline (CL04) and measures the mixed course's notes "
     "against it (CL07), and every lab plan binds the lab baseline and a notes baseline from here by digest "
     "(corrective V01-002)"
     ". Starting configurations pin profiles here at exact versions, so the configuration check, the "
     "offering record's check and proof (which re-measure every chosen configuration), and the route "
     "proof re-run (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("contracts/", ["foundation", "repair_closure"],
     "an artifact contract must be registered, and the closure contracts have record-shape checks"),
    ("registries/", ["foundation"],
     "the registry must stay 1:1:1 with the check records and their executables"),
    ("checks/", ["foundation"],
     "a check record must be registered and paired with exactly one executable"),
    ("runbooks/", ["foundation"], "a runbook must be registered and resolver-governed"),
    ("template_profiles/", ["foundation", "course_draft_presentation", "course_family_profile", "instructor_guide_profile", "profile_calibration",
                            "course_draft", "assessment_draft", "course_draft_labs", "course_draft_offering_route",
                            "course_draft_starting_configuration", "course_offering_interpretation",
                            "course_offering_interpretation_check"],
     "a template profile must be registered; a course-family profile and an instructor-guide profile are "
     "each governance-checked by the checker that owns their kind. A course-family anatomy profile is ALSO "
     "re-checked against the calibration validator: its role vocabulary and its LIFECYCLE decide what real "
     "published pages report, and flipping one to `active` turns advisory findings into blocking ones. The "
     "candidate lab proof reads this surface directly: it compares the candidate lab layout with the standing "
     "site presentation it re-composes (CL13) and refuses the standing one on a lab plan (CL04) (corrective "
     "V01-002)"
     ". Starting configurations pin profiles here at exact versions, so the configuration check, the "
     "offering record's check and proof (which re-measure every chosen configuration), and the route "
     "proof re-run (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("registries/course_portfolio.v3.yml", ["foundation", "curriculum_sweep"],
     "the portfolio registry IS the sweep's enumeration, so a change to who is in the portfolio is "
     "re-checked against the sweep that iterates it"),
    ("scripts/polish_closure.py", ["closure", "repair_closure", "control_model"],
     "a closure RULE change alters what `verified_closed` means, so the control model that governs the "
     "closure policy is re-checked with it"),
    ("scripts/_ap_projection.py", ["instructor_guide", "instructor_guide_projection", "control_model"],
     "this module IS the trusted selective reader, and the no-grant permission for a key-selective read of a "
     "private assessment manifest attaches to the MECHANISM rather than to any operation's intention — so a "
     "change to it is re-checked against the projection closure, the poison-field containment, and the "
     "control that grants the exemption"),
    ("scripts/polish_supersession.py", ["reinspection", "control_model"],
     "a supersession RULE change alters which historical operations may be carried forward and which "
     "prior human decisions still bind, so the control model that governs the doctrine is re-checked "
     "with it"),
    ("migration/", ["foundation", "semantic_coverage", "operational_migration_status"],
     "provenance completeness, the frozen proof ceiling, and current execution-status classification"),
    ("scripts/_authoring_runtime.py",
     ["authoring_runtime", "authoring_rich_course_fixture", "authoring_preview", "foundation",
      "course_draft_labs", "course_draft_instructional_lab"],
     "bounded Authoring generation/render policy must be exercised end-to-end and remain registered. Since "
     "AW-1 this module also owns the SHARED page-assembly seam and the target/private/boundary guards that "
     "the staged preview writer reuses, so a change to it is re-checked against that vertical too — "
     "otherwise one page grammar could drift into two with neither caller wrong. The candidate lab module "
     "imports it directly (its refusal error and the staged-tree symlink sweep) and the lab checker imports its "
     "single private/graded lexicon, so the lab proof and the lab check self-test are re-run with it (corrective "
     "V01-002)"),
    ("examples/authoring_preview/", ["authoring_preview"],
     "these fixtures are the ONLY human authority in AW-1's validation: the committed grant is a real "
     "person's authorization and the committed request is their authored content. Editing either changes "
     "what every positive case is testing, and a validator that could author its own grant would be "
     "proving the harness can authorize itself"),
    ("examples/published_page_snapshots/", ["run_plan", "authoring_preview", "profile_calibration"],
     "byte-exact snapshots of the published course pages that RP09, AW32, and calibration C1/C2/D3/E5 "
     "were calibrated against, pinned at a named source commit (PROVENANCE.yml there). Editing a "
     "snapshot changes what those cases measure, so the three validators that read the tree are "
     "re-checked; each also carries an advisory case that names live-page drift without failing"),
    ("scripts/check_authoring_runtime.py", ["authoring_runtime", "authoring_rich_course_fixture", "foundation"],
     "the assembled-candidate checker must cover both the generic Authoring path and the bounded synthetic rich-course graph"),
    ("scripts/check_synthetic_rich_course_manifest.py", ["synthetic_rich_course_manifest", "authoring_rich_course_fixture", "foundation"],
     "the fixture-only manifest grammar must keep static assets, source linkage, routes, and execution fail-closed"),
    ("scripts/assessment_production_cli.py",
     ["assessment_program", "assessment_draft", "assessment_guide_metadata", "foundation"],
     "the Assessment Production command surface must remain bounded and plain; since the planning "
     "export it carries the program-guide-planning-export command, so a change is re-checked "
     "against the end-to-end proof that drives it as a subprocess"),
    ("scripts/authoring_cli.py",
     ["authoring_runtime", "course_draft", "weekly_instructor_guide", "foundation", "course_draft_labs",
      "course_draft_offering_route"],
     "the Authoring command surface must remain bounded and executable — and since "
     "V01-019 it carries the five weekly-guide commands, so a change is re-checked "
     "against that kernel too (V01-022 closed this omission). The candidate lab proof imports it to inspect "
     "the Course Draft commands' flags (CL13) and drives it as the real CLI (CL01 and every lifecycle case) "
     "(corrective V01-002)"
     ". The route proof drives its offering-check and offering-plan-request commands "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/_instructor_guide_program.py",
     ["instructor_guide_program", "foundation", "course_offering_interpretation", "weekly_teaching_guide"],
     "the candidate parent's only orchestration path: marker-first completion, "
     "truthful child-approval projection, serial re-entry, and exact accounting all "
     "live here"),
    ("scripts/validate_v3_instructor_guide_program.py", ["instructor_guide_program", "course_offering_interpretation"],
     "the dedicated synthetic proof of the candidate parent"),
    ("examples/instructor_guide_program_fixtures/",
     ["instructor_guide_program", "course_offering_interpretation", "course_offering_interpretation_check"],
     "the wholly synthetic five-week program corpus every program case measures"),
    ("scripts/check_weekly_instructor_guide_approval_structure.py",
     ["weekly_instructor_guide", "instructor_guide_program", "foundation"],
     "the approval grammar BOTH kernels honor: the V01-022 projection vocabulary "
     "lives here, so a change is re-checked against the standalone weekly regression "
     "AND the program's projected lifecycle"),
    ("scripts/authoring_run_plan.py", ["run_plan", "authoring_preview", "foundation"],
     "the Run Plan carries human intent into a bounded operation; a change here can let a "
     "recommendation be recorded as a decision, which no downstream check would catch. Since AW-1 it also "
     "owns `runnable()`, the one predicate standing between an accepted plan and a write, so a change is "
     "re-checked against the preview vertical that consumes it"),
    ("scripts/authoring_draft_grant.py",
     ["authoring_preview", "run_plan", "foundation", "course_offering_interpretation",
      "course_offering_interpretation_check", "course_draft_labs", "course_draft_instructional_lab",
      "course_draft_offering_route", "course_draft_starting_configuration"],
     "this module IS the only path by which a plan becomes runnable. A change to how a grant is matched, "
     "how its staging boundary is measured, or how its single use is recorded can let a selection read as "
     "an authorization, a grant survive the target changing under it, or one approval buy two runs — none "
     "of which any downstream check would catch, because everything downstream assumes this held. The "
     "candidate lab module and the lab checker import it directly (file digests, link and ancestor sweeps, and "
     "the human-authorship screen), so the lab proof and the lab check self-test are re-run with it "
     "(corrective V01-002)"
     ". The route proof and the starting-configuration check use its file digest and link sweep "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/authoring_preview.py", ["authoring_preview", "foundation"],
     "the only write path after an accepted plan. A change here can escape the authorized staging root, "
     "reach the accepted course, or substitute the writer's own account for the observer's verdict"),
    ("scripts/course_production_grant.py", ["course_production", "foundation"],
     "this module is the ONLY path by which a course-scoped production grant becomes runnable. A change "
     "to how it matches the charter, pins compositions, measures the target root, or records the single "
     "use in the ledger can let one approval buy two courses, or a re-pointed grant survive the charter "
     "changing under it — and everything downstream assumes this held"),
    ("scripts/_course_production.py", ["course_production", "foundation"],
     "the only write path after an accepted course-production grant. A change here can escape the "
     "authorized target root, skip the independent observers, or let the writer's account of the draft "
     "substitute for the observed one — including the model_drafted_under_grant provenance itself"),
    ("examples/course_production_fixtures/", ["course_production"],
     "the grant fixtures are what the structure check and the production validator prove their refusals "
     "against; editing them changes what every negative case is testing"),
    ("scripts/_courseware_gateway.py", ["courseware_gateway", "foundation"],
     "the read-only context gateway engine is the only place its refusal boundaries, its "
     "classification screen, its containment rules, and its three permitted private-state reads "
     "live. A change here can widen what leaves this repository — which is the whole point of the "
     "surface — and nothing downstream would catch it"),
    ("scripts/courseware_gateway.py", ["courseware_gateway", "foundation"],
     "the transport installs the interpreter-level read-only guard, and it must do so AFTER every "
     "import and BEFORE it reads a byte of the request; an ordering change silently removes the "
     "enforcement the contract claims"),
    ("examples/courseware_gateway/", ["courseware_gateway"],
     "the synthetic carrier fixtures are what every gateway positive and negative case is measured "
     "against; editing them changes what the proof proves"),
    ("scripts/_course_draft.py", ["course_draft", "course_draft_presentation", "foundation", "course_offering_interpretation", "course_draft_labs",
                                  "course_draft_offering_route", "course_offering_interpretation_check",
                                  "technical_review", "technical_review_records_check"],
     "the Course Draft kernel is the only write path after a plan-bound human approval. A change here "
     "can escape the approved target root, flatten a byte-preserved page, weaken the production-scope "
     "verification, let a drifted plan run under an old approval, or leak machine/governance "
     "vocabulary onto a student-visible surface"
     ". It re-derives a bound plan's offering binding through the offering module, which also calls it "
     "to resolve a derived request's production scope, so the route proof and the offering record's "
     "check re-run (CURR-SYLLABUS-TO-PLAN-V01-001)."
     " The technical review candidate's rules count prose words with it, so its proof and its check's self-test "
     "re-run (CURR-TECHNICAL-REVIEW-V01-001)."),
    ("examples/course_draft_fixtures/", ["course_draft", "course_draft_presentation", "course_draft_plan_structure",
                                         "course_draft_approval_structure", "course_draft_bundle_check",
                                         "course_draft_public_separation", "course_offering_interpretation",
                                         "course_offering_interpretation_check", "course_draft_labs",
                                         "course_draft_offering_route"],
     "the plan/approval/bundle fixtures are what the kernel checkers and the Course Draft validator "
     "prove their refusals against; editing them changes what every negative case is testing"
     ". The route proof builds its unbound comparison world from them (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("template_profiles/style_assets/", ["course_draft", "foundation", "course_draft_labs"],
     "the repository-owned site style asset is pinned by content hash inside the standing site "
     "presentation profile; a change here without the matching pin edit makes every staging and "
     "rerender verification refuse"),
    ("scripts/authoring_preflight.py", ["profile_calibration", "run_plan", "foundation"],
     "the read-only preflight is how a proposed profile is judged against a real course before anyone "
     "ratifies it. A change to how it resolves a composition, measures family fit, or decides that NO "
     "profile describes an artifact changes the evidence a ratification decision rests on — and its first "
     "family-fit implementation ranked on findings and crowned the loosest profile, so this surface has "
     "already been wrong once in exactly that way"),
    ("scripts/_artifact_observation.py",
     ["page_observation", "page_observed_anatomy", "page_observed_visual_evidence", "authoring_runtime",
      "format_consistency", "foundation"],
     "this module IS the shared observed-evidence layer: it is what makes a restored check compare a "
     "declaration against the artifact rather than against itself, and the Authoring runtime now derives its "
     "reconciliation from it. A change is re-checked against the observer's own purity and boundary proofs, "
     "both consuming checks, the runtime that writes its output, and the Polish engine whose structural "
     "observer it extends"),
    ("scripts/_observed_expectations.py",
     ["page_observation", "page_observed_anatomy", "page_observed_visual_evidence", "foundation",
      "profile_calibration"],
     "the control-profile settings resolver is the only reader of the construction choices, so a change to "
     "it changes what every observed-evidence check measures against — including the rule that a child may "
     "never weaken a structural posture"),
    ("scripts/_page_benchmarks.py", ["page_observation", "page_observed_anatomy",
                                     "page_observed_visual_evidence"],
     "the benchmark materializer defines what the damaged derivatives ARE, so a change to it changes the "
     "discrimination test itself"),
    ("examples/page_observation_benchmarks/", ["page_observation", "page_observed_anatomy",
                                               "page_observed_visual_evidence"],
     "the reference artifact and the declared mutations are the superiority test's evidence base"),
    ("scripts/_assessment_runtime.py", ["assessment_runtime", "foundation"],
     "private AP grant, boundary, accounting, and transactional-write policy must be exercised end-to-end"),
    ("scripts/_assessment_review_render.py", ["assessment_review_render", "foundation"],
     "synthetic-only fixed-fixture rendering, resolver-pinned profile materialization, and private-output policy must be exercised end-to-end"),
    ("scripts/check_assessment_private_review_render.py", ["assessment_review_render", "foundation"],
     "the focused AP review-render checker revalidates actual PDF/profile/evidence binding"),
    ("scripts/check_template_profile_application.py", ["template_profile_application", "foundation"],
     "the shared profile-application envelope must keep authority, source, projection, delivery, and LMS fields "
     "outside output-layout customization"),
    ("scripts/polish_instructor_guide.py", ["instructor_guide", "instructor_guide_profile_binding", "foundation"],
     "the private Guide executor must preserve resolver selection, assertion-only spec binding, and profile-to-output evidence"),
    ("scripts/_ig_render.py", ["instructor_guide", "instructor_guide_profile_binding", "foundation"],
     "the Guide renderer must materialize only declared executable profile presentation grammar"),
    ("scripts/assessment_production_cli.py", ["assessment_runtime", "assessment_review_render",
                                              "assessment_draft", "foundation"],
     "the AP command surface must remain bounded and executable for each authorized vertical"),
    ("scripts/_assessment_draft.py", ["assessment_draft", "foundation"],
     "the Assessment Draft kernel is the only write path after a plan-bound human approval; a change "
     "here can decide an approval, escape the approved target, weaken a screen, or break the "
     "last-good-preview guarantee"),
    ("scripts/_assessment_draft_content.py", ["assessment_draft", "foundation"],
     "the closed grammar, mathematics vocabulary, figure model, XeLaTeX composition, and rendered "
     "screens are the student-visible boundary; a change here changes what can reach a page"),
    ("scripts/check_assessment_draft_plan_structure.py", ["assessment_draft", "foundation"],
     "the plan/decision-machinery checker must keep refusing what the kernel relies on it to refuse"),
    ("scripts/check_assessment_draft_approval_structure.py", ["assessment_draft", "foundation"],
     "the approval checker is the recorded-decision gate; weakening it weakens the one authorization"),
    ("scripts/check_assessment_draft_package.py", ["assessment_draft", "foundation"],
     "the package checker re-derives the produced tree; a change can stop detecting tampering"),
    ("examples/assessment_draft_fixtures/", ["assessment_draft", "foundation"],
     "the plan/source/figure/evidence-case fixtures are what the Assessment Draft validator and "
     "checker self-tests prove their refusals against"),
    ("scripts/_assessment_program.py", ["assessment_program", "foundation", "course_offering_interpretation"],
     "the course-program orchestrator derives child approvals as projections of one recorded human "
     "decision; a change here can widen what a projection authorizes, break the exact "
     "planned/produced/held/deferred reconciliation, or bypass the syllabus-authority verification"),
    ("scripts/check_assessment_program_plan_structure.py",
     ["assessment_program", "foundation", "course_offering_interpretation", "course_offering_interpretation_check",
      "course_draft_offering_route"],
     "the program plan checker is the source-role separation gate: families, weights, cadence, and "
     "dates are citable only to the byte-bound syllabus"
     ". The ordinary syllabus route's proof imports it through the offering module "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/check_assessment_program_approval_structure.py", ["assessment_program", "foundation"],
     "the program approval checker owns the projection vocabulary the child approval checker "
     "consumes; weakening it weakens both authorizations"),
    ("scripts/check_assessment_program_package.py", ["assessment_program", "foundation"],
     "the program package checker re-derives the reconciled inventory; a change can stop detecting "
     "a silent gap or a tampered child binding"),
    ("examples/assessment_program_fixtures/",
     ["assessment_program", "foundation", "course_offering_interpretation", "course_offering_interpretation_check"],
     "the synthetic syllabi (including the fifteen-week full-term syllabus whose declared "
     "rhythms expand to the fifty-five-assessment scale fixture), program plans, and child "
     "content are what the Assessment Program validator proves its verifications, its readable "
     "intake budget, and its refusals against"),
    ("scripts/_assessment_program_guide_export.py",
     ["assessment_guide_metadata", "assessment_program_guide_planning_export", "foundation"],
     "the Assessment Production-owned planning export: its four-file read allowlist, source "
     "verification through the program kernel's own approval seam, the teaching-week mapping from "
     "the occurrence DATE, and byte-exact re-derivation all live here; a change is evidenced only "
     "by the dedicated validator's sentinel-audited export and the producer check"),
    ("scripts/check_assessment_program_guide_planning_export.py",
     ["assessment_guide_metadata", "assessment_program_guide_planning_export", "foundation"],
     "the producer check's mapping battery and re-derivation gate"),
    ("scripts/validate_v3_assessment_guide_metadata.py", ["assessment_guide_metadata"],
     "the dedicated producer -> export -> consumer proof, its sentinel audit, and its zero-write "
     "posture are themselves governed"),
    ("examples/assessment_guide_metadata_fixtures/",
     ["assessment_guide_metadata", "assessment_program_guide_planning_export"],
     "the synthetic STAT 20100 program syllabi (ordinary and fall-break), the break-term teaching "
     "calendar, and the forbidden-file sentinels the allowlist audit plants"),
    ("scripts/check_weekly_instructor_guide_assessment_projection.py",
     ["weekly_instructor_guide", "assessment_guide_metadata", "wig_projection",
      "assessment_program_guide_planning_export", "foundation"],
     "the ONE checker of both projection grammars: the unchanged 0.1.0 synthetic-only gate and the "
     "0.2.0 export grammar the producer emits and the consumer admits; a change here is re-checked "
     "against the weekly lifecycle, the producer check, and the end-to-end proof"),
    ("scripts/check_weekly_instructor_guide_plan_structure.py",
     ["weekly_instructor_guide", "assessment_guide_metadata", "wig_plan_structure", "foundation",
      "course_offering_interpretation", "course_offering_interpretation_check", "course_draft_offering_route",
      "weekly_teaching_guide"],
     "the plan grammar and, since 0.6.0, the ONE shared time-plan derivation the kernel runs; a "
     "change here can let a 12-minute allocation pass for a planned 15"
     ". The ordinary syllabus route's proof imports it through the offering module "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/check_weekly_instructor_guide_document.py",
     ["weekly_instructor_guide", "assessment_guide_metadata", "wig_document", "foundation",
      "weekly_teaching_guide"],
     "the document grammar and the displayed-pacing equality gate"),
    ("scripts/_assessment_program_cadence.py",
     ["assessment_program", "foundation", "course_offering_interpretation", "course_offering_interpretation_check",
      "course_draft_offering_route"],
     "the structured cadence model derives WHICH assessments exist and WHEN from the syllabus "
     "and the governed calendar; a change here changes the occurrence universe a human approves"
     ". The ordinary syllabus route's proof imports it through the offering module "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/_assessment_program_doctrine.py", ["assessment_program", "foundation"],
     "the retained-doctrine projection decides what the course-level ecology, deep-practice, "
     "coverage, and package-accounting checkers are shown; a change here can weaken a retained "
     "gate or manufacture evidence for a check that never ran"),
    ("scripts/_key_free_draft_safety.py", ["authoring_runtime", "assessment_runtime", "foundation",
                                           "course_draft_labs", "course_draft_instructional_lab"],
     "shared key-free/private-content normalization and refusal policy must be exercised by both bounded runtimes. "
     "The candidate lab checker imports its visible-text normalization for every lab string and download, so "
     "the lab check self-test and the lab proof are re-run with it (corrective V01-002)"),
    ("scripts/_validator_runtime.py",
     ["accessibility_readiness", "course_draft_presentation", "assessment_draft", "assessment_guide_metadata", "assessment_program",
      "assessment_review_render",
      "assessment_runtime", "authoring_preview", "authoring_rich_course_fixture", "authoring_runtime",
      "authorization", "closure", "course_draft", "course_production", "curriculum_sweep", "format_consistency",
      "instructor_guide", "instructor_guide_program", "live_apply", "operator_cli", "profile_calibration",
      "proof2", "proof3", "proofs", "reinspection", "run_plan", "weekly_instructor_guide", "foundation",
      "course_offering_interpretation", "course_draft_labs", "course_draft_offering_route",
      "weekly_teaching_guide"],
     "the SHARED validator scaffolding: the before/after tree digests, synthetic-world allocation and "
     "removal, the case recorders, the guarded _state/polish/ run remover, and (since CURR-SUITE-STATE-"
     "ISOLATION-V01-001) the validation world - the tool-owned state root and repository mirror - that "
     "these validators bind at module level. It reads no record and decides nothing, but a change to it "
     "changes how every one of them measures, records, cleans up, or is kept off the repository, so each is "
     "re-checked with it (CURR-VALIDATOR-RUNTIME-V01-001, V02-001, and V02-002: every validator in the "
     "fold binds it, courseware_product_view outside the roster included; the studio-bridge registered "
     "check binds the world too; none carries its own copy). The candidate lab proof binds it too (its case "
     "recorder, tree digests, and YAML and digest helpers), so it is re-run with it (corrective V01-002)"
     ". The ordinary syllabus route's proof uses it directly (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    (".gitattributes", ["fixture_line_endings", "foundation", "course_offering_interpretation", "course_draft_labs",
                        "course_draft_instructional_lab", "weekly_teaching_guide"],
     "these attributes ARE the portability policy for every recorded raw-byte baseline — `text eol=lf` "
     "for textual material and `binary` for actual binaries, which git must never newline-convert; a "
     "change here can make a byte-perfect commit unreproducible on another platform, or corrupt an "
     "image by sweeping it into text normalization"),
    ("registries/expected_skips.v3.yml", ["skip_inventory", "foundation"],
     "the inventory is the only record of which cases a green run did NOT exercise, so changing it "
     "changes what a clean verdict means — it may never be edited without the reconciler running"),
    ("scripts/_weekly_instructor_guide_screens.py", ["weekly_instructor_guide", "wig_document",
     "wig_extra_problems", "foundation"],
     "this product's OWN pure screens: the clean-output lexicon, the offering-boundary and privacy "
     "probes, the assessment-separation probes, and the closed arithmetic evaluator; the legacy "
     "section-neutral lexicon deliberately does not govern an offering-bound product that prints "
     "real dates and times"),
    ("scripts/_weekly_instructor_guide.py",
     ["weekly_instructor_guide", "assessment_guide_metadata", "foundation",
      "course_offering_interpretation", "course_offering_interpretation_check", "course_draft_offering_route",
      "weekly_teaching_guide"],
     "the Weekly Instructor Guide kernel CANDIDATE: plan resolution, the recording seam, document "
     "composition, staging/promotion, revision, rerender, recovery, and settlement all live here; "
     "a change is only evidenced by its dedicated validator — and, since the planning-export "
     "consumer seam, by the end-to-end producer -> consumer proof as well"
     ". The ordinary syllabus route's proof imports it through the offering module "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/validate_v3_weekly_instructor_guide.py", ["weekly_instructor_guide", "foundation"],
     "the candidate kernel's only exerciser: its isolation posture (one temporary world, the "
     "re-pointed synthetic history seam, the repository zero-write proof) is itself governed"),
    ("examples/weekly_instructor_guide_fixtures/", ["weekly_instructor_guide", "wig_plan_structure",
     "wig_approval_structure", "wig_document", "wig_projection", "wig_package", "wig_profile",
     "wig_print_profile", "wig_extra_problems", "wig_schedule", "wig_instructor_input",
     "foundation", "weekly_teaching_guide"],
     "the wholly synthetic corpus (the irregular non-M/W/F week, the no-class entry, the "
     "assessment-bearing week's closed projection, the human teaching-decision record, and every "
     "committed refusal fixture) is what the candidate proves its lifecycle and refusals against"),
    ("decisions/", ["foundation", "course_draft_presentation", "instructor_guide_selection", "authoring_profile_ratification", "course_draft",
                    "assessment_draft", "course_draft_labs", "course_draft_instructional_lab",
                    "course_draft_offering_route", "course_offering_interpretation_check",
                    "course_offering_interpretation", "weekly_teaching_guide"],
     "a recorded human decision ACTIVATES a profile the moment it is signed, so the surface is obliged to a "
     "validator that checks its structure and its two-way binding — the activation invariant, discharged "
     "rather than merely stated. The candidate lab family's gate reads its two FIXED authority paths here (an "
     "owner activation, not instantiated, and a synthetic evaluation authority, validation worlds only), whose "
     "grammar the lab checker owns and whose absence its self-test and the lab proof assert; the lab proof also "
     "reads the historical ratification (CL13) and resolves every lab plan against the current-default selector "
     "and epoch it binds by digest (corrective V01-002)"
     ". The ordinary syllabus route reads its two fixed authority paths here the same way "
     "(CURR-SYLLABUS-TO-PLAN-V01-001). Since Matt Hester's owner activation of that route "
     "(2026-09-27, CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001) the offering record's check and its "
     "proof (OI56) corroborate the owner activation standing at the first path, re-measuring the route proposal "
     "it binds, and refuse a synthetic evaluation authority at the second; the proof's key is added here because "
     "OI56 reads those two records."),
    # --- Course offering interpretation CANDIDATE (2026-09-24, CURR-OFFERING-INTERPRETATION-RECORD-V01-001) ---
    ("scripts/_course_offering_interpretation.py",
     ["course_draft_presentation", "course_offering_interpretation", "course_offering_interpretation_check", "foundation",
      "course_draft_offering_route"],
     "the record's rules and its three derivations live here: the typed corroboration, the dependency and "
     "classification propagation, the named-field precedence, the workflow requirement tables, and every "
     "emitted fragment field; a change is evidenced only by the focused proof and the checker battery"
     ". The ordinary syllabus route lives here too: the gate, the complete derivation, and the plan "
     "binding its proof exercises (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/check_course_offering_interpretation.py",
     ["course_offering_interpretation_check", "course_offering_interpretation", "foundation",
      "course_draft_offering_route"],
     "the registered checker and its exact-code case runner, which the focused proof also drives"
     ". The route proof imports it (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/validate_v3_course_offering_interpretation.py", ["course_offering_interpretation"],
     "the focused proof's isolation posture (scratch worlds, the three receiving validators' own "
     "preparation, the re-pointed weekly seam, the zero-write proof) is itself governed"),
    ("examples/course_offering_interpretation_fixtures/",
     ["course_draft_presentation", "course_offering_interpretation", "course_offering_interpretation_check", "course_draft_offering_route"],
     "the synthetic records, the two synthetic syllabi and the synthetic schedule they bind, and the "
     "committed cases are what every positive and negative outcome is measured against"
     ". The route's records, syllabi, run choices, cases and synthetic authority source live here too "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    # --- Course offering interpretation corrective (2026-09-24, CURR-OFFERING-INTERPRETATION-RECORD-V01-002, R4): the
    # proof's DIRECT dependencies, read from the imports of the module, the checker, and the validator and from the
    # records' bindings, registered so that a change to any of them re-runs this proof. Registration only: nothing
    # these entries name was changed, and an entry states this proof's dependency, not the dependency's whole
    # audience. Existing entries above that the proof also depends on were extended by appending its keys:
    # _validator_runtime, _assessment_program_cadence, _weekly_instructor_guide, authoring_draft_grant,
    # check_assessment_program_plan_structure, check_weekly_instructor_guide_plan_structure, _course_draft,
    # _assessment_program, _instructor_guide_program, validate_v3_instructor_guide_program, the Course Draft,
    # Instructor Guide Program, and Assessment Program fixture folders, and .gitattributes. A module-level
    # dependency obliges the checker battery too, because its self-test runs the module over the committed records.
    ("scripts/polish_engine.py", ["course_offering_interpretation", "course_offering_interpretation_check",
                                  "course_draft_offering_route"],
     "the module binds sha256_bytes for the in-memory byte identity of patched sources"
     ". The ordinary syllabus route's proof imports it through the offering module "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/polish_workbench.py", ["course_offering_interpretation", "course_offering_interpretation_check",
                                     "course_draft_offering_route"],
     "the module binds canonical_digest, the identity of every record revision and predecessor"
     ". The ordinary syllabus route's proof imports it through the offering module "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/check_course_draft_plan_structure.py",
     ["course_offering_interpretation", "course_offering_interpretation_check", "course_draft_labs",
      "course_draft_instructional_lab", "course_draft_offering_route", "course_draft_starting_configuration"],
     "the module reads DELIVERY_PATTERNS and REQUIRED_FIELDS; the proof checks every Course Draft overlay with it "
     "(the candidate lab checker reads its owner-decision screen, and its validate_plan reaches the lab block)"
     ". Its validate_plan checks the optional offering binding, and the starting-configuration checker "
     "resolves profiles through it (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/check_instructor_guide_program_plan_structure.py",
     ["course_offering_interpretation", "course_offering_interpretation_check", "course_draft_offering_route"],
     "the module reads NUMBER_WORDS and the Program request keys; the proof checks every guide overlay with it"
     ". The ordinary syllabus route's proof imports it through the offering module "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/check_weekly_instructor_guide_schedule.py",
     ["course_offering_interpretation", "course_offering_interpretation_check", "course_draft_offering_route"],
     "the module validates every bound schedule record with it"
     ". The ordinary syllabus route's proof imports it through the offering module "
     "(CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("template_profiles/instructor_guide.weekly_guide.yml",
     ["course_offering_interpretation", "course_offering_interpretation_check", "weekly_teaching_guide"],
     "a committed record's default binds this profile's extra-problem reserve by digest and key"),
    ("scripts/_scratch.py", ["course_draft_presentation", "course_offering_interpretation", "course_draft_labs", "course_draft_offering_route",
                             "technical_review", "technical_review_records_check",
                             "pdf_programs_and_scratch", "page_observation", "profile_calibration",
                             "page_observed_anatomy", "page_observed_visual_evidence"],
     "the proof allocates and discards every synthetic world through it (so does the candidate lab proof: "
     "corrective V01-002)"
     ". The ordinary syllabus route's proof uses it directly (CURR-SYLLABUS-TO-PLAN-V01-001)."
     " So do the technical review candidate's proof and its check's self-test (CURR-TECHNICAL-REVIEW-V01-002)."
     " The PDF programs check's self-test discards its world through it, and the page benchmarks resolve their root "
     "through it (CURR-PDF-TOOLS-AND-SCRATCH-V01-001)."),
    ("scripts/validate_v3_course_draft.py", ["course_draft_presentation", "course_offering_interpretation", "course_draft_labs",
                                             "course_draft_offering_route"],
     "the proof prepares its Course Draft world with this validator's build_world (and the candidate lab "
     "regression drives its repository mirror, CLI, and world helpers)"
     ". The ordinary syllabus route's proof uses it directly (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/validate_v3_assessment_program.py", ["course_offering_interpretation"],
     "the proof prepares its Assessment Program sessions with this validator's Session and world"),
    ("scripts/validate_v3_suite.py", ["course_offering_interpretation", "course_draft_labs",
                                      "course_draft_offering_route", "technical_review"],
     "the proof reads this roster and these obligations to check its own registration (so does the candidate "
     "lab proof, CL14: corrective V01-002)"
     ". The route proof reads them too, SP17 (CURR-SYLLABUS-TO-PLAN-V01-001)."
     " So does the technical review candidate's proof, TRV090 (CURR-TECHNICAL-REVIEW-V01-001)."),
    ("contracts/shared/course_offering_interpretation.yml", ["course_offering_interpretation"],
     "the proof compares the contract's tables with the module's"),
    ("checks/shared/course_offering_interpretation.yml", ["course_offering_interpretation"],
     "the proof checks the check record's executable and contract binding"),
    ("registries/available_foundation.v3.yml", ["course_offering_interpretation", "technical_review"],
     "the proof checks that the registry indexes its contract and check"
     " (the technical review candidate's proof checks its three contracts and its check, TRV090)"),
    # --- Course Draft instructional labs CANDIDATE (2026-09-25, mission CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-001):
    # registration and direct dependencies only. The kernel imports the lab module and the lab checker, so a change
    # to either reaches every Course Draft run and the offering proof that drives the kernel; the bundle,
    # separation, and runtime-record checkers carry the lab family's structural half. Existing entries the proof
    # also depends on were extended by appending its keys: _course_draft, the Course Draft fixture folder, the
    # style assets, .gitattributes, check_course_draft_plan_structure, and validate_v3_course_draft. ---
    # --- Lab corrective (2026-09-25, CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-002, R3): the DIRECT dependencies of the lab
    # module, checker, and validator (by import) and the records they read, so a change to any of them re-runs the
    # lab proof, and a dependency of the checker also re-runs the checker's self-test (the checker does not import
    # the module). Registration only: nothing these rows name changed for it, and a key states this proof's
    # dependency, not the dependency's whole audience. Keys were APPENDED to existing rows - _authoring_runtime,
    # authoring_cli, authoring_draft_grant, _key_free_draft_safety, _validator_runtime, _scratch,
    # check_course_draft_public_separation, validate_v3_suite, and the control_profiles/, template_profiles/ and
    # decisions/ surfaces - and no row was added or removed. CL14 of the lab proof re-derives the map by AST. ---
    ("scripts/_course_draft_labs.py",
     ["course_draft_presentation", "course_draft_labs", "course_draft", "course_offering_interpretation", "foundation"],
     "the candidate lab family's kernel half — the authority gate, lab resolution and scope, plan-bound lab "
     "verification, staging, and the render boundary — imported by the Course Draft kernel for every plan"),
    ("scripts/check_course_draft_lab.py",
     ["course_draft_instructional_lab", "course_draft_labs", "course_draft", "course_offering_interpretation",
      "foundation"],
     "the lab family's record shapes and download allowlist, read by the kernel and by the bundle and plan checkers"),
    ("scripts/validate_v3_course_draft_labs.py", ["course_draft_labs", "foundation"],
     "the candidate lab family's only end-to-end exerciser"),
    ("scripts/check_course_draft_bundle.py",
     ["course_draft", "course_draft_bundle_check", "course_draft_labs", "course_draft_instructional_lab",
      "technical_review", "technical_review_records_check"],
     "the v0.2 page grammar, the lab link forms, and the bundle-root sweep a lab-bearing bundle is measured by"
     ". The technical review candidate's rules use its fence scanner (CURR-TECHNICAL-REVIEW-V01-001)."),
    ("scripts/check_course_draft_public_separation.py",
     ["course_draft", "course_draft_public_separation", "course_draft_labs", "course_draft_instructional_lab",
      "course_draft_offering_route"],
     "the closed vocabulary scanned over every student-visible surface, student downloads included; the lab "
     "checker imports it for every lab string and download, so its self-test re-runs too (corrective V01-002)"
     ". The route proof scans every bound summary with it (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("scripts/check_course_draft_runtime_records.py",
     ["course_draft", "course_draft_runtime_records", "course_draft_labs"],
     "the receipt's optional lab block and the lab records are validated here before the kernel writes them"),
    ("examples/course_draft_lab_fixtures/", ["course_draft_presentation", "course_draft_labs", "course_draft_instructional_lab",
                                             "course_draft_offering_route", "course_offering_interpretation",
                                             "course_offering_interpretation_check"],
     "the synthetic lab courses, bundles, bad bundles, and synthetic authority source every lab case is measured "
     "against; editing them changes what the proof proves"
     ". The route's P4 and P5 fixture records bind two of these syllabi by raw digest, so the route "
     "proof and the offering record's check and proof re-run (CURR-SYLLABUS-TO-PLAN-V01-001)."),
    ("decisions/authoring/course_draft_instructional_lab_v01_proposal.yml",
     ["course_draft_labs", "course_draft_instructional_lab"],
     "the proposal is bound by digest by the synthetic authority source and by every resolved lab plan"),
    ("template_profiles/site_layout.course_family_instructional_labs.yml", ["course_draft_labs", "foundation"],
     "the candidate lab layout is bound by digest into every resolved lab plan"),
    ("control_profiles/course_draft_instructional_lab_baseline.yml", ["course_draft_labs", "foundation"],
     "the candidate lab baseline is bound by digest into every resolved lab plan"),
    # --- The ordinary Course Draft path from a saved syllabus reading, CANDIDATE (2026-09-26, mission
    # CURR-SYLLABUS-TO-PLAN-V01-001; inactive until its owner activation stands). Registration only, as above: each
    # row states the route proof's (or the starting-configuration check's) dependency. The offering module imports the
    # configuration checker, so that checker obliges both offering keys too (OI48). ---
    ("scripts/validate_v3_course_draft_offering_route.py", ["course_draft_offering_route", "foundation"],
     "the route's focused proof itself"),
    ("scripts/check_course_draft_starting_configuration.py",
     ["course_draft_presentation", "course_draft_starting_configuration", "course_draft_offering_route", "course_offering_interpretation",
      "course_offering_interpretation_check", "foundation"],
     "the starting-configuration checker: its self-test, the route proof, and the offering record that imports it"),
    ("starting_configurations/", ["course_draft_presentation", "course_draft_starting_configuration", "course_draft_offering_route", "foundation",
                                  "course_offering_interpretation", "course_offering_interpretation_check"],
     "the starting configurations, each bound by raw digest by the records that choose it and the plans that bind it; "
     "the offering record's check re-measures every chosen one"),
    ("examples/course_draft_starting_configuration_fixtures/", ["course_draft_starting_configuration"],
     "the starting-configuration check's refused fixtures"),
    ("decisions/authoring/course_draft_offering_route_v01_proposal.yml",
     ["course_draft_offering_route", "course_offering_interpretation_check", "foundation"],
     "the route's proposal: its gate binds it by digest; the offering checker's self-test validates it"),
    # --- Course Draft student presentations, CANDIDATE (2026-09-29, mission CURR-COURSE-DRAFT-PRESENTATION-V01-001):
    # the presentation proof, obliged above by every surface it reads or imports (the kernel and lab module, the
    # offering module and configuration checker, the site presentations, baselines, decisions, configurations and the
    # three fixture trees it builds its synthetic plans from, the Course Draft proof's mirror harness, the scratch
    # allocator and the validator runtime), and by its own two rows here. ---
    ("scripts/validate_v3_course_draft_presentation.py", ["course_draft_presentation", "foundation"],
     "the student-presentation proof itself"),
    ("examples/course_draft_presentation_fixtures/", ["course_draft_presentation"],
     "the golden composition digests every existing presentation must keep reproducing (PR12)"),
    # --- Weekly Instructor Guide TEACHING FORMAT, CANDIDATE (2026-09-30, mission
    # CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001; proposed and unselected). Registration and the dedicated
    # validator's DIRECT dependencies only, as above: each row states that validator's dependency (plus, for a
    # checker this mission changed, who else runs it), not the dependency's whole audience. Existing entries
    # the validator also depends on were extended by appending its key: decisions/, _validator_runtime,
    # .gitattributes, _weekly_instructor_guide, check_weekly_instructor_guide_plan_structure and _document,
    # _instructor_guide_program, the weekly fixture folder (the teaching fixture lives under it), and the
    # first-format content profile. The first-format records pinned byte-identical by the validator's golden
    # and standing cases are registered below where no exact row named them before. ---
    ("scripts/_weekly_teaching_guide_format.py",
     ["weekly_teaching_guide", "weekly_instructor_guide", "wig_profile", "wig_print_profile", "wig_document",
      "wig_extra_problems", "foundation"],
     "the teaching format's section tables and mechanical rules: the kernel and the profile, print-profile, "
     "document, and extra-problem checkers import it and dispatch on its declaration, so a change here is "
     "re-checked by the dedicated validator, the first format's validator, and those four self-tests"),
    ("scripts/validate_v3_weekly_teaching_guide.py", ["weekly_teaching_guide", "foundation"],
     "the teaching format's lifecycle exerciser, under the actual 2026-10-02 activation: its r1-current world "
     "for the gate's other side, its golden byte-identity cases, and its zero-write posture are themselves governed"),
    ("template_profiles/instructor_guide.weekly_teaching_guide.yml",
     ["weekly_teaching_guide", "wig_profile", "foundation"],
     "the teaching format's content profile (0.1.0, selected by the 2026-10-02 epoch); the profile checker's "
     "self-test loads it"),
    ("template_profiles/instructor_guide.weekly_teaching_guide_print.yml",
     ["weekly_teaching_guide", "wig_print_profile", "foundation"],
     "the teaching format's print profile (0.1.0, selected by the 2026-10-02 epoch); the print-profile "
     "checker's self-test loads it"),
    ("controls/pedagogy/weekly_teaching_guide_authoring_standard.yml", ["weekly_teaching_guide"],
     "the advisory, reviewer-judged authoring standard the teaching content profile names"),
    ("scripts/check_weekly_instructor_guide_profile.py",
     ["weekly_teaching_guide", "weekly_instructor_guide", "wig_profile", "foundation"],
     "the profile checker dispatches on the teaching_format declaration; the kernel imports it for every plan"),
    ("scripts/check_weekly_instructor_guide_print_profile.py",
     ["weekly_teaching_guide", "weekly_instructor_guide", "wig_print_profile", "foundation"],
     "the print-profile checker reads the flowing layout block; the kernel imports it for every plan"),
    ("scripts/check_weekly_instructor_guide_extra_problems.py",
     ["weekly_teaching_guide", "weekly_instructor_guide", "wig_extra_problems", "foundation"],
     "the reserve checker carries the teaching format's problem block beside the unchanged first-format one; "
     "the kernel imports it for every document"),
    ("scripts/check_weekly_instructor_guide_default_authority.py",
     ["weekly_teaching_guide", "weekly_instructor_guide", "wig_default_authority", "foundation"],
     "the selection gate the validator proves still refuses the proposed pair, and the two additive "
     "vocabulary words its test epoch uses"),
    ("scripts/check_weekly_instructor_guide_package.py", ["weekly_teaching_guide"],
     "the validator checks every produced teaching package with it, re-pointed into its test world"),
    ("template_profiles/instructor_guide.weekly_guide_print.yml", ["weekly_teaching_guide"],
     "the first-format print profile, pinned byte-identical and composed by the golden cases"),
    ("runbooks/authoring/instructor_guide_program.yml", ["weekly_teaching_guide"],
     "pinned byte-identical, and copied into the test world the validator's test epoch binds by digest"),
    ("controls/policy/instructor_guide_program.yml", ["weekly_teaching_guide"],
     "pinned byte-identical, and copied into the test world the validator's test epoch binds by digest"),
    ("scripts/_name_screen.py", ["instructor_guide_program", "foundation"],
     "the shared name matcher every authorship name screen applies (CURR-AUTHORSHIP-NAME-SCREEN-V01-001): the "
     "name-screen battery (the NS cases) tests it directly, checks its shared lists against the screens' own "
     "vocabularies, and drives every name screen through its own entry point; the foundation keeps it "
     "registered. The screens reach it through their existing imports"),
    # --- The technical review of a change, CANDIDATE (2026-11-13, CURR-TECHNICAL-REVIEW-V01-001): registration and
    # direct dependencies only. Its rules import the Course Draft kernel's prose word counter and the bundle check's
    # fence scanner, and its proof reads this roster and the registry, so the keys were APPENDED to those four existing
    # rows (_course_draft, check_course_draft_bundle, validate_v3_suite, and the registry) and no row was removed. ---
    ("scripts/_technical_review.py", ["technical_review", "technical_review_records_check", "foundation"],
     "the rules of the technical review: the two sets, the edit rule and its three proofs, the items, the pairing "
     "and the coding list, the brief's grammar and render, the kit and its forms, the check of a return, and the "
     "comparison of two codings"),
    ("scripts/technical_review_cli.py", ["technical_review", "foundation"],
     "the command line the proof drives in-process: check-brief, build (and its check-only mode), check-pins, "
     "check-return and compare-codings"),
    ("scripts/check_technical_review_records.py", ["technical_review_records_check", "technical_review", "foundation"],
     "the registered checker and its exact-code case runner, which the focused proof also drives"),
    ("scripts/validate_v3_technical_review.py", ["technical_review"],
     "the focused proof's own cases and its zero-write proof are themselves governed"),
    ("examples/technical_review_fixtures/", ["technical_review", "technical_review_records_check"],
     "the synthetic sets, lists, briefs, earlier findings, good return and committed cases every positive and "
     "negative outcome is measured against"),
    ("contracts/shared/technical_review_brief.yml", ["technical_review"],
     "the proof compares the contract's rule codes with the module's"),
    ("contracts/shared/technical_review_kit.yml", ["technical_review"],
     "the proof compares the contract's rule codes with the module's"),
    ("contracts/shared/technical_review_return.yml", ["technical_review"],
     "the proof compares the contract's rule codes with the module's"),
    ("checks/shared/technical_review_records.yml", ["technical_review"],
     "the proof checks the check record's executable, contracts and lifecycle"),
    # --- The technical review, 0.2.0 (2026-11-16, CURR-TECHNICAL-REVIEW-V02-001): the template of the reviewer's
    # mission file, which every build reads, and the ledger's contract. Registration rows only. ---
    ("scripts/technical_review_mission_template.md", ["technical_review", "technical_review_records_check"],
     "every build fills it into the kit's mission file, and the committed cases change their own copies of it"),
    ("contracts/shared/technical_review_ledger.yml", ["technical_review"],
     "the proof compares the contract's rule codes with the module's"),
    # --- The PDF programs and the scratch name (2026-11-14, CURR-PDF-TOOLS-AND-SCRATCH-V01-001): registration and
    # direct dependencies only. Every tool that started pdftotext or pdfinfo in the mission's measurement and is a
    # roster key is obliged by the module; the bridge's and the pagination check's self-tests, which also start it, run
    # in every suite through the registered-check reconciliation. The scratch keys were APPENDED to the existing
    # scripts/_scratch.py row and no row was removed. ---
    ("scripts/_pdf_programs.py", ["weekly_instructor_guide", "instructor_guide_program", "operator_cli",
                                  "assessment_program", "assessment_draft", "assessment_guide_metadata",
                                  "weekly_teaching_guide", "instructor_guide", "proof2", "assessment_review_render",
                                  "pdf_programs_and_scratch", "foundation"],
     "the one stated way every script finds pdftotext and pdfinfo (the environment name, else the first on PATH): a "
     "change here changes which program every PDF reading and every toolchain record uses"),
    ("scripts/check_pdf_programs_and_scratch.py", ["pdf_programs_and_scratch", "foundation"],
     "the registered check that keeps every start and lookup of the two programs, and every scratch folder's name, "
     "in the stated ways; its self-test's planted cases are its own"),
    # --- The shared package scripts/_gch/ and the packaging (2026-12-13, CURR-HARNESS-V1-FINAL-POLISH-001, D7 and D8):
    # registration rows only. The tools whose scripts import a _gch module are reached by the runner's import graph;
    # these rows name the checks that read the surfaces themselves. ---
    ("scripts/_gch/", ["gch_primitives"],
     "check_gch_primitives.py reads every module of the package for its rules and repeats the kernels' absence scans "
     "over the moved code"),
    ("pyproject.toml", ["gch_cli"],
     "check_gch_cli.py holds the packaging metadata to one version, one pin and the gch package alone"),
    ("gch/", ["gch_cli"],
     "check_gch_cli.py reads the forwarder's version and forward table and runs it in a world of its own"),
]


# --- non-authoritative documentation-maintenance: handbook freshness -----------------------------
# The operator Handbook under handbook/ is NON-AUTHORITATIVE explanatory evidence, not a governed
# surface: it obliges no validator and appears in no GOVERNANCE_OBLIGATIONS. Running its own read-only
# freshness tool here keeps the handbook's source-basis freshness HONEST AND AUTOMATIC — a source change
# that invalidates a handbook entry is surfaced on every suite pass rather than only when somebody
# remembers to run it separately. It is deliberately NOT fail-closed on drift: a stale handbook entry is a
# documentation-maintenance NOTICE, never a governance error, because the handbook may never gain
# authority over the harness it describes (OPERATING_RULES.md §§4, 9). A BROKEN mechanism (its self-test
# fails, or the tool / captured source basis is missing) IS an error — the maintenance signal itself must
# be sound. In a cold export the tool, the entries, and the captured source basis are all committed, so it
# runs there too. It writes nothing.
HANDBOOK_FRESHNESS = "handbook/tools/check_handbook_freshness.py"


def _run(script, args=()):
    """Run one read-only tool and capture its verdict. Never passes --emit; nothing here writes."""
    proc = subprocess.run([sys.executable, os.path.join(HERE, script)] + list(args),
                          cwd=ROOT, capture_output=True, text=True, errors="replace")
    out = (proc.stdout or "") + (proc.stderr or "")
    m = re.findall(r"RESULT:\s*(\d+)\s*(?:ERROR|FAILURE|issue)", out)
    counted = sum(int(x) for x in m) if m else None
    return proc.returncode, counted, out


def _run_root(relpath, args=()):
    """Run a read-only tool located relative to ROOT (not scripts/). Never passes --emit."""
    proc = subprocess.run([sys.executable, os.path.join(ROOT, *relpath.split("/"))] + list(args),
                          cwd=ROOT, capture_output=True, text=True, errors="replace")
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def _non_applicable(key, script, rc, out):
    """Return the DECLARED non-applicability for this tool's outcome, or None.

    All four of (key, script, exit code, stdout marker) must match the declaration. Matching on the exit
    code alone would let any future meaning of that code slip through; requiring the tool's own printed
    marker means the tool has to say for itself that it could not run.
    """
    for d in ENVIRONMENTAL_NON_APPLICABILITY:
        if d["key"] == key and d["script"] == script and rc == d["exit_code"] \
                and d["stdout_marker"] in (out or ""):
            return d
    return None


def _governance_surfaces_present():
    present = []
    for surface, obliged, why in GOVERNANCE_OBLIGATIONS:
        p = os.path.join(ROOT, *surface.rstrip("/").split("/"))
        if os.path.exists(p):
            present.append((surface, obliged, why))
    return present


def _changed_since(ref):
    """Which governance surfaces changed since `ref`, per git. Advisory: git absence is not an error."""
    try:
        proc = subprocess.run(["git", "diff", "--name-only", ref], cwd=ROOT,
                              capture_output=True, text=True, errors="replace")
        if proc.returncode != 0:
            return None, "git diff against %r failed: %s" % (ref, (proc.stderr or "").strip()[:120])
        changed = [ln.strip().replace("\\", "/") for ln in (proc.stdout or "").splitlines() if ln.strip()]
    except OSError as e:
        return None, "git is not available (%s)" % e
    hits = []
    for surface, obliged, why in GOVERNANCE_OBLIGATIONS:
        s = surface.rstrip("/")
        if any(c == s or c.startswith(s + "/") for c in changed):
            hits.append((surface, obliged, why))
    return hits, None


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description="Run the canonical v3 validation suite (read-only).")
    ap.add_argument("--changed-since", default=None,
                    help="name the governance surfaces changed since this git ref, and why each "
                         "obliged validator ran (advisory; the whole suite runs regardless)")
    ap.add_argument("--quiet", action="store_true", help="print one line per tool, not full output")
    a = ap.parse_args(argv)

    results = {}
    errors = []
    not_applicable = []
    # Cases a validator declined to run. Never an error — a skip is honest — but never invisible either:
    # a green suite must say how many cases it did NOT exercise.
    skipped_cases = []
    # {case_id: emitted reason} and {case_id: suite key}, reconciled against the expected-skip inventory
    # after every tool has run. `observed_case_ids` is every case seen REPORTING a result, which is how an
    # inventory entry whose case has started executing again is detected and retired.
    observed_skips = {}
    skip_origin = {}
    observed_case_ids = set()
    degraded = []
    print("=== curriculum-agent-v3 canonical validation suite (read-only) ===")
    print("root: %s\n" % ROOT)

    # A declaration that names a tool some governance surface obliges would let an environment silently
    # satisfy an obligation. Asserted here rather than assumed, before anything runs.
    _obliged = {k for _s, keys, _w in GOVERNANCE_OBLIGATIONS for k in keys}
    for d in ENVIRONMENTAL_NON_APPLICABILITY:
        if d["key"] in _obliged:
            errors.append("the environmental non-applicability declaration names %r, which a governance "
                          "surface obliges — an environment may never satisfy an obligation" % d["key"])

    for group, items in (("validator", VALIDATORS), ("check self-test", CHECK_SELF_TESTS),
                         ("integrity", INTEGRITY)):
        print("--- %ss ---" % group)
        for key, script, why in items:
            if not os.path.exists(os.path.join(HERE, script)):
                results[key] = ("MISSING", None)
                errors.append("%s: %s is not present" % (key, script))
                print("  %-22s MISSING  %s" % (key, script))
                continue
            args = ["--self-test"] if group == "check self-test" else []
            rc, counted, out = _run(script, args)
            na = _non_applicable(key, script, rc, out)
            if na:
                # N/A, never OK: the tool did not run, and saying it was clean would be a claim about
                # evidence that does not exist.
                results[key] = ("N/A", None)
                not_applicable.append((key, na))
                print("  %-22s %-5s exit=%d — NOT APPLICABLE HERE: %s" % (key, "N/A", rc, na["reason"]))
                print("        %s" % na["still_fatal"])
                continue
            ok = (rc == 0)
            results[key] = ("OK" if ok else "FAIL", counted)
            print("  %-22s %-5s exit=%d %s— %s"
                  % (key, "OK" if ok else "FAIL", rc,
                     ("(%d finding(s)) " % counted) if counted else "", why))
            # A CLEAN EXIT MAY CONCEAL UN-RUN CASES, so the skips are hoisted to suite level.
            #
            # This suite already refuses to let "we could not run it" read as "we ran it and it was clean" —
            # but only at TOOL granularity, via ENVIRONMENTAL_NON_APPLICABILITY and the exit code. A validator
            # that exits 0 while SKIPPING cases internally was reported as plain `OK`, and its skips lived
            # only in output nobody reads on a green run.
            #
            # That gap became live on 2026-07-30: the owner-ratified profile rename retired an id the real
            # durable ITX workspace pins, so three reinspection cases stopped being runnable and began
            # skipping. Before the rename they FAILED loudly; after it they would have vanished into an `OK`.
            # The number of cases a green suite actually exercised must not be able to fall silently.
            #
            # As of 2026-07-31 the skips are no longer merely HOISTED, they are RECONCILED. Each is emitted in
            # the governed shape `SKIPPED[<case_id>]: <reason>` and matched against
            # registries/expected_skips.v3.yml by check:skip_inventory below, so a new skip, a vanished skip, a
            # drifted reason, or a rising skip count is an error rather than a line in a wall of output. A skip
            # carrying `permits_clean_verdict: false` degrades this suite's verdict outright.
            governed = skipinv.parse_skips(out)
            for cid, reason in governed.items():
                # Case ids live in ONE namespace across the whole suite, because the inventory keys on the
                # id alone. Two validators using the same id would silently overwrite each other here and one
                # of the two skips would vanish from the reconciliation — the precise regression this
                # machinery exists to prevent, reintroduced by the machinery itself. A collision is therefore
                # an error rather than last-writer-wins.
                if cid in observed_skips and skip_origin.get(cid) != key:
                    errors.append("case id %r is emitted by BOTH %s and %s. Case ids are one namespace "
                                  "across the suite, so a collision makes one of the two skips invisible to "
                                  "the expected-skip inventory. Rename one." % (cid, skip_origin[cid], key))
                    continue
                observed_skips[cid] = reason
                skip_origin[cid] = key
            for ln in out.splitlines():
                m = CASE_RESULT.match(ln)
                if m:
                    observed_case_ids.add(m.group("case_id"))
            untagged = [ln.strip() for ln in out.splitlines() if UNTAGGED_SKIP.match(ln.strip())]
            for ln in untagged:
                errors.append("%s emitted a skip with NO case id, which cannot be reconciled against the "
                              "expected-skip inventory: %s" % (key, ln[:140]))
            skipped = sorted("SKIPPED[%s]: %s" % (c, governed[c]) for c in governed) + untagged
            if skipped:
                skipped_cases.append((key, skipped))
                print("        NOTE  %d case(s) SKIPPED — reported, never counted as clean:" % len(skipped))
                for ln in skipped:
                    print("          %s" % ln[:150])
            if not ok:
                errors.append("%s (%s) exited %d" % (key, script, rc))
                if not a.quiet:
                    for line in out.splitlines():
                        if "ERROR" in line or "FAIL" in line:
                            print("        %s" % line.strip()[:160])
        print("")

    print("--- path-driven checks (no self-test by design; exercised elsewhere) ---")
    path_driven_scripts = set()
    for key, script, where in PATH_DRIVEN_CHECKS:
        path_driven_scripts.add(script)
        present = os.path.exists(os.path.join(HERE, script))
        print("  %-22s %-5s %s" % (key, "present" if present else "MISSING", where))
        if not present:
            errors.append("path-driven check %s is not present" % script)
    print("")

    # --- every REGISTERED check is reconciled: run its self-test, or account for why not ---
    # The registry is the enumeration, so a check added to the repo cannot quietly escape this suite.
    print("--- registered-check reconciliation (the registry is the enumeration) ---")
    # Validators count as "named" too: `check:foundation_integrity` IS validate_v3_bootstrap.py, and
    # running it a second time here would report the same findings twice under two labels.
    named = ({s for _k, s, _w in CHECK_SELF_TESTS} | path_driven_scripts
             | {s for _k, s, _w in VALIDATORS} | {s for _k, s, _w in INTEGRITY})
    try:
        reg_checks = registered_checks()
    except Exception as e:                                                 # noqa: BLE001
        reg_checks = {}
        errors.append("the check registry could not be read (%s) — the suite cannot prove its own "
                      "coverage" % e)
    ran, accounted, unaccounted = 0, 0, []
    for cid, script in sorted(reg_checks.items()):
        if not os.path.exists(os.path.join(HERE, script)):
            errors.append("registered check %s names executable %s, which is not present" % (cid, script))
            continue
        if script in named:
            accounted += 1
            continue
        rc, counted, out = _run(script, ["--self-test"])
        if rc == 0:
            ran += 1
        elif rc == 2 or "unrecognized arguments" in out or "the following arguments are required" in out:
            # Path-driven and not declared as such. That is exactly the drift this block exists to catch:
            # the check is registered, it cannot self-test, and nothing in this suite claims to cover it.
            unaccounted.append((cid, script, "is path-driven but is not declared in PATH_DRIVEN_CHECKS"))
        else:
            errors.append("registered check %s (%s) self-test exited %d%s"
                          % (cid, script, rc, (" with %d finding(s)" % counted) if counted else ""))
    print("  %d registered check(s): %d named above, %d additional self-test(s) run clean, %d unaccounted"
          % (len(reg_checks), accounted, ran, len(unaccounted)))
    for cid, script, why in unaccounted:
        print("  UNACCOUNTED %-42s %s" % (cid, why))
        errors.append("registered check %s (%s) %s — a registered check this suite neither runs nor "
                      "accounts for is an unchecked check" % (cid, script, why))
    print("")

    # --- the governance obligation is asserted, not assumed ---
    print("--- governance obligations ---")
    for surface, obliged, why in _governance_surfaces_present():
        unmet = [o for o in obliged if results.get(o, ("MISSING",))[0] != "OK"]
        missing = [o for o in obliged if o not in results]
        status = "OK" if not unmet else "UNMET"
        print("  %-22s %-5s -> %s" % (surface, status, ", ".join(obliged)))
        print("        %s" % why)
        if missing:
            errors.append("governance surface %s obliges validator(s) %s that the suite does not run — "
                          "a governed surface with nothing checking it is an unchecked surface"
                          % (surface, missing))
        elif unmet:
            errors.append("governance surface %s is present and its obliged validator(s) %s did not pass"
                          % (surface, unmet))
    print("")

    # --- handbook freshness: non-authoritative documentation-maintenance (writes nothing) ---
    # NOT part of the governance-obligation accounting above; the handbook is not a governed surface. A
    # stale entry is a NOTICE, not a suite error; only a broken freshness mechanism is an error.
    print("--- handbook freshness (non-authoritative documentation-maintenance) ---")
    if not os.path.exists(os.path.join(ROOT, *HANDBOOK_FRESHNESS.split("/"))):
        print("  (handbook freshness tool absent — skipped; the handbook is optional and non-authoritative)")
    else:
        rc_st, _out_st = _run_root(HANDBOOK_FRESHNESS, ["--self-test"])
        print("  self-test  %-5s exit=%d -> the scoped-freshness mechanism is sound"
              % ("OK" if rc_st == 0 else "FAIL", rc_st))
        if rc_st != 0:
            errors.append("handbook freshness --self-test failed — the doc-maintenance mechanism is broken")
        rc_fr, out_fr = _run_root(HANDBOOK_FRESHNESS, ["--quiet"])
        if rc_fr == 0:
            print("  freshness  OK    exit=0 -> every handbook entry current against its captured source basis")
        elif rc_fr == 1:
            mfr = re.search(r"RESULT:\s*(\d+)\s*review_required", out_fr)
            nfr = int(mfr.group(1)) if mfr else 0
            print("  freshness  NOTE  exit=1 -> %d handbook entr(y/ies) review_required "
                  "(documentation-maintenance; non-authoritative, NOT a suite error)" % nfr)
            for line in out_fr.splitlines():
                if line.strip().startswith("STALE"):
                    print("        %s" % line.strip())
        else:
            print("  freshness  FAIL  exit=%d -> the freshness tool could not run" % rc_fr)
            errors.append("handbook freshness could not run (exit %d) — its captured source basis or "
                          "entries may be missing" % rc_fr)
    print("")

    if a.changed_since:
        print("--- governance surfaces changed since %s ---" % a.changed_since)
        hits, note = _changed_since(a.changed_since)
        if hits is None:
            print("  (not determined: %s)" % note)
        elif not hits:
            print("  none — no control, policy, contract, registry, check, runbook, profile, migration, "
                  "or closure-rule change in this range")
        else:
            for surface, obliged, why in hits:
                print("  %-22s CHANGED -> obliged: %s" % (surface, ", ".join(obliged)))
                print("        %s" % why)
        print("")

    # --- case-level skip reconciliation (check:skip_inventory over this run's observed skips) ---
    #
    # The suite already refused to let "we could not run it" read as "we ran it and it was clean" — but only
    # at TOOL granularity, via the exit code and ENVIRONMENTAL_NON_APPLICABILITY. Below that line a validator
    # could exit 0 while skipping cases internally, and the count of cases a green suite actually exercised
    # could fall permanently with nothing objecting. This is that gap closed one level down.
    print("--- case-level skip reconciliation (registries/expected_skips.v3.yml) ---")
    try:
        _inv = skipinv.load_inventory()
    except Exception as e:  # noqa: BLE001
        _inv = None
        errors.append("the expected-skip inventory could not be read (%s); case-level skips cannot be "
                      "reconciled, so this run cannot claim its skip set is governed" % e)
    if _inv is not None:
        for e in skipinv.validate_inventory(_inv):
            errors.append("expected-skip inventory: %s" % e)
        for e in skipinv.reconcile(observed_skips, observed_case_ids, _inv):
            errors.append("skip reconciliation: %s" % e)
        _declared = {d["case_id"]: d for d in skipinv.entries(_inv)
                     if isinstance(d, dict) and d.get("case_id")}
        for cid in sorted(observed_skips):
            d = _declared.get(cid)
            if d is not None and not d.get("permits_clean_verdict", True):
                degraded.append((cid, skip_origin.get(cid, "?"), d))
        print("  %d case(s) skipped this run; %d entr(ies) declared; %d case(s) observed reporting a result"
              % (len(observed_skips), len(_declared), len(observed_case_ids)))
        if not observed_skips:
            print("  every governed case executed.")
        for cid in sorted(observed_skips):
            d = _declared.get(cid)
            print("    %-6s %-28s %s" % (cid, (d or {}).get("classification", "UNDECLARED"),
                                         "does NOT permit a clean verdict"
                                         if d is not None and not d.get("permits_clean_verdict", True)
                                         else "declared; permits a clean verdict"))
    print("")

    failed = [k for k, (st, _) in results.items() if st not in ("OK", "N/A")]
    na_keys = [k for k, (st, _) in results.items() if st == "N/A"]
    print("=== summary ===")
    if skipped_cases:
        total_skipped = sum(len(v) for _k, v in skipped_cases)
        print("  %d case(s) across %d tool(s) were SKIPPED and therefore NOT exercised by this run:"
              % (total_skipped, len(skipped_cases)))
        for key, lines in skipped_cases:
            print("    %-22s %d skipped" % (key, len(lines)))
        print("  A skip is honest and is not an error. It is surfaced here because a clean verdict must "
              "never be read as coverage the run did not have.")
    for cid, key, d in degraded:
        print("  REQUIRED EVIDENCE NOT EXERCISED: %s (%s) — %s" % (cid, key, str(d.get("title", "")).strip()))
        print("      %s" % " ".join(str(d.get("reason", "")).split())[:220])
        print("      restoration: %s" % " ".join(str(d.get("restoration_path", "")).split())[:220])
    print("  %d tool(s) accounted for; %d ran clean; %d not clean; %d not applicable here"
          % (len(results), len(results) - len(failed) - len(na_keys), len(failed), len(na_keys)))
    for key, d in not_applicable:
        # Stated in the summary too, so a clean verdict never quietly rests on a tool that did not run.
        print("  NOT APPLICABLE: %s — %s" % (key, d["reason"]))
    for e in errors:
        print("  ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(errors))
    # THREE outcomes, not two. FAIL means something was wrong. DEGRADED means nothing was wrong but a case
    # carrying REQUIRED evidence did not execute, so the claim that case exists to prove was not exercised by
    # this run — reporting that as OK would be precisely the over-claim this harness exists to refuse. It gets
    # its own exit code so nothing downstream can read it as clean, and so it stays distinguishable from FAIL.
    if errors:
        print("VERDICT: FAIL")
        return 1
    if degraded:
        print("VERDICT: DEGRADED — no tool failed, but %d case(s) carrying REQUIRED evidence did not execute "
              "(%s). This run is EVIDENCE that everything it exercised is coherent; it is NOT evidence for "
              "the claim(s) those cases prove." % (len(degraded), ", ".join(c for c, _k, _d in degraded)))
        return 2
    print("VERDICT: OK (the harness's own records are coherent — EVIDENCE, not certification)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
