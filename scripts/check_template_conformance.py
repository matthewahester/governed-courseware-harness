#!/usr/bin/env python3
"""Read-only template-conformance reconciliation: does a public course page conform to its selected
page-anatomy expectation (each required section at its expected heading level)? Evidence, not
certification. Exit 0 = conformant; exit 1 = non-conformant. Writes nothing."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402
from polish_engine import conformance  # noqa: E402


def run(page_path, expectation_path):
    expectation = yaml.safe_load(open(expectation_path, encoding="utf-8"))
    text = open(page_path, encoding="utf-8").read()
    return conformance(text, expectation)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", required=True)
    ap.add_argument("--expectation", required=True)
    a = ap.parse_args(argv)
    res = run(a.page, a.expectation)
    print("check:template_conformance -- %s" % a.page)
    if res["conformant"]:
        print("  conformant")
        print("RESULT: 0 ERROR")
        return 0
    for f in res["findings"]:
        print("  non-conformant:", f)
    print("RESULT: %d ERROR" % len(res["findings"]))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
