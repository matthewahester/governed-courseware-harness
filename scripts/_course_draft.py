#!/usr/bin/env python3
"""_course_draft — Course Draft kernel v0.2: the bounded executor of the NORMAL course-production path.

WHAT THIS MODULE IS. The `draft-plan` / `draft-produce` / `draft-render` seams behind authoring_cli.py.
It implements the production-model correction Matt Hester decided in-session on 2026-08-05 (recorded at
decisions/authoring/course_draft_kernel_v02.yml): the normal Course Draft path returns to the successful
v2 division of labor —

    the MODEL authors complete, flexibly structured QMD lesson pages and their assets;
    STRUCTURED RECORDS govern the syllabus-derived plan, profiles, sources, targets, approval,
        manifest, receipts, and provenance;
    the HARNESS constrains, validates, observes, stages, and renders those pages — and must NOT
        reconstruct substantive teaching prose through one-flat-field-per-heading templates.

Staged pages are BYTE-PRESERVED: verified against the bundle manifest by hash and grammar, copied, and
re-hashed — never flattened, rebuilt, or reworded. The old flat compiler (_authoring_runtime._page_text)
remains only for explicitly synthetic regression fixtures, and a real-course plan selecting the
generated-draft control profile or the synthetic rich-course-notes-labs anatomy refuses before any
target or lifecycle-state mutation.

ONE MEANINGFUL AUTHORIZATION. The plan resolver produces a plain-language summary and the human answers
exactly one question: "Approve this Course draft plan and create the local draft and preview?" That
approval (contract:course_draft_approval — plan-bound by canonical digest, summary-bound by byte digest,
approver distinguished from recorder) covers charter confirmation, local draft generation, internal
checking and repair, and a disabled-execution local render. THE HARNESS NEVER DECIDES AN APPROVAL: this
module exposes no function that decides, forges, upgrades, or self-signs one — it loads, measures, and
refuses; the plan step may emit an approval TEMPLATE whose human-authority fields are deliberately
unfilled, and a template is refused as an approval until a human decision fills it.

RETRIES ARE TECHNICAL; APPROVALS ARE DECISIONS. Production stages the complete draft in an owned
same-volume staging directory, validates it there, and promotes it atomically; a failed attempt before
promotion leaves no draft tree and remains retryable under the unchanged approval; a successful matching
run is recognized idempotently rather than spending a second authorization. Under the SAME unchanged
approved plan and target the kernel also supports: bundle REVISION (revised prose, examples, visuals,
tables, and navigation details, staged completely and swapped atomically, with receipt lineage
preserved), EXACT RECOVERY of a lost draft tree (byte-identical reconstruction only), rerender, and
deterministic terminal settlement after a hard interruption. A MATERIAL change to the plan, source
posture, baseline, site profile, unit plan, or target refuses and requires a revised plan and fresh
approval. The per-approval attempt history is a hash-chained local evidence record under the HARNESS
repository's _state/course_draft/approval_exercises/ — an implementation detail no user is asked to
interpret, whose corruption is reported and left byte-identical, never repaired or obeyed.

PUBLIC/PRIVATE SEPARATION. Student-visible QMD and rendered pages carry no AW-2, grant or ledger
identifiers, hashes or _state paths, provenance labels, grantor/approver names, receipt terminology, or
internal candidate/governance explanations (check:course_draft_public_separation, run over source AND
rendered output). Complete provenance lives in the draft's own private _state sidecars and receipt.

Evidence, not certification. A completed run is evidence that one approved draft was staged, measured,
and locally rendered. It certifies no pedagogy, no correctness, no accessibility conformance, no source
rights, and no readiness; publication, deployment, LMS writes, release, correctness acceptance,
accessibility sign-off, and rights determinations remain separate and human-reserved.
"""
from __future__ import annotations

import contextlib
import datetime
import io
import os
import re
import shutil
import stat
import string
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _authoring_runtime as art  # noqa: E402  (shared seams: refusal idiom, digests, path safety, quarto)
import _check_accounting as acct  # noqa: E402
import authoring_draft_grant as _adg  # noqa: E402  (chain link, file digest, human-authorship gate)
import check_course_draft_approval_structure as appr_check  # noqa: E402
import check_course_draft_bundle as bundle_check  # noqa: E402
import check_course_draft_plan_structure as plan_check  # noqa: E402
import check_course_draft_public_separation as sep_check  # noqa: E402
import check_course_draft_runtime_records as rr_check  # noqa: E402  (the kernel validates its own output)
# The public instructional-lab family (decisions/authoring/course_draft_instructional_lab_v01_proposal.yml).
# Every hook below that reaches it is gated on a plan that DECLARES the family; a notes-only plan never enters it,
# and a plan that does is refused unless an admitting authority stands (the owner activation of 2026-09-26 does).
import _course_draft_labs as labs  # noqa: E402
# The ordinary path from a saved syllabus reading (CURR-SYLLABUS-TO-PLAN-V01-001): the offering record module is
# imported LAZILY, and only for a plan that carries `offering_binding` (_offering_binding_block below). Every other plan
# resolves, summarizes, approves, produces and rerenders exactly as before, without importing it.
import check_page_observed_anatomy as anat_check  # noqa: E402
import check_page_observed_visual_evidence as vis_check  # noqa: E402
import check_run_report_structure as report_check  # noqa: E402
import polish_workbench as wb  # noqa: E402  (the SINGLE canonical-digest primitive)
import _observed_expectations as oe  # noqa: E402

# Moved verbatim to scripts/_gch/course_draft/ (CURR-HARNESS-V1-CODE-CLEANUP-001). Every name is imported back here,
# so callers, validators and patches that reach it through this module find the same object as before.
from _gch.course_draft.common import file_digest, _refuse, IDENTITY_ALT_MIN, IDENTITY_ALT_MAX  # noqa: E402
from _gch.course_draft.plan_inputs import (  # noqa: E402
    DECISION_ROUTE, DECISION_SCHEMA, DEFAULT_SELECTOR, SELECTOR_SCHEMA, RANGE_BOUNDS, FLOOR_BOUND, _range_problems,
    _floor_problems, _shell_field_problem, _printed_plan_fields, _plan_field_problems, _load_record,
    _decision_reference, _load_decision,
    _current_epoch_reference, _SLOT_EXPECTATIONS, _LIVE_LIFECYCLES, _syllabus_problems, _RANGE_KEYS, _validated_range,
    _baseline_scope, HYBRID_BASELINE_PROFILE, HYBRID_DELIVERY_PATTERNS, _credits_problems, _source_qualifications,
    _offering_binding_block)
from _gch.course_draft.student_wording import (  # noqa: E402
    WORDING_PRESENTATIONS, WORDING_DATE_STYLES, _WORDING_KEYS, _MONTH_NAMES, _OFFERING_LANDING_SOURCES,
    _REFERENCE_LANDING_SOURCES, _TERM_BEARING_FACTS, _TERM_BEARING_SOURCES, _WEEKDAY_RX, _WEEKDAY_ABBREVIATION_RX,
    _CLOCK_RX, _MEETING_BEARING_FACTS, _MEETING_BEARING_SOURCES, _MEETING_LENGTH_RX, _MEETING_COUNT_RX,
    _template_slots, _wording_text_problems, _wording_problems, _meeting_word_problems, _student_wording,
    _plan_wording, _lifted_wording, _plan_date, _human_date, _human_date_range, _plan_dates, _count_phrase,
    _delivery_entry, _worded_facts, _with_constraints, _offering_summary, _reference_organization,
    _worded_source_status, _reference_needles, _needle_hits, _year_hits, _printed_wording, _reference_field_problems,
    _names_meeting_detail, _meeting_needles, _offering_field_problems, _wording_plan_problems,
    _offering_surface_problems, _offering_config_problems, _reference_surface_problems, _reference_config_problems,
    _plan_reference_guard)
from _gch.course_draft.approval_summary import (  # noqa: E402
    APPROVAL_SCHEMA, APPROVAL_QUESTION, FAMILY_LABELS, MODIFIER_LABELS, _DELIVERY_LABELS, _family_label, _source_line,
    _summary_source_phrases, _wording_setup_lines, CURRENT_SETUP_HEADING, _KERNEL_PARENTHETICAL_RX, _human_label,
    _OFFERING_OPEN_TOPICS, _offering_rows, _offering_open_lines, _offering_row_line, _offering_provenance_lines,
    _current_setup_lines, _approval_id_for, _approval_template_record, _write_scoped)
from _gch.course_draft.site import (  # noqa: E402
    IDENTITY_ROUTE, IDENTITY_SUFFIXES, MAX_IDENTITY_BYTES, _identity_url_problem, _identity_alt, _identity_asset,
    _presentation_urls, _active_sections, _footer_value, _resources_route, _render_glob, _config_urls,
    LANDING_METADATA_KEYS, LANDING_PAGE_LAYOUTS, MAX_LANDING_DESCRIPTION, _landing_metadata,
    _landing_metadata_problems, _landing_front_matter, _hero_width, _public_source_lines, _notes_index)
# One definition the kernels share (CURR-HARNESS-V1-CODE-CLEANUP-001, decision D4): the record stamp, imported
# under the name it had here.
from _gch.stamps import _now  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

KERNEL_VERSION = "0.2.0"
RUNBOOK_REF = "runbook:authoring:course_draft"
PLAN_SCHEMA = plan_check.SCHEMA
BUNDLE_SCHEMA = bundle_check.SCHEMA
RECEIPT_SCHEMA = "course_draft_production_receipt"
RENDER_EVIDENCE_SCHEMA = "course_draft_render_evidence"
# The provenance label of kernel v0.2 prose, recorded in PRIVATE sidecars and receipts only — never on a
# student-visible surface (that is check:course_draft_public_separation's whole job).
PROVENANCE_LABEL = "model_drafted_under_approved_plan"

# The governed home of the standing defaults and the base-case conditions.
#
# STANDING DEFAULTS ARE VERSIONED, NOT MUTATED. Each epoch is an immutable record under DECISION_ROUTE;
# DEFAULT_SELECTOR names the epoch a NEW plan resolves from; and a resolved plan binds the exact epoch it
# used by path and digest, so moving the default can never invalidate an existing approval. DECISION_RECORD
# remains the FIRST epoch and stays the resolution authority for every plan that recorded it.
DECISION_RECORD = os.path.join("decisions", "authoring", "course_draft_kernel_v02.yml")
# The checks the runbook declares; every one is recorded on the receipt and reconciled — a declared
# check with no discharge record fails closure (scripts/_check_accounting.py).
DECLARED_CHECKS = ("check:course_draft_plan_structure", "check:course_draft_approval_structure",
                   "check:course_draft_bundle", "check:course_draft_public_separation",
                   "check:course_draft_runtime_records",
                   "check:page_observed_anatomy", "check:page_observed_visual_evidence",
                   "check:run_report_structure")

FORBIDDEN_PROFILES = plan_check.FORBIDDEN_PROFILES
UNHOMED_FAMILY_TOKENS = frozenset({"lab", "labs", "workshop", "workshops"})
PRODUCIBLE_FAMILIES = ("weekly_notes",)

# --- the attempt history (implementation evidence, never a user-facing ceremony) ------------------------
EXERCISE_SCHEMA = "course_draft_approval_exercise"
LEDGER_VERSION = "0.4.0"
LEDGER_DIRNAME = os.path.join("_state", "course_draft", "approval_exercises")
_CHAIN_SEED = "course_draft_approval_exercise/0.4.0"
_chain_link = _adg._chain_link
LOCK_SUFFIX = ".lock"

E_ATTEMPT = "attempt_started"
E_PRODUCED = "produced"
E_FAILED = "attempt_failed"
E_RECOGNIZED = "recognized_prior_success"
E_RERENDERED = "rerendered"
EVENTS = (E_ATTEMPT, E_PRODUCED, E_FAILED, E_RECOGNIZED, E_RERENDERED)

# One approval covers one draft PLUS its technical lifecycle: the mode says which lifecycle act an
# attempt was. `initial` creates the draft; `revision` swaps in a complete revised bundle under the
# unchanged plan; `recovery` reconstructs a lost tree byte-identically; `rerender` rebuilds only the
# local preview. Ledger grammar 0.4.0: EVERY lifecycle act — rerenders included — is a governed
# attempt with a legal terminal (`produced` for the three producing modes, `rerendered` for the
# rerender mode, `attempt_failed` for any), so no mutation of the tree or its preview can ever be
# absent from history. The verifier admits at most ONE initial production per approval, and produced
# and rerendered events bind the resulting output: `rerendered` carries the promoted _site digest and
# the render-evidence file digest; `produced` carries its receipt hash (which embeds the _site
# digest) and the render-evidence file digest.
MODE_INITIAL = "initial"
MODE_REVISION = "revision"
MODE_RECOVERY = "recovery"
MODE_RERENDER = "rerender"
PRODUCED_MODES = (MODE_INITIAL, MODE_REVISION, MODE_RECOVERY)
MODES = (MODE_INITIAL, MODE_REVISION, MODE_RECOVERY, MODE_RERENDER)

# The safe approval-id vocabulary. The ledger file is named by the approval id, so the id itself must be
# filename-safe on every filesystem: enforced here AND by the approval checker, and an id outside the
# vocabulary REFUSES rather than being silently mapped onto a colliding sanitized name.
APPROVAL_ID_RX = re.compile(r"^cda-[a-z0-9][a-z0-9.-]{2,80}$")

STATE_DIRNAME = "_state/course_draft"
RECEIPT_REL = STATE_DIRNAME + "/production_receipt.yml"
RECEIPTS_DIRNAME = STATE_DIRNAME + "/receipts"          # superseded receipts, preserved as lineage
REPORT_REL = STATE_DIRNAME + "/run_report.md"
RENDER_EVIDENCE_REL = STATE_DIRNAME + "/local_render_evidence.yml"
STAGING_MARKER_REL = STATE_DIRNAME + "/staging_marker.yml"

# --- the rerender transaction: crash recovery that does not depend on except/finally running --------
# The preview swap is two renames. A process that dies between them leaves the draft with no _site,
# and nothing in a `finally` block runs to explain it. So the swap is bracketed by an OWNED, governed
# transaction marker written BEFORE the first rename and removed only after the last, and both the
# displaced preview and the staged output live at DETERMINISTIC owned paths the next invocation can
# find without being told. Recovery reads the marker, the staged output, the evidence, the ledger, and
# the digests, and resolves to exactly one of: restore the previous good preview, settle an
# already-promoted preview, or refuse STOP-AND-FLAG when the state is not uniquely explainable.
RENDER_TX_REL = STATE_DIRNAME + "/render_transaction.yml"
RENDER_TX_SCHEMA = "course_draft_render_transaction"
PREVIOUS_SITE_REL = STATE_DIRNAME + "/previous-site"
PREVIOUS_EVIDENCE_REL = STATE_DIRNAME + "/previous_render_evidence.yml"
RENDER_STAGE_REL = STATE_DIRNAME + "/render-stage"

# --- the bounds on a local Quarto call (CURR-HARNESS-V1-AUDIT-FIX-001) ------------------------------
# The preview render had no bound at all, so a Quarto that hung held the per-approval lock for ever. A
# render of one course site is minutes of work on an ordinary machine; thirty minutes leaves a slow
# machine and a large course ample room while still ending a hung render with a named refusal. The
# version probe answers at once, so its bound is the minute the PDF toolchain's probes allow
# (_pdf_programs.VERSION_PROBE_SECONDS). A call that overruns has its WHOLE process tree stopped
# (_run_quarto), and nothing is promoted.
QUARTO_RENDER_TIMEOUT_SECONDS = 1800
QUARTO_VERSION_TIMEOUT_SECONDS = 60
STAGING_MARKER_SCHEMA = "course_draft_staging_marker"
STAGING_SUFFIX = ".cd-staging"
PREVIOUS_SUFFIX = ".cd-previous"

# Moved verbatim to scripts/_gch/course_draft/approval_summary.py (re-exported at the top of this file).
# Moved verbatim to scripts/_gch/course_draft/plan_inputs.py (re-exported at the top of this file).


ANCHOR_MIN_CHARS = 18
ANCHOR_MIN_TOKENS = 3

KERNEL_LIMITATIONS = (
    "A Course Draft is a LOCAL DRAFT and its LOCAL PREVIEW, confined to one approved target root; there "
    "is no apply, promotion, publication, deployment, release, or LMS path, and no candidate is ever "
    "reported release-ready.",
    "Substantive pedagogical prose is model-authored under the approved plan "
    "(model_drafted_under_approved_plan, recorded in private sidecars only); mathematical/statistical "
    "correctness, pedagogical adequacy, rendered accessibility conformance, source rights, and release "
    "remain human-reserved.",
    "Approval attribution is a policy gate, not cryptographic identity authentication; the attempt "
    "history is a local single-operator evidence record, not tamper-proof storage.",
    "Production-scope verification measures the approved plan's ranges; it is a completeness rule "
    "against the approved plan, never a correctness, quality, or release claim, and the observed "
    "measurement doctrine (density/extent/visual sufficiency advisory, never gating) is unchanged.",
)


# Moved verbatim to scripts/_gch/course_draft/plan_inputs.py (re-exported at the top of this file).


# =====================================================================================================
# SHELL-FIELD HYGIENE — every plan string a composed public page interpolates is measured first
# =====================================================================================================
# Moved verbatim to scripts/_gch/course_draft/plan_inputs.py (re-exported at the top of this file).


# =====================================================================================================
# loading — records are FILES; loading one decides nothing
# =====================================================================================================
# Moved verbatim to scripts/_gch/course_draft/plan_inputs.py (re-exported at the top of this file).


def load_plan(path):
    return _load_record(path, PLAN_SCHEMA, "Course Draft plan")


def load_approval(path):
    return _load_record(path, APPROVAL_SCHEMA, "Course Draft approval")


def load_bundle(path):
    return _load_record(path, BUNDLE_SCHEMA, "Course Draft bundle")


def plan_digest(plan):
    """The canonical identity of ONE resolved plan — what the approval binds."""
    fields = {k: v for k, v in (plan or {}).items() if not str(k).startswith("_")}
    return wb.canonical_digest(fields)


# =====================================================================================================
# standing defaults — read from the governed decision record, never hardcoded
# =====================================================================================================
# Moved verbatim to scripts/_gch/course_draft/plan_inputs.py (re-exported at the top of this file).


def _standing_defaults(root=None, decision_rel=None, decision_sha=None):
    """The standing defaults, and the exact immutable record they came from.

    With `decision_rel`, the recorded epoch is re-read and its digest verified — this is the path every
    re-measurement takes, so an approved plan resolves against the epoch it actually used. Without one,
    the current selector names the epoch a NEW plan resolves from.
    """
    base = root or ROOT
    if decision_rel:
        record, normalized, digest = _load_decision(decision_rel, base,
                                                    "the plan's recorded standing-default decision",
                                                    expected_sha=decision_sha)
    else:
        rel, sha = _current_epoch_reference(base)
        record, normalized, digest = _load_decision(rel, base,
                                                    "the current-default epoch the selector names",
                                                    expected_sha=sha)
    defaults = (record or {}).get("standing_defaults") or {}
    for slot in ("site_presentation", "instructional_baseline"):
        pin = defaults.get(slot) or {}
        if not str(pin.get("profile") or "").strip() or not str(pin.get("version") or "").strip():
            _refuse("the owner-decision record %s pins no standing %s (exact id AND version required)"
                    % (normalized, slot))
    conditions = defaults.get("base_case_conditions") or {}
    return defaults, conditions, normalized, digest


def _profile_index(root=None):
    base = root or ROOT
    index = {}
    for sub in ("control_profiles", "template_profiles"):
        folder = os.path.join(base, sub)
        for dirpath, _dirnames, filenames in os.walk(folder):
            for name in sorted(filenames):
                if not name.endswith(".yml"):
                    continue
                path = os.path.join(dirpath, name)
                try:
                    with io.open(path, encoding="utf-8") as fh:
                        record = yaml.safe_load(fh) or {}
                except yaml.YAMLError:
                    continue
                if isinstance(record, dict) and record.get("id"):
                    index[str(record["id"])] = (path, record)
    return index


# Moved verbatim to scripts/_gch/course_draft/plan_inputs.py (re-exported at the top of this file).


def _resolve_pin(index, profile, version, slot):
    """Resolve one profile pin with full typing, lifecycle, and required-field checks.

    Returns (path, record, record_sha256). The digest is bound into the resolved plan, so any later
    edit of the selected record is MATERIAL DRIFT against the approval — measured, never assumed.
    """
    known = index.get(str(profile))
    if known is None:
        _refuse("%s pins %r, which no profile record under control_profiles/ or template_profiles/ "
                "carries — a pin that resolves to nothing selects nothing" % (slot, profile))
    path, record = known
    if str(record.get("version") or "") != str(version):
        _refuse("%s pins %s at version %s; the registry-known profile is at version %r — a stale-version "
                "pin binds nothing" % (slot, profile, version, record.get("version")))
    if str(profile) in FORBIDDEN_PROFILES:
        _refuse("%s pins %s, a synthetic/parity-fixture composition; a real-course Course Draft under "
                "it refuses before any target or lifecycle-state mutation" % (slot, profile))
    expect = _SLOT_EXPECTATIONS.get(slot) or {}
    if expect.get("kind") and str(record.get("kind") or "") != expect["kind"]:
        _refuse("%s pins %s, whose record kind is %r, not %r — the slot takes exactly one record kind"
                % (slot, profile, record.get("kind"), expect["kind"]))
    if expect.get("template_kind") and str(record.get("template_kind") or "") != expect["template_kind"]:
        _refuse("%s pins %s, whose template_kind is %r, not %r"
                % (slot, profile, record.get("template_kind"), expect["template_kind"]))
    if expect.get("surface") and str(record.get("surface") or "") != expect["surface"]:
        _refuse("%s pins %s, whose surface is %r, not %r"
                % (slot, profile, record.get("surface"), expect["surface"]))
    if expect.get("owner") and str(record.get("owner") or "") != expect["owner"]:
        _refuse("%s pins %s, whose owner is %r, not %r — a profile another lane owns is not this "
                "kernel's to consume" % (slot, profile, record.get("owner"), expect["owner"]))
    if str(record.get("lifecycle") or "") not in _LIVE_LIFECYCLES:
        _refuse("%s pins %s, whose lifecycle is %r — only an active or supported profile resolves"
                % (slot, profile, record.get("lifecycle")))
    for field in expect.get("required_fields") or ():
        value = record.get(field)
        if value is None or (isinstance(value, str) and not value.strip()) \
                or (isinstance(value, dict) and not value):
            _refuse("%s pins %s, whose record declares no %s — a record missing the fields this "
                    "kernel consumes cannot serve the slot" % (slot, profile, field))
    return path, record, file_digest(path)


# =====================================================================================================
# PLAN RESOLUTION — the syllabus determines the course; adjustments are visible or they are refusals
# =====================================================================================================
# Moved verbatim to scripts/_gch/course_draft/plan_inputs.py (re-exported at the top of this file).


def _family_problems(plan):
    problems = []
    families = [str((f or {}).get("family_id") or "") for f in (plan.get("artifact_families") or [])
                if isinstance(f, dict)]
    # The ONE exact candidate id is admitted or refused by its own authority gate at resolution
    # (_course_draft_labs.resolve_block). Every other lab/workshop-shaped id still stops below, exactly as
    # before: nothing resolves to the candidate family by similarity.
    lab_family = labs.FAMILY_ID in families
    for fid in families:
        if fid == labs.FAMILY_ID:
            continue
        if UNHOMED_FAMILY_TOKENS & set(re.split(r"[^a-z0-9]+", fid.casefold())):
            problems.append(
                "needs_owner_decision_unhomed_artifact_family: the plan names family %r, the lab/workshop "
                "page family, which is unhomed by owner decision. The blocking question is "
                "lab_workshop_page_family_is_unhomed; this run stops and raises it rather than routing "
                "the family to a closest-fit presentation." % fid)
        elif fid not in PRODUCIBLE_FAMILIES:
            problems.append("the plan names family %r, which this bounded kernel has no production path "
                            "for — an unproducible family is a refusal, never an inference" % fid)
    if "weekly_notes" not in families and not lab_family:
        problems.append("the plan names no weekly_notes family, and weekly notes are the one family this "
                        "kernel can produce in v0.2")
    return problems


# Moved verbatim to scripts/_gch/course_draft/plan_inputs.py (re-exported at the top of this file).


