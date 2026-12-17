#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only AP course-level assessment ECOLOGY / deep-practice reconciliation. Blocking.
Exit 0 = clean. Reconciles DECLARED FACTS only (a synthetic key-free package view): the course-level artifact
mix, produced deep-practice floor, homework-equivalent count, longest consecutive-light run, and exam-support
mapping, against the declared floors. It opens no PDF, runs no code, does no NLP, reads no real private content.

Severity (mode = assessment_ecology.mode): legacy (no block) -> SKIP; full_course -> floor/consecutive/exam
shortfalls ERROR; unit -> the same WARN; intentionally_light -> floor/consecutive/exam SKIPPED. Integrity gaps
(a spec-only/held artifact counted as produced deep practice; a generic waiver rationale; an unknown mode) are
ERROR in EVERY mode. A substantive ecology_waiver suppresses its named shortfall; the exam-support findings are
non-waivable. Evidence, not authority — it certifies no validity/difficulty/pedagogy/correctness/release.
"""
import os
import sys

import _ap_doctrine as ap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_doctrine_fixtures")
CHECK_KEY = "ap_assessment_ecology"
SCHEMA = "ap_ecology"


def evaluate(d):
    findings = []
    eco = d.get("assessment_ecology")
    if not eco:
        return findings  # legacy / back-compat: no ecology block -> SKIP (not a pass; simply not reconciled)
    mode = str(eco.get("mode") or "").strip().lower()
    if mode not in ap.ECOLOGY_MODES:
        return [("error", "assessment_ecology.mode %r not one of %s" % (mode, list(ap.ECOLOGY_MODES)))]
    shortfall = "error" if mode == "full_course" else "warn"
    members = [m for m in (eco.get("per_artifact") or []) if isinstance(m, dict)]

    # waivers (substantive-rationale gated); a generic rationale is an ERROR any mode and never waives
    waived = set()
    for w in (eco.get("ecology_waivers") or []):
        if not isinstance(w, dict):
            continue
        if not ap.substantive_rationale(w.get("rationale")):
            findings.append(("error", "ecology waiver for %r has a generic/empty rationale (a generic rationale never waives)" % w.get("target")))
        else:
            waived.add(str(w.get("target") or "").strip().lower())

    # integrity: honesty of a counts_as_deep_practice claim (ERROR any mode, never waivable)
    for m in members:
        ref = m.get("card_ref") or "<no ref>"
        claim = m.get("counts_as_deep_practice")
        recompute = ap.counts_as_deep_practice(m)
        if claim is True and not recompute:
            findings.append(("error", "member %r is counted as produced deep practice but a spec-only/held or non-deep artifact must not be (dishonest count)" % ref))
        if claim is False and recompute:
            findings.append(("error", "member %r recorded not-deep but recompute says produced deep practice (stale/dishonest record)" % ref))

    if mode == "intentionally_light":
        return findings  # floor / consecutive / exam-support checks do not apply; integrity already run

    if mode == "full_course" and not eco.get("course_length_weeks"):
        findings.append(("error", "full_course ecology plan is missing course_length_weeks"))

    produced_deep = sum(1 for m in members if ap.counts_as_deep_practice(m))
    homework_equiv = sum(1 for m in members
                         if ap.is_produced(m) and str(m.get("assessment_role") or "").strip().lower() in ap.HOMEWORK_ROLES)
    deep_floor = int(eco.get("deep_practice_floor") or 0)
    hw_floor = int(eco.get("homework_equivalent_count") or 0)
    if produced_deep < deep_floor and not ({"deep_practice", "deep_practice_floor"} & waived):
        findings.append((shortfall, "produced deep-practice %d below floor %d" % (produced_deep, deep_floor)))
    if homework_equiv < hw_floor and not ({"homework_equivalent", "homework_equivalent_count"} & waived):
        findings.append((shortfall, "homework-equivalent %d below floor %d" % (homework_equiv, hw_floor)))

    # consecutive light/spec-only/held weeks (a week is "heavy" if it carries a produced deep or homework artifact)
    clw_max = int(eco.get("consecutive_light_weeks_max") or 0)
    if clw_max and not ({"consecutive_light_weeks", "consecutive_light_weeks_max"} & waived):
        weeks = {}
        for m in members:
            wk = m.get("week")
            if wk is None:
                continue
            heavy = ap.counts_as_deep_practice(m) or (ap.is_produced(m) and str(m.get("assessment_role") or "").strip().lower() in ap.HOMEWORK_ROLES)
            weeks[wk] = weeks.get(wk, False) or heavy
        run = best = 0
        for wk in sorted(weeks):
            run = run + 1 if not weeks[wk] else 0
            best = max(best, run)
        if best > clw_max:
            findings.append((shortfall, "consecutive light/spec-only weeks %d exceeds max %d" % (best, clw_max)))

    # exam-support mapping (non-waivable): every produced major exam maps back to prior PRODUCED practice
    produced_families = {str(m.get("assessment_role") or "").strip().lower() for m in members if ap.is_produced(m)}
    produced_refs = {str(m.get("card_ref") or "").strip() for m in members if ap.is_produced(m)}
    for ex in (eco.get("exam_support") or []):
        if not isinstance(ex, dict):
            continue
        exref = ex.get("exam_ref") or "<exam>"
        support = [str(x).strip() for x in (ex.get("supported_by_practice") or []) if str(x).strip()]
        if not support:
            findings.append((shortfall, "produced major exam %r declares no supported_by_practice" % exref))
        elif not any(s in produced_refs or s.lower() in produced_families for s in support):
            findings.append((shortfall, "exam %r supported_by_practice %s resolves to NO produced practice family or artifact" % (exref, support)))
    return findings


def main(argv):
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--path")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--strict", action="store_true")
    a = p.parse_args(argv)
    print("check:ap_assessment_ecology (course-level mix + deep-practice floor + exam-support; blocking full_course)")
    if a.path:
        findings = evaluate(ap.load_yaml(a.path))
        errors = [m for s, m in findings if s == "error"]
        for s, m in findings:
            print("  %s: %s" % ("ERROR" if s == "error" else "WARNING", m))
        print("RESULT: %d ERROR, %d WARNING" % (len(errors), len(findings) - len(errors)))
        return 1 if errors else 0
    errs = ap.run_self_test(FIXDIR, SCHEMA, CHECK_KEY, evaluate)
    for e in errs:
        print("  ERROR (detector):", e)
    print("RESULT: %d detector ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
