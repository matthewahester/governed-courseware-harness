#!/usr/bin/env python3
"""Read-only structural check of a run report (markdown). Verifies the six required separated sections are
present, each exactly once. Evidence, not certification. Exit 0 = clean. Writes nothing."""
import re
import sys

REQUIRED = ["Run identity", "Changed files", "Unresolved issues", "Warnings", "Gates",
            "Human-reserved decisions"]


def validate(path):
    errs = []
    text = open(path, encoding="utf-8").read()
    headers = [h.strip() for h in re.findall(r"^#{1,6}\s+(.*?)\s*$", text, re.M)]
    for r in REQUIRED:
        n = headers.count(r)
        if n == 0:
            errs.append("missing required section: %s" % r)
        elif n > 1:
            errs.append("duplicated section (separation broken): %s" % r)
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True)
    a = ap.parse_args(argv)
    errs = validate(a.path)
    print("check:run_report_structure -- %s" % a.path)
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
