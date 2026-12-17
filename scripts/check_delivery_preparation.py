#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only check of DELIVERY PREPARATION (Tranche 5C2a). Evidence, not authority.
Exit 0 = clean. Writes nothing; executes nothing; writes to / simulates NO LMS (synthetic fixtures only).

Delivery Preparation may STAGE / INVENTORY / LABEL / VALIDATE a private package within a declared PRIVATE
staging root — and nothing more. This check reconciles a declared delivery plan/manifest and fails closed on:
delivery without its named `delivery_preparation` operation grant; staged output outside the declared private
staging root (or on a public/render/export surface); a claim of LMS publication, release, `lms_ready`, or human
acceptance; a produced artifact omitted from the manifest; and private-content read inferred from the delivery
(write) grant (read != write). LMS publication and final release remain human-reserved. It certifies no LMS
readiness and grants no release.

Self-tests over examples/secure_delivery_fixtures/ (schema_type: delivery_case).
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import (extract_member_paths, normalize_path,  # noqa: E402  the SHARED boundary core
                             on_public_render_surface, surface_decision)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "secure_delivery_fixtures")
CHECK_KEY = "delivery_preparation"
SCHEMA = "delivery_case"
REQUIRED_OP = "delivery_preparation"


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _truthy(v):
    return v is True or _s(v).lower() in ("true", "yes", "1", "published", "released", "ready", "accepted")


def validate(d):
    errs = []
    grant = d.get("operation_grant") or {}
    gop = _s(grant.get("operation")).lower()

    # (1) delivery preparation requires its named grant
    if gop != REQUIRED_OP:
        errs.append("delivery preparation without its named %s grant (grant operation %r)" % (REQUIRED_OP, grant.get("operation")))

    # (2) PRIVATE surface + a declared private staging root
    surf = _s(d.get("surface")).lower()
    if surf and surf != "private":
        errs.append("delivery artifact on a non-private surface %r — delivery staging is PRIVATE" % d.get("surface"))
    root_raw = _s(d.get("staging_root"))
    if not root_raw:
        errs.append("no declared private staging root (staging_root) — Delivery Preparation stages within a declared private root")
    root = normalize_path(root_raw)
    if root_raw and on_public_render_surface(root_raw):
        errs.append("the declared staging_root %r is a public/render/export surface — the staging root must be PRIVATE" % root_raw)

    # (3) every staged / produced path stays WITHIN the declared private staging root and off public surfaces —
    # normalize through the shared extractor and FAIL CLOSED on an entry with no recognized path key (a silently
    # dropped entry would escape both the public-surface and the staging-root gates).
    staged, staged_unrec = extract_member_paths(d.get("staged_artifacts"))
    produced, produced_unrec = extract_member_paths(d.get("produced_artifacts"))
    if staged_unrec or produced_unrec:
        errs.append("a delivery artifact entry has no recognized path key (path/ref/artifact/member/file) — fail "
                    "closed (a silently dropped entry escapes the public-surface + staging-root gates)")
    for r in staged:
        if on_public_render_surface(r):
            errs.append("delivery output on a public/render/export surface: %r" % r)
        if root and not (r == root or r.startswith(root + "/")):
            errs.append("staged output %r is OUTSIDE the declared private staging root %r — delivery output stays within the declared private staging root" % (r, root_raw))

    # (4) Delivery Preparation makes NO publication / release / lms_ready / human-acceptance claim
    claims = d.get("claims") or {}
    if _truthy(claims.get("lms_published")) or _truthy(d.get("lms_published")):
        errs.append("Delivery Preparation claiming LMS publication — LMS publication is human-reserved and out of scope")
    if _truthy(claims.get("released")) or _truthy(d.get("released")):
        errs.append("Delivery Preparation claiming release — final release is human-reserved and out of scope")
    if _truthy(claims.get("lms_ready")) or _truthy(d.get("lms_ready")):
        errs.append("Delivery Preparation claiming lms_ready — readiness is not claimed automatically (human-reserved)")
    if _truthy(claims.get("human_accepted")) or _truthy(d.get("human_accepted")):
        errs.append("Delivery Preparation claiming human acceptance — acceptance is human-reserved, never claimed by Delivery Preparation")

    # (5) the manifest omits no produced artifact
    inv = set(staged) | {normalize_path(x) for x in (d.get("manifest_inventory") or []) if _s(x)}
    for a in produced:
        if a not in inv:
            errs.append("a produced artifact %r is omitted from the delivery manifest (no produced artifact may be omitted)" % a)

    # (6) read != write — private-content read never inferred from the delivery (write) grant (shared core)
    reads = [r for r in (d.get("reads_private_material") or []) if _s(r)]
    if reads:
        acc = d.get("access_grant") or {}
        read_granted = _s(acc.get("read_permission")).lower() == "granted"
        decision = surface_decision("private", "produce_private", content_class="private", private_read_grant=read_granted)
        if not read_granted or decision != "allow":
            errs.append("private-content read inferred from the delivery (write) grant — no separate access grant "
                        "(read != write); surface_decision returned %r" % decision)
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no delivery_case fixtures"]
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
    print("check:delivery_preparation (private staging only; no publish/release/lms_ready/human-acceptance)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
