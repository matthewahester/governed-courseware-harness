#!/usr/bin/env python3
"""check:skip_inventory — governance of validator cases that are NOT executing.

WHY IT EXISTS. The canonical suite already refused to let "we could not run it" read as "we ran it and it was
clean", but only at TOOL granularity via the exit code. A validator that exits 0 while skipping cases
internally reported plain `OK`. Skips were hoisted to suite level on 2026-07-30 so they were visible —
visibility is not governance. A visible skip can still appear, change its reason, or multiply with nothing
objecting, and the number of cases a green suite actually exercises could drift downward permanently. That is
the same failure shape as the tautological checks this repository was built to remove, one level up: a green
signal that has quietly stopped measuring anything.

WHAT IT ENFORCES, against registries/expected_skips.v3.yml:

  * UNDECLARED SKIP        — a case skipped that the inventory does not list. Always an error.
  * STALE INVENTORY ENTRY  — a declared skip that is now EXECUTING. Also an error: the entry must be retired,
                             or the inventory starts licensing skips that are not happening and would silently
                             absorb a future regression of the same case.
  * SKIP-REASON DRIFT      — a declared skip whose emitted reason no longer contains its `reason_match`. The
                             case is still skipping, but for a different cause than the one governed.
  * ENTRY COMPLETENESS     — every entry carries a stable id, validator, suite key, governed classification,
                             reason, execution condition, restoration path, and an explicit verdict effect.
  * CLASSIFICATION SANITY  — `unexpectedly_not_executed` may never be entered as an accepted state; a waiver
                             must name a governing decision; required evidence may not silently permit a
                             clean verdict.

WHAT IT REFUSES TO DO. It never converts an inability to execute into a pass, and it never decides that a
skip is acceptable — `permits_clean_verdict` is declared in the inventory by a human and is only read here.
A clean result means the skips are declared, classified, and unchanged; it is not evidence that any skipped
case would pass.

Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_ID = "check:skip_inventory"
INVENTORY = os.path.join(ROOT, "registries", "expected_skips.v3.yml")

# The line shape a validator emits for a skipped case. The case id is REQUIRED and stable: a skip reported
# only in prose cannot be reconciled against anything, which is how the pre-inventory skips drifted.
SKIP_LINE = re.compile(
    r"^\s*SKIPPED\[(?P<case_id>[A-Za-z0-9_.-]+)\][^:]*:\s*(?P<reason>.*)$")

CLASSIFICATIONS = ("not_applicable", "prerequisite_unavailable", "temporarily_unavailable",
                   "waived_or_deferred", "obsolete_pending_retirement", "unexpectedly_not_executed")
# Never a legitimate DECLARED state: it is the shape a silently-disabled case takes.
NEVER_DECLARABLE = ("unexpectedly_not_executed",)

REQUIRED_FIELDS = ("case_id", "validator", "suite_key", "title", "classification", "reason",
                   "execution_condition", "restoration_path", "is_required_evidence",
                   "permits_clean_verdict", "reason_match")


def load_inventory(path=INVENTORY):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def parse_skips(text):
    """{case_id: reason} for every governed skip line in a validator's output."""
    out = {}
    for line in (text or "").splitlines():
        m = SKIP_LINE.match(line)
        if m:
            out[m.group("case_id")] = m.group("reason").strip()
    return out


def _entries(inv):
    """Every governed entry, from both sections.

    `expected_skips`                 skips expected in EVERY run of the repository as it stands. If such a
                                     case is observed EXECUTING, the entry is stale and must be retired.
    `environment_conditional_skips`  skips that fire only where a machine-dependent input is missing — a real
                                     course tree, a durable `_state/` workspace, symlink privilege. These may
                                     or may not appear in a given run, so their ABSENCE is never stale. Their
                                     presence is still declared, classified, drift-checked, and counted, and
                                     they still carry `permits_clean_verdict`, so a cold checkout that cannot
                                     run required evidence degrades the verdict exactly as C30 does here.

    Splitting them is what keeps both halves honest. One list would either call a case stale for the crime of
    executing, or stop detecting stale entries at all.
    """
    return list(inv.get("expected_skips") or []) + list(inv.get("environment_conditional_skips") or [])


# Public name: the canonical suite reads the merged entry list to report each observed skip's
# classification and verdict effect. Reaching into a private helper for that is a dependency nobody
# would think to preserve when refactoring.
entries = _entries


