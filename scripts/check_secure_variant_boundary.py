#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only check of the SECURE exam-variant plan/manifest boundary (Tranche 5C2a).
Evidence, not authority. Exit 0 = clean. Writes nothing; executes nothing; inspects NO real secure content
(synthetic, private-safe fixtures only).

Secure variants are PRIVATE and security-sensitive. This check reconciles a declared secure-variant plan and
fails closed on: secure-variant work without its named `secure_variant_preparation` operation grant; secure
metadata or variant mappings on a public/render/export surface; an unresolved security decision silently marked
complete; and private-content read inferred from the secure (write) grant (read != write, via the SHARED
boundary core). It certifies no exam security and grants no release (security decisions are human-reserved).

Self-tests over examples/secure_delivery_fixtures/ (schema_type: secure_variant_case).
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import on_public_render_surface, surface_decision  # noqa: E402  the SHARED boundary core

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "secure_delivery_fixtures")
CHECK_KEY = "secure_variant_boundary"
SCHEMA = "secure_variant_case"
REQUIRED_OP = "secure_variant_preparation"
RESOLVED_TOKENS = ("resolved", "complete", "completed", "done", "closed", "final", "signed_off")


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _nonempty(v):
    return v not in (None, "", [], {})


def _boundary_errs(d, label):
    errs = []
    surf = _s(d.get("surface")).lower()
    if surf and surf != "private":
        errs.append("%s on a non-private surface %r — secure variants and their metadata/mappings are PRIVATE"
                    % (label, d.get("surface")))
    for pth in (d.get("paths") or []):
        if on_public_render_surface(pth):
            errs.append("secure metadata or variant mappings on a public/render/export surface: %r" % pth)
    return errs


def validate(d):
    errs = []
    grant = d.get("operation_grant") or {}
    gop = _s(grant.get("operation")).lower()

    # (1) secure-variant work requires its named security-sensitive grant
    if gop != REQUIRED_OP:
        errs.append("secure-variant preparation without its named %s grant (grant operation %r) — secure work "
                    "requires an explicit security-sensitive operation grant" % (REQUIRED_OP, grant.get("operation")))

    # (2) PRIVATE boundary — secure metadata / variant mappings never on a public/export surface
    errs += _boundary_errs(d, "secure-variant plan")

    # (3) an unresolved security decision may NOT be silently marked complete
    sec = d.get("security_status") or {}
    unresolved = [u for u in (sec.get("unresolved_decisions") or d.get("unresolved_security_decisions") or []) if u]
    status = _s(sec.get("status") or d.get("security_completion_status")).lower()
    marked_complete = str(sec.get("marked_complete") or "").strip().lower() in ("true", "yes", "1") \
        or any(tok == status for tok in RESOLVED_TOKENS)
    if unresolved and marked_complete:
        errs.append("an unresolved security decision is marked resolved/complete — unresolved security decisions "
                    "are HELD and never silently marked complete (%d unresolved)" % len(unresolved))

    # (4) read != write — a private-content READ is never inferred from the secure (write) grant; the SAME
    # shared boundary core decides it. A separate access grant is required to read named existing private material.
    reads = [r for r in (d.get("reads_private_material") or []) if _s(r)]
    if reads:
        acc = d.get("access_grant") or {}
        read_granted = _s(acc.get("read_permission")).lower() == "granted"
        decision = surface_decision("private", "produce_private", content_class="private",
                                    private_read_grant=read_granted)
        if not read_granted or decision != "allow":
            errs.append("private-content read inferred from the secure-variant (write) grant — no separate access "
                        "grant (read != write); surface_decision returned %r" % decision)
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no secure_variant_case fixtures"]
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
    print("check:secure_variant_boundary (private secure-variant plan; named grant; no public leak; no auto-complete)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
