#!/usr/bin/env python3
"""check_handbook_freshness — scoped drift detection for the Handbook.

A curated Handbook entry explains what a piece of the harness does NOW. When a source the entry
depends on changes, the explanation may no longer be true — but nothing about the source change
touches the Handbook, so the stale entry keeps looking current. This tool closes that gap the way
the harness closes every other trust-for-evidence gap: with a recorded basis and a re-derivation.

Each curated entry in `handbook/reference/handbook.entries.yml` declares its `source_locators`.
`build_handbook_reference.py --capture` records, in `handbook/reference/source-basis.yml`, the
sha256 of every one of those sources CAPTURED AS THE ENTRY'S SOURCE BASIS. This tool recomputes
those digests from the LIVE tree and compares. An entry whose sources are byte-identical to its
captured basis is `current`; an entry any of whose sources drifted — or that has no captured basis —
is `review_required`, and the drifted sources are named. (The Handbook's basis is agent-extracted and
adversarially verified; no human review is recorded, and `review_required` marks that review is now
DUE, never that review has been done.)

The detection is SCOPED: a change to a source invalidates ONLY the entries that declared it, not the
whole Handbook. It NEVER rewrites the curated prose — flipping an entry to `review_required` marks
that the entry should be re-read and its basis re-captured, the opposite of silently regenerating text.

READ-ONLY. It writes nothing. Exit 0 when every entry is current; exit 1 when any entry needs review
(so it can gate a commit or CI step). `--self-test` proves the scoping property against a synthetic
world and touches no repository file.
"""
import argparse
import hashlib
import os
import sys

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.stderr.write("PyYAML is required (the harness uses it throughout).\n")
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
HANDBOOK = os.path.dirname(HERE)
ROOT = os.path.dirname(HANDBOOK)

ENTRIES = os.path.join(HANDBOOK, "reference", "handbook.entries.yml")
SOURCE_BASIS = os.path.join(HANDBOOK, "reference", "source-basis.yml")

CURRENT = "current"
REVIEW = "review_required"


def rp(rel):
    return os.path.join(ROOT, *rel.split("/"))


def _file_digest(p):
    """SHA-256 of one file's content, line-ending-NORMALIZED for text; binary (has NUL) hashed raw.

    Mirrors build_handbook_reference.py exactly. Normalizing LF<->CRLF keeps the comparison stable
    across checkouts and a `git archive` cold export (where autocrlf may produce CRLF), so a pure
    line-ending flip is not reported as source drift.
    """
    with open(p, "rb") as f:
        b = f.read()
    if b"\x00" not in b:
        b = b.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(b).hexdigest()


def sha256_file(rel):
    """Digest a source locator (file or fixture directory), line-ending-normalized; None if missing."""
    p = rp(rel)
    if os.path.isfile(p):
        return _file_digest(p)
    if os.path.isdir(p):
        h = hashlib.sha256()
        members = []
        for dirpath, dirnames, filenames in os.walk(p):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in filenames:
                fp = os.path.join(dirpath, fn)
                members.append((os.path.relpath(fp, p).replace(os.sep, "/"), _file_digest(fp)))
        for relpath, digest in sorted(members):
            h.update(("%s\0%s\n" % (relpath, digest)).encode("utf-8"))
        return h.hexdigest()
    return None


def compute_freshness(current_by_entry, baseline_by_entry):
    """PURE freshness core (also driven by --self-test).

    current_by_entry:  {entry_id: {source_path: sha_now_or_None}}
    baseline_by_entry: {entry_id: {source_path: sha_at_capture}}
    Returns {entry_id: {"state": current|review_required, "reasons": [...]}}.
    """
    verdicts = {}
    for eid, current in current_by_entry.items():
        baseline = baseline_by_entry.get(eid)
        reasons = []
        if baseline is None:
            verdicts[eid] = {"state": REVIEW, "reasons": ["no captured source basis for this entry"]}
            continue
        added = sorted(set(current) - set(baseline))
        removed = sorted(set(baseline) - set(current))
        for p in added:
            reasons.append("source added since basis capture: %s" % p)
        for p in removed:
            reasons.append("source removed since basis capture: %s" % p)
        for p in sorted(set(current) & set(baseline)):
            now = current[p]
            if now is None:
                reasons.append("source no longer present: %s" % p)
            elif now != baseline[p]:
                reasons.append("source changed since basis capture: %s" % p)
        verdicts[eid] = {"state": REVIEW if reasons else CURRENT, "reasons": reasons}
    for eid in baseline_by_entry:
        if eid not in current_by_entry:
            verdicts[eid] = {"state": REVIEW, "reasons": ["entry no longer declared but present in source basis"]}
    return verdicts


