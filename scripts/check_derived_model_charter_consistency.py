#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only RECONCILIATION check: the derived course model + production strategy must
not contradict the course charter. Evidence, not certification. Exit 0 = clean. Writes nothing.

NARRATIVE WINS: on a charter <-> derived contradiction the DERIVED artifact is recompiled to match the
charter (never an edit to the charter). It also checks coherence (weights sum, outcome->assessment alignment,
explicit boundary), keeps production blocked while the charter is provisional, and requires low/unknown
confidence to raise questions rather than a guessed label. It enforces DIRECTION, not truth: it certifies no
correctness/quality/release and confirms no charter. With no args it self-tests over examples/intake_fixtures/.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "intake_fixtures")
CONFIDENCE = {"high", "medium", "low", "unknown"}


def validate_model(d):
    errs = []
    if d.get("subordinate_to_charter") is not True:
        errs.append("derived model must declare subordinate_to_charter: true (the charter governs)")
    gcw = d.get("grading_categories_and_weights") or {}
    if gcw.get("weights_complete"):
        total = 0
        for c in (gcw.get("categories") or []):
            w = (c or {}).get("weight", 0)
            if isinstance(w, bool) or not isinstance(w, (int, float)):
                errs.append("grading category %r has a non-numeric weight: %r" % ((c or {}).get("name"), w))
            else:
                total += w
        if not errs and total != 100:
            errs.append("grading weights are complete but sum to %s, not 100" % total)
    outcomes = {(o or {}).get("id") for o in (d.get("outcomes") or [])}
    aligned = {(a or {}).get("outcome_id") for a in (d.get("outcome_assessment_alignment") or [])
               if (a or {}).get("assessment_families")}
    missing = outcomes - aligned
    if missing:
        errs.append("outcomes not mapped to >=1 assessment family: %s" % sorted(x for x in missing if x))
    be = d.get("boundary_explicit") or {}
    if not all(k in be for k in ("public", "private", "lms")):
        errs.append("boundary_explicit must state public/private/lms")
    # NARRATIVE WINS: contradiction_resolution may only be none | recompile_derived_model — NEVER edit_charter
    # (enforced unconditionally, so the forbidden value cannot hide behind an absent charter_contradiction flag).
    cr = d.get("contradiction_resolution")
    if cr not in (None, "none", "recompile_derived_model"):
        errs.append("contradiction_resolution %r invalid — narrative wins: only recompile_derived_model (or none), never edit_charter"
                    % cr)
    if d.get("charter_contradiction") and cr != "recompile_derived_model":
        errs.append("a charter<->model contradiction is present but contradiction_resolution is %r, not recompile_derived_model" % cr)
    # a blocking open decision keeps production blocked
    blocking = [o for o in (d.get("open_decisions") or [])
                if (o or {}).get("severity") == "blocker" and (o or {}).get("status") == "open"]
    if blocking and (d.get("production_gate") or {}).get("status") != "blocked":
        errs.append("a blocking open decision is present but production_gate is not blocked")
    # a derived _state record may not SELF-UNBLOCK production while the charter is not human-confirmed
    if d.get("human_confirmed_authority_status") != "human_confirmed":
        if (d.get("production_gate") or {}).get("status") != "blocked":
            errs.append("charter is not human_confirmed but production_gate is not blocked (a derived record may not self-unblock production)")
        if d.get("production_authorized"):
            errs.append("derived model asserts production_authorized while the charter is not human_confirmed (self-escalation)")
    return errs


def validate_strategy(d):
    errs = []
    conf = d.get("confidence")
    if conf not in CONFIDENCE:
        errs.append("confidence %r not in %s" % (conf, sorted(CONFIDENCE)))
    if conf in ("low", "unknown") and not (d.get("open_questions") or []):
        errs.append("low/unknown confidence must raise open_questions (a question, not a guessed label)")
    return errs


def validate_charter(d):
    errs = []
    if not d.get("narrative_wins_rule"):
        errs.append("charter must state the narrative_wins_rule")
    if d.get("human_confirmed_authority_status") not in ("provisional", "human_confirmed"):
        errs.append("human_confirmed_authority_status must be provisional | human_confirmed")
    return errs


def validate(d):
    st = (d or {}).get("schema_type")
    if st == "derived_course_model":
        return validate_model(d)
    if st == "production_strategy":
        return validate_strategy(d)
    if st == "course_charter":
        return validate_charter(d)
    return []


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    scoped = {"course_charter", "derived_course_model", "production_strategy"}
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") in scoped]
    if not fx:
        return ["self-test found no charter/model/strategy fixtures"]
    for p in fx:
        d = _load(p)
        found = validate(d)
        b, kind = os.path.basename(p), d.get("fixture_kind")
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
    print("check:derived_model_charter_consistency")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
