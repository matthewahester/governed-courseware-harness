#!/usr/bin/env python3
"""curriculum-agent-v3 — EXPLICIT migration-provenance audit tool (R1). NON-RUNTIME. Read-only. Writes nothing.

This is NOT a registered check and is NOT part of normal v3 validation. Bootstrap / cold-root / Proof 1 /
semantic-coverage validation must NEVER need the frozen v2 root; THIS command is the only place v3 tooling
consults it, and only when a human explicitly runs it to audit migration provenance.

It verifies that migration/retained-obligation-inventory.v2.yml's recorded frozen-v2 blob hashes still match the
frozen source at commit 8036db0 (tag v2-frozen-baseline):
  * locate/accept a frozen-v2 git repository (default: the sibling ../curriculum-agent-v2);
  * verify it is at / contains commit 8036db0, and (where available) that tag v2-frozen-baseline resolves to it;
  * for every inventory v2_object, compare its recorded source_hash to the real blob hash at 8036db0;
  * report MISSING (path not present at the commit), CHANGED (hash mismatch — incl. a hash copied from another
    object), DUPLICATE (one recorded hash reused across distinct paths), and UNVERIFIED objects.
Exit 0 = every object verified; exit 1 = one or more issues; exit 2 = the frozen root / commit could not be used.
"""
import argparse
import os
import subprocess
import sys

try:
    import yaml
except ImportError:
    sys.stderr.write("ERROR: PyYAML is required\n")
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FROZEN_COMMIT = "8036db0"
FROZEN_TAG = "v2-frozen-baseline"


def git(v2, *args):
    return subprocess.run(["git", "-C", v2, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")  # git writes UTF-8


def locate_v2(explicit):
    candidates = []
    if explicit:
        candidates.append(explicit)
    candidates.append(os.path.abspath(os.path.join(ROOT, os.pardir, "curriculum-agent-v2")))
    for c in candidates:
        if c and os.path.isdir(os.path.join(c, ".git")):
            return c
    return None


def main(argv):
    ap = argparse.ArgumentParser(description="Verify the retained-obligation inventory's frozen-v2 blob hashes (non-runtime provenance audit).")
    ap.add_argument("--v2-root", help="path to the frozen curriculum-agent-v2 git repo (default: sibling ../curriculum-agent-v2)")
    ap.add_argument("--inventory", default="migration/retained-obligation-inventory.v2.yml")
    a = ap.parse_args(argv)

    v2 = locate_v2(a.v2_root)
    if not v2:
        print("UNUSABLE: could not locate a frozen curriculum-agent-v2 git repo (pass --v2-root). This tool is the")
        print("          ONLY v3 command that consults v2; normal validation does not need it.")
        return 2
    # frozen commit must exist / be contained
    if git(v2, "cat-file", "-e", "%s^{commit}" % FROZEN_COMMIT).returncode != 0:
        print("UNUSABLE: %s does not contain commit %s (wrong or non-frozen repo)" % (v2, FROZEN_COMMIT))
        return 2
    head = git(v2, "rev-parse", "HEAD").stdout.strip()
    contained = git(v2, "merge-base", "--is-ancestor", FROZEN_COMMIT, "HEAD").returncode == 0
    tag_commit = git(v2, "rev-parse", "%s^{commit}" % FROZEN_TAG).stdout.strip()
    frozen_full = git(v2, "rev-parse", "%s^{commit}" % FROZEN_COMMIT).stdout.strip()
    print("=== retained-inventory frozen-provenance verification (non-runtime) ===")
    print("v2 root:", v2)
    print("frozen commit %s present: yes; contained in HEAD(%s): %s" % (FROZEN_COMMIT, head[:7], contained))
    if tag_commit:
        ok_tag = tag_commit == frozen_full
        print("tag %s -> %s (%s)" % (FROZEN_TAG, tag_commit[:7], "MATCHES frozen commit" if ok_tag else "DOES NOT match frozen commit"))
    else:
        print("tag %s: not present (skipped)" % FROZEN_TAG)

    inv = yaml.safe_load(open(os.path.join(ROOT, a.inventory), encoding="utf-8"))
    pin = (inv.get("v2_pin") or {}).get("commit")
    if pin and not str(FROZEN_COMMIT).startswith(str(pin)) and not str(pin).startswith(str(FROZEN_COMMIT)):
        print("WARNING: inventory v2_pin.commit %r != tool frozen commit %s" % (pin, FROZEN_COMMIT))

    issues, verified = [], 0
    hash_to_paths = {}
    for fam in inv.get("families") or []:
        for obj in fam.get("v2_objects") or []:
            path = obj.get("path")
            rec = str(obj.get("source_hash") or "").strip()
            if not path or not rec or rec == "MISSING":
                issues.append(("UNVERIFIED", fam.get("id"), path, rec, "no recorded hash"))
                continue
            hash_to_paths.setdefault(rec, []).append(path)
            r = git(v2, "rev-parse", "%s:%s" % (FROZEN_COMMIT, path))
            if r.returncode != 0:
                issues.append(("MISSING", fam.get("id"), path, rec, "path not present at %s" % FROZEN_COMMIT))
                continue
            real = r.stdout.strip()
            if real != rec:
                issues.append(("CHANGED", fam.get("id"), path, rec, "real blob %s (recorded hash does not match — modified or copied from another object)" % real[:12]))
            else:
                verified += 1
    for h, paths in hash_to_paths.items():
        if len(set(paths)) > 1:
            issues.append(("DUPLICATE", "-", ", ".join(sorted(set(paths))), h[:12], "one recorded hash reused across distinct paths"))

    print("objects verified against frozen v2:", verified)
    for kind, fam, path, rec, why in issues:
        print("  %s: family=%s path=%s hash=%s :: %s" % (kind, fam, path, str(rec)[:12], why))
    print("RESULT: %d issue(s)" % len(issues))
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
