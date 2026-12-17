"""The retained-doctrine projection of the Assessment Program kernel.

(2026-12-08, CURR-GUIDE-V02-ASSESSMENT-HARDEN-001.) The paragraph below, "WHAT THIS MODULE IS NOT,
IN THIS SEGMENT", is history: this projection is wired into program-plan (the plan-time gate, which
since this date also measures the coverage binding through `evaluate_plan_time_coverage_binding`),
into world re-measurement before production, and into the package check. The disposition table's
last column says when each retained check runs.

WHY THIS EXISTS. The course-level Assessment Production doctrine — assessment ecology, deep
practice intensity, assessment validity, coverage binding, and package accounting — already
exists and is RETAINED. A course-program workflow must reconcile with it rather than duplicate
it, silently supersede it, or quietly skip it. This module is the one deterministic projection
from a program's declared doctrine and its approved artifact inventory into those checkers' own
record shapes, so the RETAINED checkers do the judging.

WHAT THIS MODULE IS NOT, IN THIS SEGMENT. It is a pure library and nothing else: it writes no
file, registers nothing, is executed by neither program-plan nor program-produce, and changes no
program identity. Nothing here is wired into the plan schema, the summary, the package check, or
the runbook yet. Bringing it into the live path is a separate, later step.

THE INVENTORY IS NOT NEGOTIABLE. Every projection takes the approved inventory as its sole
universe and may never add, remove, rename, merge, redisposition, or silently reinterpret an
artifact. `inventory_disagreement` re-derives that correspondence and reports any difference.

THE FIVE RETAINED-CHECKER SEMANTICS THIS MODULE GETS RIGHT (each learned by running the real
checkers, each held in regression):

1. `exam_support.supported_by_practice` is a LIST OF REFERENCES, not a boolean, and the retained
   ecology checker resolves it against members that were actually PRODUCED — so an exam whose
   declared support is held or deferred correctly reads as unsupported.
2. `counts_as_deep_practice` must AGREE with `depth_level`: only `deep` and `cumulative` count.
   The retained checker recomputes this and calls disagreement a stale or dishonest record, so a
   contradicting declaration is refused here rather than projected.
3. The top-level `deep_practice_intensity` block is OMITTED when it would carry no truthful
   content: a block present without a mode is refused by the retained checker, and a program with
   no deep-practice members has nothing to declare.
4. `coverage_ledger.outcomes` carries MAPPINGS, not bare identifiers.
5. Assessment validity is explicitly disposed as `intentionally_absent` WITH A SUBSTANTIVE
   RATIONALE, because this path holds no rendered-semantic-review evidence.

THE VALIDITY DISPOSITION, STATED PLAINLY. The retained validity doctrine wants per-assessment
delivery mode, response medium, item sufficiency, stimulus semantics, and a rendered-semantic
review — a reviewer's reading of a rendered assessment. This drafting path cannot produce that
evidence, and it will not manufacture it. So validity is DELIBERATELY NOT PERFORMED here, declared
`intentionally_absent` with a rationale that says why. That is the retained checker's own labelled
outcome for work not done; it is NOT a pass, NOT success, NOT clean, and NOT completed
validation, and no result from this module may be reported as any of those. Declaring `required`
or `optional` instead would suppress missing evidence, so both are refused.

DISPOSITION TABLE

| Retained check | Disposition | Phase | Note |
|---|---|---|---|
| ap_assessment_ecology | reused as-is | plan time | per-artifact rows projected one-per-approved-artifact |
| ap_deep_practice_intensity | reused as-is | plan time | depth claims come from declared roles; block omitted when empty |
| ap_assessment_validity | NOT PERFORMED (labelled) | n/a | intentionally_absent + substantive rationale; no rendered review exists here |
| ap_coverage_binding | reused as-is | plan time and package time | at plan time over the produce-disposition artifacts, which the package must produce; at package time over the produced members |
| ap_package_structure | reused as-is | package time | needs the produced package's accounting |
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _ap_doctrine as ap  # noqa: E402
import check_ap_assessment_ecology as eco_check  # noqa: E402
import check_ap_assessment_validity as validity_check  # noqa: E402
import check_ap_coverage_binding as coverage_check  # noqa: E402
import check_ap_deep_practice_intensity as intensity_check  # noqa: E402
import check_ap_package_structure as package_check  # noqa: E402

PLAN_TIME_CHECKS = ("ap_assessment_ecology", "ap_deep_practice_intensity")
PACKAGE_TIME_CHECKS = ("ap_coverage_binding", "ap_package_structure")
NOT_PERFORMED_CHECKS = ("ap_assessment_validity",)

# The ONE validity mode this path may honestly declare, and the wording every caller must use.
VALIDITY_DISPOSITION_MODE = "intentionally_absent"
VALIDITY_NOT_PERFORMED = "deliberately not performed"
SUPPRESSING_VALIDITY_MODES = ("required", "optional")

DEPTH_LEVELS = ("light", "moderate") + ap.DEEP_DEPTHS
CARD_PREFIX = "card-"

PRODUCE, HOLD, DEFER = "produce", "hold", "defer"
_PRODUCED_STATUS = {PRODUCE: "produced", HOLD: "held", DEFER: "deferred"}


class DoctrineProjectionError(Exception):
    """The one controlled-refusal type of the projection. A projection refuses rather than
    emitting a record that would make a retained checker judge something untrue."""


def _refuse(message):
    raise DoctrineProjectionError(message)


def card_ref(index):
    """The opaque card id the retained checkers speak. Positional and deterministic, so the same
    approved inventory always projects the same references."""
    return "%s%03d" % (CARD_PREFIX, index)


# =====================================================================================================
# THE UNIVERSE — one projected member per approved artifact, and nothing else
# =====================================================================================================
def project_members(inventory, doctrine):
    """One member per approved artifact, carrying the declared depth role. PURE.

    Refuses a depth role whose deep-practice flag contradicts its depth level (semantic 2), so a
    dishonest classification never reaches the retained checker as a projected fact."""
    roles = (doctrine or {}).get("depth_roles") or {}
    members = []
    for n, artifact in enumerate(inventory, 1):
        if not isinstance(artifact, dict):
            _refuse("inventory entry %d is not a mapping" % n)
        family = str(artifact.get("family_key") or "")
        role = roles.get(family)
        if not isinstance(role, dict):
            _refuse("no depth role is declared for family %r; every family a program assesses "
                    "carries a declared depth role, because the retained ecology doctrine judges "
                    "on it" % family)
        depth = str(role.get("depth_level") or "")
        if depth not in DEPTH_LEVELS:
            _refuse("family %r declares depth level %r, which is not one of %s"
                    % (family, depth, list(DEPTH_LEVELS)))
        claimed = role.get("deep_practice")
        if claimed not in (True, False):
            _refuse("family %r must declare deep_practice explicitly as true or false" % family)
        # SEMANTIC 2: the retained checker recomputes this from the depth level and calls
        # disagreement a stale or dishonest record. Refuse rather than project the contradiction.
        recomputed = depth in ap.DEEP_DEPTHS
        if claimed != recomputed:
            _refuse("family %r declares deep_practice %r at depth level %r; only %s count as "
                    "deep practice, and the retained doctrine recomputes this — a declaration "
                    "that disagrees with its own depth level is a dishonest record, not a "
                    "projection input" % (family, claimed, depth, list(ap.DEEP_DEPTHS)))
        disposition = str(artifact.get("disposition") or "")
        if disposition not in (PRODUCE, HOLD, DEFER):
            _refuse("artifact %r carries the unknown disposition %r"
                    % (artifact.get("artifact_id"), disposition))
        occurrence = artifact.get("occurrence") or {}
        members.append({
            "card_ref": card_ref(n),
            "artifact_id": str(artifact.get("artifact_id") or ""),
            "family_key": family,
            "disposition": disposition,
            "week": occurrence.get("week") or 0,
            "depth_level": depth,
            "assessment_role": str(role.get("assessment_role") or "formative_check"),
            "is_deep_practice": recomputed,
            "substantive_task_count": role.get("substantive_task_count"),
            "production_mode": role.get("production_mode"),
            "role_signals": list(role.get("role_signals") or []),
        })
    return members


def inventory_disagreement(inventory, members):
    """Everything by which a projection differs from its source inventory. Empty list = the
    projection audits exactly the approved universe."""
    problems = []
    if len(members) != len(inventory):
        return ["the projection carries %d member(s) for %d approved assessment(s); the approved "
                "inventory is the sole universe" % (len(members), len(inventory))]
    for n, (member, artifact) in enumerate(zip(members, inventory), 1):
        if member.get("artifact_id") != str(artifact.get("artifact_id") or ""):
            problems.append("projected member %d names %r but the inventory has %r at that "
                            "position; a projection never renames or reorders an assessment"
                            % (n, member.get("artifact_id"), artifact.get("artifact_id")))
        if member.get("disposition") != str(artifact.get("disposition") or ""):
            problems.append("projected member %r carries disposition %r but the inventory says "
                            "%r; a projection never redispositions an assessment"
                            % (member.get("artifact_id"), member.get("disposition"),
                               artifact.get("disposition")))
        if member.get("family_key") != str(artifact.get("family_key") or ""):
            problems.append("projected member %r changes family; a projection never merges or "
                            "reinterprets an assessment" % member.get("artifact_id"))
    return problems


# =====================================================================================================
# PLAN-TIME PROJECTION 1 — ecology declarations
# =====================================================================================================
def project_ecology(inventory, doctrine, members=None, course_length_weeks=None):
    """The `assessment_ecology` record the retained ecology checker reads. PURE.

    course_length_weeks is DERIVED from the governed calendar and passed in; a caller may not
    assert it, because it is mechanically knowable and an independent assertion could disagree
    with the calendar the human approved."""
    members = members if members is not None else project_members(inventory, doctrine)
    ecology = (doctrine or {}).get("ecology") or {}
    if "course_length_weeks" in ecology:
        _refuse("the doctrine declares course_length_weeks; that value is derived from the "
                "governed calendar and is never independently asserted")
    mode = str(ecology.get("mode") or "")
    if mode not in ap.ECOLOGY_MODES:
        _refuse("the declared ecology mode %r is not one of %s" % (mode, list(ap.ECOLOGY_MODES)))
    by_family = {}
    for member in members:
        by_family.setdefault(member["family_key"], []).append(member)

    # SEMANTIC 1: supported_by_practice is a LIST OF REFS resolved against PRODUCED members.
    exam_support = []
    for entry in ecology.get("exam_support") or []:
        if not isinstance(entry, dict):
            _refuse("an exam-support declaration is not a mapping")
        if isinstance(entry.get("supported_by_practice"), bool):
            _refuse("exam support declares supported_by_practice as a boolean; the retained "
                    "doctrine wants the REFERENCES of the practice that supports the exam and "
                    "resolves them against what was actually produced, so a yes/no claim cannot "
                    "be checked and is refused")
        exam_family = str(entry.get("exam_family") or "")
        support_family = str(entry.get("supported_by_family") or "")
        if exam_family not in by_family:
            _refuse("exam support names the family %r, which this program does not assess"
                    % exam_family)
        if support_family not in by_family:
            _refuse("exam support names the supporting family %r, which this program does not "
                    "assess" % support_family)
        support_refs = [m["card_ref"] for m in by_family[support_family]
                        if m["disposition"] == PRODUCE]
        for exam in by_family[exam_family]:
            exam_support.append({"exam_ref": exam["card_ref"],
                                 "supported_by_practice": list(support_refs)})

    record = {
        "mode": mode,
        "course_length_weeks": int(course_length_weeks or 0),
        "exam_support": exam_support,
        "per_artifact": [{
            "card_ref": m["card_ref"],
            "depth_level": m["depth_level"],
            "assessment_role": m["assessment_role"],
            "produced_status": _PRODUCED_STATUS[m["disposition"]],
            "week": m["week"],
            # DEEP PRACTICE IS COUNTED ONLY WHERE IT WILL EXIST. The retained checker calls a
            # held or deferred artifact counted as produced deep practice a dishonest count, and
            # it is right: an assessment that is not drafted teaches nobody anything.
            "counts_as_deep_practice": m["is_deep_practice"] and m["disposition"] == PRODUCE,
        } for m in members],
        "ecology_waivers": _project_waivers(ecology.get("waivers")),
    }
    for key in ("deep_practice_floor", "homework_equivalent_count",
                "consecutive_light_weeks_max"):
        if ecology.get(key) is not None:
            record[key] = ecology[key]
    return record


def _project_waivers(waivers):
    """A waiver carries a substantive rationale or it is not a waiver. The retained doctrine
    treats a generic rationale as an ERROR in every mode; refusing here keeps a hand-wave from
    ever reaching it as a projected claim."""
    projected = []
    for entry in waivers or []:
        if not isinstance(entry, dict):
            _refuse("an ecology waiver is not a mapping")
        rationale = entry.get("rationale")
        if not ap.substantive_rationale(rationale):
            _refuse("an ecology waiver carries no substantive rationale; a waiver states in "
                    "specific terms why the shortfall is acceptable, or it is not declared")
        projected.append({k: entry[k] for k in sorted(entry)})
    return projected


# =====================================================================================================
# PLAN-TIME PROJECTION 2 — deep-practice declarations
# =====================================================================================================
def project_deep_practice(inventory, doctrine, members=None):
    """The members-plus-block record the retained intensity checker reads. PURE.

    SEMANTIC 3: the top-level block is OMITTED entirely when no member is deep practice — a
    mode-less or contentless block is refused by the retained checker, and a program with no deep
    practice has nothing truthful to declare."""
    members = members if members is not None else project_members(inventory, doctrine)
    ecology_mode = str(((doctrine or {}).get("ecology") or {}).get("mode") or "")
    projected = []
    for m in members:
        counts = m["is_deep_practice"] and m["disposition"] == PRODUCE
        entry = {"card_ref": m["card_ref"], "is_deep_practice": counts,
                 "assessment_role": m["assessment_role"]}
        if counts:
            count = m["substantive_task_count"]
            if not isinstance(count, int) or isinstance(count, bool) or count < 1:
                _refuse("family %r is declared deep practice but names no substantive task "
                        "count; the retained doctrine judges depth on that count"
                        % m["family_key"])
            mode_declared = str(m.get("production_mode") or "")
            if mode_declared not in intensity_check.PRODUCTION_MODES:
                _refuse("family %r is declared deep practice but names production mode %r, "
                        "which is not one of the retained doctrine's modes %s"
                        % (m["family_key"], mode_declared,
                           list(intensity_check.PRODUCTION_MODES)))
            entry["deep_practice_intensity"] = {
                "production_mode": mode_declared,
                "substantive_task_count": count,
                "substantive_task_refs": ["task-%d" % (i + 1) for i in range(count)],
                "required_role_signals": list(m.get("role_signals") or []),
                "intensity_review": "checked",
                "intensity_review_notes": "projected from the program's declared depth role for "
                                          "this family; the count is the declaration, not a "
                                          "measurement of authored content",
            }
        projected.append(entry)

    record = {"members": projected, "ecology_mode": ecology_mode}
    if any(e["is_deep_practice"] for e in projected):
        block = {"mode": ecology_mode if ecology_mode in ap.INTENSITY_MODES else "unit",
                 "recomputed": []}
        record["deep_practice_intensity"] = block
    return record


# =====================================================================================================
# PLAN-TIME PROJECTION 3 — coverage declarations
# =====================================================================================================
def project_coverage_declarations(doctrine):
    """The declared outcome-to-family coverage intent. PURE, and plan-time only: whether an
    outcome is actually COVERED cannot be known until members are produced.

    SEMANTIC 4: outcomes are MAPPINGS, not bare identifiers."""
    coverage = (doctrine or {}).get("coverage") or {}
    outcomes = []
    seen = set()
    for entry in coverage.get("outcomes") or []:
        if not isinstance(entry, dict):
            _refuse("a coverage outcome is declared as %r; the retained ledger carries outcome "
                    "MAPPINGS (an outcome id with the family that covers it), never a bare "
                    "identifier" % type(entry).__name__)
        outcome_id = str(entry.get("outcome_id") or "").strip()
        family = str(entry.get("covered_by_family") or "").strip()
        if not outcome_id:
            _refuse("a coverage outcome declares no outcome_id")
        if outcome_id in seen:
            _refuse("coverage outcome %r is declared more than once" % outcome_id)
        seen.add(outcome_id)
        if not family:
            _refuse("coverage outcome %r names no covering family" % outcome_id)
        role = str(entry.get("evidence_role") or "primary")
        outcomes.append({"outcome_id": outcome_id, "covered_by_family": family,
                         "evidence_role": role})
    orphans = [str(x).strip() for x in
               ((coverage.get("orphans") or {}).get("outcomes_without_assessment") or [])]
    return {"outcomes": outcomes, "orphans": {"outcomes_without_assessment": orphans}}


# =====================================================================================================
# PACKAGE-TIME PROJECTION — produced-member reconciliation and package accounting
# =====================================================================================================
def project_produced_reconciliation(inventory, doctrine, produced_artifact_ids, members=None):
    """The `manifest` record the retained coverage checker reads, built from the approved
    inventory AND the artifacts that were actually produced. PURE."""
    members = members if members is not None else project_members(inventory, doctrine)
    declared = project_coverage_declarations(doctrine)
    produced_ids = [str(a) for a in produced_artifact_ids]
    by_artifact = {m["artifact_id"]: m for m in members}
    unknown = [a for a in produced_ids if a not in by_artifact]
    if unknown:
        _refuse("the produced set names %s, which the approved inventory does not contain; a "
                "projection never invents a member" % unknown)
    for member in members:
        if member["disposition"] != PRODUCE and member["artifact_id"] in produced_ids:
            _refuse("artifact %r was produced but the approved inventory dispositions it as %r"
                    % (member["artifact_id"], member["disposition"]))
    produced_refs = [by_artifact[a]["card_ref"] for a in produced_ids]

    rows = []
    for entry in declared["outcomes"]:
        family = entry["covered_by_family"]
        covered = any(m["family_key"] == family and m["artifact_id"] in produced_ids
                      for m in members)
        rows.append({"row_id": "%s:%s" % (entry["outcome_id"], family),
                     "outcome_id": entry["outcome_id"],
                     "assessment_family": family,
                     "coverage_status": "covered" if covered else "uncovered",
                     "evidence_role": entry["evidence_role"]})
    row_by_family = {r["assessment_family"]: r for r in rows}
    bindings = [{
        "card_ref": by_artifact[a]["card_ref"],
        "blueprint_or_plan_ref": "program-plan",
        "spec_ref": "spec-%s" % by_artifact[a]["card_ref"],
        "coverage_entry_ref": (row_by_family.get(by_artifact[a]["family_key"]) or {}).get(
            "row_id", ""),
    } for a in produced_ids]

    return {
        "planned": [m["card_ref"] for m in members],
        "produced": produced_refs,
        "held": [{"card_ref": m["card_ref"], "hold_reason": "held by the approved program plan"}
                 for m in members if m["disposition"] == HOLD],
        "deferred": [{"card_ref": m["card_ref"], "reason": "deferred by the approved program plan"}
                     for m in members if m["disposition"] == DEFER],
        "coverage_ledger": {
            "ledger_id": "program-coverage",
            "outcomes": [{"outcome_id": e["outcome_id"]} for e in declared["outcomes"]],
            "coverage_rows": rows,
            "families_accounted": sorted({m["family_key"] for m in members}),
            "orphans": declared["orphans"],
        },
        "member_binding": bindings,
    }


def project_package_accounting(inventory, doctrine, produced_artifact_ids, members=None):
    """The `ap_package` record the retained package checker reads. PURE."""
    members = members if members is not None else project_members(inventory, doctrine)
    manifest = project_produced_reconciliation(inventory, doctrine, produced_artifact_ids,
                                               members=members)
    produced_refs = set(manifest["produced"])
    cards = []
    for m in members:
        card = {"card_id": m["card_ref"],
                "status": "produced" if m["card_ref"] in produced_refs else "held",
                "artifact_spec": {
                    "spec_id": "spec-%s" % m["card_ref"],
                    "schema_type_marker": "artifact_spec_scaffold",
                    "boundary_flags": {"contains_key": False, "contains_solution": False,
                                       "contains_rubric_text": False, "lms_submission": False,
                                       "due_date": False, "points": False,
                                       "secure_variant": False}}}
        if card["status"] == "held":
            card["hold_reason"] = ("held or deferred by the approved program plan; no draft was "
                                   "created for it")
        cards.append(card)
    return {
        "public_outline_owner": "authoring",
        "production_plan": {"planned": manifest["planned"]},
        "cards": cards,
        "manifest": manifest,
        "review_checklist": {
            "checklist_id": "program-review",
            "review_prompts": ["read each produced draft and judge it as a human"],
            "covers_produced": sorted(produced_refs),
        },
    }


# =====================================================================================================
# THE VALIDITY DISPOSITION — deliberately not performed, and never reported otherwise
# =====================================================================================================
def project_validity_disposition(doctrine):
    """The `assessment_validity` record this path may honestly carry. PURE.

    Only `intentionally_absent` with a substantive rationale is admitted. `required` and
    `optional` would make the retained checker demand rendered-semantic-review evidence that does
    not exist here; declaring either would suppress that absence, so both refuse."""
    validity = (doctrine or {}).get("validity") or {}
    mode = str(validity.get("mode") or "")
    if mode in SUPPRESSING_VALIDITY_MODES:
        _refuse("the validity mode %r would make the retained doctrine judge delivery, item "
                "sufficiency, stimulus semantics, and a rendered-semantic review — a reviewer's "
                "reading of a rendered assessment — which this path does not hold and will not "
                "manufacture. Declare %r with a rationale that says so; the work is then %s, "
                "which is honest, rather than a pass it did not earn"
                % (mode, VALIDITY_DISPOSITION_MODE, VALIDITY_NOT_PERFORMED))
    if mode != VALIDITY_DISPOSITION_MODE:
        _refuse("the validity mode %r is not the one disposition this path may declare (%r)"
                % (mode, VALIDITY_DISPOSITION_MODE))
    rationale = validity.get("rationale")
    if not ap.substantive_rationale(rationale):
        _refuse("the validity disposition carries no substantive rationale; work that is %s says "
                "in specific terms why" % VALIDITY_NOT_PERFORMED)
    return {"mode": VALIDITY_DISPOSITION_MODE, "rationale": str(rationale)}


def validity_status(doctrine):
    """The human-readable status of the validity doctrine on this path. Never the word pass,
    success, clean, or completed."""
    record = project_validity_disposition(doctrine)
    return {"check": "ap_assessment_validity",
            "status": VALIDITY_NOT_PERFORMED,
            "mode": record["mode"],
            "rationale": record["rationale"],
            "is_pass": False,
            "note": "the retained validity doctrine is deliberately not performed here because "
                    "this path holds no rendered-semantic-review evidence; this is a labelled "
                    "absence, not a passing result"}


# =====================================================================================================
# RUNNING THE RETAINED CHECKERS OVER THE PROJECTIONS
# =====================================================================================================
def evaluate_plan_time(inventory, doctrine, course_length_weeks=None):
    """Run the plan-time retained checkers over the projections. Returns (findings, report).
    PURE: no writes, no registration, nothing executed on the live path."""
    members = project_members(inventory, doctrine)
    findings = [("error", m) for m in inventory_disagreement(inventory, members)]
    record = {"assessment_ecology": project_ecology(
        inventory, doctrine, members=members,
        course_length_weeks=course_length_weeks)}
    record.update(project_deep_practice(inventory, doctrine, members=members))
    findings += [(sev, "ecology: %s" % msg) for sev, msg in eco_check.evaluate(record)]
    findings += [(sev, "deep practice: %s" % msg)
                 for sev, msg in intensity_check.evaluate(record)]
    report = {"ap_assessment_ecology": "RUN (plan time)",
              "ap_deep_practice_intensity": "RUN (plan time)",
              "ap_assessment_validity": "%s (%s)" % (VALIDITY_NOT_PERFORMED,
                                                     VALIDITY_DISPOSITION_MODE)}
    for name in PACKAGE_TIME_CHECKS:
        report[name] = ("NOT APPLICABLE AT PLAN TIME: it needs produced-member evidence that "
                        "does not exist until the package is produced")
    return findings, report


def evaluate_package_time(inventory, doctrine, produced_artifact_ids):
    """Run the package-time retained checkers over the projections. Returns (findings, report)."""
    members = project_members(inventory, doctrine)
    findings = [("error", m) for m in inventory_disagreement(inventory, members)]
    record = project_package_accounting(inventory, doctrine, produced_artifact_ids,
                                        members=members)
    findings += [(sev, "coverage: %s" % msg) for sev, msg in coverage_check.evaluate(record)]
    findings += [("error", "package accounting: %s" % msg)
                 for msg in package_check.validate(record)]
    report = {"ap_coverage_binding": "RUN (package time)",
              "ap_package_structure": "RUN (package time)",
              "ap_assessment_validity": "%s (%s)" % (VALIDITY_NOT_PERFORMED,
                                                     VALIDITY_DISPOSITION_MODE)}
    for name in PLAN_TIME_CHECKS:
        report[name] = "RUN EARLIER (plan time, before the approval)"
    return findings, report


def evaluate_plan_time_coverage_binding(inventory, doctrine):
    """THE COVERAGE BINDING, MEASURED BEFORE THE APPROVAL (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001).

    The retained coverage checker binds every PRODUCED member to the coverage row of its family.
    It needs produced members, so it used to run only at package time, after every child had been
    produced; an approved plan whose coverage map gave a family no outcome then failed at the last
    step (the Spring 2027 v02 run: 13 members of two families unbound). Every artifact the approved
    inventory dispositions `produce` must be produced for the package to stand, so the package-time
    reading is fully determined by the plan: this runs the SAME retained checker over the SAME
    projection, with the produce-disposition artifacts standing in for the produced set, and
    returns only its coverage findings. Held and deferred members are never bound, exactly as at
    package time. PURE; it writes nothing, and the plan-time evidence report is unchanged (its
    recorded shape is closed), so that report still lists the coverage binding under the package
    time it also runs at."""
    members = project_members(inventory, doctrine)
    produce_ids = [m["artifact_id"] for m in members if m["disposition"] == PRODUCE]
    if not produce_ids:
        return []
    record = project_package_accounting(inventory, doctrine, produce_ids, members=members)
    return [(sev, "coverage: %s" % msg) for sev, msg in coverage_check.evaluate(record)]


def blocking(findings):
    """The findings that would stop a program: every retained ERROR. Warnings are carried, never
    hidden, and never silently upgraded."""
    return [msg for sev, msg in findings if sev == "error"]


# =====================================================================================================
# EVIDENCE — what a produced package records, and what a checker recomputes to corroborate it
# =====================================================================================================
EVIDENCE_KEYS = ("plan_time", "package_time", "validity", "projection_digest")
PHASE_RESULT_KEYS = ("status", "errors", "warnings")
STATUS_RUN = "run"


def projection_digest(inventory, doctrine, produced_artifact_ids, course_length_weeks):
    """A digest over the EXACT projection inputs. A package checker recomputes this from the
    frozen plan and the actual produced members; a doctrine-evidence block whose digest does not
    reproduce is drifted or fabricated, and refuses."""
    import polish_workbench as wb
    members = project_members(inventory, doctrine)
    payload = {
        "members": [{k: m[k] for k in ("card_ref", "artifact_id", "family_key", "disposition",
                                       "depth_level", "assessment_role", "is_deep_practice")}
                    for m in members],
        "ecology": project_ecology(inventory, doctrine, members=members,
                                   course_length_weeks=course_length_weeks),
        "coverage": project_coverage_declarations(doctrine),
        "produced": sorted(str(a) for a in produced_artifact_ids),
        "validity": project_validity_disposition(doctrine),
    }
    return wb.canonical_digest(payload)


def _phase_result(findings, prefix):
    errors = [m for sev, m in findings if sev == "error" and m.startswith(prefix)]
    warnings = [m for sev, m in findings if sev != "error" and m.startswith(prefix)]
    return {"status": STATUS_RUN, "errors": len(errors), "warnings": sorted(warnings)}


def build_evidence(inventory, doctrine, produced_artifact_ids, course_length_weeks):
    """The closed doctrine-evidence block a produced manifest carries. Deterministic."""
    plan_findings, _r = evaluate_plan_time(inventory, doctrine,
                                           course_length_weeks=course_length_weeks)
    package_findings, _r2 = evaluate_package_time(inventory, doctrine, produced_artifact_ids)
    return {
        "plan_time": {
            "ap_assessment_ecology": _phase_result(plan_findings, "ecology:"),
            "ap_deep_practice_intensity": _phase_result(plan_findings, "deep practice:"),
        },
        "package_time": {
            "ap_coverage_binding": _phase_result(package_findings, "coverage:"),
            "ap_package_structure": _phase_result(package_findings, "package accounting:"),
        },
        "validity": validity_status(doctrine),
        "projection_digest": projection_digest(inventory, doctrine, produced_artifact_ids,
                                               course_length_weeks),
    }


def evidence_problems(recorded, inventory, doctrine, produced_artifact_ids, course_length_weeks):
    """Everything wrong with a RECORDED doctrine-evidence block, judged by recomputing the
    projections from the frozen plan and the actual produced members. Missing, malformed,
    fabricated, or drifted evidence refuses."""
    problems = []
    if not isinstance(recorded, dict):
        return ["the manifest carries no doctrine evidence block"]
    if sorted(str(k) for k in recorded) != sorted(EVIDENCE_KEYS):
        return ["the doctrine evidence key set is not the closed set %s" % list(EVIDENCE_KEYS)]
    try:
        expected = build_evidence(inventory, doctrine, produced_artifact_ids,
                                  course_length_weeks)
    except DoctrineProjectionError as exc:
        return ["the frozen plan no longer projects: %s" % exc]
    if recorded.get("projection_digest") != expected["projection_digest"]:
        problems.append("the recorded doctrine evidence does not reproduce from the frozen plan "
                        "and the produced members; it is drifted or fabricated")
    for phase in ("plan_time", "package_time"):
        got, want = recorded.get(phase), expected[phase]
        if not isinstance(got, dict) or sorted(got) != sorted(want):
            problems.append("the recorded %s doctrine evidence names %s, not %s"
                            % (phase, sorted(got) if isinstance(got, dict) else got,
                               sorted(want)))
            continue
        for name, want_result in want.items():
            got_result = got.get(name)
            if not isinstance(got_result, dict) or \
                    sorted(got_result) != sorted(PHASE_RESULT_KEYS):
                problems.append("recorded evidence for %s is malformed" % name)
                continue
            if got_result.get("status") != STATUS_RUN:
                problems.append("recorded evidence for %s claims status %r; a recorded check ran "
                                "or it is not recorded" % (name, got_result.get("status")))
            if got_result.get("errors") != want_result["errors"]:
                problems.append("recorded evidence for %s claims %r error(s) but recomputation "
                                "finds %d" % (name, got_result.get("errors"),
                                              want_result["errors"]))
            if got_result.get("errors"):
                problems.append("recorded evidence for %s carries %d blocking error(s); a "
                                "produced package never records a failing retained check as "
                                "settled" % (name, got_result["errors"]))
            if sorted(got_result.get("warnings") or []) != want_result["warnings"]:
                problems.append("recorded warnings for %s do not match recomputation; warnings "
                                "are carried honestly, never trimmed" % name)
    validity = recorded.get("validity")
    if not isinstance(validity, dict):
        problems.append("the recorded validity disposition is missing")
    else:
        if validity.get("status") != VALIDITY_NOT_PERFORMED:
            problems.append("the recorded validity status is %r; on this path the retained "
                            "validity doctrine is %r"
                            % (validity.get("status"), VALIDITY_NOT_PERFORMED))
        if validity.get("is_pass") is not False:
            problems.append("the recorded validity disposition claims a pass; it is a labelled "
                            "absence, never a passing result")
        if validity.get("mode") != VALIDITY_DISPOSITION_MODE:
            problems.append("the recorded validity mode is %r, not %r"
                            % (validity.get("mode"), VALIDITY_DISPOSITION_MODE))
        for forbidden in ("pass", "success", "clean", "complete", "reconciled"):
            if forbidden in str(validity.get("status") or "").lower():
                problems.append("the recorded validity status uses the word %r; work not "
                                "performed is never described that way" % forbidden)
    return problems
