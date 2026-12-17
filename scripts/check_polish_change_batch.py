#!/usr/bin/env python3
"""Read-only structural + owner-scope check of a produced polish_change_batch. Evidence, not
certification. Exit 0 = clean; exit 1 = findings. Writes nothing."""
import re
import sys
import yaml

HEX64 = re.compile(r"^[0-9a-f]{64}$")
VALID_LANES = {"authoring", "assessment_production"}
# ONE surface model, shared with the bounded resolver and the write engine. OWNER and SURFACE are
# ORTHOGONAL (docs/run-model.md section 3a); see _boundary_terms.LANE_PERMITTED_SURFACES for why the
# old 1:1 lane->surface map was wrong and what replaced it.
from _boundary_terms import LANE_PERMITTED_SURFACES, lane_may_target  # noqa: E402
PRIVATE_MARKERS = ("_key.", "/holds/", "/assessment_production/", "_secure", "/lms/")
LIFECYCLE = {"drafted", "previewed", "authorized", "applied", "rechecked",
             "rolled_back", "superseded", "abandoned"}
ROLLBACK_METHODS = {"inverse_patch", "bounded_corrective_batch"}
AUTOMATED_GATE = {"not_applicable", "not_started", "evidence_missing", "warning", "blocked",
                  "ready_for_human_review", "passed_automated", "deferred_with_reason"}


def _is_private(p):
    q = p.replace("\\", "/")
    return any(m in q for m in PRIVATE_MARKERS)


def validate(path):
    errs = []
    d = yaml.safe_load(open(path, encoding="utf-8"))
    if not isinstance(d, dict):
        return ["change batch is not a mapping"]
    lane = d.get("owner_lane")
    surface = d.get("target_surface")
    auth = d.get("authorization") or {}
    manifest = d.get("baseline_manifest") or []

    if lane not in VALID_LANES:
        errs.append("invalid owner_lane %r" % lane)
    elif not lane_may_target(lane, surface):
        errs.append("target_surface %r is not owner-scoped for lane %r" % (surface, lane))
    if not auth.get("value") or not auth.get("granted_by"):
        errs.append("authorization incomplete")
    if auth.get("value") == "release":
        errs.append("authorization may not be release")
    if lane == "assessment_production" and not auth.get("private_content_grant_ref"):
        errs.append("AP batch lacks a named private-content grant")
    if not manifest:
        errs.append("empty baseline_manifest")

    declared, owners = set(), set()
    for e in manifest:
        tf = e.get("target_file")
        declared.add(tf)
        if not tf:
            errs.append("manifest entry missing target_file")
            continue
        if not HEX64.match(str(e.get("preimage_hash", ""))):
            errs.append("manifest %s missing a valid preimage SHA-256" % tf)
        if e.get("size") is None:
            errs.append("manifest %s missing size" % tf)
        if lane == "authoring" and _is_private(tf):
            errs.append("private/AP target on an Authoring batch: %s" % tf)
        if e.get("owner") and e.get("owner") != lane:
            owners.add(e.get("owner"))
    if owners:
        errs.append("cross-owner batch: manifest mixes %s with lane %s" % (sorted(owners), lane))

    previews = {p.get("target_file") for p in (d.get("preview") or [])}
    for tf in declared:
        if tf not in previews:
            errs.append("no preview for target %s" % tf)

    if d.get("lifecycle") not in LIFECYCLE:
        errs.append("invalid lifecycle %r" % d.get("lifecycle"))

    ar = d.get("application_result") or {}
    for fw in (ar.get("files_written") or []):
        tf = fw.get("target_file")
        if tf not in declared:
            errs.append("files_written outside the declared manifest: %s" % tf)
        if not HEX64.match(str(fw.get("postimage_hash", ""))):
            errs.append("files_written %s missing a postimage SHA-256" % tf)
        if lane == "authoring" and _is_private(str(tf)):
            errs.append("private file written on an Authoring batch: %s" % tf)

    rb = d.get("rollback_info") or {}
    if rb.get("method") not in ROLLBACK_METHODS:
        errs.append("rollback method is not bounded (inverse_patch | bounded_corrective_batch)")

    for rr in (d.get("recheck_result") or []):
        gs = rr.get("gate_status")
        if gs not in AUTOMATED_GATE:
            errs.append("recheck_result gate_status %r is not an automated-permitted value "
                        "(a human-reserved certification may not be claimed by automation)" % gs)
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True)
    a = ap.parse_args(argv)
    errs = validate(a.path)
    print("check:polish_change_batch -- %s" % a.path)
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
