#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURAL check of a week plan (plan-before-draft). Evidence, not
certification. Exit 0 = clean. Writes nothing. BLOCKING: structural completeness gates the ARTIFACT (never
release); pedagogical depth is a reviewer judgment.

Verifies the required planning beats are present and the visual decision is well-formed: visual_need_decision
is one of required|recommended|optional|not_needed; not_needed REQUIRES a rationale; required/recommended/
optional REQUIRE a visual_plan_ref. With no args it self-tests over examples/authoring_fixtures/.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
CHECK_KEY = "week_plan_structure"
REQUIRED = ("examples_or_cases_to_use", "common_misconceptions_or_failure_modes", "source_pointers",
            "low_stakes_practice", "visual_reasoning_plan", "assessment_outline_target",
            "public_private_boundary_note", "known_limitations")
DECISIONS = {"required", "recommended", "optional", "not_needed"}
NEEDS_REF = {"required", "recommended", "optional"}

# MACHINE PLACEHOLDERS MAY NOT SATISFY A PRESENCE CHECK. This check is deliberately structural — it
# confirms the planning beats were FILLED and certifies no pedagogy — but that only means anything while
# the filling is the author's. The Authoring runtime used to default these very fields to canned strings
# ("Human review of misconceptions remains needed.", "No visual is needed for this synthetic draft.",
# "No rationale was supplied."), so a request naming no misconceptions and no visual rationale passed the
# pedagogy-beat gate with zero pedagogical input. The runtime no longer substitutes anything; this list is
# the second line of defence, and it also covers a HAND-authored record that pastes the same stand-ins.
#
# It matches stand-ins that assert nothing about the week, never real content. It is not a quality
# judgment: a short, specific, genuinely-authored beat passes.
# Matching is deliberately two-tier, because "mentions the word placeholder" is NOT the same as "is a
# placeholder": `known_limitations: "synthetic placeholder week"` is a truthful disclosure about a
# synthetic fixture and must keep passing.
#
#   CANNED_SUBSTRINGS — the exact stand-ins the runtime used to emit. Distinctive enough that appearing
#                       anywhere in a value means the value is that stand-in.
#   BARE_PLACEHOLDERS — generic tokens that are a placeholder only when they are the ENTIRE value.
CANNED_SUBSTRINGS = (
    "human review of misconceptions remains needed",
    "no visual is needed for this synthetic draft",
    "no rationale was supplied",
    "human-supplied authoring input",
    "a planned visual supports the supplied example",
)
BARE_PLACEHOLDERS = frozenset({
    "tbd", "todo", "fixme", "n/a", "na", "none", "null", "-", "--",
    "placeholder", "lorem ipsum", "to be confirmed", "to be determined",
    "none supplied", "not supplied", "not yet written", "pending",
})


def _machine_placeholders(value):
    """Yield a reason for each machine-placeholder string in `value` (scalar or list of scalars)."""
    items = value if isinstance(value, list) else [value]
    for item in items:
        if isinstance(item, (dict, list)):
            continue
        text = " ".join(str(item or "").split()).strip().lower().rstrip(".")
        if not text:
            continue
        hit = next((c for c in CANNED_SUBSTRINGS if c in text), None)
        if hit is None and text in BARE_PLACEHOLDERS:
            hit = text
        if hit is not None:
            yield ("a machine placeholder (%r) rather than authored content — a stand-in may not "
                   "satisfy a planning-beat presence check" % hit)


def validate_week_plan(d):
    errs = []
    for f in REQUIRED:
        if d.get(f) in (None, "", [], {}):
            errs.append("week plan missing required planning field: %s" % f)
        else:
            errs.extend("week plan field %s carries %s" % (f, why)
                        for why in _machine_placeholders(d.get(f)))
    vrp = d.get("visual_reasoning_plan") or {}
    decision = vrp.get("visual_need_decision")
    if decision not in DECISIONS:
        errs.append("visual_need_decision %r not in %s" % (decision, sorted(DECISIONS)))
    if decision == "not_needed" and not vrp.get("rationale"):
        errs.append("visual_need_decision not_needed requires a recorded rationale")
    errs.extend("week plan visual_reasoning_plan.rationale carries %s" % why
                for why in _machine_placeholders(vrp.get("rationale")))
    if decision in NEEDS_REF and not vrp.get("visual_plan_ref"):
        errs.append("visual_need_decision %r requires a visual_plan_ref to a detailed visual plan" % decision)
    return errs


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == "week_plan"]
    if not fx:
        return ["self-test found no week_plan fixtures"]
    for p in fx:
        d = _load(p)
        found = validate_week_plan(d)
        b = os.path.basename(p)
        should_reject = CHECK_KEY in (d.get("bad_for") or [])
        if should_reject and not found:
            errs.append("bad fixture %s was NOT rejected" % b)
        if not should_reject and found:
            errs.append("clean fixture %s rejected: %s" % (b, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:week_plan_structure")
    errs = validate_week_plan(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
