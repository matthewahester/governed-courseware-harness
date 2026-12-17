#!/usr/bin/env python3
"""check:page_observed_visual_evidence — read-only reconciliation of a course page's VISUAL and EXECUTABLE
evidence against the plan that declared it and the profile composition that was selected for it.

    declared visual plan / executable-claims record   (the declaration)
                        versus
    independently observed artifact                   (scripts/_artifact_observation.py)

WHAT THIS RESTORES, AND WHY IT COULD NOT WORK BEFORE. Three v3 checks in this area were reading records the
Authoring runtime wrote from its own request, and one had no producer at all
(migration/v2-v3-enforcement-comparison.2026-07-29.yml):

  * `check:week_visual_links` reconciled `visual_plan_ids` against `page_visual_ids`, and the runtime derived
    BOTH from the same request field — so zero findings was guaranteed by construction;
  * `page_source_only` was consumed by that check but its only producer was the literal `[]`, while the
    runbook still named it a stop condition, so a runbook promised a guard that could not fire;
  * `public_claim_lines` was author-supplied, so a page could promise numbers while declaring none.

Every one of those now compares a declaration against the artifact. A declared visual that does not appear on
the page is drift; plotting source with no rendered output is reported from the artifact; claim lines are
DETECTED in the page text by a ported grammar that executes nothing.

PROPERTIES REPORTED, each with its own ladder disposition and an evidence reference:

    declared_visual_observed      every visual the plan promised is observed in the artifact
    visual_source_vs_rendered     every LOCAL asset target the source names resolves to a file
    source_without_output         plotting source shown with neither execution nor a paired rendered visual
    interpretation_cues           an explanatory carrier sits beside each observed visual
    executable_claim_evidence     detected numeric promises have an evidence record, and it is not stale
    claim_evidence_integrity      what a record cites is attributable to the artifact
    visual_frequency              observed visual count against the family profile's advisory target

WHAT IT REFUSES TO DO, IN THE LAYER'S OWN VOCABULARY (control_profile:base_invariant,
settings.evidence_observation_policy). Seven distinct things were once carried by the phrase "rendered
output", and the shorter phrase overstated the longer one:

    source_declaration_observed        YES — the artifact's own bytes declare the construct
    local_output_asset_probe           YES — within the artifact root only, existence only
    render_time_output_disposition     NOT EVALUATED — a `#| label: fig-*` chunk's output exists only after
                                       Quarto runs, and is reported not_evaluated, NEVER `absent`
    final_rendering_inspected          NO — nothing here opens a rendered HTML or PDF
    code_execution_performed           NO — nothing here executes an observed chunk
    interpretation_evidence_observed   carrier presence, kind, distance, and length ONLY
    interpretation_quality             HUMAN-RESERVED — never observed, never scored

So `visual_source_vs_rendered: passed_automated` means every LOCAL asset target resolves. It does not mean a
figure renders, renders correctly, or is accessible. Unexecuted code is never counted as rendered evidence —
that refusal is v2 doctrine and is preserved literally. Where evidence is unavailable the property is
reported `not_started` or `not_applicable` WITH its reason, never upgraded to a pass.

THE CLAIM-INTEGRITY THRESHOLDS COME FROM THE INVARIANT LAYER, NOT FROM THE COURSE. `minimum_anchor_length`,
`blanket_anchor_distinct_line_limit` and the two numeric tolerances are read from
`settings.claim_evidence_integrity` on the base profile, a group no descendant may re-declare. They decide
whether evidence counts, not what a course looks like, and two of them are ceilings whose weakening would
have read as a tightening to the resolver's direction test.

Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _artifact_observation as ao  # noqa: E402
import _check_accounting as acct  # noqa: E402
import _observed_expectations as exp  # noqa: E402
import _page_benchmarks as bench  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCHDIR = os.path.join(ROOT, "examples", "page_observation_benchmarks")
CHECK_ID = "check:page_observed_visual_evidence"


def _prop(name, status, reason=None, evidence_ref=None, observed=None, expected=None, source=None):
    row = {"property": name, "status": status}
    if reason:
        row["status_reason"] = reason
    if evidence_ref:
        row["evidence_ref"] = evidence_ref
    if observed is not None:
        row["observed"] = observed
    if expected is not None:
        row["expected"] = expected
    if source:
        row["expectation_source"] = source
    return row


def _posture_status(posture):
    return "blocked" if posture == "structural" else "warning"


# Carried on EVERY interpretation row, passing or not. A carrier that is present and long enough is the most
# tempting row in this whole check to over-read: it looks like "the figure is explained", and what was
# actually observed is that some text of an accepted kind sits nearby and is not too short. Saying so on the
# passing row costs one line and removes the only reading of it that would be wrong.
_INTERPRETATION_LIMIT_NOTE = (
    "structural adjacency only: carrier presence, kind, distance, and length. Whether the interpretation is "
    "correct, clear, or adequate is HUMAN-RESERVED and is not observed here. v2's INTERPRETATION_CUES keyword "
    "list is deliberately not ported (control:multiple_representations_visual_reasoning is reviewer-owned).")


def _ref(observation, line=None):
    path = (observation.get("provenance") or {}).get("artifact_path") or "?"
    return "%s:%s" % (path, line) if line else path


def attribute_declared_visuals(observation, declared_visuals):
    """Which declared visual ids are EVIDENCED on the artifact, and by what signal.

    The attribution rules are curriculum-agent-v2's, from check_page_visual_evidence: a planned artifact is
    evidenced by an explicit id/anchor, by its asset target path, or by a caption fragment. They are
    deliberately conservative — no loose id matching — because a generous match would let a declaration
    attribute itself to an unrelated figure, which is the tautology this check exists to remove.

    Returns (attribution, unattributed_declared, unplanned_observed).
    """
    visuals = [v for v in (observation.get("visuals") or {}).get("declared", [])
               if not v.get("nested_in_figure_div")]
    attribution, unattributed = {}, []
    claimed = set()
    for decl in declared_visuals:
        vid = str(decl.get("visual_id") or decl.get("id") or "").strip()
        if not vid:
            continue
        target = str(decl.get("asset_target_path") or decl.get("target") or "").strip()
        caption = " ".join(str(decl.get("caption") or "").split())[:40].lower()
        hit = None
        for v in visuals:
            if v.get("identified") and (v.get("anchor") == vid or v.get("visual_id") == vid):
                hit = (v, "anchor_or_id")
                break
        if hit is None and target:
            for v in visuals:
                vt = str(v.get("target") or "")
                if vt and (vt == target or vt.endswith("/" + target.lstrip("./"))
                           or target.endswith(vt.lstrip("./"))):
                    hit = (v, "asset_target_path")
                    break
        if hit is None and caption and len(caption) > 8:
            for v in visuals:
                blob = " ".join(str(v.get("caption_text") or "").split()).lower()
                if caption in blob:
                    hit = (v, "caption_fragment")
                    break
        if hit is None:
            unattributed.append(vid)
        else:
            v, signal = hit
            attribution[vid] = {"observed_visual_id": v["visual_id"], "signal": signal,
                                "line": v["line_start"], "kind": v["kind"],
                                "rendered_output": (v.get("rendered_output") or {}).get("status")}
            claimed.add(v["visual_id"])
    unplanned = sorted(v["visual_id"] for v in visuals
                       if v["visual_id"] not in claimed and v.get("identified"))
    return attribution, sorted(unattributed), unplanned


# =====================================================================================================
# CLAIM-INTEGRITY classification.
#
# The six distinguishable states, kept distinct because collapsing any two of them would hide a different
# failure. They are outcomes of comparing an evidence RECORD against the OBSERVED artifact; none of them is a
# judgment about whether an explanation is pedagogically or mathematically adequate, which stays reviewer-owned.
#
#   supported            the record's anchor locates artifact line(s), is not blanket-anchored, and the value
#                        it claims really appears among the numbers on those lines within tolerance
#   unsupported          the artifact promises a number that NO record entry covers
#   anchor_not_on_page   the record cites an anchor that locates nothing in the artifact — v2's `orphan`
#   claim_not_on_page    the anchor locates lines, but the claimed value is not among their numbers — the
#                        record evidences a promise the page does not make (v2's `claim_not_on_page`)
#   blanket_anchor       one anchor matches too many distinct detected claim lines to attribute anything —
#                        v2's AMBIGUOUS_ANCHOR_LINES refusal. Refused coverage outright, never granted it
#   not_evaluated        the record says the claim was not run, so there is nothing to attribute
CLAIM_SUPPORTED = "supported"
CLAIM_UNSUPPORTED = "unsupported"
CLAIM_ANCHOR_NOT_ON_PAGE = "anchor_not_on_page"
CLAIM_NOT_ON_PAGE = "claim_not_on_page"
CLAIM_BLANKET_ANCHOR = "blanket_anchor"
CLAIM_NOT_EVALUATED = "not_evaluated"
CLAIM_STATES = (CLAIM_SUPPORTED, CLAIM_UNSUPPORTED, CLAIM_ANCHOR_NOT_ON_PAGE, CLAIM_NOT_ON_PAGE,
                CLAIM_BLANKET_ANCHOR, CLAIM_NOT_EVALUATED)
# The states that are integrity FAILURES rather than merely unevaluated.
CLAIM_FAILURE_STATES = (CLAIM_ANCHOR_NOT_ON_PAGE, CLAIM_NOT_ON_PAGE, CLAIM_BLANKET_ANCHOR)


def _norm_text(value):
    return re.sub(r"\s+", " ", str(value or "")).strip().lower()


def _as_float(value):
    try:
        return float(str(value).replace("{,}", "").replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def classify_claims(observation, record, thresholds):
    """Classify every record claim entry, and every detected claim line, against the OBSERVED artifact.

    Generalised past v2's R-only scope: the artifact's numeric-line index and detected claim lines come from
    the shared observer, which scans every governed executable language plus prose, captions, and verification
    prose. Nothing here executes anything.

    `thresholds` supplies `minimum_anchor_length`, `blanket_anchor_distinct_line_limit`,
    `numeric_tolerance_relative_max` and `numeric_tolerance_absolute_floor` from the resolved composition. A
    missing threshold is returned as an unmet requirement rather than defaulted.
    """
    execu = observation.get("executable") or {}
    detected = execu.get("detected_claim_lines") or []
    numeric_lines = execu.get("numeric_lines") or []
    min_anchor = thresholds.get("minimum_anchor_length")
    blanket_limit = thresholds.get("blanket_anchor_distinct_line_limit")
    tol_rel = thresholds.get("numeric_tolerance_relative_max")
    tol_abs = thresholds.get("numeric_tolerance_absolute_floor")
    missing = [k for k, v in (("minimum_anchor_length", min_anchor),
                              ("blanket_anchor_distinct_line_limit", blanket_limit),
                              ("numeric_tolerance_relative_max", tol_rel),
                              ("numeric_tolerance_absolute_floor", tol_abs)) if v is None]
    if missing:
        return {"unmet_thresholds": missing, "rows": [], "counts": {}, "uncovered": []}

    entries = [c for c in (record.get("records") or record.get("claims") or []) if isinstance(c, dict)]
    detected_norm = [(d, _norm_text(d.get("text"))) for d in detected]

    def anchor_hits_detected(anchor_norm):
        return {d["line"] for d, txt in detected_norm if anchor_norm and anchor_norm in txt}

    def anchor_hits_numeric(anchor_norm):
        return [row for row in numeric_lines if anchor_norm and anchor_norm in _norm_text(row.get("text"))]

    rows, covered = [], set()
    for index, entry in enumerate(entries):
        cid = str(entry.get("claim_id") or entry.get("id") or "claim[%d]" % index)
        anchor = str(entry.get("anchor") or "").strip()
        anchor_norm = _norm_text(anchor)
        claimed = _as_float(entry.get("claimed_value"))
        status = _norm_text(entry.get("status"))
        row = {"claim_id": cid, "anchor": anchor[:120], "declared_status": status or None,
               "claimed_value": entry.get("claimed_value")}
        if len(anchor) < int(min_anchor):
            # Too short to responsibly locate anything. Treated as an anchor that locates nothing rather than
            # silently skipped, which is what v2's ANCHOR_MIN_LEN filter amounted to.
            row.update({"state": CLAIM_ANCHOR_NOT_ON_PAGE,
                        "reason": "anchor %r is shorter than the selected minimum of %s characters, so it "
                                  "cannot responsibly locate a claim in the artifact" % (anchor, min_anchor)})
            rows.append(row)
            continue
        hit_detected = anchor_hits_detected(anchor_norm)
        hit_numeric = anchor_hits_numeric(anchor_norm)
        if len(hit_detected) >= int(blanket_limit):
            row.update({"state": CLAIM_BLANKET_ANCHOR, "matched_detected_lines": sorted(hit_detected),
                        "reason": "anchor matches %d distinct detected claim line(s) (limit %s) — a genuine "
                                  "evidence anchor pins ONE claim, so a broad anchor is refused coverage "
                                  "rather than granted it" % (len(hit_detected), blanket_limit)})
            rows.append(row)
            continue
        if not hit_numeric:
            row.update({"state": CLAIM_ANCHOR_NOT_ON_PAGE,
                        "reason": "the anchor locates no line in the observed artifact, so the record cites "
                                  "evidence that is not attributable to this page"})
            rows.append(row)
            continue
        row["matched_lines"] = [r["line"] for r in hit_numeric]
        if status == "not_run":
            row.update({"state": CLAIM_NOT_EVALUATED,
                        "reason": "the record states this claim was not run, so there is no captured value to "
                                  "attribute; execution was not evaluated here and this observer runs nothing"})
            rows.append(row)
            covered |= set(hit_detected)
            continue
        if claimed is None:
            row.update({"state": CLAIM_NOT_EVALUATED,
                        "reason": "the record's claimed_value is not numeric, so it cannot be reconciled "
                                  "against the numbers the artifact carries"})
            rows.append(row)
            covered |= set(hit_detected)
            continue
        tolerance = max(_as_float(entry.get("tolerance")) or 0.0, 0.0)
        ceiling = max(float(tol_rel) * abs(claimed), float(tol_abs))
        effective = min(tolerance, ceiling)
        numbers = [n for r in hit_numeric for n in (r.get("numbers") or [])]
        if numbers and not any(abs(n - claimed) <= effective + 1e-9 + 1e-6 * abs(claimed) for n in numbers):
            row.update({"state": CLAIM_NOT_ON_PAGE, "observed_numbers": numbers[:12],
                        "effective_tolerance": effective,
                        "reason": "claimed_value %s does not appear, within the effective tolerance %s, among "
                                  "the numbers on the artifact line(s) this anchor pins — the record evidences "
                                  "a promise the page does not make" % (entry.get("claimed_value"), effective)})
            rows.append(row)
            continue
        row.update({"state": CLAIM_SUPPORTED, "observed_numbers": numbers[:12],
                    "effective_tolerance": effective,
                    "reason": "the anchor pins artifact line(s) whose numbers include the claimed value "
                              "within the effective tolerance. This establishes ATTRIBUTION, never "
                              "correctness — the sign-off stays human-reserved."})
        rows.append(row)
        covered |= set(hit_detected)

    uncovered = [d for d in detected if d["line"] not in covered]
    counts = {state: sum(1 for r in rows if r["state"] == state) for state in CLAIM_STATES}
    counts["uncovered_detected_claims"] = len(uncovered)
    return {"unmet_thresholds": [], "rows": rows, "counts": counts, "uncovered": uncovered}


def evaluate(observation, resolved, declared=None):
    """Reconcile one observed artifact's visual/executable evidence. Returns (errors, warnings, properties)."""
    errors, warnings, properties = [], [], []
    declared = declared or {}
    vis = observation.get("visuals") or {}
    execu = observation.get("executable") or {}
    counted = [v for v in (vis.get("declared") or []) if not v.get("nested_in_figure_div")]

    declared_visuals = declared.get("visual_artifacts") or declared.get("visuals") or []
    if isinstance(declared_visuals, dict):
        declared_visuals = [declared_visuals]

    # ---------------------------------------------------------------------------------------------
    # declared_visual_observed — the anti-tautology property
    # ---------------------------------------------------------------------------------------------
    posture = exp.posture(resolved, "visual_evidence")
    # Two DIFFERENT expectations, previously carried by one key that named neither of them accurately.
    # `reconcile_declared` governs whether a PLAN's promised visual must appear in the artifact;
    # `asset_must_resolve` governs whether a LOCAL asset target named in the source must exist on disk.
    # Neither is a claim about rendering: see control_profile:base_invariant evidence_observation_policy.
    reconcile_declared = exp.value(resolved, "visual_evidence",
                                   "declared_visual_must_be_observed_in_artifact")
    asset_must_resolve = exp.value(resolved, "visual_evidence", "local_output_asset_must_resolve")
    if not declared_visuals:
        properties.append(_prop(
            "declared_visual_observed", "not_applicable",
            reason="the supplied plan declares no visual artifact, so there is no declaration to reconcile "
                   "against the artifact. This is NOT a finding that the page's visuals are accounted for.",
            evidence_ref=_ref(observation),
            observed={"observed_visuals": sorted(v["visual_id"] for v in counted)}))
        attribution, unattributed, unplanned = {}, [], []
    else:
        attribution, unattributed, unplanned = attribute_declared_visuals(observation, declared_visuals)
        if unplanned:
            warnings.append("visual drift: labelled page visual(s) %s are not reconciled to any declared plan "
                            "artifact (unplanned — review)" % ", ".join(unplanned))
        if unattributed:
            msg = ("declared visual(s) %s do not appear on the artifact: no id/anchor, asset-target, or "
                   "caption signal ties the declaration to anything the page contains"
                   % ", ".join(unattributed))
            status = _posture_status(posture)
            (errors if status == "blocked" else warnings).append(msg)
            properties.append(_prop(
                "declared_visual_observed", status, reason=msg, evidence_ref=_ref(observation),
                observed={"attributed": attribution,
                          "observed_visuals": sorted(v["visual_id"] for v in counted)},
                expected={"declared_visual_ids": [str(d.get("visual_id") or d.get("id"))
                                                  for d in declared_visuals],
                          "declared_visual_must_be_observed_in_artifact": reconcile_declared},
                source=exp.source_of(resolved, "visual_evidence",
                                     "declared_visual_must_be_observed_in_artifact")))
        else:
            properties.append(_prop(
                "declared_visual_observed", "passed_automated", evidence_ref=_ref(observation),
                observed={"attributed": attribution}, expected={"declared": len(declared_visuals)}))

    # ---------------------------------------------------------------------------------------------
    # visual_source_vs_rendered — does the referenced output actually exist?
    # ---------------------------------------------------------------------------------------------
    absent = vis.get("rendered_output_absent") or []
    observed_ok = vis.get("rendered_output_observed") or []
    unevaluated = vis.get("rendered_output_not_evaluated") or []
    probed = (observation.get("provenance") or {}).get("asset_existence_probed")
    if not counted:
        properties.append(_prop(
            "visual_source_vs_rendered", "not_applicable",
            reason="the artifact declares no visual construct, so there is no source-to-output relationship "
                   "to reconcile",
            evidence_ref=_ref(observation)))
    elif not probed:
        properties.append(_prop(
            "visual_source_vs_rendered", "not_started",
            reason="asset-existence probing was disabled for this observation, so whether the referenced "
                   "outputs exist was NOT evaluated; %d visual construct(s) were observed in source"
                   % len(counted),
            evidence_ref=_ref(observation), observed={"counted_visuals": len(counted)}))
    elif absent:
        first = next((v for v in counted if v["visual_id"] in absent), None)
        msg = ("local output asset does not resolve: %d declared visual(s) reference a local asset file that "
               "does not exist inside the artifact root: %s" % (len(absent), ", ".join(absent)))
        status = _posture_status(posture) if asset_must_resolve else "warning"
        (errors if status == "blocked" else warnings).append(msg)
        properties.append(_prop(
            "visual_source_vs_rendered", status, reason=msg,
            evidence_ref=_ref(observation, first["line_start"] if first else None),
            observed={"local_output_asset_resolved": observed_ok,
                      "local_output_asset_absent": absent,
                      "render_time_output_not_evaluated": unevaluated},
            expected={"local_output_asset_must_resolve": asset_must_resolve,
                      "final_rendering_inspected": False, "code_execution_performed": False},
            source=exp.source_of(resolved, "visual_evidence", "local_output_asset_must_resolve")))
    else:
        row = _prop("visual_source_vs_rendered", "passed_automated", evidence_ref=_ref(observation),
                    observed={"local_output_asset_resolved": observed_ok,
                              "render_time_output_not_evaluated": unevaluated},
                    expected={"local_output_asset_must_resolve": asset_must_resolve,
                              "final_rendering_inspected": False, "code_execution_performed": False})
        if unevaluated:
            # Stated, not swallowed. A construct whose output is produced at render time cannot be verified
            # by a source observer, and saying so is the difference between evidence and a clean-looking gap.
            # A whole published course (bayesian-statistics) builds every figure this way, so this note is the
            # ordinary case for one legitimate construction, not an edge condition.
            row["notes"] = ["%d observed visual(s) produce their output at render time or reference it "
                            "non-locally, so no local asset could be probed and their output is NOT "
                            "EVALUATED — never `absent`: %s" % (len(unevaluated), ", ".join(unevaluated))]
        # The two limits, restated on every clean row rather than only in prose. `passed_automated` here
        # means "every LOCAL asset target resolves", and a reader must not be able to mistake that for
        # "the figures render" or "the code ran".
        row.setdefault("notes", []).append(
            "no final Quarto HTML/PDF rendering was inspected and no observed chunk was executed "
            "(control_profile:base_invariant evidence_observation_policy)")
        properties.append(row)

    # ---------------------------------------------------------------------------------------------
    # source_without_output — v2's detector, restored with a real producer
    # ---------------------------------------------------------------------------------------------
    swo_rows = vis.get("source_without_output") or []
    findings = [r for r in swo_rows if r.get("status") == "source_without_output"]
    paired = [r for r in swo_rows if r.get("status") == "paired_with_rendered_visual"]
    reported = exp.value(resolved, "visual_evidence", "source_without_output_reported")
    plotting_blocks = [b for b in (execu.get("code_blocks") or []) if b.get("has_plot_call")]
    if not plotting_blocks:
        properties.append(_prop(
            "source_without_output", "not_applicable",
            reason="the artifact contains no code block that draws anything, so there is no shown-but-not-run "
                   "plotting source to evaluate",
            evidence_ref=_ref(observation)))
    elif reported is None:
        properties.append(_prop(
            "source_without_output", "not_started",
            reason="the resolved composition states no source_without_output expectation; %d plotting "
                   "chunk(s) were observed but no disposition was selected" % len(plotting_blocks),
            evidence_ref=_ref(observation)))
    elif findings:
        msg = ("source_without_output: %d plotting chunk(s) are shown with neither execution nor a paired "
               "rendered visual — shown-but-not-run code is a lab activity, not rendered visual evidence "
               "(lines %s)" % (len(findings), ", ".join(str(r["chunk_line"]) for r in findings)))
        status = _posture_status(posture)
        (errors if status == "blocked" else warnings).append(msg)
        properties.append(_prop(
            "source_without_output", status, reason=msg,
            evidence_ref=_ref(observation, findings[0]["chunk_line"]),
            observed={"source_without_output": findings, "paired": len(paired)},
            expected={"source_without_output_reported": True},
            source=exp.source_of(resolved, "visual_evidence", "source_without_output_reported")))
    else:
        row = _prop("source_without_output", "passed_automated", evidence_ref=_ref(observation),
                    observed={"plotting_chunks": len(plotting_blocks), "paired": len(paired)},
                    expected={"source_without_output_reported": True})
        if paired:
            row["notes"] = ["%d shown-but-not-run plotting chunk(s) are paired with an adjacent rendered "
                            "visual, which is the produced corpus's deliberate code+output pattern and is "
                            "not a finding" % len(paired)]
        properties.append(row)

    # ---------------------------------------------------------------------------------------------
    # interpretation_cues — structural adjacency only; v2's keyword list is NOT ported
    # ---------------------------------------------------------------------------------------------
    interp = vis.get("interpretation") or []
    interp_required = exp.value(resolved, "interpretation", "required_near_visual")
    min_words = exp.value(resolved, "interpretation", "minimum_carrier_words")
    interp_posture = exp.posture(resolved, "interpretation")
    if not counted:
        properties.append(_prop(
            "interpretation_cues", "not_applicable",
            reason="the artifact declares no visual, so there is no visual for interpretation prose to sit "
                   "beside",
            evidence_ref=_ref(observation)))
    elif interp_required is None:
        properties.append(_prop(
            "interpretation_cues", "not_started",
            reason="the resolved composition states no interpretation expectation, so carriers were observed "
                   "but compared against nothing",
            evidence_ref=_ref(observation)))
    else:
        missing = [r for r in interp if r.get("status") == ao.EVIDENCE_ABSENT]
        thin = [r for r in interp
                if r.get("status") == ao.EVIDENCE_OBSERVED and min_words is not None
                and (r.get("carrier_words") or 0) < min_words]
        if missing or thin:
            bits = []
            if missing:
                bits.append("%d visual(s) have no explanatory carrier within the selected distance: %s"
                            % (len(missing), ", ".join(r["visual_id"] for r in missing)))
            if thin:
                bits.append("%d visual(s) have a carrier shorter than the selected %d-word expectation: %s"
                            % (len(thin), min_words, ", ".join(r["visual_id"] for r in thin)))
            msg = "interpretation: " + "; ".join(bits)
            status = _posture_status(interp_posture)
            (errors if status == "blocked" else warnings).append(msg)
            row = _prop(
                "interpretation_cues", status, reason=msg,
                evidence_ref=_ref(observation, (missing or thin)[0].get("visual_line")),
                observed={"interpretation_evidence_observed": "structural_adjacency_only",
                          "carriers": interp},
                expected={"required_near_visual": True, "minimum_carrier_words": min_words,
                          "interpretation_quality": "human_reserved"},
                source=exp.source_of(resolved, "interpretation", "required_near_visual"))
            row["notes"] = [_INTERPRETATION_LIMIT_NOTE]
            properties.append(row)
        else:
            row = _prop(
                "interpretation_cues", "passed_automated", evidence_ref=_ref(observation),
                observed={"interpretation_evidence_observed": "structural_adjacency_only",
                          "carriers": [{"visual_id": r["visual_id"], "carrier_kind": r.get("carrier_kind"),
                                        "carrier_words": r.get("carrier_words"),
                                        "distance_lines": r.get("distance_lines")} for r in interp]},
                expected={"minimum_carrier_words": min_words,
                          "interpretation_quality": "human_reserved"},
                source=exp.source_of(resolved, "interpretation", "minimum_carrier_words"))
            row["notes"] = [_INTERPRETATION_LIMIT_NOTE]
            properties.append(row)

    # ---------------------------------------------------------------------------------------------
    # executable_claim_evidence — detection is OBSERVED; the record is checked against the page digest
    # ---------------------------------------------------------------------------------------------
    detected = execu.get("detected_claim_lines") or []
    detection_mode = exp.value(resolved, "executable_evidence", "claim_detection")
    evidence_required = exp.value(resolved, "executable_evidence",
                                  "claim_evidence_required_when_claims_detected")
    staleness_checked = exp.value(resolved, "executable_evidence",
                                  "evidence_staleness_checked_against_page_digest")
    exec_posture = exp.posture(resolved, "executable_evidence")
    record = declared.get("executable_claims_evidence") or declared.get("execution_evidence")
    page_digest = (observation.get("provenance") or {}).get("source_digest")
    if detection_mode != "observed":
        properties.append(_prop(
            "executable_claim_evidence", "not_started",
            reason="the resolved composition does not select observed claim detection (claim_detection=%r), "
                   "so the artifact's numeric promises were not derived from its text" % detection_mode,
            evidence_ref=_ref(observation)))
    elif not detected:
        properties.append(_prop(
            "executable_claim_evidence", "not_applicable",
            reason="the claim grammar detected no concrete numeric promise in the artifact, so there is no "
                   "claim for an execution record to evidence. This is NOT a finding that the page's numbers "
                   "are verified.",
            evidence_ref=_ref(observation), observed={"detected_claims": 0}))
    elif not record:
        msg = ("executable claims: the grammar detected %d numeric promise(s) in the artifact (lines %s) but "
               "no executable-claims evidence record was supplied — a page may not promise numbers nobody has "
               "checked" % (len(detected), ", ".join(str(c["line"]) for c in detected[:6])))
        status = _posture_status(exec_posture) if evidence_required else "warning"
        (errors if status == "blocked" else warnings).append(msg)
        properties.append(_prop(
            "executable_claim_evidence", status, reason=msg,
            evidence_ref=_ref(observation, detected[0]["line"]),
            observed={"detected_claims": len(detected),
                      "claim_lines": [c["line"] for c in detected],
                      "categories": sorted({c["category"] for c in detected})},
            expected={"claim_evidence_required_when_claims_detected": evidence_required},
            source=exp.source_of(resolved, "executable_evidence",
                                 "claim_evidence_required_when_claims_detected")))
    else:
        declared_digest = str(record.get("source_digest") or "").strip().lower()
        if staleness_checked and declared_digest and declared_digest != page_digest:
            msg = ("executable claims: the supplied evidence record cites source_digest %s but the artifact's "
                   "observed digest is %s — the record evidences a different version of this page (stale)"
                   % (declared_digest[:12], (page_digest or "")[:12]))
            status = _posture_status(exec_posture)
            (errors if status == "blocked" else warnings).append(msg)
            properties.append(_prop(
                "executable_claim_evidence", status, reason=msg, evidence_ref=_ref(observation),
                observed={"observed_digest": page_digest, "record_digest": declared_digest,
                          "detected_claims": len(detected)},
                expected={"evidence_staleness_checked_against_page_digest": True},
                source=exp.source_of(resolved, "executable_evidence",
                                     "evidence_staleness_checked_against_page_digest")))
        elif staleness_checked and not declared_digest:
            msg = ("executable claims: the supplied evidence record cites no source_digest, so it cannot be "
                   "tied to this artifact's text and its freshness was not evaluated")
            warnings.append(msg)
            properties.append(_prop(
                "executable_claim_evidence", "not_started", reason=msg, evidence_ref=_ref(observation),
                observed={"detected_claims": len(detected), "observed_digest": page_digest},
                expected={"evidence_staleness_checked_against_page_digest": True}))
        else:
            properties.append(_prop(
                "executable_claim_evidence", "passed_automated", evidence_ref=_ref(observation),
                observed={"detected_claims": len(detected), "observed_digest": page_digest},
                expected={"claim_evidence_required_when_claims_detected": evidence_required}))

    # ---------------------------------------------------------------------------------------------
    # claim_evidence_integrity — v2's claim_not_on_page and blanket-anchor refusal, restored
    #
    # Kept as its OWN property rather than folded into executable_claim_evidence above. That property asks
    # whether an evidence record EXISTS and still tracks the page; this one asks whether what it cites is
    # actually attributable to the artifact. They fail for different reasons and a reader needs to know which.
    # ---------------------------------------------------------------------------------------------
    # Read from the INVARIANT EVIDENCE-POLICY LAYER, not from the course-style layer. These four decide
    # whether a piece of evidence counts, not what a course looks like, so they live in a locked group on
    # control_profile:base_invariant that no descendant may re-declare in either direction. Reading them from
    # `executable_evidence` would have let a course-family child move the evidence bar (see that group's
    # `relocation_reasoning`). A composition that omits one still reports `not_started` with its reason —
    # nothing is defaulted here, exactly as before.
    thresholds = {k: exp.value(resolved, "claim_evidence_integrity", k) for k in
                  ("minimum_anchor_length", "blanket_anchor_distinct_line_limit",
                   "numeric_tolerance_relative_max", "numeric_tolerance_absolute_floor")}
    if detection_mode != "observed":
        properties.append(_prop(
            "claim_evidence_integrity", "not_started",
            reason="observed claim detection is not selected, so no anchor could be resolved against the "
                   "artifact and evidence attribution was not evaluated",
            evidence_ref=_ref(observation)))
    elif not detected:
        properties.append(_prop(
            "claim_evidence_integrity", "not_applicable",
            reason="the artifact carries no detected numeric promise, so there is no claim whose evidence "
                   "attribution could be checked",
            evidence_ref=_ref(observation)))
    elif not record:
        properties.append(_prop(
            "claim_evidence_integrity", "not_started",
            reason="no evidence record was supplied, so there are no anchors to attribute. The MISSING record "
                   "is reported by executable_claim_evidence above; this property reports only that "
                   "attribution could not be evaluated.",
            evidence_ref=_ref(observation, detected[0]["line"]),
            observed={"detected_claims": len(detected)}))
    else:
        cls = classify_claims(observation, record, thresholds)
        if cls["unmet_thresholds"]:
            properties.append(_prop(
                "claim_evidence_integrity", "not_started",
                reason="the resolved composition supplies no %s, so the claim-integrity guards were not "
                       "evaluated" % ", ".join(cls["unmet_thresholds"]),
                evidence_ref=_ref(observation)))
        else:
            failures = [r for r in cls["rows"] if r["state"] in CLAIM_FAILURE_STATES]
            # An UNCOVERED detected claim is the sixth state — `unsupported` — and it is a finding, not a
            # footnote. An earlier version of this property reported it only as a note and still recorded
            # `passed_automated`, which meant a record that attributed NOTHING to a page full of promised
            # numbers read as clean integrity. That is the same shape of hole this whole layer exists to close.
            unsupported = cls["uncovered"]
            observed_block = {"claims": cls["rows"], "counts": cls["counts"],
                              "uncovered_detected_claim_lines": [d["line"] for d in unsupported]}
            expected_block = {k: v for k, v in thresholds.items()}
            if failures or unsupported:
                by_state = {}
                for r in failures:
                    by_state.setdefault(r["state"], []).append(r["claim_id"])
                parts = ["%s -> %s" % (state, ", ".join(ids)) for state, ids in sorted(by_state.items())]
                if unsupported:
                    parts.append("%s -> %d detected claim line(s) covered by no record entry (lines %s)"
                                 % (CLAIM_UNSUPPORTED, len(unsupported),
                                    ", ".join(str(d["line"]) for d in unsupported)))
                msg = "claim evidence integrity: " + "; ".join(parts)
                status = _posture_status(exec_posture)
                (errors if status == "blocked" else warnings).append(msg)
                anchor_line = None
                if failures:
                    anchor_line = (failures[0].get("matched_lines") or [None])[0]
                elif unsupported:
                    anchor_line = unsupported[0]["line"]
                properties.append(_prop(
                    "claim_evidence_integrity", status, reason=msg,
                    evidence_ref=_ref(observation, anchor_line),
                    observed=observed_block, expected=expected_block,
                    source=exp.source_of(resolved, "claim_evidence_integrity",
                                         "blanket_anchor_distinct_line_limit")))
            else:
                row = _prop("claim_evidence_integrity", "passed_automated", evidence_ref=_ref(observation),
                            observed=observed_block, expected=expected_block,
                            source=exp.source_of(resolved, "claim_evidence_integrity",
                                                 "blanket_anchor_distinct_line_limit"))
                if cls["counts"].get(CLAIM_NOT_EVALUATED):
                    row["notes"] = ["%d claim(s) are recorded not-run or non-numeric, so their attribution was "
                                    "not evaluated (execution is never performed here)"
                                    % cls["counts"][CLAIM_NOT_EVALUATED]]
                properties.append(row)

    # ---------------------------------------------------------------------------------------------
    # visual_frequency — the family profile's advisory target
    # ---------------------------------------------------------------------------------------------
    floor = exp.value(resolved, "visual_frequency", "minimum_counted_visuals")
    freq_posture = exp.posture(resolved, "visual_frequency")
    n = len(counted)
    if floor is None:
        properties.append(_prop(
            "visual_frequency", "not_started",
            reason="the resolved composition sets no visual-frequency floor; %d counted visual(s) were "
                   "observed but compared against nothing" % n,
            evidence_ref=_ref(observation), observed={"counted_visuals": n}))
    elif n < floor:
        msg = ("visual frequency: %d counted visual(s) is below the selected floor of %d (advisory authoring "
               "target; family floors are defaults, not proof of sufficiency)" % (n, floor))
        status = _posture_status(freq_posture)
        (errors if status == "blocked" else warnings).append(msg)
        properties.append(_prop(
            "visual_frequency", status, reason=msg, evidence_ref=_ref(observation),
            observed={"counted_visuals": n, "counts": vis.get("counts")},
            expected={"minimum_counted_visuals": floor,
                      "target": exp.value(resolved, "visual_frequency", "target_counted_visuals")},
            source=exp.source_of(resolved, "visual_frequency", "minimum_counted_visuals")))
    else:
        properties.append(_prop(
            "visual_frequency", "passed_automated", evidence_ref=_ref(observation),
            observed={"counted_visuals": n}, expected={"minimum_counted_visuals": floor},
            source=exp.source_of(resolved, "visual_frequency", "minimum_counted_visuals")))
    return errors, warnings, properties