def resolve_plan(plan, input_root, root=None, when=None):
    """Complete one syllabus-derived plan: standing defaults, modifiers, exceptions, resolved scope.

    Read-only with respect to every governed surface: resolving a plan writes nothing under _state and
    creates no approval or production state. Returns the RESOLVED plan mapping (a new dict). Every
    selected profile is resolved TYPED (record kind, owner/template kind, live lifecycle, required
    fields) and bound by record digest, so a later edit of a selected record is measurable drift.
    """
    del when  # resolution is deterministic; nothing here is stamped
    base = root or ROOT
    if not isinstance(plan, dict):
        _refuse("the plan is not a mapping")
    resolved = {k: v for k, v in plan.items() if not str(k).startswith("_")}

    problems = _syllabus_problems(resolved, input_root)
    problems += _family_problems(resolved)
    problems += _credits_problems(resolved)
    problems += _plan_field_problems(resolved)
    problems += labs.plan_field_problems(resolved)
    if problems:
        _refuse("the plan does not resolve:\n  - " + "\n  - ".join(problems))
    # THE SAVED SYLLABUS READING, only for a plan that binds one: the record, its chosen starting configuration, the
    # route's authority and the syllabus are re-measured and the record-backed fields re-derived before slot defaulting,
    # so any drift or disagreement refuses here: at draft-plan, which writes nothing before resolving; and at production
    # and revision through _verify_world, whose first call, before the lock, refuses drift already present before any
    # write, and whose call under the lock refuses a change landing in between, after only the lock's own writes.
    offering_block = _offering_binding_block(resolved, input_root, base) if "offering_binding" in resolved else None

    # THE EPOCH THIS PLAN RESOLVES FROM. An already-resolved plan carries its epoch reference and
    # digest, and re-resolution re-reads exactly that record — so an approved plan keeps resolving
    # against the decision it was approved under, whatever the current default has since become. A plan
    # being resolved for the first time takes the epoch the selector names.
    prior_resolution = resolved.get("resolution") if isinstance(resolved.get("resolution"), dict) else {}
    recorded_source = str((prior_resolution or {}).get("standing_defaults_source") or "").strip()
    recorded_sha = str((prior_resolution or {}).get("decision_record_sha256") or "").strip()
    if recorded_source and not recorded_sha:
        _refuse("the plan records a standing-default decision source with no digest — a recorded epoch "
                "is bound by both, or it binds nothing")
    defaults, conditions, decision_ref, decision_sha = _standing_defaults(
        base, decision_rel=recorded_source or None, decision_sha=recorded_sha or None)
    if recorded_source:
        # Echo the recorded reference back VERBATIM. Plans resolved on Windows recorded the separator
        # os.path.join produced, and re-resolution must reproduce the approved bytes exactly — a
        # cosmetic re-spelling here would be indistinguishable from material drift.
        decision_ref = recorded_source
    facts = resolved.get("syllabus_facts") or {}
    base_case = (facts.get("credit_hours") == conditions.get("credit_hours")
                 and str(facts.get("delivery_pattern") or "") in
                 (str(conditions.get("delivery_pattern") or ""),) + HYBRID_DELIVERY_PATTERNS)
    # The standing defaults resolve for the ordinary base case; a three-credit hybrid/studio syllabus
    # keeps the standing selections but MUST carry the recognized baseline modifier below — the
    # adjustment is visible, never silent. Anything else records an explicit selection or refuses.
    ordinary = (facts.get("credit_hours") == conditions.get("credit_hours")
                and str(facts.get("delivery_pattern") or "") == str(conditions.get("delivery_pattern") or ""))

    for slot in ("site_presentation", "instructional_baseline"):
        block = resolved.get(slot)
        if not isinstance(block, dict) or not str((block or {}).get("profile") or "").strip():
            if not (base_case or ordinary):
                _refuse("the plan's syllabus facts do not support the ordinary base case and the plan "
                        "records no explicit %s selection — the standing defaults extend exactly as far "
                        "as the recorded base case and no further" % slot)
            pin = defaults[slot]
            resolved[slot] = {"profile": pin["profile"], "version": str(pin["version"]),
                              "resolution": "standing_default"}
        else:
            block = dict(block)
            block.setdefault("resolution", "plan_override")
            resolved[slot] = block

    hybrid = str(facts.get("delivery_pattern") or "") in HYBRID_DELIVERY_PATTERNS
    baseline = dict(resolved["instructional_baseline"])
    modifiers = list(baseline.get("modifiers") or [])
    hybrid_variant = str(baseline.get("profile") or "") == HYBRID_BASELINE_PROFILE
    if hybrid_variant and not hybrid:
        _refuse("the plan selects the two-credit hybrid baseline variant and its syllabus facts "
                "describe %r delivery — the variant serves two-hour hybrid / studio-supported courses "
                "only" % facts.get("delivery_pattern"))
    if hybrid and not hybrid_variant \
            and not any(str((m or {}).get("modifier_id")) == "hybrid_studio_supported"
                        for m in modifiers):
        _refuse("the syllabus facts describe two-hour hybrid / studio-supported delivery, and the plan "
                "records no hybrid_studio_supported baseline modifier — the adjusted ranges must be "
                "visible in the pre-approval plan with their reason, never resolved silently. (A "
                "genuine two-credit hybrid course may instead explicitly select the "
                "%s baseline variant, whose recorded ranges already carry the hybrid scale.)"
                % HYBRID_BASELINE_PROFILE)
    if hybrid_variant and any(str((m or {}).get("modifier_id")) == "hybrid_studio_supported"
                              for m in modifiers):
        _refuse("the plan selects the two-credit hybrid baseline variant AND declares the "
                "hybrid_studio_supported modifier — the variant's own recorded ranges already carry the "
                "hybrid scale, so the modifier here restates nothing and is refused as a recording error")
    baseline["modifiers"] = modifiers
    resolved["instructional_baseline"] = baseline

    for slot in ("site_presentation", "instructional_baseline"):
        profile = str(resolved[slot].get("profile") or "")
        if profile in FORBIDDEN_PROFILES:
            _refuse("the plan selects %s for %s. The generated-draft and synthetic-fixture compositions "
                    "exist for the old flat compiler's regression fixtures; a real-course Course Draft "
                    "under either refuses before any target or lifecycle-state mutation." % (profile, slot))

    index = _profile_index(base)
    site_path, site_record, site_sha = _resolve_pin(index, resolved["site_presentation"]["profile"],
                                                    resolved["site_presentation"]["version"],
                                                    "site_presentation")
    # The site gate for the lab family: a presentation that requires a family serves only plans
    # declaring it, and a lab plan needs a presentation that navigates to its labs. Silent for every record
    # and plan that names neither.
    site_gate = labs.site_problems(resolved, site_record)
    if site_gate:
        _refuse("the plan does not resolve:\n  - " + "\n  - ".join(site_gate))
    _base_path, baseline_record, baseline_sha = _resolve_pin(index, baseline["profile"],
                                                             baseline["version"],
                                                             "instructional_baseline")
    # The HUMAN-FACING appearance facts are lifted into the plan here so the pre-approval intake can
    # describe the resolved appearance in ordinary language without looking a profile up — and so that
    # changing any of them changes the plan digest and takes a fresh approval.
    site_block = (site_record.get("site_presentation") or {})
    style = site_block.get("style_reference") or {}
    site_resolved = dict(
        resolved["site_presentation"],
        display_title=str(site_record.get("title") or "site presentation"),
        record_path=os.path.relpath(site_path, base).replace("\\", "/"),
        record_sha256=site_sha)
    # A presentation that DESCRIBES ITSELF in human terms gets those terms lifted into the plan, so the
    # pre-approval intake can state the resolved appearance without looking a profile up. The lift is
    # gated on the profile actually declaring a style_reference: a presentation that describes itself in
    # no human terms keeps the plan shape it always had, so plans written against it resolve unchanged.
    if style:
        families_present = [str((f or {}).get("family_id") or "")
                            for f in (resolved.get("artifact_families") or []) if isinstance(f, dict)]
        included, omitted = [], []
        for where in ("navbar", "sidebar"):
            for entry in ((site_block.get(where) or {}).get("sections") or []):
                label = str(entry.get("label") or "")
                conditional = entry.get("conditional_on_family")
                if conditional and str(conditional) not in families_present:
                    if not any(o["label"] == label for o in omitted):
                        # a family id with a plain-language label is shown by that label; `labs`, the only
                        # conditional family any earlier profile names, has none and reads as before
                        omitted.append({"label": label,
                                        "reason": "this course has no %s component"
                                                  % FAMILY_LABELS.get(str(conditional), str(conditional))})
                elif label and label not in included:
                    included.append(label)
        site_resolved.update(
            style_label=" ".join(str(style.get("label") or "").split()),
            palette_summary=" ".join(str(style.get("palette_summary") or "").split()),
            typography_summary=" ".join(str(style.get("typography_summary") or "").split()),
            appearance_description=" ".join(str(style.get("description") or "").split()),
            sections_included=included,
            sections_omitted=omitted)
        # A presentation that says the intake may DESCRIBE ITS NAVIGATION gets the two menus lifted
        # separately, so the human reads "top bar" and "left sidebar" rather than one merged list.
        # Gated on the profile declaring it: a profile that does not keeps the resolved shape, and so
        # the plan digest, it already had.
        if (site_block.get("intake") or {}).get("describe_navigation"):
            def _menu(where):
                return [str(e.get("label") or "")
                        for e in ((site_block.get(where) or {}).get("sections") or [])
                        if str(e.get("label") or "")
                        and not (e.get("conditional_on_family")
                                 and str(e.get("conditional_on_family")) not in families_present)]
            overview = next((str(e.get("overview_label"))
                             for e in ((site_block.get("sidebar") or {}).get("sections") or [])
                             if e.get("overview_label")), "")
            site_resolved.update(navbar_sections=_menu("navbar"),
                                 sidebar_sections=_menu("sidebar"),
                                 sidebar_overview_label=overview)
    # STUDENT WORDING, only for a presentation that declares it (the 0.7.0 / 0.2.0 successors): the plan must be
    # wordable honestly under it (a delivery mode it words, real dates, and for a course reference no term, date,
    # meeting pattern or year in the fields its pages print), and the plan carries which presentation it selected so
    # the one approval summary can say so. Every other presentation keeps the resolved shape, and so the plan digest,
    # it always had.
    wording = _student_wording(site_block, "the site presentation %s" % site_record.get("id"))
    if wording:
        wording_problems = _wording_plan_problems(resolved, wording)
        if wording_problems:
            _refuse("the plan does not resolve under the selected presentation's student wording:\n  - "
                    + "\n  - ".join(wording_problems))
        site_resolved["student_wording"] = _lifted_wording(wording)
    elif "student_wording" in site_resolved:
        _refuse("the plan carries student wording under site_presentation, and the selected presentation %s declares "
                "none: the wording is the presentation's, never a plan field" % site_record.get("id"))
    resolved["site_presentation"] = site_resolved

    # COURSE IDENTITY — optional, NEVER a standing default. A plan that selects none renders the family
    # shell with a text hero, no navigation mark, and a footer attributing no holder; a plan that
    # selects one binds it by record digest, so adding, changing, or removing an identity changes the
    # plan digest and takes a fresh human approval.
    identity_block = resolved.get("presentation_identity")
    if identity_block not in (None, "", {}):
        if not isinstance(identity_block, dict) or not str(identity_block.get("profile") or "").strip():
            _refuse("the plan declares a presentation_identity that names no profile — an identity is "
                    "selected explicitly or not at all, never half-selected")
        identity_block = dict(identity_block)
        identity_block.setdefault("version", "")
        identity_block.setdefault("resolution", "plan_override")
        if str(identity_block.get("profile") or "") in FORBIDDEN_PROFILES:
            _refuse("the plan selects %s as its course identity, which is a synthetic/parity-fixture "
                    "composition" % identity_block.get("profile"))
        ident_path, ident_record, ident_sha = _resolve_pin(index, identity_block["profile"],
                                                           identity_block["version"],
                                                           "presentation_identity")
        ident = _identity(ident_record, base)  # a bad identity refuses at plan resolution
        resolved["presentation_identity"] = dict(
            identity_block,
            display_title=str(ident_record.get("title") or "course identity"),
            style_label=" ".join(str((ident["style_reference"] or {}).get("label") or "").split()),
            style_reference_url=str((ident["style_reference"] or {}).get("url") or "").strip(),
            attribution=ident["copyright_holder"],
            logo_alt=(ident["logo"] or {}).get("alt"),
            hero_alt=ident["hero_alt"],
            record_path=os.path.relpath(ident_path, base).replace("\\", "/"),
            record_sha256=ident_sha)
    elif "presentation_identity" in resolved:
        resolved.pop("presentation_identity")

    public_site = resolved.get("public_site")
    if public_site not in (None, "", {}):
        if not isinstance(public_site, dict):
            _refuse("the plan's public_site is not a mapping")
        problem = _identity_url_problem((public_site or {}).get("url"), "public_site.url")
        if problem:
            _refuse("the plan does not resolve:\n  - %s" % problem)
        if not str((public_site or {}).get("url") or "").strip():
            _refuse("the plan records a public_site with no url — open-graph metadata is emitted only "
                    "where a real public address is recorded, never fabricated")
        note = " ".join(str((public_site or {}).get("description") or "").split())
        problem = _shell_field_problem(note, "public_site.description")
        if problem:
            _refuse("the plan does not resolve:\n  - %s" % problem)
    resolved["instructional_baseline"] = dict(
        baseline,
        display_title=str(baseline_record.get("title") or "instructional baseline"),
        record_path=os.path.relpath(_base_path, base).replace("\\", "/"),
        record_sha256=baseline_sha)

    scope, applied = _baseline_scope(baseline_record, modifiers)
    exceptions = {}
    recognized = ((baseline_record.get("settings") or {}).get("unit_exceptions") or {})
    kinds = list(recognized.get("recognized_kinds") or [])
    for unit in resolved.get("units") or []:
        exception = (unit or {}).get("exception")
        if not exception:
            continue
        kind = str((exception or {}).get("kind") or "")
        if kind not in kinds:
            _refuse("unit %s records exception kind %r, which the selected baseline does not recognize"
                    % (unit.get("unit_id"), kind))
        if not str((exception or {}).get("reason") or "").strip():
            _refuse("unit %s records an exception with no reason — a unit may differ only when the plan "
                    "records why" % unit.get("unit_id"))
        adjusted = dict(scope)
        for key in ("prose_words", "meaning_bearing_visuals"):
            value = (exception.get("adjusted") or {}).get(key)
            if value:
                range_problems = _range_problems(list(value), "unit %s exception %s"
                                                 % (unit.get("unit_id"), key), RANGE_BOUNDS[key])
                if range_problems:
                    _refuse("the plan does not resolve:\n  - " + "\n  - ".join(range_problems))
                adjusted[key] = list(value)
        floor_value = (exception.get("adjusted") or {}).get("worked_examples_floor")
        if floor_value is not None:
            floor_problems = _floor_problems(floor_value, "unit %s exception worked_examples_floor"
                                             % unit.get("unit_id"))
            if floor_problems:
                _refuse("the plan does not resolve:\n  - " + "\n  - ".join(floor_problems))
            adjusted["worked_examples_floor"] = int(floor_value)
        if (exception.get("adjusted") or {}).get("transfer_example_expected") is not None:
            adjusted["transfer_example_expected"] = bool(exception["adjusted"]["transfer_example_expected"])
        exceptions[str(unit.get("unit_id"))] = adjusted

    computed = {"default": scope, "per_unit_exceptions": exceptions}
    declared = resolved.get("production_scope")
    if isinstance(declared, dict) and declared:
        if wb.canonical_digest(declared) != wb.canonical_digest(computed):
            _refuse("SILENT WEAKENING REFUSED: the plan's production_scope does not equal the scope the "
                    "selected baseline and its recorded modifiers/exceptions resolve to. A material "
                    "reduction is recorded ONLY through a recognized modifier or a per-unit exception "
                    "with its reason — the ranges the human approves are the ranges the baseline "
                    "resolves, visibly.")
    resolved["production_scope"] = computed
    # THE LAB BLOCK, only for a plan declaring the family (or carrying a stray block, which the
    # structure check refuses). The admitting authority, the proposal, and the lab baseline are bound by path
    # and digest, so a changed or withdrawn one is drift at every later seam.
    if labs.plan_has_labs(resolved) or labs.FAMILY_ID in resolved:
        resolved[labs.FAMILY_ID] = labs.resolve_block(resolved, input_root, base, index)
    resolved["resolution"] = {
        "standing_defaults_source": decision_ref,
        "decision_record_sha256": decision_sha,
        "base_case": bool(ordinary),
        "modifiers_applied": applied,
        "source_qualifications": _source_qualifications(resolved),
        "note": "site presentation and instructional baseline resolve from the recorded standing "
                "defaults for the ordinary base case; both remain overridable through this plan, and "
                "every adjustment above is visible with its reason.",
    }

    unit_count = ((resolved.get("syllabus_facts") or {}).get("calendar") or {}).get("unit_count")
    if unit_count is not None and int(unit_count) != len(resolved.get("units") or []):
        _refuse("the plan enumerates %d units and its calendar records unit_count %s — the syllabus "
                "determines the unit inventory, and the two must agree"
                % (len(resolved.get("units") or []), unit_count))
    if offering_block is not None:
        resolved["offering_binding"] = offering_block

    shape = plan_check.validate_plan(resolved)
    if shape:
        _refuse("the resolved plan does not validate:\n  - " + "\n  - ".join(shape))
    return resolved


# =====================================================================================================
# THE APPROVAL SUMMARY — plain language, one question, no machine vocabulary
# =====================================================================================================
# Moved verbatim to scripts/_gch/course_draft/approval_summary.py (re-exported at the top of this file).


def approval_summary_text(resolved, each_open_row=False):
    course = resolved.get("course") or {}
    facts = resolved.get("syllabus_facts") or {}
    calendar = facts.get("calendar") or {}
    syllabus = resolved.get("syllabus") or {}
    scope = (resolved.get("production_scope") or {}).get("default") or {}
    exceptions = (resolved.get("production_scope") or {}).get("per_unit_exceptions") or {}
    baseline_block = resolved.get("instructional_baseline") or {}
    site_block = resolved.get("site_presentation") or {}
    modifiers = baseline_block.get("modifiers") or []
    family_entries = [f for f in resolved.get("artifact_families") or [] if isinstance(f, dict)]
    family_ids = [str(f.get("family_id")) for f in family_entries]
    family_labels = [_family_label(f) for f in family_entries]
    resolution = resolved.get("resolution") or {}
    delivery = _DELIVERY_LABELS.get(str(facts.get("delivery_pattern") or ""),
                                    str(facts.get("delivery_pattern") or "unstated delivery"))
    has_labs = labs.plan_has_labs(resolved)
    notes_depth_used = not has_labs or bool(labs.notes_units(resolved))
    if has_labs:
        delivery = labs.delivery_label(resolved, delivery)
    lines = [
        "# Course draft plan — %s" % course.get("title"),
        "",
    ]
    lines += _current_setup_lines(resolved, each_open_row=each_open_row)
    lines += [
        "## Course shape",
        "",
        "- %s (%s), %s credits, %s." % (course.get("title"), course.get("course_id"),
                                        course.get("credits"), facts.get("meeting_pattern")),
        "- Delivery: %s (%s), meeting as %s." % (delivery, course.get("delivery_mode"),
                                                 course.get("contact_pattern")),
        "- Term: %s, %s through %s, %d units." % (facts.get("term"), calendar.get("start_date"),
                                                  calendar.get("end_date"),
                                                  len(resolved.get("units") or [])),
        "- Purpose: %s" % " ".join(str(resolved.get("course_intent") or "").split()),
        "- Audience: %s" % " ".join(str(resolved.get("audience") or "").split()),
        "- Built from the syllabus file %s%s." % (
            syllabus.get("path"),
            " (a syllabus-like working document rather than a sealed official syllabus)"
            if str(syllabus.get("status") or "") == "syllabus_like" else ""),
        "",
        "## What students will be able to do",
        "",
    ]
    lines += ["- %s" % " ".join(str((o or {}).get("outcome") or "").split())
              for o in resolved.get("outcomes") or []] or ["- No outcomes are recorded on the plan."]
    lines += [
        "",
        "## Important constraints",
        "",
        "- %s" % " ".join(str(resolved.get("constraints") or "").split()),
        "",
        "## Unit plan",
        "",
    ]
    for unit in resolved.get("units") or []:
        note = ""
        exception = (unit or {}).get("exception")
        if exception:
            note = " — %s unit: %s" % (exception.get("kind"), exception.get("reason"))
        if has_labs:
            note += labs.unit_suffix(resolved, unit)
        lines.append("- %s: %s (%s)%s" % (unit.get("unit_id"), unit.get("title"),
                                          ", ".join(str(t) for t in unit.get("topics") or []), note))
    if has_labs:
        lines += [""] + labs.labs_section_lines(resolved)[:-1]
    resolution_words = {"standing_default": "the standing selection for the ordinary case, applied "
                                            "automatically and shown here",
                        "plan_override": "an explicit selection recorded on this plan"}
    site_label = (site_block.get("style_label")
                  or _human_label(site_block.get("display_title"), "the standard course-site appearance"))
    notes_target = ("- Each ordinary unit: about %s-%s words of teaching prose, %s-%s meaningful visuals, at "
                    "least %s complete worked example(s) (normally %s including a transfer example)."
                    % (scope.get("prose_words", ["?", "?"])[0], scope.get("prose_words", ["?", "?"])[1],
                       scope.get("meaning_bearing_visuals", ["?", "?"])[0],
                       scope.get("meaning_bearing_visuals", ["?", "?"])[1],
                       scope.get("worked_examples_floor"), scope.get("worked_examples_target")))
    lines += [
        "",
        "## How this plan was put together",
        "",
        "- Site appearance: %s — %s."
        % (site_block.get("style_label") or _human_label(site_block.get("display_title"),
                                                         "the standard course-site appearance"),
           resolution_words.get(str(site_block.get("resolution")), site_block.get("resolution"))),
        "- Teaching depth: %s — %s."
        % (_human_label(baseline_block.get("display_title"), "the standard teaching depth"),
           resolution_words.get(str(baseline_block.get("resolution")),
                                baseline_block.get("resolution")))
        if notes_depth_used else labs.NO_NOTES_DEPTH,
    ]
    if has_labs:
        lines += labs.construction_lines(resolved)
    if "offering_binding" in resolved:
        lines += _offering_provenance_lines(resolved)
    lines += [
        "",
        "## Site presentation",
        "",
        labs.site_sentence(resolved, site_label) if has_labs else
        "- %s — a public course site: landing page with course overview, syllabus summary, "
        "schedule, unit notes, and resources, with the site's own typography and styling." % site_label,
        "- Sections appear only for what this course actually has (%s)%s."
        % (", ".join(family_labels) or "none",
           "; there is no Labs section because this course has no lab family"
           if "labs" not in family_ids and labs.FAMILY_ID not in family_ids else ""),
    ]
    presentation = _plan_wording(resolved).get("presentation")
    if presentation == "offering":
        lines.append("- Presented as the current offering: the term, its dates, and the delivery mode appear on the "
                     "site in words; no meeting days, times, or number or length of meetings appear anywhere on it.")
    elif presentation == "reference":
        lines.append("- Presented as a course reference rather than a current offering: no term, dates, meeting "
                     "times, delivery mode, or calendar year appear on the site, and it says so plainly.")
    lines += [
        "",
        "## Production targets",
        "",
        "- Teaching depth: %s."
        % _human_label(baseline_block.get("display_title"), "the standard teaching depth")
        if notes_depth_used else labs.NO_NOTES_DEPTH,
    ]
    lines += labs.target_lines(resolved, notes_target) if has_labs else [notes_target]
    lines += [
        "- These are extent and completeness targets for the draft, not judgments of teaching quality "
        "or correctness; reviewing the actual teaching stays with you.",
        "",
        "## Adjustments",
        "",
    ]
    lab_adjustments = labs.adjustment_lines(resolved) if has_labs else []
    if not modifiers and not exceptions and not lab_adjustments:
        lines.append(labs.NO_ADJUSTMENTS if has_labs
                     else "- None: the ordinary baseline applies to every unit unchanged.")
    lines += lab_adjustments
    for modifier in modifiers:
        mid = str(modifier.get("modifier_id") or "")
        lines.append("- Adjustment for %s: %s"
                     % (MODIFIER_LABELS.get(mid, mid), modifier.get("reason")))
    if modifiers:
        lines.append("- With the adjustment(s) above, each ordinary unit plans for about %s-%s words "
                     "and %s-%s meaningful visuals."
                     % (scope.get("prose_words", ["?", "?"])[0],
                        scope.get("prose_words", ["?", "?"])[1],
                        scope.get("meaning_bearing_visuals", ["?", "?"])[0],
                        scope.get("meaning_bearing_visuals", ["?", "?"])[1]))
        visuals = scope.get("meaning_bearing_visuals") or []
        if "offering_binding" in resolved and len(visuals) == 2 and visuals[0] == visuals[1]:
            lines.append("- Together these adjustments leave exactly %s meaningful visuals per ordinary unit, no "
                         "fewer and no more." % visuals[0])
    for uid, adjusted in sorted(exceptions.items()):
        extras = []
        if adjusted.get("worked_examples_floor") != scope.get("worked_examples_floor"):
            extras.append("at least %s worked example(s)" % adjusted.get("worked_examples_floor"))
        if adjusted.get("transfer_example_expected") != scope.get("transfer_example_expected"):
            extras.append("a transfer example is %s" % ("expected" if
                                                        adjusted.get("transfer_example_expected")
                                                        else "not expected"))
        lines.append("- Unit %s runs on adjusted targets (about %s-%s words, %s-%s visuals%s)."
                     % (uid, adjusted.get("prose_words", ["?", "?"])[0],
                        adjusted.get("prose_words", ["?", "?"])[1],
                        adjusted.get("meaning_bearing_visuals", ["?", "?"])[0],
                        adjusted.get("meaning_bearing_visuals", ["?", "?"])[1],
                        (", " + ", ".join(extras)) if extras else ""))
    posture = resolved.get("source_posture") or {}
    lines += [
        "",
        "## Sources and student access",
        "",
        "- The course site is the student's primary source of truth, at zero student cost.",
    ]
    sources = posture.get("open_sources") or []
    if sources and _plan_wording(resolved):
        # access and licence stated separately (student-wording presentations only)
        for source in sources:
            author = str(source.get("author_or_org") or "").strip()
            role = str(source.get("role") or "").strip().replace("_", " ")
            access_text, licence_text = _summary_source_phrases(source)
            lines.append("- %s%s — %s. %s; %s." % (str(source.get("title") or "an open source"),
                                                    (" (%s)" % author) if author else "",
                                                    role or "supporting source",
                                                    access_text[:1].upper() + access_text[1:], licence_text))
    elif sources:
        lines += [_source_line(s) for s in sources]
    else:
        lines.append("- No supporting open sources are recorded.")
    qualifications = list(resolution.get("source_qualifications") or [])
    if has_labs:
        qualifications += labs.qualification_lines(resolved)
    lines += [
        "",
        "## Qualifications and unresolved items",
        "",
    ]
    if qualifications:
        lines += ["- %s." % q.rstrip(".") for q in qualifications]
        lines.append("- Approving with these open means the draft may proceed while they stay "
                     "unresolved; they are shown as qualifications on the draft and are never "
                     "restated as settled.")
    else:
        lines.append("- None recorded.")
    lines += [
        "",
        "## Where the draft will be created",
        "",
        "- Local draft at: %s" % resolved.get("target_root"),
        "- A local preview of the site is built as part of the same operation, with code execution "
        "disabled. Nothing is published or uploaded anywhere.",
        "",
        "## What this one approval covers",
        "",
        "- Confirming this plan as shown, generating the local draft, the internal checking and repair "
        "that gets it to a complete state, and building the local preview with code execution disabled.",
        "- Technical retries, content revisions under this same plan, preview rebuilds, and exact "
        "reconstruction of this draft if the folder is lost all reuse this one approval.",
        "- A material change to the plan itself — the course, its units, its targets, its sources, its "
        "presentation, or where it is created — needs a revised plan and a fresh approval.",
        "",
        "## What this approval does not allow",
        "",
        "- No publication, no deployment, no LMS updates, and no release.",
        "- No correctness acceptance, no accessibility sign-off, and no rights decisions — those stay "
        "with you, separately, after you review the draft.",
        "",
        APPROVAL_QUESTION,
    ]
    text = "\n".join(lines)
    hits = sep_check.scan_text(text)
    if hits:
        _refuse("the approval summary composed for this plan carries machine/governance vocabulary and "
                "is refused rather than shown: %s" % hits[:3])
    # Exactly one ASKED question: a display bullet quoting course content phrased as a question
    # (an outcome, a topic, a purpose) is content, not a second authorization ceremony.
    questions = [ln for ln in text.splitlines()
                 if ln.strip().endswith("?") and not ln.lstrip().startswith(("-", "*"))
                 and not re.match(r"^\s*\d+\.", ln)]
    if len(questions) != 1 or questions[0].strip() != APPROVAL_QUESTION:
        _refuse("the composed approval summary carries %d asked question line(s); the normal "
                "experience asks exactly one" % len(questions))
    return text


# Moved verbatim to scripts/_gch/course_draft/approval_summary.py (re-exported at the top of this file).


def prepare_plan(plan_path, input_root, root=None):
    """Resolve one plan and emit the resolved plan, the plain-language summary, and the approval
    template — into the INPUT root, which is session-owned, under DIGEST-SCOPED IMMUTABLE names.

    Writes nothing under _state and creates no approval or production state. Declining afterwards
    leaves no approval, production, or lifecycle state; the resolved plan, summary, and unfilled
    template remain as inert session files in the input root (they authorize nothing).
    """
    raw_input_root = Path(input_root)
    if os.path.lexists(str(raw_input_root)) and art._is_link_like(raw_input_root):
        _refuse("input_root may not be a symlink or junction")
    input_root = raw_input_root.resolve()
    if not input_root.is_dir():
        _refuse("input_root must exist and be a directory")
    plan_file = art._resolve_under(input_root, plan_path, "plan path", must_exist=True)
    plan = load_plan(str(plan_file))
    resolved = resolve_plan(plan, str(input_root), root=root)
    blockers = list(resolved.get("unresolved_blockers") or [])
    if blockers:
        _refuse("the plan carries unresolved blockers and is never summarized for approval:\n  - "
                + "\n  - ".join(str(b) for b in blockers))
    summary = approval_summary_text(resolved)
    stem = plan_file.name[:-len(".yml")] if plan_file.name.endswith(".yml") else plan_file.name
    # The digest scope comes from the WRITTEN resolved plan (dump changes bytes, not content), so the
    # names bind exactly what a later approve/produce will read. Derive it from a scratch dump first.
    buffer = io.StringIO()
    yaml.safe_dump(resolved, buffer, sort_keys=False, allow_unicode=True)
    as_written = yaml.safe_load(buffer.getvalue())
    written_digest = plan_digest(as_written)
    _refuse_unpublishable_plan(as_written, root or ROOT)
    d12 = written_digest[:12]
    resolved_path = plan_file.parent / ("%s.resolved.%s.yml" % (stem, d12))
    summary_path = plan_file.parent / ("approval_summary.%s.md" % d12)
    template_path = plan_file.parent / ("approval_template.%s.yml" % d12)
    # A summary written before 2026-12-15 for this exact plan gives each left-out requirement its own line. An
    # approval binds that file's bytes, so it is recognized as it stands and never rewritten.
    if summary_path.is_file():
        each_row = approval_summary_text(resolved, each_open_row=True).rstrip() + "\n"
        if summary_path.read_text(encoding="utf-8") == each_row:
            summary = each_row
    _write_scoped(resolved, resolved_path, "the resolved plan", as_yaml=True)
    written = load_plan(str(resolved_path))
    if plan_digest(written) != written_digest:
        _refuse("the written resolved plan does not round-trip to its own digest — refusing rather "
                "than emitting artifacts whose names lie about their content")
    _write_scoped(summary, summary_path, "the approval summary", as_yaml=False)
    summary_sha = file_digest(str(summary_path))
    template = _approval_template_record(resolved, written_digest, summary_sha)
    template["plan_ref"] = resolved_path.name
    template["summary_ref"] = summary_path.name
    _write_scoped(template, template_path, "the approval template", as_yaml=True)
    return {
        "resolved_plan": str(resolved_path),
        "plan_digest": written_digest,
        "approval_summary": str(summary_path),
        "summary_sha256": summary_sha,
        "approval_template": str(template_path),
        "approval_question": APPROVAL_QUESTION,
    }


# =====================================================================================================
# RECORDING A HUMAN APPROVAL — the interface serializes a decision a human already made; it never
# decides, infers, mints, upgrades, or auto-confirms one
# =====================================================================================================
AFFIRMATIVE_RESPONSE = appr_check.RESPONSE  # exactly "approved"


def record_approval(plan_path, input_root, approved_by, approved_on=None, recorded_by=None,
                    response=None, verbatim=None):
    """Record ONE approval a human has already given for ONE resolved plan.

    The caller passes the human's identity, date, and response. Anything other than the exact
    affirmative token refuses and writes NOTHING — declining or requesting changes creates no approval
    and no exercise state. The approval file is digest-scoped and immutable: recording twice refuses
    and points at the existing record.
    """
    raw_input_root = Path(input_root)
    if os.path.lexists(str(raw_input_root)) and art._is_link_like(raw_input_root):
        _refuse("input_root may not be a symlink or junction")
    input_root = raw_input_root.resolve()
    if not input_root.is_dir():
        _refuse("input_root must exist and be a directory")
    plan_file = art._resolve_under(input_root, plan_path, "resolved plan path", must_exist=True)
    resolved = load_plan(str(plan_file))
    shape = plan_check.validate_plan({k: v for k, v in resolved.items() if not str(k).startswith("_")})
    if shape:
        _refuse("the resolved plan does not validate:\n  - " + "\n  - ".join(shape))
    digest = plan_digest(resolved)
    d12 = digest[:12]
    expected_name = re.compile(r"\.resolved\.%s\.yml$" % re.escape(d12))
    if not expected_name.search(plan_file.name):
        _refuse("the resolved plan file %s does not carry its own digest scope (…%s) in its name — "
                "record the approval against the artifact the plan step emitted, not a copy"
                % (plan_file.name, d12))
    summary_path = plan_file.parent / ("approval_summary.%s.md" % d12)
    if not summary_path.is_file():
        _refuse("the approval summary %s is not beside the resolved plan — the approval binds the "
                "summary the human read, so a missing summary is a missing binding" % summary_path.name)
    response_text = str(response if response is not None else "").strip()
    if response_text != AFFIRMATIVE_RESPONSE:
        _refuse("the response %r is not the affirmative %r — nothing was recorded. Declining or "
                "requesting changes creates no approval and no production state; revise the plan and "
                "run the plan step again when ready." % (response_text, AFFIRMATIVE_RESPONSE))
    approval = _approval_template_record(resolved, digest, file_digest(str(summary_path)))
    approval.pop("template_note", None)
    approval["plan_ref"] = plan_file.name
    approval["summary_ref"] = summary_path.name
    approval["approved_by"] = str(approved_by or "").strip()
    approval["recorded_by"] = str(recorded_by or "").strip() \
        or "course draft recording interface (authoring_cli draft-approve)"
    approval["approved_on"] = str(approved_on or "").strip() \
        or datetime.date.today().strftime("%Y-%m-%d")
    approval["response"] = AFFIRMATIVE_RESPONSE
    if str(verbatim or "").strip():
        approval["response_verbatim"] = " ".join(str(verbatim).split())
    problems = appr_check.validate_approval(approval)
    if problems:
        _refuse("the approval as provided does not validate and was NOT recorded:\n  - "
                + "\n  - ".join(problems))
    approval_path = plan_file.parent / ("approval.%s.yml" % d12)
    if art._is_link_like(approval_path):
        _refuse("the approval path %s is a symlink or junction — an approval is written to a regular "
                "file, never through a link" % approval_path.name)
    if approval_path.exists():
        _refuse("an approval for this plan is already recorded at %s — approvals are immutable; a "
                "changed plan resolves to a new digest and takes a fresh decision" % approval_path.name)
    art.dump_yaml(approval, approval_path)
    return {
        "approval": str(approval_path),
        "approval_id": approval["approval_id"],
        "approved_by": approval["approved_by"],
        "approved_on": approval["approved_on"],
        "plan_digest": digest,
        "summary_sha256": approval["summary_sha256"],
    }


# =====================================================================================================
# APPROVAL MEASUREMENT — load, measure, refuse; the harness never decides
# =====================================================================================================
def approval_problems(approval, resolved_plan, summary_path=None, plan_filename=None):
    problems = list(appr_check.validate_approval(
        {k: v for k, v in (approval or {}).items() if not str(k).startswith("_")}))
    if approval.get("revoked") is True:
        revocation = approval.get("revocation") or {}
        problems.append("the approval was REVOKED by %s on %s (%s)"
                        % (revocation.get("revoked_by"), revocation.get("revoked_on"),
                           revocation.get("reason") or "no reason recorded"))
    if plan_filename is not None and str(approval.get("plan_ref") or "") != str(plan_filename):
        problems.append("the approval's plan_ref names %r and the resolved plan on disk is %r — the "
                        "reference and the artifact must be the same file"
                        % (approval.get("plan_ref"), str(plan_filename)))
    expected = plan_digest(resolved_plan)
    if str(approval.get("plan_digest") or "") != expected:
        problems.append("MATERIAL DRIFT: the approval binds plan digest %s… and the resolved plan "
                        "digests to %s… — a material change to the syllabus interpretation, source "
                        "posture, instructional baseline, site profile, unit plan, or target requires "
                        "a revised plan and fresh approval"
                        % (str(approval.get("plan_digest") or "")[:12], expected[:12]))
    if str(approval.get("course") or "") != str((resolved_plan.get("course") or {}).get("title") or ""):
        problems.append("the approval names course %r; the plan describes %r"
                        % (approval.get("course"), (resolved_plan.get("course") or {}).get("title")))
    if str(approval.get("target_root") or "").replace("\\", "/") \
            != str(resolved_plan.get("target_root") or "").replace("\\", "/"):
        problems.append("the approval binds target %r; the plan records %r — one approval, one target"
                        % (approval.get("target_root"), resolved_plan.get("target_root")))
    if summary_path is not None:
        if not os.path.isfile(summary_path):
            problems.append("the approval summary the human read is not on disk at %s. The approval "
                            "binds the summary by digest, so a missing summary is a missing binding — "
                            "re-run the plan step and record a fresh decision against what it shows."
                            % summary_path)
        else:
            actual = file_digest(summary_path)
            if actual != str(approval.get("summary_sha256") or ""):
                problems.append("the approval summary on disk hashes to %s… and the approval binds "
                                "%s… — the human approved the summary as shown, and a changed summary "
                                "is a changed decision"
                                % (actual[:12], str(approval.get("summary_sha256") or "")[:12]))
    return problems


# =====================================================================================================
# THE ATTEMPT HISTORY — retryable, idempotent, tamper-evident, never user-facing
# =====================================================================================================
def ledger_path(approval, root=None):
    base = root or ROOT
    aid = str((approval or {}).get("approval_id") or "").strip()
    if not APPROVAL_ID_RX.match(aid):
        # REFUSED, never sanitized: mapping unsafe characters onto substitutes would let two distinct
        # approval ids share one history file, which is exactly the collision the vocabulary prevents.
        _refuse("approval_id %r is outside the safe vocabulary (%s) — the attempt history is named by "
                "the id, so an unsafe id refuses rather than being silently mapped onto a colliding "
                "filename" % (aid, APPROVAL_ID_RX.pattern))
    return os.path.join(base, LEDGER_DIRNAME, "%s.yml" % aid)


