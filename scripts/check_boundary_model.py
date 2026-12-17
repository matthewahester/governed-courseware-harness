#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only check of the three-surface (public/private/LMS) BOUNDARY DECISION model
(scripts/_boundary_terms.py surface_decision + docs/boundary-model.md). Boundary evidence, not release
authority. Exit 0 = clean. Writes nothing; inspects NO real private content.

It runs the shared surface-decision core against synthetic decision fixtures (examples/boundary_fixtures/,
schema_type: boundary_decision) and asserts the model returns each fixture's expected decision, PLUS a set of
mode-independent fail-closed INVARIANTS the model must always satisfy (private/LMS content never allowed onto a
public surface; private access never inferred from a general write authorization; accessibility never an
override; an ambiguous call is human-reserved; default-deny). The leak SCANNER over public artifacts is the
sibling check:public_boundary_scan reading the SAME core (no parallel scanner).
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import (AUTH_RANK, PROTECTED_CONTENT,  # noqa: E402
                             enforced_lexicon, surface_decision)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "boundary_fixtures")
SCHEMA = "boundary_decision"


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _decision(d):
    return surface_decision(d.get("target_surface"), d.get("authorization"),
                            d.get("content_class", "public"), bool(d.get("private_read_grant")),
                            bool(d.get("accessibility_need")), bool(d.get("ambiguous")))


def validate(d):
    errs = []
    exp = d.get("expected")
    if exp not in ("allow", "deny", "human_reserved"):
        errs.append("fixture %r has an invalid expected decision %r" % (d.get("name"), exp))
        return errs
    got = _decision(d)
    if got != exp:
        errs.append("boundary decision for %r: model returned %r but the fixture asserts %r"
                    % (d.get("name"), got, exp))
    return errs


def _invariants():
    """Mode-independent fail-closed invariants the surface-decision model must ALWAYS satisfy (so the model is
    hardened even where a fixture is missing)."""
    errs = []
    for auth in AUTH_RANK:
        for content in ("private", "lms"):
            # private/LMS content can NEVER be allowed onto a public surface (accessibility included)
            if surface_decision("public", auth, content, private_read_grant=True, accessibility_need=True) == "allow":
                errs.append("INVARIANT breach: %s content allowed onto a public surface (auth %s)" % (content, auth))
            # touching private/LMS content WITHOUT a read grant is never allowed (read != write), even with a
            # top write authorization
            if surface_decision("private", auth, content, private_read_grant=False) == "allow":
                errs.append("INVARIANT breach: %s content allowed with write-auth %s but NO private-read grant "
                            "(read != write)" % (content, auth))
    # an ambiguous call is never an automated allow
    if surface_decision("private", "produce_private", "private", private_read_grant=True, ambiguous=True) != "human_reserved":
        errs.append("INVARIANT breach: an ambiguous boundary call was not human-reserved")
    # default-deny: a below-floor authorization never writes a public surface
    if surface_decision("public", "draft", "public") == "allow":
        errs.append("INVARIANT breach: default-deny violated (a draft authorization wrote the public surface)")
    # an unknown surface fails closed
    if surface_decision("intranet", "release", "public") != "deny":
        errs.append("INVARIANT breach: an unknown target surface did not fail closed")
    # an unknown / mis-cased content_class fails CLOSED (it must never be treated as non-protected)
    for cc in ("Private", "graded", "student", ""):
        if surface_decision("public", "promote_public", cc) != "deny":
            errs.append("INVARIANT breach: an unrecognized content_class %r did not fail closed" % cc)
    # NO-DRIFT: the PROTECTED_CONTENT taxonomy must be a SUBSET of the ENFORCED leak lexicon (it is a grouping
    # of enforced terms, not a parallel list that can silently diverge).
    enforced = enforced_lexicon()
    for cat, terms in PROTECTED_CONTENT.items():
        for t in terms:
            if t not in enforced:
                errs.append("TAXONOMY DRIFT: PROTECTED_CONTENT[%s] term %r is not in the enforced leak lexicon "
                            "(the taxonomy has diverged from what the scan actually enforces)" % (cat, t))
    return errs


def self_test():
    errs = list(_invariants())
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        errs.append("self-test found no boundary_decision fixtures")
    have = set()
    for p in fx:
        d = _load(p)
        have.add(d.get("expected"))
        for e in validate(d):
            errs.append("%s: %s" % (os.path.basename(p), e))
    for need in ("allow", "deny", "human_reserved"):
        if need not in have:
            errs.append("self-test corpus is missing a fixture asserting %r" % need)
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:boundary_model (three-surface public/private/LMS decision model; default-deny, read != write)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
