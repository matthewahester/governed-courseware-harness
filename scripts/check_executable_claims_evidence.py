#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only reconciliation of a public page's EXECUTABLE / NUMERIC claims against a
PRIVATE contract:executable_claims_evidence record. Evidence, not certification. Writes nothing.

IT EXECUTES NO CODE. Detection + record reconciliation are pure comparison over recorded evidence; a passing
record means an execution was RECORDED, never that the statistics are RIGHT (the correctness sign-off is
human-reserved). The private evidence record must not leak publicly.

MIXED SEVERITY (preserved from v2 Patch 64A):
  BLOCK (ERROR in EVERY mode whenever a record exists — false accounting):
    * a claim marked matching while captured and claimed values disagree beyond tolerance; a standing mismatch;
    * computed_and_reproduced with empty captured evidence OR zero claim rows (theater);
    * a matches/mismatch claim on a not_run record; a matches claim on a computation_failed record;
    * a negative/unparseable or laundered-too-wide tolerance; an automated correctness_signoff_status;
    * a malformed anchor (< 6 chars, cannot locate a claim); a weak/generic non_claim reason;
    * a boundary_statement that does not state the record is PRIVATE; the record on a public surface (leak);
    * (required mode) a public claim with no covering record.
  WARN ONLY (advisory; never a release gate):
    * (optional / legacy mode) a public claim with no covering record;
    * (mode not required) stale evidence (source_digest drift / an orphan anchor no longer on the page).
  NEVER AUTOMATED: math/stat correctness, pedagogy, accessibility, source legality, release.

An intentionally_unverified posture SKIPS page coverage but (a) demands a SUBSTANTIVE rationale and (b) never
suppresses a recorded mismatch / theater / leak / automated-sign-off integrity error.

