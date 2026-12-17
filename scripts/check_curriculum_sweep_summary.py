#!/usr/bin/env python3
"""check:curriculum_sweep_summary — structural check of the Curriculum Sweep records.

Read-only. Validates a course shell SUMMARY, a sweep OPERATION SPEC, or a durable SWEEP STATE (dispatched
on `schema_type`), and separately asserts that the sweep's governed finding-kind set has not grown.

It is EVIDENCE, not certification: it verifies that a sweep record is well-formed, that its cache basis is
complete enough to be falsifiable, and that its private-content exclusion is recorded as a verified zero
rather than asserted. It does not re-run the sweep, does not read any course, and does not decide whether
the portfolio is the right portfolio.
"""
import glob
import io
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_curriculum_sweep as cs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The COMPLETE governed set, restated here so a seventh kind added in the engine fails this check rather
# than silently widening what a portfolio pass may assert.
GOVERNED_FINDING_KINDS = {"source_unavailable", "shell_unresolved", "discoverability_gap",
                          "top_level_link_failure", "currentness_conflict", "profile_binding_invalid"}

REQUIRED_BASIS_FIELDS = ("public_input_digest", "analyzer_id", "analyzer_version", "control_ref",
                         "control_version")


def _load(path):
    return yaml.safe_load(io.open(path, encoding="utf-8").read())


def validate_finding_kinds():
    """The engine's kind set must not have grown past the governed six.

    A sweep's authority is bounded by WHAT IT MAY CLAIM. A seventh kind is not a new feature; it is a
    wider claim, and it belongs in the control before it belongs in the code.
    """
    errs = []
    engine = set(cs.FINDING_KINDS)
    extra = engine - GOVERNED_FINDING_KINDS
    missing = GOVERNED_FINDING_KINDS - engine
    if extra:
        errs.append("the sweep engine defines ungoverned finding kind(s) %s — a portfolio pass may not "
                    "widen what it claims without the control saying so first" % sorted(extra))
    if missing:
        errs.append("the sweep engine no longer defines governed finding kind(s) %s" % sorted(missing))
    # Absence-of-profile and stale-cache must NEVER be finding kinds: the first would emit one urgent
    # finding per uncovered course for a deferred decision, and the second would report a fact about a
    # cache as a fact about a course.
    for forbidden in ("profile_absent", "profile_missing", "stale_cache", "cache_stale", "summary_stale"):
        if forbidden in engine:
            errs.append("%r is a finding kind — ordinary profile absence is aggregated as coverage and a "
                        "stale cache is recomputed; neither is a finding" % forbidden)
    return errs


def validate_summary(d):
    errs = list(cs.summary_problems(d))
    basis = d.get("cache_basis") or {}
    for f in REQUIRED_BASIS_FIELDS:
        if basis.get(f) in (None, ""):
            errs.append("cache_basis is missing %s — a basis that cannot be compared cannot be shown "
                        "stale, and a summary that cannot go stale would be trusted forever" % f)
    res = d.get("resolution") or {}
    if res.get("resolved") is not True:
        errs.append("records resolution.resolved != true — an unresolved course produces a finding, "
                    "not a summary")
    if res.get("site_url_verified") is not True:
        errs.append("records no verified site-url binding — without it this summary may describe a "
                    "different course than the one it names")
    ev = d.get("public_shell_evidence") or {}
    if not isinstance(ev.get("surfaces"), dict):
        errs.append("public_shell_evidence carries no surfaces mapping")
    cur = d.get("currentness_signals") or {}
    if "conflict" not in cur:
        errs.append("currentness_signals does not state whether the signals conflict (absence is not "
                    "conflict, and the record must distinguish them)")
    ph = d.get("profile_binding_health") or {}
    if ph.get("state") not in ("absent", "resolved", "invalid", "stale"):
        errs.append("profile_binding_health.state %r is not governed" % ph.get("state"))
    return ["summary: " + e for e in errs]


def validate_spec(d):
    errs = cs.validate_spec(d, None, ROOT)
    return ["spec: " + e for e in errs]


def validate_sweep_state(d):
    errs = []
    for f in ("operation_id", "portfolio_registry", "active_courses", "resolutions", "findings",
              "profile_coverage", "analyzer", "control"):
        if d.get(f) is None:
            errs.append("missing %s" % f)
    if d.get("no_course_file_written") is not True:
        errs.append("does not record that no course file was written")
    for f in (d.get("findings") or []):
        k = f.get("finding_kind")
        if k not in GOVERNED_FINDING_KINDS:
            errs.append("carries ungoverned finding kind %r" % k)
        g = f.get("grants") or {}
        for key in ("write_authorization", "private_content", "release_authority", "repair_handoff"):
            if g.get(key) is not False:
                errs.append("finding %s grants.%s must be exactly false — a portfolio finding may "
                            "RECOMMEND a Course Review and confers nothing" % (f.get("finding_id"), key))
        rec = f.get("recommended_deep_review")
        if rec is not None and not isinstance(rec, dict):
            errs.append("finding %s carries a malformed recommended_deep_review" % f.get("finding_id"))
    # every ACTIVE course must be accounted for: reviewed, or reported unavailable. A course silently
    # dropped from a portfolio pass is a course nobody looked at, reported as clean.
    active = set(d.get("active_courses") or [])
    accounted = set(d.get("courses_reviewed") or []) | set(d.get("courses_unavailable") or [])
    missing = sorted(active - accounted)
    if missing:
        errs.append("active course(s) %s are neither reviewed nor reported unavailable — a portfolio pass "
                    "accounts for every course it declared" % missing)
    return ["sweep_state: " + e for e in errs]


DISPATCH = {
    cs.SUMMARY_SCHEMA: validate_summary,
    cs.SCHEMA_TYPE: validate_spec,
    "curriculum_sweep_state": validate_sweep_state,
}


def validate(path):
    if not os.path.exists(path):
        return ["curriculum sweep record not found: %s" % path]
    try:
        d = _load(path)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    if not isinstance(d, dict):
        return ["curriculum sweep record is not a mapping"]
    fn = DISPATCH.get(d.get("schema_type"))
    if fn is None:
        return ["schema_type %r is not a curriculum-sweep record (%s)"
                % (d.get("schema_type"), sorted(DISPATCH))]
    return fn(d)


def self_test():
    errs = validate_finding_kinds()
    fixtures = sorted(glob.glob(os.path.join(ROOT, "examples", "curriculum_sweep_fixtures", "*.yml")))
    good = [p for p in fixtures if not os.path.basename(p).endswith(".bad.yml")]
    bad = [p for p in fixtures if os.path.basename(p).endswith(".bad.yml")]
    if not good:
        errs.append("self-test found no good curriculum-sweep fixtures")
    if not bad:
        errs.append("self-test found no bad curriculum-sweep fixtures")
    for p in good:
        e = validate(p)
        if e:
            errs.append("clean fixture rejected: %s: %s" % (os.path.basename(p), e))
    for p in bad:
        if not validate(p):
            errs.append("bad fixture %s was NOT rejected" % os.path.basename(p))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = self_test() if a.self_test else (validate(a.path) if a.path else self_test())
    print("check:curriculum_sweep_summary")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
