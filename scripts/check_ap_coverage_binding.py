#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only AP coverage-binding reconciliation. Blocking. Exit 0 = clean. Verifies that
every PRODUCED package member is bound to an artifact specification AND a coverage-ledger entry, and that the
outcome-to-assessment coverage ledger is honest: a produced member with no spec_ref or no coverage_entry is a
SILENT MEMBER GAP; an outcome present with no resolvable coverage_row (and not declared an orphan) is a COVERAGE
GAP; either fails. DECLARED FACTS only — no PDF, no code, no NLP, no real item/key content. A produced member's
artifact_spec is a placeholder scaffold with all boundary_flags false (a true flag is a leak). Absent a
coverage_ledger, the package is legacy/back-compat (SKIP).
"""
import os
import sys

import _ap_doctrine as ap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_doctrine_fixtures")
CHECK_KEY = "ap_coverage_binding"
SCHEMA = "ap_coverage"

COVERAGE_STATUSES = ("covered", "partially_covered", "uncovered")
EVIDENCE_ROLES = ("primary", "supporting")
BOUNDARY_FLAGS = ("contains_key", "contains_solution", "contains_rubric_text", "lms_submission",
                  "due_date", "points", "secure_variant")


def _row_id(row):
    return "%s:%s" % (str(row.get("outcome_id") or "").strip(), str(row.get("assessment_family") or "").strip())


def evaluate(d):
    findings = []
    manifest = d.get("manifest") or {}
    ledger = manifest.get("coverage_ledger")
    if not ledger:
        return findings  # legacy / back-compat: no coverage ledger declared -> SKIP
    produced = [str(x).strip() for x in (manifest.get("produced") or []) if str(x).strip()]
    bindings = {}
    for b in (manifest.get("member_binding") or []):
        if isinstance(b, dict) and b.get("card_ref"):
            bindings[str(b["card_ref"]).strip()] = b

    # resolve artifact specs from the cards
    specs = {}
    for c in (d.get("cards") or []):
        if not isinstance(c, dict):
            continue
        spec = c.get("artifact_spec")
        if isinstance(spec, dict) and spec.get("spec_id"):
            specs[str(spec["spec_id"]).strip()] = spec

    rows = [r for r in (ledger.get("coverage_rows") or []) if isinstance(r, dict)]
    row_ids = {_row_id(r) for r in rows}
    for r in rows:
        if str(r.get("coverage_status") or "").strip().lower() not in COVERAGE_STATUSES:
            findings.append(("error", "coverage_row %s has an invalid coverage_status %r" % (_row_id(r), r.get("coverage_status"))))
        if str(r.get("evidence_role") or "").strip().lower() not in EVIDENCE_ROLES:
            findings.append(("error", "coverage_row %s has an invalid evidence_role %r" % (_row_id(r), r.get("evidence_role"))))

    # every PRODUCED member is bound to a spec + a coverage entry (no silent member gap)
    for ref in produced:
        b = bindings.get(ref)
        if not b:
            findings.append(("error", "produced member %r has no member_binding (SILENT MEMBER GAP)" % ref))
            continue
        spec_ref = str(b.get("spec_ref") or "").strip()
        cov_ref = str(b.get("coverage_entry_ref") or "").strip()
        if not spec_ref:
            findings.append(("error", "produced member %r is not bound to an artifact specification (spec_ref)" % ref))
        elif spec_ref not in specs:
            findings.append(("error", "produced member %r spec_ref %r resolves to no artifact_spec" % (ref, spec_ref)))
        else:
            spec = specs[spec_ref]
            for f in BOUNDARY_FLAGS:
                if str((spec.get("boundary_flags") or {}).get(f) or "").strip().lower() in ("true", "1", "yes"):
                    findings.append(("error", "produced member %r artifact_spec has boundary_flag %s true (a scaffold carries no key/solution/rubric/point/date/secure content)" % (ref, f)))
            if str(spec.get("schema_type_marker") or "").strip() != "artifact_spec_scaffold":
                findings.append(("error", "produced member %r artifact_spec is not marked artifact_spec_scaffold" % ref))
        if not cov_ref:
            findings.append(("error", "produced member %r is not bound to a coverage entry (coverage_entry_ref)" % ref))
        elif cov_ref not in row_ids:
            findings.append(("error", "produced member %r coverage_entry_ref %r resolves to no coverage_row (COVERAGE GAP)" % (ref, cov_ref)))

    # every declared outcome is either covered by a row or honestly declared an orphan
    orphans = ledger.get("orphans") or {}
    orphan_outcomes = {str(x).strip() for x in (orphans.get("outcomes_without_assessment") or [])}
    covered_outcomes = {str(r.get("outcome_id") or "").strip() for r in rows}
    for o in (ledger.get("outcomes") or []):
        oid = str((o or {}).get("outcome_id") or "").strip()
        if oid and oid not in covered_outcomes and oid not in orphan_outcomes:
            findings.append(("error", "outcome %r has no coverage_row and is not declared an orphan (COVERAGE GAP)" % oid))
    return findings


def main(argv):
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--path")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--strict", action="store_true")
    a = p.parse_args(argv)
    print("check:ap_coverage_binding (member -> artifact_spec -> coverage entry; no silent member/coverage gap; blocking)")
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
