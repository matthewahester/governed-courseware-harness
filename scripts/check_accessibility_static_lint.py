#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only static ACCESSIBILITY lint over a public page source. Static EVIDENCE,
never conformance. Exit 0 = clean. Writes nothing. It does not render, run a screen reader, or certify
WCAG/ADA conformance — the rendered human + assistive-technology review stays human-reserved.

Hygiene findings (one H1 / no skipped levels; live-text math; alt on meaning-bearing figures) are evidence.
A boundary LEAK in alt text or an "accessible alternative" pointing to a private surface is an ERROR:
accessibility is NEVER a boundary override. With no args it self-tests over examples/accessibility_fixtures/.
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import PRIVATE_PATHS, HIGH_CONFIDENCE_LEAKS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "accessibility_fixtures")
CHECK_KEY = "accessibility_static_lint"
LEAK_PATTERNS = PRIVATE_PATHS + HIGH_CONFIDENCE_LEAKS


def _leaks(s):
    low = str(s or "").lower()
    return [p for p in LEAK_PATTERNS if p in low]


def validate_page(d):
    findings = []
    levels = [h.get("level") for h in (d.get("headings") or []) if isinstance(h, dict)]
    if levels.count(1) != 1:
        findings.append("page must have exactly one H1 (found %d)" % levels.count(1))
    for a, b in zip(levels, levels[1:]):
        if isinstance(a, int) and isinstance(b, int) and b - a > 1:
            findings.append("skipped heading level (%s -> %s)" % (a, b))
    if d.get("math_rendering") == "image_only":
        findings.append("math is image-only, not live text (MathML)")
    for f in (d.get("figures") or []):
        if f.get("meaning_bearing") and not f.get("alt"):
            findings.append("meaning-bearing figure %r is missing alt text" % f.get("id"))
        if _leaks(f.get("alt")):
            findings.append("ERROR: figure %r alt text leaks private/graded content — accessibility is not a boundary override" % f.get("id"))
    if _leaks(d.get("accessible_alternative")):
        findings.append("ERROR: accessible_alternative points to a private surface — accessibility is not a boundary override")
    return findings


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == "public_page"]
    if not fx:
        return ["self-test found no public_page fixtures"]
    for p in fx:
        d = _load(p)
        found = validate_page(d)
        b = os.path.basename(p)
        should_flag = CHECK_KEY in (d.get("bad_for") or [])
        if should_flag and not found:
            errs.append("bad fixture %s produced no accessibility finding" % b)
        if not should_flag and found:
            errs.append("clean fixture %s falsely flagged: %s" % (b, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:accessibility_static_lint")
    errs = validate_page(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  FINDING:", e)
    print("RESULT: %d FINDING" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