@contextlib.contextmanager
def approval_lock(approval, root=None):
    """An exclusive LOCAL per-approval lock. Contention fails closed with the holder named; a stale
    lock is never auto-released — one human deletion after reading the lock file is the recovery."""
    path = ledger_path(approval, root) + LOCK_SUFFIX
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        holder = ""
        with contextlib.suppress(OSError):
            with io.open(path, encoding="utf-8") as fh:
                holder = " ".join(fh.read(400).split())
        _refuse("approval %s is locked by another invocation (%s%s). A contending or stale lock fails "
                "closed and is never auto-released; if the holding run is dead, a human inspects and "
                "removes the lock file." % (approval.get("approval_id"), path,
                                            ("; holder: %s" % holder) if holder else ""))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("approval_id: %s\npid: %s\nacquired: %s\n"
                     % (approval.get("approval_id"), os.getpid(), time.strftime("%Y-%m-%dT%H:%M:%S")))
        yield path
    finally:
        with contextlib.suppress(OSError):
            os.unlink(path)


def load_ledger(approval, root=None):
    path = ledger_path(approval, root)
    if not os.path.isfile(path):
        return path, {"schema_type": EXERCISE_SCHEMA, "ledger_version": LEDGER_VERSION,
                      "approval_id": approval.get("approval_id"), "events": []}
    try:
        with io.open(path, encoding="utf-8") as fh:
            record = yaml.safe_load(fh) or {}
    except yaml.YAMLError as exc:
        _refuse("the attempt history at %s is not parseable YAML (%s). Corrupted evidence is reported "
                "and left byte-for-byte intact — never repaired, deleted, or overwritten — and an "
                "unreadable history refuses the run for human inspection."
                % (path, " ".join(str(exc).split())[:160]))
    if not isinstance(record, dict):
        _refuse("the attempt history at %s is not a mapping" % path)
    return path, record


def verify_ledger(record, approval=None):
    findings = []
    if record.get("schema_type") != EXERCISE_SCHEMA:
        findings.append("the history has schema_type %r, not %r" % (record.get("schema_type"), EXERCISE_SCHEMA))
    if str(record.get("ledger_version") or "") != LEDGER_VERSION:
        # NEVER silently normalized: a history at any other version is refused for human inspection.
        findings.append("the history carries ledger_version %r; this kernel writes and reads exactly %r"
                        % (record.get("ledger_version"), LEDGER_VERSION))
        return findings
    if approval is not None and str(record.get("approval_id") or "") != str(approval.get("approval_id") or ""):
        findings.append("the history names approval %r; this approval is %r"
                        % (record.get("approval_id"), approval.get("approval_id")))
    events = record.get("events")
    if not isinstance(events, list):
        findings.append("the history carries no events list")
        return findings
    previous = _CHAIN_SEED
    for index, event in enumerate(events, start=1):
        if not isinstance(event, dict):
            findings.append("event %d is not a mapping" % index)
            return findings
        if event.get("seq") != index:
            findings.append("event %d carries seq %r — a gap, jump, or repeat means the history was "
                            "edited rather than appended to" % (index, event.get("seq")))
            return findings
        if event.get("event") not in EVENTS:
            findings.append("event %d names %r, which is not one of %s" % (index, event.get("event"), list(EVENTS)))
            return findings
        if event.get("event") == E_ATTEMPT and event.get("mode") not in MODES:
            findings.append("event %d (%s) carries mode %r, which is not one of %s"
                            % (index, event.get("event"), event.get("mode"), list(MODES)))
            return findings
        if event.get("event") == E_PRODUCED and event.get("mode") not in PRODUCED_MODES:
            findings.append("event %d (produced) carries mode %r, which is not one of %s — a rerender "
                            "terminates with a rerendered event, never a production"
                            % (index, event.get("mode"), list(PRODUCED_MODES)))
            return findings
        expected = _chain_link(previous, event)
        if event.get("chain_sha256") != expected:
            findings.append("event %d (%s) breaks the hash chain: recorded %s, recomputed %s"
                            % (index, event.get("event"), str(event.get("chain_sha256"))[:12], expected[:12]))
            return findings
        previous = expected
    if record.get("chain_head") not in (None, previous):
        findings.append("the history's chain_head does not match its own events — the history was truncated")
    by_run = {}
    run_order = []
    for event in events:
        run = str(event.get("run_id"))
        if run not in by_run:
            run_order.append(run)
        by_run.setdefault(run, []).append(event)
    for run in run_order:
        run_events = by_run[run]
        names = [e.get("event") for e in run_events]
        if names and names[0] not in (E_ATTEMPT, E_RECOGNIZED):
            findings.append("run %s has events before its attempt" % run)
        if names.count(E_ATTEMPT) > 1:
            findings.append("run %s started twice" % run)
        terminals = [n for n in names if n in (E_PRODUCED, E_FAILED, E_RERENDERED)]
        if len(terminals) > 1:
            findings.append("run %s settled twice (%s)" % (run, terminals))
        # ledger grammar 0.4.0: a rerender is a governed attempt with its OWN terminal — a rerendered
        # event terminates exactly a rerender-mode attempt, and a rerender-mode attempt never produces
        attempt = next((e for e in run_events if e.get("event") == E_ATTEMPT), None)
        if any(n == E_RERENDERED for n in names) \
                and (attempt is None or attempt.get("mode") != MODE_RERENDER):
            findings.append("run %s records a rerendered terminal outside a rerender-mode attempt"
                            % run)
        if attempt is not None and attempt.get("mode") == MODE_RERENDER \
                and any(n == E_PRODUCED for n in names):
            findings.append("run %s records a production inside a rerender-mode attempt" % run)
    # An attempt with no terminal is legal ONLY for the most recent run: it is the signature of a hard
    # interruption awaiting deterministic settlement. An unsettled attempt buried under later runs
    # means settlement was skipped, which this module's own recovery path never does.
    unsettled = [run for run in run_order
                 if any(e.get("event") == E_ATTEMPT for e in by_run[run])
                 and not any(e.get("event") in (E_PRODUCED, E_FAILED, E_RERENDERED)
                             for e in by_run[run])]
    for run in unsettled:
        if run != run_order[-1]:
            findings.append("run %s was never settled and later runs followed it — every interrupted "
                            "attempt is deterministically settled before a new one begins" % run)
    produced = [e for e in events if e.get("event") == E_PRODUCED]
    initial = [e for e in produced if e.get("mode") == MODE_INITIAL]
    if len(initial) > 1:
        findings.append("the history records more than one INITIAL production for one approval — "
                        "matching success is recognized idempotently, never re-produced")
    for event in produced:
        if event.get("mode") in (MODE_REVISION, MODE_RECOVERY) and event is produced[0]:
            findings.append("the history records a %s production with no initial production before "
                            "it" % event.get("mode"))
        if event.get("mode") == MODE_REVISION and not str(event.get("revision_of") or "").strip():
            findings.append("a revision production names no predecessor receipt digest — revision "
                            "lineage is recorded, never implied")
    rerendered = [e for e in events if e.get("event") == E_RERENDERED]
    if rerendered and (not produced or produced[0].get("seq", 0) > rerendered[0].get("seq", 0)):
        findings.append("the history records a rerender with no production before it")
    for event in produced + rerendered:
        for field in ("evidence_sha256",) + (("output_digest",) if event in rerendered else ()):
            if not re.match(r"^[0-9a-f]{64}$", str(event.get(field) or "")):
                findings.append("event seq %s (%s) records no 64-hex %s — produced and rerendered "
                                "events bind the output they left behind"
                                % (event.get("seq"), event.get("event"), field))
    return findings


def _append_event(approval, root, name, run_id, **fields):
    if name not in EVENTS:
        _refuse("%r is not a governed attempt event" % name)
    path, record = load_ledger(approval, root)
    findings = verify_ledger(record, approval)
    if findings:
        _refuse("refusing to extend an attempt history that does not verify: %s" % findings[0])
    # verify_ledger has already pinned schema_type, ledger_version, and approval_id exactly — nothing
    # here rewrites or normalizes a loaded value.
    events = list(record.get("events") or [])
    previous = events[-1]["chain_sha256"] if events else _CHAIN_SEED
    event = dict(fields)
    event.update({"seq": len(events) + 1, "event": name, "run_id": run_id})
    event["chain_sha256"] = _chain_link(previous, event)
    events.append(event)
    record["events"] = events
    record["chain_head"] = event["chain_sha256"]
    record["meaning"] = (
        "The per-approval attempt history: technical retries, revisions, recoveries, and rerenders "
        "under the unchanged approved plan and target never require another approval; a successful "
        "matching run is recognized idempotently; a failed attempt before promotion left no draft tree "
        "and stays retryable. This is LOCAL single-operator evidence, hash-chained so edits of a "
        "surviving file are detectable — not cryptographic identity and not tamper-proof storage, and "
        "never something a user is asked to interpret.")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(record, fh, sort_keys=False, allow_unicode=True, width=110)
    os.replace(tmp, path)
    return event


def produced_event(approval, root=None):
    """The CURRENT (most recent) produced event of this approval's history, or None. The last produced
    event describes the draft as it now stands — initial, revised, or recovered. Fails closed on
    corrupt history."""
    _path, record = load_ledger(approval, root)
    findings = verify_ledger(record, approval)
    if findings:
        _refuse("the approval's attempt history does not verify: %s" % findings[0])
    current = None
    for event in record.get("events") or []:
        if event.get("event") == E_PRODUCED:
            current = event
    return current


def _latest_render_binding(approval, root, receipt):
    """(output_digest, evidence_sha256, event_name) recorded by the LATEST produced or rerendered
    event — the authoritative statement of what the draft's _site and render evidence must be. For a
    produced event the _site digest lives inside its hash-corroborated receipt (render.output_digest);
    for a rerendered event it lives on the event itself."""
    _path, record = load_ledger(approval, root)
    findings = verify_ledger(record, approval)
    if findings:
        _refuse("the approval's attempt history does not verify: %s" % findings[0])
    latest = None
    for event in record.get("events") or []:
        if event.get("event") in (E_PRODUCED, E_RERENDERED):
            latest = event
    if latest is None:
        return None
    if latest.get("event") == E_RERENDERED:
        return (str(latest.get("output_digest") or ""), str(latest.get("evidence_sha256") or ""),
                E_RERENDERED)
    return (str(((receipt or {}).get("render") or {}).get("output_digest") or ""),
            str(latest.get("evidence_sha256") or ""), E_PRODUCED)


def _dangling_attempt(approval, root=None):
    """The most recent run's unsettled attempt event, or None — the signature of a hard interruption."""
    _path, record = load_ledger(approval, root)
    findings = verify_ledger(record, approval)
    if findings:
        _refuse("the approval's attempt history does not verify: %s" % findings[0])
    events = record.get("events") or []
    if not events:
        return None
    last_run = str(events[-1].get("run_id"))
    run_events = [e for e in events if str(e.get("run_id")) == last_run]
    has_attempt = any(e.get("event") == E_ATTEMPT for e in run_events)
    settled = any(e.get("event") in (E_PRODUCED, E_FAILED, E_RERENDERED) for e in run_events)
    if has_attempt and not settled:
        return next(e for e in run_events if e.get("event") == E_ATTEMPT)
    return None


# =====================================================================================================
# BUNDLE VERIFICATION (plan-bound half) — everything refuses before the target boundary
# =====================================================================================================
_MATH_BLOCK_RX = re.compile(r"(?ms)\$\$.*?\$\$")
_MATH_INLINE_RX = re.compile(r"\$[^$\n]+\$")
_HEADING_RX = re.compile(r"(?m)^#{1,6}\s+")
_TABLE_RULE_RX = re.compile(r"(?m)^\s*\|?[\s:|-]+\|?\s*$")
_DIV_FENCE_RX = re.compile(r"(?m)^:{3,}.*$")


def prose_word_count(text):
    """Substantive prose words: tokens outside fenced code, math, image syntax, heading markers, table
    rules, and div fences; link labels count, link targets do not. Deterministic and documented.
    Fences are stripped with the ONE CommonMark-faithful scanner (bundle_check.strip_fences) — the
    same model the anchor/section evidence uses — so tilde fences, indented fences, and unterminated
    fences never count as substantive prose."""
    body = str(text or "")
    body = bundle_check.strip_fences(body)
    body = _MATH_BLOCK_RX.sub(" ", body)
    body = _MATH_INLINE_RX.sub(" ", body)
    body = bundle_check.IMAGE_RX.sub(" ", body)
    body = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", body)
    body = _HEADING_RX.sub("", body)
    body = _TABLE_RULE_RX.sub(" ", body)
    body = _DIV_FENCE_RX.sub(" ", body)
    body = body.replace("|", " ")
    return sum(1 for token in body.split() if re.search(r"[A-Za-z0-9]", token))


def _unit_scope(resolved_plan, unit_id):
    scope = (resolved_plan.get("production_scope") or {})
    exceptions = scope.get("per_unit_exceptions") or {}
    return dict(scope.get("default") or {}, **(exceptions.get(str(unit_id)) or {}))


# --- external-source correspondence (the ONE canonicalization rule, documented here and in the
# bundle contract): a URL's canonical form is lowercase scheme and host with a default port stripped,
# the path with any trailing slash removed, the query preserved, and the fragment dropped. A page's
# external destination CORRESPONDS to an approved source when the canonical forms are equal, or when
# scheme and host are equal and the destination's path extends the approved source's path at a "/"
# segment boundary — a declared source covers its own sub-pages, and nothing else covers anything.
_URL_PARTS_RX = re.compile(r"^(https?)://([^/?#]+)([^?#]*)(?:\?([^#]*))?(?:#.*)?$", re.I)


def _remove_dot_segments(path):
    """RFC 3986 dot-segment removal, applied BEFORE the correspondence rule sees a path — so no
    destination can climb out of an approved source's subtree through '/../'."""
    out = []
    for segment in str(path or "").split("/"):
        if segment == ".":
            continue
        if segment == "..":
            if out:
                out.pop()
            continue
        out.append(segment)
    return "/".join(out)


def _canonical_url(url):
    match = _URL_PARTS_RX.match(str(url or "").strip())
    if not match:
        return None
    scheme = match.group(1).lower()
    host = match.group(2).lower()
    # userinfo is NEVER part of the authority a correspondence decision may rest on: an
    # "https://approved.example@evil.example/" destination is evil.example to a browser, so a
    # destination carrying userinfo is not canonicalizable here and corresponds to nothing.
    if "@" in host:
        return None
    if (scheme == "https" and host.endswith(":443")) or (scheme == "http" and host.endswith(":80")):
        host = host.rsplit(":", 1)[0]
    path = _remove_dot_segments(match.group(3) or "")
    if path.endswith("/"):
        path = path[:-1]
    query = match.group(4)
    return (scheme, host, path, query or "")


def _matches_approved_source(url, approved_urls):
    candidate = _canonical_url(url)
    if candidate is None:
        return False
    for approved in approved_urls:
        base = _canonical_url(approved)
        if base is None:
            continue
        if candidate == base:
            return True
        if candidate[0] == base[0] and candidate[1] == base[1] \
                and candidate[2].startswith(base[2] + "/"):
            return True
    return False


def bundle_problems(bundle, resolved_plan, input_root, forbidden_names=(), lab_report=None):
    """(problems, advisories, measurements): the plan-bound bundle verification, before the boundary.

    For a plan declaring the instructional-lab family, notes pages are owed only for the units
    that carry notes, and the lab half (inventory reconciliation, lab obligations, lab scope) is verified
    by _course_draft_labs; its per-lab measurements are handed back through `lab_report` when a mapping is
    passed, so the three-part return every caller unpacks is unchanged.

    Role and example evidence is STRUCTURAL, not bare substring presence: every anchor must be a
    meaningful bounded span (length and token floors), pairwise distinct, and located in the page's
    PROSE (an anchor visible only inside a code fence evidences nothing); worked examples count by the
    DISTINCT parsed sections their anchors land in, so a duplicated anchor cannot inflate the count;
    decorative assets do not count toward the meaning-bearing visual baseline; and an ordinary
    substantial unit must show nested conceptual development (top-level sections with subsections)
    unless the plan records an approved exception for a genuinely shorter format. All of this measures
    STRUCTURAL COMPLETENESS AND EXTENT — never pedagogical quality or correctness, which stay
    human-reserved.
    """
    problems = list(bundle_check.validate_bundle(
        {k: v for k, v in (bundle or {}).items() if not str(k).startswith("_")}, input_root=input_root))
    advisories, measurements = [], []
    expected = plan_digest(resolved_plan)
    if str(bundle.get("plan_digest") or "") != expected:
        problems.append("the bundle binds plan digest %s… and the approved plan digests to %s… — a "
                        "bundle authored from another plan stages nothing under this approval"
                        % (str(bundle.get("plan_digest") or "")[:12], expected[:12]))
    has_labs = labs.plan_has_labs(resolved_plan)
    plan_units = [str((u or {}).get("unit_id")) for u in resolved_plan.get("units") or []
                  if not has_labs or labs.unit_has_notes(u)]
    page_units = [str((p or {}).get("unit_id")) for p in bundle.get("pages") or [] if isinstance(p, dict)]
    if sorted(page_units) != sorted(plan_units):
        problems.append("the bundle's pages cover units %s and the approved plan enumerates %s — one "
                        "complete page per approved unit, no extras and no omissions"
                        % (sorted(page_units), sorted(plan_units)))
    if not has_labs and ("labs" in bundle or "downloads" in bundle):
        problems.append("the bundle carries lab pages or student downloads and the approved plan declares no "
                        "instructional-lab family — a lab is planned and approved, never supplied in passing")
    if problems:
        return problems, advisories, measurements

    excepted_units = {str((u or {}).get("unit_id")) for u in resolved_plan.get("units") or []
                      if (u or {}).get("exception")}
    approved_source_urls = [str((s or {}).get("url") or "") for s in
                            ((resolved_plan.get("source_posture") or {}).get("open_sources") or [])
                            if str((s or {}).get("url") or "").strip()]
    required_roles = list(bundle_check.REQUIRED_ROLES)
    assets_by_unit = {}
    for asset in bundle.get("assets") or []:
        assets_by_unit.setdefault(str(asset.get("unit_id")), []).append(asset)
    for page in bundle.get("pages") or []:
        unit_id = str(page.get("unit_id"))
        source = os.path.join(str(input_root), *str(page.get("source")).replace("\\", "/").split("/"))
        with io.open(source, encoding="utf-8") as fh:
            text = fh.read()
        prose = bundle_check.strip_fences(text)
        sections = bundle_check.page_sections(text)
        scope = _unit_scope(resolved_plan, unit_id)
        roles = page.get("role_evidence") or {}

        # EXTERNAL SOURCES ARE PART OF THE APPROVED POSTURE: every external destination the page's
        # PROSE links (fenced example URLs are shown code and evidence nothing) must correspond to a
        # structured source the plan approves, under the one documented canonicalization rule above.
        # A new textbook, dataset, or article — including one introduced by a revision — is a
        # source-posture change and takes a revised plan and fresh approval. The parity scan below
        # guarantees the destination list is TOTAL: a link-shaped construct this grammar cannot parse
        # refuses outright rather than slipping past the posture binding unmeasured.
        shape_problems, destinations = bundle_check.link_shape_problems(
            text, label="unit %s" % unit_id)
        problems.extend(shape_problems)
        for destination in destinations:
            if bundle_check.REMOTE_RX.match(destination) \
                    and not _matches_approved_source(destination, approved_source_urls):
                problems.append("unit %s: the page links the external source %r, which the approved "
                                "source posture does not declare — a new external textbook, dataset, "
                                "or article is a source-posture change: revise the plan's sources and "
                                "record a fresh approval" % (unit_id, destination))

        def _locate(anchor, role):
            span = bundle_check.anchor_section_index(sections, prose, str(anchor))
            if span is None:
                problems.append("unit %s: role_evidence anchor %r for %s does not appear in the page's "
                                "PROSE — a declaration the artifact does not carry (or carries only "
                                "inside a code fence) evidences nothing"
                                % (unit_id, str(anchor)[:60], role))
            return span

        other_role_spans = set()
        for role in required_roles:
            if role == "worked_examples":
                continue
            anchors = roles.get(role)
            anchors = anchors if isinstance(anchors, list) else [anchors]
            for anchor in anchors:
                if str(anchor or ""):
                    span = _locate(anchor, role)
                    if span is not None:
                        other_role_spans.add(span)
        transfer = roles.get("transfer_example")
        if scope.get("transfer_example_expected") and not transfer:
            advisories.append({"unit_id": unit_id, "kind": "transfer_example",
                               "detail": "the baseline normally expects a transfer example; none is "
                                         "declared for this unit"})
        elif transfer:
            _locate(transfer, "transfer_example")
        vocabulary = roles.get("vocabulary")
        if vocabulary:
            span = _locate(vocabulary, "vocabulary")
            if span is not None:
                other_role_spans.add(span)

        # worked examples: DISTINCT parsed sections DISJOINT from the sections discharging the other
        # roles — a duplicated, co-located, or role-shared anchor never inflates the count past what
        # the page structurally carries. (Structural evidence only: this counts distinct example-shaped
        # sections, and cannot judge whether any of them is a pedagogically real example.)
        worked = roles.get("worked_examples")
        worked_anchors = worked if isinstance(worked, list) else ([worked] if worked else [])
        worked_spans = set()
        for anchor in worked_anchors:
            span = _locate(anchor, "worked_examples")
            if span is not None:
                worked_spans.add(span)
        shared = worked_spans & other_role_spans
        worked_count = len(worked_spans - other_role_spans)
        if worked_anchors and (worked_count < len(worked_anchors) or shared):
            advisories.append({"unit_id": unit_id, "kind": "worked_example_evidence",
                               "detail": "%d worked-example anchor(s) resolve to %d countable "
                                         "distinct section(s)%s; only structurally distinct example "
                                         "sections disjoint from the other roles' sections count"
                                         % (len(worked_anchors), worked_count,
                                            "; %d shared with another role's section" % len(shared)
                                            if shared else "")})

        # nested conceptual development: an ordinary substantial unit shows top-level structure with
        # nested subsections, and only sections with a SUBSTANTIVE BODY count — an empty heading is a
        # label, not development. An approved per-unit exception (with its recorded reason) waives
        # this for genuinely shorter formats. Structure evidence only — not a quality judgment.
        if unit_id not in excepted_units:
            h2_count = sum(1 for i, s in enumerate(sections) if s[0] == 2
                           and bundle_check.section_is_substantive(sections, i, prose))
            h3_count = sum(1 for i, s in enumerate(sections) if s[0] == 3
                           and bundle_check.section_is_substantive(sections, i, prose))
            if h2_count < 3 or h3_count < 2:
                problems.append("unit %s: the page shows %d substantive top-level section(s) and %d "
                                "substantive nested subsection(s); an ordinary substantial unit "
                                "develops its ideas in nested structure (at least 3 sections with at "
                                "least 2 subsections, each with a real body), and a genuinely shorter "
                                "format takes an approved per-unit exception with its reason"
                                % (unit_id, h2_count, h3_count))

        words = prose_word_count(text)
        unit_assets = assets_by_unit.get(unit_id) or []
        decorative = [a for a in unit_assets if (a or {}).get("decorative") is True]
        teaching = [a for a in unit_assets if (a or {}).get("decorative") is not True]
        # duplicate BYTES cannot count twice: the meaning-bearing count is over distinct content
        teaching_hashes = {str((a or {}).get("sha256")) for a in teaching}
        visuals = len(teaching_hashes)
        if visuals < len(teaching):
            advisories.append({"unit_id": unit_id, "kind": "duplicate_visual_bytes",
                               "detail": "%d teaching asset(s) share %d distinct content hash(es); "
                                         "identical bytes staged under two names count once"
                                         % (len(teaching), visuals)})
        if decorative:
            advisories.append({"unit_id": unit_id, "kind": "decorative_assets",
                               "detail": "%d decorative asset(s) staged but not counted toward the "
                                         "teaching-visual baseline" % len(decorative)})
        lo_words, hi_words = (scope.get("prose_words") or [0, 10 ** 9])[:2]
        lo_vis, hi_vis = (scope.get("meaning_bearing_visuals") or [0, 10 ** 9])[:2]
        measurements.append({"unit_id": unit_id, "prose_words": words, "meaning_bearing_visuals": visuals,
                             "worked_examples": worked_count, "scope": scope})
        if words < int(lo_words):
            problems.append("unit %s is BELOW ITS APPROVED PRODUCTION SCOPE: %d substantive prose words "
                            "against the approved floor of %s. The bundle is repaired before promotion "
                            "or refused — it is never reported as a clean complete Course Draft."
                            % (unit_id, words, lo_words))
        elif words > int(hi_words):
            advisories.append({"unit_id": unit_id, "kind": "prose_extent",
                               "detail": "%d words exceeds the planned ceiling of %s; length alone is "
                                         "not a virtue and filler is never added to satisfy it"
                                         % (words, hi_words)})
        if visuals < int(lo_vis):
            problems.append("unit %s is BELOW ITS APPROVED PRODUCTION SCOPE: %d meaning-bearing "
                            "visual(s) against the approved floor of %s" % (unit_id, visuals, lo_vis))
        elif visuals > int(hi_vis):
            advisories.append({"unit_id": unit_id, "kind": "visual_count",
                               "detail": "%d visuals exceeds the planned ceiling of %s" % (visuals, hi_vis)})
        if worked_count < int(scope.get("worked_examples_floor") or 1):
            problems.append("unit %s is BELOW ITS APPROVED PRODUCTION SCOPE: %d worked example(s) "
                            "against the approved floor of %s"
                            % (unit_id, worked_count, scope.get("worked_examples_floor")))
        elif worked_count < int(scope.get("worked_examples_target") or 2):
            advisories.append({"unit_id": unit_id, "kind": "worked_example_cadence",
                               "detail": "%d worked example(s) against the ordinary target of %s"
                                         % (worked_count, scope.get("worked_examples_target"))})

        hits = sep_check.scan_text(text, forbidden_names=forbidden_names)
        for what, matched in hits:
            problems.append("unit %s: the authored page carries %s (%r) — machine/governance "
                            "terminology never reaches a student-visible surface" % (unit_id, what, matched))
    if has_labs:
        lab_problems, lab_advisories, lab_measurements = labs.bundle_lab_problems(
            bundle, resolved_plan, input_root, forbidden_names=forbidden_names,
            approved_urls=approved_source_urls)
        problems.extend(lab_problems)
        advisories.extend(lab_advisories)
        if isinstance(lab_report, dict):
            lab_report["measurements"] = lab_measurements
    # A COURSE REFERENCE (the student-wording reference presentations only): an authored notes or lab page names no
    # term, term date, or meeting pattern either, so the site as a whole keeps the reference's promise. Student
    # downloads are data and are not read for it; a year, weekday or time inside teaching prose is content.
    guard = _plan_reference_guard(resolved_plan)
    if guard:
        for kind, entries in (("page", bundle.get("pages") or []), ("lab page", bundle.get("labs") or [])):
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                source = os.path.join(str(input_root), *str(entry.get("source")).replace("\\", "/").split("/"))
                with io.open(source, encoding="utf-8") as fh:
                    text = fh.read()
                for hit in _needle_hits(text, guard[0]):
                    problems.append("unit %s: the authored %s names %s, which the course reference presentation "
                                    "keeps off every student page" % (entry.get("unit_id"), kind, hit))
    return problems, advisories, measurements


# =====================================================================================================
# SITE MATERIALIZATION — the pinned presentation deterministically shapes the emitted bytes
# =====================================================================================================
def _presentation(site_record, root=None):
    base = root or ROOT
    pres = dict((site_record or {}).get("site_presentation") or {})
    css = pres.get("css_asset") or {}
    rel = str(css.get("path") or "").replace("\\", "/")
    if not rel or os.path.isabs(rel) or ".." in rel.split("/"):
        _refuse("the site presentation names no safe repository-owned css_asset path")
    css_path = os.path.join(base, *rel.split("/"))
    if not os.path.isfile(css_path):
        _refuse("the site presentation's css asset does not exist: %s" % rel)
    actual = file_digest(css_path)
    if actual != str(css.get("sha256") or ""):
        _refuse("the repository-owned css asset %s hashes to %s… and the presentation pins %s… — a "
                "changed asset means editing the pin, visibly, never staging silently different bytes"
                % (rel, actual[:12], str(css.get("sha256") or "")[:12]))
    pres["_css_path"] = css_path
    staged_as = str(css.get("staged_as") or "styles/course_site_standard.css").replace("\\", "/")
    if bundle_check.unsafe_destination(staged_as, "the site presentation's css staged_as", []):
        _refuse("the site presentation stages its stylesheet at %r, which is absolute, drive-qualified, "
                "or traversing — the staged path is joined onto the approved target root and written, "
                "so it may never point outside it" % staged_as)
    if not staged_as.endswith(".css"):
        _refuse("the site presentation stages its stylesheet as %r, which is not a .css destination"
                % staged_as)
    pres["_css_staged_as"] = staged_as
    # The typography the profile PINS must actually be the typography the pinned stylesheet carries;
    # otherwise those record values would be decoration nobody could act on. Verified here, so editing
    # either side without the other refuses rather than silently diverging.
    with io.open(css_path, encoding="utf-8") as fh:
        css_text = fh.read()
    typography = pres.get("typography") or {}
    for key, token in (("base_size", "--cs-font-size"), ("line_height", "--cs-line-height"),
                       ("content_max_width", "--cs-content-width")):
        value = str(typography.get(key) or "").strip()
        if value and ("%s: %s;" % (token, value)) not in css_text:
            _refuse("the site presentation pins typography.%s = %s and the pinned stylesheet does not "
                    "declare %s: %s; — a pinned presentation value that shapes nothing is not a "
                    "presentation" % (key, value, token, value))
    return pres


# Moved verbatim to scripts/_gch/course_draft/site.py (re-exported at the top of this file).
# Moved verbatim to scripts/_gch/course_draft/common.py (re-exported at the top of this file).


def _identity(identity_record, root=None):
    """Resolve ONE course presentation identity into verified, stageable assets. Refuses, never guesses.

    Returns a mapping the materializer consumes: staged destinations, alt text, the footer attribution,
    the style-reference label, and the external URLs this identity adds to the closed set a composed
    page or the emitted configuration may carry.
    """
    base = root or ROOT
    block = dict((identity_record or {}).get("presentation_identity") or {})
    problems = []
    files = []

    logo = _identity_asset(block.get("logo"), "the identity logo", base, problems)
    if logo:
        logo["alt"] = _identity_alt((block.get("logo") or {}).get("alt"), "the identity logo", problems)
        files.append(logo)

    hero_block = block.get("hero") or {}
    hero_full = _identity_asset(hero_block.get("full"), "the identity hero", base, problems)
    hero_small = _identity_asset(hero_block.get("responsive"), "the responsive identity hero", base,
                                 problems)
    hero_alt = _identity_alt(hero_block.get("alt"), "the identity hero", problems)
    for asset in (hero_full, hero_small):
        if asset:
            files.append(asset)
    if hero_full and hero_small and hero_full["staged_as"] == hero_small["staged_as"]:
        problems.append("the identity stages its full and responsive hero art at the same destination")
    sizes = " ".join(str(hero_block.get("sizes") or "").split())
    if sizes:
        problem = _shell_field_problem(sizes, "the identity hero sizes hint")
        if problem:
            problems.append(problem)
        if '"' in sizes or "{" in sizes or "}" in sizes:
            problems.append("the identity hero sizes hint carries a quote or brace, which would break "
                            "the attribute block it is interpolated into")

    urls = []
    for where, entry in (("style_reference", block.get("style_reference") or {}),
                         ("family_home", block.get("family_home") or {})):
        problem = _identity_url_problem(entry.get("url"), "the identity %s url" % where)
        if problem:
            problems.append(problem)
        elif str(entry.get("url") or "").strip():
            urls.append(str(entry.get("url")).strip())
        label = " ".join(str(entry.get("label") or "").split())
        if label:
            label_problem = _shell_field_problem(label, "the identity %s label" % where,
                                                 table_or_link=True)
            if label_problem:
                problems.append(label_problem)

    holder = " ".join(str(block.get("copyright_holder") or "").split())
    if holder:
        problem = _shell_field_problem(holder, "the identity copyright holder", table_or_link=True)
        if problem:
            problems.append(problem)

    if problems:
        _refuse("the selected course identity does not resolve:\n  - " + "\n  - ".join(problems))

    staged = {f["staged_as"] for f in files}
    if len(staged) != len(files):
        _refuse("the selected course identity stages two assets at one destination")
    return {
        "logo": logo,
        "hero_full": hero_full,
        "hero_responsive": hero_small,
        "hero_alt": hero_alt,
        "hero_sizes": sizes,
        "style_reference": dict(block.get("style_reference") or {}),
        "family_home": dict(block.get("family_home") or {}),
        "copyright_holder": holder,
        "title_treatment": dict(block.get("title_treatment") or {}),
        "course_scope": dict(block.get("course_scope") or {}),
        "_files": files,
        "_urls": urls,
    }


