#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURAL check of the public assessment outline. Evidence, not
certification. Exit 0 = clean. Writes nothing.

Verifies the public outline is AUTHORING-owned (never Assessment Production), covers every outcome with a
category/cadence, states the public prep path + the LMS-authoritative boundary note, and carries NO private
item content (no answer key, item text, points, due date, rubric detail, bank item, or secure variant). It
satisfies the assessments-before-lessons sequencing gate but authorizes no Assessment Production. With no args
it self-tests over examples/authoring_fixtures/.
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import PRIVATE_FIELDS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
CHECK_KEY = "public_assessment_outline_structure"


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


def validate_outline(d):
    errs = []
    if d.get("owner") != "authoring":
        errs.append("public outline owner must be 'authoring' (found %r) — the outline is Authoring-owned, never AP"
                    % d.get("owner"))
    if not (d.get("outcome_category_cadence_alignment") or []):
        errs.append("public outline is missing the outcome->category cadence alignment")
    if not d.get("public_prep_path"):
        errs.append("public outline is missing a public_prep_path")
    if not d.get("public_private_boundary_note"):
        errs.append("public outline is missing the LMS-authoritative boundary note")
    priv = sorted({k for k in _keys(d) if k.lower() in PRIVATE_FIELDS})
    if priv:
        errs.append("public outline carries private item-content field(s): %s" % priv)
    return errs


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == "assessment_plan_public_outline"]
    if not fx:
        return ["self-test found no assessment-outline fixtures"]
    for p in fx:
        d = _load(p)
        found = validate_outline(d)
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
    print("check:public_assessment_outline_structure")
    errs = validate_outline(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
