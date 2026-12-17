#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURAL check of a detailed visual plan (core). Evidence, not
certification. Exit 0 = clean. Writes nothing. BLOCKING: structural + accessibility-strategy completeness
gates the ARTIFACT; visual richness/quality is a reviewer judgment (never a release gate).

Verifies each planned visual carries the four pillars — a teaching PURPOSE, a provenance POSTURE
(original|synthetic; no mined third-party figures), an artifact RELATIONSHIP, and an accessibility STRATEGY —
and that a MEANING-BEARING visual has an essential_message plus at least one nonvisual equivalent. Advanced
statistics visual-argument density/role rules are out of scope (Tranche 4B2b). Self-tests over
examples/authoring_fixtures/.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
CHECK_KEY = "visual_plan_structure"
REQUIRED = ("visual_id", "visual_role", "meaning_bearing", "teaching_purpose", "provenance_posture",
            "artifact_relationship", "accessibility_strategy", "generation_engine", "caption")
NONVISUAL_KEYS = ("nonvisual_equivalent", "data_table_fallback", "adjacent_explanation", "text_equivalent_steps")


def validate_visual_plan(d):
    errs = []
    for f in REQUIRED:
        if d.get(f) in (None, "", [], {}):
            errs.append("visual plan missing required field: %s" % f)
    # provenance posture must be original|synthetic — no mined third-party figures
    if d.get("provenance_posture") not in ("original", "synthetic"):
        errs.append("provenance_posture %r must be original|synthetic (no mined third-party figures)"
                    % d.get("provenance_posture"))
    # a meaning-bearing visual requires an essential message + a nonvisual equivalent
    if d.get("meaning_bearing"):
        acc = d.get("accessibility_strategy") or {}
        if not acc.get("essential_message"):
            errs.append("a meaning-bearing visual requires accessibility_strategy.essential_message")
        if not any(acc.get(k) for k in NONVISUAL_KEYS):
            errs.append("a meaning-bearing visual requires a nonvisual equivalent (%s)" % " | ".join(NONVISUAL_KEYS))
    return errs


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == "visual_plan"]
    if not fx:
        return ["self-test found no visual_plan fixtures"]
    for p in fx:
        d = _load(p)
        found = validate_visual_plan(d)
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
    print("check:visual_plan_structure")
    errs = validate_visual_plan(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
