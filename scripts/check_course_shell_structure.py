#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURAL check of the public course shell, navigation, and public
syllabus stub. Evidence, not certification. Exit 0 = clean. Writes nothing. Structure/layout only — it
authorizes no promotion, seals no syllabus, and certifies no course quality.

Shell: a website-type _quarto config with a navbar + a floating sidebar, at least one content-spine page, a
declared site_role, and a render allow-list that EXCLUDES every private sibling. Navigation: a navbar +
sidebar whose targets are all public-safe (no private/LMS-only target). Syllabus: a summary that carries the
LMS-authoritative note and NEVER claims to be sealed or release-authorized (sealing/release are
human-reserved). With no args it self-tests over examples/authoring_fixtures/.
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import path_leaks  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
CHECK_KEY = "course_shell_structure"
SITE_ROLES = {"public_shell", "public_course_companion", "diagnostic_chunk", "public_notes", "complete_course_material"}
SCHEMAS = {"course_site_shell", "course_navigation", "public_syllabus_stub"}


def _has_private_path(s):
    return path_leaks(s)


def validate_shell(d):
    errs = []
    cfg = d.get("quarto_project_config") or {}
    if cfg.get("project_type") != "website":
        errs.append("shell _quarto project_type must be 'website'")
    if not cfg.get("navbar"):
        errs.append("shell is missing a navbar (required shell/navigation structure)")
    if not cfg.get("sidebar"):
        errs.append("shell is missing a floating sidebar (required shell/navigation structure)")
    if not (d.get("content_spine_pages") or []):
        errs.append("shell has no content-spine page")
    if d.get("site_role_declared") not in SITE_ROLES:
        errs.append("shell site_role_declared %r not in the site-role enum" % d.get("site_role_declared"))
    for entry in (d.get("render_allow_list") or []):
        if _has_private_path(entry):
            errs.append("render allow-list includes a private path (stop-and-flag leak): %r" % entry)
    return errs


def validate_nav(d):
    errs = []
    if not d.get("navbar"):
        errs.append("navigation is missing a navbar")
    if not d.get("sidebar"):
        errs.append("navigation is missing a sidebar")
    for t in (d.get("nav_targets") or []):
        if _has_private_path(t):
            errs.append("navigation target points to a private/LMS-only surface: %r" % t)
    return errs


def validate_syllabus(d):
    errs = []
    if not d.get("lms_authoritative_note"):
        errs.append("public syllabus must carry the LMS-authoritative note")
    if d.get("sealed_status") not in ("summary_only", "sealed_public"):
        errs.append("public syllabus sealed_status must be summary_only | sealed_public")
    if d.get("sealed_status") == "sealed_public":
        errs.append("public syllabus stub claims sealed_public — sealing is human-reserved; a stub is summary_only")
    if d.get("release_authorized"):
        errs.append("public syllabus stub claims release_authorized — release is human-reserved")
    return errs


def validate(d):
    st = (d or {}).get("schema_type")
    if st == "course_site_shell":
        return validate_shell(d)
    if st == "course_navigation":
        return validate_nav(d)
    if st == "public_syllabus_stub":
        return validate_syllabus(d)
    return []


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") in SCHEMAS]
    if not fx:
        return ["self-test found no shell/nav/syllabus fixtures"]
    for p in fx:
        d = _load(p)
        found = validate(d)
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
    print("check:course_shell_structure")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
