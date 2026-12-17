#!/usr/bin/env python3
"""check:course_draft_approval_structure — structural check of ONE Course Draft approval record.

The approval (contract:course_draft_approval) is the ONE meaningful authorization of the normal Course
Draft path: a named human answered "Approve this Course draft plan and create the local draft and
preview?" against a plain-language summary, and the interface recorded the decision — binding the
resolved plan by canonical digest, the shown summary by byte digest, the target root, and the
local-draft-and-preview scope, with the approver and the recorder as distinct roles. This check
validates the RECORD'S STRUCTURE; plan-digest equality, summary-digest equality, target measurement,
drift refusal, and the attempt history are the Course Draft kernel's world measurements
(scripts/_course_draft.py), not this checker's.

The harness never decides an approval: an approval TEMPLATE whose human-authority fields are unfilled is
refused here as an approval, by design. Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import io
import os
import re
import sys
import time

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import authoring_draft_grant as _adg  # noqa: E402  (non_human_author — the SINGLE human-authorship gate)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_ID = "check:course_draft_approval_structure"
SCHEMA = "course_draft_approval"
FIXTURES = os.path.join(ROOT, "examples", "course_draft_fixtures")

APPROVAL_QUESTION = "Approve this Course draft plan and create the local draft and preview?"
RESPONSE = "approved"
SCOPE = "local_draft_and_preview"
DECISION_SOURCES = ("direct_human_approval", "explicit_approval_file")
COVERS = ("charter_confirmation", "local_draft_generation", "internal_checking_and_repair",
          "disabled_execution_local_render")
NO_AUTHORITY_KEYS = ("publication", "deployment", "lms_write", "release_authority",
                     "private_assessment_access", "correctness_acceptance", "accessibility_signoff",
                     "rights_determination", "apply_to_accepted_course", "promotion")
FORBIDDEN_CLAIMS = ("may_publish", "may_deploy", "may_release", "may_write_lms", "may_accept_correctness",
                    "may_signoff_accessibility", "may_determine_rights", "may_apply", "may_promote",
                    "reusable_for_other_plans", "authorization_ceiling_override")
REQUIRED_FIELDS = ("schema_type", "approval_id", "approved_by", "recorded_by", "decision_source",
                   "approved_on", "approval_question", "response", "course", "plan_ref", "plan_digest",
                   "summary_ref", "summary_sha256", "target_root", "scope", "covers",
                   "grants_no_authority")
SHA_RX = re.compile(r"^[0-9a-f]{64}$")
# The approval id names the attempt-history file, so the id itself is filename-safe on every
# filesystem: lowercase slug vocabulary, refused (never sanitized) outside it.
APPROVAL_ID_RX = re.compile(r"^cda-[a-z0-9][a-z0-9.-]{2,80}$")
SUMMARY_REF_RX = re.compile(r"^approval_summary\.[0-9a-f]{12}\.md$")
PENDING_RX = re.compile(r"PENDING|FILL[_ ]?IN|TBD|<[^>]*>", re.I)
_WHEN_FORMATS = ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S")


def _unambiguous_when(value):
    text = str(value or "").strip()
    for fmt in _WHEN_FORMATS:
        try:
            time.strptime(text, fmt)
            return True
        except ValueError:
            continue
    return False


def validate_approval(approval):
    """Everything structurally wrong with an approval record. Empty list = well formed."""
    errors = []
    if not isinstance(approval, dict):
        return ["the approval is not a mapping"]
    if approval.get("schema_type") != SCHEMA:
        errors.append("schema_type %r is not %r" % (approval.get("schema_type"), SCHEMA))
    for field in REQUIRED_FIELDS:
        value = approval.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            errors.append("the approval declares no %s — an unfilled template is not a decision" % field)

    aid = str(approval.get("approval_id") or "")
    if aid and not APPROVAL_ID_RX.match(aid):
        errors.append("approval_id %r is outside the safe id vocabulary %s — the attempt history is "
                      "named by the id, so an unsafe id is refused rather than sanitized onto a "
                      "possibly-colliding filename" % (aid, APPROVAL_ID_RX.pattern))
    summary_ref = str(approval.get("summary_ref") or "")
    if summary_ref and not SUMMARY_REF_RX.match(summary_ref):
        errors.append("summary_ref %r is not a digest-scoped approval summary filename "
                      "(approval_summary.<12 hex>.md) — the approval names the exact summary the "
                      "human read" % summary_ref)
    plan_digest_value = str(approval.get("plan_digest") or "")
    if summary_ref and SUMMARY_REF_RX.match(summary_ref) and SHA_RX.match(plan_digest_value) \
            and summary_ref != "approval_summary.%s.md" % plan_digest_value[:12]:
        errors.append("summary_ref %r does not carry this approval's own plan-digest scope (%s…) — "
                      "an approval that names another plan's summary binds the wrong document"
                      % (summary_ref, plan_digest_value[:12]))
    who = str(approval.get("approved_by") or "")
    if who and _adg.non_human_author(who, aid):
        errors.append("approved_by %r is not a named human. An approval records HUMAN authority; a "
                      "harness, a model, a runtime, a state file, a report, or the operation itself may "
                      "record a decision but may never be the one who decided (OPERATING_RULES.md "
                      "section 5)." % (approval.get("approved_by"),))
    if who and PENDING_RX.search(who):
        errors.append("approved_by %r reads as an unfilled template placeholder, not a decision" % who)
    recorder = str(approval.get("recorded_by") or "")
    if recorder and who and recorder.strip() == who.strip():
        errors.append("recorded_by equals approved_by. The interface that WROTE the file and the human "
                      "who DECIDED are different roles, and collapsing them is how a machine-written "
                      "record acquires human provenance.")
    if approval.get("decision_source") not in DECISION_SOURCES:
        errors.append("decision_source %r is not one of %s"
                      % (approval.get("decision_source"), list(DECISION_SOURCES)))
    if approval.get("approved_on") and not _unambiguous_when(approval.get("approved_on")):
        errors.append("approved_on %r is not an unambiguous timestamp (YYYY-MM-DD or "
                      "YYYY-MM-DDTHH:MM:SS)" % (approval.get("approved_on"),))
    question = " ".join(str(approval.get("approval_question") or "").split())
    if question and question != APPROVAL_QUESTION:
        errors.append("approval_question %r is not the one meaningful question %r — a different question "
                      "is a different decision" % (question, APPROVAL_QUESTION))
    if approval.get("response") and str(approval.get("response")) != RESPONSE:
        errors.append("response %r is not %r — anything else is not an approval, and declining or "
                      "editing creates no approval state" % (approval.get("response"), RESPONSE))
    for field in ("plan_digest", "summary_sha256"):
        value = str(approval.get(field) or "")
        if value and not SHA_RX.match(value):
            errors.append("%s is not a 64-hex digest" % field)
    if approval.get("scope") and str(approval.get("scope")) != SCOPE:
        errors.append("scope %r is not %r — one approval, one scope: the local draft and its local "
                      "preview" % (approval.get("scope"), SCOPE))
    covers = approval.get("covers")
    if covers is not None and sorted(str(c) for c in (covers or [])) != sorted(COVERS):
        errors.append("covers %r is not exactly %s — the one approval covers charter confirmation, "
                      "local draft generation, internal checking and repair, and a disabled-execution "
                      "local render; a wider or narrower cover is a different decision"
                      % (covers, sorted(COVERS)))

    negative = approval.get("grants_no_authority")
    if negative is not None and not isinstance(negative, dict):
        errors.append("grants_no_authority is not a mapping")
    elif isinstance(negative, dict):
        for field in NO_AUTHORITY_KEYS:
            if field not in negative:
                errors.append("grants_no_authority omits %s — the negative space is part of what the "
                              "human approved, and an absent denial is not a denial" % field)
            elif negative.get(field) is not False:
                errors.append("grants_no_authority.%s is %r, not False. Publication, deployment, LMS "
                              "writes, release, private content, correctness acceptance, accessibility "
                              "sign-off, and rights determinations are separate and human-reserved; an "
                              "approval asserting any of them is malformed and refused."
                              % (field, negative.get(field)))
        for field in sorted(set(negative) - set(NO_AUTHORITY_KEYS)):
            if negative.get(field):
                errors.append("grants_no_authority asserts %r as true, which reads as an authority "
                              "claim hiding inside the denial block" % field)

    for field in FORBIDDEN_CLAIMS:
        if approval.get(field):
            errors.append("the approval asserts %s, which this path has no way to honour and refuses "
                          "rather than silently ignores" % field)

    if approval.get("revoked") is True:
        revocation = approval.get("revocation") or {}
        if not str(revocation.get("revoked_by") or "").strip() \
                or not str(revocation.get("revoked_on") or "").strip():
            errors.append("the approval is revoked but the revocation names no revoked_by/revoked_on")
    elif approval.get("revoked") not in (None, False):
        errors.append("revoked %r is neither True nor False" % (approval.get("revoked"),))

    target = str(approval.get("target_root") or "").replace("\\", "/")
    if target and ".." in [p for p in target.split("/") if p]:
        errors.append("target_root contains a traversal segment")
    return errors


def load_approval(path):
    with io.open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def _clean_record():
    return {
        "schema_type": SCHEMA,
        "approval_id": "cda-2026-08-05-selftest-001",
        "approved_by": "Casey Human Owner",
        "recorded_by": "operating assistant session",
        "decision_source": "direct_human_approval",
        "approved_on": "2026-08-05",
        "approval_question": APPROVAL_QUESTION,
        "response": RESPONSE,
        "course": "Synthetic Foundations of Inference",
        "plan_ref": "plan.clean.resolved.aaaaaaaaaaaa.yml",
        "plan_digest": "a" * 64,
        "summary_ref": "approval_summary.aaaaaaaaaaaa.md",
        "summary_sha256": "b" * 64,
        "target_root": "out/synthetic-course-draft",
        "scope": SCOPE,
        "covers": list(COVERS),
        "grants_no_authority": {k: False for k in NO_AUTHORITY_KEYS},
    }


def self_test():
    errs = []
    clean = _clean_record()
    findings = validate_approval(clean)
    if findings:
        errs.append("a clean approval was rejected: %s" % findings[:3])
    degradations = {
        "non-human approver": dict(clean, approved_by="the bounded authoring runtime"),
        "recorder equals approver": dict(clean, recorded_by=clean["approved_by"]),
        "unfilled template": dict(clean, approved_by="PENDING_HUMAN_DECISION", response=""),
        "publication asserted": dict(clean, grants_no_authority=dict(clean["grants_no_authority"],
                                                                     publication=True)),
        "missing correctness denial": dict(clean, grants_no_authority={
            k: False for k in NO_AUTHORITY_KEYS if k != "correctness_acceptance"}),
        "widened scope": dict(clean, scope="publish_and_release"),
        "different question": dict(clean, approval_question="Approve and publish this course?"),
        "capability claim": dict(clean, may_publish=True),
        "ambiguous timestamp": dict(clean, approved_on="08/05/2026"),
        "unsafe approval id": dict(clean, approval_id="CDA Unsafe/Id 001"),
        "unscoped summary reference": dict(clean, summary_ref="approval_summary.md"),
        "missing summary reference": {k: v for k, v in clean.items() if k != "summary_ref"},
        "another plan's summary scope": dict(clean, summary_ref="approval_summary.bbbbbbbbbbbb.md"),
    }
    for label, record in degradations.items():
        if not validate_approval(record):
            errs.append("degraded approval (%s) was NOT rejected" % label)
    bad = sorted(glob.glob(os.path.join(FIXTURES, "approval.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad approval fixtures")
    for path in bad:
        if not validate_approval(load_approval(path)):
            errs.append("bad approval fixture %s was NOT rejected" % os.path.basename(path))
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--path", help="a course_draft_approval YAML record")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif a.path:
        errs += validate_approval(load_approval(a.path))
    else:
        errs.append("nothing to check: pass --path or --self-test")
    print(CHECK_ID)
    for e in errs:
        print("  ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
