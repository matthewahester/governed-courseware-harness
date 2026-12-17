#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only check of INSTRUCTOR-COMPANION separation (Tranche 5C2a). Evidence, not
authority. Exit 0 = clean. Writes nothing; executes nothing; inspects NO real content (synthetic fixtures only).

The instructor-only companion is SEPARATELY inventoried and may NEVER be merged into the student package. This
check reconciles a declared companion and fails closed on: assembly without its named
`instructor_companion_assembly` operation grant; a companion that is not separately inventoried; a companion
included in / listed inside the student package; a companion on a public/render/export surface; and mixed
student-facing + instructor-only ownership. It certifies no correctness and grants no release.

Self-tests over examples/secure_delivery_fixtures/ (schema_type: instructor_companion_case).
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import extract_member_paths, on_public_render_surface  # noqa: E402  the SHARED boundary core

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "secure_delivery_fixtures")
CHECK_KEY = "instructor_companion_separation"
SCHEMA = "instructor_companion_case"
REQUIRED_OP = "instructor_companion_assembly"


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _truthy(v):
    return v is True or _s(v).lower() in ("true", "yes", "1")


def validate(d):
    errs = []
    grant = d.get("operation_grant") or {}
    gop = _s(grant.get("operation")).lower()

    # (1) companion assembly requires its named grant
    if gop != REQUIRED_OP:
        errs.append("instructor-companion assembly without its named %s grant (grant operation %r)" % (REQUIRED_OP, grant.get("operation")))

    # (2) PRIVATE boundary — off every public/render/export surface, and never embedded in the student package
    surf = _s(d.get("surface")).lower()
    if surf and surf != "private":
        errs.append("instructor companion on a non-private surface %r — it is PRIVATE instructor-only material" % d.get("surface"))
    for pth in (d.get("paths") or []):
        if on_public_render_surface(pth):
            errs.append("instructor companion on a public/render/export surface: %r" % pth)

    # (3) separately inventoried — normalize BOTH inventories through the shared extractor so a ./ or //
    # spelling cannot evade the overlap, and fail closed on an entry with no recognized path key.
    companion, c_unrec = extract_member_paths(d.get("companion_inventory"))
    student, s_unrec = extract_member_paths(d.get("student_package_inventory"))
    if c_unrec or s_unrec:
        errs.append("an inventory entry has no recognized path key (path/ref/artifact/member/file) — fail closed "
                    "(a silently dropped entry could hide a companion member merged into the student package)")
    if not companion:
        errs.append("the instructor companion is not separately inventoried (companion_inventory is empty) — it must be its own inventory")

    # (4) never merged into the student package
    if _truthy(d.get("included_in_student_package")):
        errs.append("the instructor companion is included in the student package (included_in_student_package) — it may never be merged into the student package")
    overlap = sorted(set(companion) & set(student))
    if overlap:
        errs.append("instructor companion member(s) %s listed inside the student package inventory — the companion may never be merged into the student package" % overlap)

    # (5) single instructor-only ownership (never mixed)
    own = d.get("ownership")
    owners = own if isinstance(own, list) else [own]
    owners = [_s(o).lower() for o in owners if _s(o)]
    if "mixed" in owners or any("student" in o for o in owners):
        errs.append("mixed student-facing and instructor-only ownership in one artifact (ownership=%r) — the companion is instructor-only" % own)
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no instructor_companion_case fixtures"]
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
    print("check:instructor_companion_separation (separately inventoried; never merged into the student package)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
