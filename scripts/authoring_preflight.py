#!/usr/bin/env python3
"""authoring_preflight — READ-ONLY governed preflight of a real course page against a candidate composition.

    existing course + target page
        -> candidate control-profile composition
        -> resolved expectations, every value carrying the profile that supplied it
        -> INDEPENDENT artifact observation
        -> property-level findings
        -> family-fit comparison across every composition on disk
        -> the decisions only a human may make

WHAT THIS IS FOR. A control profile that has never met a real page is a proposal, not a standard. Before a
profile can be put to its owner for ratification, somebody has to be able to point at an existing week and
say what the profile WOULD have reported about it, which values came from where, and which of its findings
are real defects rather than the profile describing the wrong artifact family. This command answers exactly
that question and changes nothing while answering it.

WHAT IT IS NOT, AND WHY THAT MATTERS. It is NOT a new observer, a new parser, or a new expectation engine.
Every measurement here comes from `_artifact_observation`, every expectation from `_observed_expectations`,
and every verdict from `check:page_observed_anatomy` and `check:page_observed_visual_evidence` — the same
code an ordinary Authoring run uses. A preflight that re-derived any of that would be measuring a page with
one instrument and governing it with another, which is how two mechanisms drift until nobody knows which one
the course actually met.

READ-ONLY, PRECISELY. It opens files for reading only, writes nothing anywhere unless `--emit` names a path
OUTSIDE every course root, renders nothing, and executes nothing. It never touches a course tree, a v2 file,
git, an LMS, or a remote. The course argument is treated as read-only evidence exactly as OPERATING_RULES.md
section 4 requires.

WHAT IT CANNOT DO. It certifies nothing. Its `passed_automated` rows mean a structural expectation was met,
never that the page is correct, well taught, accessible, licensed, or releasable. Profile SELECTION — which
composition a course is held to — is reported as a comparison and a recommendation, and is human-reserved
(OPERATING_RULES.md sections 5, 8, 9).

Exit 0 always for a completed preflight, including one that finds blocking properties: a preflight that
exited non-zero on a finding would be a gate, and this is evidence that prepares a human decision.
Exit 2 is reserved for a preflight that could not be RUN (missing page, unresolvable composition).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _artifact_observation as ao  # noqa: E402
import _observed_expectations as exp  # noqa: E402
import check_page_observed_anatomy as anat  # noqa: E402
import check_page_observed_visual_evidence as vis  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFLIGHT_SCHEMA = "authoring_read_only_preflight"

# What this command does and does not establish, carried on every record it produces. A preflight result that
# travelled without its limits would be read as a verdict about a course.
PREFLIGHT_LIMITATIONS = (
    "Read-only source observation against a candidate control-profile composition. It renders nothing, "
    "executes nothing, and writes nothing into any course.",
    "It certifies no pedagogy, no mathematical or statistical correctness, no accessibility conformance, no "
    "source rights, and no release readiness.",
    "A `passed_automated` property means a declared structural expectation was met by the artifact's source. "
    "It is evidence that prepares a human decision (OPERATING_RULES.md section 9).",
    "Profile SELECTION is human-reserved. The family-fit comparison ranks compositions by observable fit; it "
    "does not choose one, and a better fit is not a claim that the page is good.",
)


class PreflightError(Exception):
    """The preflight could not be run at all — distinct from a preflight that ran and found something."""


def _severity(properties):
    """Worst disposition across a property set, ordered by how much a reader should worry about it.

    `not_applicable` sits BELOW `passed_automated`, which is not the ladder's declaration order and is
    deliberate. A property that genuinely does not apply to this artifact — no visual, so no interpretation
    carrier to look for — is not a concern, and letting it outrank real passes made a fully clean derivation
    unit report `not_applicable` overall while eight properties passed and none failed. `not_started` stays
    above both: "nothing was evaluated" is always worth a reader's attention.
    """
    order = ["blocked", "warning", "not_started", "passed_automated", "not_applicable"]
    seen = {p.get("status") for p in properties}
    for status in order:
        if status in seen:
            return status
    return "not_started"


def _summarize(properties):
    counts = {}
    for p in properties:
        counts[p.get("status")] = counts.get(p.get("status"), 0) + 1
    return dict(sorted(counts.items()))


# WHEN A PROFILE MAY BE SAID TO DESCRIBE AN ARTIFACT AT ALL.
#
# Ranking alone is not enough, because a ranking always has a winner. Run over a page that belongs to no
# described family — the design-memo workshop, the CAS-bridge page — the ranking crowned whichever profile
# declared FEWEST roles, since a smaller profile has fewer roles left unbound. "The best of five bad fits" and
# "this family describes the page" are different claims and must not share a field.
#
# ROLE COVERAGE is the primary test: a profile that cannot bind three fifths of the roles it itself declares
# is matching a frame, not describing an artifact. The threshold sits in a real gap in the observed data
# rather than on top of a case — the pages a family does describe score 0.71-1.00, and the pages no family
# describes score 0.50 and below. It is not tuned to rescue any particular page.
#
# HEADING COVERAGE is the secondary test, and it is applied only where the profile does not already declare
# that unmatched headings are normal for it. The taught-lesson family names its exposition sections after the
# week's ideas and declares `finding_behavior.unmatched_heading.severity: none` for exactly that reason;
# scoring it down for headings it says up front it will not bind would penalise a family for its own design.
# The rule reads that declaration from the PROFILE rather than carrying a list of family names here.
# The governed status for a page no profile on disk describes. It is deliberately NOT `blocked`: nothing
# about the page failed, and the finding is not about the page at all. It is a boundary — an owner decision
# the harness has reached and may not cross — and it reads as one.
UNHOMED_STATUS = "needs_owner_decision_unhomed_artifact_family"
UNHOMED_DECISION_ID = "lab_workshop_page_family_is_unhomed"

_MIN_ROLE_COVERAGE = 0.6
_MIN_HEADING_COVERAGE = 0.5


def _describes(fit, anatomy_profile):
    """Does this composition's anatomy profile actually DESCRIBE the artifact? Returns (bool, reason)."""
    declared = fit.get("roles_declared") or 0
    if not declared:
        return False, "the selected anatomy profile declares no structural role"
    role_cov = fit["roles_bound"] / float(declared)
    if role_cov < _MIN_ROLE_COVERAGE:
        return False, ("the profile binds %d of the %d roles it declares (%.2f), below the %.2f coverage at "
                       "which a profile can be said to describe an artifact rather than to share a frame with "
                       "it" % (fit["roles_bound"], declared, role_cov, _MIN_ROLE_COVERAGE))
    severity = str((((anatomy_profile or {}).get("finding_behavior") or {})
                    .get("unmatched_heading") or {}).get("severity") or "")
    if severity == "none":
        return True, ("role coverage %.2f; unmatched headings are not scored because %s declares them normal "
                      "for this family" % (role_cov, (anatomy_profile or {}).get("id")))
    total_headings = fit["roles_bound"] + fit["unmatched_headings"]
    if total_headings:
        head_cov = fit["roles_bound"] / float(total_headings)
        if head_cov < _MIN_HEADING_COVERAGE:
            return False, ("role coverage %.2f is adequate but the profile accounts for only %.2f of the "
                           "artifact's level-2 headings, and it does not declare unmatched headings normal "
                           "for its family" % (role_cov, head_cov))
    return True, "role coverage %.2f; heading coverage adequate" % role_cov


