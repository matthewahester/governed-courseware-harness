#!/usr/bin/env python3
"""check:assessment_draft_approval_structure — read-only structural check of an Assessment Draft
approval record (semantic version 0.2.0: the additive program-projection vocabulary).

An approval RECORDS a decision a named human already made; it never makes one. The record binds the
resolved plan by canonical digest AND by filename, the shown summary by name AND byte digest, the
one target root, and the one scope — and it distinguishes the human APPROVER from the interface
that RECORDED the decision. An unfilled template is not a decision; a different question is a
different decision; a response other than the exact affirmative is not an approval.

PROGRAM PROJECTION (additive, 0.2.0). A child approval derived from ONE Assessment Program
approval carries a closed program_authority block and the decision_source
program_approval_projection — and then its recorded question is the PROGRAM question, because
that is the question the human actually answered; the per-document question was never posed. Its
own summary binding names the DERIVED per-document summary (for lifecycle verification); the
summary the human actually read is the program summary bound inside program_authority by name and
byte digest. The projection carries a decision, never makes one: everything such a record
authorizes was fixed by digest inside the approved program plan at the moment the human decided.
An ordinary approval carries no program_authority block and validates exactly as before —
byte-identical behavior; and a record claiming the projection source without the block, or the
block without the source, refuses. NOTE, honestly: the 0.1.0 checker had no closed top-level key
set, so an UNVALIDATED program_authority mapping would have passed silently; this version adds
the validation, not the admission.

Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
from __future__ import annotations

import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import authoring_draft_grant as _adg  # noqa: E402  (the single human-authorship gate)
import check_assessment_draft_plan_structure as plan_check  # noqa: E402
import check_assessment_program_approval_structure as prog_check  # noqa: E402

SCHEMA = "assessment_draft_approval"
APPROVAL_QUESTION = "Approve this Assessment draft plan and create the private PDF preview?"

# The program-projection vocabulary is OWNED by the program approval checker so the two checkers
# cannot drift; re-exported here for the kernel's recording seam.
PROGRAM_APPROVAL_QUESTION = prog_check.APPROVAL_QUESTION
PROJECTION_DECISION_SOURCE = prog_check.PROJECTION_DECISION_SOURCE
RESPONSE = "approved"
SCOPE = "private_assessment_draft_and_preview"
DECISION_SOURCES = ("direct_human_approval", "explicit_approval_file")

# The one approval covers the draft AND its technical lifecycle — nothing else.
COVERS = ("initial_key_free_composition", "tex_generation", "pdf_compilation",
          "bounded_structural_layout_checks", "local_private_preview",
          "initial_production_defect_repair", "same_plan_revision", "same_plan_rerender",
          "exact_reconstruction_of_lost_draft")

# Everything this approval is NOT: each key must be present and explicitly False.
NO_AUTHORITY_KEYS = ("publication", "deployment", "lms_write", "release", "answer_key_creation",
                     "scoring_authority", "secure_variant_creation", "correctness_certification",
                     "accessibility_certification", "private_content_access")

# Claims that may never be asserted anywhere in an approval record.
FORBIDDEN_CLAIMS = ("release_ready", "student_final", "lms_ready", "publication_approved",
                    "correctness_certified", "accessibility_certified", "scoring_approved",
                    "secure_delivery_approved", "rights_cleared", "pedagogy_certified",
                    "answer_key_authorized")

REQUIRED_FIELDS = ("schema_type", "approval_id", "course_title", "assessment_title",
                   "assessment_family", "plan_ref", "plan_digest", "summary_ref",
                   "summary_sha256", "target_root", "approved_by", "recorded_by", "approved_on",
                   "decision_source", "approval_question", "response", "scope", "covers",
                   "grants_no_authority")

APPROVAL_ID_RX = re.compile(r"^ada-[a-z0-9][a-z0-9.-]{2,80}$")
SUMMARY_REF_RX = re.compile(r"^approval_summary\.([0-9a-f]{12})\.md$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
PLACEHOLDER_RX = re.compile(r"^\s*(?:PENDING|FILL[ _-]?IN|TBD|<[^>]*>)\s*$", re.IGNORECASE)


def validate_approval(record):
    """Everything wrong with one approval record. Empty list = a recordable human decision."""
    problems = []
    if not isinstance(record, dict):
        return ["the approval is not a mapping"]
    if "template_note" in record:
        problems.append("this is the unfilled approval template; an unfilled template is not a "
                        "decision")
    for field in REQUIRED_FIELDS:
        value = record.get(field)
        if value is None or (isinstance(value, str) and not value.strip()) or \
                (isinstance(value, (list, dict)) and not value):
            problems.append("%s is missing or empty; an unfilled record is not a decision" % field)
    if problems:
        return problems
    if record.get("schema_type") != SCHEMA:
        problems.append("schema_type %r is not %s" % (record.get("schema_type"), SCHEMA))
    if not APPROVAL_ID_RX.fullmatch(str(record.get("approval_id") or "")):
        problems.append("approval_id %r is outside the safe vocabulary"
                        % record.get("approval_id"))
    if record.get("assessment_family") not in plan_check.FAMILIES:
        problems.append("assessment_family %r is not one of %s"
                        % (record.get("assessment_family"), list(plan_check.FAMILIES)))
    digest = str(record.get("plan_digest") or "")
    if not SHA256_RX.fullmatch(digest):
        problems.append("plan_digest is not 64-hex")
    match = SUMMARY_REF_RX.fullmatch(str(record.get("summary_ref") or ""))
    if not match:
        problems.append("summary_ref %r is not a digest-scoped summary name"
                        % record.get("summary_ref"))
    elif SHA256_RX.fullmatch(digest) and match.group(1) != digest[:12]:
        problems.append("summary_ref names another plan's summary; an approval that binds the "
                        "wrong document approves the wrong plan")
    if not SHA256_RX.fullmatch(str(record.get("summary_sha256") or "")):
        problems.append("summary_sha256 is not 64-hex")
    approver = str(record.get("approved_by") or "")
    if _adg.non_human_author(approver):
        problems.append("approved_by %r does not read as a named human; the harness never decides "
                        "an approval" % approver)
    if PLACEHOLDER_RX.fullmatch(approver):
        problems.append("approved_by is a placeholder, not a person")
    if str(record.get("recorded_by") or "").strip() == approver.strip():
        problems.append("recorded_by equals approved_by; collapsing them is how a machine-written "
                        "record acquires human provenance")
    authority = record.get("program_authority")
    projection = authority is not None
    if projection:
        # A DERIVED record: the human answered the PROGRAM question about a program plan that
        # fixed this child by digest; the per-document question was never posed, and recording it
        # as answered would fabricate a decision.
        if record.get("decision_source") != PROJECTION_DECISION_SOURCE:
            problems.append("a record carrying program_authority must record decision_source %s; "
                            "any other source claims a decision that was not the one made"
                            % PROJECTION_DECISION_SOURCE)
        problems.extend(_program_authority_problems(authority))
    else:
        if record.get("decision_source") == PROJECTION_DECISION_SOURCE:
            problems.append("decision_source %s without a program_authority block claims a "
                            "projection with no projected authority; the block and the source "
                            "travel together" % PROJECTION_DECISION_SOURCE)
        elif record.get("decision_source") not in DECISION_SOURCES:
            problems.append("decision_source %r is not one of %s" % (record.get("decision_source"),
                                                                     list(DECISION_SOURCES)))
    stamp = str(record.get("approved_on") or "")
    parsed = None
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S"):
        try:
            parsed = datetime.datetime.strptime(stamp, fmt)
            break
        except ValueError:
            continue
    if parsed is None:
        problems.append("approved_on %r is not a date" % stamp)
    expected_question = PROGRAM_APPROVAL_QUESTION if projection else APPROVAL_QUESTION
    if record.get("approval_question") != expected_question:
        problems.append("the recorded question is not the question the human actually answered "
                        "(%s); a different question is a different decision"
                        % ("the one program approval question" if projection
                           else "the one approval question"))
    if record.get("response") != RESPONSE:
        problems.append("response %r is not the exact affirmative %r; anything else records "
                        "nothing" % (record.get("response"), RESPONSE))
    if record.get("scope") != SCOPE:
        problems.append("scope %r is not %s" % (record.get("scope"), SCOPE))
    covers = record.get("covers")
    if not isinstance(covers, list) or sorted(covers) != sorted(COVERS):
        problems.append("covers must be exactly the recorded lifecycle set %s" % list(COVERS))
    grants = record.get("grants_no_authority")
    if not isinstance(grants, dict):
        problems.append("grants_no_authority is not a mapping")
    else:
        for key in NO_AUTHORITY_KEYS:
            if grants.get(key) is not False:
                problems.append("grants_no_authority.%s must be explicitly false" % key)
        for key, value in grants.items():
            if key not in NO_AUTHORITY_KEYS and bool(value):
                problems.append("grants_no_authority carries the extra truthy key %r; a denial "
                                "block is not a place to hide a grant" % key)
    for claim in FORBIDDEN_CLAIMS:
        if bool(record.get(claim)):
            problems.append("the approval asserts the forbidden claim %r" % claim)
    if record.get("revoked") not in (None, False, True):
        problems.append("revoked must be boolean when present")
    revocation = record.get("revocation")
    if revocation is not None:
        if not isinstance(revocation, dict) or \
                sorted(revocation) != sorted(("revoked_by", "revoked_on", "reason")):
            problems.append("revocation must carry exactly revoked_by, revoked_on, and reason")
    target = str(record.get("target_root") or "")
    if ".." in target.replace("\\", "/").split("/"):
        problems.append("target_root traverses upward")
    return problems


def _program_authority_problems(authority):
    """Everything wrong with one program_authority block. The block is CLOSED: exactly the
    recorded fields, every binding digest-scoped, so a derived record can neither hide extra
    authority nor omit the provenance that names the human decision it projects."""
    problems = []
    if not isinstance(authority, dict):
        return ["program_authority is not a mapping"]
    extra = sorted(set(authority) - set(prog_check.PROGRAM_AUTHORITY_FIELDS))
    missing = sorted(set(prog_check.PROGRAM_AUTHORITY_FIELDS) - set(authority))
    if extra:
        problems.append("program_authority carries unknown field(s) %s; the block is closed"
                        % extra)
    if missing:
        problems.append("program_authority is missing field(s) %s; a projection names the whole "
                        "decision it carries" % missing)
    if extra or missing:
        return problems
    digest = str(authority.get("program_plan_digest") or "")
    if not SHA256_RX.fullmatch(digest):
        problems.append("program_authority.program_plan_digest is not 64-hex")
    ref_match = prog_check.PROGRAM_APPROVAL_REF_RX.fullmatch(
        str(authority.get("program_approval_ref") or ""))
    if not ref_match:
        problems.append("program_authority.program_approval_ref %r is not a digest-scoped "
                        "program approval name" % authority.get("program_approval_ref"))
    elif SHA256_RX.fullmatch(digest) and ref_match.group(1) != digest[:12]:
        problems.append("program_authority.program_approval_ref names another program's "
                        "approval; a projection that binds the wrong program carries the wrong "
                        "decision")
    if not prog_check.APPROVAL_ID_RX.fullmatch(str(authority.get("program_approval_id") or "")):
        problems.append("program_authority.program_approval_id %r is outside the safe vocabulary"
                        % authority.get("program_approval_id"))
    summary_match = prog_check.SUMMARY_REF_RX.fullmatch(
        str(authority.get("program_summary_ref") or ""))
    if not summary_match:
        problems.append("program_authority.program_summary_ref %r is not a digest-scoped program "
                        "summary name" % authority.get("program_summary_ref"))
    elif SHA256_RX.fullmatch(digest) and summary_match.group(1) != digest[:12]:
        problems.append("program_authority.program_summary_ref names another program's summary; "
                        "the summary bound here is the one the human actually read")
    if not SHA256_RX.fullmatch(str(authority.get("program_summary_sha256") or "")):
        problems.append("program_authority.program_summary_sha256 is not 64-hex")
    if not prog_check.ARTIFACT_ID_RX.fullmatch(str(authority.get("artifact_id") or "")):
        problems.append("program_authority.artifact_id %r is outside the safe vocabulary"
                        % authority.get("artifact_id"))
    return problems


def _valid_program_authority():
    program_digest = "ef" * 32
    return {
        "program_approval_ref": "program_approval.%s.yml" % program_digest[:12],
        "program_approval_id": "apa-synthetic-program-efefefef",
        "program_plan_digest": program_digest,
        "program_summary_ref": "program_summary.%s.md" % program_digest[:12],
        "program_summary_sha256": "0123456789abcdef" * 4,
        "artifact_id": "wk01-exit-ticket-a",
    }


def _valid_projection_record():
    record = _valid_record()
    record["decision_source"] = PROJECTION_DECISION_SOURCE
    record["approval_question"] = PROGRAM_APPROVAL_QUESTION
    record["program_authority"] = _valid_program_authority()
    return record


def _valid_record():
    digest = "ab" * 32
    return {
        "schema_type": SCHEMA, "approval_id": "ada-synthetic-check-abababab",
        "course_title": "Introductory Statistics (synthetic)",
        "assessment_title": "Unit Review", "assessment_family": "problem_set",
        "plan_ref": "plan.resolved.%s.yml" % digest[:12], "plan_digest": digest,
        "summary_ref": "approval_summary.%s.md" % digest[:12], "summary_sha256": "cd" * 32,
        "target_root": "D:/synthetic-draft-home/unit-review",
        "approved_by": "Morgan Reviewer", "recorded_by": "synthetic recording seam (self-test)",
        "approved_on": "2026-08-10", "decision_source": "direct_human_approval",
        "approval_question": APPROVAL_QUESTION, "response": RESPONSE, "scope": SCOPE,
        "covers": list(COVERS),
        "grants_no_authority": {key: False for key in NO_AUTHORITY_KEYS},
    }


def self_test():
    errs = []
    clean = _valid_record()
    found = validate_approval(clean)
    if found:
        errs.append("clean approval rejected: %s" % found)
    import copy
    mutations = (
        ("template note", lambda r: r.update({"template_note": "unfilled"})),
        ("empty approver", lambda r: r.update({"approved_by": ""})),
        ("machine approver", lambda r: r.update({"approved_by": "the harness"})),
        ("placeholder approver", lambda r: r.update({"approved_by": "PENDING"})),
        ("recorder equals approver", lambda r: r.update({"recorded_by": "Morgan Reviewer"})),
        ("wrong question", lambda r: r.update({"approval_question": "Proceed?"})),
        ("wrong response", lambda r: r.update({"response": "yes"})),
        ("wrong scope", lambda r: r.update({"scope": "everything"})),
        ("wrong summary scope", lambda r: r.update({"summary_ref":
                                                    "approval_summary.%s.md" % ("9" * 12)})),
        ("short covers", lambda r: r.update({"covers": list(COVERS)[:3]})),
        ("granting key", lambda r: r["grants_no_authority"].update({"lms_write": True})),
        ("hidden grant", lambda r: r["grants_no_authority"].update({"quiet_extra": True})),
        ("forbidden claim", lambda r: r.update({"release_ready": True})),
        ("bad date", lambda r: r.update({"approved_on": "yesterday"})),
        ("traversing target", lambda r: r.update({"target_root": "D:/a/../b"})),
        ("bad family", lambda r: r.update({"assessment_family": "oral_exam"})),
        ("projection source without authority block",
         lambda r: r.update({"decision_source": PROJECTION_DECISION_SOURCE})),
        ("authority block without projection source",
         lambda r: r.update({"program_authority": _valid_program_authority()})),
        ("authority block with child question",
         lambda r: r.update({"decision_source": PROJECTION_DECISION_SOURCE,
                             "program_authority": _valid_program_authority()})),
    )
    for label, mutate in mutations:
        record = copy.deepcopy(clean)
        mutate(record)
        if not validate_approval(record):
            errs.append("mutation not caught: %s" % label)
    projection = _valid_projection_record()
    found = validate_approval(projection)
    if found:
        errs.append("clean projection approval rejected: %s" % found)
    projection_mutations = (
        ("ordinary source on a projection",
         lambda r: r.update({"decision_source": "direct_human_approval"})),
        ("child question on a projection",
         lambda r: r.update({"approval_question": APPROVAL_QUESTION})),
        ("extra authority field",
         lambda r: r["program_authority"].update({"extra_grant": True})),
        ("missing authority field",
         lambda r: r["program_authority"].pop("program_summary_sha256")),
        ("authority ref outside its digest scope",
         lambda r: r["program_authority"].update({"program_approval_ref":
                                                  "program_approval.%s.yml" % ("9" * 12)})),
        ("authority summary outside its digest scope",
         lambda r: r["program_authority"].update({"program_summary_ref":
                                                  "program_summary.%s.md" % ("9" * 12)})),
        ("malformed authority digest",
         lambda r: r["program_authority"].update({"program_plan_digest": "not-hex"})),
        ("unsafe artifact id",
         lambda r: r["program_authority"].update({"artifact_id": "Wk01 Ticket!"})),
    )
    for label, mutate in projection_mutations:
        record = copy.deepcopy(projection)
        mutate(record)
        if not validate_approval(record):
            errs.append("projection mutation not caught: %s" % label)
    revoked = copy.deepcopy(clean)
    revoked["revoked"] = True
    revoked["revocation"] = {"revoked_by": "Morgan Reviewer", "revoked_on": "2026-08-11",
                             "reason": "superseded"}
    if validate_approval(revoked):
        errs.append("a well-formed revoked record must still validate structurally")
    return errs


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--path", help="an approval YAML to validate")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for err in errs:
            print("SELF-TEST FAIL: %s" % err)
        print("check_assessment_draft_approval_structure self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        record = yaml.safe_load(open(args.path, encoding="utf-8"))
        problems = validate_approval(record)
        for problem in problems:
            print("FINDING: %s" % problem)
        print("approval: %s" % ("FAIL" if problems else "OK"))
        return 1 if problems else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
