#!/usr/bin/env python3
"""check:course_draft_runtime_records — structural governance of the Course Draft RUNTIME-EMITTED records.

The Course Draft kernel (scripts/_course_draft.py) emits six runtime record types that no artifact
contract fully specifies field-by-field in executable form: the production receipt
(course_draft_production_receipt, which BINDS the canonical live-authority source a later rerender
must resolve to), the local render evidence (course_draft_render_evidence), the per-unit records
(course_draft_unit_record), the page observations (course_draft_observations), the per-approval
attempt history (course_draft_approval_exercise), and the owned rerender transaction marker
(course_draft_render_transaction) that makes an interrupted preview swap recoverable from on-disk
state alone. This checker is their governed owner: it states each shape as code, the kernel validates
its OWN output against these functions before writing it (a kernel that composes a malformed record
refuses rather than persisting it), and the validator drives the same functions over produced trees
and adversarial degradations.

The exercise-history validation here is complete: version pinning (never silently normalized), the
event vocabulary and modes, contiguous sequence numbers, the hash chain (authoring_draft_grant's
_chain_link over the 0.4.0 seed), chain-head truncation detection, per-run ordering, the
one-initial-production rule, and revision lineage references.

Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import io
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import authoring_draft_grant as _adg  # noqa: E402  (the SINGLE chain-link primitive; not re-implemented)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_ID = "check:course_draft_runtime_records"

KERNEL_VERSION = "0.2.0"
RECEIPT_SCHEMA = "course_draft_production_receipt"
RENDER_EVIDENCE_SCHEMA = "course_draft_render_evidence"
UNIT_RECORD_SCHEMA = "course_draft_unit_record"
OBSERVATIONS_SCHEMA = "course_draft_observations"
EXERCISE_SCHEMA = "course_draft_approval_exercise"
LEDGER_VERSION = "0.4.0"
CHAIN_SEED = "course_draft_approval_exercise/0.4.0"

EVENTS = ("attempt_started", "produced", "attempt_failed", "recognized_prior_success", "rerendered")
# 0.4.0 grammar: rerenders are governed attempts too — attempt mode `rerender` terminates with a
# `rerendered` event (or `attempt_failed`), never with a production; produced and rerendered events
# bind the output they left behind (evidence_sha256, and output_digest on rerendered).
MODES = ("initial", "revision", "recovery", "rerender")
PRODUCED_MODES = ("initial", "revision", "recovery")
SHA_RX = re.compile(r"^[0-9a-f]{64}$")
APPROVAL_ID_RX = re.compile(r"^cda-[a-z0-9][a-z0-9.-]{2,80}$")
RUNBOOK_REF = "runbook:authoring:course_draft"

RECEIPT_REQUIRED = ("schema_type", "kernel_version", "runbook_ref", "produced_on", "course",
                    "course_root", "plan", "approval", "revision", "authority_source",
                    "site_presentation", "instructional_baseline", "units", "staged_pages",
                    "staged_assets", "page_observations", "advisory_notes", "checks",
                    "prose_provenance", "render", "source_digest", "source_files", "ceiling",
                    "limitations")
AUTHORITY_REQUIRED = ("input_root", "approval_ref", "plan_ref", "summary_ref")
RENDER_TX_SCHEMA = "course_draft_render_transaction"
RENDER_TX_REQUIRED = ("schema_type", "kernel_version", "approval_id", "plan_digest", "run_id",
                      "course_root", "staged_output", "previous_site", "expected_output_digest",
                      "opened", "meaning")
CEILING_KEYS = ("draft_only", "no_publish", "no_lms", "no_release")
EVIDENCE_REQUIRED = ("schema_type", "surface", "quarto_version", "quarto_executable",
                     "quarto_executable_sha256", "command", "code_execution", "output_digest",
                     "output_files", "write_set", "posture")
UNIT_REQUIRED = ("schema_type", "unit_id", "measurements", "approved_scope", "within_approved_scope",
                 "advisory_notes", "prose_provenance", "human_review")
MEASUREMENT_KEYS = ("prose_words", "meaning_bearing_visuals", "worked_examples")


def _sha_field(record, field, errors, what):
    value = str(record.get(field) or "")
    if not SHA_RX.match(value):
        errors.append("%s.%s is not a 64-hex digest" % (what, field))


def validate_receipt(receipt):
    """Everything structurally wrong with one production receipt. Empty list = well formed."""
    errors = []
    if not isinstance(receipt, dict):
        return ["the receipt is not a mapping"]
    if receipt.get("schema_type") != RECEIPT_SCHEMA:
        errors.append("schema_type %r is not %r" % (receipt.get("schema_type"), RECEIPT_SCHEMA))
    if str(receipt.get("kernel_version") or "") != KERNEL_VERSION:
        errors.append("kernel_version %r is not the governed %r — a foreign or future receipt is "
                      "refused, never partially honoured" % (receipt.get("kernel_version"),
                                                             KERNEL_VERSION))
    if str(receipt.get("runbook_ref") or "") != RUNBOOK_REF:
        errors.append("runbook_ref %r is not %r" % (receipt.get("runbook_ref"), RUNBOOK_REF))
    for field in RECEIPT_REQUIRED:
        if receipt.get(field) is None:
            errors.append("the receipt declares no %s" % field)
    plan = receipt.get("plan")
    if isinstance(plan, dict):
        if not str(plan.get("plan_id") or "").strip():
            errors.append("receipt.plan declares no plan_id")
        _sha_field(plan, "plan_digest", errors, "receipt.plan")
        _sha_field(plan, "syllabus_sha256", errors, "receipt.plan")
    elif plan is not None:
        errors.append("receipt.plan is not a mapping")
    approval = receipt.get("approval")
    if isinstance(approval, dict):
        aid = str(approval.get("approval_id") or "")
        if not APPROVAL_ID_RX.match(aid):
            errors.append("receipt.approval.approval_id %r is outside the safe id vocabulary" % aid)
        for field in ("approved_by", "recorded_by", "approved_on", "scope"):
            if not str(approval.get(field) or "").strip():
                errors.append("receipt.approval declares no %s" % field)
    elif approval is not None:
        errors.append("receipt.approval is not a mapping")
    revision = receipt.get("revision")
    if isinstance(revision, dict):
        seq = revision.get("revision_seq")
        if isinstance(seq, bool) or not isinstance(seq, int) or seq < 1:
            errors.append("receipt.revision.revision_seq %r is not a positive integer" % (seq,))
        rev_of = revision.get("revision_of")
        if rev_of is not None and not SHA_RX.match(str(rev_of)):
            errors.append("receipt.revision.revision_of is neither null nor a 64-hex digest")
        if isinstance(seq, int) and not isinstance(seq, bool):
            if seq == 1 and rev_of is not None:
                errors.append("receipt.revision names a predecessor for an unrevised (seq 1) draft")
            if seq > 1 and rev_of is None:
                errors.append("receipt.revision.revision_seq is %d but names no predecessor digest — "
                              "revision lineage is recorded, never implied" % seq)
    elif revision is not None:
        errors.append("receipt.revision is not a mapping")
    authority = receipt.get("authority_source")
    if isinstance(authority, dict):
        for field in AUTHORITY_REQUIRED:
            if not str(authority.get(field) or "").strip():
                errors.append("receipt.authority_source declares no %s — a rerender resolves the "
                              "canonical live record from this binding, and an unbound source lets a "
                              "copied packet stand in for it" % field)
        approval_ref = str(authority.get("approval_ref") or "")
        if approval_ref and not re.match(r"^approval\.[0-9a-f]{12}\.yml$", approval_ref):
            errors.append("receipt.authority_source.approval_ref %r is not a digest-scoped approval "
                          "filename" % approval_ref)
        summary_ref = str(authority.get("summary_ref") or "")
        if summary_ref and not re.match(r"^approval_summary\.[0-9a-f]{12}\.md$", summary_ref):
            errors.append("receipt.authority_source.summary_ref %r is not a digest-scoped summary "
                          "filename" % summary_ref)
    elif authority is not None:
        errors.append("receipt.authority_source is not a mapping")
    for slot in ("site_presentation", "instructional_baseline"):
        block = receipt.get(slot)
        if isinstance(block, dict):
            if not str(block.get("profile") or "").strip() or not str(block.get("version") or "").strip():
                errors.append("receipt.%s pins no exact profile id and version" % slot)
            _sha_field(block, "record_sha256", errors, "receipt.%s" % slot)
        elif block is not None:
            errors.append("receipt.%s is not a mapping" % slot)
    _sha_field(receipt, "source_digest", errors, "receipt")
    ceiling = receipt.get("ceiling")
    if isinstance(ceiling, dict):
        for key in CEILING_KEYS:
            if ceiling.get(key) is not True:
                errors.append("receipt.ceiling.%s is %r, not true — the draft-only ceiling is part of "
                              "the record" % (key, ceiling.get(key)))
    elif ceiling is not None:
        errors.append("receipt.ceiling is not a mapping")
    limitations = receipt.get("limitations")
    if limitations is not None and (not isinstance(limitations, list) or not limitations):
        errors.append("receipt.limitations is not a non-empty list")
    for field in ("units", "staged_pages", "staged_assets", "page_observations", "checks"):
        if receipt.get(field) is not None and not isinstance(receipt.get(field), list):
            errors.append("receipt.%s is not a list" % field)
    render = receipt.get("render")
    if isinstance(render, dict):
        if render.get("performed") is not True:
            errors.append("receipt.render.performed is %r, not true" % (render.get("performed"),))
        _sha_field(render, "output_digest", errors, "receipt.render")
    elif render is not None:
        errors.append("receipt.render is not a mapping")
    if "instructional_labs" in receipt:
        errors.extend(validate_receipt_lab_block(receipt.get("instructional_labs")))
    return errors


# --- the instructional-lab family's runtime shapes (optional; absent from every notes-only record) ------------
LAB_AUTHORITY_PATHS = {
    "ordinary_activation": "decisions/authoring/course_draft_instructional_lab_activation.yml",
    "synthetic_evaluation": "decisions/authoring/course_draft_instructional_lab_synthetic_evaluation.yml",
}
LAB_PROPOSAL_PATH = "decisions/authoring/course_draft_instructional_lab_v01_proposal.yml"
LAB_RECORD_SCHEMA = "course_draft_lab_record"
LAB_RECORD_REQUIRED = ("schema_type", "unit_id", "role", "measurements", "demonstration_present",
                       "approved_scope", "within_approved_scope", "advisory_notes", "prose_provenance",
                       "human_review")
LAB_MEASUREMENT_KEYS = ("prose_words", "h2_sections", "task_steps", "checkpoints", "figures", "downloads",
                        "download_bytes")


def validate_receipt_lab_block(block):
    """The receipt's optional `instructional_labs` block: which authority admitted the plan, the proposal and
    lab baseline it rests on (each digest-bound), and every staged lab page and download by digest and size."""
    errors = []
    if not isinstance(block, dict):
        return ["receipt.instructional_labs is not a mapping"]
    if block.get("family") != "instructional_labs":
        errors.append("receipt.instructional_labs.family %r is not instructional_labs" % block.get("family"))
    authority = block.get("authority")
    if not isinstance(authority, dict) or LAB_AUTHORITY_PATHS.get(str(authority.get("kind"))) \
            != authority.get("record") or not SHA_RX.match(str(authority.get("sha256") or "")):
        errors.append("receipt.instructional_labs.authority does not bind one governed lab authority by its "
                      "fixed path and digest")
    capability = block.get("capability")
    if not isinstance(capability, dict) or capability.get("record") != LAB_PROPOSAL_PATH \
            or not SHA_RX.match(str(capability.get("sha256") or "")):
        errors.append("receipt.instructional_labs.capability does not bind the lab proposal by digest")
    baseline = block.get("baseline")
    if not isinstance(baseline, dict) or not str(baseline.get("profile") or "").strip() \
            or not SHA_RX.match(str(baseline.get("record_sha256") or "")):
        errors.append("receipt.instructional_labs.baseline pins no lab baseline profile by digest")
    for field, route in (("staged_labs", "labs/"), ("staged_downloads", "downloads/")):
        rows = block.get(field)
        if not isinstance(rows, list):
            errors.append("receipt.instructional_labs.%s is not a list" % field)
            continue
        for index, row in enumerate(rows, start=1):
            if not isinstance(row, dict) or not str(row.get("dest") or "").startswith(route) \
                    or not SHA_RX.match(str(row.get("sha256") or "")) \
                    or isinstance(row.get("bytes"), bool) or not isinstance(row.get("bytes"), int) \
                    or row.get("bytes") < 1:
                errors.append("receipt.instructional_labs.%s[%d] does not bind a %s destination by digest and "
                              "size" % (field, index, route))
    if not isinstance(block.get("measurements"), list):
        errors.append("receipt.instructional_labs.measurements is not a list")
    if "no student code was executed" not in str(block.get("execution") or ""):
        errors.append("receipt.instructional_labs.execution does not state that no student code was executed")
    return errors


def validate_lab_record(record):
    """One per-lab private record: measured lab structure against the approved lab scope."""
    errors = []
    if not isinstance(record, dict):
        return ["the lab record is not a mapping"]
    if record.get("schema_type") != LAB_RECORD_SCHEMA:
        errors.append("schema_type %r is not %r" % (record.get("schema_type"), LAB_RECORD_SCHEMA))
    for field in LAB_RECORD_REQUIRED:
        if record.get(field) is None:
            errors.append("the lab record declares no %s" % field)
    if record.get("role") not in ("primary", "companion"):
        errors.append("the lab record role %r is not primary or companion" % (record.get("role"),))
    measurements = record.get("measurements")
    if isinstance(measurements, dict):
        for key in LAB_MEASUREMENT_KEYS:
            value = measurements.get(key)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                errors.append("measurements.%s %r is not a nonnegative integer" % (key, value))
    elif measurements is not None:
        errors.append("measurements is not a mapping")
    for field in ("within_approved_scope", "demonstration_present"):
        if record.get(field) not in (True, False):
            errors.append("%s is %r, not a measured boolean" % (field, record.get(field)))
    if str(record.get("prose_provenance") or "") != "model_drafted_under_approved_plan":
        errors.append("prose_provenance %r is not the honest kernel label" % (record.get("prose_provenance"),))
    return errors


def validate_render_evidence(evidence):
    errors = []
    if not isinstance(evidence, dict):
        return ["the render evidence is not a mapping"]
    if evidence.get("schema_type") != RENDER_EVIDENCE_SCHEMA:
        errors.append("schema_type %r is not %r" % (evidence.get("schema_type"),
                                                    RENDER_EVIDENCE_SCHEMA))
    for field in EVIDENCE_REQUIRED:
        value = evidence.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            errors.append("the render evidence declares no %s" % field)
    if str(evidence.get("surface") or "") != "local_draft_preview":
        errors.append("surface %r is not local_draft_preview" % (evidence.get("surface"),))
    if str(evidence.get("code_execution") or "") != "disabled":
        errors.append("code_execution %r is not disabled — the evidence of a disabled-execution "
                      "render says so literally" % (evidence.get("code_execution"),))
    if "--no-execute" not in str(evidence.get("command") or ""):
        errors.append("command does not record --no-execute")
    _sha_field(evidence, "output_digest", errors, "evidence")
    _sha_field(evidence, "quarto_executable_sha256", errors, "evidence")
    if evidence.get("output_files") is not None and not isinstance(evidence.get("output_files"), list):
        errors.append("output_files is not a list")
    return errors


def validate_render_transaction(record):
    """The OWNED rerender transaction marker: the record that lets the next invocation explain and
    finish an interrupted preview swap from on-disk state alone, without any except/finally block
    having run. It is written atomically before the first rename and removed after the last, so its
    presence always means the swap may be unfinished."""
    errors = []
    if not isinstance(record, dict):
        return ["the rerender transaction marker is not a mapping"]
    if record.get("schema_type") != RENDER_TX_SCHEMA:
        errors.append("schema_type %r is not %r" % (record.get("schema_type"), RENDER_TX_SCHEMA))
    if str(record.get("kernel_version") or "") != KERNEL_VERSION:
        errors.append("kernel_version %r is not the governed %r" % (record.get("kernel_version"),
                                                                    KERNEL_VERSION))
    for field in RENDER_TX_REQUIRED:
        value = record.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            errors.append("the rerender transaction declares no %s" % field)
    aid = str(record.get("approval_id") or "")
    if aid and not APPROVAL_ID_RX.match(aid):
        errors.append("approval_id %r is outside the safe id vocabulary" % aid)
    for field in ("plan_digest", "expected_output_digest"):
        value = str(record.get(field) or "")
        if value and not SHA_RX.match(value):
            errors.append("%s is not a 64-hex digest" % field)
    evidence_sha = record.get("evidence_sha256")
    if evidence_sha is not None and not SHA_RX.match(str(evidence_sha)):
        errors.append("evidence_sha256 is neither null nor a 64-hex digest")
    for field in ("staged_output", "previous_site", "previous_evidence"):
        value = record.get(field)
        if value is None:
            continue
        raw = str(value).replace("\\", "/")
        if os.path.isabs(raw) or ".." in [p for p in raw.split("/") if p] \
                or not raw.startswith("_state/course_draft/"):
            errors.append("%s %r is not a draft-private relative path under _state/course_draft/"
                          % (field, value))
    return errors


def validate_unit_record(record):
    errors = []
    if not isinstance(record, dict):
        return ["the unit record is not a mapping"]
    if record.get("schema_type") != UNIT_RECORD_SCHEMA:
        errors.append("schema_type %r is not %r" % (record.get("schema_type"), UNIT_RECORD_SCHEMA))
    for field in UNIT_REQUIRED:
        if record.get(field) is None:
            errors.append("the unit record declares no %s" % field)
    measurements = record.get("measurements")
    if isinstance(measurements, dict):
        for key in MEASUREMENT_KEYS:
            value = measurements.get(key)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                errors.append("measurements.%s %r is not a nonnegative integer" % (key, value))
    elif measurements is not None:
        errors.append("measurements is not a mapping")
    if record.get("within_approved_scope") not in (True, False):
        errors.append("within_approved_scope is %r, not a measured boolean"
                      % (record.get("within_approved_scope"),))
    if str(record.get("prose_provenance") or "") != "model_drafted_under_approved_plan":
        errors.append("prose_provenance %r is not the honest kernel label"
                      % (record.get("prose_provenance"),))
    return errors


def validate_observations(record):
    errors = []
    if not isinstance(record, dict):
        return ["the observations record is not a mapping"]
    if record.get("schema_type") != OBSERVATIONS_SCHEMA:
        errors.append("schema_type %r is not %r" % (record.get("schema_type"), OBSERVATIONS_SCHEMA))
    pages = record.get("pages")
    if not isinstance(pages, list):
        return errors + ["pages is not a list"]
    for index, page in enumerate(pages, start=1):
        label = "pages[%d]" % index
        if not isinstance(page, dict):
            errors.append("%s is not a mapping" % label)
            continue
        for field in ("unit_id", "page", "checks"):
            if not page.get(field):
                errors.append("%s declares no %s" % (label, field))
        for c_index, check in enumerate(page.get("checks") or [], start=1):
            if not isinstance(check, dict) or not str(check.get("check") or "").strip() \
                    or not str(check.get("status") or "").strip():
                errors.append("%s.checks[%d] declares no check id and status" % (label, c_index))
            elif check.get("status") == "not_started" \
                    and not str(check.get("status_reason") or "").strip():
                errors.append("%s.checks[%d] is not_started with no recorded reason — an observed "
                              "property is recorded WITH why it did not run, never dropped"
                              % (label, c_index))
    return errors


def validate_exercise_ledger(record, approval_id=None):
    """Complete structural validation of one attempt history: version, vocabulary, modes, sequence,
    hash chain, chain head, per-run ordering, one-initial-production, and revision lineage."""
    findings = []
    if not isinstance(record, dict):
        return ["the history is not a mapping"]
    if record.get("schema_type") != EXERCISE_SCHEMA:
        findings.append("schema_type %r is not %r" % (record.get("schema_type"), EXERCISE_SCHEMA))
    if str(record.get("ledger_version") or "") != LEDGER_VERSION:
        findings.append("ledger_version %r is not the governed %r — a malformed or foreign history is "
                        "reported, never silently normalized" % (record.get("ledger_version"),
                                                                 LEDGER_VERSION))
        return findings
    if approval_id is not None and str(record.get("approval_id") or "") != str(approval_id):
        findings.append("the history names approval %r, not %r" % (record.get("approval_id"),
                                                                   approval_id))
    events = record.get("events")
    if not isinstance(events, list):
        return findings + ["the history carries no events list"]
    previous = CHAIN_SEED
    for index, event in enumerate(events, start=1):
        if not isinstance(event, dict):
            return findings + ["event %d is not a mapping" % index]
        if event.get("seq") != index:
            return findings + ["event %d carries seq %r — the sequence was edited, not appended to"
                               % (index, event.get("seq"))]
        if event.get("event") not in EVENTS:
            return findings + ["event %d names %r, outside the governed vocabulary %s"
                               % (index, event.get("event"), list(EVENTS))]
        if event.get("event") == "attempt_started" and event.get("mode") not in MODES:
            return findings + ["event %d (attempt_started) carries mode %r, outside %s"
                               % (index, event.get("mode"), list(MODES))]
        if event.get("event") == "produced" and event.get("mode") not in PRODUCED_MODES:
            return findings + ["event %d (produced) carries mode %r, outside %s — a rerender "
                               "terminates with a rerendered event, never a production"
                               % (index, event.get("mode"), list(PRODUCED_MODES))]
        expected = _adg._chain_link(previous, event)
        if event.get("chain_sha256") != expected:
            return findings + ["event %d (%s) breaks the hash chain" % (index, event.get("event"))]
        previous = expected
    if record.get("chain_head") not in (None, previous):
        findings.append("chain_head does not match the events — the history was truncated")
    by_run, run_order = {}, []
    for event in events:
        run = str(event.get("run_id"))
        if run not in by_run:
            run_order.append(run)
        by_run.setdefault(run, []).append(event)
    for run in run_order:
        run_events = by_run[run]
        names = [e.get("event") for e in run_events]
        if names and names[0] not in ("attempt_started", "recognized_prior_success"):
            findings.append("run %s has events before its attempt" % run)
        if names.count("attempt_started") > 1:
            findings.append("run %s started twice" % run)
        if len([n for n in names if n in ("produced", "attempt_failed", "rerendered")]) > 1:
            findings.append("run %s settled twice" % run)
        attempt = next((e for e in run_events if e.get("event") == "attempt_started"), None)
        if any(n == "rerendered" for n in names) \
                and (attempt is None or attempt.get("mode") != "rerender"):
            findings.append("run %s records a rerendered terminal outside a rerender-mode attempt"
                            % run)
        if attempt is not None and attempt.get("mode") == "rerender" \
                and any(n == "produced" for n in names):
            findings.append("run %s records a production inside a rerender-mode attempt" % run)
    # an attempt with no terminal is legal ONLY for the most recent run — an unsettled attempt buried
    # under later runs means settlement was skipped (the kernel's own rule, stated identically here)
    unsettled = [run for run in run_order
                 if any(e.get("event") == "attempt_started" for e in by_run[run])
                 and not any(e.get("event") in ("produced", "attempt_failed", "rerendered")
                             for e in by_run[run])]
    for run in unsettled:
        if run != run_order[-1]:
            findings.append("run %s was never settled and later runs followed it — every interrupted "
                            "attempt is deterministically settled before a new one begins" % run)
    produced = [e for e in events if e.get("event") == "produced"]
    if len([e for e in produced if e.get("mode") == "initial"]) > 1:
        findings.append("more than one INITIAL production for one approval")
    for event in produced:
        if event.get("mode") in ("revision", "recovery") and event is produced[0]:
            findings.append("a %s production with no initial production before it" % event.get("mode"))
        if event.get("mode") == "revision" and not str(event.get("revision_of") or "").strip():
            findings.append("a revision production that names no predecessor receipt digest — "
                            "revision lineage is recorded, never implied")
    rerendered = [e for e in events if e.get("event") == "rerendered"]
    if rerendered and (not produced or produced[0].get("seq", 0) > rerendered[0].get("seq", 0)):
        findings.append("a rerender with no production before it")
    for event in produced + rerendered:
        bound_fields = ("evidence_sha256",) + (("output_digest",) if event in rerendered else ())
        for field in bound_fields:
            if not SHA_RX.match(str(event.get(field) or "")):
                findings.append("event seq %s (%s) records no 64-hex %s — produced and rerendered "
                                "events bind the output they left behind"
                                % (event.get("seq"), event.get("event"), field))
    return findings


# ------------------------------------------------------------------------------------------------------
def _clean_receipt():
    return {
        "schema_type": RECEIPT_SCHEMA, "kernel_version": KERNEL_VERSION, "runbook_ref": RUNBOOK_REF,
        "produced_on": "2026-08-06T10:00:00", "course": "Synthetic Foundations",
        "course_root": "out/synthetic-draft",
        "plan": {"plan_id": "cdp-selftest", "plan_digest": "a" * 64, "syllabus_sha256": "b" * 64},
        "approval": {"approval_id": "cda-selftest-aaaaaaaa", "approved_by": "Casey Human Owner",
                     "recorded_by": "recording interface", "approved_on": "2026-08-06",
                     "scope": "local_draft_and_preview"},
        "revision": {"revision_seq": 1, "revision_of": None},
        "authority_source": {"input_root": "D:/session/inputs",
                             "approval_ref": "approval.aaaaaaaaaaaa.yml",
                             "plan_ref": "plan.resolved.aaaaaaaaaaaa.yml",
                             "summary_ref": "approval_summary.aaaaaaaaaaaa.md"},
        "site_presentation": {"profile": "template_profile:x", "version": "0.2.0",
                              "record_sha256": "c" * 64, "css_sha256": "d" * 64},
        "instructional_baseline": {"profile": "control_profile:y", "version": "0.2.0",
                                   "record_sha256": "e" * 64, "modifiers": []},
        "units": [], "staged_pages": [], "staged_assets": [], "page_observations": [],
        "advisory_notes": [], "checks": [],
        "prose_provenance": {"label": "model_drafted_under_approved_plan", "statement": "private"},
        "render": {"performed": True, "quarto_version": "1.8", "output_digest": "f" * 64,
                   "evidence": "_state/course_draft/local_render_evidence.yml"},
        "source_digest": "9" * 64, "source_files": [],
        "ceiling": {k: True for k in CEILING_KEYS},
        "limitations": ["a local draft and preview only"],
    }


def _clean_evidence():
    return {"schema_type": RENDER_EVIDENCE_SCHEMA, "surface": "local_draft_preview",
            "quarto_version": "1.8", "quarto_executable": "C:/tools/quarto.exe",
            "quarto_executable_sha256": "a" * 64,
            "command": "quarto render . --output-dir <staged-local-output> --no-execute",
            "code_execution": "disabled", "output_digest": "b" * 64, "output_files": [],
            "write_set": "the draft tree's _site output and this private evidence record only",
            "posture": "local preview evidence only"}


def _clean_unit():
    return {"schema_type": UNIT_RECORD_SCHEMA, "unit_id": "unit-01",
            "measurements": {"prose_words": 2600, "meaning_bearing_visuals": 3, "worked_examples": 2},
            "approved_scope": {"prose_words": [2400, 4800]}, "within_approved_scope": True,
            "advisory_notes": [], "prose_provenance": "model_drafted_under_approved_plan",
            "human_review": "reserved; nothing here is release-ready"}


def _clean_ledger():
    events = []
    previous = CHAIN_SEED
    rows = [("attempt_started", {"mode": "initial"}, "001"),
            ("produced", {"mode": "initial", "revision_seq": 1, "revision_of": None,
                          "receipt_sha256": "a" * 64, "evidence_sha256": "b" * 64}, "001"),
            ("attempt_started", {"mode": "rerender"}, "002"),
            ("rerendered", {"output_digest": "c" * 64, "evidence_sha256": "d" * 64}, "002")]
    for index, (name, extra, run) in enumerate(rows, start=1):
        event = dict(extra)
        event.update({"seq": index, "event": name,
                      "run_id": "cda-selftest-aaaaaaaa-attempt-%s" % run})
        event["chain_sha256"] = _adg._chain_link(previous, event)
        previous = event["chain_sha256"]
        events.append(event)
    return {"schema_type": EXERCISE_SCHEMA, "ledger_version": LEDGER_VERSION,
            "approval_id": "cda-selftest-aaaaaaaa", "events": events, "chain_head": previous}


def _rechain(record):
    """Recompute the chain for a degraded in-memory ledger so the DEGRADED rule under test — not a
    chain break — is what the validator sees."""
    previous = CHAIN_SEED
    for event in record.get("events") or []:
        event.pop("chain_sha256", None)
        event["chain_sha256"] = _adg._chain_link(previous, event)
        previous = event["chain_sha256"]
    record["chain_head"] = previous
    return record


def self_test():
    errs = []
    receipt = _clean_receipt()
    if validate_receipt(receipt):
        errs.append("a clean receipt was rejected: %s" % validate_receipt(receipt)[:3])
    receipt_degradations = {
        "foreign kernel version": dict(receipt, kernel_version="9.9.9"),
        "missing revision block": {k: v for k, v in receipt.items() if k != "revision"},
        "revision without lineage": dict(receipt, revision={"revision_seq": 2, "revision_of": None}),
        "lineage on seq 1": dict(receipt, revision={"revision_seq": 1, "revision_of": "a" * 64}),
        "unsafe approval id": dict(receipt, approval=dict(receipt["approval"],
                                                          approval_id="CDA UNSAFE/ID")),
        "ceiling relaxed": dict(receipt, ceiling=dict(receipt["ceiling"], no_publish=False)),
        "unpinned profile record": dict(receipt, site_presentation={"profile": "x", "version": "1",
                                                                    "css_sha256": "d" * 64}),
        "bad source digest": dict(receipt, source_digest="zz"),
        "no authority source": {k: v for k, v in receipt.items() if k != "authority_source"},
        "unbound authority root": dict(receipt, authority_source=dict(receipt["authority_source"],
                                                                      input_root="")),
        "unscoped authority approval": dict(receipt, authority_source=dict(
            receipt["authority_source"], approval_ref="approval.yml")),
    }
    for label, record in receipt_degradations.items():
        if not validate_receipt(record):
            errs.append("a degraded receipt (%s) was NOT rejected" % label)
    # the lab block: clean passes, and each binding it carries is required
    lab_block = {
        "family": "instructional_labs",
        "authority": {"kind": "synthetic_evaluation",
                      "record": LAB_AUTHORITY_PATHS["synthetic_evaluation"], "sha256": "a" * 64},
        "capability": {"record": LAB_PROPOSAL_PATH, "sha256": "b" * 64},
        "baseline": {"profile": "control_profile:x", "version": "0.1.0", "record_sha256": "c" * 64},
        "staged_labs": [{"unit_id": "unit-01", "dest": "labs/unit-01.qmd", "sha256": "d" * 64, "bytes": 10}],
        "staged_downloads": [{"unit_id": "unit-01", "dest": "downloads/unit-01/data.csv",
                              "sha256": "e" * 64, "bytes": 5}],
        "measurements": [],
        "execution": "downloads are copied as site resources; the render runs --no-execute and no student "
                     "code was executed"}
    if validate_receipt(dict(receipt, instructional_labs=lab_block)):
        errs.append("a clean receipt with a lab block was rejected: %s"
                    % validate_receipt(dict(receipt, instructional_labs=lab_block))[:3])
    for label, block in {
        "an unbound authority": dict(lab_block, authority={"kind": "synthetic_evaluation",
                                                            "record": "decisions/elsewhere.yml", "sha256": "a" * 64}),
        "a download outside its route": dict(lab_block, staged_downloads=[dict(lab_block["staged_downloads"][0],
                                                                                dest="labs/data.csv")]),
        "a sizeless lab page": dict(lab_block, staged_labs=[{"unit_id": "unit-01", "dest": "labs/unit-01.qmd",
                                                             "sha256": "d" * 64}]),
        "no execution statement": dict(lab_block, execution="rendered"),
    }.items():
        if not validate_receipt(dict(receipt, instructional_labs=block)):
            errs.append("a degraded receipt lab block (%s) was NOT rejected" % label)
    lab_record = {"schema_type": LAB_RECORD_SCHEMA, "unit_id": "unit-01", "role": "primary",
                  "measurements": {k: 1 for k in LAB_MEASUREMENT_KEYS}, "demonstration_present": True,
                  "approved_scope": {"prose_words": [500, 4000]}, "within_approved_scope": True,
                  "advisory_notes": [], "prose_provenance": "model_drafted_under_approved_plan",
                  "human_review": "reserved"}
    if validate_lab_record(lab_record):
        errs.append("a clean lab record was rejected: %s" % validate_lab_record(lab_record)[:3])
    for label, record in {
        "asserted rather than measured": dict(lab_record, within_approved_scope="yes"),
        "a negative task count": dict(lab_record, measurements=dict(lab_record["measurements"], task_steps=-1)),
        "a foreign role": dict(lab_record, role="graded"),
        "quiet provenance": dict(lab_record, prose_provenance="authored"),
    }.items():
        if not validate_lab_record(record):
            errs.append("a degraded lab record (%s) was NOT rejected" % label)
    evidence = _clean_evidence()
    if validate_render_evidence(evidence):
        errs.append("clean render evidence was rejected: %s" % validate_render_evidence(evidence)[:3])
    for label, record in {
        "execution not disabled": dict(evidence, code_execution="enabled"),
        "command without no-execute": dict(evidence, command="quarto render ."),
        "foreign surface": dict(evidence, surface="published_site"),
    }.items():
        if not validate_render_evidence(record):
            errs.append("degraded render evidence (%s) was NOT rejected" % label)
    unit = _clean_unit()
    if validate_unit_record(unit):
        errs.append("a clean unit record was rejected: %s" % validate_unit_record(unit)[:3])
    for label, record in {
        "asserted rather than measured": dict(unit, within_approved_scope="yes"),
        "negative measurement": dict(unit, measurements=dict(unit["measurements"], prose_words=-1)),
        "quiet provenance": dict(unit, prose_provenance="authored"),
    }.items():
        if not validate_unit_record(record):
            errs.append("a degraded unit record (%s) was NOT rejected" % label)
    observations = {"schema_type": OBSERVATIONS_SCHEMA,
                    "pages": [{"unit_id": "unit-01", "page": "notes/unit-01.qmd",
                               "checks": [{"check": "check:page_observed_anatomy",
                                           "status": "not_started", "status_reason": "no anatomy"}]}]}
    if validate_observations(observations):
        errs.append("clean observations were rejected: %s" % validate_observations(observations)[:3])
    silent = {"schema_type": OBSERVATIONS_SCHEMA,
              "pages": [{"unit_id": "unit-01", "page": "notes/unit-01.qmd",
                         "checks": [{"check": "check:page_observed_anatomy",
                                     "status": "not_started"}]}]}
    if not validate_observations(silent):
        errs.append("a reason-less not_started observation was NOT rejected")
    transaction = {
        "schema_type": RENDER_TX_SCHEMA, "kernel_version": KERNEL_VERSION,
        "approval_id": "cda-selftest-aaaaaaaa", "plan_digest": "a" * 64,
        "run_id": "cda-selftest-aaaaaaaa-attempt-002", "course_root": "D:/out/draft",
        "staged_output": "_state/course_draft/render-stage/source/staged-local-output",
        "previous_site": "_state/course_draft/previous-site",
        "previous_evidence": "_state/course_draft/previous_render_evidence.yml",
        "expected_output_digest": "b" * 64, "evidence_sha256": "c" * 64,
        "opened": "2026-08-06T15:00:00", "meaning": "an owned rerender transaction",
    }
    if validate_render_transaction(transaction):
        errs.append("a clean rerender transaction was rejected: %s"
                    % validate_render_transaction(transaction)[:3])
    for label, record in {
        "foreign kernel version": dict(transaction, kernel_version="9.9.9"),
        "no expected digest": {k: v for k, v in transaction.items()
                               if k != "expected_output_digest"},
        "escaping staged path": dict(transaction, staged_output="../../elsewhere"),
        "absolute previous site": dict(transaction, previous_site="D:/elsewhere/previous-site"),
        "unsafe approval id": dict(transaction, approval_id="CDA Unsafe/Id"),
    }.items():
        if not validate_render_transaction(record):
            errs.append("a degraded rerender transaction (%s) was NOT rejected" % label)
    ledger = _clean_ledger()
    if validate_exercise_ledger(ledger, "cda-selftest-aaaaaaaa"):
        errs.append("a clean history was rejected: %s"
                    % validate_exercise_ledger(ledger, "cda-selftest-aaaaaaaa")[:3])
    import copy
    tampered = copy.deepcopy(ledger)
    tampered["events"][0]["mode"] = "revision"
    if not validate_exercise_ledger(tampered):
        errs.append("a chain-tampered history was NOT rejected")
    normalized = dict(ledger, ledger_version="0.3.0")
    if not validate_exercise_ledger(normalized):
        errs.append("a foreign ledger_version was NOT rejected")
    truncated = copy.deepcopy(ledger)
    truncated["events"] = truncated["events"][:1]
    if not validate_exercise_ledger(truncated):
        errs.append("a truncated history (stale chain_head) was NOT rejected")
    unlineaged = copy.deepcopy(ledger)
    event = {"seq": 5, "event": "produced", "run_id": "cda-selftest-aaaaaaaa-attempt-003",
             "mode": "revision", "revision_of": None, "evidence_sha256": "e" * 64}
    event["chain_sha256"] = _adg._chain_link(unlineaged["events"][-1]["chain_sha256"], event)
    unlineaged["events"].append(event)
    unlineaged["chain_head"] = event["chain_sha256"]
    if not validate_exercise_ledger(unlineaged):
        errs.append("a lineage-less revision production was NOT rejected")
    # 0.4.0 grammar degradations, each re-chained so the RULE under test is what fires
    produced_rerender = _rechain(copy.deepcopy(ledger))
    produced_rerender["events"][1]["mode"] = "rerender"
    _rechain(produced_rerender)
    if not any("never a production" in f for f in validate_exercise_ledger(produced_rerender)):
        errs.append("a rerender-mode production was NOT rejected")
    orphan_rerendered = _rechain(copy.deepcopy(ledger))
    orphan_rerendered["events"][2]["mode"] = "initial"
    _rechain(orphan_rerendered)
    if not any("outside a rerender-mode attempt" in f
               for f in validate_exercise_ledger(orphan_rerendered)):
        errs.append("a rerendered terminal outside a rerender-mode attempt was NOT rejected")
    unbound = _rechain(copy.deepcopy(ledger))
    del unbound["events"][3]["evidence_sha256"]
    _rechain(unbound)
    if not any("bind the output" in f for f in validate_exercise_ledger(unbound)):
        errs.append("a rerendered event with no evidence binding was NOT rejected")
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--receipt", help="a course_draft_production_receipt YAML record")
    ap.add_argument("--ledger", help="a course_draft_approval_exercise YAML history")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    if a.receipt:
        with io.open(a.receipt, encoding="utf-8") as fh:
            errs += validate_receipt(yaml.safe_load(fh) or {})
    if a.ledger:
        with io.open(a.ledger, encoding="utf-8") as fh:
            errs += validate_exercise_ledger(yaml.safe_load(fh) or {})
    if not a.self_test and not a.receipt and not a.ledger:
        errs.append("nothing to check: pass --receipt, --ledger, or --self-test")
    print(CHECK_ID)
    for e in errs:
        print("  ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