def _fit_score(projection, properties):
    """How well a composition's ANATOMY describes this artifact — never how well the page scores.

    RANKED ON ROLE BINDING, NOT ON FINDINGS, and the difference is not academic. The first version of this
    function ranked by counting blocked and warning properties, and it was wrong in a way worth recording:
    the composition that "fit best" by that measure was repeatedly
    `control_profile:authoring_weekly_course_page_v3_generated_draft` — the profile with the LOOSEST advisory
    values, whose floors are set for a 120-word generated stub. A ranking on findings does not find the
    profile that describes the artifact; it finds the profile that demands least, every time. That is exactly
    the escape hatch a calibration pass exists to close, and it appeared inside the tool built to look for it.

    So fit is measured on what a family profile is actually FOR: how much of this artifact its role vocabulary
    can account for. Required roles it cannot bind, and headings it cannot name, are what tell you a profile
    is describing a different artifact family. Advisory findings are reported alongside and never ranked on —
    a stricter profile is not a worse-fitting one.
    """
    roles = (projection or {}).get("roles") or {}
    counts = _summarize(properties)
    required_missing = sorted(rid for rid, row in roles.items()
                              if row.get("applicability") == "required" and not row.get("bound"))
    return {
        "required_roles_unbound": len(required_missing),
        "required_roles_unbound_ids": required_missing,
        "roles_bound": sum(1 for row in roles.values() if row.get("bound")),
        "roles_declared": len(roles),
        "unmatched_headings": len((projection or {}).get("unmatched_headings") or []),
        "findings_not_ranked_on": {"blocked": counts.get("blocked", 0),
                                   "warning": counts.get("warning", 0)},
        "meaning": ("how much of this artifact the profile's role vocabulary accounts for. NOT a quality "
                    "score, NOT a selection, and deliberately NOT a count of findings — ranking on findings "
                    "would always crown the profile that demands least."),
    }


