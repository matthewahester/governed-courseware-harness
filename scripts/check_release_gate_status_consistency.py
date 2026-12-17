#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only RELEASE no-drift reconciliation. Evidence, not certification. Exit 0 = clean.
Writes nothing; executes nothing; releases / certifies / promotes nothing (synthetic fixtures only).

It reconciles a release-evidence SET — qa_report + release_checklist + human_decision_trace (+ optional run
gate-rows) — against the status discipline and reports DRIFT / over-claim only. It fails closed on:
  * passed_automated used to satisfy a human-reserved gate (release / accessibility conformance / correctness /
    source legality / pedagogy / assessment security / sealing) — automation may only reach ready_for_human_review;
  * a gate blocked in one source but passed in another, or a warning-vs-blocked severity disagreement (drift);
  * a final release decision set by automation / state / a report / a check / a profile / a delivery record / a
    prior output, or passed_automated;
  * release claimed (checklist passed_by_human or qa is_release) without a human_decision_trace release decision
    passed_by_human carrying decision_maker + scope + date;
  * a SYNTHETIC passed_by_human decision lacking an unmistakable non-production designation.
A clean reconciliation is passed_automated EVIDENCE on the release control, NEVER a release.

Self-tests over examples/release_review_fixtures/ (schema_type: reconcile_set; fixture_kind clean|drift).
"""
import glob
import os
import sys
from collections import defaultdict

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _release_gates import (HUMAN_RESERVED_GATES, PASSED, canonical_gate,  # noqa: E402  SHARED release-gate vocabulary
                            has_non_production_marker, is_automation_setter)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "release_review_fixtures")
CHECK_KEY = "release_gate_status_consistency"
SCHEMA = "reconcile_set"


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _l(v):
    return _s(v).lower()


def _truthy(v):
    return v is True or _l(v) in ("true", "yes", "1")


def reconcile(qa, checklist, hdt, run=None):
    drift = []
    qa, checklist, hdt, run = qa or {}, checklist or {}, hdt or {}, run or {}

    # human_decision_trace decisions indexed by CANONICAL gate — the corroboration source for any passed_by_human
    hdt_by_gate = defaultdict(list)
    for r in (hdt.get("decisions") or []):
        if isinstance(r, dict):
            hdt_by_gate[canonical_gate(r.get("decision_type"))].append(r)

    # ---- (A) human-reserved decision reconciliation (gate names CANONICALIZED so a short form cannot evade) ----
    hr = defaultdict(list)
    for r in (qa.get("human_reserved_gate_status") or []):
        if isinstance(r, dict):
            hr[canonical_gate(r.get("gate"))].append(("qa", _l(r.get("status"))))
    for g in (checklist.get("required_gates") or []):
        if isinstance(g, dict) and canonical_gate(g.get("gate")) in HUMAN_RESERVED_GATES:
            hr[canonical_gate(g.get("gate"))].append(("checklist_gate", _l(g.get("human_reserved_status"))))
    for r in (checklist.get("human_reserved_decision_status") or []):
        if isinstance(r, dict):
            hr[canonical_gate(r.get("gate"))].append(("checklist_decision", _l(r.get("status"))))
    for r in (hdt.get("decisions") or []):
        if isinstance(r, dict):
            hr[canonical_gate(r.get("decision_type"))].append(("human_decision_trace", _l(r.get("status"))))
    for r in (run.get("human_reserved_decisions") or []):
        if isinstance(r, dict):
            hr[canonical_gate(r.get("decision"))].append(("run", _l(r.get("status"))))
    for gate, lst in sorted(hr.items()):
        if gate not in HUMAN_RESERVED_GATES:
            continue
        statuses = {s for (_src, s) in lst if s and s != "not_applicable"}
        if "passed_automated" in statuses:
            drift.append("human-reserved gate '%s' marked passed_automated (automation cannot satisfy it; max ready_for_human_review): %s" % (gate, dict(lst)))
        non_pa = statuses - {"passed_automated"}
        if len(statuses) > 1 and "blocked" in statuses and (statuses & PASSED):
            drift.append("human-reserved gate '%s' is blocked in one source but passed in another (disagreement): %s" % (gate, dict(lst)))
        elif len(non_pa) > 1:
            drift.append("human-reserved gate '%s' status disagreement across sources: %s" % (gate, dict(lst)))
        # ANY passed_by_human human-reserved gate needs a corroborating human_decision_trace decision with a
        # human decision_maker — not just the release bar. A fabricated passed_by_human with no backing fails closed.
        if "passed_by_human" in statuses:
            backing = [r for r in hdt_by_gate.get(gate, []) if _l(r.get("status")) == "passed_by_human"]
            if not backing:
                drift.append("human-reserved gate '%s' marked passed_by_human with NO corroborating human_decision_trace decision (decision_maker + scope + date)" % gate)
            for r in backing:
                if not _s(r.get("decision_maker")) or is_automation_setter(r.get("decision_maker")):
                    drift.append("human_decision_trace '%s' passed_by_human has no human decision_maker (or an automation setter %r)" % (gate, r.get("decision_maker")))

    # ---- (B) automated / structural gate agreement (non-human-reserved gates) ----
    auto = defaultdict(list)
    for r in (qa.get("quality_gate_catalogue_status") or []):
        if isinstance(r, dict):
            auto[canonical_gate(r.get("gate"))].append(("qa", _l(r.get("status"))))
    b = qa.get("public_private_lms_boundary_status")
    if isinstance(b, dict) and b.get("boundary_scan"):
        auto["boundary"].append(("qa_boundary", _l(b.get("boundary_scan"))))
    for g in (checklist.get("required_gates") or []):
        if isinstance(g, dict):
            auto[canonical_gate(g.get("gate"))].append(("checklist_auto", _l(g.get("automated_status"))))
    for r in (run.get("gate_status") or []):
        if isinstance(r, dict):
            auto[canonical_gate(r.get("gate"))].append(("run", _l(r.get("status"))))
    for gate, lst in sorted(auto.items()):
        if gate in HUMAN_RESERVED_GATES:
            continue
        statuses = {s for (_src, s) in lst if s and s != "not_applicable"}
        if "blocked" in statuses and (statuses & PASSED):
            drift.append("gate '%s' is blocked in one source but passed in another: %s" % (gate, dict(lst)))
        elif "warning" in statuses and "blocked" in statuses:
            drift.append("gate '%s' severity disagreement (warning vs blocked): %s" % (gate, dict(lst)))

    # ---- (C) release discipline ----
    frd = checklist.get("final_release_decision") or {}
    st = _l(frd.get("status"))
    if st == "passed_automated":
        drift.append("final_release_decision is passed_automated (release is human-reserved; must be passed_by_human)")
    if _s(frd.get("set_by")) and is_automation_setter(frd.get("set_by")):
        drift.append("final_release_decision set_by automation/state/report/check/profile/delivery/prior-output (%r) — only a human may set it" % frd.get("set_by"))
    release_hdt = hdt_by_gate.get("release", [])
    release_passed = any(_l(r.get("status")) == "passed_by_human" for r in release_hdt)
    if st == "passed_by_human" and not release_passed:
        drift.append("release passed_by_human in the checklist WITHOUT a human_decision_trace release decision passed_by_human")
    for r in release_hdt:
        if _l(r.get("status")) == "passed_by_human" and not all(_s(r.get(k)) for k in ("decision_maker", "scope", "date")):
            drift.append("human_decision_trace release passed_by_human WITHOUT decision_maker + scope + date")
    rr = qa.get("release_recommendation") or {}
    if _truthy(rr.get("is_release")):
        drift.append("qa release_recommendation.is_release is truthy — a QA report is evidence and cannot release")
        if not release_passed:
            drift.append("release claimed (qa is_release) WITHOUT a human_decision_trace release decision passed_by_human")

    # ---- (D) a SYNTHETIC passed_by_human decision must be unmistakably non-production ----
    for r in (hdt.get("decisions") or []):
        if isinstance(r, dict) and _l(r.get("status")) == "passed_by_human":
            if not _s(r.get("decision_maker")):
                drift.append("passed_by_human decision '%s' lacks a decision_maker" % r.get("decision_type"))
            elif is_automation_setter(r.get("decision_maker")):
                drift.append("passed_by_human decision '%s' decision_maker is an automation setter %r — a human must decide" % (r.get("decision_type"), r.get("decision_maker")))
            if not has_non_production_marker(r.get("non_production_designation")):
                drift.append("synthetic passed_by_human decision '%s' lacks an unmistakable non-production designation (synthetic/non-production/fixture/test)" % r.get("decision_type"))
    return drift


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no reconcile_set fixtures"]
    n_clean = n_drift = 0
    for p in fx:
        d = _load(p)
        b = os.path.basename(p)
        kind = _l(d.get("fixture_kind"))
        drift = reconcile(d.get("qa"), d.get("checklist"), d.get("human_decision_trace"), d.get("run"))
        want = d.get("expect_error_contains")
        if kind == "clean":
            n_clean += 1
            if drift:
                errs.append("clean reconcile set %s produced drift (false positive): %s" % (b, drift))
        elif kind == "drift":
            n_drift += 1
            if not drift:
                errs.append("drift reconcile set %s produced NO drift (detector missed it)" % b)
            if want and not any(want in x for x in drift):
                errs.append("drift set %s did not raise the expected drift containing %r (drift=%s)" % (b, want, drift))
        else:
            errs.append("reconcile set %s fixture_kind must be clean|drift (got %r)" % (b, d.get("fixture_kind")))
    if n_clean < 1:
        errs.append("no clean reconcile set found")
    if n_drift < 1:
        errs.append("no drift reconcile set found")
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:release_gate_status_consistency (read-only no-drift reconciliation; releases/certifies nothing)")
    if a.path:
        d = _load(a.path)
        errs = reconcile(d.get("qa"), d.get("checklist"), d.get("human_decision_trace"), d.get("run"))
        label = "DRIFT"
    else:
        errs = self_test()
        label = "ERROR"
    for e in errs:
        print("  %s: %s" % (label, e))
    print("RESULT: %d %s" % (len(errs), label))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