# Moved verbatim to scripts/_gch/course_draft/site.py (re-exported at the top of this file).


def _quarto_config(resolved_plan, pres, families, unit_pages, identity=None, family_pages=None,
                   downloads=False):
    course = resolved_plan.get("course") or {}
    navbar_sections = _active_sections(pres, families, "navbar")
    sidebar_sections = _active_sections(pres, families, "sidebar")
    # labs is route-mapped so the CONDITIONAL rule is family-driven in one place; a plan that actually
    # NAMES a lab family still refuses long before this seam (the family is unhomed by owner decision).
    resources_route = _resources_route(pres)
    routes = {"home": "index.qmd", "syllabus": "syllabus.qmd", "schedule": "schedule.qmd",
              "notes": "notes/index.qmd", "resources": resources_route, "labs": "labs/index.qmd"}
    # Pages a family ACTUALLY carries beyond its overview, supplied by whatever staged them. A family
    # with nothing extra expands to nothing: the sidebar never advertises a page that was not written.
    pages = {str(k): list(v or []) for k, v in (family_pages or {}).items()}
    navbar_left = [{"href": routes[str(e.get("section"))], "text": str(e.get("label"))}
                   for e in navbar_sections if str(e.get("section")) in routes]

    def _unit_entries(entry):
        """The unit rows of a Notes section, numbered when the profile asks for it. A row may carry its
        position in the unit plan as a third element (a lab-bearing plan lists only the units that have
        notes); a two-element row is numbered by its place in the list, exactly as before."""
        rows = []
        for index, row in enumerate(unit_pages, start=1):
            rel, title = row[0], row[1]
            number = row[2] if len(row) > 2 else index
            text = ("%d — %s" % (number, title)) if entry.get("number_units") else title
            rows.append({"href": rel, "text": text})
        return rows

    sidebar_contents = []
    for entry in sidebar_sections:
        section = str(entry.get("section"))
        if section not in routes:
            continue
        overview = routes[section]
        # A GROUPED sidebar nests a family's pages under one collapsible section (the live family
        # shell); the flat form keeps the 0.2.0 structure byte-for-byte. `overview_label` is what makes
        # the first child read "Overview"; without it the child repeats the section's own name, which
        # is what 0.3.0 emits and must keep emitting.
        if entry.get("grouped"):
            first = str(entry.get("overview_label") or entry.get("label"))
            nested = [{"href": overview, "text": first}]
            if section == "notes" and entry.get("expand_units"):
                nested.extend(_unit_entries(entry))
            elif entry.get("expand_pages"):
                nested.extend({"href": rel, "text": title} for rel, title in pages.get(section, []))
            sidebar_contents.append({"section": str(entry.get("label")),
                                     "href": overview, "contents": nested})
        elif section == "notes":
            sidebar_contents.append({"href": overview, "text": str(entry.get("label"))})
            if entry.get("expand_units"):
                sidebar_contents.extend(_unit_entries(entry))
        else:
            sidebar_contents.append({"href": overview, "text": str(entry.get("label"))})

    render_list = ["index.qmd", "syllabus.qmd"]
    if (pres.get("schedule_page") or {}).get("enabled"):
        render_list.append("schedule.qmd")
    if (pres.get("resources_page") or {}).get("enabled"):
        render_list.append(_render_glob(resources_route))
    # a lab-led course has no notes at all, so no notes glob; every other plan lists its units here
    if unit_pages:
        render_list.append("notes/*.qmd")
    # A lab family renders only when the plan actually declares one; an undeclared family contributes
    # no allow-list entry, so nothing can render out of a directory that was never staged.
    if any(str(e.get("section")) == "labs" for e in sidebar_sections):
        render_list.append(_render_glob(routes["labs"]))
    render_list.append("!_state/")

    resources = ["assets/"]
    if downloads:
        # Student downloads reach the site ONLY as copied resources: no render-list entry covers
        # downloads/, so a downloadable .qmd or .tex is copied byte-for-byte and never rendered.
        resources.append(labs.DOWNLOADS_ROUTE)
    if identity:
        # the responsive hero pair is named explicitly as well, so a renderer that prunes unreferenced
        # resources still carries both widths the srcset offers
        resources += [a["staged_as"] for a in (identity.get("hero_full"), identity.get("hero_responsive"))
                      if a]

    navbar = {"left": navbar_left,
              "background": str((pres.get("navbar") or {}).get("background") or "dark"),
              "pinned": bool((pres.get("navbar") or {}).get("pinned", True))}
    if identity and (pres.get("navbar") or {}).get("show_identity_logo") and identity.get("logo"):
        navbar["logo"] = identity["logo"]["staged_as"]
        navbar["logo-alt"] = identity["logo"]["alt"]

    sidebar = {"style": str((pres.get("sidebar") or {}).get("style") or "floating"),
               "contents": sidebar_contents}
    collapse = (pres.get("sidebar") or {}).get("collapse_level")
    if collapse is not None:
        sidebar["collapse-level"] = int(collapse)

    website = {"title": str(course.get("title"))}
    public_site = resolved_plan.get("public_site") or {}
    if (pres.get("open_graph") or {}).get("emit_when_public_url_recorded") \
            and str(public_site.get("url") or "").strip():
        website["site-url"] = str(public_site["url"]).strip()
        note = " ".join(str(public_site.get("description") or "").split())
        if note:
            website["description"] = note
        website["open-graph"] = True
    website["navbar"] = navbar
    website["sidebar"] = sidebar
    website["page-footer"] = _footer_value(resolved_plan, pres, identity)

    html = {"toc": True}
    page_options = pres.get("page_options") or {}
    # toc_expand (declared only by the student-wording presentations, 2026-09-29): how many heading levels a lesson
    # page's contents rail shows at load; a presentation that does not declare it emits exactly what it always did
    expand = page_options.get("toc_expand")
    if "toc_expand" in page_options and not (isinstance(expand, bool) or (type(expand) is int and 1 <= expand <= 6)):
        _refuse("the site presentation declares page_options.toc_expand %r, which is neither true, false, nor a "
                "heading depth from 1 to 6" % (expand,))
    for source_key, emitted in (("toc_location", "toc-location"),
                                ("toc_expand", "toc-expand"),
                                ("anchor_sections", "anchor-sections"),
                                ("smooth_scroll", "smooth-scroll"),
                                ("link_external_newwindow", "link-external-newwindow")):
        if source_key in page_options:
            html[emitted] = page_options[source_key]
    if "toc" in page_options:
        html["toc"] = page_options["toc"]
    html["html-math-method"] = art.PROFILE_MATH_RENDERING.get(
        str(pres.get("math_rendering") or "mathml_live_text"), "mathml")
    html["css"] = pres["_css_staged_as"]
    html["theme"] = str(pres.get("theme_base") or "cosmo")
    fonts = pres.get("fonts") or {}
    for source_key, emitted in (("size", "fontsize"), ("main", "mainfont"), ("mono", "monofont")):
        value = str(fonts.get(source_key) or "").strip()
        if value:
            html[emitted] = value

    config = {"project": {"type": "website", "output-dir": "_site", "render": render_list,
                          "resources": resources}}
    language = str(pres.get("document_language") or "").strip()
    if language:
        # WCAG 3.1.1: declare the document language for every page rather than relying on the
        # renderer's implicit default.
        config["lang"] = language
    config["website"] = website
    config["format"] = {"html": html}
    config["execute"] = {"enabled": False, "freeze": False, "warning": False, "message": False}
    return _validated_quarto_config(config, allowed_urls=_config_urls(resolved_plan, pres, identity))


# Moved verbatim to scripts/_gch/course_draft/site.py (re-exported at the top of this file).


def _validated_quarto_config(config, allowed_urls=()):
    """Refuse any emitted-config string leaf carrying active Quarto syntax or a line break. YAML
    dumping quotes values safely, but Quarto interprets some of them AGAIN at render time (titles,
    labels, footers) — so the same shell-injection classes are refused before the config is written.

    The configuration is ALSO a student-visible surface: its footer and metadata carry link targets a
    student clicks. Every external destination in it must therefore correspond to the same closed set a
    composed page binds to — the plan's approved sources plus the presentation's and identity's own
    declared links — under the one canonicalization rule. A URL token the admitted inline-link grammar
    cannot account for refuses rather than reaching the rendered footer unmeasured.
    """
    problems = []

    def walk(node, where):
        if isinstance(node, dict):
            for key, value in node.items():
                walk(value, "%s.%s" % (where, key))
        elif isinstance(node, (list, tuple)):
            for index, value in enumerate(node):
                walk(value, "%s[%d]" % (where, index))
        elif isinstance(node, str):
            if "\n" in node or "\r" in node:
                problems.append("%s carries a line break" % where)
            if bundle_check.SHORTCODE_RX.search(node):
                problems.append("%s carries a Quarto shortcode/include directive" % where)
            if bundle_check.HTML_COMMENT_RX.search(node):
                problems.append("%s carries an HTML comment" % where)
            if re.search(r"</?[A-Za-z][A-Za-z0-9:-]*(?:\s|/?>)", node):
                problems.append("%s carries a raw HTML tag" % where)
            if bundle_check.AUTOLINK_RX.search(node):
                problems.append("%s carries an autolink" % where)
            if bundle_check.REFERENCE_USE_RX.search(node) or bundle_check.REFERENCE_DEF_RX.search(node):
                problems.append("%s carries a reference-style link form" % where)
            # Two legitimate shapes: a leaf that IS one bare address (site-url), and a leaf of PROSE
            # carrying inline markdown links (the footer parts). A bare address is measured as one
            # destination; prose is measured by the same conservative parity the pages take, so a
            # link-shaped construct this scanner cannot parse refuses rather than reaching the footer.
            if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://\S+$", node.strip()):
                destinations = [node.strip()]
            else:
                shape_problems, destinations = bundle_check.link_shape_problems(node, label=where)
                problems.extend(shape_problems)
            for destination in destinations:
                if bundle_check.UNSAFE_LINK_RX.match(destination):
                    problems.append("%s carries the unsafe link target %r" % (where, destination))
                elif bundle_check.REMOTE_RX.match(destination):
                    if not destination.lower().startswith("https:"):
                        problems.append("%s carries the non-https remote link %r" % (where, destination))
                    elif not _matches_approved_source(destination, allowed_urls or ()):
                        problems.append("%s links the external destination %r, which neither the "
                                        "approved source posture nor the selected presentation and "
                                        "identity declare" % (where, destination))

    walk(config, "_quarto.yml")
    if problems:
        _refuse("the emitted site configuration is outside the Course Draft-safe grammar:\n  - "
                + "\n  - ".join(problems))
    return config


# Moved verbatim to scripts/_gch/course_draft/site.py (re-exported at the top of this file).


def _landing_sections(resolved_plan, pres, unit_pages, lines):
    """The landing body below the hero — identical for every hero style, so the two heroes differ in
    exactly the identity treatment and nothing else."""
    course = resolved_plan.get("course") or {}
    facts = resolved_plan.get("syllabus_facts") or {}
    for section in (pres.get("landing") or {}).get("sections") or []:
        source = str(section.get("source") or "")
        lines += ["## %s" % section.get("heading"), ""]
        if source == "outcomes":
            lines += ["- %s" % (o or {}).get("outcome") for o in resolved_plan.get("outcomes") or []]
        elif source == "syllabus_facts":
            calendar = facts.get("calendar") or {}
            lines += ["%s meets as %s through %s, %s to %s, across %d units. %s"
                      % (course.get("title"), facts.get("meeting_pattern"), facts.get("term"),
                         calendar.get("start_date"), calendar.get("end_date"),
                         len(resolved_plan.get("units") or []),
                         " ".join(str(resolved_plan.get("constraints") or "").split()))]
        elif source in _OFFERING_LANDING_SOURCES + _REFERENCE_LANDING_SOURCES:
            # the student-wording sources (0.7.0 / 0.2.0 presentations), each only under its own presentation
            wording = _student_wording(pres)
            kind = (wording or {}).get("presentation")
            if source == "offering_summary" and kind == "offering":
                lines += [_offering_summary(resolved_plan, wording)]
            elif source == "reference_statement" and kind == "reference":
                lines += [" ".join(str(wording["statement"]).split())]
            elif source == "reference_organization" and kind == "reference":
                lines += [_reference_organization(resolved_plan, wording)]
            else:
                _refuse("the site presentation names the landing source %r without the student wording it needs"
                        % source)
        elif source == "first_unit_link":
            if unit_pages:
                lines += ["Begin with [%s](%s), then follow the unit list in the sidebar."
                          % (unit_pages[0][1], unit_pages[0][0])]
        elif source == "site_usage_note":
            lines += [labs.usage_note(resolved_plan) if labs.plan_has_labs(resolved_plan) else
                      "Everything you need is on this site, at no cost: unit notes, the syllabus "
                      "summary, the schedule, and supporting resources. The LMS remains authoritative "
                      "for section logistics and graded details."]
        lines += [""]
    return lines


def _image_hero_landing(resolved_plan, pres, unit_pages, identity):
    """The live-family landing: responsive course banner, then a REAL selectable heading and a muted
    human-language subtitle beneath it.

    The course name is large typography inside the banner art, so the page carries the heading as text
    as well — that is what a screen reader announces, what a copy/paste yields, and what a search engine
    indexes. The banner itself is a manifest-bound local asset with required alt text.
    """
    course = resolved_plan.get("course") or {}
    hero = (pres.get("landing") or {}).get("hero") or {}
    full, small = identity.get("hero_full"), identity.get("hero_responsive")
    # The narrow art is the src so a small screen never downloads the wide file; srcset offers the wide
    # one, and sizes tells the browser how much width the banner will actually occupy.
    attrs = ['srcset="%s %dw, %s %dw"' % (small["staged_as"], _hero_width(identity, "hero_responsive"),
                                          full["staged_as"], _hero_width(identity, "hero_full"))]
    if identity.get("hero_sizes"):
        attrs.append('sizes="%s"' % identity["hero_sizes"])
    attrs.append('fig-alt="%s"' % identity.get("hero_alt"))
    attrs.append(".%s" % str(hero.get("image_class") or "course-hero-img"))
    lines = ["![](%s){%s}" % (small["staged_as"], " ".join(attrs)), ""]
    lines += ["# %s {.%s}" % (course.get("title"),
                              str(hero.get("title_class") or "course-landing-title")), ""]
    subtitle_field = str(hero.get("subtitle_source") or "course_intent")
    subtitle = " ".join(str(resolved_plan.get(subtitle_field) or "").split())
    if subtitle:
        lines += ["[%s]{.%s}" % (subtitle, str(hero.get("subtitle_class") or "course-landing-subtitle")),
                  ""]
    _landing_sections(resolved_plan, pres, unit_pages, lines)
    # the ONE compiler-owned metadata block leads the page: full width, no contents rail
    return _landing_front_matter(_landing_metadata(resolved_plan, pres)) \
        + "\n".join(lines).rstrip() + "\n"


def _landing_page(resolved_plan, pres, unit_pages, identity=None):
    hero_style = str(((pres.get("landing") or {}).get("hero") or {}).get("style") or "text_hero")
    if hero_style == "image_hero":
        # An image hero needs an identity to show. Without one the shell falls back rather than
        # inventing artwork or borrowing another course's.
        if identity and identity.get("hero_full") and identity.get("hero_responsive"):
            return _image_hero_landing(resolved_plan, pres, unit_pages, identity)
        fallback = str(((pres.get("landing") or {}).get("hero") or {}).get("fallback_style")
                       or "text_hero")
        if fallback != "text_hero":
            _refuse("the site presentation declares hero fallback_style %r, which this kernel has no "
                    "landing form for" % fallback)
    return _text_hero_landing(resolved_plan, pres, unit_pages)


def _text_hero_landing(resolved_plan, pres, unit_pages):
    course = resolved_plan.get("course") or {}
    facts = resolved_plan.get("syllabus_facts") or {}
    hero = (pres.get("landing") or {}).get("hero") or {}
    # Every hero parameter the profile declares is CONSUMED here: the title lives inside the hero
    # block when the profile says to show it, the tagline comes from the named source and carries the
    # class the stylesheet targets, and the fact row lists exactly the facts the profile names.
    tagline_sources = {"course_intent": resolved_plan.get("course_intent"),
                       "audience": resolved_plan.get("audience"),
                       "constraints": resolved_plan.get("constraints")}
    tagline_key = str(hero.get("tagline_source") or "course_intent")
    if tagline_key not in tagline_sources:
        _refuse("the site presentation names hero tagline_source %r, which the plan has no field for"
                % tagline_key)
    wording = _student_wording(pres)
    if wording:
        # the student-wording presentations word each fact (a reference offers no term-bearing one at all)
        facts_available = _worded_facts(resolved_plan, wording)
    else:
        facts_available = {"credits": "%s credits" % course.get("credits"),
                           "delivery_mode": str(course.get("delivery_mode")),
                           "term": str(facts.get("term")),
                           "meeting_pattern": str(facts.get("meeting_pattern")),
                           "unit_count": "%d units" % len(resolved_plan.get("units") or [])}
    fact_row = []
    for key in (hero.get("fact_row") or []):
        if str(key) not in facts_available:
            _refuse("the site presentation names hero fact %r, which the plan has no field for" % key)
        fact_row.append(facts_available[str(key)])
    lines = ["::: {.%s}" % str(hero.get("container_class") or "course-hero"), ""]
    if hero.get("show_title", True):
        lines += ["# %s" % course.get("title"), ""]
    lines += ["[%s]{.course-hero-tagline}" % " ".join(str(tagline_sources[tagline_key] or "").split()),
              "", ":::", ""]
    if fact_row:
        lines += ["::: {.course-fact-row}", " · ".join(fact_row), ":::", ""]
    _landing_sections(resolved_plan, pres, unit_pages, lines)
    return "\n".join(lines).rstrip() + "\n"


# Moved verbatim to scripts/_gch/course_draft/site.py (re-exported at the top of this file).


def _syllabus_page(resolved_plan, pres=None):
    course = resolved_plan.get("course") or {}
    posture = resolved_plan.get("source_posture") or {}
    wording = _student_wording(pres)
    if wording and wording["presentation"] == "reference":
        # a reference names no meeting pattern, and says what it is where the offering's logistics would be
        identity = "%s (%s) — %s." % (course.get("title"), course.get("course_id"),
                                      _count_phrase(course.get("credits"), "credit"))
        logistics = " ".join(str(wording["statement"]).split())
    elif wording:
        # an offering names no contact pattern either (one site can serve several sections, each meeting on its own
        # days and times), and says where a student's own section's meeting days and times are
        identity = "%s (%s) — %s." % (course.get("title"), course.get("course_id"),
                                      _count_phrase(course.get("credits"), "credit"))
        logistics = ("This is a draft site. %s The LMS remains authoritative for section logistics and graded "
                     "details." % " ".join(str(wording["section_meetings"]).split()))
    else:
        identity = "%s (%s) — %s credits, %s." % (course.get("title"), course.get("course_id"),
                                                  course.get("credits"), course.get("contact_pattern"))
        logistics = ("This is a draft site. The LMS remains authoritative for section logistics and graded "
                     "details.")
    lines = ["# Syllabus summary", "",
             "## Course identity", "",
             identity, "",
             "## Purpose", "", " ".join(str(resolved_plan.get("course_intent") or "").split()), "",
             "## Outcomes overview", ""]
    lines += ["- %s" % (o or {}).get("outcome") for o in resolved_plan.get("outcomes") or []]
    lines += ["", "## Materials and access", "",
              "All course materials are provided on this site at no cost. Open sources in support:", ""]
    lines += _public_source_lines(posture, wording)
    lines += ["", "## Logistics", "", logistics]
    return "\n".join(lines) + "\n"


def _schedule_page(resolved_plan, pres):
    facts = resolved_plan.get("syllabus_facts") or {}
    calendar = facts.get("calendar") or {}
    lead = _schedule_lead(resolved_plan, pres)
    lines = ["# %s" % ((pres.get("schedule_page") or {}).get("heading") or "Schedule"), "",
             lead if lead is not None else
             "Term %s: %s through %s." % (facts.get("term"), calendar.get("start_date"),
                                          calendar.get("end_date")), "",
             "| Unit | Topic focus |", "|------|-------------|"]
    for unit in resolved_plan.get("units") or []:
        lines.append("| [%s](notes/%s.qmd) | %s |" % (unit.get("title"), unit.get("unit_id"),
                                                      ", ".join(str(t) for t in unit.get("topics") or [])))
    lines += ["", str((pres.get("schedule_page") or {}).get("logistics_note") or "")]
    return "\n".join(lines) + "\n"


def _resources_page(resolved_plan, pres):
    posture = resolved_plan.get("source_posture") or {}
    lines = ["# %s" % ((pres.get("resources_page") or {}).get("heading") or "Resources"), "",
             "The course site is the primary source of truth for this course, at no cost to students. "
             "These open sources support and extend it:", ""]
    lines += _public_source_lines(posture, _student_wording(pres))
    note = str(posture.get("supplements_note") or "").strip()
    if note:
        lines += ["", " ".join(note.split())]
    return "\n".join(lines) + "\n"


# =====================================================================================================
# STUDENT WORDING — the offering and reference presentations (CURR-COURSE-DRAFT-PRESENTATION-V01-001)
# =====================================================================================================
# Moved verbatim to scripts/_gch/course_draft/student_wording.py (re-exported at the top of this file).


def _schedule_lead(resolved_plan, pres):
    """The schedule page's first line in the presentation's own wording, or None for a presentation declaring none
    (whose schedule keeps the line it always had)."""
    wording = _student_wording(pres)
    if not wording:
        return None
    if wording["presentation"] == "reference":
        return " ".join(str(wording["schedule_lead"]).split())
    start, end = _plan_dates(resolved_plan)
    facts = resolved_plan.get("syllabus_facts") or {}
    return " ".join(str(wording["schedule_lead"]).split()).format(
        term=str(facts.get("term")), dates=_human_date_range(start, end),
        section_meetings=" ".join(str(wording["section_meetings"]).split()))


# Moved verbatim to scripts/_gch/course_draft/student_wording.py (re-exported at the top of this file).


def _offering_guard(resolved_plan, pres):
    """The composition guard of an offering (the plan's meeting and contact patterns, as exact needles), or None for
    every other presentation."""
    wording = _student_wording(pres)
    if not wording or wording["presentation"] != "offering":
        return None
    return _meeting_needles(resolved_plan)


# Moved verbatim to scripts/_gch/course_draft/student_wording.py (re-exported at the top of this file).


def _reference_guard(resolved_plan, pres):
    """The composition guard of a course reference, or None for every other presentation."""
    wording = _student_wording(pres)
    if not wording or wording["presentation"] != "reference":
        return None
    return _reference_needles(resolved_plan)


# Moved verbatim to scripts/_gch/course_draft/student_wording.py (re-exported at the top of this file).


def _scan_shell_text(text, rel, approved_source_urls=(), allowed_images=(),
                     allowed_front_matter=""):
    """The Course Draft-safe grammar for GENERATED SHELL pages — the same active-syntax classes the
    bundle grammar refuses for authored pages, applied before Quarto ever sees a composed file.

    Refused: YAML front matter (BOM-prefixed included), Quarto shortcodes/includes, HTML comments,
    executable (brace-form) cells and execution-enabling cell options, reference-style links/images and
    their definitions, autolinks, every image EXCEPT the identity artwork the resolved plan pinned
    (passed in as allowed_images, each needing bounded alt text), line-anchored
    Quarto directive keys (the multiline-injection shapes: include/filters/metadata-files/…), raw HTML,
    and link targets that leave the draft tree. A clean shell is plain markdown structure, spans, div
    fences, and bounded relative or https links.
    """
    problems = []
    body = str(text or "")
    stripped = body.lstrip("﻿")
    if stripped.startswith("---\n") or stripped.startswith("---\r\n"):
        # The ONE admitted front matter is the block THIS kernel composed for THIS page, byte for
        # byte. Equality is the whole rule: an extra key, a changed value, a tag, an include, an
        # executable option, or any injected YAML cannot survive it, because none of them is the
        # expected bytes. A page the kernel composed no metadata for admits none at all.
        if not allowed_front_matter or not stripped.startswith(allowed_front_matter):
            problems.append("carries YAML front matter that is not the compiler-owned landing "
                            "metadata this page composes")
        elif stripped[len(allowed_front_matter):].lstrip("\n").startswith("---"):
            problems.append("carries a second YAML document marker after the landing metadata")
    if bundle_check.SHORTCODE_RX.search(body):
        problems.append("carries a Quarto shortcode/include directive")
    if bundle_check.HTML_COMMENT_RX.search(body):
        problems.append("carries an HTML comment")
    if bundle_check.EXEC_CELL_RX.search(body):
        problems.append("carries an executable (brace-form) code cell")
    if bundle_check.EXEC_OPTION_RX.search(body):
        problems.append("carries an execution-enabling cell option")
    if bundle_check.REFERENCE_USE_RX.search(body) or bundle_check.REFERENCE_DEF_RX.search(body):
        problems.append("carries a reference-style link or image, whose target Pandoc would resolve "
                        "at render time unmeasured")
    autolink = bundle_check.AUTOLINK_RX.search(body)
    if autolink:
        problems.append("carries an autolink %r" % autolink.group(0))
    # A composed shell page embeds NOTHING except the identity artwork the resolved plan pinned: each
    # image must be one of the exact staged destinations passed in, and must carry bounded alt text.
    # Everything else — a remote embed, an unpinned local file, a pinned file with no alt text — is
    # refused here, before Quarto ever sees the page.
    allowed = set(allowed_images or ())
    for image in bundle_check.IMAGE_RX.finditer(body):
        target = image.group(2).strip()
        attrs = image.group(3) or ""
        if target not in allowed:
            problems.append("embeds %r, which is not one of the identity assets this plan pinned (%s) "
                            "— a composed shell page embeds nothing else"
                            % (target, sorted(allowed) or "none"))
            continue
        alt = re.search(r'fig-alt="([^"\r\n]{%d,%d})"' % (IDENTITY_ALT_MIN, IDENTITY_ALT_MAX), attrs)
        if not alt:
            problems.append("embeds %r with no bounded fig-alt text" % target)
        for extra in re.finditer(r'(srcset|sizes)="([^"\r\n]*)"', attrs):
            for token in re.finditer(r"(?i)(?<![\w.-])[a-z][a-z0-9+.-]*://", extra.group(2)):
                problems.append("embeds %r whose %s attribute carries the remote token %r"
                                % (target, extra.group(1), token.group(0)))
            if extra.group(1) == "srcset":
                for candidate in extra.group(2).split(","):
                    source = candidate.strip().split(" ")[0]
                    if source and source not in allowed:
                        problems.append("embeds %r whose srcset offers %r, which this plan did not pin"
                                        % (target, source))
    # CASE-SENSITIVE: Pandoc and Quarto read these keys in lowercase only, so "Include: goggles" in a page's prose is
    # an ordinary sentence and not a directive; a real `include:` or `filters:` key still refuses (CD65).
    directive = re.search(r"(?m)^\s*(?:include(?:-(?:before|after)-body|-(?:in-header))?|filters?|"
                          r"lua[-_]?filter|metadata[-_]?files?|resource[-_]?path|bibliography|csl|"
                          r"citation-abbreviations)\s*:", body)
    if directive:
        problems.append("carries a line-anchored Quarto directive key %r (multiline field injection)"
                        % directive.group(0).strip())
    # the same conservative parity the authored pages take: nothing link-shaped may escape the scan
    shape_problems, destinations = bundle_check.link_shape_problems(body, label="shell")
    problems.extend(p.split("shell: ", 1)[-1] for p in shape_problems)
    for target in destinations:
        if bundle_check.UNSAFE_LINK_RX.match(target):
            problems.append("link target %r is unsafe" % target)
        elif bundle_check.REMOTE_RX.match(target):
            if not target.lower().startswith("https:"):
                problems.append("remote link %r is not https" % target)
            elif not _matches_approved_source(target, approved_source_urls or ()):
                problems.append("links the external source %r, which the approved source posture "
                                "does not declare — a composed page shows only sources the plan "
                                "approves" % target)
        elif target.startswith("/") or target.startswith("\\") or re.match(r"^[A-Za-z]:", target) \
                or ".." in [p for p in target.replace("\\", "/").split("/") if p]:
            problems.append("link target %r leaves the draft tree" % target)
    return ["composed shell page %s: %s" % (rel, p) for p in problems]


def _refuse_unsafe_public_text(text, rel, forbidden_names=(), approved_source_urls=(),
                               allowed_images=(), allowed_front_matter="", guard=None, meetings=None,
                               topic_titles=()):
    """Every composed public page passes the shell grammar, private-content, markup, and governance
    scans first — the same refusal posture the bundle grammar gives authored pages, including the
    approved-source binding on every external destination. Under a course reference (`guard`), the page
    also names no term, term date, or meeting pattern; under an offering (`meetings`), no meeting pattern
    or contact pattern."""
    from _key_free_draft_safety import normalize_visible_text, unsafe_visible_markup_match
    shell = _scan_shell_text(text, rel, approved_source_urls=approved_source_urls,
                             allowed_images=allowed_images,
                             allowed_front_matter=allowed_front_matter)
    if shell:
        _refuse("the composed shell page is outside the Course Draft-safe grammar:\n  - "
                + "\n  - ".join(shell))
    if guard:
        leaks = _reference_surface_problems(text, rel, guard)
        if leaks:
            _refuse("the composed page would print what a course reference keeps off student pages:\n  - "
                    + "\n  - ".join(leaks))
    if meetings:
        leaks = _offering_surface_problems(text, rel, meetings)
        if leaks:
            _refuse("the composed page would print one section's meeting details, which an offering keeps off "
                    "student pages:\n  - " + "\n  - ".join(leaks))
    private = art.private_value_match(normalize_visible_text(text), topic_titles)
    if private:
        _refuse("composed public page carries forbidden private/graded content %r: %s"
                % (private.group(0), rel))
    markup = unsafe_visible_markup_match(bundle_check.IMAGE_RX.sub("", text))
    if markup:
        _refuse("composed public page carries unsupported raw markup %r: %s" % (markup.group(0), rel))
    hits = sep_check.scan_text(text, forbidden_names=forbidden_names)
    if hits:
        _refuse("composed public page carries machine/governance vocabulary %s: %s" % (hits[:2], rel))


def _write_public_text(text, path, rel, forbidden_names=(), approved_source_urls=(),
                       allowed_images=(), allowed_front_matter="", guard=None, meetings=None, topic_titles=()):
    """Write one composed public page once it passes the scans above."""
    _refuse_unsafe_public_text(text, rel, forbidden_names, approved_source_urls, allowed_images,
                               allowed_front_matter, guard, meetings, topic_titles)
    art.write_text(text, Path(path))


