#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURAL conformance of every canonical CONTROL record to the shared
control model (scripts/_control_model.py + docs/control-model.md). Evidence, not certification. Exit 0 =
clean. Writes nothing; executes nothing.

It verifies each control carries a retained control TYPE, a valid control LEVEL, a valid decision AUTHORITY, a
valid lifecycle, provenance, and NEVER asserts automated finalization of a human-reserved decision. It runs
over BOTH the real controls/ tree (so existing controls must conform) AND the synthetic
examples/control_model_fixtures/ corpus (a bad_for: [control_model] fixture must be rejected).
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _control_model import validate_control_record  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "control_model_fixtures")
CTRLDIR = os.path.join(ROOT, "controls")
CHECK_KEY = "control_model"
SCHEMA = "control_model_case"


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate(d):
    return validate_control_record(d)


def self_test():
    errs = []
    # (1) EVERY real canonical control must conform to the model (existing-controls conformance)
    real = sorted(glob.glob(os.path.join(CTRLDIR, "**", "*.yml"), recursive=True))
    if not real:
        errs.append("self-test found no real control records to conform-check")
    for p in real:
        d = _load(p)
        e = validate_control_record(d)
        if e:
            errs.append("real control %s does NOT conform: %s" % (os.path.relpath(p, ROOT), e))
    # (2) synthetic fixtures: clean conforms; bad_for -> rejected (+ optional expect_error_contains)
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        errs.append("self-test found no control_model_case fixtures")
    for p in fx:
        d = _load(p)
        e = validate_control_record(d)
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
    print("check:control_model (every canonical control conforms to the shared control model)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