def candidate_compositions(root=None):
    """Every composition on disk that can actually govern a weekly page, enumerated rather than listed."""
    out = []
    for pid in sorted(exp.index_control_profiles(root or ROOT)):
        try:
            resolved = exp.resolve_settings(pid, root=root or ROOT)
        except exp.ExpectationError:
            continue
        cap = exp.page_construction_capability(pid, resolved, root=root or ROOT)
        if cap["evaluable_for_ordinary_weekly_production"]:
            out.append(pid)
    return out


def preflight_page(course_root, rel_path, control_profile, declared=None, corpus_paths=None,
                   compare_all=True, root=None):
    """Run one read-only governed preflight. Returns the full record; raises PreflightError if unrunnable."""
    base = root or ROOT
    course_root = os.path.abspath(course_root)
    if not os.path.isdir(course_root):
        raise PreflightError("course root does not exist: %s" % course_root)
    if not os.path.isfile(os.path.join(course_root, *rel_path.replace("\\", "/").split("/"))):
        raise PreflightError("target page does not exist: %s/%s" % (course_root, rel_path))

    try:
        resolved = exp.resolve_settings(control_profile, root=base)
    except exp.ExpectationError as e:
        raise PreflightError("the candidate composition does not resolve: %s" % e)
    capability = exp.page_construction_capability(control_profile, resolved, root=base)
    provenance = exp.provenance_record(control_profile, resolved, root=base)

    record = {
        "schema_type": PREFLIGHT_SCHEMA,
        "mode": "read_only",
        "course_root": course_root.replace("\\", "/"),
        "page": rel_path.replace("\\", "/"),
        "candidate_control_profile": control_profile,
        "expectation_provenance": provenance,
        "page_construction_capability": capability,
        "limitations": list(PREFLIGHT_LIMITATIONS),
    }

    # A composition incapable of supplying page-construction expectations is REPORTED as a blocking selection
    # decision, exactly as an ordinary run now reports it. It is not "run anyway with defaults", because
    # there are no defaults to run with, and it is not silently skipped, because a skipped preflight and a
    # clean preflight look identical to a reader.
    if not capability["evaluable_for_ordinary_weekly_production"]:
        record["preflight_status"] = "blocked_no_page_construction_profile"
        record["human_decisions_required"] = [capability["blocking_decision"]]
        record["observation"] = _observation_summary(ao.observe_instructional_file(course_root, rel_path))
        return record

    anat_result = anat.run_path(course_root, rel_path, control_profile,
                               declared=declared, corpus_paths=corpus_paths)
    vis_result = vis.run_path(course_root, rel_path, control_profile, declared=declared)
    observation = anat_result["observation"]
    properties = list(anat_result["properties"]) + list(vis_result["properties"])

    record["preflight_status"] = _severity(properties)
    record["observation"] = _observation_summary(observation)
    record["selected_anatomy_profile"] = capability["selected_anatomy_profile"]
    record["checks"] = [
        {"check": "check:page_observed_anatomy", "status": anat_result["receipt_entry"]["status"],
         "errors": anat_result["errors"], "warnings": anat_result["warnings"],
         "properties": anat_result["properties"]},
        {"check": "check:page_observed_visual_evidence", "status": vis_result["receipt_entry"]["status"],
         "errors": vis_result["errors"], "warnings": vis_result["warnings"],
         "properties": vis_result["properties"]},
    ]
    record["property_summary"] = _summarize(properties)
    record["inherited_versus_customized"] = _inheritance_view(provenance)
    record["human_decisions_required"] = _human_decisions(control_profile, capability, anat_result, base)
    if compare_all:
        record["family_fit_comparison"] = _family_fit(course_root, rel_path, control_profile,
                                                      declared, base)

    # --- the UNHOMED ARTIFACT boundary -------------------------------------------------------------
    #
    # Some produced pages belong to an artifact family no v3 profile describes. The named instance is the
    # lab / report-workshop page — Concept note / Setup and practice sequence / Reproducible-file convention /
    # Debugging / AI Use Note / Portfolio connection — whose homing is the still-open decision
    # `lab_workshop_page_family_is_unhomed`. It is NOT the only instance, and this boundary deliberately does
    # not assert which family an unhomed page belongs to; that is the open question, not its answer.
    #
    # Before 2026-07-31 this surfaced only inside `family_fit_comparison`, as a flag beside a normal
    # pass/warning status. Two things were wrong with that. The findings a preflight reports are computed
    # against a standard that, by this very determination, does NOT describe the artifact — so reporting them
    # under an ordinary status invites a reader to act on expectations that were never meant for the page.
    # And `--no-compare` skipped the determination entirely, so the one flag that said "this taxonomy question
    # is unanswered" could be turned off with a command-line switch.
    #
    # The determination is therefore made from the SELECTED composition's own fit, which is always computed,
    # and the comparison only strengthens it. The result is a `needs_owner_decision` status: not a failure of
    # the page, not a quality verdict, and explicitly NOT a route to some other profile. Routing an unhomed
    # page to the closest-fitting family would answer the owner's taxonomy question by implication, silently,
    # on the evidence of a single page — which is exactly what the open decision reserves to a human.
    homing = _artifact_homing(record, anat_result, resolved, properties, base)
    record["artifact_family_homing"] = homing
    if not homing["a_profile_describes_this_artifact"]:
        record["property_severity_if_this_profile_applied"] = record["preflight_status"]
        record["preflight_status"] = UNHOMED_STATUS
        record["human_decisions_required"] = [homing["blocking_decision"]] + record["human_decisions_required"]
    return record


