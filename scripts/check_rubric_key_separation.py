#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only check of KEY vs RUBRIC separation + rubric authorization. Evidence, not
authority. Exit 0 = clean. Writes nothing; executes nothing.

A KEY candidate carries answer ASSERTIONS + verification links ONLY (no rubric criteria/scoring). A RUBRIC
candidate carries CRITERIA + SCORING ONLY (no answer assertions) and requires the rubric_scoring operation
grant. Verification EVIDENCE does not establish rubric quality or pedagogical acceptance; rubric acceptance and
the correctness sign-off are HUMAN-RESERVED (never passed_automated).

Self-tests over examples/verification_fixtures/ (schema_type: rubric_key_case).
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import on_public_render_surface  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "verification_fixtures")
CHECK_KEY = "rubric_key_separation"
SCHEMA = "rubric_key_case"

RUBRIC_FIELDS = ("criteria", "scoring", "points", "point_values", "thresholds", "scoring_thresholds", "rubric", "weights")
KEY_FIELDS = ("assertions", "answer_assertions", "asserted_key_values", "key_values", "answer_key")
SIGNOFF_FORBIDDEN = ("passed_automated", "auto_accepted", "automated")
# CLOSED allowlists mirroring the sibling check_verification_record_integrity (SIGNOFF_OK): acceptance is
# human-reserved, so any label outside the contract's enumerated values fails closed (a denylist alone lets a
# verification-derived label like accepted_via_verification_record slip through).
KEY_ACCEPTANCE_OK = {"ready_for_human_review", "passed_by_human", "blocked"}
RUBRIC_ACCEPTANCE_OK = {"ready_for_human_review", "human_accepted", "blocked"}


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _present(v):
    return v not in (None, "", [], {})


def _truthy(v):
    return v is True or _s(v).lower() in ("true", "yes", "1")


def _boundary_errs(d, label):
    errs = []
    if _s(d.get("surface")) and _s(d.get("surface")).lower() != "private":
        errs.append("%s on a non-private surface %r — key/rubric candidates are PRIVATE" % (label, d.get("surface")))
    for pth in (d.get("paths") or []):
        if on_public_render_surface(pth):
            errs.append("%s on a public/render/export surface: %r" % (label, pth))
    return errs


def validate(d):
    errs = []
    kind = _s(d.get("artifact_kind")).lower()
    grant = d.get("operation_grant") or {}
    gop = _s(grant.get("operation")).lower()
    acc = _s(d.get("acceptance_status")).lower()

    if kind == "key_candidate":
        if not _present(d.get("assertions")):
            errs.append("key candidate carries no answer assertions (a key candidate holds answer assertions + verification links)")
        for f in RUBRIC_FIELDS:
            if _present(d.get(f)):
                errs.append("key candidate carries RUBRIC criteria/scoring (field %s) — a key holds answer assertions ONLY; rubric/scoring is a separate candidate" % f)
        if gop and gop != "keying":
            errs.append("key candidate authored under a %r grant (a key candidate requires the keying operation grant)" % gop)
    elif kind == "rubric_candidate":
        if not (_present(d.get("criteria")) or _present(d.get("scoring"))):
            errs.append("rubric candidate carries no criteria/scoring (a rubric candidate holds criteria + scoring structure)")
        for f in KEY_FIELDS:
            if _present(d.get(f)):
                errs.append("rubric candidate carries ANSWER assertions (field %s) — a rubric holds criteria/scoring ONLY; answers are a key candidate" % f)
        # rubric criteria/scoring require the rubric_scoring operation grant
        if (_present(d.get("criteria")) or _present(d.get("scoring"))) and gop != "rubric_scoring":
            errs.append("rubric criteria/points/thresholds authored WITHOUT the rubric_scoring operation grant (grant operation %r)" % (grant.get("operation")))
        # verification evidence does NOT establish rubric quality/acceptance
        if _truthy(d.get("verification_establishes_acceptance")) or _truthy(d.get("accepted_by_verification")):
            errs.append("a verification result is treated as rubric acceptance — verification evidence does NOT establish rubric quality or pedagogical acceptance (human-reserved)")
    else:
        errs.append("unknown artifact_kind %r (key_candidate | rubric_candidate)" % d.get("artifact_kind"))

    # acceptance / correctness is human-reserved — never automated (explicit automated tokens)
    if any(tok in acc for tok in SIGNOFF_FORBIDDEN):
        errs.append("acceptance_status %r fabricates a human-reserved decision as automated — rubric acceptance / correctness sign-off is HUMAN-RESERVED" % d.get("acceptance_status"))
    # ... AND a CLOSED allowlist: a non-enumerated acceptance label (machine_accepted, accepted_via_verification*)
    # is refused — verification-derived / automated acceptance may not masquerade as human acceptance.
    allowed = (RUBRIC_ACCEPTANCE_OK if kind == "rubric_candidate"
               else KEY_ACCEPTANCE_OK if kind == "key_candidate"
               else KEY_ACCEPTANCE_OK | RUBRIC_ACCEPTANCE_OK)
    if acc and acc not in allowed and not any(tok in acc for tok in SIGNOFF_FORBIDDEN):
        errs.append("acceptance_status %r is not an enumerated human-reserved status %s — acceptance is "
                    "human-reserved (never automated or verification-derived)" % (d.get("acceptance_status"), sorted(allowed)))
    errs += _boundary_errs(d, "%s" % (kind or "candidate"))
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no rubric_key_case fixtures"]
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
    print("check:rubric_key_separation (key vs rubric separation; rubric authorization; acceptance human-reserved)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
