#!/usr/bin/env python3
"""Read-only structural check of the check-result trace + the human-decision trace. Evidence, not
certification. Exit 0 = clean. Writes nothing."""
import sys
import yaml

GATE = {"not_applicable", "not_started", "evidence_missing", "warning", "blocked",
        "ready_for_human_review", "passed_by_human", "passed_automated", "deferred_with_reason"}
HUMAN_ALLOWED = {"ready_for_human_review", "passed_by_human", "blocked", "deferred_with_reason"}


def validate_check_result(path):
    errs = []
    d = yaml.safe_load(open(path, encoding="utf-8"))
    entries = d.get("trace") if isinstance(d, dict) else d
    if not entries:
        errs.append("check-result trace has no entries")
    for e in (entries or []):
        if not e.get("check_id"):
            errs.append("check-result entry missing check_id")
        if "input_artifacts" not in e:
            errs.append("check-result entry %s missing input_artifacts" % e.get("check_id"))
        if e.get("gate_status") not in GATE:
            errs.append("check-result entry %s invalid gate_status %r" % (e.get("check_id"), e.get("gate_status")))
    return errs


def validate_human_decision(path):
    errs = []
    d = yaml.safe_load(open(path, encoding="utf-8"))
    entries = d.get("decisions") if isinstance(d, dict) else d
    if not entries:
        errs.append("human-decision trace has no entries")
    for e in (entries or []):
        did = e.get("decision_id")
        if not did:
            errs.append("human-decision entry missing decision_id")
        if not e.get("decision_type"):
            errs.append("human-decision entry %s missing decision_type" % did)
        if not e.get("prepared_evidence"):
            errs.append("human-decision entry %s missing prepared_evidence" % did)
        st = e.get("status")
        if st not in HUMAN_ALLOWED:
            errs.append("human-decision entry %s invalid status %r "
                        "(a human-reserved decision may not be passed_automated)" % (did, st))
        if st == "passed_by_human" and not e.get("decision_maker"):
            errs.append("human-decision entry %s is passed_by_human without a decision_maker" % did)
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-result-trace")
    ap.add_argument("--human-decision-trace")
    a = ap.parse_args(argv)
    errs = []
    if a.check_result_trace:
        errs += ["check_result: " + e for e in validate_check_result(a.check_result_trace)]
    if a.human_decision_trace:
        errs += ["human_decision: " + e for e in validate_human_decision(a.human_decision_trace)]
    print("check:trace_evidence_structure")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