def receipt_entry(errors, warnings, properties, status_reason=None):
    """Build the receipt entry with the aggregate DERIVED from the property dispositions."""
    aggregate = acct.aggregate_status(properties) or "passed_automated"
    entry = {"check": CHECK_ID, "status": aggregate, "errors": list(errors), "properties": properties}
    if warnings:
        entry["warnings"] = list(warnings)
    if aggregate in acct.NEEDS_REASON:
        reasons = [p.get("status_reason") for p in properties
                   if acct.normalise(p["status"]) == aggregate and p.get("status_reason")]
        entry["status_reason"] = status_reason or ("; ".join(reasons) or "see per-property dispositions")
    return entry


def run_path(root, rel_path, control_profile, declared=None, probe_assets=True):
    """Observe one artifact and evaluate its visual/executable evidence. Read-only."""
    resolved = exp.resolve_settings(control_profile, root=ROOT)
    observation = ao.observe_instructional_file(root, rel_path, probe_assets=probe_assets)
    errors, warnings, properties = evaluate(observation, resolved, declared)
    return {
        "observation": observation, "resolved": resolved,
        "expectation_provenance": exp.provenance_record(control_profile, resolved, root=ROOT),
        "errors": errors, "warnings": warnings, "properties": properties,
        "receipt_entry": receipt_entry(errors, warnings, properties),
    }


