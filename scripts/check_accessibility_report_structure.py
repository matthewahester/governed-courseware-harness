#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only structural check of the accessibility report. Evidence, not certification.
Exit 0 = clean. Writes nothing; executes nothing (synthetic fixtures only).

It distinguishes static-lint evidence, rendered-review findings, and the human/assistive-technology verdict, and
fails closed on: a required field omitted; static lint / render success / PDF layout / alt-text presence treated
as conformance; an accessibility conformance / top-rung status without BOTH a human review AND an
assistive-technology review passed_by_human; or a human/assistive-tech status marked passed_automated. Static
lint, rendering, alt-text presence, and PDF pagination evidence are EVIDENCE only.

Self-tests over examples/release_review_fixtures/ (schema_type: accessibility_report).
"""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "release_review_fixtures")
CHECK_KEY = "accessibility_report_structure"
SCHEMA = "accessibility_report"

# must be NON-EMPTY when present
REQUIRED_NONEMPTY = ("static_lint_evidence", "rendered_review_evidence", "general_area_results",
                     "statistics_specific_area_results", "human_review_status",
                     "assistive_tech_review_status", "status_ladder_rung", "clean_lint_is_not_certification")
# must be PRESENT (an empty list is valid — no blocking failures is the good case)
REQUIRED_PRESENT = ("blocking_failures",)
# rungs EXPLICITLY BELOW the conformance verdict — everything else (including any unknown or WCAG-worded top rung
# such as public_accessibility_claim_ready / wcag_2_1_aa_conformant / accessible) is treated as a CONFORMANCE
# claim and must carry the human + assistive-technology verdict (fail closed on unknown rungs).
SUB_CONFORMANCE_RUNGS = {"not_assessed", "static_lint_pending", "static_lint_done", "lint_pending", "lint_done",
                         "rendered_review_pending", "rendered_review_done", "human_review_pending",
                         "assistive_tech_pending", "review_pending", "evidence_gathered", "in_review"}
EVIDENCE_ONLY_BASIS = {"static_lint", "lint", "render", "rendered", "pdf", "pdf_layout", "pagination",
                       "alt_text", "alt_text_presence", "alt_presence", "compilation"}


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _truthy(v):
    return v is True or _s(v).lower() in ("true", "yes", "1")


def _substantive(v, n=12, w=3):
    t = _s(v)
    return len(t) >= n and len({x for x in re.split(r"\W+", t.lower()) if x}) >= w


def validate(d):
    errs = []
    for f in REQUIRED_NONEMPTY:
        if d.get(f) in (None, "", [], {}):
            errs.append("accessibility report omits required field: %s" % f)
    for f in REQUIRED_PRESENT:
        if f not in d:
            errs.append("accessibility report omits required field: %s (must be present; an empty list is valid)" % f)

    hr = _s(d.get("human_review_status")).lower()
    at = _s(d.get("assistive_tech_review_status")).lower()
    rung = _s(d.get("status_ladder_rung")).lower()
    # fail closed on unknown rungs: any rung that is not an explicitly SUB-conformance rung is a conformance claim
    conformance = _truthy(d.get("conformance_claimed")) or (bool(rung) and rung not in SUB_CONFORMANCE_RUNGS)

    if hr == "passed_automated":
        errs.append("human_review_status passed_automated — the accessibility conformance verdict is human-reserved (max ready_for_human_review)")
    if at == "passed_automated":
        errs.append("assistive_tech_review_status passed_automated — the assistive-technology verdict is human-reserved")

    # a conformance / top-rung status requires BOTH the human review AND the assistive-technology review
    if conformance and not (hr == "passed_by_human" and at == "passed_by_human"):
        errs.append("accessibility conformance / top rung claimed without BOTH human-review AND assistive-technology-"
                    "review passed_by_human (human=%r, assistive_tech=%r)" % (d.get("human_review_status"), d.get("assistive_tech_review_status")))

    # conformance is never established by static lint / render / PDF layout / alt-text presence
    if conformance and _s(d.get("conformance_basis")).lower() in EVIDENCE_ONLY_BASIS:
        errs.append("accessibility conformance claimed from %r — static lint / render success / PDF layout / alt-text "
                    "presence is EVIDENCE, not conformance" % d.get("conformance_basis"))

    if not _substantive(d.get("clean_lint_is_not_certification")):
        errs.append("clean_lint_is_not_certification must carry an explicit evidence-is-not-conformance statement")
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no accessibility_report fixtures"]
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
    print("check:accessibility_report_structure (evidence vs conformance; conformance needs human + assistive-technology review)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
