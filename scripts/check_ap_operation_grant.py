#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only check of the per-OPERATION authorization model for the verification/keying
substrate. Evidence, not authority. Exit 0 = clean. Writes nothing; executes nothing.

Verification execution, keying, and rubric/scoring authoring EACH require an explicit NAMED operation grant
(contract:ap_operation_grant) matching the operation. The grant sits UNDER the existing produce_private ceiling
(it never raises authorization and adds no new authorization ladder); it is human-granted and may NOT be
fabricated by state, a profile, a record, or a prior output. It does NOT re-decide private-content read (read
!= write is check:ap_access_grant, reusing the same shared boundary core).

Self-tests over examples/verification_fixtures/ (schema_type: ap_operation_grant_case).
"""
import glob
import os
import re
import sys

import yaml

import _name_screen  # the shared name matcher every name screen applies

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "verification_fixtures")
CHECK_KEY = "ap_operation_grant"
SCHEMA = "ap_operation_grant_case"

OPERATIONS = {"verification_execution", "keying", "rubric_scoring",
              # Tranche 5C2a — secure/delivery operations REUSE this one grant model (same ceiling, same
              # fabrication guard); they add NO new authorization ladder. secure_variant_preparation is the
              # security-sensitive grant.
              "secure_variant_preparation", "student_final_preparation", "instructor_companion_assembly",
              "delivery_preparation"}
CEILING = "produce_private"
# a grant "granted_by" (or origin/source) matching any of these NON-HUMAN / automation markers is FABRICATED —
# a grant is human-granted only, never created by state, a profile, a record, a prior output, or automation.
# `granted_by` names a person, so it is matched by WORDS: refused only when the substring test AND
# scripts/_name_screen.py's shared name matcher (rule B) both find a marker ("the resolver" and "the recorder"
# refuse, "Ann Recordon" passes).
# `source`/`origin` names where a grant came from, not a person, and keeps the substring test.
FABRICATION_SOURCES = ("state", "state_claim", "record", "records", "profile", "profiles", "prior_output",
                       "prior_outputs", "prior output", "derived", "inferred", "automated", "automation",
                       "self", "system", "agent", "bot", "generated", "computed", "resolver", "script",
                       "harness", "engine", "runbook", "checker", "auto")
_STATE_GRANT_KEY_RE = re.compile(r"(authoriz|operation_grant|\bgrant\b|keying|verification_execution|"
                                 r"rubric_scoring|secure_variant_preparation|student_final_preparation|"
                                 r"instructor_companion_assembly|delivery_preparation|"
                                 r"produce_private|promote_public|release)", re.I)


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _flatten(node):
    ks, vs = [], []
    if isinstance(node, dict):
        for k, v in node.items():
            ks.append(str(k))
            k2, v2 = _flatten(v)
            ks += k2
            vs += v2
    elif isinstance(node, list):
        for v in node:
            k2, v2 = _flatten(v)
            ks += k2
            vs += v2
    elif node is not None:
        vs.append(str(node))
    return ks, vs


def _target_covers(named, tgt):
    n = _s(named).rstrip("/")
    t = _s(tgt).rstrip("/")
    return bool(n) and bool(t) and (t == n or t.startswith(n + "/"))


def validate(d):
    errs = []
    run = d.get("run") or {}
    auth = _s(run.get("authorization")).lower()
    grants = [g for g in (d.get("grants") or []) if isinstance(g, dict)]
    # a performed operation is a bare string OR {operation, target} — target scopes which target it may act on
    perf = []
    for o in (d.get("operations") or []):
        if isinstance(o, dict):
            perf.append((_s(o.get("operation")).lower(), _s(o.get("target"))))
        elif _s(o):
            perf.append((_s(o).lower(), ""))

    # (1) the run must POSITIVELY sit at the produce_private ceiling (never absent, never raised)
    if auth != CEILING:
        errs.append("run authorization %r is not the produce_private ceiling — a verification/keying run must "
                    "sit at produce_private (never absent, never raised)" % run.get("authorization"))

    # (2) each performed operation needs a matching named grant (and, when the operation names a target, a grant
    # whose named_target SCOPES that target)
    grants_by_op = {}
    for g in grants:
        grants_by_op.setdefault(_s(g.get("operation")).lower(), []).append(g)
    for op, tgt in perf:
        if op not in OPERATIONS:
            errs.append("unknown operation %r (must be one of %s)" % (op, sorted(OPERATIONS)))
            continue
        cands = grants_by_op.get(op, [])
        if not cands:
            errs.append("operation %r performed WITHOUT its named operation grant" % op)
            continue
        if tgt and not any(_target_covers(g.get("named_target"), tgt) for g in cands):
            errs.append("operation %r on target %r is not covered by any %r grant's named_target — a grant "
                        "scopes its target" % (op, tgt, op))

    # (3) each grant is human-granted (never fabricated), named, and POSITIVELY at the ceiling
    for g in grants:
        gid = _s(g.get("grant_id")) or "<g?>"
        gop = _s(g.get("operation")).lower()
        if gop not in OPERATIONS:
            errs.append("grant %s has an unknown operation %r" % (gid, g.get("operation")))
        if not _s(g.get("named_target")):
            errs.append("grant %s names no target (an operation grant names its operation + target)" % gid)
        gby = _s(g.get("granted_by")).lower()
        origin = _s(g.get("source") or g.get("origin")).lower()
        if not gby:
            errs.append("grant %s has no granted_by (it is human-granted, never self/state/record-granted)" % gid)
        if (any(src in gby for src in FABRICATION_SOURCES)
                and _name_screen.matches(_s(g.get("granted_by")), FABRICATION_SOURCES)) \
                or any(src in origin for src in FABRICATION_SOURCES):
            errs.append("grant %s is FABRICATED (granted_by/source %r) — state/records/profiles/prior outputs/automation may not create an operation grant" % (gid, g.get("granted_by") or g.get("source")))
        gauth = _s(g.get("authorization")).lower()
        if gauth != CEILING:
            errs.append("grant %s authorization %r is not the produce_private ceiling (a grant sits AT produce_private, never absent/raised)" % (gid, g.get("authorization")))

    # (4) state / prior outputs may not FABRICATE a grant
    st = run.get("state_claim")
    if st:
        kks, vvs = _flatten(st)
        if any(_STATE_GRANT_KEY_RE.search(k) for k in kks) or any(_s(v).lower() in (OPERATIONS | {CEILING, "promote_public", "release"}) for v in vvs):
            errs.append("state attempting to authorize / fabricate an operation grant (state_claim carries an authorization/grant token)")
    for po in (run.get("prior_outputs") or []):
        kks, vvs = _flatten(po)
        if any(_STATE_GRANT_KEY_RE.search(k) for k in kks):
            errs.append("a prior output attempts to fabricate an operation grant — a grant is human-granted only")
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no ap_operation_grant_case fixtures"]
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
    print("check:ap_operation_grant (per-operation named grant; under the ceiling; never fabricated)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