def load_yaml(path):
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def live_and_baseline():
    data = load_yaml(ENTRIES)
    if data is None:
        sys.stderr.write("missing %s\n" % ENTRIES)
        sys.exit(2)
    base = load_yaml(SOURCE_BASIS)
    entries = {e["id"]: e for e in (data.get("entries") or []) if e.get("id")}
    current_by_entry = {}
    titles = {}
    for eid, e in entries.items():
        titles[eid] = e.get("title", "")
        current_by_entry[eid] = {rel: sha256_file(rel) for rel in (e.get("source_locators") or [])}
    baseline_by_entry = {}
    if base is not None:
        for e in (base.get("entries") or []):
            baseline_by_entry[e["id"]] = {row["path"]: row["sha256"] for row in (e.get("per_source") or [])}
    basis_commit = (base or {}).get("basis_commit", "none")
    return current_by_entry, baseline_by_entry, titles, basis_commit


def run_report(quiet=False):
    current_by_entry, baseline_by_entry, titles, basis_commit = live_and_baseline()
    verdicts = compute_freshness(current_by_entry, baseline_by_entry)
    print("=== handbook freshness (scoped drift detection, read-only) ===")
    print("source basis captured at commit: %s" % basis_commit)
    stale = [eid for eid, v in verdicts.items() if v["state"] != CURRENT]
    for eid in sorted(verdicts):
        v = verdicts[eid]
        mark = "OK   " if v["state"] == CURRENT else "STALE"
        print("  %s %-28s %s" % (mark, eid, v["state"]))
        if not quiet:
            for reason in v["reasons"]:
                print("        - %s" % reason)
    print("=== summary ===")
    print("  %d entr(y/ies): %d current, %d review_required" %
          (len(verdicts), len(verdicts) - len(stale), len(stale)))
    print("RESULT: %d review_required" % len(stale))
    print("VERDICT: %s" % ("OK (every entry current against its captured source basis)" if not stale
                           else "REVIEW REQUIRED (drifted sources named above)"))
    return 1 if stale else 0


def self_test():
    """Prove the scoping property against a synthetic world; touch no repository file."""
    fails = []

    def check(name, cond):
        print("  %-58s %s" % (name, "PASS" if cond else "FAIL"))
        if not cond:
            fails.append(name)

    # A depends on s1,s2 ; B depends on s2,s3 ; C depends on s4.
    baseline = {
        "A": {"s1": "aa", "s2": "bb"},
        "B": {"s2": "bb", "s3": "cc"},
        "C": {"s4": "dd"},
    }
    # 1. Unchanged tree -> everything current (no false positives).
    v = compute_freshness({k: dict(v) for k, v in baseline.items()}, baseline)
    check("unchanged tree: all current",
          all(v[k]["state"] == CURRENT for k in ("A", "B", "C")))

    # 2. Change s2 -> exactly the entries that DECLARED s2 (A and B) flip; C untouched.
    changed = {k: dict(v) for k, v in baseline.items()}
    changed["A"]["s2"] = "ZZ"
    changed["B"]["s2"] = "ZZ"
    v = compute_freshness(changed, baseline)
    check("change s2: A review_required", v["A"]["state"] == REVIEW)
    check("change s2: B review_required", v["B"]["state"] == REVIEW)
    check("change s2: C stays current (scoped, not global)", v["C"]["state"] == CURRENT)

    # 3. A source that changes to the SAME bytes is not drift (digest-based, not mtime).
    v = compute_freshness({k: dict(v) for k, v in baseline.items()}, baseline)
    check("byte-identical: no false positive", v["A"]["state"] == CURRENT)

    # 4. A brand-new entry with no captured basis is review_required, not silently current.
    with_new = {k: dict(v) for k, v in baseline.items()}
    with_new["D"] = {"s5": "ee"}
    v = compute_freshness(with_new, baseline)
    check("new entry with no captured basis: review_required", v["D"]["state"] == REVIEW)

    # 5. A vanished source flips only its own entry.
    gone = {k: dict(v) for k, v in baseline.items()}
    gone["C"]["s4"] = None
    v = compute_freshness(gone, baseline)
    check("removed source bytes: C review_required", v["C"]["state"] == REVIEW)
    check("removed source bytes: A stays current", v["A"]["state"] == CURRENT)

    print("RESULT: %d FAILURE" % len(fails))
    print("VERDICT: %s" % ("OK (scoped freshness proven)" if not fails else "FAIL"))
    return 1 if fails else 0


def main(argv):
    ap = argparse.ArgumentParser(description="Detect Handbook entries whose sources drifted since review (read-only).")
    ap.add_argument("--self-test", action="store_true", help="prove the scoping property on a synthetic world; write nothing")
    ap.add_argument("--quiet", action="store_true", help="one line per entry, no per-source reasons")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    return run_report(quiet=a.quiet)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
