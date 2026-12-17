#!/usr/bin/env python3
"""curriculum-agent-v3 — SHARED, non-check helpers for the assessment-DOCTRINE checks (Tranche 5E).
Not a check itself (no record, no registry entry); imported by the six ap-doctrine check executables so the
substantive-rationale gate, the mode enums, and the small reconciliation primitives cannot drift between them.
Reads nothing from disk; contains no v2 dependency. Evidence, not authority.
"""
import glob
import os

import yaml

# --- mode enums (reused from the v2 doctrine controls, unchanged) ---
ECOLOGY_MODES = ("full_course", "unit", "intentionally_light")
INTENSITY_MODES = ("full_course", "unit", "intentionally_light")
SLICE_MODES = ("enforce", "advisory", "legacy")
VALIDITY_MODES = ("required", "optional", "intentionally_absent")

# a produced_status that counts as a real produced artifact (anything else — spec_only/held/unknown — never counts)
PRODUCED_STATUSES = ("produced", "produced_pdf")
DEEP_DEPTHS = ("deep", "cumulative")
HOMEWORK_ROLES = ("homework_problem_set", "analytic_writing", "lab", "project")

# generic rationale phrases that never satisfy the substantive-rationale gate
_GENERIC = {"", "n/a", "na", "tbd", "todo", "see above", "not needed", "none", "as needed",
            "placeholder", "rationale", "because", "reasons", "later", "wip"}


def substantive_rationale(text):
    """A rationale is substantive iff >= 40 chars, >= 6 DISTINCT words, and not a generic placeholder phrase.
    Mirrors the v2 doctrine waiver gate. A generic/empty rationale NEVER waives (itself a finding)."""
    s = str(text or "").strip()
    if len(s) < 40:
        return False
    low = s.lower()
    if low in _GENERIC:
        return False
    words = {w for w in "".join(c.lower() if (c.isalnum() or c.isspace()) else " " for c in s).split()}
    return len(words) >= 6


def is_produced(member):
    return str((member or {}).get("produced_status") or (member or {}).get("status") or "").strip().lower() in PRODUCED_STATUSES


def counts_as_deep_practice(member):
    """Recompute: a member counts as produced deep practice iff it is PRODUCED and its depth is deep/cumulative.
    A spec-only / held artifact never counts (fail-closed: an unrecognized produced_status is not 'produced')."""
    depth = str((member or {}).get("depth_level") or "").strip().lower()
    return is_produced(member) and depth in DEEP_DEPTHS


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def fixtures(fixdir, schema_type):
    """Return the (path, dict) pairs under fixdir whose schema_type matches (sorted)."""
    out = []
    for p in sorted(glob.glob(os.path.join(fixdir, "*.yml"))):
        d = load_yaml(p)
        if isinstance(d, dict) and d.get("schema_type") == schema_type:
            out.append((p, d))
    return out


def run_self_test(fixdir, schema_type, check_key, evaluate):
    """Shared self-test harness for a doctrine check whose evaluate(d) -> list of (severity, message) findings.
    A fixture is classified by its own declarations:
      bad_for:  [check_key]  -> MUST yield >= 1 error (and, if expect_error_contains, one matching it);
      warn_for: [check_key]  -> MUST yield >= 1 warn and 0 error;
      neither                -> clean: 0 error (and, for a pure detector, 0 findings if expect_clean_silent).
    Returns a list of detector errors (empty = the detector behaves correctly)."""
    errs = []
    fx = fixtures(fixdir, schema_type)
    if not fx:
        return ["self-test found no %s fixtures" % schema_type]
    for p, d in fx:
        b = os.path.basename(p)
        findings = evaluate(d)
        errors = [m for sev, m in findings if sev == "error"]
        warns = [m for sev, m in findings if sev == "warn"]
        is_bad = check_key in (d.get("bad_for") or [])
        is_warn = check_key in (d.get("warn_for") or [])
        want = d.get("expect_error_contains")
        want_warn = d.get("expect_warn_contains")
        if is_bad:
            if not errors:
                errs.append("bad fixture %s produced no ERROR (findings=%s)" % (b, findings))
            elif want and not any(want in m for m in errors):
                errs.append("bad fixture %s did not raise expected ERROR containing %r (errors=%s)" % (b, want, errors))
        elif is_warn:
            if errors:
                errs.append("warn fixture %s produced ERROR(s) (should be WARN-only): %s" % (b, errors))
            elif not warns:
                errs.append("warn fixture %s produced no WARNING" % b)
            elif want_warn and not any(want_warn in m for m in warns):
                errs.append("warn fixture %s did not raise expected WARNING containing %r (warns=%s)" % (b, want_warn, warns))
        else:  # clean
            if errors:
                errs.append("clean fixture %s rejected: %s" % (b, errors))
            elif d.get("expect_clean_silent") and warns:
                errs.append("clean fixture %s expected silent but warned: %s" % (b, warns))
    return errs
