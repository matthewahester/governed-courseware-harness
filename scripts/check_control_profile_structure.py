#!/usr/bin/env python3
"""Read-only STRUCTURAL check of control-profile records. Evidence, not certification. Exit 0 = clean.
Writes nothing. With no args it validates every profile under control_profiles/.

This check validates SHAPE only. The bounded resolver (check:run_resolution) enforces the SEMANTIC rules
against the canonical control records: that a base profile covers every canonical invariant control, that no
child removes an invariant, weakens a boundary, overrides a control, or lowers a human-reserved authority.
"""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = re.compile(r"^[a-z_]+:[a-z0-9_]+@\d+\.\d+\.\d+$")
DOC_RULES = {"no_self_escalation", "sources_evidence_not_authority",
             "checks_evidence_not_certification", "human_reserved_not_lowerable"}
SAFETY = ("cannot_remove_invariants", "cannot_lower_human_reserved", "cannot_weaken_boundary",
          "profile_settings_do_not_override_controls", "versions_must_be_pinned")


def validate_profile(path):
    errs = []
    b = os.path.basename(path)
    d = yaml.safe_load(open(path, encoding="utf-8"))
    if not isinstance(d, dict):
        return ["%s: not a mapping" % b]
    if not str(d.get("id", "")).startswith("control_profile:"):
        errs.append("%s: id must start with control_profile:" % b)
    if d.get("kind") != "control_profile":
        errs.append("%s: kind must be control_profile" % b)
    if not d.get("version"):
        errs.append("%s: missing version" % b)
    pk = d.get("profile_kind")
    if pk not in ("base", "child"):
        errs.append("%s: profile_kind must be base|child" % b)
    sel = d.get("selected_controls") or []
    if not sel:
        errs.append("%s: selected_controls is empty" % b)
    for e in sel:
        ref = e.get("ref")
        if not ref or not REF.match(str(ref)):
            errs.append("%s: selected_control ref not pinned type:slug@version: %r" % (b, ref))
        if e.get("required") is None:
            errs.append("%s: selected_control %s missing required" % (b, ref))
        if e.get("invariant") is True and not (e.get("required") is True and e.get("trace_required") is True):
            errs.append("%s: invariant selection %s must be required + trace_required" % (b, ref))
        if e.get("decision_authority_override") == "automated":
            errs.append("%s: selection %s lowers decision_authority to automated" % (b, ref))
    for p in (d.get("inherits") or []):
        if "@" in str(p):
            errs.append("%s: inherits must use bare ids (no @version): %s" % (b, p))
    st = d.get("settings") or {}
    if isinstance(st, dict):
        for k in st:
            if ":" in str(k) or str(k) in ("control_overrides", "overrides", "override_controls"):
                errs.append("%s: settings may not name/override a control: %s" % (b, k))
    rr = d.get("resolution_rules") or {}
    for k in SAFETY:
        if rr.get(k) is not True:
            errs.append("%s: resolution_rules.%s must be true" % (b, k))
    if pk == "base":
        cited = {}
        for r in (d.get("requires_doc_rule") or []):
            cited[r.get("rule")] = r
            for f in ("doc_path", "section", "gloss"):
                if not r.get(f):
                    errs.append("%s: doc-rule %s missing %s" % (b, r.get("rule"), f))
        missing = DOC_RULES - set(cited)
        if missing:
            errs.append("%s: base profile missing document-level invariants: %s" % (b, sorted(missing)))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile")
    a = ap.parse_args(argv)
    if a.profile:
        paths = [a.profile]
    else:
        paths = glob.glob(os.path.join(ROOT, "control_profiles", "**", "*.yml"), recursive=True)
    errs = []
    for p in paths:
        errs += validate_profile(p)
    print("check:control_profile_structure")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