def _needles(entry):
    """Every governed cause substring for one case.

    A single case can be unrunnable for more than one governed reason — C30, for instance, cannot run when a
    control version has moved under its durable evidence, and equally cannot run in a cold checkout where the
    course tree is absent. Those are different causes with different classifications, so each is declared
    rather than covered by one loose substring: an entry that matched anything would detect no drift at all.
    """
    out = [str(entry.get("reason_match") or "").strip()]
    for alt in (entry.get("additional_causes") or []):
        if isinstance(alt, dict) and alt.get("reason_match"):
            out.append(str(alt["reason_match"]).strip())
    return [n for n in out if n]


def validate_inventory(inv):
    """Structural errors in the inventory itself, independent of any run."""
    errs = []
    if inv.get("schema_type") != "expected_skip_inventory":
        errs.append("the inventory has the wrong schema_type")
    seen = []
    for e in _entries(inv):
        if not isinstance(e, dict):
            errs.append("an inventory entry is not a mapping")
            continue
        cid = e.get("case_id")
        seen.append(cid)
        for f in REQUIRED_FIELDS:
            if e.get(f) is None or (isinstance(e.get(f), str) and not e[f].strip()):
                errs.append("expected skip %r is missing %s — an entry that does not say %s is a shrug, "
                            "not a governed exception" % (cid, f, f.replace("_", " ")))
        cls = e.get("classification")
        if cls not in CLASSIFICATIONS:
            errs.append("expected skip %r has ungoverned classification %r" % (cid, cls))
        elif cls in NEVER_DECLARABLE:
            errs.append("expected skip %r is declared %r, which may never be an ACCEPTED state — it is the "
                        "shape a silently-disabled case takes" % (cid, cls))
        if cls == "waived_or_deferred" and not e.get("governing_decision"):
            errs.append("expected skip %r is waived but names no governing decision; the harness may not "
                        "waive a case on its own" % cid)
        for alt in (e.get("additional_causes") or []):
            if not isinstance(alt, dict):
                errs.append("expected skip %r has an additional_causes entry that is not a mapping" % cid)
                continue
            for f in ("reason_match", "classification", "reason"):
                if not str(alt.get(f) or "").strip():
                    errs.append("expected skip %r has an additional cause missing %s — an alternative cause "
                                "that is not classified is a way to match anything" % (cid, f))
            if alt.get("classification") not in CLASSIFICATIONS:
                errs.append("expected skip %r has an additional cause with ungoverned classification %r"
                            % (cid, alt.get("classification")))
            elif alt.get("classification") in NEVER_DECLARABLE:
                errs.append("expected skip %r declares an additional cause %r, which may never be an "
                            "ACCEPTED state" % (cid, alt.get("classification")))
        if e.get("is_required_evidence") and e.get("permits_clean_verdict"):
            errs.append("expected skip %r carries REQUIRED evidence yet permits a clean verdict — a suite "
                        "that reports OK while its required evidence did not run is over-claiming" % cid)
    # --- RETIRED cases: withdrawn claims, not forgiven skips -------------------------------------
    # A retired case is one whose claim is no longer TRUE of this repository, so no environment could make
    # it run. That is a stronger statement than a skip and must not be recorded as one: a retired id
    # appearing in either skip list would be a permanently excused required-evidence gap wearing the word
    # "retired". Each retirement must also name what took over its assurance role, or retiring a case
    # becomes a way to delete coverage quietly.
    retired_ids = set()
    for r in (inv.get("retired_cases") or []):
        if not isinstance(r, dict):
            errs.append("a retired_cases entry is not a mapping")
            continue
        rid = r.get("case_id")
        retired_ids.add(rid)
        for f in ("case_id", "validator", "suite_key", "title", "retired_on", "retired_by",
                  "retired_by_decision", "assurance_role_replaced_by",
                  "historical_evidence_preserved_at"):
            if not r.get(f):
                errs.append("retired case %r is missing %s — a withdrawal nobody can audit is "
                            "indistinguishable from coverage that was quietly deleted" % (rid, f))
        if not str(r.get("why_it_is_retired_and_not_skipped") or "").strip():
            errs.append("retired case %r does not say why it is RETIRED rather than skipped, which is the "
                        "one distinction that stops a withdrawn claim being read as an excused gap" % rid)
    for rid in sorted(retired_ids & set(seen)):
        errs.append("case %r is BOTH retired and listed as an expected skip. It must be one or the other: "
                    "a retired case does not execute and does not skip, and carrying it in a skip list "
                    "would forgive it every run forever." % rid)

    dupes = sorted({c for c in seen if seen.count(c) > 1})
    if dupes:
        errs.append("duplicate case_id(s) in the inventory: %s" % dupes)
    return errs


