#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURE + PRODUCE/HOLD ACCOUNTING check for an Assessment-Production
package. Evidence, not authority. Exit 0 = clean. Writes nothing; inspects NO real private content.

It verifies the PRODUCE/HELD/DEFERRED accounting is HONEST and COMPLETE: every planned card is produced OR
reason-coded held/deferred (a silent gap is a failure); every produced card is present in the inventory; every
hold/deferral carries a reason; the public assessment outline stays AUTHORING-owned (an AP package may not
reassign it); item-bank material is REFERENCED by path/role/status, never copied; and a package-level review
checklist covers the produced set with no scored rubric/points. It certifies no validity/difficulty/
correctness. Self-tests over examples/assessment_production_fixtures/ (schema_type: ap_package).
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_production_fixtures")
CHECK_KEY = "ap_package_structure"
SCHEMA = "ap_package"
# fields that would mean bank/item content was COPIED into a card rather than referenced.
COPIED_BANK_FIELDS = {"bank_content", "copied_stem", "item_stem", "item_text", "stem", "full_item"}
# scored-rubric fields forbidden in a neutral package-level review checklist (scoring is Tranche 5C).
SCORED_REVIEW_FIELDS = {"rubric", "rubric_detail", "points", "point_values", "score", "scoring", "grade", "weights"}


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _ref(x):
    if isinstance(x, dict):
        return str(x.get("card_ref") or x.get("card_id") or x.get("ref") or "").strip()
    return str(x or "").strip()


def _reason(x):
    if not isinstance(x, dict):
        return ""
    return str(x.get("hold_reason") or x.get("reason") or "").strip()


def _all_keys(node):
    out = []
    if isinstance(node, dict):
        for k, v in node.items():
            out.append(str(k))
            out += _all_keys(v)
    elif isinstance(node, list):
        for v in node:
            out += _all_keys(v)
    return out


def validate(d):
    errs = []
    plan = d.get("production_plan") or {}
    cards = [c for c in (d.get("cards") or []) if isinstance(c, dict)]
    manifest = d.get("manifest") or {}
    checklist = d.get("review_checklist") or {}

    # (0) the public assessment outline stays AUTHORING-owned — AP consumes it, never owns it
    owner = str(d.get("public_outline_owner") or "authoring").strip().lower()
    if owner and owner != "authoring":
        errs.append("public assessment outline ownership reassigned to AP (public_outline_owner=%r) — it is Authoring-owned" % d.get("public_outline_owner"))

    planned = {str(x).strip() for x in (plan.get("planned") or manifest.get("planned") or []) if str(x).strip()}
    produced_inv = {str(x).strip() for x in (manifest.get("produced") or []) if str(x).strip()}
    held = manifest.get("held") or []
    deferred = manifest.get("deferred") or []
    held_refs = {_ref(h) for h in held if _ref(h)}
    deferred_refs = {_ref(x) for x in deferred if _ref(x)}
    accounted = produced_inv | held_refs | deferred_refs

    if not planned:
        errs.append("no planned cards — the production plan / manifest must list the planned set")

    # (1) SILENT GAP: every planned card is produced OR reason-coded held/deferred
    for p in sorted(planned):
        if p not in accounted:
            errs.append("planned card %r is neither produced nor reason-coded held/deferred (SILENT GAP)" % p)

    # (2) held / deferred entries are reason-coded
    for h in held:
        if not _reason(h):
            errs.append("a held entry (%r) carries no reason code (a hold with no reason is rejected)" % _ref(h))
    for x in deferred:
        if not _reason(x):
            errs.append("a deferred entry (%r) carries no reason code" % _ref(x))

    # (3) per-card status accounting + bank-by-reference
    for c in cards:
        cid = str(c.get("card_id") or "").strip() or "<no id>"
        status = str(c.get("status") or "").strip().lower()
        if status == "produced" and cid not in produced_inv:
            errs.append("produced card %r is missing from the inventory (produced item not in inventory)" % cid)
        if status == "held" and not str(c.get("hold_reason") or "").strip():
            errs.append("held card %r carries no hold_reason" % cid)
        if status not in ("produced", "held"):
            errs.append("card %r has an invalid status %r (produced | held)" % (cid, c.get("status")))
        # scan the WHOLE card (recursively) for copied bank/item content — a copy nested one level deep, or
        # smuggled inside the bank_reference dict itself, must not evade the reference-not-copy rule.
        for k in _all_keys(c):
            if k.lower() in COPIED_BANK_FIELDS:
                errs.append("card %r COPIES bank/item content (field %s) — bank material is referenced by path/role/status, never copied" % (cid, k))
        br = c.get("bank_reference")
        if br is not None:
            if not (isinstance(br, dict) and str(br.get("path") or "").strip()):
                errs.append("card %r bank_reference must be {path, role, status} (a reference, not copied content)" % cid)
            elif isinstance(br, dict):
                extra = {str(k).lower() for k in br} - {"path", "role", "status"}
                if extra:
                    errs.append("card %r bank_reference carries fields beyond {path, role, status}: %s — a reference must not smuggle copied content" % (cid, sorted(extra)))

    # (4) every produced-in-inventory card has a real card member
    card_ids = {str(c.get("card_id") or "").strip() for c in cards}
    for pid in sorted(produced_inv):
        if pid not in card_ids:
            errs.append("inventory lists produced card %r with no card member" % pid)

    # (5) a neutral package-level review checklist covers the produced set (no scored rubric/points)
    if not checklist:
        errs.append("no package-level review checklist — the AP draft flow's review deliverable is required")
    else:
        covers = {str(x).strip() for x in (checklist.get("covers_produced") or []) if str(x).strip()}
        missing = produced_inv - covers
        if missing:
            errs.append("review checklist does not cover every produced artifact (missing %s)" % sorted(missing))
        if not (checklist.get("review_prompts")):
            errs.append("review checklist carries no review prompts")
        for f in SCORED_REVIEW_FIELDS:
            if str(checklist.get(f) or "").strip():
                errs.append("review checklist carries a scored/rubric field %s — the package review is neutral (no scoring; that is Tranche 5C)" % f)
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no ap_package fixtures"]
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
    print("check:ap_package_structure (PRODUCE/HOLD accounting + package shape; no silent gap)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