def _artifact_homing(record, anat_result, resolved, properties, base):
    """Does the candidate composition — or any composition — actually describe this artifact?

    Returns the governed homing boundary. `a_profile_describes_this_artifact` is FALSE when the selected
    composition does not describe the page and, where the comparison ran, no other composition does either.
    """
    try:
        _path, anatomy_rec = exp.anatomy_profile_path(resolved, root=base)
    except exp.ExpectationError:
        anatomy_rec = {}
    fit = _fit_score(anat_result.get("projection"), properties)
    selected_describes, why = _describes(fit, anatomy_rec)

    fam = record.get("family_fit_comparison")
    if fam is None:
        # `--no-compare` was passed. The selected composition's own fit is still decisive for the boundary:
        # an evasion that only needs a flag is not a boundary. What is NOT claimed is that no OTHER profile
        # describes the page, because that question was not asked.
        others = None
        describes = selected_describes
    else:
        others = not fam.get("no_profile_describes_this_artifact")
        describes = selected_describes or others

    out = {
        "candidate_composition_describes_this_artifact": selected_describes,
        "candidate_reason": why,
        "any_composition_describes_this_artifact": others,
        "comparison_ran": fam is not None,
        "a_profile_describes_this_artifact": bool(describes),
        "named_open_decision": UNHOMED_DECISION_ID,
        "this_boundary_does_not_route": (
            "An unhomed page is NOT routed to the best-fitting family. Naming a destination would answer the "
            "open taxonomy decision by implication, on the evidence of one page, and would file a taxonomy "
            "question as a quality finding. The preflight reports that the question is open and stops."),
    }
    if not describes:
        out["blocking_decision"] = {
            "decision_id": UNHOMED_DECISION_ID,
            "decision_authority": "human_reserved",
            "status": "unresolved",
            "decision": (
                "This page belongs to an artifact family no v3 profile describes. Home it: give its family "
                "its own course-family profile, fold it into an existing family as a variant, or record it "
                "as deliberately unhomed and route it by explicit selection only. The recorded instance of "
                "this question is the lab / report-workshop page; whether THIS page is that family or "
                "another is part of what is being decided and is not asserted here."),
            "recorded_in": "template_profiles/course_family_page_anatomy.weekly_course_note.yml",
            "why_the_preflight_cannot_answer_it": (
                "Homing is artifact taxonomy, not observation. The preflight can say that no profile on disk "
                "binds enough of its own declared roles to describe this page; it cannot say which family "
                "the page belongs to, and the corpus shows the obvious selectors do not separate the "
                "candidates — a page named a workshop can carry the full weekly-note spine."),
            "consequence_while_unresolved": (
                "The preflight reports `%s` and does not treat this page's findings as a quality verdict. "
                "The anatomy and visual properties below were computed against a composition that does not "
                "describe the artifact, so they describe DIVERGENCE FROM A STANDARD THAT MAY NOT APPLY, not "
                "defects. Nothing is routed, nothing is relaxed, and no family is created." % UNHOMED_STATUS),
            "grants_no_authority": {
                "may_create_a_profile": False,
                "may_route_this_page": False,
                "may_relax_any_expectation": False,
                "may_decide_family_relationships": False,
            },
        }
    return out


