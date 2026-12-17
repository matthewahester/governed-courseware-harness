#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only structural check of the release checklist. Evidence, not certification.
Exit 0 = clean. Writes nothing; executes nothing (synthetic fixtures only).

It verifies the checklist organizes the SINGLE release bar with automated / reviewer / human-reserved status kept
DISTINCT per gate, and fails closed on: a required field omitted; a human-reserved gate row marked
passed_automated; a final release decision set by automation / state / a report / a check / a profile / a
delivery record / a prior output, or passed_by_human without a human_decision_trace ref (decision_maker + scope
+ date live there); a hidden unresolved blocker/hold/warning/deferred item; or a missing no-self-release
statement. It reuses the existing gate-status vocabulary and adds no release-readiness ladder.

Self-tests over examples/release_review_fixtures/ (schema_type: release_checklist).
"""
import glob
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _release_gates import is_automation_setter, is_human_reserved  # noqa: E402  the SHARED release-gate vocabulary

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "release_review_fixtures")
CHECK_KEY = "release_checklist_structure"
SCHEMA = "release_checklist"

REQUIRED = ("required_gates", "release_tier", "human_reserved_decision_status", "final_release_decision",
            "unresolved_items", "no_self_release_statement")
TIERS = {"minimum_viable_release", "department_ready"}
GATE_STATUS_KEYS = ("automated_status", "reviewer_status", "human_reserved_status")
# a gate carrying any of these statuses is UNRESOLVED and must be surfaced in unresolved_items (none hidden)
UNRESOLVED_STATUSES = {"blocked", "warning", "deferred", "deferred_with_reason", "hold", "on_hold", "held"}


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _substantive(v, n=12, w=3):
    t = _s(v)
    return len(t) >= n and len({x for x in re.split(r"\W+", t.lower()) if x}) >= w


def _flatten_vals(node):
    out = []
    if isinstance(node, dict):
        for v in node.values():
            out += _flatten_vals(v)
    elif isinstance(node, list):
        for v in node:
            out += _flatten_vals(v)
    elif node is not None:
        out.append(str(node))
    return out


def validate(d):
    errs = []
    for f in REQUIRED:
        if d.get(f) in (None, "", [], {}):
            errs.append("release checklist omits required field: %s" % f)
    if _s(d.get("release_tier")).lower() not in TIERS:
        errs.append("release_tier must be minimum_viable_release | department_ready (got %r)" % d.get("release_tier"))

    # per-gate: automated / reviewer / human-reserved kept distinct; a human-reserved gate is never
    # passed_automated (gate names CANONICALIZED so a short form cannot evade)
    unresolved_gates = {}
    for g in (d.get("required_gates") or []):
        if not isinstance(g, dict):
            continue
        gate = _s(g.get("gate")).lower()
        if "evidence_source" not in g:
            errs.append("required_gate %r omits evidence_source" % g.get("gate"))
        for st_key in GATE_STATUS_KEYS:
            if st_key not in g:
                errs.append("required_gate %r omits %s (automated / reviewer / human-reserved kept distinct)" % (g.get("gate"), st_key))
            if _s(g.get(st_key)).lower() in UNRESOLVED_STATUSES:
                unresolved_gates[gate] = _s(g.get(st_key)).lower()
        if is_human_reserved(gate) and _s(g.get("automated_status")).lower() == "passed_automated":
            errs.append("human-reserved gate %r automated_status passed_automated (max ready_for_human_review)" % g.get("gate"))

    # final release decision: rides a human_decision_trace; automation may never set it
    frd = d.get("final_release_decision") or {}
    st = _s(frd.get("status")).lower()
    if st == "passed_automated":
        errs.append("final_release_decision passed_automated — release is human-reserved (passed_by_human only)")
    if _s(frd.get("set_by")) and is_automation_setter(frd.get("set_by")):
        errs.append("final_release_decision set_by %r — only a human may set the final release decision (never automation/state/report/check/profile/delivery/prior-output)" % frd.get("set_by"))
    if st == "passed_by_human" and not _s(frd.get("human_decision_trace_ref")):
        errs.append("final_release_decision passed_by_human without a human_decision_trace ref (decision_maker + scope + date live in the human_decision_trace)")

    # no hidden unresolved blocker/hold/warning/deferred — every unresolved gate must be surfaced in unresolved_items
    surfaced = " ".join(v.lower() for v in _flatten_vals(d.get("unresolved_items")))
    for gate, status in sorted(unresolved_gates.items()):
        if gate and gate not in surfaced:
            errs.append("release checklist HIDES an unresolved blocker/hold/warning/deferred item — gate %r is %s but not surfaced in unresolved_items" % (gate, status))

    if not _substantive(d.get("no_self_release_statement")):
        errs.append("no_self_release_statement must explicitly prohibit self-release (the checklist/run cannot release/deploy/seal/publish)")
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no release_checklist fixtures"]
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
    print("check:release_checklist_structure (distinct per-gate status; no automation-set release; no hidden blocker)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
