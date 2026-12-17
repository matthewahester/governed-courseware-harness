#!/usr/bin/env python3
"""check:instructor_guide_program_approval_structure — one recorded human decision, or nothing.

CANDIDATE checker of the Instructor Guide Program kernel v0.1 (operating-session proposal,
mission CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001). Validates one recorded PROGRAM approval
against contract:instructor_guide_program_approval: the closed field set, the exact program
question/response/scope/covers literals, the digest-scoped plan and summary bindings, the igpa-
id vocabulary, the named-human approver through the repository's union human-authorship gate,
the recorder distinct from the approver, template and placeholder refusals, and the complete
all-false twelve-key negative-authority block. The program question literal is imported from
the WEEKLY approval checker — one literal, one owner — because every projected child approval
records exactly this question. Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import copy
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import authoring_draft_grant as _adg  # noqa: E402
import check_weekly_instructor_guide_approval_structure as wappr  # noqa: E402

CHECK_ID = "check:instructor_guide_program_approval_structure"
SCHEMA = "instructor_guide_program_approval"

APPROVAL_QUESTION = wappr.PROGRAM_APPROVAL_QUESTION
RESPONSE = "approved"
SCOPE = "private_weekly_instructor_guide_program"
# The PROGRAM approval is itself always a standalone human decision; the projection source
# belongs to CHILD approvals only, and a program approval claiming it refuses.
DECISION_SOURCES = ("direct_human_approval", "explicit_approval_file")
COVERS = ("child_plan_projection", "projected_child_approval_recording",
          "serial_child_production_through_weekly_kernel", "clean_pdf_delivery_per_week",
          "parent_manifest_receipt_and_report",
          "idempotent_re_entry_and_deterministic_settlement",
          "per_week_revision_and_rerender_under_projected_child_approvals",
          "exact_child_recovery")
NO_AUTHORITY_KEYS = ("publication", "deployment", "lms_write", "release", "promotion",
                     "distribution", "private_assessment_access", "companion_access",
                     "correctness_acceptance", "accessibility_signoff",
                     "pedagogical_acceptance", "real_course_execution")
FORBIDDEN_CLAIMS = ("release_ready", "publication_approved", "lms_ready",
                    "correctness_certified", "accessibility_certified", "pedagogy_certified",
                    "guide_accepted", "companion_authorized", "rights_cleared",
                    "course_run_authorized")

REQUIRED_FIELDS = ("schema_type", "approval_id", "course_title", "term_label", "plan_ref",
                   "plan_digest", "summary_ref", "summary_sha256", "target_root",
                   "delivery_root", "approved_by", "recorded_by", "approved_on",
                   "decision_source", "approval_question", "response", "scope", "covers",
                   "grants_no_authority")
OPTIONAL_FIELDS = ("response_verbatim", "basis", "revoked", "revocation")
ALLOWED_FIELDS = REQUIRED_FIELDS + OPTIONAL_FIELDS
REVOCATION_KEYS = ("revoked_by", "revoked_on", "reason")

APPROVAL_ID_RX = wappr.PROGRAM_APPROVAL_ID_RX
PLAN_REF_RX = re.compile(r"^[A-Za-z0-9._-]+\.resolved\.([0-9a-f]{12})\.yml$")
SUMMARY_REF_RX = wappr.PROGRAM_SUMMARY_REF_RX
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2})?$")
PLACEHOLDER_RX = re.compile(r"^\s*(?:PENDING|FILL[ _-]?IN|TBD|<[^>]*>)\s*$", re.I)


def validate_approval(d):
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(d, dict):
        return ["approval is not a mapping"]
    if "template_note" in d:
        err("carries template_note — an unfilled template is not a decision; the recording "
            "interface refuses it until a named human's affirmative answer fills it")
    for k in d:
        if str(k) not in ALLOWED_FIELDS and str(k) not in ("template_note",
                                                           "expect_error_contains"):
            err("carries unknown field %r; the approval grammar is closed" % k)
    if d.get("schema_type") != SCHEMA:
        err("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    for f in REQUIRED_FIELDS:
        v = d.get(f)
        if v is None or (isinstance(v, str) and not v.strip()):
            err("missing or unfilled required field %s — an unfilled record is not a decision" % f)
    for f in ("approved_by", "recorded_by", "approved_on", "response"):
        v = d.get(f)
        if isinstance(v, str) and v.strip() and PLACEHOLDER_RX.match(v):
            err("%s is a placeholder (%r), not a decision" % (f, v))

    aid = str(d.get("approval_id") or "")
    if aid and not APPROVAL_ID_RX.match(aid):
        err("approval_id %r is outside the igpa- vocabulary — an id outside the vocabulary "
            "refuses, never sanitized" % aid)
    plan_ref = str(d.get("plan_ref") or "")
    plan_scope = None
    if plan_ref:
        m = PLAN_REF_RX.match(plan_ref)
        if not m:
            err("plan_ref %r is not a bare digest-scoped resolved-plan filename "
                "(<stem>.resolved.<12hex>.yml, no path)" % plan_ref)
        else:
            plan_scope = m.group(1)
    digest = str(d.get("plan_digest") or "")
    if digest and not SHA256_RX.match(digest):
        err("plan_digest must be 64 lowercase hex (found %r)" % digest)
    if plan_scope and digest and not digest.startswith(plan_scope):
        err("plan_ref carries digest scope %s but plan_digest begins %s — the filename and the "
            "identity must agree" % (plan_scope, digest[:12]))
    sref = str(d.get("summary_ref") or "")
    if sref:
        m = SUMMARY_REF_RX.match(sref)
        if not m:
            err("summary_ref %r is not program_approval_summary.<12hex>.md" % sref)
        elif digest and not digest.startswith(m.group(1)):
            err("summary_ref carries digest scope %s but plan_digest begins %s — the summary "
                "the human read is scoped to the plan it summarizes" % (m.group(1), digest[:12]))
    ssha = str(d.get("summary_sha256") or "")
    if ssha and not SHA256_RX.match(ssha):
        err("summary_sha256 must be 64 lowercase hex (found %r)" % ssha)

    approver = str(d.get("approved_by") or "")
    if approver.strip():
        if _adg.non_human_author(approver):
            err("approved_by %r is not a named human: it does not pass the human-authorship gate. An "
                "approval records HUMAN authority; a harness, a model, a runtime, or the recording "
                "interface may record a decision but may never be the one who decided — the harness "
                "never decides an approval" % (approver,))
    recorder = str(d.get("recorded_by") or "")
    if approver.strip() and recorder.strip() and approver.strip() == recorder.strip():
        err("recorded_by equals approved_by — the writer of a record and the maker of a "
            "decision are different roles")
    if d.get("decision_source") is not None and d.get("decision_source") not in DECISION_SOURCES:
        err("decision_source must be one of %s (found %r) — the program approval is itself a "
            "standalone human decision; the projection source belongs to child approvals only"
            % (list(DECISION_SOURCES), d.get("decision_source")))
    if str(d.get("approved_on") or "") and not DATE_RX.match(str(d.get("approved_on"))):
        err("approved_on must be YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS (found %r)"
            % d.get("approved_on"))
    if d.get("approval_question") is not None and \
            d.get("approval_question") != APPROVAL_QUESTION:
        err("approval_question is not the exact program question literal — a different question "
            "is a different decision (found %r)" % d.get("approval_question"))
    if d.get("response") is not None and d.get("response") != RESPONSE:
        err("response %r is not the exact affirmative %r — anything else was never recorded"
            % (d.get("response"), RESPONSE))
    if d.get("scope") is not None and d.get("scope") != SCOPE:
        err("scope must be %r (found %r)" % (SCOPE, d.get("scope")))
    covers = d.get("covers")
    if covers is not None and tuple(covers or ()) != COVERS:
        err("covers must be exactly %s in order (found %r) — the one approval's reach is a "
            "closed list, complete and exact" % (list(COVERS), covers))

    gna = d.get("grants_no_authority")
    if gna is not None:
        if not isinstance(gna, dict):
            err("grants_no_authority must be a mapping")
        else:
            for k in NO_AUTHORITY_KEYS:
                if k not in gna:
                    err("grants_no_authority missing %s — the negative space is part of what "
                        "the human approved, never an inference from silence" % k)
                elif gna.get(k) is not False:
                    err("grants_no_authority.%s must be exactly false (found %r)"
                        % (k, gna.get(k)))
            for k in gna:
                if k not in NO_AUTHORITY_KEYS:
                    # GENUINELY CLOSED (V01-002): an unknown key refuses whatever its value.
                    # A false-valued stranger is not harmless — it teaches readers that the
                    # block's vocabulary is open, and an open denial vocabulary is how a grant
                    # eventually hides in one.
                    err("grants_no_authority carries unknown key %r — the denial block's "
                        "vocabulary is closed, and an unknown key refuses even when its "
                        "value is false" % k)

    def _claims(node, path=""):
        hits = []
        if isinstance(node, dict):
            for k, v in node.items():
                if str(k) in FORBIDDEN_CLAIMS and v:
                    hits.append(path + str(k))
                hits += _claims(v, path + str(k) + ".")
        elif isinstance(node, list):
            for v in node:
                hits += _claims(v, path)
        return hits

    for h in _claims(d):
        err("carries forbidden truthy claim %r — an approval authorizes private drafts and "
            "asserts nothing beyond them" % h)

    rev = d.get("revocation")
    if d.get("revoked") is not None and not isinstance(d.get("revoked"), bool):
        err("revoked must be a boolean")
    if rev is not None:
        if not isinstance(rev, dict) or sorted(rev) != sorted(REVOCATION_KEYS):
            err("revocation must be exactly {%s}" % ", ".join(REVOCATION_KEYS))
        else:
            for k in REVOCATION_KEYS:
                if not str(rev.get(k) or "").strip():
                    err("revocation.%s is unfilled" % k)
    return errs


def validate_path(path):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable approval: %s" % e]
    return validate_approval(d)


def _clean_fixture():
    digest = "a" * 64
    return {
        "schema_type": SCHEMA,
        "approval_id": "igpa-stat20100-f2099-%s" % digest[:8],
        "course_title": "Foundations of Statistical Reasoning",
        "term_label": "Fall 2099",
        "plan_ref": "program.resolved.%s.yml" % digest[:12],
        "plan_digest": digest,
        "summary_ref": "program_approval_summary.%s.md" % digest[:12],
        "summary_sha256": "b" * 64,
        "target_root": "D:/synthetic-igp-home/program",
        "delivery_root": "D:/synthetic-igp-home/delivered",
        "approved_by": "Casey Quill",
        "recorded_by": "instructor guide program recording interface (synthetic validation)",
        "approved_on": "2099-09-01",
        "decision_source": "direct_human_approval",
        "approval_question": APPROVAL_QUESTION,
        "response": RESPONSE,
        "scope": SCOPE,
        "covers": list(COVERS),
        "grants_no_authority": {k: False for k in NO_AUTHORITY_KEYS},
    }


def self_test():
    errs = []
    clean = _clean_fixture()
    found = validate_approval(clean)
    if found:
        errs.append("clean in-memory program approval rejected: %s" % found)

    mutations = {
        "machine approver": lambda d: d.update({"approved_by": "operating assistant agent"}),
        "recorder equals approver": lambda d: d.update({"recorded_by": d["approved_by"]}),
        "unfilled response": lambda d: d.update({"response": ""}),
        "negative response": lambda d: d.update({"response": "not yet"}),
        "template note": lambda d: d.update({"template_note": "unfilled"}),
        "placeholder approver": lambda d: d.update({"approved_by": "PENDING"}),
        "digest scope disagreement": lambda d: d.update({"plan_digest": "f" * 64}),
        "truthy denial key": lambda d: d["grants_no_authority"].update({"publication": True}),
        "missing real_course_execution": lambda d: d["grants_no_authority"].pop(
            "real_course_execution"),
        "extra grant hidden in denial": lambda d: d["grants_no_authority"].update(
            {"may_publish": True}),
        "unknown FALSE-valued denial key": lambda d: d["grants_no_authority"].update(
            {"quiet_extra_denial": False}),
        "forbidden claim": lambda d: d.update({"basis": {"course_run_authorized": True}}),
        "weekly question on a program approval": lambda d: d.update(
            {"approval_question": wappr.APPROVAL_QUESTION}),
        "projection source on a program approval": lambda d: d.update(
            {"decision_source": wappr.PROGRAM_PROJECTION_SOURCE}),
        "wrong scope": lambda d: d.update({"scope": "private_weekly_instructor_guide"}),
        "covers subset": lambda d: d.update({"covers": list(COVERS)[:3]}),
        "unknown field": lambda d: d.update({"binder_authorized": True}),
        "wiga id on a program approval": lambda d: d.update(
            {"approval_id": "wiga-stat20100-%s" % ("a" * 8)}),
        "path-bearing plan_ref": lambda d: d.update(
            {"plan_ref": "../program.resolved.%s.yml" % ("a" * 12)}),
        "malformed revocation": lambda d: d.update({"revocation": {"revoked_by": "x"}}),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(clean)
        try:
            mutate(m)
        except Exception as e:
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_approval(m):
            errs.append("mutation not caught: %s" % name)
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="an instructor_guide_program_approval YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_instructor_guide_program_approval_structure self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
