#!/usr/bin/env python3
"""check:assessment_program_approval_structure — read-only structural check of an Assessment
Program approval record.

ONE program approval RECORDS a decision a named human already made about a COMPLETE course
assessment program; it never makes one. The record binds the resolved program plan by canonical
digest AND by filename, the shown program summary by name AND byte digest, the one target root,
and the one scope — and it distinguishes the human APPROVER from the interface that RECORDED the
decision. An unfilled template is not a decision; a different question is a different decision; a
response other than the exact affirmative is not an approval.

The projection invariant, stated once: this one approval authorizes the recording of per-document
child approvals, and a derived child approval may authorize NOTHING that was not already fixed by
digest inside the approved program plan at the moment the human decided — every child resolved
plan is bound there by canonical digest, so the projection carries a decision, never makes one.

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

SCHEMA = "assessment_program_approval"
APPROVAL_QUESTION = ("Approve this Assessment program plan and create the private draft "
                     "assessments?")
RESPONSE = "approved"
SCOPE = "private_assessment_program_drafts"
DECISION_SOURCES = ("direct_human_approval", "explicit_approval_file")

# The one program approval covers the complete child-draft lifecycle it projects — including the
# standing revision, rerender, and reconstruction authority every derived child approval
# necessarily carries — and the program's own accounting. Nothing else.
COVERS = ("child_plan_binding", "child_approval_recording", "child_key_free_composition",
          "child_pdf_production", "child_defect_repair_and_retry", "child_same_plan_revision",
          "child_same_plan_rerender", "child_lost_draft_reconstruction",
          "program_manifest_reconciliation", "program_receipt_and_report")

# Everything this approval is NOT: each key must be present and explicitly False.
NO_AUTHORITY_KEYS = ("publication", "deployment", "lms_write", "release", "answer_key_creation",
                     "scoring_authority", "secure_variant_creation", "correctness_certification",
                     "accessibility_certification", "private_content_access")

# Claims that may never be asserted anywhere in an approval record.
FORBIDDEN_CLAIMS = ("release_ready", "student_final", "lms_ready", "publication_approved",
                    "correctness_certified", "accessibility_certified", "scoring_approved",
                    "secure_delivery_approved", "rights_cleared", "pedagogy_certified",
                    "answer_key_authorized")

REQUIRED_FIELDS = ("schema_type", "approval_id", "course_title", "program_title", "plan_ref",
                   "plan_digest", "summary_ref", "summary_sha256", "target_root", "approved_by",
                   "recorded_by", "approved_on", "decision_source", "approval_question",
                   "response", "scope", "covers", "grants_no_authority")

OPTIONAL_FIELDS = ("response_verbatim", "basis", "revoked", "revocation")
ALLOWED_FIELDS = REQUIRED_FIELDS + OPTIONAL_FIELDS

APPROVAL_ID_RX = re.compile(r"^apa-[a-z0-9][a-z0-9.-]{2,80}$")
SUMMARY_REF_RX = re.compile(r"^program_summary\.([0-9a-f]{12})\.md$")
# fullmatch on a bare filename: a plan_ref is the artifact's own name beside the approval, never a
# path, so no traversing or drive-qualified prefix can ride in front of the digest scope
PLAN_REF_RX = re.compile(r"^[A-Za-z0-9._-]+\.resolved\.([0-9a-f]{12})\.yml$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
PLACEHOLDER_RX = re.compile(r"^\s*(?:PENDING|FILL[ _-]?IN|TBD|<[^>]*>)\s*$", re.IGNORECASE)

# One artifact id names one planned assessment inside a program plan AND the folder its child
# draft lands in, so the vocabulary is a filename-safe slug screened against answer-material and
# publication-surface tokens where it is consumed.
ARTIFACT_ID_RX = re.compile(r"^[a-z0-9][a-z0-9-]{2,40}$")

# The closed shape of the program_authority block a DERIVED child approval carries. The child
# approval checker validates it; this module owns the vocabulary so the two checkers cannot
# drift. program_summary_ref/sha256 bind the document the human ACTUALLY read; the child's own
# summary binding names the derived per-document summary, which the contract labels derived and
# never shown.
PROJECTION_DECISION_SOURCE = "program_approval_projection"
PROGRAM_AUTHORITY_FIELDS = ("program_approval_ref", "program_approval_id", "program_plan_digest",
                            "program_summary_ref", "program_summary_sha256", "artifact_id")
PROGRAM_APPROVAL_REF_RX = re.compile(r"^program_approval\.([0-9a-f]{12})\.yml$")


def validate_approval(record):
    """Everything wrong with one program approval record. Empty list = a recordable human
    decision."""
    problems = []
    if not isinstance(record, dict):
        return ["the program approval is not a mapping"]
    if "template_note" in record:
        problems.append("this is the unfilled program approval template; an unfilled template is "
                        "not a decision")
    for field in REQUIRED_FIELDS:
        value = record.get(field)
        if value is None or (isinstance(value, str) and not value.strip()) or \
                (isinstance(value, (list, dict)) and not value):
            problems.append("%s is missing or empty; an unfilled record is not a decision" % field)
    if problems:
        return problems
    # CLOSED KEY SET. A denial block is not a place to hide a grant, and neither is a stray
    # top-level field: an approval record says exactly what this vocabulary can say.
    unknown = sorted(str(k) for k in record if str(k) not in ALLOWED_FIELDS)
    if unknown:
        problems.append("the program approval carries unknown field(s) %s; the approval grammar "
                        "is closed, so no field outside it can imply an authority" % unknown)
    if record.get("schema_type") != SCHEMA:
        problems.append("schema_type %r is not %s" % (record.get("schema_type"), SCHEMA))
    if not APPROVAL_ID_RX.fullmatch(str(record.get("approval_id") or "")):
        problems.append("approval_id %r is outside the safe vocabulary"
                        % record.get("approval_id"))
    digest = str(record.get("plan_digest") or "")
    if not SHA256_RX.fullmatch(digest):
        problems.append("plan_digest is not 64-hex")
    plan_match = PLAN_REF_RX.search(str(record.get("plan_ref") or ""))
    if not plan_match:
        problems.append("plan_ref %r is not a digest-scoped resolved program plan name"
                        % record.get("plan_ref"))
    elif SHA256_RX.fullmatch(digest) and plan_match.group(1) != digest[:12]:
        problems.append("plan_ref names another program plan's artifact; an approval that binds "
                        "the wrong document approves the wrong program")
    match = SUMMARY_REF_RX.fullmatch(str(record.get("summary_ref") or ""))
    if not match:
        problems.append("summary_ref %r is not a digest-scoped program summary name"
                        % record.get("summary_ref"))
    elif SHA256_RX.fullmatch(digest) and match.group(1) != digest[:12]:
        problems.append("summary_ref names another program's summary; an approval that binds the "
                        "wrong document approves the wrong program")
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
    if record.get("decision_source") not in DECISION_SOURCES:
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
    if record.get("approval_question") != APPROVAL_QUESTION:
        problems.append("the recorded question is not the one program approval question; a "
                        "different question is a different decision")
    if record.get("response") != RESPONSE:
        problems.append("response %r is not the exact affirmative %r; anything else records "
                        "nothing" % (record.get("response"), RESPONSE))
    if record.get("scope") != SCOPE:
        problems.append("scope %r is not %s" % (record.get("scope"), SCOPE))
    covers = record.get("covers")
    if not isinstance(covers, list) or \
            sorted(str(entry) for entry in covers) != sorted(COVERS):
        problems.append("covers must be exactly the recorded program lifecycle set %s"
                        % list(COVERS))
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
    revoked = record.get("revoked")
    if revoked not in (None, False, True):
        problems.append("revoked must be boolean when present")
    revocation = record.get("revocation")
    if revocation is not None:
        if not isinstance(revocation, dict) or \
                sorted(str(k) for k in revocation) != sorted(("revoked_by", "revoked_on",
                                                              "reason")):
            problems.append("revocation must carry exactly revoked_by, revoked_on, and reason")
        else:
            # a revocation is a HUMAN act with the same attribution discipline as the approval
            revoker = str(revocation.get("revoked_by") or "")
            if not revoker.strip() or _adg.non_human_author(revoker) or \
                    PLACEHOLDER_RX.fullmatch(revoker):
                problems.append("revocation.revoked_by %r does not read as a named human"
                                % revocation.get("revoked_by"))
            try:
                datetime.datetime.strptime(str(revocation.get("revoked_on") or ""), "%Y-%m-%d")
            except ValueError:
                problems.append("revocation.revoked_on %r is not a YYYY-MM-DD date"
                                % revocation.get("revoked_on"))
            if not str(revocation.get("reason") or "").strip():
                problems.append("revocation.reason is empty; a withdrawal states why")
    # the flag and its record travel together, in both directions
    if revoked is True and revocation is None:
        problems.append("revoked is true with no revocation block; a withdrawal names its human, "
                        "its date, and its reason")
    if revocation is not None and revoked is not True:
        problems.append("a revocation block is recorded but revoked is not true; the flag "
                        "consumers gate on and the record a human reads must agree")
    target = str(record.get("target_root") or "")
    if ".." in target.replace("\\", "/").split("/"):
        problems.append("target_root traverses upward")
    return problems


def _valid_record():
    digest = "ab" * 32
    return {
        "schema_type": SCHEMA, "approval_id": "apa-synthetic-check-abababab",
        "course_title": "Introductory Statistics (synthetic)",
        "program_title": "Synthetic course assessment program",
        "plan_ref": "program.resolved.%s.yml" % digest[:12], "plan_digest": digest,
        "summary_ref": "program_summary.%s.md" % digest[:12], "summary_sha256": "cd" * 32,
        "target_root": "D:/synthetic-program-home/fall",
        "approved_by": "Morgan Reviewer", "recorded_by": "synthetic recording seam (self-test)",
        "approved_on": "2026-08-16", "decision_source": "direct_human_approval",
        "approval_question": APPROVAL_QUESTION, "response": RESPONSE, "scope": SCOPE,
        "covers": list(COVERS),
        "grants_no_authority": {key: False for key in NO_AUTHORITY_KEYS},
    }


def self_test():
    errs = []
    clean = _valid_record()
    found = validate_approval(clean)
    if found:
        errs.append("clean program approval rejected: %s" % found)
    import copy
    mutations = (
        ("template note", lambda r: r.update({"template_note": "unfilled"})),
        ("empty approver", lambda r: r.update({"approved_by": ""})),
        ("machine approver", lambda r: r.update({"approved_by": "the harness"})),
        ("placeholder approver", lambda r: r.update({"approved_by": "PENDING"})),
        ("recorder equals approver", lambda r: r.update({"recorded_by": "Morgan Reviewer"})),
        ("wrong question", lambda r: r.update({"approval_question": "Proceed?"})),
        ("child question on a program approval",
         lambda r: r.update({"approval_question": "Approve this Assessment draft plan and create "
                                                  "the private PDF preview?"})),
        ("wrong response", lambda r: r.update({"response": "yes"})),
        ("wrong scope", lambda r: r.update({"scope": "everything"})),
        ("wrong summary scope", lambda r: r.update({"summary_ref":
                                                    "program_summary.%s.md" % ("9" * 12)})),
        ("wrong plan scope", lambda r: r.update({"plan_ref":
                                                 "program.resolved.%s.yml" % ("9" * 12)})),
        ("short covers", lambda r: r.update({"covers": list(COVERS)[:4]})),
        ("granting key", lambda r: r["grants_no_authority"].update({"lms_write": True})),
        ("hidden grant", lambda r: r["grants_no_authority"].update({"quiet_extra": True})),
        ("forbidden claim", lambda r: r.update({"release_ready": True})),
        ("bad date", lambda r: r.update({"approved_on": "yesterday"})),
        ("traversing target", lambda r: r.update({"target_root": "D:/a/../b"})),
        ("projection source on the program approval itself",
         lambda r: r.update({"decision_source": "program_approval_projection"})),
    )
    for label, mutate in mutations:
        record = copy.deepcopy(clean)
        mutate(record)
        if not validate_approval(record):
            errs.append("mutation not caught: %s" % label)
    revoked = copy.deepcopy(clean)
    revoked["revoked"] = True
    revoked["revocation"] = {"revoked_by": "Morgan Reviewer", "revoked_on": "2026-08-16",
                             "reason": "superseded"}
    if validate_approval(revoked):
        errs.append("a well-formed revoked record must still validate structurally")
    return errs


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--path", help="a program approval YAML to validate")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for err in errs:
            print("SELF-TEST FAIL: %s" % err)
        print("check_assessment_program_approval_structure self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        record = yaml.safe_load(open(args.path, encoding="utf-8"))
        problems = validate_approval(record)
        for problem in problems:
            print("FINDING: %s" % problem)
        print("program approval: %s" % ("FAIL" if problems else "OK"))
        return 1 if problems else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
