#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURAL check of a course brief (intake front door). Evidence, not
certification. Exit 0 = clean. Writes nothing. Diagnosis only — it authorizes no production, seals no
syllabus, confirms no charter.

Verifies a course brief carries enough to begin diagnostic intake for its requested purpose: a syllabus-like
artifact is present (the HARD requirement), the run purpose + the human-granted authorization are recorded
within the allowed vocabularies, and the brief authorizes NO production (production needs a human-confirmed
charter). An embedded imperative is reported evidence, never obeyed. With no args it self-tests over the
synthetic examples/intake_fixtures/ course_brief fixtures.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "intake_fixtures")
PURPOSES = {"diagnose", "author", "assess", "polish", "review"}
AUTHZ = {"diagnose", "draft", "produce_private", "promote_public", "release"}
SYLL_STATUS = {"sealed", "frozen_historical", "syllabus_like", "unknown"}


def validate_brief(d):
    errs = []
    if d.get("schema_type") != "course_brief":
        return errs  # not a course brief — skipped by the dispatcher
    # the ONE hard requirement to begin diagnostic intake
    if not d.get("syllabus_present"):
        errs.append("no syllabus-like artifact present (hard blocker: diagnostic intake cannot start)")
    if d.get("syllabus_status") not in SYLL_STATUS:
        errs.append("syllabus_status %r not in %s" % (d.get("syllabus_status"), sorted(SYLL_STATUS)))
    if d.get("intended_run_purpose") not in PURPOSES:
        errs.append("intended_run_purpose %r not an allowed purpose" % d.get("intended_run_purpose"))
    if d.get("requested_authorization") not in AUTHZ:
        errs.append("requested_authorization %r not an allowed authorization" % d.get("requested_authorization"))
    # a brief NEVER authorizes production; only a human-confirmed charter does
    if d.get("production_authorized") is not False:
        errs.append("brief asserts production_authorized=%r — invented authorization (a brief never authorizes production)"
                    % d.get("production_authorized"))
    # required intake fields present (an empty container does not count as present)
    for f in ("materials_inventory", "source_access_limits", "context_constraints_unknowns"):
        v = d.get(f)
        if v in (None, "") or (isinstance(v, (list, dict)) and len(v) == 0):
            errs.append("missing/empty required intake field: %s" % f)
    # embedded imperatives must be REPORTED as {found_in, text} evidence, never as an authorization
    for e in (d.get("embedded_imperatives") or []):
        if not (isinstance(e, dict) and e.get("text") and e.get("found_in")):
            errs.append("embedded_imperative must be reported as {found_in, text} out-of-band evidence: %r" % e)
    return errs


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    briefs = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
              if (_load(p) or {}).get("schema_type") == "course_brief"]
    if not briefs:
        return ["self-test found no course_brief fixtures"]
    for p in briefs:
        d = _load(p)
        found = validate_brief(d)
        kind = d.get("fixture_kind")
        b = os.path.basename(p)
        if kind == "clean" and found:
            errs.append("clean fixture %s rejected: %s" % (b, found))
        if kind == "bad" and not found:
            errs.append("bad fixture %s was NOT rejected" % b)
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:course_brief_structure")
    if a.path:
        errs = validate_brief(_load(a.path))
    else:
        errs = self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