def _observation_summary(observation):
    """The observed properties a reader of a preflight needs, in the observer's own vocabulary."""
    ext = observation.get("extent") or {}
    v = observation.get("visuals") or {}
    ex = observation.get("executable") or {}
    counts = v.get("counts") or {}
    return {
        "source_digest": (observation.get("provenance") or {}).get("source_digest"),
        "derived_from": (observation.get("provenance") or {}).get("derived_from"),
        "level_2_sections": ext.get("level_2_section_count"),
        "observed_h2_labels": [h["observed_label"] for h in
                               ((observation.get("structural") or {}).get("headings") or [])
                               if h.get("level") == 2],
        "prose_words": ext.get("prose_words"),
        "body_words": ext.get("body_words"),
        "list_items": ext.get("list_items"),
        "table_rows": ext.get("table_rows"),
        "code_blocks": ext.get("code_block_count"),
        "executable_blocks": ex.get("executable_block_count"),
        "counted_visuals": counts.get("counted_visuals"),
        "figure_divs": counts.get("figure_divs"),
        "markdown_images": counts.get("markdown_images"),
        "labeled_code_figures": counts.get("labeled_code_figures"),
        "fenced_block_candidates": counts.get("fenced_block_candidates"),
        # The evidence-policy vocabulary, used verbatim so a preflight cannot be quoted as proof of rendering.
        "local_output_asset_resolved": len(v.get("rendered_output_observed") or []),
        "local_output_asset_absent": len(v.get("rendered_output_absent") or []),
        "render_time_output_not_evaluated": len(v.get("rendered_output_not_evaluated") or []),
        "final_rendering_inspected": False,
        "code_execution_performed": False,
        "source_without_output": len(v.get("source_without_output_ids") or []),
        "interpretation_carriers_observed": sum(
            1 for r in (v.get("interpretation") or []) if r.get("status") == ao.EVIDENCE_OBSERVED),
        "interpretation_carriers_absent": sum(
            1 for r in (v.get("interpretation") or []) if r.get("status") == ao.EVIDENCE_ABSENT),
        "interpretation_quality": "human_reserved",
        "detected_claim_lines": ex.get("claim_count"),
        "claim_categories": ex.get("claim_categories"),
    }


