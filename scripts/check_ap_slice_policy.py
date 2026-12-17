#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only AP internal SLICE-FRESHNESS reconciliation. CONDITIONAL. Exit 0 by default.
Reconciles the DECLARED slice identity (family / slice_id / variant_id / generated_for) + per-member reuse
declaration under a package slice policy: the SHARED course world (recurring dataset families) is ALLOWED; the
risk is reusing an EXACT numeric SLICE identity across INDEPENDENT graded artifacts, or a cumulative final that
recycles earlier graded exact slices instead of fresh variants — which must be a DECLARED, reviewable decision.
DECLARED FACTS only — it compares declared slice identities; it opens no PDF, runs no code, does no NLP.

Severity: WARN-only by default (path mode exits 0 even on reuse). It BLOCKS (ERROR, exit 1) ONLY when the package
declares assessment_slice_policy.mode: enforce AND a finding is a `would_error` disposition that is not waived by a
substantive slice_reuse_waiver / per-member relabel. It is a declare-or-relabel gate on the DRAFT, never a release
gate. A generic/empty waiver rationale never waives.
"""
import os
import sys

import _ap_doctrine as ap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_doctrine_fixtures")
CHECK_KEY = "ap_slice_policy"
SCHEMA = "ap_slice"

RELABEL_VARIANTS = ("reapplication_declared", "continuation_declared")
SEVERE_FINAL_SOURCES = 5


def _prompt_slice_ids(member):
    ids = set()
    for e in (member.get("slice_inventory") or []):
        if isinstance(e, dict) and str(e.get("source_role") or "prompt_data").strip().lower() == "prompt_data":
            if e.get("slice_id"):
                ids.add(str(e["slice_id"]).strip())
    return ids


def _generated_for(member):
    out = set()
    for e in (member.get("slice_inventory") or []):
        if isinstance(e, dict) and e.get("generated_for"):
            out.add(str(e["generated_for"]).strip())
    return out


def evaluate(d):
    policy = d.get("assessment_slice_policy")
    members = [m for m in (d.get("members") or []) if isinstance(m, dict)]
    graded = [m for m in members if m.get("is_graded")]
    has_decl = policy is not None or any(m.get("slice_inventory") or m.get("slice_reuse") for m in members)
    if not has_decl:
        return []  # legacy / undeclared -> WARN-only, nothing declared to reconcile (SKIP)
    enforce = bool(policy) and str(policy.get("mode") or "").strip().lower() == "enforce"

    # package-level waivers (target card_ref or 'final'); substantive rationale + a relabel disposition
    waived = set()
    findings = []
    for w in ((policy or {}).get("slice_reuse_waivers") or []):
        if not isinstance(w, dict):
            continue
        disp = str(w.get("disposition") or "").strip().lower()
        if disp not in ("cumulative_review_reapplication", "declared_continuation") or not ap.substantive_rationale(w.get("rationale")):
            findings.append(("would_error", "slice_reuse_waiver for %r has a generic/empty rationale or an invalid disposition (never waives)" % w.get("target")))
        else:
            waived.add(str(w.get("target") or "").strip().lower())

    def is_waived(m):
        ref = str(m.get("card_ref") or "").strip().lower()
        if ref in waived:
            return True
        if m.get("is_cumulative_final") and "final" in waived:
            return True
        reuse = m.get("slice_reuse") or {}
        return str(reuse.get("variant") or "").strip().lower() in RELABEL_VARIANTS and ap.substantive_rationale(reuse.get("rationale"))

    order = {str(m.get("card_ref") or "").strip(): i for i, m in enumerate(members)}

    for j, b in enumerate(graded):
        bref = str(b.get("card_ref") or "<no ref>").strip()
        reuse = b.get("slice_reuse") or {}
        variant = str(reuse.get("variant") or "").strip().lower()
        bids = _prompt_slice_ids(b)
        # synthesis project that claims freshness yet reuses a prior graded slice
        if reuse.get("claims_freshness") and (reuse.get("reuses_from") or []):
            findings.append(("would_error" if not is_waived(b) else "warn",
                             "%s declares claims_freshness but reuses_from a prior graded slice (synthesis_reuse_but_claims_fresh)" % bref))
        # identity reuse: this member's slice was generated_for an EARLIER graded member, undeclared
        for gf in _generated_for(b):
            if gf in order and order[gf] < order.get(bref, 10 ** 9) and variant not in RELABEL_VARIANTS:
                findings.append(("would_error" if not is_waived(b) else "warn",
                                 "%s slice generated_for an earlier graded member %r without a declared reapplication/continuation (identity_reuse)" % (bref, gf)))
        # exact slice_id shared with an earlier graded member
        earlier_final_sources = 0
        for a in graded[:j]:
            aref = str(a.get("card_ref") or "").strip()
            shared = bids & _prompt_slice_ids(a)
            if not shared:
                continue
            declared = variant in RELABEL_VARIANTS and aref in [str(x).strip() for x in (reuse.get("reuses_from") or [])]
            if variant == "fresh_required":
                findings.append(("would_error" if not is_waived(b) else "warn",
                                 "%s declared fresh_required but its exact slice %s appears on earlier graded member %r (declared_fresh_but_stale)" % (bref, sorted(shared), aref)))
            elif not declared:
                findings.append(("would_error" if not is_waived(b) else "warn",
                                 "%s shares an exact slice %s with independent graded member %r without a declared reuse (undeclared_risky_reuse)" % (bref, sorted(shared), aref)))
            else:
                findings.append(("warn", "%s declares a reapplication/continuation of %r (relabeled, reviewable)" % (bref, aref)))
            if str(a.get("assessment_role") or "").strip().lower() != "project":
                earlier_final_sources += 1
        # SEVERE cumulative-final reuse of many earlier graded slices, unwaived
        if b.get("is_cumulative_final") and earlier_final_sources >= SEVERE_FINAL_SOURCES and not is_waived(b):
            findings.append(("would_error", "%s cumulative final recycles exact slices from %d earlier graded members with no fresh variant or waiver (undeclared_final_reuse)" % (bref, earlier_final_sources)))

    # apply severity: would_error -> ERROR only under enforce; everything else WARN (never gates)
    out = []
    for disp, msg in findings:
        out.append(("error" if (disp == "would_error" and enforce) else "warn", msg))
    return out


def main(argv):
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--path")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--strict", action="store_true")
    a = p.parse_args(argv)
    print("check:ap_slice_policy (declared slice identity + reuse; conditional — enforce-mode declare-or-relabel gate, never a release gate)")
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
