#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only assessment VALIDITY reconciliation (delivery / prompt-sufficiency / stimulus
semantics / rendered-review presence). Blocking. Exit 0 = clean. Reconciles AUTHOR DECLARATIONS for internal +
cross-surface consistency; it reads no prose, opens no image, recomputes no mathematics, does no NLP, and reads no
real private content. The rendered-review lens is verified for PRESENCE/coverage only — never inferred from
compilation or pagination.

Severity (mode = assessment_validity.mode; omitted -> required): legacy (no block) -> SKIP (not a pass); unknown
mode -> config ERROR; intentionally_absent -> layer SKIPPED but ERROR without a substantive rationale; optional ->
requires a substantive rationale, CONFIG findings stay ERROR, SUBSTANTIVE (content) findings downgrade to WARN,
timing WARN; required -> all families ERROR (timing WARN). Validity-mode governance fails closed.
"""
import os
import re
import sys

import _ap_doctrine as ap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_doctrine_fixtures")
CHECK_KEY = "ap_assessment_validity"
SCHEMA = "ap_validity"

DELIVERY_MODES = ("in_class_written", "take_home", "oral", "computer_based", "mixed")
RESPONSE_MEDIA = ("handwritten", "typed_prose", "latex_or_computer", "oral", "mixed")
WRITTEN_MEDIA = ("handwritten", "typed_prose", "latex_or_computer")
STIMULUS_ROLES = ("context", "geometry", "data", "qualitative_aid", "calculation_input")
TWO_SIDED = ("whole_line", "s_plane", "s_plane_strip", "real_line")
ONE_SIDED = ("half_line", "positive_half_line", "finite_disk")
INCOMPAT = {frozenset(("finite_disk", "infinite_radial")), frozenset(("half_line", "whole_line"))}
_CONFIG_MSG = ("must be a mapping", "must be a list", "not one of", "not a known role",
               "no resolvable delivery", "no item_sufficiency", "requires a substantive")
_DERIVE_RX = re.compile(r"(?:^|[^a-z])(nu\s*=\s*0|order[-\s]?zero|order\s*=\s*0|=\s*0\b)", re.I)


def _is_config(family, msg):
    return family in ("mode", "rendered_review") or any(k in msg for k in _CONFIG_MSG)


def _eff_delivery(member, default):
    d = dict(default or {})
    d.update(member.get("delivery") or {})
    return d


def _raw_findings(d):
    """Return raw (family, msg) findings; severity is applied by evaluate() per mode."""
    out = []
    default = d.get("assessment_delivery") or {}
    members = [m for m in (d.get("members") or []) if isinstance(m, dict)]

    for m in members:
        ref = str(m.get("card_ref") or "<no ref>")
        # --- delivery ---
        dv = _eff_delivery(m, default)
        if m.get("delivery") is not None and not isinstance(m.get("delivery"), dict):
            out.append(("delivery", "%s member delivery must be a mapping" % ref))
        dm = str(dv.get("delivery_mode") or "").strip().lower()
        rm = str(dv.get("response_medium") or "").strip().lower()
        if not dm or not rm:
            out.append(("delivery", "%s has no resolvable delivery_mode / response_medium" % ref))
        else:
            if dm not in DELIVERY_MODES:
                out.append(("delivery", "%s delivery_mode %r not one of %s" % (ref, dm, list(DELIVERY_MODES))))
            if rm not in RESPONSE_MEDIA:
                out.append(("delivery", "%s response_medium %r not one of %s" % (ref, rm, list(RESPONSE_MEDIA))))
            perms = {str(x).strip().lower() for x in (dv.get("permitted_resources") or [])}
            if dm == "oral" and rm in WRITTEN_MEDIA:
                out.append(("delivery", "%s oral assessment demands a written response medium (%s)" % (ref, rm)))
            if dm == "in_class_written" and rm == "latex_or_computer" and "software" not in perms:
                out.append(("delivery", "%s in_class_written with a latex_or_computer medium but software is not a permitted resource" % ref))
            if dm == "computer_based" and rm == "handwritten":
                out.append(("delivery", "%s computer_based delivery with a handwritten response medium" % ref))
        # timing (always WARN via family 'timing')
        est = dv.get("per_item_estimate_minutes")
        hi = 0
        if isinstance(est, list):
            for pair in est:
                if isinstance(pair, (list, tuple)) and len(pair) == 2 and isinstance(pair[1], (int, float)):
                    hi += pair[1]
        buf = dv.get("time_buffer_minutes") or 0
        nominal = dv.get("nominal_duration_minutes")
        if isinstance(nominal, (int, float)) and hi and (hi + buf) > nominal and not ap.substantive_rationale(dv.get("override_rationale")):
            out.append(("timing", "%s estimated required time %s+%s exceeds nominal %s with no substantive override_rationale" % (ref, hi, buf, nominal)))

        # --- prompt sufficiency (item_sufficiency) ---
        isuf = m.get("item_sufficiency")
        if isuf is None:
            out.append(("sufficiency", "%s has no item_sufficiency" % ref))
        elif not isinstance(isuf, list):
            out.append(("sufficiency", "%s item_sufficiency must be a list" % ref))
        else:
            for it in isuf:
                if not isinstance(it, dict):
                    out.append(("sufficiency", "%s item_sufficiency entry is not a mapping" % ref))
                    continue
                itemno = it.get("item")
                req = {str(x).strip().lower() for x in (it.get("requested_outputs") or [])}
                op = str(it.get("governing_operator_or_equation") or "").strip()
                params = [str(x).strip() for x in (it.get("supplied_data_parameters") or []) if str(x).strip()]
                domain = str(it.get("domain") or "").strip().lower()
                if "transformed_relation" in req and not op:
                    out.append(("sufficiency", "%s item %s requests a transformed_relation with no governing_operator_or_equation" % (ref, itemno)))
                if (req & {"roc", "strip", "order", "inversion_condition"}) and not op and not params:
                    out.append(("sufficiency", "%s item %s requests roc/strip/order/inversion with neither an operator nor supplied parameters" % (ref, itemno)))
                if "parity" in req and domain in ONE_SIDED:
                    conv = " ".join(str(x) for x in (it.get("conventions_needed") or [])) + " " + str(it.get("solution_route") or "")
                    if "extension" not in conv.lower():
                        out.append(("sufficiency", "%s item %s requests parity on a one-sided domain (%s) with no declared extension" % (ref, itemno, domain)))
                if "recognition_only" in req and "transformed_relation" in req and not op:
                    out.append(("sufficiency", "%s item %s recognition_only also demands a transformed_relation with no operator" % (ref, itemno)))

        # --- stimulus semantics ---
        for st in (m.get("stimulus_semantics") or []):
            if not isinstance(st, dict):
                out.append(("stimulus", "%s stimulus_semantics entry is not a mapping" % ref))
                continue
            sid = st.get("stimulus_id") or "<fig>"
            role = str(st.get("stimulus_role") or "").strip().lower()
            if role not in STIMULUS_ROLES:
                out.append(("stimulus", "%s stimulus %s stimulus_role %r not a known role" % (ref, sid, role)))
            allowed = {str(x).strip().lower() for x in (st.get("reveals_allowed") or [])}
            prohibited = {str(x).strip().lower() for x in (st.get("reveals_prohibited") or [])}
            shown = allowed | {str(x).strip().lower() for x in (st.get("visible_annotations") or [])}
            for p in prohibited & shown:
                out.append(("stimulus", "%s stimulus %s reveals a prohibited fact %r that is also shown (self-contradiction)" % (ref, sid, p)))
            # entity-count mismatch vs the item's declared entities_in_givens
            vis = st.get("visible_entities") or {}
            rel = st.get("relied_on_by") or st.get("anchor_question")
            for it in (m.get("item_sufficiency") or []):
                if not isinstance(it, dict):
                    continue
                if rel and str(it.get("item")) != str(rel) and it.get("item") not in (st.get("relied_on_by") or []):
                    continue
                giv = it.get("entities_in_givens") or {}
                for ent, n in (giv.items() if isinstance(giv, dict) else []):
                    if ent in vis and str(vis[ent]) != str(n):
                        out.append(("stimulus", "%s stimulus %s shows %s=%s but item givens declare %s=%s (entity-count mismatch)" % (ref, sid, ent, vis[ent], ent, n)))
                for ann in (it.get("references_annotations") or []):
                    if str(ann).strip() and str(ann).strip() not in [str(a).strip() for a in (st.get("visible_annotations") or [])]:
                        out.append(("stimulus", "%s item references annotation %r absent from stimulus %s visible_annotations" % (ref, ann, sid)))
                idom = str(it.get("domain") or "").strip().lower()
                sdom = str(st.get("domain_geometry") or "").strip().lower()
                if idom and sdom and frozenset((idom, sdom)) in INCOMPAT:
                    out.append(("stimulus", "%s stimulus %s geometry %r incompatible with item domain %r" % (ref, sid, sdom, idom)))
                # a schematic-coordinate figure that shows a derive-target value
                if str(st.get("coordinates") or "").strip().lower() == "exact":
                    for tgt in prohibited:
                        if _DERIVE_RX.search(tgt):
                            out.append(("stimulus", "%s stimulus %s states a derive-target value %r the item asks to derive" % (ref, sid, tgt)))

    # --- rendered-semantic-review presence/coverage (config family) ---
    produced_refs = [str(m.get("card_ref") or "").strip() for m in members if str(m.get("card_ref") or "").strip()]
    rr = d.get("rendered_semantic_review")
    if produced_refs:
        if not rr:
            out.append(("rendered_review", "no rendered_semantic_review record but produced members exist"))
        else:
            covered = {str(x).strip() for x in (rr.get("covers_produced") or [])}
            covered |= {str(r.get("artifact_ref") or "").strip() for r in (rr.get("reviews") or []) if isinstance(r, dict)}
            for ref in produced_refs:
                if ref not in covered:
                    out.append(("rendered_review", "produced member %r is not covered by the rendered_semantic_review" % ref))
    return out


def evaluate(d):
    av = d.get("assessment_validity")
    if av is None:
        return []  # legacy: not validated (a labelled SKIP, never a pass)
    if not isinstance(av, dict):
        return [("error", "assessment_validity must be a mapping")]
    mode = str(av.get("mode") or "required").strip().lower()  # omitted normalizes to required
    if mode not in ap.VALIDITY_MODES:
        return [("error", "assessment_validity_mode %r not one of %s" % (mode, list(ap.VALIDITY_MODES)))]
    if mode == "intentionally_absent":
        if not ap.substantive_rationale(av.get("rationale")):
            return [("error", "intentionally_absent assessment_validity requires a substantive rationale")]
        return []  # deliberately not performed (labelled), not a pass
    findings = []
    if mode == "optional" and not ap.substantive_rationale(av.get("rationale")):
        findings.append(("error", "optional assessment_validity requires a substantive rationale"))
    for family, msg in _raw_findings(d):
        if family == "timing":
            findings.append(("warn", msg))
        elif mode == "required":
            findings.append(("error", msg))
        else:  # optional: config stays ERROR, content -> WARN
            findings.append(("error" if _is_config(family, msg) else "warn", msg))
    return findings


def main(argv):
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--path")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--strict", action="store_true")
    a = p.parse_args(argv)
    print("check:ap_assessment_validity (delivery / prompt-sufficiency / stimulus / rendered-review; blocking required)")
    if a.path:
        findings = evaluate(ap.load_yaml(a.path))
        errors = [m for s, m in findings if s == "error"]
        for s, m in findings:
            print("  %s: %s" % ("ERROR" if s == "error" else "WARNING", m))
        print("RESULT: %d ERROR, %d WARNING" % (len(errors), len(findings) - len(errors)))
        return 1 if errors else 0
    errs = ap.run_self_test(FIXDIR, SCHEMA, CHECK_KEY, evaluate)
    for e in errs:
        print("  ERROR (detector):", e)
    print("RESULT: %d detector ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
