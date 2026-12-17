#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only structural guard for the full-course VISUAL DECISION SUMMARY projection a
governed Authoring run report carries (contract:run_report). Evidence, not certification. Writes nothing;
renders nothing.

It makes the express-build visual SKIP impossible to repeat silently: a full_course / express run report with
NO visual_decision_summary — or one omitting a scheduled week, dropping a decision or rationale, or counting
an eval:false SOURCE chunk as a rendered figure — is rejected at the STRUCTURAL level. A week-slice run may
carry only the relevant week (partial coverage is not an error).

MIXED SEVERITY (preserved from v2 Patch 42):
  BLOCK (ERROR — gates the run-report artifact, never release):
    * a full_course/express run report carrying no visual_decision_summary (or only a reference, no inline rows);
    * a summary with zero decisions, a non-contiguous/missing scheduled week, or a declared count/totals tally disagreeing with the rows;
    * a row missing its visual_need_decision or its rationale (not_needed included);
    * a required/recommended row that names no asset, or treats an eval:false SOURCE chunk as rendered evidence;
    * a per-row release_status that finalizes a human-reserved release decision.
  WARN ONLY: lowest week != 1 (module offset); an unknown planned_status token.
  NEVER AUTOMATED: visual quality, pedagogy, correctness, accessibility conformance, source legality, release.

