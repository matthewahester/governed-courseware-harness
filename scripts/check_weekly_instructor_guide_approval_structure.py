#!/usr/bin/env python3
"""check:weekly_instructor_guide_approval_structure — one recorded human decision, or nothing.

CANDIDATE checker of the Weekly Instructor Guide kernel v0.1 (operating-session proposal, mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001). Validates one recorded approval against
contract:weekly_instructor_guide_approval: the closed field set, the exact question/response/scope/
covers literals, the digest-scoped plan and summary bindings, the named-human approver through the
repository's union human-authorship gate, the recorder distinct from the approver, template and
placeholder refusals, and the complete all-false negative-authority block. Evidence, not
certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import authoring_draft_grant as _adg  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_approval_structure"
SCHEMA = "weekly_instructor_guide_approval"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")

APPROVAL_QUESTION = ("Approve this Weekly Instructor Guide plan and create the private guide "
                     "package and clean teacher PDF?")
RESPONSE = "approved"
SCOPE = "private_weekly_instructor_guide_package_and_clean_pdf"
# WIDENED ADDITIVELY at V01-022 (mission CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001, on Matt
# Hester's recorded authorization). A THIRD decision source exists for exactly one situation: a
# child approval recorded as a STRICT PROJECTION of one recorded Instructor Guide Program
# approval. A projected approval records the PROGRAM question — the question the named human
# actually answered; the per-week question was never posed, and recording it as answered would
# fabricate a decision — and it MUST carry the closed `program_authority` block naming the exact
# recorded program decision it projects. One without the other refuses, in both directions, so
# the two standalone sources are untouched: an ordinary weekly approval validates exactly as it
# did before this widening, and nothing here weakens standalone weekly approval.
DECISION_SOURCES = ("direct_human_approval", "explicit_approval_file",
                    "program_approval_projection")
PROGRAM_PROJECTION_SOURCE = "program_approval_projection"
PROGRAM_APPROVAL_QUESTION = ("Approve this Instructor Guide program plan and create the private "
                             "weekly guides and clean teacher PDFs?")
# The closed projection-provenance block: every key required, no other key admitted. It binds the
# exact program approval (by digest-scoped filename AND id), the program plan's canonical digest,
# the program summary the human ACTUALLY read (by name AND byte digest), and the one exact week
# this projection covers. A projected approval may authorize NOTHING that was not already fixed
# by canonical digest inside the approved program plan at the human-decision moment.
PROGRAM_AUTHORITY_KEYS = ("program_approval_ref", "program_approval_id", "program_plan_digest",
                          "program_summary_ref", "program_summary_sha256", "week")
PROGRAM_APPROVAL_ID_RX = re.compile(r"^igpa-[a-z0-9][a-z0-9.-]{2,80}$")
PROGRAM_APPROVAL_REF_RX = re.compile(r"^program_approval\.([0-9a-f]{12})\.yml$")
PROGRAM_SUMMARY_REF_RX = re.compile(r"^program_approval_summary\.([0-9a-f]{12})\.md$")
COVERS = ("model_drafting_under_approved_plan", "structural_checking_and_repair",
          "private_guide_composition", "clean_pdf_render_and_delivery",
          "same_plan_content_revision", "same_plan_rerender", "exact_recovery_of_lost_guide",
          "deterministic_interruption_settlement")
# `distribution` is named because producing a private PDF does not send, email, publish, post,
# release, or accept it — those acts remain human-reserved.
NO_AUTHORITY_KEYS = ("publication", "deployment", "lms_write", "release", "promotion",
                     "distribution", "private_assessment_access", "companion_access",
                     "correctness_acceptance", "accessibility_signoff", "pedagogical_acceptance")
FORBIDDEN_CLAIMS = ("release_ready", "publication_approved", "lms_ready", "correctness_certified",
                    "accessibility_certified", "pedagogy_certified", "guide_accepted",
                    "companion_authorized", "rights_cleared")

REQUIRED_FIELDS = ("schema_type", "approval_id", "course_title", "week_label", "plan_ref",
                   "plan_digest", "summary_ref", "summary_sha256", "target_root",
                   "delivery_pdf_target", "approved_by", "recorded_by", "approved_on",
                   "decision_source", "approval_question", "response", "scope", "covers",
                   "grants_no_authority")
OPTIONAL_FIELDS = ("response_verbatim", "basis", "revoked", "revocation", "program_authority")
ALLOWED_FIELDS = REQUIRED_FIELDS + OPTIONAL_FIELDS
REVOCATION_KEYS = ("revoked_by", "revoked_on", "reason")

APPROVAL_ID_RX = re.compile(r"^wiga-[a-z0-9][a-z0-9.-]{2,80}$")
PLAN_REF_RX = re.compile(r"^[A-Za-z0-9._-]+\.resolved\.([0-9a-f]{12})\.yml$")
SUMMARY_REF_RX = re.compile(r"^approval_summary\.([0-9a-f]{12})\.md$")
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
        err("carries template_note — an unfilled template is not a decision; the recording interface "
            "refuses it until a named human's affirmative answer fills it")
    for k in d:
        # `expect_error_contains` is fixture metadata (the in-band expectation every bad fixture must
        # declare); it is not part of the grammar and never appears on a real record.
        if str(k) not in ALLOWED_FIELDS and str(k) not in ("template_note", "expect_error_contains"):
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
        err("approval_id %r is outside the wiga- vocabulary — an id outside the vocabulary refuses, "
            "never sanitized" % aid)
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
            err("summary_ref %r is not approval_summary.<12hex>.md" % sref)
        elif digest and not digest.startswith(m.group(1)):
            err("summary_ref carries digest scope %s but plan_digest begins %s — the summary the human "
                "read is scoped to the plan it summarizes" % (m.group(1), digest[:12]))
    ssha = str(d.get("summary_sha256") or "")
    if ssha and not SHA256_RX.match(ssha):
        err("summary_sha256 must be 64 lowercase hex (found %r)" % ssha)

    approver = str(d.get("approved_by") or "")
    if approver.strip():
        if _adg.non_human_author(approver):
            err("approved_by %r is not a named human: it does not pass the human-authorship gate. An "
                "approval records HUMAN authority; a harness, a model, a runtime, or the recording "
                "interface may record a decision but may never be the one who decided — the harness never "
                "decides an approval" % (approver,))
    recorder = str(d.get("recorded_by") or "")
    if approver.strip() and recorder.strip() and approver.strip() == recorder.strip():
        err("recorded_by equals approved_by — the writer of a record and the maker of a decision are "
            "different roles, and collapsing them is how a machine-written file acquires human "
            "provenance")
    src = d.get("decision_source")
    if src is not None and src not in DECISION_SOURCES:
        err("decision_source must be one of %s (found %r)" % (list(DECISION_SOURCES), src))
    if str(d.get("approved_on") or "") and not DATE_RX.match(str(d.get("approved_on"))):
        err("approved_on must be YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS (found %r)" % d.get("approved_on"))
    # THE QUESTION IS SOURCE-DEPENDENT (V01-022). A standalone approval records the weekly
    # question; a program projection records the PROGRAM question the human actually answered.
    # Recording the per-week question as answered under a projection would fabricate a decision
    # that was never posed, and recording the program question on a standalone approval would
    # claim a whole-course decision one week's approval never was.
    expected_question = (PROGRAM_APPROVAL_QUESTION if src == PROGRAM_PROJECTION_SOURCE
                         else APPROVAL_QUESTION)
    if d.get("approval_question") is not None and d.get("approval_question") != expected_question:
        err("approval_question is not the exact question literal for decision_source %r — a "
            "different question is a different decision (found %r)"
            % (src, d.get("approval_question")))
    # THE PROJECTION PAIRING IS REQUIRED-IFF, IN BOTH DIRECTIONS (V01-022): a projected approval
    # without its program_authority block binds no recorded program decision and refuses; a
    # standalone approval carrying one claims a projection that never happened and refuses.
    pa = d.get("program_authority")
    if src == PROGRAM_PROJECTION_SOURCE and pa is None:
        err("decision_source is program_approval_projection but no program_authority block is "
            "present — a projected approval names the recorded program decision it projects, "
            "exactly; one without the other refuses")
    if src is not None and src != PROGRAM_PROJECTION_SOURCE and pa is not None:
        err("carries a program_authority block under decision_source %r — only a "
            "program_approval_projection carries one; one without the other refuses" % src)
    if pa is not None:
        if not isinstance(pa, dict):
            err("program_authority must be a mapping")
        else:
            for k in pa:
                if str(k) not in PROGRAM_AUTHORITY_KEYS:
                    err("program_authority carries unknown key %r; the block is closed" % k)
            for k in PROGRAM_AUTHORITY_KEYS:
                v = pa.get(k)
                if v is None or (isinstance(v, str) and not v.strip()):
                    err("program_authority.%s is missing or unfilled — the projected decision is "
                        "bound exactly or not at all" % k)
            paid = str(pa.get("program_approval_id") or "")
            if paid and not PROGRAM_APPROVAL_ID_RX.match(paid):
                err("program_authority.program_approval_id %r is outside the igpa- vocabulary" % paid)
            pref = str(pa.get("program_approval_ref") or "")
            p_scope = None
            if pref:
                m = PROGRAM_APPROVAL_REF_RX.match(pref)
                if not m:
                    err("program_authority.program_approval_ref %r is not a bare digest-scoped "
                        "program approval filename (program_approval.<12hex>.yml, no path)" % pref)
                else:
                    p_scope = m.group(1)
            pdg = str(pa.get("program_plan_digest") or "")
            if pdg and not SHA256_RX.match(pdg):
                err("program_authority.program_plan_digest must be 64 lowercase hex (found %r)" % pdg)
            if p_scope and pdg and not pdg.startswith(p_scope):
                err("program_authority.program_approval_ref carries digest scope %s but "
                    "program_plan_digest begins %s — the filename and the identity must agree"
                    % (p_scope, pdg[:12]))
            psref = str(pa.get("program_summary_ref") or "")
            if psref:
                m = PROGRAM_SUMMARY_REF_RX.match(psref)
                if not m:
                    err("program_authority.program_summary_ref %r is not "
                        "program_approval_summary.<12hex>.md" % psref)
                elif pdg and not pdg.startswith(m.group(1)):
                    err("program_authority.program_summary_ref carries digest scope %s but "
                        "program_plan_digest begins %s — the summary the human read is scoped to "
                        "the plan it summarizes" % (m.group(1), pdg[:12]))
            pss = str(pa.get("program_summary_sha256") or "")
            if pss and not SHA256_RX.match(pss):
                err("program_authority.program_summary_sha256 must be 64 lowercase hex (found %r)"
                    % pss)
            wk = pa.get("week")
            if not isinstance(wk, int) or isinstance(wk, bool) or wk < 1:
                err("program_authority.week must be a positive integer — the one exact week this "
                    "projection covers (found %r)" % (wk,))
    if d.get("response") is not None and d.get("response") != RESPONSE:
        err("response %r is not the exact affirmative %r — anything else was never recorded"
            % (d.get("response"), RESPONSE))
    if d.get("scope") is not None and d.get("scope") != SCOPE:
        err("scope must be %r (found %r)" % (SCOPE, d.get("scope")))
    covers = d.get("covers")
    if covers is not None and tuple(covers or ()) != COVERS:
        err("covers must be exactly %s in order (found %r) — the one approval's reach is a closed "
            "list, complete and exact" % (list(COVERS), covers))

    gna = d.get("grants_no_authority")
    if gna is not None:
        if not isinstance(gna, dict):
            err("grants_no_authority must be a mapping")
        else:
            for k in NO_AUTHORITY_KEYS:
                if k not in gna:
                    err("grants_no_authority missing %s — the negative space is part of what the human "
                        "approved, never an inference from silence" % k)
                elif gna.get(k) is not False:
                    err("grants_no_authority.%s must be exactly false (found %r)" % (k, gna.get(k)))
            for k, v in gna.items():
                if k not in NO_AUTHORITY_KEYS and v:
                    err("grants_no_authority carries extra truthy key %r — a denial block is not a "
                        "place to hide a grant" % k)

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
        err("carries forbidden truthy claim %r — an approval authorizes a private draft and asserts "
            "nothing beyond it" % h)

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
        "approval_id": "wiga-selftest-plan-%s" % digest[:8],
        "course_title": "Foundations of Statistical Reasoning",
        "week_label": "Week 5",
        "plan_ref": "plan.weekly_guide.resolved.%s.yml" % digest[:12],
        "plan_digest": digest,
        "summary_ref": "approval_summary.%s.md" % digest[:12],
        "summary_sha256": "b" * 64,
        "target_root": "D:/synthetic-wig-home/week05-guide",
        "delivery_pdf_target": "D:/synthetic-wig-home/STAT_20100_Week_05_Instructor_Guide.pdf",
        "approved_by": "Casey Quill",
        "recorded_by": "weekly instructor guide recording interface (synthetic validation)",
        "approved_on": "2099-09-02",
        "decision_source": "direct_human_approval",
        "approval_question": APPROVAL_QUESTION,
        "response": RESPONSE,
        "scope": SCOPE,
        "covers": list(COVERS),
        "grants_no_authority": {k: False for k in NO_AUTHORITY_KEYS},
    }


def _clean_projected_fixture():
    """A clean PROJECTED child approval (V01-022): the program question, the projection source,
    and the complete closed program_authority block. Everything else is the ordinary child shape."""
    d = _clean_fixture()
    pdg = "c" * 64
    d["decision_source"] = PROGRAM_PROJECTION_SOURCE
    d["approval_question"] = PROGRAM_APPROVAL_QUESTION
    d["program_authority"] = {
        "program_approval_ref": "program_approval.%s.yml" % pdg[:12],
        "program_approval_id": "igpa-selftest-program-%s" % pdg[:8],
        "program_plan_digest": pdg,
        "program_summary_ref": "program_approval_summary.%s.md" % pdg[:12],
        "program_summary_sha256": "d" * 64,
        "week": 5,
    }
    return d


def self_test():
    import copy
    errs = []
    clean = _clean_fixture()
    found = validate_approval(clean)
    if found:
        errs.append("clean in-memory approval rejected: %s" % found)
    # V01-022: the projected shape is validated as a FIRST-CLASS clean record, and the standalone
    # shape above stays untouched — both must pass, or the widening weakened something.
    projected = _clean_projected_fixture()
    found = validate_approval(projected)
    if found:
        errs.append("clean in-memory PROJECTED approval rejected: %s" % found)

    bad = sorted(glob.glob(os.path.join(FIXTURES, "approval.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad approval fixtures under %s" % FIXTURES)
    for p in bad:
        b = os.path.basename(p)
        found = validate_path(p)
        if not found:
            errs.append("bad approval fixture %s was NOT rejected" % b)
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                d = yaml.safe_load(fh) or {}
        except yaml.YAMLError:
            d = {}
        want = str((d or {}).get("expect_error_contains") or "").strip() if isinstance(d, dict) else ""
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains — a fixture that does not say "
                        "WHICH defect it proves cannot detect a checker that drifted" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s was rejected, but for the wrong reason: expected an error "
                        "containing %r; got %r" % (b, want, found))

    mutations = {
        "machine approver": lambda d: d.update({"approved_by": "operating assistant agent"}),
        "recorder equals approver": lambda d: d.update({"recorded_by": d["approved_by"]}),
        "unfilled response": lambda d: d.update({"response": ""}),
        "negative response": lambda d: d.update({"response": "not yet"}),
        "template note": lambda d: d.update({"template_note": "unfilled"}),
        "placeholder approver": lambda d: d.update({"approved_by": "PENDING"}),
        "digest scope disagreement": lambda d: d.update({"plan_digest": "f" * 64}),
        "truthy denial key": lambda d: d["grants_no_authority"].update({"publication": True}),
        "extra grant hidden in denial": lambda d: d["grants_no_authority"].update({"may_publish": True}),
        "forbidden claim": lambda d: d.update({"basis": {"release_ready": True}}),
        "wrong question": lambda d: d.update({"approval_question": "Approve this plan?"}),
        "wrong scope": lambda d: d.update({"scope": "local_draft_and_preview"}),
        "covers subset": lambda d: d.update({"covers": list(COVERS)[:3]}),
        "unknown field": lambda d: d.update({"grants_authority": "all"}),
        "path-bearing plan_ref": lambda d: d.update({"plan_ref": "../plan.resolved.%s.yml" % ("a" * 12)}),
        "malformed revocation": lambda d: d.update({"revocation": {"revoked_by": "x"}}),
        "projection source without program_authority": lambda d: d.update(
            {"decision_source": PROGRAM_PROJECTION_SOURCE,
             "approval_question": PROGRAM_APPROVAL_QUESTION}),
        "program question under a direct source": lambda d: d.update(
            {"approval_question": PROGRAM_APPROVAL_QUESTION}),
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

    # V01-022: the projected shape's own refusal matrix, mutated from the clean PROJECTED record so
    # each case isolates one defect of the projection grammar.
    projected_mutations = {
        "program_authority under a direct source": lambda d: d.update(
            {"decision_source": "direct_human_approval",
             "approval_question": APPROVAL_QUESTION}),
        "projected approval carrying the weekly question": lambda d: d.update(
            {"approval_question": APPROVAL_QUESTION}),
        "unknown key inside program_authority": lambda d: d["program_authority"].update(
            {"program_notes": "extra"}),
        "unfilled program_authority member": lambda d: d["program_authority"].update(
            {"program_summary_sha256": ""}),
        "program digest scope disagreement": lambda d: d["program_authority"].update(
            {"program_plan_digest": "f" * 64}),
        "path-bearing program_approval_ref": lambda d: d["program_authority"].update(
            {"program_approval_ref": "../program_approval.%s.yml" % ("c" * 12)}),
        "program approval id outside the igpa- vocabulary": lambda d: d["program_authority"].update(
            {"program_approval_id": "wiga-not-a-program-id"}),
        "non-integer projected week": lambda d: d["program_authority"].update({"week": "five"}),
        "zero projected week": lambda d: d["program_authority"].update({"week": 0}),
    }
    for name, mutate in projected_mutations.items():
        m = copy.deepcopy(projected)
        try:
            mutate(m)
        except Exception as e:
            errs.append("projected mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_approval(m):
            errs.append("projected mutation not caught: %s" % name)
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a weekly_instructor_guide_approval YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_approval_structure self-test: %s"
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