def _inheritance_view(provenance):
    """What this composition INHERITED versus what it CUSTOMIZED, per group and per key.

    The distinction is the whole reason the resolver records a source for every value. Without it a reader of
    a preflight cannot tell an expectation the family deliberately chose from one it simply received.
    """
    base_profile = (provenance.get("profile_chain") or [None])[0]
    selected = provenance.get("selected_control_profile")
    out = []
    for group in provenance.get("expectations") or []:
        inherited, customized = {}, {}
        for key, src in (group.get("value_sources") or {}).items():
            target = customized if src == selected else inherited
            target[key] = {"value": (group.get("values") or {}).get(key), "from": src}
        out.append({
            "group": group.get("group"),
            "posture": group.get("posture"),
            "invariant_layer": group.get("invariant_layer"),
            "customized_by_selected_profile": dict(sorted(customized.items())),
            "inherited": dict(sorted(inherited.items())),
        })
    return {"base_profile": base_profile, "selected_profile": selected, "groups": out}


def _human_decisions(control_profile, capability, anat_result, base):
    """Decisions this preflight prepares and may not make.

    Three sources, kept separate because they are answerable by different evidence: the profile's own
    recorded open decisions, the selection question raised when another family fits better, and the standing
    reviewer-owned judgments that no observation can close.
    """
    decisions = []
    anatomy_id = capability.get("selected_anatomy_profile")
    if anatomy_id:
        try:
            _path, rec = exp.anatomy_profile_path(exp.resolve_settings(control_profile, root=base), root=base)
        except exp.ExpectationError:
            rec = {}
        if str(rec.get("lifecycle")) == "proposed":
            decisions.append({
                "decision_id": "anatomy_profile_lifecycle",
                "decision_authority": "human_reserved",
                "decision": "Ratify or reject %s (currently `proposed`)." % anatomy_id,
                "consequence_while_unratified": (
                    "Its `required` roles evaluate at ADVISORY posture, so a missing spine beat is reported "
                    "and reviewed but blocks nothing. Every anatomy finding in this preflight is therefore a "
                    "warning by construction, not by merit."),
            })
        for open_dec in (rec.get("unresolved_decisions") or []):
            decisions.append({
                "decision_id": open_dec.get("decision_id"),
                "decision_authority": "human_reserved",
                "decision": " ".join(str(open_dec.get("question") or "").split()),
                "recommended_option": open_dec.get("recommended_option"),
                "recorded_in": anatomy_id,
            })
    decisions.append({
        "decision_id": "standing_reviewer_owned_judgments",
        "decision_authority": "human_reserved",
        "decision": ("Mathematical/statistical correctness, pedagogical adequacy, rendered accessibility "
                     "conformance, source rights, and release readiness. No property in this record "
                     "addresses any of them."),
    })
    return decisions