Self-tests over examples/authoring_fixtures/ (schema_type: visual_decision_summary | authoring_run_report):
bad_for -> >= 1 ERROR; warn_for -> 0 ERROR + >= 1 WARN; else clean (0/0).
"""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
CHECK_KEY = "visual_decision_summary"
SCHEMAS = ("visual_decision_summary", "authoring_run_report")

VALID_DECISIONS = {"required", "recommended", "optional", "not_needed"}
ASSET_BACKED = {"required", "recommended"}
VALID_PLANNED_STATUS = {"rendered_and_inserted", "planned_not_rendered", "deferred_with_reason",
                        "not_needed_with_rationale"}
ASSET_REFERENCING_STATUS = {"rendered_and_inserted", "planned_not_rendered", "deferred_with_reason"}
NAMED_ASSET_STATUS = {"rendered_and_inserted", "planned_not_rendered"}
FULL_COURSE_SCOPES = {"full_course", "full_course_express", "express", "full_course_build"}
WEEK_SLICE_SCOPES = {"week_slice", "author_week_slice", "single_week", "render_slice", "week", "one_week", "slice"}
EVAL_FALSE_EVIDENCE = {"eval_false_source", "eval_false", "source_only", "eval:false", "eval_false_chunk"}
ASSET_NONE = {"", "none", "n/a", "na", "null", "tbd", "todo"}
PLACEHOLDER_TEXT = {"", "tbd", "todo", "n/a", "na", "none", "?", "-", "--", "xxx", "pending"}
FINALIZED_STATUS = {"released", "certified", "approved", "production_ready", "passed_automated", "live", "public"}
TRUTHY = {"true", "yes", "on", "1"}
WEEK_RE = re.compile(r"(?:week|module|wk|unit)[-_ ]?0*(\d+)", re.I)


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _truthy(v):
    return v is True or str(v).strip().lower() in TRUTHY


def _is_ph(v):
    s = str(v).strip() if v is not None else ""
    return v is None or s == "" or s.startswith("<")


def _ph_text(v):
    s = str(v).strip() if v is not None else ""
    return v is None or s == "" or s.startswith("<") or s.lower() in PLACEHOLDER_TEXT or len(s) < 3


def _week_num(wid):
    m = WEEK_RE.search(str(wid))
    return int(m.group(1)) if m else None


def validate_summary(errs, warns, summary, require_full):
    if not isinstance(summary, dict):
        errs.append("visual_decision_summary is not a mapping")
        return
    rows = summary.get("weeks")
    if rows is None:
        rows = summary.get("modules")
    if not isinstance(rows, list) or not rows:
        errs.append("visual_decision_summary has ZERO visual decisions (weeks/modules missing or empty) — a "
                    "full-course visual pass records one decision per scheduled week")
        return
    decision_counts = {d: 0 for d in VALID_DECISIONS}
    week_nums, seen = [], set()
    for i, row in enumerate(rows, 1):
        tag = "week#%d" % i
        if not isinstance(row, dict):
            errs.append("%s: row is not a mapping" % tag)
            continue
        wid = row.get("week_id") or row.get("module_id") or row.get("week")
        if _is_ph(wid):
            errs.append("%s: missing week_id/module_id" % tag)
        else:
            tag = str(wid).strip()
            if tag in seen:
                errs.append("duplicate week_id %r" % tag)
            seen.add(tag)
            n = _week_num(wid)
            if n is None:
                if require_full:
                    warns.append("week_id %r does not parse to a week number (contiguity unchecked)" % wid)
            else:
                week_nums.append(n)
        dec = str(row.get("visual_need_decision", "")).strip().lower()
        if not dec:
            errs.append("%s: missing visual_need_decision (required|recommended|optional|not_needed)" % tag)
        elif dec not in VALID_DECISIONS:
            errs.append("%s: visual_need_decision %r not in %s" % (tag, dec, sorted(VALID_DECISIONS)))
        else:
            decision_counts[dec] += 1
        if _ph_text(row.get("rationale")):
            extra = " (a not_needed week must carry an EXPLICIT rationale)" if dec == "not_needed" else ""
            errs.append("%s: missing/placeholder rationale — every visual decision must record WHY%s" % (tag, extra))
        ps = str(row.get("planned_status", "")).strip().lower()
        if ps and ps not in VALID_PLANNED_STATUS:
            warns.append("%s: planned_status %r not in the known set %s" % (tag, ps, sorted(VALID_PLANNED_STATUS)))
        if dec in ASSET_BACKED:
            if not ps:
                errs.append("%s: %s row has no planned_status — it must reference a rendered/inserted asset, a "
                            "planned asset, or be deferred_with_reason" % (tag, dec))
            elif ps not in ASSET_REFERENCING_STATUS:
                errs.append("%s: %s row planned_status %r does not reference an asset/plan/deferral (%s)"
                            % (tag, dec, ps, sorted(ASSET_REFERENCING_STATUS)))
            asset = row.get("proposed_visual_artifact_id")
            asset_missing = _is_ph(asset) or str(asset).strip().lower() in ASSET_NONE
            ev = str(row.get("render_evidence", "")).strip().lower()
            eval_false = (ev in EVAL_FALSE_EVIDENCE or _truthy(row.get("eval_false_as_rendered"))
                          or _truthy(row.get("evidence_is_eval_false_source")))
            if ps in NAMED_ASSET_STATUS and asset_missing:
                errs.append("%s: %s row claims planned_status %r but names NO asset — an eval:false source "
                            "chunk is not a rendered figure; name the static asset" % (tag, dec, ps))
            if ps == "rendered_and_inserted" and eval_false:
                errs.append("%s: %s row treats an eval:false SOURCE chunk as rendered visual evidence "
                            "(render_evidence=%r) — a static rendered asset is required" % (tag, dec, ev))
        rs = str(row.get("release_status", "")).strip().lower()
        if rs in FINALIZED_STATUS:
            errs.append("%s: release_status %r finalizes a human-reserved release decision — a visual row "
                        "certifies nothing" % (tag, rs))
    if require_full:
        if week_nums:
            lo, hi = min(week_nums), max(week_nums)
            missing = [n for n in range(lo, hi + 1) if n not in set(week_nums)]
            if missing:
                errs.append("scheduled weeks are NOT contiguous — missing week number(s) %s between %d and %d "
                            "(a dropped week is the express-build skip this guard prevents)" % (missing, lo, hi))
            if lo != 1:
                warns.append("lowest week number is %d, not 1 (module offset — verify no early week was dropped)" % lo)
        declared, declared_key = None, None
        for k in ("scheduled_weeks", "term_weeks", "scheduled_modules", "scheduled_count"):
            if k in summary:
                try:
                    declared, declared_key = int(summary[k]), k
                except (TypeError, ValueError):
                    errs.append("%s is not an integer: %r" % (k, summary[k]))
                break
        if declared is not None and declared != len(rows):
            errs.append("%s = %d but %d visual-decision rows present — a scheduled week has no decision row"
                        % (declared_key, declared, len(rows)))
        totals = summary.get("totals")
        if isinstance(totals, dict):
            tsum = 0
            for k, v in totals.items():
                kk = str(k).strip().lower()
                try:
                    iv = int(v)
                except (TypeError, ValueError):
                    errs.append("totals.%s is not an integer: %r" % (k, v))
                    continue
                tsum += iv
                if kk in VALID_DECISIONS and iv != decision_counts.get(kk, 0):
                    errs.append("totals.%s = %d but %d %s rows present — the tally disagrees with the rows"
                                % (kk, iv, decision_counts.get(kk, 0), kk))
                elif kk not in VALID_DECISIONS:
                    warns.append("totals key %r is not a known visual_need_decision" % k)
            if tsum != len(rows):
                errs.append("totals sum to %d but %d rows present — tally/row drift" % (tsum, len(rows)))
        elif totals is not None:
            errs.append("totals must be a mapping of decision -> count")


def validate_run_report(errs, warns, doc):
    scope = str(doc.get("authoring_run_scope", "")).strip().lower()
    if not scope:
        errs.append("authoring_run_report has no authoring_run_scope (cannot decide whether a "
                    "visual_decision_summary is required)")
        return
    summary = doc.get("visual_decision_summary")
    has_ref = not _is_ph(doc.get("visual_decision_summary_ref"))
    # FAIL CLOSED on scope: only an EXPLICIT week-slice scope is exempt from the summary requirement. Any
    # other scope — a recognized full-course scope OR an unrecognized/mislabeled one (e.g. "full-course",
    # "full_course_private", "term") — REQUIRES the full-course summary, so a near-miss scope label can never
    # silently downgrade the BLOCK to a WARN (the exact express-build skip this guard exists to prevent).
    if scope in WEEK_SLICE_SCOPES:
        if summary is not None:
            validate_summary(errs, warns, summary, require_full=False)
        return
    if scope not in FULL_COURSE_SCOPES:
        warns.append("unrecognized authoring_run_scope %r — REQUIRING the full-course visual_decision_summary "
                     "(fail-closed; declare an explicit week-slice scope %s to carry only the relevant week)"
                     % (scope, sorted(WEEK_SLICE_SCOPES)))
    if summary is None:
        if has_ref:
            errs.append("full-course run report only REFERENCES a visual_decision_summary with no embedded "
                        "decisions — the run report must carry the per-week decisions inline (auditable)")
        else:
            errs.append("full-course run report (scope %r) carries NO visual_decision_summary — exactly the "
                        "express-build visual SKIP this guard prevents" % scope)
        return
    validate_summary(errs, warns, summary, require_full=True)


def validate(d):
    errs, warns = [], []
    if not isinstance(d, dict):
        return ["top-level YAML is not a mapping"], warns
    if str(d.get("status", "")).strip().lower() in FINALIZED_STATUS:
        errs.append("status %r finalizes a human-reserved outcome — a visual decision summary certifies nothing"
                    % d.get("status"))
    atype = str(d.get("schema_type", "")).strip()
    if atype == "authoring_run_report":
        validate_run_report(errs, warns, d)
    elif atype == "visual_decision_summary":
        scope = str(d.get("summary_scope", "full_course")).strip().lower()
        validate_summary(errs, warns, d, require_full=(scope not in WEEK_SLICE_SCOPES))
    else:
        errs.append("not a visual_decision_summary or authoring_run_report document (schema_type=%r)" % (atype or None))
    return errs, warns


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") in SCHEMAS]
    if not fx:
        return ["self-test found no visual_decision_summary / authoring_run_report fixtures"]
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
    print("check:visual_decision_summary (full-course visual-decision completeness; structural)")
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