def _shell_pages(resolved_plan, pres, identity=None):
    """Every public page the kernel composes from the plan alone, in the order draft-produce writes them: (route,
    text, the scan arguments only that page needs). draft-plan scans this same list before anyone is asked to
    approve (_refuse_unpublishable_plan), so a page added here is checked at both steps."""
    has_labs = labs.plan_has_labs(resolved_plan)
    unit_pages = labs.notes_unit_pages(resolved_plan) if has_labs else \
        [("notes/%s.qmd" % (u or {}).get("unit_id"), str((u or {}).get("title")))
         for u in resolved_plan.get("units") or []]
    yield ("index.qmd",
           _landing_page(resolved_plan, pres, labs.start_pages(resolved_plan) if has_labs else unit_pages,
                         identity=identity),
           {"allowed_images": [a["staged_as"] for a in ((identity or {}).get("_files") or [])],
            "allowed_front_matter": _landing_front_matter(_landing_metadata(resolved_plan, pres))})
    yield "syllabus.qmd", _syllabus_page(resolved_plan, pres), {}
    if (pres.get("schedule_page") or {}).get("enabled"):
        yield ("schedule.qmd", labs.schedule_page(resolved_plan, pres) if has_labs
               else _schedule_page(resolved_plan, pres), {})
    if (pres.get("resources_page") or {}).get("enabled"):
        # The route is the PROFILE's to choose: root-level resources.qmd for 0.2.0/0.3.0, or
        # resources/index.qmd for a profile that puts every public family in its own directory.
        yield _resources_route(pres), _resources_page(resolved_plan, pres), {}
    if not has_labs:
        yield "notes/index.qmd", _notes_index(resolved_plan), {}
    else:
        # a lab-led course has no notes, so no notes index and no empty notes scaffold
        if unit_pages:
            yield "notes/index.qmd", labs.notes_index_page(resolved_plan), {}
        yield labs.LABS_INDEX, labs.labs_index_page(resolved_plan), {}


def _topic_titles(resolved_plan):
    """The titles the plan gives its units and labs: the only words art.private_value_match may set aside."""
    rows = list(resolved_plan.get("units") or []) \
        + list((resolved_plan.get("instructional_labs") or {}).get("labs") or [])
    return tuple(str((row or {}).get("title") or "") for row in rows)


def _plan_fields_at_fault(resolved_plan, page):
    """The plan fields printed on one refused page whose own words the private-content or governance scan
    refuses, each with the words: ["constraints ('due date')"]."""
    from _key_free_draft_safety import normalize_visible_text
    printed, out = " ".join(normalize_visible_text(page).split()), []
    for value, what, _in_table in _printed_plan_fields(resolved_plan) + labs.printed_plan_fields(resolved_plan):
        visible = " ".join(normalize_visible_text(value).split())
        if not visible or visible not in printed:
            continue
        private = art.private_value_match(visible, _topic_titles(resolved_plan))
        found = private.group(0) if private else next((m for _what, m in sep_check.scan_text(value)), None)
        if found:
            out.append("%s (%r)" % (what, found))
    return out


def _refuse_unpublishable_plan(resolved_plan, base):
    """draft-plan's look ahead: compose in memory every page the plan alone determines and hold each to the scans
    draft-produce applies before writing it, so nobody is asked to approve a plan production would then refuse.
    Writes nothing. Two things can only be checked at production: the approver's own name on a page (nobody has
    approved yet) and the authored pages."""
    index = _profile_index(base)
    site = resolved_plan["site_presentation"]
    _site_path, site_record, _site_sha = _resolve_pin(index, site["profile"], site["version"], "site_presentation")
    pres = _presentation(site_record, base)
    identity, chosen = None, resolved_plan.get("presentation_identity") or {}
    if chosen.get("profile"):
        _ident_path, identity_record, _ident_sha = _resolve_pin(index, chosen["profile"], chosen.get("version"),
                                                                "presentation_identity")
        identity = _identity(identity_record, base)
    common = {"approved_source_urls": _config_urls(resolved_plan, pres, identity),
              "guard": _reference_guard(resolved_plan, pres), "meetings": _offering_guard(resolved_plan, pres),
              "topic_titles": _topic_titles(resolved_plan)}
    refused, fields = [], []
    for route, text, scan in _shell_pages(resolved_plan, pres, identity=identity):
        try:
            _refuse_unsafe_public_text(text, route, **common, **scan)
        except art.AuthoringRuntimeError as exc:
            refused.append(str(exc))
            fields += [f for f in _plan_fields_at_fault(resolved_plan, text) if f not in fields]
    if refused:
        place = ("in a new revision of the saved syllabus reading, then derive the plan again"
                 if resolved_plan.get("offering_binding") else "in the plan")
        _refuse("the site's public pages may not print some of this plan's words, so nothing was written and there "
                "is nothing to approve yet:\n  - " + "\n  - ".join(refused)
                + ("\nReword %s %s." % (", ".join(fields), place) if fields else "")
                + "\nA public page may say that graded work stays off the site, without naming due dates, points, "
                  "rubrics or answer keys.")


# =====================================================================================================
# TARGET MEASUREMENT
# =====================================================================================================
def resolve_target(resolved_plan, approval, base=None):
    base = base or ROOT
    declared = str(approval.get("target_root") or "").strip()
    raw = declared.replace("\\", "/")
    if ".." in [p for p in raw.split("/") if p]:
        _refuse("target_root contains a traversal segment: %s" % declared)
    # A Windows DRIVE-RELATIVE path ("C:draft") is neither absolute nor safely joinable: joining it
    # would silently resolve against another drive's current directory, so the path the human approved
    # would name a place nobody chose. Refused rather than normalized.
    if re.match(r"^[A-Za-z]:(?![/\\])", raw):
        _refuse("target_root %r is drive-relative; give an absolute path or one relative to this "
                "repository, so the approved place is the place that gets written" % declared)
    if raw.startswith("//"):
        _refuse("target_root %r is a UNC path; a Course Draft is a LOCAL draft" % declared)
    target_abs = os.path.abspath(raw if os.path.isabs(raw) else os.path.join(base, raw))
    for anc in _adg._ancestors(target_abs):
        if os.path.exists(anc) and _adg._link_like(anc) and os.path.realpath(anc) != anc:
            _refuse("target_root reaches its destination through a symlink/junction at %s" % anc)
    real = os.path.realpath(target_abs)
    if os.path.normcase(real) != os.path.normcase(target_abs):
        _refuse("target_root %s resolves to a different real path %s" % (target_abs, real))
    if art._unsafe_authoring_target(Path(real)):
        _refuse("target_root %s names a publication, render-output, LMS, or private-production surface "
                "segment" % real)
    # The marker scan runs over the PARENT lineage: once the approved run has staged the draft, the
    # target legitimately IS a course tree (its own _quarto.yml and _site are the run's output), and a
    # false refusal there would block the idempotent recognition and rerender the approval covers. A
    # foreign tree already AT the target is caught separately — it fails the receipt/history match and
    # refuses without deleting anything.
    markers = art._public_project_markers_in_lineage(Path(real).parent)
    if markers:
        _refuse("target_root %s sits inside a public course/site tree (%s)" % (real, ", ".join(markers[:3])))
    if art._paths_overlap(Path(real), Path(base)):
        _refuse("target_root %s overlaps this repository — a draft is confined to its own approved root"
                % real)
    return real


# =====================================================================================================
# THE OPERATION — plan + approval + bundle -> staged draft, validated, promoted atomically + preview
# =====================================================================================================
def _verify_world(plan_path, approval_path, bundle_path, input_root, base):
    """The COMPLETE approved-world measurement from fresh reads: plan (re-resolved against syllabus,
    decision record, and digest-bound profile records), approval (with its summary by digest via
    summary_ref), bundle (every page and asset re-read and re-hashed), presentation (CSS by digest),
    and target lineage. Called once cheaply before the lock to fail fast, and AGAIN under the
    per-approval lock — the locked measurement is the only one the run trusts."""
    plan_file = art._resolve_under(input_root, plan_path, "plan path", must_exist=True)
    approval_file = art._resolve_under(input_root, approval_path, "approval path", must_exist=True)
    bundle_file = art._resolve_under(input_root, bundle_path, "bundle path", must_exist=True)

    resolved_plan = load_plan(str(plan_file))
    shape = plan_check.validate_plan({k: v for k, v in resolved_plan.items()
                                      if not str(k).startswith("_")})
    if shape:
        _refuse("the plan does not validate:\n  - " + "\n  - ".join(shape))
    reresolved = resolve_plan(resolved_plan, str(input_root), root=base)
    if plan_digest(reresolved) != plan_digest(resolved_plan):
        _refuse("MATERIAL DRIFT: re-resolving the plan against the world (syllabus, standing defaults, "
                "decision record, profile records, baseline, exceptions) no longer reproduces the plan "
                "as approved — a revised plan and fresh approval are required")
    if list(resolved_plan.get("unresolved_blockers") or []):
        _refuse("the plan carries unresolved blockers and authorizes no production")

    approval = load_approval(str(approval_file))
    summary_ref = str(approval.get("summary_ref") or "")
    # The summary name is DERIVED from the approved plan's own digest, never accepted from the
    # approval by shape alone — so an approval can never be honored against the digest-scoped
    # summary of a DIFFERENT plan.
    expected_summary = "approval_summary.%s.md" % plan_digest(resolved_plan)[:12]
    summary_path = str(plan_file.parent / expected_summary) if summary_ref == expected_summary \
        else None
    problems = approval_problems(approval, resolved_plan, summary_path=summary_path,
                                 plan_filename=plan_file.name)
    if summary_path is None:
        problems.append("the approval's summary_ref %r is not this plan's own digest-scoped summary "
                        "%r — the approval binds the exact summary composed for the plan it approves"
                        % (summary_ref, expected_summary))
    if problems:
        _refuse("the approval does not authorize this run:\n  - " + "\n  - ".join(problems))
    forbidden_names = (str(approval.get("approved_by") or ""), str(approval.get("recorded_by") or ""))

    bundle = load_bundle(str(bundle_file))
    # The bundle names its plan by FILE as well as by canonical digest: a bundle authored against
    # another resolved-plan artifact — even one with an identical digest under a different name —
    # stages nothing here. The reference and the artifact must be the same file.
    if str(bundle.get("plan_ref") or "") != plan_file.name:
        _refuse("the bundle's plan_ref names %r and the resolved plan in use is %r — a bundle "
                "authored for another resolved-plan artifact stages nothing under this approval"
                % (bundle.get("plan_ref"), plan_file.name))
    lab_report = {}
    problems, advisories, measurements = bundle_problems(bundle, resolved_plan, str(input_root),
                                                         forbidden_names=forbidden_names,
                                                         lab_report=lab_report)
    if problems:
        _refuse("the bundle does not verify against the approved plan (nothing was staged; repair and "
                "retry under the same approval):\n  - " + "\n  - ".join(problems))

    index = _profile_index(base)
    _site_path, site_record, _site_sha = _resolve_pin(
        index, resolved_plan["site_presentation"]["profile"],
        resolved_plan["site_presentation"]["version"], "site_presentation")
    _bl_path, baseline_record, _bl_sha = _resolve_pin(
        index, resolved_plan["instructional_baseline"]["profile"],
        resolved_plan["instructional_baseline"]["version"], "instructional_baseline")
    pres = _presentation(site_record, base)
    target = resolve_target(resolved_plan, approval, base)
    if art._paths_overlap(Path(input_root), Path(target)):
        _refuse("the approved target root must be disjoint from input_root")
    # THE CANONICAL AUTHORITY SOURCE: where the live decision actually lives. Bound into the receipt
    # at production so a rerender cannot later be pointed at a COPY of the packet — a stale clone
    # that still says "approved" after the canonical record was revoked authorizes nothing.
    authority_source = {
        "input_root": os.path.abspath(str(input_root)).replace("\\", "/"),
        "approval_ref": approval_file.name,
        "plan_ref": plan_file.name,
        "summary_ref": os.path.basename(summary_path) if summary_path else None,
    }
    return {"plan_file": plan_file, "approval_file": approval_file, "bundle_file": bundle_file,
            "resolved_plan": resolved_plan, "approval": approval, "bundle": bundle,
            "advisories": advisories, "measurements": measurements, "site_record": site_record,
            "baseline_record": baseline_record, "pres": pres, "target": target,
            "forbidden_names": forbidden_names, "authority_source": authority_source,
            "lab_measurements": lab_report.get("measurements") or []}


def _staging_path(target):
    return os.path.join(os.path.dirname(target), "." + os.path.basename(target) + STAGING_SUFFIX)


def _previous_path(target):
    return os.path.join(os.path.dirname(target), "." + os.path.basename(target) + PREVIOUS_SUFFIX)


def _force_tree_writable(root):
    if not os.path.isdir(root):
        return
    with contextlib.suppress(OSError):
        os.chmod(root, 0o700)
    for dirpath, dirnames, filenames in os.walk(root):
        for name in dirnames + filenames:
            with contextlib.suppress(OSError):
                os.chmod(os.path.join(dirpath, name), 0o700)


def _remove_own_tree(root):
    _force_tree_writable(root)
    shutil.rmtree(root, ignore_errors=True)


# =====================================================================================================
# THE READONLY-AWARE MOVE (CURR-STUDIO-THREE-STEPS-V01-001, Matt Hester's T4 and TS7): the assessment kernel's reviewed
# pattern (_assessment_draft._move_governed_tree, cases AD55), adapted for the two moves of a tree an earlier run made:
# a revision's earlier draft, and a rerender's earlier preview. Production's recovery (_restore_displaced_previous,
# which already makes the displaced tree writable) and the first production's promotion are unchanged.
# =====================================================================================================
_WINDOWS_ATTRIBUTES = os.name == "nt"


def _root_readonly(path):
    """Whether ONE directory root carries the Windows ReadOnly attribute. False on a platform whose stat result has no
    st_file_attributes: there is no such attribute to observe there, so nothing downstream ever repairs one."""
    try:
        attributes = os.stat(path).st_file_attributes
    except (OSError, AttributeError):
        return False
    return bool(attributes & stat.FILE_ATTRIBUTE_READONLY)


def _set_root_readonly(path, value, what):
    """Set or clear the ReadOnly attribute on ONE directory root (never a child, never recursively, never a parent)
    through os.chmod alone, which on Windows maps onto exactly this attribute, and verify that the change took. One
    that does not take is a named refusal, never a silent divergence. The mode passed is the root's OWN mode with only
    the owner-write bit changed (Windows reads nothing else from it; elsewhere a bare S_IREAD/S_IWRITE would also strip
    a directory's read and search bits)."""
    try:
        mode = os.stat(path).st_mode
        os.chmod(path, (mode & ~stat.S_IWRITE) if value else (mode | stat.S_IWRITE))
    except OSError as exc:
        _refuse("%s: could not %s the ReadOnly attribute on %s: %s"
                % (what, "put back" if value else "clear", path, exc))
    if _root_readonly(path) != value:
        _refuse("%s: the ReadOnly attribute on %s did not %s; nothing proceeds on an unverified attribute state"
                % (what, path, "come back" if value else "clear"))


def _move_owned_tree(source, destination, what):
    """Move ONE tree this kernel owns at this moment, by the same single os.replace as before, with the assessment
    kernel's bounded ReadOnly repair on Windows. Its callers name only the kernel's own fixed positions: a revision's
    standing draft and its sibling displaced path, or a draft's `_site` and its private `_state/course_draft/
    previous-site`. Unlike the assessment kernel's seam it does not require sibling positions, because the preview's
    displaced path lies inside the draft's private state.

    The Google Drive mirror stamps the Windows ReadOnly attribute onto folders it syncs, and on such a root the rename
    fails with a PermissionError (WinError 5). On Windows only, and only for that failure on a root that carries the
    attribute: a link-like source refuses before any attribute is touched; ONLY the source root's ReadOnly bit is
    cleared and verified (no child, no parent, no recursion, no shell); the identical rename is retried exactly once;
    and a retry that still fails puts the attribute back, verified, and refuses by name, so the caller's existing
    rollback runs as before. Everything else is exactly as before: a first rename that succeeds returns at once, and
    any other error (a permission error on a root without the attribute, any error off Windows) is raised unchanged.
    It never deletes.

    Returns {"readonly_cleared": bool}, so that a caller whose tree comes back to rest where it stays (a rollback)
    puts the attribute back (_put_readonly_back). A tree the operation then discards needs nothing back."""
    try:
        os.replace(source, destination)
        return {"readonly_cleared": False}
    except PermissionError as exc:
        first_error = exc
        if not (_WINDOWS_ATTRIBUTES and _root_readonly(source)):
            raise
    if art._is_link_like(Path(source)):
        _refuse("%s: the tree %s is link-backed; nothing link-backed is attribute-changed or moved, and a human "
                "inspects it" % (what, source))
    _set_root_readonly(source, False, what)
    try:
        os.replace(source, destination)
        return {"readonly_cleared": True}
    except OSError as retry_error:
        put_back = None
        try:
            os.chmod(source, os.stat(source).st_mode & ~stat.S_IWRITE)  # the owner-write bit alone (_set_root_readonly)
        except OSError as restore_exc:
            put_back = str(restore_exc)
        if put_back is None and not _root_readonly(source):
            put_back = "the attribute change did not take"
        if put_back is not None:
            _refuse("%s: moving %s to %s failed (%s), failed again after clearing the root's ReadOnly attribute "
                    "(%s), and the attribute could not be put back (%s); the tree remains at %s with its ReadOnly "
                    "attribute CLEARED - STOP AND FLAG, a human restores it"
                    % (what, source, destination, first_error, retry_error, put_back, source))
        _refuse("%s: moving %s to %s failed (%s) and was retried once after clearing the root's ReadOnly attribute, "
                "and the retry also failed (%s); the attribute was put back and the tree remains at %s"
                % (what, source, destination, first_error, retry_error, source))


def _put_readonly_back(path, move, what):
    """Once a moved tree is at rest where it stays (back at its own position after a rollback), put back the ReadOnly
    attribute its move cleared, verified. Nothing to do when the move cleared nothing."""
    if move and move.get("readonly_cleared") and os.path.isdir(path) and not _root_readonly(path):
        _set_root_readonly(path, True, what)


def _write_staging_marker(staging, approval, stamp):
    marker = {"schema_type": STAGING_MARKER_SCHEMA,
              "approval_id": approval.get("approval_id"),
              "plan_digest": approval.get("plan_digest"),
              "pid": os.getpid(),
              "started": stamp,
              "meaning": "an owned Course Draft staging directory; a stale one whose marker names the "
                         "same approval is reclaimed by the next run, and an unowned directory at this "
                         "path refuses — it is somebody's work"}
    art.dump_yaml(marker, Path(staging).joinpath(*STAGING_MARKER_REL.split("/")))


def _reclaim_staging(staging, approval):
    """Remove a STALE staging directory this approval demonstrably owns; refuse anything else.
    The COMPLETE tree is swept for symlinks/junctions/reparse points BEFORE its marker is read —
    nothing outside the tree may be read through a planted link, and a linked tree is never removed."""
    if not os.path.lexists(staging):
        return
    if art._is_link_like(Path(staging)):
        _refuse("the staging path %s is a symlink or junction — refused for human inspection" % staging)
    art._assert_no_symlinks(Path(staging), "stale staging directory")
    marker_path = os.path.join(staging, *STAGING_MARKER_REL.split("/"))
    marker = {}
    if os.path.isfile(marker_path):
        with contextlib.suppress(OSError, yaml.YAMLError):
            with io.open(marker_path, encoding="utf-8") as fh:
                marker = yaml.safe_load(fh) or {}
    if not isinstance(marker, dict) \
            or marker.get("schema_type") != STAGING_MARKER_SCHEMA \
            or str(marker.get("approval_id") or "") != str(approval.get("approval_id") or ""):
        _refuse("a directory already stands at the staging path %s and does not carry this approval's "
                "staging marker — it is somebody's work; nothing is deleted, and a human inspects it"
                % staging)
    _remove_own_tree(staging)
    if os.path.exists(staging):
        _refuse("the stale owned staging directory at %s could not be fully removed (a file may be "
                "held open); remove it and retry" % staging)


def _reclaim_previous(previous, approval, base):
    """Remove a displaced previous tree this approval DEMONSTRABLY owns: its receipt must hash to a
    receipt one of this approval's recorded produced events actually recorded — never a
    schema-and-name match alone, which anything could counterfeit. Anything else refuses. The
    COMPLETE tree is swept for symlinks/junctions/reparse points BEFORE its receipt is read."""
    if not os.path.lexists(previous):
        return
    if art._is_link_like(Path(previous)):
        _refuse("the displaced-tree path %s is a symlink or junction — refused for human inspection"
                % previous)
    art._assert_no_symlinks(Path(previous), "displaced previous tree")
    receipt_path = os.path.join(previous, *RECEIPT_REL.split("/"))
    owned = False
    if os.path.isfile(receipt_path):
        _path, record = load_ledger(approval, base)
        findings = verify_ledger(record, approval)
        if not findings:
            recorded_hashes = {str(e.get("receipt_sha256") or "") for e in record.get("events") or []
                               if e.get("event") == E_PRODUCED}
            owned = file_digest(receipt_path) in recorded_hashes
    if not owned:
        _refuse("a directory already stands at the displaced-tree path %s and its receipt does not "
                "hash to any receipt this approval's history recorded — it is somebody's work; "
                "nothing is deleted" % previous)
    _remove_own_tree(previous)
    if os.path.exists(previous):
        _refuse("the displaced previous tree at %s could not be fully removed; remove it and retry"
                % previous)


def _restore_displaced_previous(target, approval, base):
    """Deterministic recovery for a revision interrupted between its two moves: if the target is gone
    and the sibling previous path holds THIS approval's current produced tree (receipt hash matching
    the last produced event), move it back."""
    previous = _previous_path(target)
    if os.path.isdir(target) or not os.path.isdir(previous):
        return False
    if art._is_link_like(Path(previous)):
        _refuse("the displaced-tree path %s is a symlink or junction — refused for human inspection"
                % previous)
    art._assert_no_symlinks(Path(previous), "displaced previous tree")
    prior = produced_event(approval, base)
    if prior is None:
        return False
    receipt_path = os.path.join(previous, *RECEIPT_REL.split("/"))
    if not os.path.isfile(receipt_path) \
            or file_digest(receipt_path) != str(prior.get("receipt_sha256") or ""):
        _refuse("a displaced tree stands at %s but does not verify as this approval's current draft — "
                "nothing is moved or deleted; a human inspects it" % previous)
    _force_tree_writable(previous)
    os.replace(previous, target)
    return True


def _try_terminal_settlement(approval, dangling, target, base, stamp):
    """Deterministic settlement of a hard interruption AFTER promotion: the target is complete and
    verifies as this approval's staged world, but the terminal ledger event was never recorded. The
    completed tree is the evidence; the settlement records what already happened, deciding nothing.
    A tree whose receipt is the one the LAST produced event already recorded is not new work — the
    interrupted attempt never promoted, so the caller settles it as failed instead."""
    if str(dangling.get("mode") or "") == MODE_RERENDER or not os.path.isdir(target):
        return None  # a rerender attempt settles through _try_rerender_settlement, never as a production
    art._assert_no_symlinks(Path(target), "existing target tree")
    receipt_path = os.path.join(target, *RECEIPT_REL.split("/"))
    if not os.path.isfile(receipt_path):
        return None
    try:
        with io.open(receipt_path, encoding="utf-8") as fh:
            receipt = yaml.safe_load(fh) or {}
    except yaml.YAMLError:
        return None
    if not isinstance(receipt, dict) or receipt.get("schema_type") != RECEIPT_SCHEMA \
            or str(receipt.get("kernel_version") or "") != KERNEL_VERSION:
        return None
    if str((receipt.get("plan") or {}).get("plan_digest")) != str(approval.get("plan_digest")) \
            or str((receipt.get("approval") or {}).get("approval_id")) \
            != str(approval.get("approval_id")):
        return None
    prior = produced_event(approval, base)
    if prior is not None and file_digest(receipt_path) == str(prior.get("receipt_sha256") or ""):
        return None  # the pre-attempt draft, untouched: the interrupted attempt completed nothing
    source_digest, _rows = art._source_digest(Path(target))
    if source_digest != str(receipt.get("source_digest") or ""):
        return None
    state_dir = os.path.join(target, *STATE_DIRNAME.split("/"))
    # The private governed copies are VERIFIED against this approval, not merely digested: a tree
    # whose frozen plan or approval copy names another decision settles nothing.
    approval_copy_path = os.path.join(state_dir, "approval_record.yml")
    plan_copy_path = os.path.join(state_dir, "approved_plan.yml")
    if not os.path.isfile(approval_copy_path) or not os.path.isfile(plan_copy_path):
        return None
    try:
        with io.open(approval_copy_path, encoding="utf-8") as fh:
            approval_copy = yaml.safe_load(fh) or {}
        with io.open(plan_copy_path, encoding="utf-8") as fh:
            plan_copy = yaml.safe_load(fh) or {}
    except yaml.YAMLError:
        return None
    if str(approval_copy.get("approval_id") or "") != str(approval.get("approval_id") or "") \
            or str(approval_copy.get("plan_digest") or "") != str(approval.get("plan_digest") or "") \
            or plan_digest(plan_copy) != str(approval.get("plan_digest") or ""):
        return None
    # a marker left by a crash between promotion and its removal is a harmless remnant — cleaned here
    with contextlib.suppress(OSError):
        os.unlink(os.path.join(target, *STAGING_MARKER_REL.split("/")))
    private = _load_private_digest(state_dir)
    revision = receipt.get("revision") or {}
    evidence_path = os.path.join(target, *RENDER_EVIDENCE_REL.split("/"))
    if not os.path.isfile(evidence_path):
        return None
    _append_event(approval, base, E_PRODUCED, str(dangling.get("run_id")), at=stamp,
                  mode=str(dangling.get("mode") or MODE_INITIAL),
                  target_root=target.replace("\\", "/"),
                  source_digest=source_digest, private_digest=private,
                  receipt_sha256=file_digest(receipt_path),
                  evidence_sha256=file_digest(evidence_path),
                  revision_seq=int(revision.get("revision_seq") or 1),
                  revision_of=revision.get("revision_of"),
                  detail="terminal settlement after a hard interruption: the completed tree was found, "
                         "re-verified, and its already-finished production recorded")
    return {"idempotent": True, "settled": True, "course_root": target, "receipt": receipt,
            "note": "this approval's draft was already complete; the interrupted run's terminal "
                    "history event was recorded and nothing was re-staged"}


def _try_rerender_settlement(approval, dangling, target, base, stamp):
    """Deterministic settlement of a hard-interrupted RERENDER attempt.

    By construction the preview swap is atomic: at any kill point the tree's _site is EITHER the
    previous good preview (promotion never happened — the interruption cost nothing; settle failed)
    OR the freshly staged render described by the just-written evidence file (promotion happened but
    the terminal event was lost — record the finished rerender). A _site matching neither is a
    mutation nothing in this module explains, and it REFUSES for human inspection rather than being
    settled into history. Returns the settled rerendered event, or None when the caller should settle
    the attempt as failed."""
    if str(dangling.get("mode") or "") != MODE_RERENDER or not os.path.isdir(target):
        return None
    art._assert_no_symlinks(Path(target), "existing target tree")
    receipt_path = os.path.join(target, *RECEIPT_REL.split("/"))
    evidence_path = os.path.join(target, *RENDER_EVIDENCE_REL.split("/"))
    site_dir = Path(target) / "_site"
    if not os.path.isfile(receipt_path) or not site_dir.is_dir():
        return None
    try:
        with io.open(receipt_path, encoding="utf-8") as fh:
            receipt = yaml.safe_load(fh) or {}
    except (OSError, yaml.YAMLError):
        return None
    # THE TREE MUST BE THIS APPROVAL'S PRODUCED DRAFT before its preview is recorded as one: a
    # settlement writes a governed terminal into permanent history, so it verifies the same identity
    # the rerender itself does — genuine receipt (schema, kernel version, hash-corroborated by this
    # approval's history, recorded at this path), unchanged source, unchanged private records.
    prior_produced = produced_event(approval, base)
    if not isinstance(receipt, dict) or receipt.get("schema_type") != RECEIPT_SCHEMA \
            or str(receipt.get("kernel_version") or "") != KERNEL_VERSION \
            or prior_produced is None \
            or file_digest(receipt_path) != str(prior_produced.get("receipt_sha256") or "") \
            or os.path.normcase(os.path.abspath(str(receipt.get("course_root") or "")
                                                .replace("\\", "/"))) \
            != os.path.normcase(os.path.abspath(str(target))):
        return None
    source_digest, _rows = art._source_digest(Path(target))
    if source_digest != str(receipt.get("source_digest") or "") \
            or _load_private_digest(os.path.join(target, *STATE_DIRNAME.split("/"))) \
            != str(prior_produced.get("private_digest") or ""):
        return None
    evidence = {}
    if os.path.isfile(evidence_path):
        try:
            with io.open(evidence_path, encoding="utf-8") as fh:
                evidence = yaml.safe_load(fh) or {}
        except (OSError, yaml.YAMLError):
            evidence = {}
    binding = _latest_render_binding(approval, base, receipt)
    site_digest, _rows = art._tree_digest(site_dir)
    if binding is not None and site_digest == binding[0]:
        return None  # the previous good preview still stands; the interrupted rerender promoted nothing
    evidence_output = str((evidence or {}).get("output_digest") or "")
    if site_digest != evidence_output or rr_check.validate_render_evidence(evidence or {}):
        _refuse("the tree's _site matches neither the last recorded preview nor the render evidence "
                "beside it — a mutation nothing in the approved lifecycle explains is never settled "
                "into history; a human inspects %s" % site_dir)
    event = _append_event(approval, base, E_RERENDERED, str(dangling.get("run_id")), at=stamp,
                          target_root=str(target).replace("\\", "/"),
                          output_digest=site_digest,
                          evidence_sha256=file_digest(evidence_path),
                          detail="terminal settlement after a hard interruption: the promoted preview "
                                 "was found matching its render evidence, and the finished rerender "
                                 "was recorded")
    return event


