#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only WARN-ONLY reconciliation of the visual chain: week plan <-> visual plan
<-> public page. Advisory evidence, NOT a gate. Over a real artifact (--path) it EXITS 0 even on drift — a
visual reconciliation / quality concern is advisory by doctrine and NEVER a release gate.

It surfaces (as WARNINGS): a page visual id not present in the visual plan (drift); a planned visual absent
from the page; and a page visual whose only evidence is non-executed source code (source_without_output) —
shown-but-not-run code is a lab/teaching activity, not rendered visual evidence, and never satisfies a
required/recommended visual decision. It renders nothing and certifies nothing. With no args it self-tests
that the DETECTOR works (clean -> 0 findings; a drift/source-only fixture -> >=1 finding) over
examples/authoring_fixtures/.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
CHECK_KEY = "week_visual_links"


def reconcile(d):
    findings = []
    plan_ids = set(d.get("visual_plan_ids") or [])
    page_ids = set(d.get("page_visual_ids") or [])
    for pid in sorted(page_ids - plan_ids):
        findings.append("page visual %r has no matching visual plan (drift)" % pid)
    for vid in sorted(plan_ids - page_ids):
        findings.append("planned visual %r does not appear on the page (drift)" % vid)
    for sid in sorted(d.get("page_source_only") or []):
        findings.append("visual %r has source code but no rendered output (source_without_output; not rendered evidence)" % sid)
    return findings


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == "week_slice_reconciliation"]
    if not fx:
        return ["self-test found no week_slice_reconciliation fixtures"]
    for p in fx:
        d = _load(p)
        found = reconcile(d)
        b = os.path.basename(p)
        should_warn = CHECK_KEY in (d.get("bad_for") or [])
        if should_warn and not found:
            errs.append("drift fixture %s produced no advisory finding" % b)
        if not should_warn and found:
            errs.append("clean fixture %s falsely flagged: %s" % (b, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:week_visual_links (advisory reconciliation; warn-only, never gates)")
    if a.path:
        for f in reconcile(_load(a.path)):
            print("  WARNING:", f)
        print("RESULT: advisory only (exit 0 regardless of drift)")
        return 0                       # WARN-ONLY: exits 0 even on drift
    errs = self_test()
    for e in errs:
        print("  ERROR (detector):", e)
    print("RESULT: %d detector ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
