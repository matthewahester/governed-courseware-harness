#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only PUBLIC/private/LMS BOUNDARY scan over a public-facing artifact. Boundary
evidence, not release authority. Exit 0 = clean. Writes nothing.

Scans a public artifact (shell / navigation / syllabus stub / assessment outline) for leakage: a private
item-content FIELD (answer key, item text, points, due date, rubric detail, bank item, secure variant), a
private PATH (/lms/, assessment_production/, _state/, run_reports/, bank/, *_key.*, /keys), or graded-content
text in a non-prose field. A hit is a classified LEAK that BLOCKS public promotion. Prose fields (notes,
boundary, summary, prep, rule) may NAME private content to prohibit it and are not flagged as content leaks.
The ambiguous boundary call stays human-reserved. With no args it self-tests over examples/authoring_fixtures/.
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import (PRIVATE_FIELDS, CONTENT_LEAKS,  # noqa: E402
                             HIGH_CONFIDENCE_LEAKS, PROSE_FIELDS, path_leaks)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
CHECK_KEY = "public_boundary_scan"
PUBLIC_SCHEMAS = {"course_site_shell", "course_navigation", "public_syllabus_stub",
                  "assessment_plan_public_outline", "public_course_page"}


def _keys(node):
    out = []
    if isinstance(node, dict):
        for k, v in node.items():
            out.append(str(k))
            out += _keys(v)
    elif isinstance(node, list):
        for v in node:
            out += _keys(v)
    return out


def _walk(node, key=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _walk(v, str(k))
    elif isinstance(node, list):
        for v in node:
            yield from _walk(v, key)
    elif isinstance(node, str):
        yield (key, node)


def scan(d):
    leaks = []
    for fk in _keys(d):
        if fk.lower() in PRIVATE_FIELDS:
            leaks.append("private-content field on a public artifact: %s" % fk)
    for key, val in _walk(d):
        low = val.lower()
        for p in path_leaks(val):
            leaks.append("private-path LEAK in field %r: %r" % (key, p))
        # a prose field (EXACT name whitelist) may name private content to prohibit it -> scan only the
        # high-confidence, unambiguous phrases there; every other field is scanned for all graded-content terms.
        terms = HIGH_CONFIDENCE_LEAKS if key.lower() in PROSE_FIELDS else CONTENT_LEAKS
        for p in terms:
            if p in low:
                leaks.append("graded-content LEAK in field %r: %r" % (key, p))
    return sorted(set(leaks))


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") in PUBLIC_SCHEMAS]
    if not fx:
        return ["self-test found no public-artifact fixtures"]
    for p in fx:
        d = _load(p)
        found = scan(d)
        b = os.path.basename(p)
        should_reject = CHECK_KEY in (d.get("bad_for") or [])
        if should_reject and not found:
            errs.append("bad fixture %s was NOT flagged as a leak" % b)
        if not should_reject and found:
            errs.append("clean fixture %s falsely flagged: %s" % (b, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:public_boundary_scan")
    errs = scan(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