def produce(plan_path, approval_path, bundle_path, input_root, when=None):
    """Produce ONE approved Course Draft and its local preview. Returns a result mapping.

    THE CANONICAL EXECUTION ROOT: the attempt history and lock live under THIS repository root, full
    stop — there is deliberately no root= or ledger_root= parameter on this seam.

    STAGING AND PROMOTION: the complete draft — presentation, byte-preserved bundle, private records,
    run report, receipt, and the disabled-execution local preview — is built and fully validated in an
    owned same-volume staging directory, then promoted to the approved target in one atomic rename.
    A failure before promotion removes only this run's own staging and stays retryable; a hard
    interruption is settled deterministically on the next invocation (stale owned staging is
    reclaimed; a completed-but-unrecorded tree is re-verified and its terminal event recorded); a
    matching prior success is recognized idempotently; and a LOST tree is reconstructed under the same
    approval only when the rebuild verifies byte-identical to what was approved and produced.
    """
    base = ROOT
    raw_input_root = Path(input_root)
    if os.path.lexists(str(raw_input_root)) and art._is_link_like(raw_input_root):
        _refuse("input_root may not be a symlink or junction")
    input_root = raw_input_root.resolve()
    if not input_root.is_dir():
        _refuse("input_root must exist and be a directory")

    # cheap preflight OUTSIDE the lock — fail fast; the run trusts only the locked measurement below
    world = _verify_world(plan_path, approval_path, bundle_path, input_root, base)
    stamp = _now(when)
    with approval_lock(world["approval"], base):
        # the COMPLETE world, freshly re-measured under the lock: plan, approval, summary, syllabus,
        # bundle, decision record, profile records, CSS, and target lineage
        world = _verify_world(plan_path, approval_path, bundle_path, input_root, base)
        approval = world["approval"]
        resolved_plan = world["resolved_plan"]
        target = world["target"]

        _restore_displaced_previous(target, approval, base)
        dangling = _dangling_attempt(approval, base)
        if dangling is not None:
            if str(dangling.get("mode") or "") == MODE_RERENDER:
                # an interrupted preview swap is finished or undone from its own transaction marker
                # first; only a rerender with no marker falls back to the digest comparison
                if _recover_render_transaction(target, approval, base, stamp) is None                         and _try_rerender_settlement(approval, dangling, target, base,
                                                     stamp) is None:
                    _append_event(approval, base, E_FAILED, str(dangling.get("run_id")), at=stamp,
                                  detail="deterministic recovery: an interrupted rerender promoted "
                                         "nothing and is settled as failed")
            else:
                settled = _try_terminal_settlement(approval, dangling, target, base, stamp)
                if settled is not None:
                    with contextlib.suppress(art.AuthoringRuntimeError):
                        _reclaim_previous(_previous_path(target), approval, base)
                        _reclaim_staging(_staging_path(target), approval)
                    return settled
                _append_event(approval, base, E_FAILED, str(dangling.get("run_id")), at=stamp,
                              detail="deterministic recovery: a stale unsettled attempt was found "
                                     "with no completed new target and is settled as failed")
        staging = _staging_path(target)
        _reclaim_staging(staging, approval)
        if os.path.isdir(target):
            _reclaim_previous(_previous_path(target), approval, base)

        _lpath, _lrecord = load_ledger(approval, base)
        run_id = "cd-%s-attempt-%03d" % (str(approval.get("approval_id") or "run"),
                                         len(_lrecord.get("events") or []) + 1)
        prior = produced_event(approval, base)
        if os.path.isdir(target):
            recognized = _recognize_prior(target, resolved_plan, approval, prior)
            if recognized is not None:
                _append_event(approval, base, E_RECOGNIZED, run_id, at=stamp,
                              target_root=target.replace("\\", "/"),
                              detail="matching prior success recognized; nothing was re-staged")
                return recognized
            _refuse("the approved target root already exists and does not verify as this approval's "
                    "produced draft: %s — nothing is deleted or overwritten; a human inspects the tree"
                    % target)
        mode = MODE_INITIAL if prior is None else MODE_RECOVERY
        revision_seq = 1 if prior is None else int(prior.get("revision_seq") or 1)
        revision_of = None if prior is None else prior.get("revision_of")
        # Recovery reconstructs the draft's SOURCE and private governed records byte-identically; the
        # preserved receipt-lineage archive (_state/course_draft/receipts/) of a revised draft is
        # NOT reconstructible — its bytes died with the lost tree — which is why the archive is
        # excluded from the private digest and why each archived receipt was already hash-recorded
        # by its own produced event when it was current. Stated honestly here and in the docs.
        _append_event(approval, base, E_ATTEMPT, run_id, at=stamp, mode=mode,
                      plan_digest=str(approval.get("plan_digest")),
                      target_root=target.replace("\\", "/"),
                      meaning="an attempt began; a failure before promotion removes only its own "
                              "staging and stays retryable under this same approval")
        completed = False
        made_staging = False
        failure = None
        result = None
        try:
            os.makedirs(staging)
            made_staging = True
            _write_staging_marker(staging, approval, stamp)
            result = _stage_draft(resolved_plan, approval, world["bundle"], str(input_root),
                                  staging, target, world["pres"], world["site_record"],
                                  world["baseline_record"], world["advisories"],
                                  world["measurements"], world["forbidden_names"], base, stamp,
                                  revision_seq=revision_seq, revision_of=revision_of,
                                  authority_source=world["authority_source"], run_id=run_id,
                                  lab_measurements=world["lab_measurements"])
            if mode == MODE_RECOVERY:
                if result["source_digest"] != str(prior.get("source_digest") or "") \
                        or result["private_digest"] != str(prior.get("private_digest") or ""):
                    _refuse("RECOVERY MISMATCH: this approval already produced its draft and the tree "
                            "is gone, and the rebuild does not reproduce the produced draft "
                            "byte-identically — only the exact approved draft is reconstructed under "
                            "the old approval. A materially different result takes a revised plan and "
                            "a fresh approval. Nothing was promoted.")
            # The ownership marker travels THROUGH the atomic promotion (so no crash window ever
            # leaves an owned-but-markerless staging directory) and is removed from the promoted
            # tree just below; it is excluded from every digest, and a crash before its removal
            # leaves only a harmless remnant the settlement path also cleans.
            art._replace_directory_with_retry(Path(staging), Path(target))
            completed = True
        except art.AuthoringRuntimeError as exc:
            failure = str(exc)
            raise
        except Exception as exc:  # noqa: BLE001
            failure = "%s: %s" % (type(exc).__name__, exc)
            _refuse("the attempt failed before promotion and its staging was removed; the approval "
                    "remains usable for a retry: %s" % failure)
        finally:
            if not completed:
                if made_staging:
                    # removed ONLY when this run itself created it — never a directory that already
                    # stood at the staging path
                    _remove_own_tree(staging)
                # A failure to record the failed-terminal here leaves a dangling attempt, which the
                # NEXT invocation settles deterministically — so the suppression cannot silently
                # lose history, only defer its settlement.
                with contextlib.suppress(art.AuthoringRuntimeError):
                    _append_event(approval, base, E_FAILED, run_id, at=stamp,
                                  detail=(failure or "the attempt did not complete")[:400])
        with contextlib.suppress(OSError):
            os.unlink(os.path.join(target, *STAGING_MARKER_REL.split("/")))
        try:
            _append_event(approval, base, E_PRODUCED, run_id, at=stamp, mode=mode,
                          target_root=target.replace("\\", "/"),
                          source_digest=result["source_digest"],
                          private_digest=result["private_digest"],
                          receipt_sha256=result["receipt_sha256"],
                          evidence_sha256=result["evidence_sha256"],
                          revision_seq=revision_seq, revision_of=revision_of,
                          detail="the approved draft and its local preview were staged, verified, and "
                                 "promoted atomically")
        except Exception as exc:  # noqa: BLE001
            _refuse("STOP AND FLAG: the draft was produced and promoted at %s, but its terminal "
                    "history event could not be recorded (%s). Nothing was rolled back; the next "
                    "invocation re-verifies the completed tree and settles the history "
                    "deterministically." % (target, exc))
    return result


def revise_draft(plan_path, approval_path, bundle_path, input_root, when=None):
    """Revise ONE produced Course Draft under its UNCHANGED approved plan and approval.

    A revision carries revised prose, examples, visuals, tables, navigation details, and other bundle
    content — while the approved plan, source identity, profile pins, target, and authority all stay
    exactly what the human approved (the plan digest binds every one of them, so any material change
    refuses as MATERIAL DRIFT and takes a revised plan and fresh approval). The complete revised draft
    is staged and fully validated beside the target, then swapped in atomically; the displaced good
    tree is retained as rollback state until the swap has succeeded; receipt lineage is preserved
    (the superseded receipt is archived inside the new tree and referenced by digest).
    """
    base = ROOT
    raw_input_root = Path(input_root)
    if os.path.lexists(str(raw_input_root)) and art._is_link_like(raw_input_root):
        _refuse("input_root may not be a symlink or junction")
    input_root = raw_input_root.resolve()
    if not input_root.is_dir():
        _refuse("input_root must exist and be a directory")

    world = _verify_world(plan_path, approval_path, bundle_path, input_root, base)
    stamp = _now(when)
    with approval_lock(world["approval"], base):
        world = _verify_world(plan_path, approval_path, bundle_path, input_root, base)
        approval = world["approval"]
        resolved_plan = world["resolved_plan"]
        target = world["target"]

        # THE CANONICAL AUTHORITY SOURCE FIRST — before restoration, transaction recovery, dangling
        # settlement, staging reclamation, or any other write. A revision rewrites the receipt and
        # with it the binding every later rerender rests on, so a cloned or relocated packet may not
        # buy even a recovery write: it refuses with the target, the displaced tree, the ledger, the
        # transaction state, and the locks byte-identical.
        #
        # The authority-bearing tree is whichever one actually holds the governed draft right now: the
        # target normally, and — after a revision interrupted between its two moves — the DISPLACED
        # tree beside it, which is why a missing target is not an excuse to skip this check. Either
        # way the tree is link-swept BEFORE a single byte of it is read, exactly as the restoration
        # and reclamation paths sweep it. (An approval with no produced draft at all has no binding to
        # resolve and falls through to the specific refusal further down.)
        early_prior = produced_event(approval, base)
        authority_tree = None
        if early_prior is not None:
            displaced = _previous_path(target)
            if os.path.isdir(target):
                authority_tree = target
            elif os.path.isdir(displaced):
                authority_tree = displaced
            if authority_tree is not None:
                if art._is_link_like(Path(authority_tree)):
                    _refuse("the authority-bearing tree at %s is a symlink or junction — it is never "
                            "followed or read; a human inspects it" % authority_tree)
                art._assert_no_symlinks(
                    Path(authority_tree),
                    "displaced previous tree" if authority_tree != target else "existing target tree")
        if authority_tree is not None:
            drift = _authority_source_problems(
                _bound_authority_source(authority_tree, approval, "a revision", base,
                                        prior=early_prior),
                world["authority_source"])
            if drift:
                _refuse("a revision runs from the CANONICAL authority source this draft was produced "
                        "from; a copied or relocated packet is not the live record and may not be "
                        "revised into it:\n  - " + "\n  - ".join(drift))

        _restore_displaced_previous(target, approval, base)
        dangling = _dangling_attempt(approval, base)
        if dangling is not None:
            if str(dangling.get("mode") or "") == MODE_RERENDER:
                # an interrupted preview swap is finished or undone from its own transaction marker
                # first; only a rerender with no marker falls back to the digest comparison
                if _recover_render_transaction(target, approval, base, stamp) is None                         and _try_rerender_settlement(approval, dangling, target, base,
                                                     stamp) is None:
                    _append_event(approval, base, E_FAILED, str(dangling.get("run_id")), at=stamp,
                                  detail="deterministic recovery: an interrupted rerender promoted "
                                         "nothing and is settled as failed")
            else:
                settled = _try_terminal_settlement(approval, dangling, target, base, stamp)
                if settled is None:
                    _append_event(approval, base, E_FAILED, str(dangling.get("run_id")), at=stamp,
                                  detail="deterministic recovery: a stale unsettled attempt was found "
                                         "with no completed new target and is settled as failed")
        staging = _staging_path(target)
        _reclaim_staging(staging, approval)
        if os.path.isdir(target):
            _reclaim_previous(_previous_path(target), approval, base)

        prior = produced_event(approval, base)
        if prior is None or not os.path.isdir(target):
            _refuse("a revision revises an EXISTING produced draft; this approval has no produced "
                    "draft standing at its target — run the ordinary production instead")
        recognized = _recognize_prior(target, resolved_plan, approval, prior)
        if recognized is None:
            _refuse("the tree at the approved target does not verify as this approval's current "
                    "draft — a revision starts from what the history recorded, never from an edited "
                    "or foreign tree; a human inspects it")
        # THE SAME CHECK AGAIN, as DEFENCE IN DEPTH: the check above already resolved the binding
        # from whichever tree held the governed draft — target or displaced — before anything moved,
        # so a clone never reaches here. This one re-resolves it from the tree as it now stands,
        # immediately before the revision is allowed to rewrite the receipt and with it the canonical
        # binding every later rerender rests on. A stale clone must never be revised INTO the record,
        # re-point the binding at itself, and hand a revoked approval a live-looking home.
        drift = _authority_source_problems(
            _bound_authority_source(target, approval, "a revision", base, prior=prior),
            world["authority_source"])
        if drift:
            _refuse("a revision runs from the CANONICAL authority source this draft was produced "
                    "from; a copied or relocated packet is not the live record and may not be "
                    "revised into it:\n  - " + "\n  - ".join(drift))

        revision_seq = int(prior.get("revision_seq") or 1) + 1
        revision_of = str(prior.get("receipt_sha256") or "") or None
        _lpath, _lrecord = load_ledger(approval, base)
        run_id = "cd-%s-attempt-%03d" % (str(approval.get("approval_id") or "run"),
                                         len(_lrecord.get("events") or []) + 1)
        _append_event(approval, base, E_ATTEMPT, run_id, at=stamp, mode=MODE_REVISION,
                      plan_digest=str(approval.get("plan_digest")),
                      target_root=target.replace("\\", "/"),
                      meaning="a bundle revision began under the unchanged approved plan; a failure "
                              "before the swap leaves the existing draft untouched")
        completed = False
        made_staging = False
        failure = None
        result = None
        previous = _previous_path(target)
        swapped_out = False
        try:
            os.makedirs(staging)
            made_staging = True
            _write_staging_marker(staging, approval, stamp)
            result = _stage_draft(resolved_plan, approval, world["bundle"], str(input_root),
                                  staging, target, world["pres"], world["site_record"],
                                  world["baseline_record"], world["advisories"],
                                  world["measurements"], world["forbidden_names"], base, stamp,
                                  revision_seq=revision_seq, revision_of=revision_of,
                                  archive_from=target, authority_source=world["authority_source"],
                                  run_id=run_id, lab_measurements=world["lab_measurements"])
            # the ownership marker travels through the swap and is removed from the promoted tree
            # below — no crash window leaves an owned-but-markerless staging directory
            # (T4: the earlier draft is moved aside ReadOnly-aware, _move_owned_tree)
            displaced_move = _move_owned_tree(target, previous, "the revision displacement")
            swapped_out = True
            try:
                art._replace_directory_with_retry(Path(staging), Path(target))
            except Exception as promotion_error:
                os.replace(previous, target)  # the good tree comes straight back
                swapped_out = False
                # T4: at rest at its own target again, the earlier draft gets back the attribute its move cleared
                try:
                    _put_readonly_back(target, displaced_move, "the revision rollback")
                except art.AuthoringRuntimeError as restore_error:
                    _refuse("the revision's promotion failed (%s); the earlier draft came back to %s, and %s"
                            % (promotion_error, target, restore_error))
                raise
            completed = True
        except art.AuthoringRuntimeError as exc:
            failure = str(exc)
            raise
        except Exception as exc:  # noqa: BLE001
            failure = "%s: %s" % (type(exc).__name__, exc)
            _refuse("the revision failed before the swap and its staging was removed; the existing "
                    "draft and its approval are untouched: %s" % failure)
        finally:
            if not completed:
                if made_staging:
                    _remove_own_tree(staging)
                with contextlib.suppress(art.AuthoringRuntimeError):
                    _append_event(approval, base, E_FAILED, run_id, at=stamp,
                                  detail=(failure or "the revision did not complete")[:400])
            elif swapped_out:
                # rollback state is discarded only after the complete swap has succeeded
                _remove_own_tree(previous)
        with contextlib.suppress(OSError):
            os.unlink(os.path.join(target, *STAGING_MARKER_REL.split("/")))
        try:
            _append_event(approval, base, E_PRODUCED, run_id, at=stamp, mode=MODE_REVISION,
                          target_root=target.replace("\\", "/"),
                          source_digest=result["source_digest"],
                          private_digest=result["private_digest"],
                          receipt_sha256=result["receipt_sha256"],
                          evidence_sha256=result["evidence_sha256"],
                          revision_seq=revision_seq, revision_of=revision_of,
                          detail="the revised draft was staged, verified, and swapped in atomically; "
                                 "the superseded record is preserved as lineage inside the new tree")
        except Exception as exc:  # noqa: BLE001
            _refuse("STOP AND FLAG: the revised draft was swapped in at %s, but its terminal history "
                    "event could not be recorded (%s). Nothing was rolled back; the next invocation "
                    "re-verifies the completed tree and settles the history deterministically."
                    % (target, exc))
    result["revised"] = True
    return result


_PRIVATE_DIGEST_EXCLUDED = ("production_receipt.yml", "local_render_evidence.yml",
                            "staging_marker.yml", "render_transaction.yml",
                            "previous_render_evidence.yml")


def _load_private_digest(state_dir):
    """A digest over the draft's PRIVATE governed records — the approved-plan copy, the approval copy,
    the observations, and the per-unit records. The receipt (hashed on its own), the render evidence
    (rewritten by every rerender), the staging marker (removed before promotion), and the preserved
    receipt-lineage archive (each archived receipt was hash-recorded by its own produced event when it
    was current) are excluded, so the digest stays stable across approval-free rerenders and exact
    recovery while still detecting an edited approval or plan copy."""
    rows = []
    if not os.path.isdir(state_dir):
        return ""
    for dirpath, dirnames, filenames in os.walk(state_dir):
        dirnames[:] = [d for d in sorted(dirnames) if not d.startswith("render-stage")
                       and not d.startswith("previous-site") and d != "receipts"]
        for name in sorted(filenames):
            if name in _PRIVATE_DIGEST_EXCLUDED:
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, state_dir).replace("\\", "/")
            rows.append("%s %s" % (rel, file_digest(full)))
    return wb.canonical_digest({"private_records": rows})


def _recognize_prior(target, resolved_plan, approval, prior):
    """The approval's CURRENT draft (last produced event), verified from disk + history — or None.
    The whole tree is swept for symlinks/junctions/reparse points BEFORE anything inside it is read."""
    if prior is None or not os.path.isdir(target):
        return None
    art._assert_no_symlinks(Path(target), "existing target tree")
    receipt_path = os.path.join(target, *RECEIPT_REL.split("/"))
    if not os.path.isfile(receipt_path):
        return None
    try:
        with io.open(receipt_path, encoding="utf-8") as fh:
            receipt = yaml.safe_load(fh) or {}
    except yaml.YAMLError:
        return None
    if not isinstance(receipt, dict) or receipt.get("schema_type") != RECEIPT_SCHEMA \
            or str(receipt.get("kernel_version") or "") != KERNEL_VERSION:
        return None
    if str((receipt.get("plan") or {}).get("plan_digest")) != str(approval.get("plan_digest")):
        return None
    if str((receipt.get("approval") or {}).get("approval_id")) != str(approval.get("approval_id")):
        return None
    if file_digest(receipt_path) != str(prior.get("receipt_sha256") or ""):
        return None
    source_digest, _rows = art._source_digest(Path(target))
    if source_digest != str(receipt.get("source_digest") or "") \
            or source_digest != str(prior.get("source_digest") or ""):
        return None
    # The source digest deliberately excludes _state, so the PRIVATE evidence is verified explicitly:
    # an edited approval copy or approved-plan copy must not be recognized as this approval's draft
    # (the rerender path reads exactly those files).
    state_dir = os.path.join(target, *STATE_DIRNAME.split("/"))
    private = _load_private_digest(state_dir)
    if private != str(prior.get("private_digest") or ""):
        return None
    return {"idempotent": True, "course_root": target, "receipt": receipt,
            "note": "this approval's draft already exists and verifies; nothing was re-staged and no "
                    "second authorization was spent"}


def _stage_draft(resolved_plan, approval, bundle, input_root, staging_root, final_target, pres,
                 site_record, baseline_record, advisories, measurements, forbidden_names, base, stamp,
                 revision_seq=1, revision_of=None, archive_from=None, authority_source=None,
                 run_id=None, lab_measurements=None):
    """Everything between staging creation and promotion-readiness: materialize, stage byte-preserved,
    observe, verify, report, render, receipt — ALL inside the owned staging directory. The receipt
    records the FINAL target root, so the promoted tree verifies in place. With archive_from, the
    displaced tree's current receipt and its receipt archive are carried forward as preserved lineage.
    A plan declaring the instructional-lab family also stages its lab pages and student
    downloads (byte-preserved), the labs overview, and the lab records; every other plan stages exactly
    what it always did."""
    target_p = Path(staging_root)
    families = [str((f or {}).get("family_id")) for f in resolved_plan.get("artifact_families") or []]
    has_labs = labs.plan_has_labs(resolved_plan)
    if has_labs:
        unit_pages = labs.notes_unit_pages(resolved_plan)
    else:
        unit_pages = [("notes/%s.qmd" % (u or {}).get("unit_id"), str((u or {}).get("title")))
                      for u in resolved_plan.get("units") or []]
    staged_labs, staged_downloads = [], []
    lab_measurements = list(lab_measurements or [])

    # ---- the presentation, materialized ----------------------------------------------------------
    art.write_text("_site/\n.quarto/\n_freeze/\n_state/", target_p / ".gitignore")
    css_dest = target_p.joinpath(*pres["_css_staged_as"].split("/"))
    css_dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(pres["_css_path"], str(css_dest))
    if file_digest(str(css_dest)) != file_digest(pres["_css_path"]):
        _refuse("the staged stylesheet does not hash to its repository-owned source")
    # ---- the course identity, staged and hash-verified like the stylesheet -------------------------
    identity = None
    identity_block = resolved_plan.get("presentation_identity") or {}
    if identity_block.get("profile"):
        index = _profile_index(base)
        _ipath, identity_record, _isha = _resolve_pin(index, identity_block["profile"],
                                                      identity_block.get("version"),
                                                      "presentation_identity")
        identity = _identity(identity_record, base)
        for asset in identity["_files"]:
            dest = target_p.joinpath(*asset["staged_as"].split("/"))
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(asset["path"], str(dest))
            if file_digest(str(dest)) != asset["sha256"]:
                _refuse("the staged identity asset %s does not hash to its repository-owned source"
                        % asset["staged_as"])

    if has_labs:
        config = _quarto_config(resolved_plan, pres, families, unit_pages, identity=identity,
                                family_pages={"labs": labs.nav_pages(resolved_plan, pres)},
                                downloads=bool(bundle.get("downloads")))
        # the downloads are copied resources and never render targets — measured on the config itself
        render_gate = labs.render_target_problems(
            config, [str(d.get("dest")).replace("\\", "/") for d in bundle.get("downloads") or []])
        if render_gate:
            _refuse("the emitted site configuration could render a student download:\n  - "
                    + "\n  - ".join(render_gate))
    else:
        config = _quarto_config(resolved_plan, pres, families, unit_pages, identity=identity)
    # a course reference (student-wording presentations only; None for every other) re-scans what it composes
    guard = _reference_guard(resolved_plan, pres)
    if guard:
        leaks = _reference_config_problems(config, guard)
        if leaks:
            _refuse("the emitted site configuration would print what a course reference keeps off student "
                    "pages:\n  - " + "\n  - ".join(leaks))
    # an offering (student-wording presentations only; None for every other) re-scans it for the plan's own meeting
    # and contact patterns: one site can serve several sections, each meeting on its own days and times
    meetings = _offering_guard(resolved_plan, pres)
    if meetings:
        leaks = _offering_config_problems(config, meetings)
        if leaks:
            _refuse("the emitted site configuration would print one section's meeting details, which an offering "
                    "keeps off student pages:\n  - " + "\n  - ".join(leaks))
    art.dump_yaml(config, target_p / "_quarto.yml")
    approved_urls = _config_urls(resolved_plan, pres, identity)
    for route, text, scan in _shell_pages(resolved_plan, pres, identity=identity):
        _write_public_text(text, target_p.joinpath(*route.split("/")), route, forbidden_names, approved_urls,
                           guard=guard, meetings=meetings, topic_titles=_topic_titles(resolved_plan), **scan)

    # ---- the bundle, staged BYTE-PRESERVED --------------------------------------------------------
    staged_pages, staged_assets = [], []
    for asset in bundle.get("assets") or []:
        source = os.path.join(input_root, *str(asset.get("source")).replace("\\", "/").split("/"))
        dest = target_p.joinpath(*str(asset.get("dest")).replace("\\", "/").split("/"))
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, str(dest))
        staged = file_digest(str(dest))
        if staged != str(asset.get("sha256")):
            _refuse("staged asset %s does not hash to its verified source" % asset.get("dest"))
        staged_assets.append({"dest": asset.get("dest"), "sha256": staged,
                              "unit_id": asset.get("unit_id"), "alt_text": asset.get("alt_text"),
                              "caption": asset.get("caption")})
    for page in bundle.get("pages") or []:
        source = os.path.join(input_root, *str(page.get("source")).replace("\\", "/").split("/"))
        dest = target_p.joinpath(*str(page.get("dest")).replace("\\", "/").split("/"))
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, str(dest))
        staged = file_digest(str(dest))
        if staged != str(page.get("sha256")):
            _refuse("staged page %s does not hash to its verified source — pages are byte-preserved, "
                    "never rewritten" % page.get("dest"))
        staged_pages.append({"dest": page.get("dest"), "sha256": staged, "unit_id": page.get("unit_id"),
                             "title": page.get("title")})
    if has_labs:
        staged_labs, staged_downloads = labs.stage_bundle(bundle, input_root, target_p)
        # the staged tree holds EXACTLY the manifest's lab pages and downloads (plus the composed overview)
        # and notes only for the units that have them: no missing, extra, or stray file survives here
        tree_problems = labs.staged_tree_problems(target_p, resolved_plan, staged_pages, staged_labs,
                                                  staged_downloads)
        if tree_problems:
            _refuse("the staged draft does not reconcile with the manifest:\n  - " + "\n  - ".join(tree_problems))

    # ---- every internal link a staged page carries must RESOLVE in the staged tree ------------------
    # The bundle grammar is route-blind by necessity: it validates a page standing alone, before any
    # plan is resolved, so it admits every route some profile might stage. Only the staged tree knows
    # which route THIS plan chose, so the existence check belongs here. Without it a page could link
    # ../resources.qmd while the resolved presentation staged resources/index.qmd, and the draft would
    # render a dead link with nothing refusing.
    for staged_page in staged_pages + staged_labs:
        rel = str(staged_page.get("dest") or "")
        page_path = target_p.joinpath(*rel.split("/"))
        if not page_path.is_file():
            continue
        body = io.open(str(page_path), encoding="utf-8").read()
        _shape, targets = bundle_check.link_shape_problems(body, label=rel)
        for target in targets:
            path_part = str(target).split("#", 1)[0]
            # only PAGE links: an asset reference is settled by the manifest's own staging, and this
            # check exists for the route a presentation chooses, which is always a .qmd
            if not path_part.endswith(".qmd") or bundle_check.REMOTE_RX.match(path_part):
                continue
            if not page_path.parent.joinpath(*path_part.split("/")).is_file():
                _refuse("the staged page %s links %r, which no page of this draft stages — this "
                        "presentation puts the resources overview at %s, so a link written for a "
                        "different presentation dangles" % (rel, target, _resources_route(pres)))

    # ---- observation over the STAGED bytes --------------------------------------------------------
    baseline_ref = str(resolved_plan["instructional_baseline"]["profile"])
    try:
        resolved_settings = oe.resolve_settings(baseline_ref, root=base)
        anatomy_selected = oe.value(resolved_settings, "page_anatomy", "anatomy_profile")
    except oe.ExpectationError as exc:
        _refuse("the selected instructional baseline does not resolve: %s" % exc)
    observations = []
    check_rows = []
    for page in staged_pages:
        rel = str(page["dest"])
        if anatomy_selected:
            anat = anat_check.run_path(str(target_p), rel, baseline_ref)
            vis = vis_check.run_path(str(target_p), rel, baseline_ref)
            entries = [
                {"check": "check:page_observed_anatomy", "status": anat["receipt_entry"]["status"],
                 "errors": anat["errors"], "warnings": anat["warnings"],
                 "status_reason": anat["receipt_entry"].get("status_reason")},
                {"check": "check:page_observed_visual_evidence", "status": vis["receipt_entry"]["status"],
                 "errors": vis["errors"], "warnings": vis["warnings"],
                 "status_reason": vis["receipt_entry"].get("status_reason")},
            ]
        else:
            reason = ("the standing Course Draft baseline deliberately selects no course-family page "
                      "anatomy: semantic obligations are verified from the bundle manifest's role "
                      "evidence against the staged bytes, so each observed property is recorded "
                      "not_started WITH this reason rather than dropped")
            entries = [{"check": name, "status": "not_started", "errors": [],
                        "warnings": [], "status_reason": reason}
                       for name in ("check:page_observed_anatomy", "check:page_observed_visual_evidence")]
        observations.append({"unit_id": page["unit_id"], "page": rel, "checks": entries})
        check_rows.extend(entries)
    for lab_row in staged_labs:
        # a lab page is not a weekly note: its obligations and scope were measured from the manifest
        # against the staged bytes, and the note-shaped observations are recorded not_started with why
        reason = ("a lab page is measured against its own lab obligations and lab scope from the bundle "
                  "manifest (check:course_draft_instructional_lab); the weekly-note anatomy and visual "
                  "observations do not describe a lab, so each is recorded not_started WITH this reason")
        entries = [{"check": name, "status": "not_started", "errors": [], "warnings": [],
                    "status_reason": reason}
                   for name in ("check:page_observed_anatomy", "check:page_observed_visual_evidence")]
        observations.append({"unit_id": lab_row["unit_id"], "page": lab_row["dest"], "checks": entries})
        check_rows.extend(entries)

    # ---- private per-unit records ------------------------------------------------------------------
    state_dir = target_p.joinpath(*STATE_DIRNAME.split("/"))
    state_dir.mkdir(parents=True, exist_ok=True)
    for row in lab_measurements:
        lab_record = labs.lab_record(row, advisories, PROVENANCE_LABEL)
        problems = rr_check.validate_lab_record(lab_record)
        if problems:
            _refuse("the composed lab record does not validate against its own governed shape:\n  - "
                    + "\n  - ".join(problems))
        art.dump_yaml(lab_record, state_dir / "labs" / ("%s.yml" % row["unit_id"]))
    for row in measurements:
        scope = row["scope"]
        within = (row["prose_words"] >= int((scope.get("prose_words") or [0])[0])
                  and row["meaning_bearing_visuals"] >= int((scope.get("meaning_bearing_visuals")
                                                            or [0])[0])
                  and row["worked_examples"] >= int(scope.get("worked_examples_floor") or 0))
        unit_record = {
            "schema_type": "course_draft_unit_record",
            "unit_id": row["unit_id"],
            "measurements": {k: row[k] for k in ("prose_words", "meaning_bearing_visuals",
                                                 "worked_examples")},
            "approved_scope": scope,
            "within_approved_scope": bool(within),
            "advisory_notes": [a for a in advisories if a.get("unit_id") == row["unit_id"]],
            "prose_provenance": PROVENANCE_LABEL,
            "human_review": "reserved; nothing here is release-ready",
        }
        problems = rr_check.validate_unit_record(unit_record)
        if problems:
            _refuse("the composed unit record does not validate against its own governed shape:\n  - "
                    + "\n  - ".join(problems))
        art.dump_yaml(unit_record, state_dir / "units" / ("%s.yml" % row["unit_id"]))
    art.dump_yaml({k: v for k, v in resolved_plan.items() if not str(k).startswith("_")},
                  state_dir / "approved_plan.yml")
    art.dump_yaml({k: v for k, v in approval.items() if not str(k).startswith("_")},
                  state_dir / "approval_record.yml")
    observations_record = {"schema_type": "course_draft_observations", "pages": observations}
    problems = rr_check.validate_observations(observations_record)
    if problems:
        _refuse("the composed observations record does not validate:\n  - " + "\n  - ".join(problems))
    art.dump_yaml(observations_record, state_dir / "page_observations.yml")

    # ---- preserved receipt lineage (revision) ------------------------------------------------------
    if archive_from:
        old_state = Path(archive_from).joinpath(*STATE_DIRNAME.split("/"))
        archive_dir = target_p.joinpath(*RECEIPTS_DIRNAME.split("/"))
        old_archive = Path(archive_from).joinpath(*RECEIPTS_DIRNAME.split("/"))
        if old_archive.is_dir():
            for name in sorted(os.listdir(str(old_archive))):
                archive_dir.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(str(old_archive / name), str(archive_dir / name))
        old_receipt = old_state / "production_receipt.yml"
        if old_receipt.is_file():
            archive_dir.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(str(old_receipt),
                            str(archive_dir / ("receipt-%03d-%s.yml"
                                               % (max(revision_seq - 1, 1),
                                                  file_digest(str(old_receipt))[:12]))))

    # ---- the six-section run report -----------------------------------------------------------------
    report_text = _run_report(resolved_plan, approval, measurements, advisories, staged_assets,
                              lab_lines=labs.report_lines(lab_measurements, staged_downloads)
                              if has_labs else None)
    report_path = target_p.joinpath(*REPORT_REL.split("/"))
    art.write_text(report_text, report_path)
    report_errors = report_check.validate(str(report_path))
    check_rows.append({"check": "check:run_report_structure", "errors": list(report_errors or []),
                       "status": "passed_automated" if not report_errors else "blocked",
                       "status_reason": None if not report_errors else "the report checker returned findings"})
    if report_errors:
        _refuse("check:run_report_structure rejected the run report: %s" % "; ".join(report_errors))

    # ---- the local preview: part of the SAME approved operation -------------------------------------
    render_evidence = _render_tree(target_p, forbidden_names, run_id=run_id, approval=approval,
                                   expected=labs.expected_render(staged_labs, staged_downloads,
                                                                 staged_pages=staged_pages, source_root=target_p)
                                   if has_labs else None)

    # ---- final separation sweep over source AND rendered output -------------------------------------
    separation = sep_check.validate_tree(str(target_p), forbidden_names=forbidden_names,
                                         include_rendered=True)
    if separation:
        _refuse("machine/governance terminology reached a student-visible surface:\n  - "
                + "\n  - ".join(separation[:8]))

    # (the render evidence itself was validated against its governed shape inside _render_tree,
    # before it was written and before the staged site replaced anything)
    check_rows.extend([
        {"check": "check:course_draft_plan_structure", "status": "passed_automated", "errors": []},
        {"check": "check:course_draft_approval_structure", "status": "passed_automated", "errors": []},
        {"check": "check:course_draft_bundle", "status": "passed_automated", "errors": []},
        {"check": "check:course_draft_public_separation", "status": "passed_automated", "errors": [],
         "status_reason": None},
        {"check": "check:course_draft_runtime_records", "status": "passed_automated", "errors": [],
         "status_reason": None},
    ])
    declared_checks = list(DECLARED_CHECKS)
    if has_labs:
        # the lab check was discharged by the bundle verification (structure) and the plan-bound lab
        # measurement above; it is declared ONLY for a lab plan, so a notes-only ledger is unchanged
        declared_checks.append(labs.CHECK_ID)
        check_rows.append({"check": labs.CHECK_ID, "status": "passed_automated", "errors": [],
                           "status_reason": None})
    findings, ledger_rows = acct.reconcile(declared_checks, check_rows)
    if findings:
        _refuse("check accounting refused closure:\n  - " + "\n  - ".join(findings))

    # ---- the durable receipt -------------------------------------------------------------------------
    # The receipt records the FINAL target root — the tree is promoted there atomically, and every
    # later recognition, rerender, and settlement verifies the receipt in place.
    source_digest, source_rows = art._source_digest(target_p)
    receipt = {
        "schema_type": RECEIPT_SCHEMA,
        "kernel_version": KERNEL_VERSION,
        "runbook_ref": RUNBOOK_REF,
        "produced_on": stamp,
        "course": (resolved_plan.get("course") or {}).get("title"),
        "course_root": str(final_target).replace("\\", "/"),
        "plan": {"plan_id": resolved_plan.get("plan_id"), "plan_digest": plan_digest(resolved_plan),
                 "syllabus_sha256": (resolved_plan.get("syllabus") or {}).get("sha256")},
        "approval": {"approval_id": approval.get("approval_id"),
                     "approved_by": approval.get("approved_by"),
                     "recorded_by": approval.get("recorded_by"),
                     "approved_on": approval.get("approved_on"),
                     "scope": approval.get("scope")},
        "revision": {"revision_seq": int(revision_seq), "revision_of": revision_of},
        # the canonical live-authority source a later rerender must resolve to EXACTLY
        "authority_source": dict(authority_source or {}),
        "site_presentation": {"profile": resolved_plan["site_presentation"]["profile"],
                              "version": resolved_plan["site_presentation"]["version"],
                              "record_sha256": resolved_plan["site_presentation"].get("record_sha256"),
                              "css_sha256": (site_record.get("site_presentation") or {})
                              .get("css_asset", {}).get("sha256")},
        # the course identity, when one was selected: what was staged and from which pinned bytes
        "presentation_identity": ({
            "profile": identity_block.get("profile"),
            "version": identity_block.get("version"),
            "record_sha256": identity_block.get("record_sha256"),
            "staged_assets": [{"dest": a["staged_as"], "sha256": a["sha256"]}
                              for a in identity["_files"]],
        } if identity else None),
        "instructional_baseline": {"profile": resolved_plan["instructional_baseline"]["profile"],
                                   "version": resolved_plan["instructional_baseline"]["version"],
                                   "record_sha256":
                                       resolved_plan["instructional_baseline"].get("record_sha256"),
                                   "modifiers": resolved_plan["instructional_baseline"].get("modifiers")},
        "units": measurements,
        "staged_pages": staged_pages,
        "staged_assets": staged_assets,
        "page_observations": observations,
        "advisory_notes": advisories,
        "checks": ledger_rows,
        "prose_provenance": {
            "label": PROVENANCE_LABEL,
            "statement": "Substantive pedagogical prose was authored by the operating session from the "
                         "approved plan and staged byte-preserved; this provenance lives in private "
                         "records only, never on a student-visible surface.",
        },
        "render": render_evidence and {"performed": True,
                                       "quarto_version": render_evidence.get("quarto_version"),
                                       "output_digest": render_evidence.get("output_digest"),
                                       "evidence": RENDER_EVIDENCE_REL},
        "source_digest": source_digest,
        "source_files": [r[0] for r in source_rows],
        "ceiling": {"draft_only": True, "no_publish": True, "no_lms": True, "no_release": True},
        "limitations": list(KERNEL_LIMITATIONS),
    }
    if has_labs:
        # the lab family's own block: which authority admitted the plan, the proposal and lab
        # baseline it rests on, and every staged lab page and download by digest and size
        receipt["instructional_labs"] = labs.receipt_block(resolved_plan, staged_labs, staged_downloads,
                                                           lab_measurements)
    problems = rr_check.validate_receipt(receipt)
    if problems:
        _refuse("the composed production receipt does not validate against its own governed shape:\n"
                "  - " + "\n  - ".join(problems))
    receipt_path = target_p.joinpath(*RECEIPT_REL.split("/"))
    art.dump_yaml(receipt, receipt_path)
    return {"idempotent": False, "course_root": str(final_target), "receipt": receipt,
            "source_digest": source_digest, "receipt_sha256": file_digest(str(receipt_path)),
            "private_digest": _load_private_digest(str(state_dir)),
            "evidence_sha256": file_digest(str(target_p.joinpath(*RENDER_EVIDENCE_REL.split("/")))),
            "preview": str(Path(final_target) / "_site" / "index.html"),
            "advisory_notes": advisories}


