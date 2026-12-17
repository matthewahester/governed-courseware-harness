#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only structural check of the release-bar QA report. Evidence, not certification.
Exit 0 = clean. Writes nothing; executes nothing; inspects NO real content (synthetic fixtures only).

It verifies every required evidence family is present and kept in a SEPARATE stream, and fails closed on a
human-reserved verdict inferred from automated evidence: a human-reserved gate marked passed_automated; source
legality/public-use inferred from citation / public availability / an unknown-or-unverified license; math/stat
correctness inferred from render / lint / generation / computational reproduction; verification evidence treated
as pedagogical/rubric acceptance; a hidden unresolved stream; or a QA report claiming is_release. It certifies
nothing — the four sign-offs stay human-reserved.

Self-tests over examples/release_review_fixtures/ (schema_type: qa_report).
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _release_gates import PASSED, is_human_reserved  # noqa: E402  the SHARED release-gate vocabulary (no drift)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "release_review_fixtures")
CHECK_KEY = "qa_report_structure"
SCHEMA = "qa_report"

REQUIRED = ("package_under_review", "quality_gate_catalogue_status", "render_structural_evidence",
            "source_provenance_status", "public_private_lms_boundary_status", "correctness_reviewer_status",
            "pedagogy_reviewer_status", "accessibility_status", "assessment_security_status",
            "human_reserved_gate_status", "unresolved_issues", "release_recommendation")
# ALLOWLISTS (fail closed on anything else) — a human-reserved verdict may not be inferred from automated evidence
# or from a synonym the earlier denylists missed.
GOOD_LICENSE = {"recorded", "verified", "confirmed", "cleared", "verified_license", "licensed", "public_domain_verified"}
GOOD_HUMAN_BASIS = {"reviewer", "human", "human_review", "human_signoff", "human_sign_off"}
GOOD_SOURCE_BASIS = GOOD_HUMAN_BASIS | {"verified_license", "legal_review", "license_verified"}
UNRESOLVED_STREAMS = ("blocking_failures", "warnings", "holds", "deferred")


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _truthy(v):
    return v is True or _s(v).lower() in ("true", "yes", "1")


def validate(d):
    errs = []
    for f in REQUIRED:
        if d.get(f) in (None, "", [], {}):
            errs.append("QA report omits required evidence family: %s" % f)

    # source legality / public-use: a PASSED verdict requires an affirmatively verified license AND a human basis
    # (ALLOWLIST) — it is never inferred from citation / public availability / an unknown-or-unverified license
    sp = d.get("source_provenance_status") or {}
    if _s(sp.get("verdict")).lower() in PASSED:
        if _s(sp.get("license_status")).lower() not in GOOD_LICENSE or _s(sp.get("basis")).lower() not in GOOD_SOURCE_BASIS:
            errs.append("source legality/public-use marked %r without an affirmatively-verified license + human "
                        "basis — never inferred from citation / public availability / an unknown-or-unverified "
                        "license (license_status=%r, basis=%r)" % (sp.get("verdict"), sp.get("license_status"), sp.get("basis")))

    # math/stat correctness: a PASSED status requires a human reviewer basis (ALLOWLIST) — never from render /
    # lint / generation / computational reproduction
    cr = d.get("correctness_reviewer_status") or {}
    cst = _s(cr.get("status")).lower()
    if cst == "passed_automated":
        errs.append("math/stat correctness marked passed_automated — correctness is human-reserved (max ready_for_human_review)")
    if cst in PASSED and _s(cr.get("basis")).lower() not in GOOD_HUMAN_BASIS:
        errs.append("math/stat correctness marked %r without a human reviewer basis — never from "
                    "render/lint/generation/reproduction (basis=%r)" % (cr.get("status"), cr.get("basis")))

    # pedagogical acceptance: never derived from verification evidence; a PASSED status requires a human basis
    pr = d.get("pedagogy_reviewer_status") or {}
    if _truthy(pr.get("accepted_by_verification")):
        errs.append("pedagogical acceptance derived from verification evidence — verification evidence is not pedagogical/rubric acceptance (human-reserved)")
    if _s(pr.get("status")).lower() in PASSED and _s(pr.get("basis")).lower() not in GOOD_HUMAN_BASIS:
        errs.append("pedagogical acceptance marked %r without a human reviewer basis — pedagogy is human-reserved (basis=%r)" % (pr.get("status"), pr.get("basis")))

    # a human-reserved gate is never passed_automated (gate names CANONICALIZED so a short form cannot evade)
    for g in (d.get("human_reserved_gate_status") or []):
        if isinstance(g, dict) and is_human_reserved(g.get("gate")) and _s(g.get("status")).lower() == "passed_automated":
            errs.append("human-reserved gate %r marked passed_automated (max ready_for_human_review)" % g.get("gate"))

    # the release recommendation cannot be a release
    if _truthy((d.get("release_recommendation") or {}).get("is_release")):
        errs.append("QA report release_recommendation.is_release is truthy — a QA report is evidence and cannot release")

    # unresolved streams kept DISTINCT (none hidden)
    ui = d.get("unresolved_issues")
    if isinstance(ui, dict):
        for stream in UNRESOLVED_STREAMS:
            if stream not in ui:
                errs.append("unresolved_issues omits the %r stream — blockers/warnings/holds/deferred stay distinct, none hidden" % stream)
    elif ui not in (None, "", [], {}):
        errs.append("unresolved_issues must separate blocking_failures / warnings / holds / deferred (not one collapsed stream)")
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no qa_report fixtures"]
    for p in fx:
        d = _load(p)
        e = validate(d)
        b = os.path.basename(p)
        bad = CHECK_KEY in (d.get("bad_for") or [])
        want = d.get("expect_error_contains")
        if bad and not e:
            errs.append("bad fixture %s produced no ERROR" % b)
        if bad and want and not any(want in x for x in e):
            errs.append("bad fixture %s did not raise the expected error containing %r (errors=%s)" % (b, want, e))
        if not bad and e:
            errs.append("clean fixture %s rejected: %s" % (b, e))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:qa_report_structure (required evidence families separate; no human-reserved verdict from automated evidence)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