# =====================================================================================================
# self-test over the benchmark cases
#
# The strong reference must come back clean and each damaged derivative must come back non-passing on EXACTLY
# the declared property set — an unexpected extra failure fails the test just as surely as a missing one,
# because a checker that flags everything discriminates nothing.
# =====================================================================================================


def self_test():
    errs = []
    cases = bench.load_cases()
    rows = cases.get("cases") or []
    if not rows:
        return ["self-test found no benchmark cases in examples/page_observation_benchmarks/benchmark_cases.yml"]
    base = bench.scratch_root()
    for case in rows:
        cid = case.get("case_id") or "<unnamed>"
        want = set((case.get("expect") or {}).get("visual_properties_not_passing") or [])
        scratch = os.path.join(base, "visual", cid)
        try:
            root, rel, plan = bench.materialize(case, scratch, cases=cases)
            res = run_path(root, rel, case["control_profile"], declared=plan)
        except Exception as e:                                                       # noqa: BLE001
            errs.append("%s: materialize/evaluate raised %s: %s" % (cid, type(e).__name__, e))
            continue
        got = {p["property"] for p in res["properties"]
               if acct.normalise(p["status"]) not in acct.PASSING
               and acct.normalise(p["status"]) != "not_applicable"}
        if got != want:
            errs.append("%s: expected non-passing %s, got %s (missing=%s unexpected=%s)"
                        % (cid, sorted(want), sorted(got), sorted(want - got), sorted(got - want)))
        # every property row must be ladder-valid, reasoned, and evidence-referenced
        errs.extend("%s: %s" % (cid, f) for f in acct.property_findings(CHECK_ID, res["receipt_entry"]))
        # the observed side must declare itself artifact-derived, never request-derived
        prov = res["observation"].get("provenance") or {}
        if prov.get("derived_from") != "artifact_bytes_only":
            errs.append("%s: the observation does not declare itself artifact-derived" % cid)
        # a strong case must additionally leave no structural error at all
        if case.get("kind") == "strong" and res["errors"]:
            errs.append("%s: the STRONG reference produced structural error(s): %s" % (cid, res["errors"]))
    return errs


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="observed visual/executable page evidence (read-only)")
    ap.add_argument("--root")
    ap.add_argument("--path", help="artifact path relative to --root")
    ap.add_argument("--control-profile", default="control_profile:authoring_weekly_course_page")
    ap.add_argument("--declared", help="optional declared visual/claims plan YAML")
    ap.add_argument("--no-asset-probe", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print(CHECK_ID)
    if a.path:
        if not a.root:
            print("  ERROR: --path requires --root")
            print("RESULT: 1 ERROR")
            return 1
        declared = None
        if a.declared:
            with open(a.declared, encoding="utf-8") as fh:
                declared = yaml.safe_load(fh) or {}
        res = run_path(a.root, a.path, a.control_profile, declared=declared,
                       probe_assets=not a.no_asset_probe)
        for p in res["properties"]:
            print("  %-28s %-18s %s" % (p["property"], p["status"], p.get("status_reason") or ""))
        for w in res["warnings"]:
            print("  WARNING:", w)
        for e in res["errors"]:
            print("  ERROR:", e)
        print("RESULT: %d ERROR" % len(res["errors"]))
        return 1 if res["errors"] else 0
    errs = self_test()
    for e in errs:
        print("  ERROR (detector):", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
