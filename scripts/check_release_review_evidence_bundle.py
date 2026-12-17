#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only check of the Release Review evidence bundle (the package under review).
Evidence, not authority. Exit 0 = clean. Writes nothing; executes nothing; inspects NO real content.

Release Review identifies the package it reconciles BY PATH / ROLE / STATUS + permitted metadata only. This
check reuses the SHARED boundary core and fails closed on: a claimed production lane; claimed artifact ownership;
private-content read/inspection inferred from Release Review authority; an AP/private artifact referenced as
public or on a public/render/export surface; embedded private content (reference-only is violated); and a
delivery / student-final / LMS-staging artifact claiming publication / release / deploy / lms_ready.

Self-tests over examples/release_review_fixtures/ (schema_type: release_review_evidence_bundle).
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import (PRIVATE_FIELDS, extract_member_paths,  # noqa: E402  the SHARED boundary core
                             on_public_render_surface)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "release_review_fixtures")
CHECK_KEY = "release_review_evidence_bundle"
SCHEMA = "release_review_evidence_bundle"

REQUIRED = ("bundle_id", "reviewed_artifacts", "lane", "owns_artifact_domain", "boundary_statement")
# publication / release / deploy claim keys — past AND present tense + alternates
PUBLICATION_CLAIMS = ("lms_published", "released", "release", "lms_ready", "published", "publish", "lms_publish",
                      "deployed", "deploy", "go_live", "live", "promote", "promoted")
NO_PUBLISH_ROLES = ("delivery", "delivery_preparation", "delivery_plan", "delivery_manifest", "student_final",
                    "student_final_candidate", "lms_staging", "lms")
INFERRED_READ = {"review", "review_authority", "release_review", "release_review_authority"}


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _truthy(v):
    return v is True or _s(v).lower() in ("true", "yes", "1")


def _norm_role(r):
    return _s(r).lower().replace("-", "_")


def _private_keys_deep(node):
    """Return PRIVATE_FIELDS key names anywhere in a nested dict/list (reference-only enforcement must reach
    nested keys like permitted_metadata.answer_key, not only the artifact's top-level keys)."""
    hits = set()
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() in PRIVATE_FIELDS:
                hits.add(str(k).lower())
            hits |= _private_keys_deep(v)
    elif isinstance(node, list):
        for v in node:
            hits |= _private_keys_deep(v)
    return hits


def validate(d):
    errs = []
    for f in REQUIRED:
        if d.get(f) in (None, "", [], {}):
            errs.append("evidence bundle omits required field: %s" % f)

    if _s(d.get("lane")).lower() in ("authoring", "assessment_production"):
        errs.append("Release Review evidence bundle claims a production lane %r — Release Review is lane-less (no production lane)" % d.get("lane"))
    if _truthy(d.get("owns_artifact_domain")):
        errs.append("Release Review claims artifact ownership (owns_artifact_domain) — it owns no course/assessment artifact domain")
    if _truthy(d.get("infers_private_read")) or _s(d.get("private_read_granted_by")).lower() in INFERRED_READ:
        errs.append("private-content read inferred from Release Review authority — read is never inferred from review authority")

    for a in (d.get("reviewed_artifacts") or []):
        if not isinstance(a, dict):
            continue
        # extract the artifact path via the SHARED extractor (recognizes path/ref/artifact/member/file) and FAIL
        # CLOSED on an entry with no recognized path key — a dropped path would escape the public-surface gate.
        apaths, aunrec = extract_member_paths([a])
        ref = apaths[0] if apaths else _s(a.get("ref"))
        if aunrec:
            errs.append("reviewed artifact has no recognized path key (ref/path/member/file/artifact) — fail closed (a dropped path escapes the public-surface gate)")
        role = _norm_role(a.get("role"))
        surf = _s(a.get("surface")).lower()
        if surf == "public" or _s(a.get("referenced_as")).lower() == "public":
            errs.append("AP/private artifact %r referenced as public — reviewed by reference, never as public" % ref)
        for ap in apaths:
            if on_public_render_surface(ap):
                errs.append("reviewed artifact on a public/render/export surface: %r" % ap)
        if _truthy(a.get("inspected")) or _truthy(a.get("inspects_content")):
            errs.append("private-content inspection of %r inferred — reviewed artifacts are referenced by path/role/status, not inspected" % ref)
        # recurse the private-field scan into nested dicts/lists (e.g. permitted_metadata.answer_key)
        leaked = sorted(_private_keys_deep(a))
        if leaked:
            errs.append("reviewed artifact %r embeds private content field(s) %s — reference-only (path/role/status/permitted metadata)" % (ref, leaked))
        if role in NO_PUBLISH_ROLES or any(role.startswith(x) for x in NO_PUBLISH_ROLES):
            for c in PUBLICATION_CLAIMS:
                if _truthy(a.get(c)):
                    errs.append("delivery/student-final/LMS-staging artifact %r claims %s — none may claim publication / release / deploy / lms_ready" % (ref, c))
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no release_review_evidence_bundle fixtures"]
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
    print("check:release_review_evidence_bundle (reference-only; no production lane/ownership; no inspection; delivery != publication)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