Self-tests over examples/authoring_fixtures/ (schema_type: executable_claims_evidence): bad_for -> >= 1 ERROR;
warn_for -> 0 ERROR + >= 1 WARN; else clean (0/0).
"""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
CHECK_KEY = "executable_claims_evidence"
SCHEMA = "executable_claims_evidence"

MODES_OK = {"required", "optional", "intentionally_unverified"}
COMPUTED_OK = {"not_run", "computed_and_reproduced", "computation_failed"}
SIGNOFF_OK = {"pending_human_review", "human_reviewed"}
CLAIM_STATUS_OK = {"matches", "mismatch", "not_run"}
REQUIRED_RECORD_FIELDS = ("runtime", "seed_policy", "run_date", "runner", "extraction",
                          "computed_evidence_status", "correctness_signoff_status", "boundary_statement")
ANCHOR_MIN = 6
TOL_REL_MAX = 0.25
TOL_ABS_FLOOR = 0.1
NONCLAIM_REASON_MIN = 25
RATIONALE_MIN = 40


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _norm(v):
    return re.sub(r"\s+", " ", _s(v)).strip().lower()


def _as_float(v):
    try:
        return float(str(v).replace(",", "").strip())
    except Exception:
        return None


def _substantive(v, min_len, min_words=5):
    t = _s(v)
    if len(t) < min_len:
        return False
    return len({w for w in re.split(r"\W+", t.lower()) if w}) >= min_words


def evaluate_record(rec):
    """Integrity-check ONE record. Returns [(code, message)]; every code except 'stale' is fail-closed ERROR
    regardless of mode ('stale' severity is mode-governed by the caller)."""
    p = []
    for fld in REQUIRED_RECORD_FIELDS:
        if not _s(rec.get(fld)):
            p.append(("missing_field", "required field %r is missing/empty" % fld))
    surface = _norm(rec.get("surface") or rec.get("target_surface"))
    if surface and surface != "private":
        p.append(("public_leak", "the PRIVATE execution-evidence record declares surface %r — a private "
                                 "record may not be placed/rendered on a public surface" % rec.get("surface")))
    bnd = _s(rec.get("boundary_statement"))
    if bnd and "private" not in bnd.lower():
        p.append(("weak_boundary", "boundary_statement must state the record is PRIVATE (not a solution/key)"))
    cst = _norm(rec.get("computed_evidence_status"))
    if cst and cst not in COMPUTED_OK:
        p.append(("bad_computed_status", "computed_evidence_status %r not in %s" % (cst, sorted(COMPUTED_OK))))
    sig = _norm(rec.get("correctness_signoff_status"))
    if sig and sig not in SIGNOFF_OK:
        p.append(("automated_signoff_refused", "correctness_signoff_status %r is not in %s — the correctness "
                  "sign-off is HUMAN-RESERVED; no automated 'passed' status is representable"
                  % (sig, sorted(SIGNOFF_OK))))
    captured = _s(rec.get("captured_output"))
    transcript = _s(rec.get("transcript_path"))
    claims = [c for c in (rec.get("claims") or []) if isinstance(c, dict)]
    non_claims = [c for c in (rec.get("non_claims") or []) if isinstance(c, dict)]

    if cst == "computed_and_reproduced":
        # SUBSTANTIVE captured evidence is a non-empty captured_output OR a claim carrying a captured value
        # that actually ran (status matches/mismatch). A bare transcript_path POINTER is not substantive
        # captured evidence (the checker cannot read it), so it can no longer discharge the theater guard.
        captured_substantive = bool(captured) or any(
            _norm(c.get("status")) in ("matches", "mismatch") and _s(c.get("captured_value")) for c in claims)
        if not captured_substantive:
            p.append(("theater_no_output", "computed_and_reproduced without substantive captured evidence — "
                      "no captured_output and no run (matches/mismatch) claim carrying a captured_value; a "
                      "transcript_path pointer alone is not substantive captured evidence, so a 'reproduced' "
                      "record with no evidence payload is theater"))
        if not claims:
            p.append(("theater_no_claims", "computed_and_reproduced with ZERO claim rows — a 'reproduced' "
                      "record that evidences nothing is theater"))
    if cst == "not_run":
        for c in claims:
            if _norm(c.get("status")) in ("matches", "mismatch"):
                p.append(("not_run_with_captured_status", "claim %s carries status %r on a not_run record — a "
                          "run that never happened cannot have captured/matched anything"
                          % (_s(c.get("claim_id")) or "<no id>", _s(c.get("status")))))
    if cst == "computation_failed":
        for c in claims:
            if _norm(c.get("status")) == "matches":
                p.append(("failed_with_matches", "claim %s says matches on a computation_failed record — a "
                          "failed computation cannot certify a match" % (_s(c.get("claim_id")) or "<no id>")))

    seen = set()
    for c in claims:
        cid = _s(c.get("claim_id")) or "<no id>"
        anchor = _s(c.get("anchor"))
        status = _norm(c.get("status"))
        if not _s(c.get("claim_id")):
            p.append(("claim_missing_field", "a claim entry has no claim_id"))
        elif cid in seen:
            p.append(("duplicate_claim_id", "claim_id %r appears more than once" % cid))
        else:
            seen.add(cid)
        if len(anchor) < ANCHOR_MIN:
            p.append(("bad_anchor", "claim %s: anchor %r is too short to locate a claim (< %d chars)"
                      % (cid, anchor, ANCHOR_MIN)))
        if "tolerance" not in c:
            p.append(("claim_missing_field", "claim %s: tolerance is missing (use 0 for exact)" % cid))
        else:
            tol = _as_float(c.get("tolerance"))
            cl0 = _as_float(c.get("claimed_value"))
            if tol is None or tol < 0:
                p.append(("bad_tolerance", "claim %s: tolerance %r is negative/unparseable" % (cid, c.get("tolerance"))))
            elif cl0 is not None and tol > max(TOL_REL_MAX * abs(cl0), TOL_ABS_FLOOR):
                p.append(("tolerance_too_wide", "claim %s: tolerance %s exceeds max(%.0f%% of |claimed %s|, %s) "
                          "— a tolerance wide enough to swallow the miss is not evidence of a match"
                          % (cid, c.get("tolerance"), TOL_REL_MAX * 100, c.get("claimed_value"), TOL_ABS_FLOOR)))
            elif cl0 not in (None, 0.0) and tol >= abs(cl0):
                # a tolerance at least as large as the claimed magnitude (e.g. +/-0.1 on a p-value 0.058) can
                # swallow the value itself — the flat absolute floor must never certify a small-magnitude miss.
                p.append(("tolerance_too_wide", "claim %s: tolerance %s is >= the claimed magnitude |%s| — a "
                          "tolerance at least the size of the value cannot evidence a match (a p-value/probability "
                          "claim cannot be certified with slack larger than the value itself)"
                          % (cid, c.get("tolerance"), c.get("claimed_value"))))
        if status not in CLAIM_STATUS_OK:
            p.append(("bad_claim_status", "claim %s: status %r not in %s" % (cid, c.get("status"), sorted(CLAIM_STATUS_OK))))
            continue
        if status == "mismatch":
            p.append(("recorded_mismatch", "claim %s stands at status: mismatch (claimed %r, captured %r) — a "
                      "recorded mismatch must be resolved or withdrawn, never shipped"
                      % (cid, c.get("claimed_value"), c.get("captured_value"))))
        elif status == "matches":
            cl, cap = c.get("claimed_value"), c.get("captured_value")
            if not _s(cap):
                p.append(("matches_without_capture", "claim %s says matches but captured_value is empty (theater)" % cid))
            else:
                clf, capf, tol = _as_float(cl), _as_float(cap), _as_float(c.get("tolerance"))
                if clf is not None and capf is not None:
                    if abs(capf - clf) > (tol if tol is not None else 0.0) + 1e-12:
                        p.append(("matches_out_of_tolerance", "claim %s says matches but |captured %s - claimed "
                                  "%s| exceeds tolerance %s" % (cid, cap, cl, c.get("tolerance"))))
                elif _norm(cl) != _norm(cap):
                    p.append(("matches_out_of_tolerance", "claim %s says matches but non-numeric values differ "
                              "(claimed %r, captured %r)" % (cid, cl, cap)))

    for nc in non_claims:
        anchor = _s(nc.get("anchor"))
        if len(anchor) < ANCHOR_MIN:
            p.append(("bad_anchor", "a non_claims anchor %r is too short (< %d chars)" % (anchor, ANCHOR_MIN)))
        if not _substantive(nc.get("reason"), NONCLAIM_REASON_MIN):
            p.append(("generic_nonclaim_reason", "non_claims anchor %r has a generic/empty reason — declaring "
                      "detected text a non-claim is a recorded decision and needs a specific reason" % anchor[:40]))

    if str(rec.get("stale") or rec.get("evidence_stale") or "").strip().lower() in ("true", "yes", "1"):
        p.append(("stale", "source_digest drift / orphan anchor — the record predates a page edit and must be "
                  "re-derived (stale evidence)"))
    return p, claims, non_claims


def _covered(line, anchors):
    ln = _norm(line)
    return any(a and a in ln for a in anchors)


def validate(d):
    """Return (errors, warnings) for one executable_claims_evidence fixture/artifact."""
    errs, warns = [], []
    mode = _norm(d.get("executable_claims_mode")) or None
    if mode and mode not in MODES_OK:
        errs.append("executable_claims_mode %r not in %s (fail-closed)" % (mode, sorted(MODES_OK)))
        return errs, warns
    if mode == "intentionally_unverified" and not _substantive(d.get("rationale"), RATIONALE_MIN):
        errs.append("executable_claims_mode: intentionally_unverified requires a SUBSTANTIVE rationale — the "
                    "deliberate no-evidence posture is a recorded decision, never a shrug")

    cov_is_error = (mode == "required")
    records = [r for r in (d.get("records") or []) if isinstance(r, dict)]

    # integrity runs on EVERY record regardless of mode (a recorded mismatch/theater/leak is never excused)
    claim_anchors, nonclaim_anchors = [], []
    for rec in records:
        probs, claims, non_claims = evaluate_record(rec)
        for code, msg in probs:
            if code == "stale":
                (errs if cov_is_error else warns).append(msg)   # stale is coverage drift: ERROR only in required
            else:
                errs.append(msg)
        claim_anchors += [_norm(c.get("anchor")) for c in claims
                          if len(_s(c.get("anchor"))) >= ANCHOR_MIN and _norm(c.get("status")) != "not_run"]
        nonclaim_anchors += [_norm(c.get("anchor")) for c in non_claims
                             if len(_s(c.get("anchor"))) >= ANCHOR_MIN
                             and _substantive(c.get("reason"), NONCLAIM_REASON_MIN)]

    # coverage: mode-governed; SKIPPED entirely for intentionally_unverified (but integrity already ran)
    if mode == "intentionally_unverified":
        return errs, warns
    lines = [x for x in (d.get("public_claim_lines") or []) if _s(x)]
    if lines and not records:
        (errs if cov_is_error else warns).append(
            "page carries %d executable/numeric claim(s) but NO execution-evidence record covers it (first: "
            "%r)" % (len(lines), _s(lines[0])[:70]))
        return errs, warns
    for ln in lines:
        if _covered(ln, claim_anchors) or _covered(ln, nonclaim_anchors):
            continue
        (errs if cov_is_error else warns).append(
            "detected claim not covered by any record claim/non_claim: %r" % (_s(ln)[:70]))
    return errs, warns


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no executable_claims_evidence fixtures"]
    for p in fx:
        d = _load(p)
        e, w = validate(d)
        b = os.path.basename(p)
        bad = CHECK_KEY in (d.get("bad_for") or [])
        warn = CHECK_KEY in (d.get("warn_for") or [])
        want = d.get("expect_error_contains")
        if bad and not e:
            errs.append("bad fixture %s produced no ERROR" % b)
        if bad and want and not any(want in x for x in e):
            errs.append("bad fixture %s did not raise the expected error containing %r (errors=%s)" % (b, want, e))
        if warn and e:
            errs.append("warn fixture %s raised an ERROR (expected warnings only): %s" % (b, e))
        if warn and not w:
            errs.append("warn fixture %s raised no WARNING" % b)
        if not bad and not warn and (e or w):
            errs.append("clean fixture %s not clean: errors=%s warns=%s" % (b, e, w))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:executable_claims_evidence (reconciles recorded evidence; executes NO code)")
    if a.path:
        e, w = validate(_load(a.path))
        for x in e:
            print("  ERROR:", x)
        for x in w:
            print("  WARN:", x)
        print("RESULT: %d ERROR, %d WARN" % (len(e), len(w)))
        return 1 if e else 0
    errs = self_test()
    for x in errs:
        print("  ERROR (self-test):", x)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