def reconcile(observed_skips, observed_case_ids, inv):
    """Compare what a run actually skipped against what the inventory declares.

    `observed_skips`     {case_id: reason} actually skipped this run.
    `observed_case_ids`  every case id the run reported at all (executed or skipped), where a validator
                         exposes them. An inventory entry whose case executed is STALE and must be retired.
    """
    errs = []
    declared = {e["case_id"]: e for e in _entries(inv) if isinstance(e, dict) and e.get("case_id")}
    always = {e["case_id"] for e in (inv.get("expected_skips") or [])
              if isinstance(e, dict) and e.get("case_id")}

    for cid, reason in sorted(observed_skips.items()):
        entry = declared.get(cid)
        if entry is None:
            errs.append("UNDECLARED SKIP %r: this case did not execute and the expected-skip inventory does "
                        "not list it. A skip nobody declared is indistinguishable from a case that was "
                        "silently disabled. Reason emitted: %s" % (cid, reason[:160]))
            continue
        needles = _needles(entry)
        if needles and not any(n in reason for n in needles):
            errs.append("SKIP-REASON DRIFT %r: the case still skips, but its reason matches none of its "
                        "governed causes %r. It is skipping for a different cause than any recorded one, and "
                        "the inventory entry no longer describes what is happening. Emitted: %s"
                        % (cid, needles, reason[:160]))

    for cid in sorted(always):
        # ONLY `expected_skips` can go stale. An `environment_conditional_skips` entry describes a case that
        # skips on SOME machines — it executing here is the normal, better outcome, not a drifted record.
        if cid in observed_skips:
            continue
        if observed_case_ids and cid in observed_case_ids:
            errs.append("STALE INVENTORY ENTRY %r: the case EXECUTED this run but is still declared an "
                        "expected skip. Retire the entry. Leaving it licenses a skip that is not happening, "
                        "so a future regression of this exact case would be absorbed silently." % cid)
    return errs


