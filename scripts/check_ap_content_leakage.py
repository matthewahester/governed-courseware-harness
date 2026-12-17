#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only AP content-leakage advisory detectors: (A) PUBLIC crib overlap between a
produced graded artifact and a public worked example, and (B) answer-leakage over-scaffold ("we ask for X" vs
"we already print/show X"). Reconciles DECLARED FACTS only (a declared public_prep_slice_separation + a declared
overlap marker + declared over-scaffold tensions); it opens no PDF, scans no sibling public tree, runs no code,
and does no NLP — the numeric-fingerprint EXTRACTION is a runtime-executor concern, not this reconciliation.

Severity: NEVER a release gate. Answer-leakage (B) is ADVISORY — WARN-only in every mode, exit 0. Public crib
overlap (A) is CONDITIONAL — WARN by default and an ERROR (exit 1, a declare-or-waive gate on the DRAFT) ONLY when
the package's slice public axis is enforce AND a `would_error` overlap is not waived by a substantive
public_overlap_waiver. shared_world_shared_numbers is ALLOWED for a non-exam/non-final member (no finding).
"""
import os
import sys

import _ap_doctrine as ap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_doctrine_fixtures")
CHECK_KEY = "ap_content_leakage"
SCHEMA = "ap_leakage"

EXAM_SECURE_ROLES = ("written_exam", "practical_exam", "exam")
SEPARATIONS = ("distinct_numbers", "shared_world_fresh_numbers", "shared_world_shared_numbers")


def evaluate(d):
    policy = d.get("assessment_slice_policy") or {}
    members = [m for m in (d.get("members") or []) if isinstance(m, dict)]
    graded = [m for m in members if m.get("is_graded")]
    present = ("public_prep_default" in policy) or ("public_overlap_waivers" in policy) \
        or any(m.get("public_prep_slice_separation") for m in graded)
    enforce = str(policy.get("mode") or "").strip().lower() == "enforce"

    waived = set()
    for w in (policy.get("public_overlap_waivers") or []):
        if isinstance(w, dict) and ap.substantive_rationale(w.get("rationale")):
            waived.add(str(w.get("target") or "").strip().lower())

    findings = []

    # --- (A) public crib overlap (conditional) ---
    for m in graded:
        ref = str(m.get("card_ref") or "<no ref>").strip()
        role = str(m.get("assessment_role") or "").strip().lower()
        is_final = bool(m.get("is_cumulative_final"))
        sep = str(m.get("public_prep_slice_separation") or policy.get("public_prep_default") or "").strip().lower()
        if sep and sep not in SEPARATIONS:
            findings.append(("warn", "%s public_prep_slice_separation %r invalid; treated as undeclared" % (ref, sep)))
            sep = ""
        overlap = bool(m.get("public_overlap_detected"))
        if not present or not overlap:
            continue
        is_waived = ref.lower() in waived or (is_final and "final" in waived)
        would_error = False
        if sep == "shared_world_shared_numbers" and (role in EXAM_SECURE_ROLES or is_final):
            would_error, why = True, "an exam-secure/cumulative-final member shares an EXACT public numeric slice (forbidden)"
        elif sep == "distinct_numbers":
            would_error, why = True, "declares distinct_numbers but its numeric slice overlaps a public worked example"
        elif sep == "shared_world_fresh_numbers":
            would_error, why = True, "declares shared_world_fresh_numbers but its numeric slice overlaps a public worked example"
        elif is_final:
            would_error, why = True, "cumulative final shares an exact public worked-example numeric slice"
        elif sep == "shared_world_shared_numbers":
            continue  # ALLOWED for a non-exam/non-final member
        else:
            findings.append(("warn", "%s has an undeclared public numeric-slice overlap (advisory)" % ref))
            continue
        if would_error and is_waived:
            would_error = False
            why += " [waived]"
        findings.append(("error" if (would_error and enforce) else "warn", "%s %s" % (ref, why)))

    # --- (B) answer leakage over-scaffold (advisory; WARN-only always) ---
    for m in members:
        ref = str(m.get("card_ref") or "<no ref>").strip()
        allowed = {str(x).strip().lower() for st in (m.get("stimulus_semantics") or []) if isinstance(st, dict) for x in (st.get("reveals_allowed") or [])}
        prohibited = {str(x).strip().lower() for st in (m.get("stimulus_semantics") or []) if isinstance(st, dict) for x in (st.get("reveals_prohibited") or [])}
        for os_item in (m.get("over_scaffold") or []):
            if not isinstance(os_item, dict):
                continue
            kind = str(os_item.get("kind") or "").strip().lower()
            detail = str(os_item.get("detail") or "").strip()
            feature = detail.lower()
            if kind == "visual" and feature in allowed:
                continue  # a contract-cleared benign accessible feature — suppressed
            label = kind
            if kind == "visual" and feature in prohibited:
                label = "visual_contract"  # a declared reveals_prohibited fact restated — a real leak, still advisory
            findings.append(("warn", "%s over-scaffold (%s): %s" % (ref, label or "advisory", detail)))
    return findings


def main(argv):
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--path")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--strict", action="store_true")
    a = p.parse_args(argv)
    print("check:ap_content_leakage (public crib overlap [conditional] + answer leakage [advisory]; never a release gate)")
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
