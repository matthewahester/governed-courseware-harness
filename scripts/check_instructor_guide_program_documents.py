#!/usr/bin/env python3
"""check:instructor_guide_program_documents — the child documents, bound by digest.

CANDIDATE checker of the Instructor Guide Program kernel v0.1 (operating-session proposal,
mission CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001). Validates one program documents manifest
against contract:instructor_guide_program_documents: the closed grammar, the program plan digest
shape, per-entry week/path/sha256/child_plan_digest with lexical path safety, unique weeks, and
a non-empty entry list. Document CONTENT is the weekly document check's jurisdiction, per child;
coverage against the approved produce set is the program kernel's seam, where the resolved plan
is in hand. Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import copy
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CHECK_ID = "check:instructor_guide_program_documents"
SCHEMA = "instructor_guide_program_documents"
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
MANIFEST_KEYS = ("schema_type", "program_plan_digest", "entries")
ENTRY_KEYS = ("week", "path", "sha256", "child_plan_digest")


def _rel_path_problem(rel, what):
    raw = str(rel or "")
    if not raw.strip():
        return "%s names no path" % what
    if "\\" in raw:
        return "%s %r carries a backslash; declared paths are forward-slash relative" % (what, raw)
    if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        return "%s %r is absolute; declared paths are relative to the session input root" % (what, raw)
    if any(seg in ("", ".", "..") for seg in raw.split("/")):
        return "%s %r traverses or carries an empty segment" % (what, raw)
    return None


def validate_record(d):
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(d, dict):
        return ["the documents manifest is not a mapping"]
    for k in d:
        if str(k) not in MANIFEST_KEYS and str(k) != "expect_error_contains":
            err("carries unknown field %r; the grammar is closed" % k)
    if d.get("schema_type") != SCHEMA:
        err("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    if not SHA256_RX.match(str(d.get("program_plan_digest") or "")):
        err("program_plan_digest must be 64 lowercase hex (found %r)"
            % d.get("program_plan_digest"))
    entries = d.get("entries")
    if not isinstance(entries, list) or not entries:
        err("entries must be a non-empty list — a documents manifest that binds nothing binds "
            "nothing")
        return errs
    seen = set()
    for i, e in enumerate(entries):
        where = "documents entry %d" % (i + 1)
        if not isinstance(e, dict):
            err("%s is not a mapping" % where)
            continue
        for k in e:
            if str(k) not in ENTRY_KEYS:
                err("%s carries unknown field %r; the grammar is closed" % (where, k))
        wk = e.get("week")
        if not isinstance(wk, int) or isinstance(wk, bool) or wk < 1:
            err("%s week must be a positive integer" % where)
        elif wk in seen:
            err("%s repeats week %d — one document per produce week, exactly" % (where, wk))
        else:
            seen.add(wk)
        p = _rel_path_problem(e.get("path"), "%s path" % where)
        if p:
            err(p)
        for k in ("sha256", "child_plan_digest"):
            if not SHA256_RX.match(str(e.get(k) or "")):
                err("%s %s must be 64 lowercase hex (found %r)" % (where, k, e.get(k)))
    return errs


def validate_path(path):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable manifest: %s" % e]
    return validate_record(d)


def _clean_fixture():
    return {"schema_type": SCHEMA, "program_plan_digest": "a" * 64,
            "entries": [
                {"week": 2, "path": "guide_document.week02.yml", "sha256": "b" * 64,
                 "child_plan_digest": "c" * 64},
                {"week": 5, "path": "guide_document.week05.yml", "sha256": "d" * 64,
                 "child_plan_digest": "e" * 64}]}


def self_test():
    errs = []
    clean = _clean_fixture()
    found = validate_record(clean)
    if found:
        errs.append("clean in-memory manifest rejected: %s" % found)
    mutations = {
        "duplicate week": lambda d: d["entries"].append(dict(d["entries"][0])),
        "traversal path": lambda d: d["entries"][0].update({"path": "../doc.yml"}),
        "absolute path": lambda d: d["entries"][0].update({"path": "D:/doc.yml"}),
        "backslash path": lambda d: d["entries"][0].update({"path": "docs\\doc.yml"}),
        "bad digest": lambda d: d["entries"][0].update({"sha256": "xyz"}),
        "bad child digest": lambda d: d["entries"][0].update({"child_plan_digest": ""}),
        "unknown manifest key": lambda d: d.update({"notes": "extra"}),
        "unknown entry key": lambda d: d["entries"][0].update({"theme": "extra"}),
        "empty entries": lambda d: d.update({"entries": []}),
        "zero week": lambda d: d["entries"][0].update({"week": 0}),
        "bad program digest": lambda d: d.update({"program_plan_digest": "nope"}),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(clean)
        mutate(m)
        if not validate_record(m):
            errs.append("mutation not caught: %s" % name)
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="an instructor_guide_program_documents YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_instructor_guide_program_documents self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