def _run_report(resolved_plan, approval, measurements, advisories, staged_assets, lab_lines=None):
    course = (resolved_plan.get("course") or {}).get("title")
    lines = [
        "# Run identity", "",
        "- Operation: `course_draft` (kernel %s), resolved runbook `%s`." % (KERNEL_VERSION, RUNBOOK_REF),
        "- Course: %s — approval `%s` by %s (recorded by %s) [%s]."
        % (course, approval.get("approval_id"), approval.get("approved_by"),
           approval.get("recorded_by"), approval.get("decision_source")),
        "- Prose authorship: %s (private provenance; student-visible surfaces carry none of it)."
        % PROVENANCE_LABEL,
        "- One approval covered charter confirmation, local draft generation, internal checking and "
        "repair, and the disabled-execution local preview. Retries and rerenders under this unchanged "
        "plan and target need no new approval.",
        "", "# Changed files", "",
        "- The approved target root: presentation files (_quarto.yml, stylesheet, landing, syllabus, "
        "schedule, resources, notes index), %d byte-preserved unit page(s), %d staged figure(s), the "
        "local _site preview, and this run's private records under _state/course_draft/."
        % (len(measurements), len(staged_assets)),
        "", "# Unresolved issues", "",
        "- Content correctness, pedagogical adequacy, rendered accessibility conformance, source "
        "rights, and release remain unresolved human decisions — doubly so for model-authored prose.",
        "", "# Warnings", "",
    ]
    if advisories:
        lines.append("- ADVISORY NOTES (%d) — advisory by preserved doctrine, surfaced in full, never a "
                     "gate:" % len(advisories))
        lines += ["  - [%s] %s: %s" % (a.get("unit_id"), a.get("kind"), a.get("detail"))
                  for a in advisories]
    else:
        lines.append("- No advisory note was recorded; advisory floors remain advisory either way.")
    lines += [
        "", "# Gates", "",
        "- Authorization: one plan-bound human approval (%s), measured and matched before any write."
        % approval.get("approval_id"),
        "- Production scope: every unit verified within its approved ranges before promotion:",
    ]
    for row in measurements:
        lines.append("  - %s: %d words, %d visual(s), %d worked example(s) against %s-%s words / %s-%s "
                     "visuals / floor %s example(s)."
                     % (row["unit_id"], row["prose_words"], row["meaning_bearing_visuals"],
                        row["worked_examples"], row["scope"]["prose_words"][0],
                        row["scope"]["prose_words"][1], row["scope"]["meaning_bearing_visuals"][0],
                        row["scope"]["meaning_bearing_visuals"][1], row["scope"]["worked_examples_floor"]))
    if lab_lines:
        lines += list(lab_lines)
    lines += [
        "- A passing check is evidence, not human acceptance; this report establishes no promotion, "
        "verification, or release authority.",
        "", "## Visual decision summary", "",
    ]
    by_unit = {}
    for asset in staged_assets:
        by_unit.setdefault(str(asset.get("unit_id")), []).append(asset)
    for row in measurements:
        assets = by_unit.get(str(row["unit_id"])) or []
        lines.append("- %s: %d manifest-bound figure(s) staged by content verification%s."
                     % (row["unit_id"], len(assets),
                        " (" + "; ".join(str(a.get("caption")) for a in assets) + ")" if assets else ""))
    lines += [
        "", "# Human-reserved decisions", "",
        "- Publication, deployment, LMS writes, release, correctness acceptance, accessibility "
        "sign-off, and rights determinations are separate and stay with the human owner.",
        "- Evaluating this draft is open and human-reserved; nothing this run produced is reported "
        "release-ready.",
    ]
    return "\n".join(lines)


# =====================================================================================================
# THE LOCAL PREVIEW — disabled-execution Quarto, confined to the draft tree
# =====================================================================================================
_RENDERED_SCAN_SUFFIXES = (".html", ".txt", ".xml", ".json", ".svg")


def _scan_staged_site(stage_output, forbidden_names=()):
    """The public-separation scan over a STAGED rendered site, before it replaces anything."""
    errors = []
    for dirpath, dirnames, filenames in os.walk(str(stage_output)):
        dirnames[:] = sorted(dirnames)
        for name in sorted(filenames):
            if not name.endswith(_RENDERED_SCAN_SUFFIXES):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, str(stage_output)).replace("\\", "/")
            with io.open(full, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            for what, matched in sep_check.scan_text(text, forbidden_names=forbidden_names):
                errors.append("%s: staged rendered output carries %s: %r" % (rel, what, matched))
    return errors


def _owned_tree_removable(path, label):
    """Refuse to remove anything that is not a plain owned directory: a symlinked or junction-backed
    path is never followed, removed, or overwritten by cleanup. The link test comes BEFORE the absence test, which
    does not follow links (os.path.lexists): a dangling link is a link standing at the path, never "nothing there"."""
    path = Path(path)
    if not os.path.lexists(str(path)):
        return False
    if art._is_link_like(path):
        _refuse("%s at %s is a symlink or junction — it is never followed, removed, or overwritten; "
                "a human inspects it" % (label, path))
    art._assert_no_symlinks(path, label)
    return True


def _drop_owned_tree(path, label):
    if _owned_tree_removable(path, label):
        _remove_own_tree(str(path))


def _write_render_transaction(course_root, record):
    """Write the rerender transaction marker ATOMICALLY (tmp + replace) before the first rename."""
    path = Path(course_root).joinpath(*RENDER_TX_REL.split("/"))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = str(path) + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(record, fh, sort_keys=False, allow_unicode=True, width=110)
    os.replace(tmp, str(path))


def _load_render_transaction(course_root):
    """The rerender transaction marker, or None. A malformed marker is REPORTED, never guessed at."""
    path = Path(course_root).joinpath(*RENDER_TX_REL.split("/"))
    if not path.is_file():
        return None
    if art._is_link_like(path):
        _refuse("the rerender transaction marker at %s is a link — refused for human inspection" % path)
    try:
        with io.open(str(path), encoding="utf-8") as fh:
            record = yaml.safe_load(fh) or {}
    except yaml.YAMLError as exc:
        _refuse("STOP AND FLAG: the rerender transaction marker at %s is not parseable YAML (%s). "
                "Corrupted recovery evidence is reported and left byte-for-byte intact; a human "
                "inspects the draft's preview state." % (path, " ".join(str(exc).split())[:160]))
    if not isinstance(record, dict) or record.get("schema_type") != RENDER_TX_SCHEMA:
        _refuse("STOP AND FLAG: the record at %s is not a Course Draft rerender transaction marker — "
                "refused for human inspection" % path)
    problems = rr_check.validate_render_transaction(record)
    if problems:
        _refuse("STOP AND FLAG: the rerender transaction marker does not validate against its own "
                "governed shape:\n  - " + "\n  - ".join(problems[:4]))
    return record


def _run_quarto(cmd, timeout, cwd=None):
    """subprocess.run(cmd, capture_output=True, text=True), BOUNDED, for one local Quarto call.

    Quarto's output is decoded as UTF-8 (what Quarto writes), with replacement for anything that is not.
    Past `timeout` seconds the call's WHOLE process tree is stopped and subprocess.TimeoutExpired is raised:
    Quarto's launcher runs its work in a child process that holds the output pipes, so subprocess.run's own
    timeout, which kills the launcher alone and then reads the pipes to their end, would go on waiting for that
    child. On Windows the tree is ended by `taskkill /T` on this call's own pid; elsewhere the call runs in a
    session of its own and that process group is killed. Nothing outside the call's own tree is touched."""
    posix = os.name != "nt"
    proc = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            encoding="utf-8", errors="replace", start_new_session=posix)
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if posix:
            import signal  # noqa: PLC0415  (POSIX only)
            with contextlib.suppress(OSError):
                os.killpg(proc.pid, signal.SIGKILL)
        else:
            with contextlib.suppress(OSError, subprocess.SubprocessError):
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=60)
        with contextlib.suppress(OSError):
            proc.kill()
        # drain what the stopped tree wrote; a pipe some escaped process still holds is abandoned, not awaited
        with contextlib.suppress(subprocess.TimeoutExpired, OSError, ValueError):
            proc.communicate(timeout=30)
        raise
    return subprocess.CompletedProcess(cmd, proc.returncode, stdout, stderr)


