#!/usr/bin/env python3
"""Read-only structural + authority-safety check of template-profile records and a template-profile
selection. Template profiles may shape public or private artifacts but never contain protected item content
or override governance. Evidence, not certification. Exit 0 = clean. Writes nothing. With no args it
validates every template profile under template_profiles/."""
import glob
import os
import sys

import yaml

PROTECTED = {"boundary", "release", "correctness", "source", "security"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import PRIVATE_FIELDS  # noqa: E402
# A template shapes an artifact only on its declared public/private surface; it may NEVER carry private item
# content. PRIVATE_FIELDS are forbidden mapping KEYS anywhere in a profile; a boundary_note naming "keys" in
# its VALUE to prohibit them stays prose and safe.


def _scan_private(node, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() in PRIVATE_FIELDS:
                hits.append(path + str(k))
            hits += _scan_private(v, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _scan_private(v, path)
    return hits


def validate_profile(path):
    errs = []
    b = os.path.basename(path)
    d = yaml.safe_load(open(path, encoding="utf-8"))
    for f in ("template_kind", "version", "surface", "lifecycle"):
        if not d.get(f):
            errs.append("%s: missing %s" % (b, f))
    if d.get("overrides_controls") is not False:
        errs.append("%s: not authority-safe (overrides_controls must be false)" % b)
    dno = set(d.get("does_not_override") or [])
    if not PROTECTED.issubset(dno):
        errs.append("%s: does_not_override missing %s" % (b, sorted(PROTECTED - dno)))
    priv = sorted(set(_scan_private(d)))
    if priv:
        errs.append("%s: template profile carries private item-content field(s): %s" % (b, priv))
    # an assessment_pdf_style describes PRIVATE assessment page design — it must be a private surface (the ecology
    # kind assessment_layout is public; page design is not). Binds the kind->surface invariant structurally.
    if str(d.get("template_kind")).lower() == "assessment_pdf_style" and str(d.get("surface")).lower() != "private":
        errs.append("%s: assessment_pdf_style is a PRIVATE page design; surface must be private (found %r)" % (b, d.get("surface")))
    return errs


def validate_selection(path):
    errs = []
    d = yaml.safe_load(open(path, encoding="utf-8"))
    sel = d.get("template_profile_selection") or []
    kinds = []
    for e in sel:
        for f in ("template_profile", "expected_kind", "expected_surface"):
            if not e.get(f):
                errs.append("selection entry missing %s" % f)
        kinds.append(e.get("expected_kind"))
    dup = sorted({k for k in kinds if kinds.count(k) > 1})
    if dup:
        errs.append("selection has duplicate template kinds: %s" % dup)
    return errs


def self_test():
    errs = []
    for p in glob.glob(os.path.join(ROOT, "template_profiles", "**", "*.yml"), recursive=True):
        e = validate_profile(p)
        if e:
            errs.append("clean template profile rejected: %s" % e)
    bad = glob.glob(os.path.join(ROOT, "examples", "template_profile_fixtures", "*.yml"))
    if not bad:
        errs.append("self-test found no template_profile bad fixtures")
    for p in bad:
        if not validate_profile(p):
            errs.append("bad template-profile fixture %s was NOT rejected" % os.path.basename(p))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile")
    ap.add_argument("--selection")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif not a.profile and not a.selection:
        for p in glob.glob(os.path.join(ROOT, "template_profiles", "**", "*.yml"), recursive=True):
            errs += validate_profile(p)
    if a.profile:
        errs += validate_profile(a.profile)
    if a.selection:
        errs += validate_selection(a.selection)
    print("check:template_profile_structure")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
