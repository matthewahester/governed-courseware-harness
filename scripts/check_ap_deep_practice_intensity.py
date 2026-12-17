#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only per-artifact deep-practice INTENSITY reconciliation. Blocking. Exit 0 = clean.
For each member the ecology layer counts as deep practice, reconcile a per-artifact deep_practice_intensity record
against a small course-agnostic by-role floor + the machine-recomputed authored question / code-task counts, so a
CLAIMED intensity has observable backing. DECLARED FACTS only — no PDF, no code, no NLP, no real private content.

Severity (mode = deep_practice_intensity.mode): full_course -> missing-record + by-role floor shortfalls ERROR;
unit -> the same WARN; intentionally_light -> floors/missing-record SKIPPED (a present record's honesty still
reconciled; the block needs a rationale >= 15 chars). Legacy (no block, no record) -> SKIP, EXCEPT when the
package's ecology mode is full_course: default WARN / --strict ERROR ("count ecology is not a depth pass"). A
present-but-mode-less block is an ERROR in every mode. Integrity gaps are ERROR in EVERY mode, never waived. The
intensity_review flag is EVIDENCE, never a pass condition. Changes no ecology count or floor.
"""
import os
import sys

import _ap_doctrine as ap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_doctrine_fixtures")
CHECK_KEY = "ap_deep_practice_intensity"
SCHEMA = "ap_intensity"

PRODUCTION_MODES = ("interpretation_only", "authors_code", "builds_file", "multi_step_computation",
                    "multi_step_derivation", "multi_paragraph_argument", "model_or_evidence_construction",
                    "synthesis_project")
ROLE_SIGNALS = ("code_or_analysis_task", "generated_artifact", "multi_step_reasoning", "multi_step_computation",
                "multi_step_derivation", "evidence_based_argument", "diagnostic_or_check", "transfer_or_synthesis",
                "claim_limits_or_reflection")
# COARSE, course-agnostic by-role floors (not a difficulty grader), keyed by the ecology assessment_role.
ROLE_FLOORS = {
    "lab": {"forbid": {"interpretation_only"}, "min_tasks": 2, "any_signal": {"code_or_analysis_task", "generated_artifact", "diagnostic_or_check"}},
    "homework_problem_set": {"min_tasks": 4, "any_signal": {"multi_step_computation", "multi_step_derivation", "transfer_or_synthesis", "evidence_based_argument"}},
    "analytic_writing": {"modes": {"multi_paragraph_argument", "model_or_evidence_construction"}, "min_tasks": 2, "need_signal": {"evidence_based_argument"}},
    "project": {"modes": {"builds_file", "model_or_evidence_construction", "synthesis_project"}, "min_tasks": 4, "need_signal": {"generated_artifact", "diagnostic_or_check", "claim_limits_or_reflection"}},
}


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _evaluate_record(rec, role, recomputed_code, shortfall):
    """Return findings for one member's deep_practice_intensity record. Integrity findings are ('error', ...)
    regardless of mode; floor shortfalls carry `shortfall` severity."""
    out = []
    pm = str(rec.get("production_mode") or "").strip()
    if not pm:
        out.append(("error", "missing production_mode"))
    elif pm not in PRODUCTION_MODES:
        out.append(("error", "unknown production_mode %r" % pm))
    signals = [str(s).strip() for s in (rec.get("required_role_signals") or [])]
    for s in signals:
        if s not in ROLE_SIGNALS:
            out.append(("error", "unknown role signal %r" % s))
    review = str(rec.get("intensity_review") or "").strip().lower()
    if review not in ("pending", "checked"):
        out.append(("error", "intensity_review %r not one of pending|checked" % rec.get("intensity_review")))
    tc = _int(rec.get("substantive_task_count"))
    refs = [str(r).strip() for r in (rec.get("substantive_task_refs") or []) if str(r).strip()]
    if tc is None:
        out.append(("error", "missing substantive_task_count"))
    elif tc != len(set(refs)):
        out.append(("error", "substantive_task_count %s != distinct substantive_task_refs %d" % (tc, len(set(refs)))))
    if pm == "authors_code":
        if "code_or_analysis_task" not in signals:
            out.append(("error", "production_mode authors_code but no code_or_analysis_task signal"))
        if not recomputed_code:  # machine-recomputed authored_code_task_count must back the claim (0/missing -> fail closed)
            out.append(("error", "production_mode authors_code but the machine-recomputed authored_code_task_count is 0/missing (unbacked claim)"))
    if pm == "builds_file" and "generated_artifact" not in signals:
        out.append(("error", "production_mode builds_file but no generated_artifact signal"))
    if role in ("lab", "project") and pm == "interpretation_only":
        out.append(("error", "production_mode interpretation_only is forbidden for a %s deep-practice artifact" % role))
    # checked review is evidence, never a pass; a checked review with no substantive note is a shortfall
    if review == "checked" and not str(rec.get("intensity_review_notes") or "").strip():
        out.append((shortfall, "intensity_review: checked but no substantive intensity_review_notes (a checked review is evidence, not a pass)"))
    # by-role floors (severity = shortfall; skipped by the caller in intentionally_light)
    floor = ROLE_FLOORS.get(role)
    if floor:
        if floor.get("forbid") and pm in floor["forbid"]:
            out.append((shortfall, "%s production_mode %r below the by-role floor" % (role, pm)))
        if floor.get("modes") and pm and pm not in floor["modes"]:
            out.append((shortfall, "%s production_mode %r not one of the by-role floor modes %s" % (role, pm, sorted(floor["modes"]))))
        if floor.get("min_tasks") and tc is not None and tc < floor["min_tasks"]:
            out.append((shortfall, "%s substantive_task_count %d below floor %d" % (role, tc, floor["min_tasks"])))
        if floor.get("any_signal") and not (set(signals) & floor["any_signal"]):
            out.append((shortfall, "%s carries none of the required by-role signals %s" % (role, sorted(floor["any_signal"]))))
        for need in floor.get("need_signal", set()):
            if need not in signals:
                out.append((shortfall, "%s missing required by-role signal %r" % (role, need)))
    return out


def evaluate(d, strict=False):
    findings = []
    block = d.get("deep_practice_intensity")
    members = [m for m in (d.get("members") or []) if isinstance(m, dict)]
    deep = [m for m in members if m.get("is_deep_practice")]
    ecology_full = str(d.get("ecology_mode") or "").strip().lower() == "full_course"
    recomputed = {}
    for r in ((block or {}).get("recomputed") or []):
        if isinstance(r, dict) and r.get("card_ref"):
            recomputed[str(r["card_ref"])] = _int(r.get("authored_code_task_count")) or 0

    # a member NOT counted as deep practice may not carry an intensity record (ERROR any mode)
    for m in members:
        if not m.get("is_deep_practice") and m.get("deep_practice_intensity"):
            findings.append(("error", "member %r is not counted as deep practice but carries a deep_practice_intensity record" % (m.get("card_ref") or "<no ref>")))

    if block is None:
        # legacy: no block AND no records
        if any(m.get("deep_practice_intensity") for m in members):
            findings.append(("error", "deep_practice_intensity records are present but the package declares no deep_practice_intensity block (unreconcilable)"))
        elif ecology_full:
            sev = "error" if strict else "warn"
            findings.append((sev, "full_course ecology declared, but deep-practice intensity was not assessed; count ecology is not a depth pass"))
        return findings

    mode = str(block.get("mode") or "").strip().lower()
    if not mode:
        findings.append(("error", "deep_practice_intensity block present but declares no mode (an empty/mode-less block is refused)"))
        return findings
    if mode not in ap.INTENSITY_MODES:
        return [("error", "deep_practice_intensity.mode %r not one of %s" % (mode, list(ap.INTENSITY_MODES)))]
    shortfall = "error" if mode == "full_course" else "warn"

    waived = set()
    for w in (block.get("intensity_waivers") or []):
        if not isinstance(w, dict):
            continue
        if not ap.substantive_rationale(w.get("rationale")):
            findings.append(("error", "intensity waiver for %r has a generic/empty rationale (a generic rationale never waives)" % w.get("target")))
        else:
            waived.add(str(w.get("target") or "").strip().lower())

    if mode == "intentionally_light" and not (len(str(block.get("rationale") or "").strip()) >= 15):
        findings.append(("error", "intentionally_light deep_practice_intensity requires a rationale of at least 15 characters"))

    for m in deep:
        ref = str(m.get("card_ref") or "<no ref>")
        role = str(m.get("assessment_role") or "").strip().lower()
        rec = m.get("deep_practice_intensity")
        if not rec:
            if mode != "intentionally_light":
                findings.append((shortfall, "deep-practice member %r has no deep_practice_intensity record" % ref))
            continue
        for sev, msg in _evaluate_record(rec, role, recomputed.get(ref, 0), shortfall):
            # integrity ('error') always stands; a floor shortfall is suppressed by a member/floor-targeted waiver,
            # and skipped entirely in intentionally_light.
            if sev != "error":
                if mode == "intentionally_light" and "checked review" not in msg:
                    continue
                if ref in waived or (role in waived):
                    continue
            findings.append((sev, "%s: %s" % (ref, msg)))
    return findings


def main(argv):
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--path")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--strict", action="store_true")
    a = p.parse_args(argv)
    print("check:ap_deep_practice_intensity (per-artifact intensity floor + record honesty; blocking full_course)")
    if a.path:
        findings = evaluate(ap.load_yaml(a.path), strict=a.strict)
        errors = [m for s, m in findings if s == "error"]
        for s, m in findings:
            print("  %s: %s" % ("ERROR" if s == "error" else "WARNING", m))
        print("RESULT: %d ERROR, %d WARNING" % (len(errors), len(findings) - len(errors)))
        return 1 if errors else 0
    # self-test both default and strict where a fixture opts in via strict_expect
    errs = ap.run_self_test(FIXDIR, SCHEMA, CHECK_KEY, lambda d: evaluate(d, strict=bool(d.get("self_test_strict"))))
    for e in errs:
        print("  ERROR (detector):", e)
    print("RESULT: %d detector ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