def self_test():
    """Prove each regression is caught, and that a clean reconciliation stays clean."""
    probs = []
    inv = {
        "schema_type": "expected_skip_inventory",
        "expected_skips": [{
            "case_id": "X1", "validator": "v.py", "suite_key": "v", "title": "t",
            "classification": "temporarily_unavailable", "reason": "r",
            "execution_condition": "c", "restoration_path": "p", "governing_decision": None,
            "is_required_evidence": False, "permits_clean_verdict": True,
            "reason_match": "the governed cause",
        }],
    }
    if validate_inventory(inv):
        probs.append("a well-formed inventory was rejected: %s" % validate_inventory(inv))

    # clean reconciliation
    if reconcile({"X1": "skipped because of the governed cause"}, {"X1"}, inv):
        probs.append("a declared, unchanged skip was reported as a problem")
    # undeclared skip
    if not reconcile({"X2": "something new"}, {"X1", "X2"}, inv):
        probs.append("an UNDECLARED skip was accepted")
    # reason drift
    if not reconcile({"X1": "skipped for an entirely different cause"}, {"X1"}, inv):
        probs.append("SKIP-REASON DRIFT was accepted")
    # stale entry: the case executed
    if not reconcile({}, {"X1"}, inv):
        probs.append("a STALE inventory entry (the case executed) was accepted")
    # absent-from-run is not stale (a validator that did not run at all reports no case ids)
    if reconcile({}, set(), inv):
        probs.append("an entry was called stale when the run reported no case ids at all")

    # inventory sanity rules
    bad = {"schema_type": "expected_skip_inventory", "expected_skips": [
        dict(inv["expected_skips"][0], case_id="Y1", is_required_evidence=True,
             permits_clean_verdict=True)]}
    if not any("over-claiming" in e for e in validate_inventory(bad)):
        probs.append("required evidence permitting a clean verdict was accepted")
    bad2 = {"schema_type": "expected_skip_inventory", "expected_skips": [
        dict(inv["expected_skips"][0], case_id="Y2", classification="unexpectedly_not_executed")]}
    if not any("never be an ACCEPTED state" in e for e in validate_inventory(bad2)):
        probs.append("`unexpectedly_not_executed` was accepted as a declared state")
    bad3 = {"schema_type": "expected_skip_inventory", "expected_skips": [
        dict(inv["expected_skips"][0], case_id="Y3", classification="waived_or_deferred",
             governing_decision=None)]}
    if not any("governing decision" in e for e in validate_inventory(bad3)):
        probs.append("a waiver with no governing decision was accepted")
    bad4 = {"schema_type": "expected_skip_inventory", "expected_skips": [
        {k: v for k, v in inv["expected_skips"][0].items() if k != "restoration_path"}]}
    if not any("restoration path" in e for e in validate_inventory(bad4)):
        probs.append("an entry with no restoration path was accepted")

    # multiple governed causes: either matches, a third does not
    multi = {"schema_type": "expected_skip_inventory", "expected_skips": [
        dict(inv["expected_skips"][0], additional_causes=[
            {"reason_match": "a second governed cause", "classification": "prerequisite_unavailable",
             "reason": "the input is absent in a cold checkout"}])]}
    if validate_inventory(multi):
        probs.append("a well-formed additional cause was rejected: %s" % validate_inventory(multi))
    if reconcile({"X1": "skipped: a second governed cause"}, {"X1"}, multi):
        probs.append("a declared ALTERNATIVE cause was reported as drift")
    if not reconcile({"X1": "skipped for some third thing"}, {"X1"}, multi):
        probs.append("a cause matching NO declared needle was accepted")
    bad5 = {"schema_type": "expected_skip_inventory", "expected_skips": [
        dict(inv["expected_skips"][0], additional_causes=[{"reason_match": "x"}])]}
    if not any("additional cause missing" in e for e in validate_inventory(bad5)):
        probs.append("an unclassified additional cause was accepted")

    # an ENVIRONMENT-CONDITIONAL entry that executed is not stale; an always-expected one is
    envinv = {"schema_type": "expected_skip_inventory",
              "environment_conditional_skips": [dict(inv["expected_skips"][0], case_id="E1")]}
    if reconcile({}, {"E1"}, envinv):
        probs.append("an environment-conditional entry was called stale for executing")
    if reconcile({"E1": "skipped because of the governed cause"}, {"E1"}, envinv):
        probs.append("a declared environment-conditional skip was reported as a problem")
    if not reconcile({"E9": "something new"}, {"E9"}, envinv):
        probs.append("an UNDECLARED skip was accepted alongside an environment-conditional section")

    # retired cases: complete, and never also a skip
    good_ret = {"case_id": "Z1", "validator": "v.py", "suite_key": "v", "title": "t",
                "retired_on": "2026-07-31", "retired_by": "A Human",
                "retired_by_decision": "d", "assurance_role_replaced_by": "Z2",
                "historical_evidence_preserved_at": ["somewhere"],
                "why_it_is_retired_and_not_skipped": "because the claim is no longer true"}
    if validate_inventory({"schema_type": "expected_skip_inventory", "expected_skips": [],
                           "retired_cases": [good_ret]}):
        probs.append("a well-formed retirement was rejected")
    if not any("quietly deleted" in e for e in validate_inventory(
            {"schema_type": "expected_skip_inventory", "expected_skips": [],
             "retired_cases": [{k: v for k, v in good_ret.items()
                                if k != "assurance_role_replaced_by"}]})):
        probs.append("a retirement naming no replacement was accepted")
    if not any("BOTH retired and listed" in e for e in validate_inventory(
            {"schema_type": "expected_skip_inventory",
             "expected_skips": [dict(inv["expected_skips"][0], case_id="Z1")],
             "retired_cases": [good_ret]})):
        probs.append("a case that was both retired AND an expected skip was accepted")

    # the SHIPPED inventory must itself be well formed
    probs.extend(validate_inventory(load_inventory()))
    return probs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--inventory", default=INVENTORY)
    a = ap.parse_args(argv)
    print(CHECK_ID)
    errs = self_test() if a.self_test else validate_inventory(load_inventory(a.inventory))
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