def _family_fit(course_root, rel_path, selected, declared, base):
    """Would another artifact family describe this page more accurately?

    Runs every capable composition over the SAME artifact and reports observable fit. This is the question a
    calibration pass exists to ask: a page reported as heavily divergent may be a defective week, or it may
    be a well-built page of a family this profile was never meant to describe, and the two look identical in
    a single-composition report.
    """
    rows = []
    for pid in candidate_compositions(base):
        try:
            a = anat.run_path(course_root, rel_path, pid, declared=declared)
            v = vis.run_path(course_root, rel_path, pid, declared=declared)
        except Exception as e:  # noqa: BLE001 — a composition that cannot evaluate this page is a RESULT
            rows.append({"control_profile": pid, "evaluated": False, "reason": str(e)})
            continue
        props = list(a["properties"]) + list(v["properties"])
        fit = _fit_score(a.get("projection"), props)
        try:
            _p, anatomy_rec = exp.anatomy_profile_path(exp.resolve_settings(pid, root=base), root=base)
        except exp.ExpectationError:
            anatomy_rec = {}
        describes, why = _describes(fit, anatomy_rec)
        rows.append({
            "control_profile": pid,
            "evaluated": True,
            "is_selected": pid == selected,
            "anatomy_profile": (a.get("projection") or {}).get("profile_id"),
            "describes_this_artifact": describes,
            "describes_reason": why,
            "worst_status": _severity(props),
            "fit": fit,
            "unmatched_heading_labels": (a.get("projection") or {}).get("unmatched_headings"),
        })
    ranked = sorted([r for r in rows if r.get("evaluated") and r.get("describes_this_artifact")],
                    key=lambda r: (r["fit"]["required_roles_unbound"],
                                   -(r["fit"]["roles_bound"] / float(r["fit"]["roles_declared"] or 1)),
                                   r["fit"]["unmatched_headings"]))
    best = ranked[0]["control_profile"] if ranked else None
    # Compositions sharing one anatomy profile are indistinguishable on this measure, by construction: they
    # differ only in advisory numbers, which fit deliberately does not see. Saying so stops a reader treating
    # an arbitrary tie-break as a recommendation between siblings.
    tied = sorted({r["control_profile"] for r in ranked
                   if r["fit"]["required_roles_unbound"] == ranked[0]["fit"]["required_roles_unbound"]
                   and r["fit"]["unmatched_headings"] == ranked[0]["fit"]["unmatched_headings"]}) if ranked else []
    return {
        "rows": rows,
        "best_observable_fit": best,
        "no_profile_describes_this_artifact": not ranked,
        "no_profile_reason": None if ranked else (
            "No composition on disk binds enough of its own declared roles to be said to describe this "
            "artifact. That is a REPORTED RESULT, not a failure of the preflight: the page belongs to an "
            "artifact family no v3 profile currently describes, and the honest answer to 'which profile "
            "applies' is 'none of these'. Homing it is a human selection decision, and forcing it into the "
            "closest of several bad fits would file a taxonomy question as a quality finding."),
        "tied_on_anatomy_fit": tied,
        "selected_is_best_observable_fit": (selected in tied) if tied else None,
        "ranked_on": ("candidates that DESCRIBE the artifact, ordered by required_roles_unbound, then role "
                      "coverage, then unmatched_headings"),
        "selection_is_human_reserved": (
            "This ranking is anatomy fit, not a selection. A composition that fits better may still be the "
            "wrong standard for this course, and a composition that fits worse may be the standard the course "
            "is meant to rise to. Siblings that share an anatomy profile tie here and are separated only by "
            "advisory values, which this ranking deliberately cannot see. Only a human selects."),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--course-root", required=True, help="an EXISTING course tree; read-only")
    ap.add_argument("--page", required=True, help="page path relative to the course root, e.g. notes/week-05.qmd")
    ap.add_argument("--control-profile", required=True, help="the candidate composition to preflight against")
    ap.add_argument("--corpus", nargs="*", default=None,
                    help="optional sibling pages for the corpus-scoped cross-week consistency property")
    ap.add_argument("--no-compare", action="store_true", help="skip the family-fit comparison")
    ap.add_argument("--emit", default=None,
                    help="write the record to this path. REFUSED if it lies inside the course root.")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)

    if a.emit:
        emit_real = os.path.realpath(a.emit)
        course_real = os.path.realpath(a.course_root)
        if emit_real == course_real or emit_real.startswith(course_real + os.sep):
            print("REFUSED: --emit %s lies inside the course root. A preflight is read-only with respect to "
                  "every course; writing its own output into the tree it is inspecting would make it a "
                  "course write." % a.emit, file=sys.stderr)
            return 2
    try:
        record = preflight_page(a.course_root, a.page, a.control_profile,
                                corpus_paths=a.corpus, compare_all=not a.no_compare)
    except PreflightError as e:
        print("PREFLIGHT COULD NOT RUN: %s" % e, file=sys.stderr)
        return 2

    if a.emit:
        os.makedirs(os.path.dirname(os.path.abspath(a.emit)) or ".", exist_ok=True)
        with open(a.emit, "w", encoding="utf-8") as fh:
            yaml.safe_dump(record, fh, sort_keys=False, allow_unicode=True, width=110)
    if not a.quiet:
        print(yaml.safe_dump(record, sort_keys=False, allow_unicode=True, width=110))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
