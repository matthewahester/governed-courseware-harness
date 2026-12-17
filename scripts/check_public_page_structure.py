#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURAL check of a public course page. Evidence, not certification.
Exit 0 = clean. Writes nothing. BLOCKING: structural completeness gates the ARTIFACT (never release); the
rendered accessibility conformance verdict and source-license confirmation stay human-reserved.

Verifies the page carries the required anatomy (READ FROM the reused governed page-anatomy profile — no
duplicate profile), a source basis + provenance (no unsafe source use on a public surface), live-text
mathematics and code (never an image/screenshot), and a nonvisual equivalent for every meaning-bearing
visual. Boundary leaks are the dedicated check:public_boundary_scan's job. Self-tests over
examples/authoring_fixtures/.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
CHECK_KEY = "public_page_structure"
PROFILE = os.path.join(ROOT, "template_profiles", "page_anatomy.public_course_page.yml")
# DEFAULT-DENY: a public page's source may sit on a public surface ONLY when its publicity is affirmatively
# public-safe. Anything else (private / never_public / lms_only / private_planning / student_owned / unknown /
# a MISSING value) is unsafe on a public surface.
SAFE_PUBLICITY = {"public", "public_with_rules", "link_only"}


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _required_anatomy(required_anatomy=None):
    # REUSE the existing governed page-anatomy profile — the single source of anatomy truth (no duplicate).
    if required_anatomy is None:
        prof = _load(PROFILE) or {}
        required_anatomy = prof.get("required_sections") or []
    if not isinstance(required_anatomy, list):
        return []
    return [s.get("name") for s in required_anatomy if isinstance(s, dict) and isinstance(s.get("name"), str)]


def _section_names(d):
    # accept either a flat list of heading strings or the profile's [{name, level}] shape
    secs = d.get("sections")
    if secs is not None and not isinstance(secs, list):
        return None  # malformed
    out = set()
    for s in (secs or []):
        if isinstance(s, dict) and s.get("name"):
            out.add(s["name"])
        elif isinstance(s, str):
            out.add(s)
    return out


def validate_page(d, required_anatomy=None):
    errs = []
    selected_required = _required_anatomy(required_anatomy)
    if required_anatomy is not None and not selected_required:
        errs.append("selected page anatomy has no valid required sections")
    names = _section_names(d)
    if names is None:
        errs.append("public page 'sections' must be a list of heading names")
        names = set()
    for name in selected_required:
        if name not in names:
            errs.append("public page is missing the required anatomy section: %r" % name)
    if not d.get("worked_or_example_case"):
        errs.append("public page must lead with a worked example (worked_or_example_case)")
    prov = d.get("provenance") or {}
    if not prov.get("source_basis"):
        errs.append("public page missing a source basis (every public component carries provenance)")
    if prov.get("public_private") not in SAFE_PUBLICITY:
        errs.append("public page source publicity %r is not affirmatively public-safe (%s) — unsafe on a public surface"
                    % (prov.get("public_private"), " | ".join(sorted(SAFE_PUBLICITY))))
    if d.get("math_rendering") not in ("mathml_live_text", "live_text"):
        errs.append("mathematics must be live-text (MathML), not an image: %r" % d.get("math_rendering"))
    if d.get("code_rendering") not in ("live_text", "mathml_live_text"):
        errs.append("code must be live-text, not a screenshot/image: %r" % d.get("code_rendering"))
    for v in (d.get("visuals") or []):
        if v.get("meaning_bearing") and not v.get("nonvisual_alternative"):
            errs.append("meaning-bearing visual %r has no nonvisual alternative" % v.get("visual_id"))
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == "public_course_page"]
    if not fx:
        return ["self-test found no public_course_page fixtures"]
    for p in fx:
        d = _load(p)
        found = validate_page(d)
        b = os.path.basename(p)
        should_reject = CHECK_KEY in (d.get("bad_for") or [])
        if should_reject and not found:
            errs.append("bad fixture %s was NOT rejected" % b)
        if not should_reject and found:
            errs.append("clean fixture %s rejected: %s" % (b, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:public_page_structure")
    errs = validate_page(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