def _render_tree(course_root, forbidden_names=(), run_id=None, approval=None, expected=None):
    """Render the draft's local preview: rendered INTO an owned deterministic staging directory,
    scanned and validated THERE, its evidence written, and only then swapped in over the existing
    good preview — which is retained at an owned deterministic path as rollback state until the
    complete operation has succeeded.

    THE SWAP IS TWO RENAMES, AND A PROCESS CAN DIE BETWEEN THEM. It is therefore bracketed by a
    governed transaction marker written before the first rename and removed only after the last, so
    the next invocation can explain and finish the swap from on-disk state alone — without relying on
    any `except`/`finally` block having run. Writes only the draft tree's _site output and its own
    private records; every working path lives inside the draft's private state, so no byte lands
    outside the approved root."""
    course_root = Path(course_root)
    # SWEEP BEFORE ANY READ inside the tree — including its own project configuration
    art._assert_no_symlinks(course_root, "draft course root")
    config_path = course_root / "_quarto.yml"
    if not config_path.is_file():
        _refuse("the draft tree carries no _quarto.yml to render")
    with io.open(str(config_path), encoding="utf-8") as fh:
        config = yaml.safe_load(fh) or {}
    execute = (config or {}).get("execute") or {}
    if execute.get("enabled") is not False:
        _refuse("the draft's project configuration does not disable code execution")
    # The configuration's KEYS are walked (art.render_hook_key_hits), never its dumped text, so a title such as
    # "Course profile: overview" is not a `profile:` hook (CD65); a real hook key at any depth still refuses.
    hooks = art.render_hook_key_hits(config)
    if hooks:
        _refuse("the draft's project configuration carries a render hook/filter key %r (at %s)" % hooks[0])
    quarto = art._system_quarto(course_root)
    # Quarto writes UTF-8, so its output is decoded as UTF-8 whatever the console's code page; and a probe or a render
    # that does not finish within its bound is a named refusal, never a wait without end (_run_quarto; CD66).
    try:
        version_proc = _run_quarto([str(quarto), "--version"], QUARTO_VERSION_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        _refuse("system Quarto did not return a version within %d seconds: %s"
                % (QUARTO_VERSION_TIMEOUT_SECONDS, quarto))
    version = (version_proc.stdout or "").strip()
    if version_proc.returncode != 0 or not version:
        _refuse("system Quarto did not return a version: %s" % quarto)
    state_dir = course_root.joinpath(*STATE_DIRNAME.split("/"))
    state_dir.mkdir(parents=True, exist_ok=True)
    # DETERMINISTIC OWNED WORKING PATHS: the next invocation finds them without being told, and each
    # is swept and proven owned before it is ever removed.
    stage_root = course_root.joinpath(*RENDER_STAGE_REL.split("/"))
    _drop_owned_tree(stage_root, "a stale rerender staging directory")
    stage_source = stage_root / "source"
    output_root = course_root / "_site"
    evidence_path = course_root.joinpath(*RENDER_EVIDENCE_REL.split("/"))
    previous = course_root.joinpath(*PREVIOUS_SITE_REL.split("/"))
    previous_evidence_path = course_root.joinpath(*PREVIOUS_EVIDENCE_REL.split("/"))
    tx_path = course_root.joinpath(*RENDER_TX_REL.split("/"))
    _drop_owned_tree(previous, "a stale displaced-preview directory")
    displaced = False
    displaced_move = None
    previous_evidence = None
    keep_remnants = False
    try:
        shutil.copytree(str(course_root), str(stage_source),
                        ignore=shutil.ignore_patterns("_site", "_state", ".quarto", "_freeze"))
        cmd = [str(quarto), "render", ".", "--output-dir", "staged-local-output", "--no-execute"]
        try:
            proc = _run_quarto(cmd, QUARTO_RENDER_TIMEOUT_SECONDS, cwd=str(stage_source))
        except OSError as exc:
            _refuse("the local Quarto preview could not start: %s" % exc)
        except subprocess.TimeoutExpired:
            # _run_quarto has already stopped the render's process tree; nothing was promoted, so the preview stands
            _refuse("the local Quarto preview did not finish within %d seconds and was stopped; nothing was promoted "
                    "and the existing preview, if any, was left untouched" % QUARTO_RENDER_TIMEOUT_SECONDS)
        if proc.returncode != 0:
            _refuse("the local Quarto preview failed (exit %d); the existing preview, if any, was "
                    "left untouched: %s" % (proc.returncode, (proc.stderr or proc.stdout)[-1200:]))
        stage_output = stage_source / "staged-local-output"
        if not stage_output.is_dir():
            _refuse("Quarto reported success but produced no staged output")
        art._assert_no_symlinks(stage_root, "staged preview output")
        # the STAGED site is scanned and validated BEFORE it replaces the existing good preview
        staged_hits = _scan_staged_site(stage_output, forbidden_names=forbidden_names)
        if staged_hits:
            _refuse("the staged rendered preview carries machine/governance terminology and was NOT "
                    "promoted; the existing preview is untouched:\n  - "
                    + "\n  - ".join(staged_hits[:8]))
        if expected is not None:
            # a lab draft: every lab page rendered, every download copied byte-identical, nothing rendered
            # from a download, and nothing unmanifested beside one — measured BEFORE promotion
            lab_hits = labs.rendered_problems(stage_output, expected, forbidden_names=forbidden_names)
            if lab_hits:
                _refuse("the staged rendered preview does not carry the lab draft as approved and was NOT "
                        "promoted; the existing preview is untouched:\n  - " + "\n  - ".join(lab_hits[:8]))
        output_digest, output_rows = art._tree_digest(stage_output)
        evidence = {
            "schema_type": RENDER_EVIDENCE_SCHEMA,
            "surface": "local_draft_preview",
            "quarto_version": version,
            "quarto_executable": str(quarto),
            "quarto_executable_sha256": art._file_sha256(quarto),
            "command": "quarto render . --output-dir <staged-local-output> --no-execute",
            "code_execution": "disabled",
            "output_digest": output_digest,
            "output_files": [r[0] for r in output_rows],
            "write_set": "the draft tree's _site output and this private evidence record only",
            "posture": "local preview evidence only; no publication, deployment, LMS, or release claim",
        }
        problems = rr_check.validate_render_evidence(evidence)
        if problems:
            _refuse("the composed render evidence does not validate against its own governed shape "
                    "(nothing was promoted):\n  - " + "\n  - ".join(problems))
        # the previous evidence is preserved at an owned deterministic path FIRST, so a crash after
        # the evidence is overwritten can still restore the pre-rerender state exactly
        if evidence_path.is_file():
            with io.open(str(evidence_path), "rb") as fh:
                previous_evidence = fh.read()
            with io.open(str(previous_evidence_path), "wb") as fh:
                fh.write(previous_evidence)
        # THE TRANSACTION OPENS HERE — before any rename, atomically, describing exactly what the
        # swap will do and how each intermediate state is to be read.
        transaction = {
            "schema_type": RENDER_TX_SCHEMA,
            "kernel_version": KERNEL_VERSION,
            "approval_id": (approval or {}).get("approval_id"),
            "plan_digest": (approval or {}).get("plan_digest"),
            "run_id": run_id,
            "course_root": str(course_root).replace("\\", "/"),
            "staged_output": RENDER_STAGE_REL + "/source/staged-local-output",
            "previous_site": PREVIOUS_SITE_REL,
            "previous_evidence": PREVIOUS_EVIDENCE_REL if previous_evidence is not None else None,
            "expected_output_digest": output_digest,
            "evidence_sha256": None,
            "opened": _now(),
            "meaning": "an owned rerender transaction: the preview swap is two renames, and this "
                       "marker plus the deterministic staged/displaced paths let the next invocation "
                       "explain and finish the swap from on-disk state alone, without relying on any "
                       "except/finally block having run.",
        }
        problems = rr_check.validate_render_transaction(transaction)
        if problems:
            _refuse("the composed rerender transaction marker does not validate against its own "
                    "governed shape (nothing was promoted):\n  - " + "\n  - ".join(problems))
        _write_render_transaction(course_root, transaction)
        art.dump_yaml(evidence, evidence_path)
        _write_render_transaction(course_root, dict(
            transaction, evidence_sha256=file_digest(str(evidence_path))))
        if output_root.exists():
            # T4: the earlier preview is moved aside ReadOnly-aware (_move_owned_tree)
            displaced_move = _move_owned_tree(str(output_root), str(previous), "the preview displacement")
            displaced = True                              # ---- CRASH WINDOW A (no _site) ----
        art._replace_directory_with_retry(stage_output, output_root)  # ---- CRASH WINDOW B ----
        # rollback state is discarded only after the complete operation has succeeded; the marker
        # goes last, so its presence always means "the swap may be unfinished".
        _drop_owned_tree(previous, "the displaced preview")
        with contextlib.suppress(OSError):
            os.unlink(str(previous_evidence_path))
    except BaseException as failure:
        # best-effort in-process rollback; the transaction marker is what makes recovery deterministic
        # when this handler never runs at all
        rolled_back = False
        rollback_error = None
        if displaced and previous.exists() and not output_root.exists():
            try:
                os.replace(str(previous), str(output_root))
                rolled_back = True
            except OSError as exc:
                rollback_error = exc
        if previous_evidence is not None:
            with contextlib.suppress(OSError):
                with io.open(str(evidence_path), "wb") as fh:
                    fh.write(previous_evidence)
        if displaced and not rolled_back and os.path.lexists(str(previous)):
            # THE DISPLACED PREVIEW IS THE ONLY GOOD ONE. The earlier preview was moved aside and did not come back
            # (the rollback rename failed, or a preview already stands at _site), so the cleanup below would delete
            # the one good preview and the marker that explains the state. Nothing is removed - not the displaced
            # preview, its evidence copy, the marker, or the staging directory - and the refusal names what was kept.
            # The next rerender finds the marker with this run's failure already recorded and stops and flags.
            keep_remnants = True
            raise art.AuthoringRuntimeError(
                "STOP AND FLAG: the rerender failed (%s) after the earlier preview was moved aside, and %s. Nothing "
                "was removed: the earlier preview is kept at %s and the rerender transaction marker at %s. A human "
                "restores the preview (it belongs at %s) and then removes the marker; until then the next rerender "
                "stops and flags."
                % (" ".join(str(failure).split())[:300] or type(failure).__name__,
                   "it could not be put back (%s)" % rollback_error if rollback_error is not None
                   else "a preview already stands where it would go back",
                   previous, tx_path, output_root)) from failure
        with contextlib.suppress(OSError, art.AuthoringRuntimeError):
            _drop_owned_tree(previous, "the displaced preview")
            os.unlink(str(previous_evidence_path))
            os.unlink(str(tx_path))
        if rolled_back:
            # T4: at rest at _site again, the earlier preview gets back the attribute its move cleared
            try:
                _put_readonly_back(str(output_root), displaced_move, "the preview rollback")
            except art.AuthoringRuntimeError as restore_error:
                _refuse("the rerender failed (%s); the previous preview came back to %s, and %s"
                        % (failure, output_root, restore_error))
        raise
    finally:
        if not keep_remnants:
            with contextlib.suppress(OSError, art.AuthoringRuntimeError):
                _drop_owned_tree(stage_root, "the rerender staging directory")
    with contextlib.suppress(OSError):
        os.unlink(str(tx_path))
    return evidence


def _frozen_approval_identity(course_root):
    """The draft's frozen approval copy, read for IDENTITY ONLY — enough to acquire the right
    per-approval lock before anything else is measured, and specifically without requiring _site to
    exist (a crash mid-swap leaves none). It is never authority: the live record is verified under
    the lock before any recovery write."""
    course_root = Path(course_root)
    art._assert_no_symlinks(course_root, "draft course root")
    copy_path = course_root.joinpath(*STATE_DIRNAME.split("/")) / "approval_record.yml"
    if not copy_path.is_file():
        _refuse("the draft carries no private approval record; a rerender verifies against the "
                "approved operation")
    with io.open(str(copy_path), encoding="utf-8") as fh:
        frozen = yaml.safe_load(fh) or {}
    if not isinstance(frozen, dict) or not APPROVAL_ID_RX.match(str(frozen.get("approval_id") or "")):
        _refuse("the draft's private approval record carries no usable approval identity")
    return frozen


def _run_events(approval, base, run_id):
    """Every recorded event of ONE run, in order — the ledger view recovery reasons over."""
    _path, record = load_ledger(approval, base)
    findings = verify_ledger(record, approval)
    if findings:
        _refuse("the approval's attempt history does not verify: %s" % findings[0])
    return [e for e in record.get("events") or [] if str(e.get("run_id") or "") == run_id]


def _completed_recovery_terminal(approval, base, run_id):
    """The single `rerendered` terminal a run ALREADY carries, or None.

    Recovery records its terminal FIRST and removes the owned remnants afterwards, so a process
    death between those two steps leaves exactly this: a valid terminal plus a standing transaction
    marker and no unsettled attempt. That is a state the approved lifecycle DOES produce, and the
    next invocation settles it by cleanup alone rather than flagging it.

    Recognizing it requires a run whose history is UNIQUELY explainable — exactly one rerender-mode
    attempt and exactly one terminal, and that terminal a `rerendered`. A run with no terminal,
    several terminals, a duplicated or foreign mix, or a non-rerender attempt returns None, and the
    caller STOP-AND-FLAGs without removing anything."""
    events = _run_events(approval, base, run_id)
    if not events:
        return None
    attempts = [e for e in events if e.get("event") == E_ATTEMPT]
    terminals = [e for e in events if e.get("event") in (E_PRODUCED, E_FAILED, E_RERENDERED)]
    if len(attempts) != 1 or len(terminals) != 1:
        return None
    if terminals[0].get("event") != E_RERENDERED:
        return None
    if str(attempts[0].get("mode") or "") != MODE_RERENDER:
        return None
    return terminals[0]


def _recover_render_transaction(course_root, approval, base, stamp):
    """Finish or undo an interrupted preview swap DETERMINISTICALLY, from on-disk state alone.

    Called under the per-approval lock AFTER the canonical live authority has been verified, and
    before the tree is measured (a crashed swap can leave no _site at all). Resolves the marker plus
    the staged output, the evidence, the ledger, and the digests to exactly one outcome:

      * the promotion COMPLETED (the _site matches the transaction's expected digest) — the finished
        rerender is settled in history and the owned remnants are removed;
      * the promotion did NOT complete (no _site, or the previous preview still standing) — the
        previous good preview and its evidence are restored and the attempt settles as failed;
      * the terminal is ALREADY RECORDED and only the remnants remain — recovery itself records
        before it cleans up, so a death between those two steps is a lifecycle-produced state, not
        an impossible one: it is settled by removing the validated owned remnants and NOTHING is
        appended a second time (this seam is idempotent under repeated interruption);
      * anything else — STOP AND FLAG, refused for human inspection with nothing removed.

    Returns a short description of what it did, or None when there was no transaction to recover.
    """
    course_root = Path(course_root)
    if not course_root.is_dir():
        return None
    transaction = _load_render_transaction(course_root)
    if transaction is None:
        return None
    if str(transaction.get("approval_id") or "") != str(approval.get("approval_id") or "") \
            or str(transaction.get("plan_digest") or "") != str(approval.get("plan_digest") or "") \
            or os.path.normcase(os.path.abspath(str(transaction.get("course_root") or ""))) \
            != os.path.normcase(str(course_root)):
        _refuse("STOP AND FLAG: the rerender transaction marker in this draft names approval %r at "
                "%r and does not describe this draft under this approval — nothing is restored, "
                "removed, or settled; a human inspects it"
                % (transaction.get("approval_id"), transaction.get("course_root")))
    output_root = course_root / "_site"
    previous = course_root.joinpath(*PREVIOUS_SITE_REL.split("/"))
    previous_evidence = course_root.joinpath(*PREVIOUS_EVIDENCE_REL.split("/"))
    stage_root = course_root.joinpath(*RENDER_STAGE_REL.split("/"))
    tx_path = course_root.joinpath(*RENDER_TX_REL.split("/"))
    expected = str(transaction.get("expected_output_digest") or "")
    for path, label in ((output_root, "the draft's preview"), (previous, "the displaced preview"),
                        (stage_root, "the rerender staging directory")):
        if os.path.lexists(str(path)) and art._is_link_like(path):
            _refuse("STOP AND FLAG: %s at %s is a symlink or junction — recovery never follows, "
                    "removes, or overwrites it" % (label, path))
    site_digest = None
    if output_root.is_dir():
        art._assert_no_symlinks(output_root, "the draft's preview")
        site_digest, _rows = art._tree_digest(output_root)

    dangling = _dangling_attempt(approval, base)
    run_id = str(transaction.get("run_id") or "")
    # EVERY rerender appends its attempt BEFORE it renders, and every settlement removes this marker
    # only AFTER recording its terminal. So a marker whose run has no unsettled attempt is one of
    # exactly two things: the remnant of a recovery that recorded its terminal and died before it
    # could clean up — which this lifecycle DOES produce — or a state it cannot explain. The first is
    # settled by cleanup alone; only the second is flagged.
    if dangling is None or str(dangling.get("run_id") or "") != run_id \
            or str(dangling.get("mode") or "") != MODE_RERENDER:
        settled = _completed_recovery_terminal(approval, base, run_id)
        evidence_path = course_root.joinpath(*RENDER_EVIDENCE_REL.split("/"))
        evidence_sha = str(transaction.get("evidence_sha256") or "")
        problems = []
        if settled is None:
            problems.append("this approval's history records neither an unsettled rerender attempt "
                            "for the run nor a single completed rerender terminal for it")
        else:
            # EXACT agreement or nothing: marker, recorded terminal, and what actually stands on
            # disk must all describe the same promoted preview and the same render evidence.
            if not expected:
                problems.append("the marker records no expected output digest")
            elif site_digest != expected:
                problems.append("the standing preview does not match the marker's expected output "
                                "digest")
            if str(settled.get("output_digest") or "") != str(site_digest or ""):
                problems.append("the recorded terminal's output digest is not the standing preview's")
            if not evidence_sha:
                problems.append("the marker records no render-evidence digest")
            elif str(settled.get("evidence_sha256") or "") != evidence_sha:
                problems.append("the recorded terminal's evidence digest is not the marker's")
            elif not evidence_path.is_file() or file_digest(str(evidence_path)) != evidence_sha:
                problems.append("the standing render evidence does not hash to the recorded digest")
            if os.path.normcase(os.path.abspath(str(settled.get("target_root") or ""))) \
                    != os.path.normcase(str(course_root)):
                problems.append("the recorded terminal names a different target root (%r)"
                                % settled.get("target_root"))
        if problems:
            _refuse("STOP AND FLAG: a rerender transaction marker for run %r stands in this draft and "
                    "its state is not uniquely explainable:\n  - %s\nNothing was restored, removed, "
                    "or settled; a human inspects %s."
                    % (run_id, "\n  - ".join(problems), course_root))
        # COMPLETED RECOVERY AWAITING CLEANUP: the terminal is already durably recorded and every
        # digest agrees, so only the validated owned remnants are removed. No second terminal is
        # appended — repeating this seam is a no-op once the remnants are gone.
        _drop_owned_tree(previous, "the displaced preview")
        _drop_owned_tree(stage_root, "the rerender staging directory")
        with contextlib.suppress(OSError):
            os.unlink(str(previous_evidence))
        with contextlib.suppress(OSError):
            os.unlink(str(tx_path))
        return ("removed the owned remnants of a rerender whose terminal was already recorded — "
                "recovery was interrupted after it recorded and before it cleaned up")
    if site_digest == expected and expected:
        # PROMOTED: the swap completed; the finished rerender is recorded and the remnants removed.
        evidence_path = course_root.joinpath(*RENDER_EVIDENCE_REL.split("/"))
        if not evidence_path.is_file() \
                or file_digest(str(evidence_path)) != str(transaction.get("evidence_sha256") or ""):
            _refuse("STOP AND FLAG: the promoted preview matches the interrupted rerender, but its "
                    "render evidence does not hash to what the transaction recorded — the state is "
                    "not uniquely explainable and nothing is settled or removed")
        _append_event(approval, base, E_RERENDERED, run_id, at=stamp,
                      target_root=str(course_root).replace("\\", "/"),
                      output_digest=site_digest,
                      evidence_sha256=file_digest(str(evidence_path)),
                      detail="deterministic recovery: the interrupted rerender's promotion was "
                             "found complete and its finished terminal recorded")
        _drop_owned_tree(previous, "the displaced preview")
        _drop_owned_tree(stage_root, "the rerender staging directory")
        with contextlib.suppress(OSError):
            os.unlink(str(previous_evidence))
        with contextlib.suppress(OSError):
            os.unlink(str(tx_path))
        return "settled an already-promoted preview"

    if not output_root.exists() and previous.is_dir():
        # NOT PROMOTED (died between the two renames): the previous good preview comes back.
        art._assert_no_symlinks(previous, "the displaced preview")
        os.replace(str(previous), str(output_root))
        if previous_evidence.is_file():
            shutil.copyfile(str(previous_evidence), str(course_root.joinpath(
                *RENDER_EVIDENCE_REL.split("/"))))
            with contextlib.suppress(OSError):
                os.unlink(str(previous_evidence))
        _drop_owned_tree(stage_root, "the rerender staging directory")
        with contextlib.suppress(OSError):
            os.unlink(str(tx_path))
        _append_event(approval, base, E_FAILED, run_id, at=stamp,
                      detail="deterministic recovery: an interrupted rerender was found with its "
                             "promotion incomplete; the previous good preview was restored and the "
                             "attempt settles as failed")
        return "restored the previous good preview"

    if output_root.is_dir() and not previous.exists():
        # the swap never displaced anything (or an in-process rollback already restored it): the
        # standing preview must be the one the history already recorded, or the state is ambiguous.
        binding = _latest_render_binding(approval, base, _receipt_of(course_root))
        if binding is not None and site_digest == binding[0]:
            _drop_owned_tree(stage_root, "the rerender staging directory")
            with contextlib.suppress(OSError):
                os.unlink(str(previous_evidence))
            with contextlib.suppress(OSError):
                os.unlink(str(tx_path))
            _append_event(approval, base, E_FAILED, run_id, at=stamp,
                          detail="deterministic recovery: an interrupted rerender promoted nothing; "
                                 "the recorded preview still stands and the attempt settles as "
                                 "failed")
            return "confirmed the recorded preview and settled the interrupted attempt as failed"

    _refuse("STOP AND FLAG: an interrupted rerender left preview state this kernel cannot uniquely "
            "explain (transaction %r; _site %s; displaced preview %s). Nothing was restored, "
            "removed, or settled — a human inspects %s."
            % (run_id, "absent" if site_digest is None else "digest " + site_digest[:12],
               "present" if previous.exists() else "absent", course_root))


def _receipt_of(course_root):
    """The draft's production receipt as a mapping, or {} — a read-only helper for recovery."""
    path = Path(course_root).joinpath(*RECEIPT_REL.split("/"))
    if not path.is_file():
        return {}
    try:
        with io.open(str(path), encoding="utf-8") as fh:
            record = yaml.safe_load(fh) or {}
    except yaml.YAMLError:
        return {}
    return record if isinstance(record, dict) else {}


def _bound_authority_source(course_root, approval, what, base=None, prior=None):
    """The CANONICAL AUTHORITY SOURCE this draft was produced from — read from the production receipt
    ONLY after the receipt's bytes are corroborated against the hash-chained history.

    The binding itself lives in the receipt, which sits inside the draft tree and is therefore
    editable; what makes it AUTHORITY is the produced event's `receipt_sha256` in the harness
    repository's attempt history. Trusting an uncorroborated receipt would let an edited one re-point
    the canonical source at a clone, so the corroboration happens HERE — before the binding is used
    and before the calling seam writes anything."""
    receipt_path = Path(course_root).joinpath(*RECEIPT_REL.split("/"))
    if not receipt_path.is_file():
        _refuse("this draft carries no production receipt; %s resolves its authority from the receipt "
                "this approval's history recorded" % what)
    if prior is None:
        prior = produced_event(approval, base)
    if prior is None:
        _refuse("no produced draft is recorded for approval %s in this repository's attempt history — "
                "a receipt nothing corroborates binds no canonical authority source"
                % approval.get("approval_id"))
    if file_digest(str(receipt_path)) != str(prior.get("receipt_sha256") or ""):
        _refuse("the production receipt does not hash to the one this approval's history recorded — an "
                "edited receipt cannot re-point the canonical authority source, and %s is refused "
                "before anything is read from it or written" % what)
    bound = _receipt_of(course_root).get("authority_source") or {}
    if not isinstance(bound, dict) or not str(bound.get("input_root") or ""):
        _refuse("this draft's receipt records no canonical authority source; it predates the authority "
                "binding, so %s cannot resolve the live record it must rest on — re-produce it under "
                "its approval" % what)
    return bound


def _authority_source_problems(bound, observed):
    """Field-by-field agreement between the BOUND canonical authority source and the one a seam just
    resolved: the input root by path identity, the three artifact references by exact filename."""
    problems = []
    for field in ("input_root", "approval_ref", "plan_ref", "summary_ref"):
        want, got = str(bound.get(field) or ""), str(observed.get(field) or "")
        if field == "input_root":
            same = bool(want) and bool(got) \
                and os.path.normcase(os.path.abspath(want)) == os.path.normcase(os.path.abspath(got))
        else:
            same = want == got
        if not same:
            problems.append("%s: the canonical authority source records %r and this run resolved %r"
                            % (field, want, got))
    return problems


def _verify_produced_tree(course_root, base):
    """Re-measure one produced draft tree against its approval's history: symlink sweep FIRST, then
    the genuine receipt (schema, kernel version, path identity, history-recorded hash), the source
    digest, the private-records digest, and the pinned presentation with its CSS. Returns
    (receipt, approval, prior_event, site_record, pres)."""
    art._assert_no_symlinks(course_root, "draft course root")
    receipt_path = course_root.joinpath(*RECEIPT_REL.split("/"))
    if not receipt_path.is_file():
        _refuse("course_root carries no Course Draft production receipt")
    with io.open(str(receipt_path), encoding="utf-8") as fh:
        receipt = yaml.safe_load(fh) or {}
    if not isinstance(receipt, dict) or receipt.get("schema_type") != RECEIPT_SCHEMA:
        _refuse("the record at %s is not a Course Draft production receipt" % RECEIPT_REL)
    if str(receipt.get("kernel_version") or "") != KERNEL_VERSION:
        _refuse("the production receipt records kernel_version %r; this kernel is %r — a foreign or "
                "future receipt is refused, never partially honoured"
                % (receipt.get("kernel_version"), KERNEL_VERSION))
    approval_copy = course_root.joinpath(*STATE_DIRNAME.split("/")) / "approval_record.yml"
    if not approval_copy.is_file():
        _refuse("the draft carries no private approval record; a rerender verifies against the "
                "approved operation")
    with io.open(str(approval_copy), encoding="utf-8") as fh:
        approval = yaml.safe_load(fh) or {}
    # The frozen private copy is still MEASURED, never trusted by location: it must validate as an
    # approval and must not be revoked. (Revocation recorded on the live input-root approval file is
    # enforced at the plan/produce/revise seams, which read that file; a revocation that reached this
    # tree through a revision's refreshed copy is enforced here too.)
    copy_problems = appr_check.validate_approval(
        {k: v for k, v in approval.items() if not str(k).startswith("_")})
    if copy_problems:
        _refuse("the draft's private approval copy does not validate as an approval:\n  - "
                + "\n  - ".join(copy_problems[:4]))
    if approval.get("revoked") is True:
        revocation = approval.get("revocation") or {}
        _refuse("the approval recorded with this draft was REVOKED by %s on %s — nothing renders "
                "under a revoked approval" % (revocation.get("revoked_by"),
                                              revocation.get("revoked_on")))
    prior = produced_event(approval, base)
    if prior is None:
        _refuse("no produced draft is recorded for approval %s in this repository's attempt history — "
                "a receipt nothing corroborates is refused" % approval.get("approval_id"))
    if file_digest(str(receipt_path)) != str(prior.get("receipt_sha256") or ""):
        _refuse("the production receipt does not hash to the one this approval's history recorded — a "
                "fabricated or edited receipt is refused")
    recorded_root = str(receipt.get("course_root") or "").replace("\\", "/")
    if os.path.normcase(os.path.abspath(recorded_root)) != os.path.normcase(str(course_root)):
        _refuse("the receipt records course_root %s and this tree stands at %s — a draft moved or "
                "copied elsewhere is not the approved operation's output, and rendering it is refused"
                % (recorded_root, course_root))
    source_digest, _rows = art._source_digest(course_root)
    if source_digest != str(receipt.get("source_digest") or ""):
        _refuse("the draft's source no longer matches its production receipt — a drifted source is "
                "refused; revise or re-produce under the approval instead of rendering modified bytes")
    private = _load_private_digest(str(course_root.joinpath(*STATE_DIRNAME.split("/"))))
    if private != str(prior.get("private_digest") or ""):
        _refuse("the draft's private governed records (the approved-plan and approval copies, the "
                "observations, the per-unit records) no longer match what this approval's history "
                "recorded — an edited private record is refused, not rendered")
    index = _profile_index(base)
    site = receipt.get("site_presentation") or {}
    _path, site_record, _sha = _resolve_pin(index, site.get("profile"), site.get("version"),
                                            "site_presentation")
    pres = _presentation(site_record, base)
    staged_css = course_root.joinpath(*pres["_css_staged_as"].split("/"))
    if not staged_css.is_file() or file_digest(str(staged_css)) != (site_record.get("site_presentation")
                                                                    or {}).get("css_asset", {}).get("sha256"):
        _refuse("the staged stylesheet does not correspond to the pinned site presentation")
    # THE PREVIEW BINDING: the latest production or rerender event states exactly what _site and the
    # render evidence must be. A _site that matches neither is a mutation nothing in the approved
    # lifecycle explains — refused for human inspection, never silently re-rendered over. An evidence
    # file that alone mismatches is the RECOGNIZED remnant of a rerender interrupted between its
    # evidence write and its promotion (the settled-failed run); the preview itself still matches its
    # recorded binding, so the mismatch is surfaced as a note and the next render rewrites the file.
    evidence_note = None
    binding = _latest_render_binding(approval, base, receipt)
    if binding is not None:
        output_digest, evidence_sha, _origin = binding
        site_dir = course_root / "_site"
        if not site_dir.is_dir():
            _refuse("the draft carries no _site preview although its history records one — a preview "
                    "removed outside the approved lifecycle is refused for human inspection")
        site_digest, _site_rows = art._tree_digest(site_dir)
        if site_digest != output_digest:
            # EXACTLY ONE state legitimately explains a preview that differs from its recorded
            # binding: a rerender hard-interrupted after its atomic promotion, whose terminal event
            # is still dangling. The settlement path verifies that state against the render evidence
            # and records (or refuses) it BEFORE any new render; anything without that explanation
            # refuses here.
            dangling = _dangling_attempt(approval, base)
            if dangling is None or str(dangling.get("mode") or "") != MODE_RERENDER:
                _refuse("the draft's _site does not match the preview its history last recorded — a "
                        "preview mutated outside the approved lifecycle is refused for human "
                        "inspection, never silently re-rendered over")
        evidence_path = course_root.joinpath(*RENDER_EVIDENCE_REL.split("/"))
        if not evidence_path.is_file() or file_digest(str(evidence_path)) != evidence_sha:
            evidence_note = ("the render-evidence file does not hash to the one the history last "
                            "recorded — the recognized remnant of a rerender interrupted before "
                            "promotion; the preview matches its recorded binding, and this render "
                            "rewrites the evidence")
    return receipt, approval, prior, site_record, pres, evidence_note


def _plain_file_name(name):
    """A bare file name: no folder, root, drive, stream or traversal part, and nothing Windows would trim."""
    text = str(name or "")
    return bool(text) and text not in (".", "..") and text == text.strip().rstrip(".") \
        and not any(ch in text for ch in "/\\:\x00")


def _approved_plan_path(input_root, approval_file, bound, plan_ref):
    """The approved plan artifact's PERMITTED PATH, established before anything opens it, for a bound and an unbound
    plan alike (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001). Returns (path, None), or (None, the refusal).

    The approved plan is the regular file whose bare name the canonical authority source records (the draft's receipt,
    believed only once its bytes are corroborated against this approval's hash-chained history), standing beside the
    live approval, which _resolve_under has already confined under the input root. The live approval must name exactly
    that file, not merely a path ending in its name. No symbolic link or junction may stand at that name or on the way
    to it from the input root, whatever it points at: a byte-identical copy behind a link is still not the file at the
    permitted path, so a matching content digest does not waive the path. Only names and link metadata are read (lstat,
    and a resolve of a path already shown to hold no link); nothing is opened and nothing is written."""
    ref = str(bound.get("plan_ref") or "")
    if not _plain_file_name(ref):
        return None, ("PLAN PATH REFUSED: the canonical authority source records plan_ref %r, which is not a bare file "
                      "name, so the approved plan has no permitted path; nothing was opened" % ref)
    if str(plan_ref or "") != ref:
        return None, ("PLAN PATH REFUSED: the live approval names plan_ref %r, and the canonical authority source this "
                      "draft was produced from records the plan file %r - the approved plan is opened only under that "
                      "exact name beside the live approval; nothing was opened" % (plan_ref, ref))
    root = Path(input_root)
    path = Path(approval_file).parent / ref
    try:
        parts = path.relative_to(root).parts
    except ValueError:
        return None, ("PLAN PATH REFUSED: the approved plan's path %s is not inside the input root %s; nothing was "
                      "opened" % (path, root))
    step = root
    for part in parts:
        step = step / part
        if os.path.lexists(str(step)) and art._is_link_like(step):
            where = "at the approved plan's own name" if step == path else "on the way to the approved plan"
            return None, ("PLAN PATH REFUSED: a symbolic link or junction stands %s (%s) - the approved plan is opened "
                          "only as the regular file at its permitted path in the input root, never through a link, "
                          "whatever the link points at and whatever bytes lie behind it; nothing behind it was opened"
                          % (where, step))
    if os.path.lexists(str(path)):
        resolved = path.resolve()
        if os.path.normcase(str(resolved)) != os.path.normcase(str(path)):
            return None, ("PLAN PATH REFUSED: the approved plan's path %s resolves to %s - the approved plan is opened "
                          "only as the file at its permitted path; nothing was opened" % (path, resolved))
    return path, None


def _bound_rerender_preflight(course_root, frozen, input_root, approval_path, base):
    """The read-only re-measurement, BEFORE the per-approval lock, of a rerender whose live plan binds a saved
    syllabus reading (CURR-SYLLABUS-TO-PLAN-V01-002, corrected by V01-003 and by
    CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001).

    FIRST it establishes the plan's permitted path, opening nothing it has not confined: the approval path resolves
    under the input root; the canonical authority source the draft's receipt records - read only once the receipt's
    bytes are corroborated against this approval's hash-chained history - names this input root and this approval
    file, and the draft's frozen approval names the same plan file; and _approved_plan_path, the check the locked
    sequence also makes, finds the live approval naming exactly that bare file name, standing beside the approval as a
    regular file with no link at it or above it. Any other reference - absolute, traversing, a drive or rooted form, a
    sibling file, a link - is never opened here; the helper returns. It is then the locked measurement's to decide:
    under the lock, the live approval's agreement with the frozen copy and the artifact names refuse a substituted
    reference, and the same plan-path check refuses a link at or above the approved name before anything behind it is
    opened. None of this is authority; it only decides what may be read.

    ONLY THEN is the plan read. For a plan that carries `offering_binding`, a plan-checker failure refuses here (a
    malformed record-backed field is record-backed drift), and the binding is re-measured exactly as the locked check
    does (_offering_binding_block): drift already present refuses before the lock file or its folder, the history,
    recovery, settlement or the preview is touched. A plan without the binding returns here and is measured under the
    lock. So does anything these reads cannot establish, which the preflight neither admits nor refuses: the locked
    measurement re-reads it and decides, refusing what it cannot verify. It writes nothing, returns nothing and caches
    nothing, so it can never stand in for the locked check: the complete live authority, the binding included, is
    measured again under the lock, and a change made after this point is refused there."""
    try:
        # Only the draft's own receipt (its tree is link-swept), this repository's attempt history, the approval file
        # confined under the input root, and then the approved plan at its permitted path are read here; whatever they
        # cannot establish is left to the locked measurement, which re-reads it and decides.
        approval_file = art._resolve_under(input_root, approval_path, "approval path", must_exist=True)
        bound = _bound_authority_source(course_root, frozen, "a rerender", base)
        ref = str(bound.get("plan_ref") or "")
        if os.path.normcase(os.path.abspath(str(bound.get("input_root") or ""))) != os.path.normcase(str(input_root)) \
                or str(bound.get("approval_ref") or "") != approval_file.name \
                or not _plain_file_name(ref) or str(frozen.get("plan_ref") or "") != ref:
            return
        live = load_approval(str(approval_file))
        plan_artifact, path_problem = _approved_plan_path(input_root, approval_file, bound, live.get("plan_ref"))
        if path_problem or not plan_artifact.is_file():
            return
        live_plan = load_plan(str(plan_artifact))
    except Exception:  # noqa: BLE001  (only confined, permitted sources were read; the locked measurement decides)
        return
    plan = {k: v for k, v in live_plan.items() if not str(k).startswith("_")}
    if "offering_binding" not in plan:
        return
    shape = plan_check.validate_plan(plan)
    if shape:
        _refuse("the live resolved plan does not validate; nothing renders under an unverifiable plan:\n  - "
                + "\n  - ".join(shape[:4]))
    _offering_binding_block(plan, input_root, base)


def render_draft(course_root, approval_path=None, input_root=None, when=None):
    """Re-render one produced Course Draft's local preview under its unchanged approval.

    THE LIVE APPROVAL IS THE AUTHORITY: the frozen approval copy inside the draft is historical
    evidence of what was produced, not sufficient current authority. Under the per-approval lock this
    seam re-reads the LIVE recorded approval from the session input root and verifies that it
    validates, is not revoked, and agrees with the frozen copy and the produced history on approval
    id, plan digest, target, and human attribution — failing closed when it cannot be found or
    verified. (The approval and input-root arguments are agent-side details; no new human decision is
    asked.)

    A rerender is a GOVERNED ATTEMPT: attempt_started(mode=rerender) opens it and rerendered (or
    attempt_failed) terminates it, so a promoted preview can never exist without its history event —
    a hard interruption at any point settles deterministically on the next invocation. Before
    rendering, the tree's _site and render evidence are verified against the binding the latest
    production or rerender event recorded. The tree is swept for symlinks/junctions BEFORE anything
    inside it is read; a fabricated receipt or a drifted source refuses. The live plan artifact is
    opened only as the regular file at its permitted path - the exact name the canonical authority
    source records, beside the live approval, with no link at it or above it (_approved_plan_path).
    Rerendering needs no new approval.
    """
    base = ROOT
    raw_root = Path(course_root)
    if os.path.lexists(str(raw_root)) and art._is_link_like(raw_root):
        _refuse("course_root may not be a symlink or junction")
    course_root = raw_root.resolve()
    if not course_root.is_dir():
        _refuse("course_root must be an existing draft course root")
    # The same boundary the approved production run measured, re-measured: a rerender is part of the
    # approved operation, so it may not be pointed at a publication surface, an accepted or public
    # course tree, or this repository — whatever a receipt inside it may claim.
    if art._unsafe_authoring_target(course_root):
        _refuse("course_root %s names a publication, render-output, LMS, or private-production "
                "surface segment" % course_root)
    markers = art._public_project_markers_in_lineage(course_root.parent)
    if markers:
        _refuse("course_root %s sits inside a public course/site tree (%s)"
                % (course_root, ", ".join(markers[:3])))
    if art._paths_overlap(course_root, Path(base)):
        _refuse("course_root %s overlaps this repository" % course_root)
    if not str(approval_path or "").strip() or not str(input_root or "").strip():
        _refuse("a rerender measures the LIVE approval record: pass the session input root and the "
                "recorded approval file — the frozen copy inside the draft is historical evidence, "
                "not current authority")
    raw_input_root = Path(input_root)
    if os.path.lexists(str(raw_input_root)) and art._is_link_like(raw_input_root):
        _refuse("input_root may not be a symlink or junction")
    input_root = raw_input_root.resolve()
    if not input_root.is_dir():
        _refuse("input_root must exist and be a directory")
    # The live approval must live in a SESSION INPUT ROOT, disjoint from the draft: the draft's own
    # frozen copy (or any stale copy planted beside it) may never be nominated as the live authority.
    if art._paths_overlap(input_root, course_root):
        _refuse("input_root %s overlaps the draft tree — the LIVE approval is the session's recorded "
                "record, never a copy inside the draft it authorized" % input_root)
    # IDENTITY ONLY, and specifically without requiring _site to exist — a crash mid-swap leaves
    # none, and recovery must still be able to take the right lock.
    frozen = _frozen_approval_identity(course_root)
    stamp = _now(when)
    # A plan bound to a saved syllabus reading refuses drift that is already present BEFORE the lock is taken, so that
    # refusal writes nothing at all, not even the lock file; the binding is re-measured under the lock below. A path or
    # authority refusal, and a change landing after this point, are made under the lock, after only the lock's own
    # writes. The plan is read only at its permitted path (_approved_plan_path).
    _bound_rerender_preflight(course_root, frozen, input_root, approval_path, base)
    with approval_lock(frozen, base):
        # THE LIVE APPROVAL FIRST: nothing — not even a recovery write — happens before the canonical
        # live authority is resolved and measured under the lock.
        approval_file = art._resolve_under(input_root, approval_path, "approval path",
                                           must_exist=True)
        # THE AUTHORITY SOURCE the production bound: a rerender resolves to THAT record, not to a
        # copy of the packet standing somewhere else. A clone that still says "approved" after the
        # canonical record was revoked is not the live record. The binding is taken from the receipt
        # only once the receipt's bytes are corroborated against this approval's hash-chained
        # history, so an EDITED receipt cannot quietly re-point the canonical source at that clone.
        bound = _bound_authority_source(course_root, frozen, "a rerender", base)
        bound_root = str(bound.get("input_root") or "")
        if os.path.normcase(os.path.abspath(bound_root)) != os.path.normcase(str(input_root)):
            _refuse("the live approval must come from the canonical authority source this draft was "
                    "produced from (%s); %s is a different location, and a copied or relocated "
                    "packet is not the live record" % (bound_root, input_root))
        for field, actual in (("approval_ref", approval_file.name),):
            if str(bound.get(field) or "") != actual:
                _refuse("the live approval must be the recorded %s %r from the canonical authority "
                        "source; %r is not it" % (field, bound.get(field), actual))
        live = load_approval(str(approval_file))
        live_problems = appr_check.validate_approval(
            {k: v for k, v in live.items() if not str(k).startswith("_")})
        if live_problems:
            _refuse("the LIVE approval record does not validate; nothing renders under an "
                    "unverifiable authority:\n  - " + "\n  - ".join(live_problems[:4]))
        if live.get("revoked") is True:
            revocation = live.get("revocation") or {}
            _refuse("the LIVE approval was REVOKED by %s on %s (%s) — nothing renders under a revoked "
                    "approval, whatever the draft's frozen copy says"
                    % (revocation.get("revoked_by"), revocation.get("revoked_on"),
                       revocation.get("reason") or "no reason recorded"))
        for field in ("approval_id", "plan_digest", "approved_by", "recorded_by", "approved_on",
                      "course", "plan_ref", "summary_ref", "summary_sha256", "scope"):
            if str(live.get(field) or "") != str(frozen.get(field) or ""):
                _refuse("the LIVE approval's %s (%r) does not agree with the approval this draft was "
                        "produced under (%r) — a different decision authorizes nothing here"
                        % (field, live.get(field), frozen.get(field)))
        if str(live.get("target_root") or "").replace("\\", "/") \
                != str(frozen.get("target_root") or "").replace("\\", "/"):
            _refuse("the LIVE approval binds target %r and this draft was produced under %r — one "
                    "approval, one target" % (live.get("target_root"), frozen.get("target_root")))
        # its own plan and summary artifacts must stand beside it, and the summary must still hash to
        # what the human approved: a lone approval file in an arbitrary directory is not a session
        # record, and this is the same binding the produce and revise seams measure.
        summary_file = approval_file.parent / str(live.get("summary_ref") or "")
        plan_artifact = approval_file.parent / str(live.get("plan_ref") or "")
        for field, artifact in (("plan_ref", plan_artifact), ("summary_ref", summary_file)):
            if str(bound.get(field) or "") != artifact.name:
                _refuse("the live approval names %s %r, and the canonical authority source this "
                        "draft was produced from records %r — a rerender rests on the bound "
                        "artifacts, not on substitutes"
                        % (field, artifact.name, bound.get(field)))
        # THE PLAN'S PATH, ESTABLISHED BEFORE ITS CONTENTS ARE OPENED (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-
        # V01-001), for a bound and an unbound plan alike: the regular file under the exact name the canonical authority
        # source records, beside the live approval, with no link at it or on the way to it. A link there is refused
        # whatever it points at, a byte-identical copy behind it included, and nothing behind it is opened; the refusal
        # comes after only the lock's own writes.
        plan_artifact, path_problem = _approved_plan_path(input_root, approval_file, bound, live.get("plan_ref"))
        if path_problem:
            _refuse(path_problem)
        if not plan_artifact.is_file():
            _refuse("the live approval's plan artifact %r does not stand beside it — the recorded "
                    "approval is measured in its session input root, not in isolation"
                    % live.get("plan_ref"))
        # THE LIVE PLAN IS PARSED AND DIGESTED, not merely present: an approval whose plan artifact
        # has drifted binds a decision to material that no longer exists.
        live_plan = load_plan(str(plan_artifact))
        shape = plan_check.validate_plan({k: v for k, v in live_plan.items()
                                          if not str(k).startswith("_")})
        if shape:
            _refuse("the live resolved plan does not validate; nothing renders under an unverifiable "
                    "plan:\n  - " + "\n  - ".join(shape[:4]))
        if plan_digest(live_plan) != str(live.get("plan_digest") or ""):
            _refuse("PLAN DRIFT: the live resolved plan digests to %s… and the live approval binds "
                    "%s… — the canonical authority no longer describes the plan it approved"
                    % (plan_digest(live_plan)[:12], str(live.get("plan_digest") or "")[:12]))
        if not summary_file.is_file() \
                or file_digest(str(summary_file)) != str(live.get("summary_sha256") or ""):
            _refuse("the live approval's summary %r is missing or no longer hashes to what the human "
                    "approved — the binding a rerender rests on is gone" % live.get("summary_ref"))
        # A plan bound to a saved syllabus reading re-measures that reading here, before any recovery, settlement or
        # attempt: a changed record, configuration, route authority or syllabus refuses, and the exact bytes restore it.
        # This locked check is the one the run trusts; the preflight before the lock only refuses drift earlier.
        if "offering_binding" in live_plan:
            _offering_binding_block({k: v for k, v in live_plan.items() if not str(k).startswith("_")},
                                    input_root, base)
        # ONLY NOW may on-disk recovery and settlement write anything: an interrupted preview swap is
        # finished or undone deterministically from the transaction marker, and an unsettled attempt
        # buried under later runs is a history this module's own verifier refuses.
        recovery_note = _recover_render_transaction(course_root, live, base, stamp)
        dangling = _dangling_attempt(live, base)
        if dangling is not None:
            if str(dangling.get("mode") or "") == MODE_RERENDER:
                if _try_rerender_settlement(live, dangling, str(course_root), base, stamp) is None:
                    _append_event(live, base, E_FAILED, str(dangling.get("run_id")), at=stamp,
                                  detail="deterministic recovery before a rerender: an interrupted "
                                         "rerender promoted nothing and is settled as failed")
            else:
                settled = _try_terminal_settlement(live, dangling, str(course_root), base, stamp)
                if settled is None:
                    _append_event(live, base, E_FAILED, str(dangling.get("run_id")), at=stamp,
                                  detail="deterministic recovery before a rerender: a stale unsettled "
                                         "attempt was found with no completed new target and is "
                                         "settled as failed")
        receipt, frozen, prior, _site_record, pres, evidence_note = \
            _verify_produced_tree(course_root, base)
        # a lab draft rests on the lab authority, the proposal, the lab baseline and the site presentation its
        # receipt (hash-corroborated above) and its verified live plan bind: a withdrawn, changed, or substituted
        # one authorizes no further preview
        lab_gate = labs.rerender_problems(receipt, base, live_plan)
        if lab_gate:
            _refuse("the lab draft's rerender refuses before its attempt begins:\n  - " + "\n  - ".join(lab_gate))
        lab_block = receipt.get("instructional_labs") or {}
        expected = labs.expected_render(lab_block.get("staged_labs") or [],
                                        lab_block.get("staged_downloads") or [],
                                        staged_pages=receipt.get("staged_pages") or [],
                                        source_root=course_root) if lab_block else None
        names = (str(live.get("approved_by") or ""), str(live.get("recorded_by") or ""))
        _lpath, _lrecord = load_ledger(live, base)
        run_id = "cd-%s-attempt-%03d" % (str(live.get("approval_id") or "run"),
                                         len(_lrecord.get("events") or []) + 1)
        _append_event(live, base, E_ATTEMPT, run_id, at=stamp, mode=MODE_RERENDER,
                      target_root=str(course_root).replace("\\", "/"),
                      detail=("a rerender began under the live-verified approval"
                              + ("; recovery first " + recovery_note if recovery_note else "")
                              + ("; " + evidence_note if evidence_note else "")))
        completed = False
        failure = None
        evidence = None
        try:
            evidence = _render_tree(course_root, forbidden_names=names, run_id=run_id, approval=live,
                                    expected=expected)
            completed = True
        except art.AuthoringRuntimeError as exc:
            failure = str(exc)
            raise
        except Exception as exc:  # noqa: BLE001
            failure = "%s: %s" % (type(exc).__name__, exc)
            _refuse("the rerender failed before promotion; the existing preview is untouched and the "
                    "approval remains usable: %s" % failure)
        finally:
            if not completed:
                with contextlib.suppress(art.AuthoringRuntimeError):
                    _append_event(live, base, E_FAILED, run_id, at=stamp,
                                  detail=(failure or "the rerender did not complete")[:400])
        try:
            _append_event(live, base, E_RERENDERED, run_id, at=stamp,
                          target_root=str(course_root).replace("\\", "/"),
                          output_digest=evidence.get("output_digest"),
                          evidence_sha256=file_digest(
                              str(course_root.joinpath(*RENDER_EVIDENCE_REL.split("/")))),
                          detail="the local preview was re-rendered under the live-verified approval; "
                                 "the staged output was scanned before it replaced the previous "
                                 "preview")
        except Exception as exc:  # noqa: BLE001
            _refuse("STOP AND FLAG: the preview was re-rendered and promoted at %s, but its terminal "
                    "history event could not be recorded (%s). Nothing was rolled back; the next "
                    "invocation re-verifies the promoted preview against its render evidence and "
                    "settles the history deterministically." % (course_root, exc))
    return evidence
