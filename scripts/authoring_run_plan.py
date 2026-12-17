#!/usr/bin/env python3
"""authoring_run_plan — RP-1: one READ-ONLY Run Plan for one weekly Authoring operation.

WHAT GAP THIS CLOSES. A human could already inspect a page, and the harness could already resolve profiles
and observe evidence. What did not exist was one durable record that carries INTENT into a bounded,
reviewable operation without a person retyping values the resolver and observer already know. That
retyping is not merely tedious: every transcribed identifier is a place where a plan can quietly disagree
with the records it claims to be based on.

WHAT IT IS NOT. It prepares and resolves; it does not act. It writes only its own plan record. It does not
create or revise a page, render Quarto, execute page code, open a change batch, or grant itself any
authorization. The course it inspects is hashed before and after and must be byte-identical.

THE ONE RULE EVERYTHING ELSE SERVES: A RECOMMENDATION IS NOT A DECISION.
The harness may say, with evidence, which construction fits an artifact. It may never write that answer
into the selection field. Without an explicit human selection the plan is PREPARED — the recommendation and
its evidence are recorded, the selection gate stays honestly `not_started`, and nothing downstream may
treat the plan as runnable. There is no house default, by the owner's ratified decision
(`house_default_for_a_new_weekly_page`, option C).

FOUR DIMENSIONS, KEPT APART. The ratified profile model separates:

  * PAGE CONSTRUCTION       which weekly artifact family this is (a human choice)
  * EMPHASIS                an additional standard the composition selects, e.g. the statistics
                            visual-argument standard (a human choice, NEVER inferred from a course name)
  * PRODUCTION STAGE        ordinary production vs a v3-generated draft (a human choice)
  * INVARIANT EVIDENCE POLICY  the locked claim-integrity layer (INHERITED, never operator-selectable)

They are recorded as four fields, not flattened into one course-specific profile. The composition is
DERIVED from the first three; the fourth is reported from the resolved chain so a reader can see it was
inherited rather than chosen.

Evidence, not certification. A resolved plan is evidence that a human chose a construction and that the
resolver agrees what that construction means. It certifies no pedagogy, no correctness, and no readiness.
"""
import argparse
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _observed_expectations as oe  # noqa: E402
import authoring_preflight as pf  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA = "weekly_authoring_run_plan"
REQUEST_SCHEMA = "weekly_authoring_run_request"
VISUAL_STANDARD = "control:statistics_visual_argument_standard"

# The plan's LIFECYCLE (process position), deliberately not a `gate_status`. docs/vocabulary.md keeps those
# vocabularies apart and this does not add a third: readiness is carried by the gates below, in the
# canonical gate_status words.
PREPARED = "prepared_awaiting_human_selection"
SELECTED = "resolved_with_human_selection"
BLOCKED = "blocked_needs_owner_decision"

# Canonical gate_status values this module uses (docs/vocabulary.md).
G_NOT_STARTED = "not_started"
G_PASSED_AUTOMATED = "passed_automated"
G_PASSED_BY_HUMAN = "passed_by_human"
G_BLOCKED = "blocked"

ORDINARY = "ordinary_production"
GENERATED_DRAFT = "v3_generated_draft"
EMPHASIS_VISUAL = "statistics_visual_argument"

# The authorization the FUTURE weekly Authoring operation will need. Recorded, never granted: RP-1 plans at
# `diagnose` and has no path that raises it.
PLANNED_AUTHORIZATION = "draft"

# Production-stage transitions this repository supports. Small and explicit on purpose — a general
# lifecycle engine is out of scope, and an unsupported transition must BLOCK rather than be accepted as a
# label. Promotion is one-way: a produced page cannot be un-produced back into a generated draft.
ALLOWED_STAGE_TRANSITIONS = {
    (GENERATED_DRAFT, ORDINARY): "a draft candidate is promoted to ordinary production by human authoring",
    (GENERATED_DRAFT, GENERATED_DRAFT): "the draft candidate stays a draft candidate",
    (ORDINARY, ORDINARY): "the page stays in ordinary production",
}


class RunPlanError(Exception):
    """The plan could not be prepared or resolved. Never a silent fallback."""


# =====================================================================================================
# the construction space, DERIVED from disk rather than listed here
# =====================================================================================================
def _emphasis_of(pid, base):
    return [EMPHASIS_VISUAL] if oe.selects_control(pid, VISUAL_STANDARD, root=base) else []


def construction_profiles(root=None):
    """The compositions that are CONSTRUCTIONS: accepted, and carrying no emphasis of their own.

    Construction is one dimension and emphasis is another. A composition that exists only to add the
    statistics visual-argument standard to an already-available construction is an EMPHASIS variant, not a
    rival construction, and letting it into the comparison produced two visible faults: it appeared as a
    tied alternative, and adding an emphasis to the recommended construction read as disagreeing with the
    recommendation. Anatomy fit cannot see emphasis at all, so a tie between a construction and its own
    emphasis variant was never information.

    `lifecycle: active` is required here too: a proposed construction may be planned at its own stage, but
    it may not compete for the ordinary-production recommendation.
    """
    base = root or ROOT
    out = {}
    for pid, v in _all_compositions(base).items():
        if v["emphasis"]:
            continue
        if v["anatomy_lifecycle"] != "active":
            continue
        out[pid] = v
    return out


def _all_compositions(root=None):
    """Every selectable (construction, emphasis, stage) triple the repository actually offers.

    Derived by resolving each candidate composition and reading what it IS — its anatomy family, whether it
    selects the visual-argument standard, and its anatomy lifecycle. Hard-coding this table would let the
    repository and the planner drift: a profile retired on disk would still be offered here.
    """
    base = root or ROOT
    out = {}
    for pid in pf.candidate_compositions(base):
        try:
            resolved = oe.resolve_settings(pid, root=base)
            _p, anat = oe.anatomy_profile_path(resolved, root=base)
        except Exception:  # noqa: BLE001 — a composition that will not resolve is not selectable
            continue
        anat_id = str(anat.get("id") or "")
        construction = anat_id.replace("template_profile:course_family_page_anatomy_", "")
        emphasis = [EMPHASIS_VISUAL] if oe.selects_control(pid, VISUAL_STANDARD, root=base) else []
        stage = GENERATED_DRAFT if construction == "v3_generated_notes" else ORDINARY
        out[pid] = {
            "composition": pid,
            "page_construction": construction,
            "anatomy_profile": anat_id,
            "anatomy_lifecycle": str(anat.get("lifecycle") or "unknown"),
            "emphasis": emphasis,
            "production_stage": stage,
        }
    return out


def construction_space(root=None):
    """Backwards-compatible name for the full composition space (constructions AND emphasis variants)."""
    return _all_compositions(root)


def _match_composition(space, construction, emphasis, stage):
    """The unique composition for a (construction, emphasis, stage) triple, or a refusal that says why."""
    want = sorted(emphasis or [])
    hits = [v for v in space.values()
            if v["page_construction"] == construction
            and sorted(v["emphasis"]) == want
            and v["production_stage"] == stage]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        offered = sorted({(v["page_construction"], tuple(v["emphasis"]), v["production_stage"])
                          for v in space.values()})
        raise RunPlanError(
            "no composition on disk provides construction=%r emphasis=%r stage=%r. This is a REFUSAL, not a "
            "reason to fall back to the nearest thing: substituting a different construction would answer a "
            "human's question with a different question's answer. Offered: %s"
            % (construction, want, stage, offered))
    raise RunPlanError("construction=%r emphasis=%r stage=%r is ambiguous across %s"
                       % (construction, want, stage, [h["composition"] for h in hits]))


# =====================================================================================================
# observation + recommendation
# =====================================================================================================
def _selected_control_set(pid, base):
    """Every control the composition selects, WITH the profile in the chain that selected it.

    Built by walking the resolved chain and reading each profile's own `selected_controls`, so the answer
    carries provenance rather than a bare list: a reader can see which layer bound each control, which is
    the difference between "this run is held to the visual-argument standard" and "something upstream
    decided that and nobody can say what".
    """
    out = []
    for entry in oe.profile_chain(pid, root=base):
        doc = (entry or {}).get("record") or {}
        for c in (doc.get("selected_controls") or []):
            if isinstance(c, dict) and c.get("ref"):
                out.append({"ref": c["ref"], "selected_by_profile": entry.get("id"),
                            "required": bool(c.get("required")),
                            "profile_role": c.get("profile_role")})
    return out


def _course_digest(course_root):
    """Hash every file under the course, so 'we did not write' is measured rather than intended."""
    out = {}
    for dp, _dirs, fs in os.walk(course_root):
        for f in sorted(fs):
            p = os.path.join(dp, f)
            try:
                out[os.path.relpath(p, course_root).replace(os.sep, "/")] = \
                    hashlib.sha256(open(p, "rb").read()).hexdigest()
            except OSError:
                pass
    return out


def _recommendation(pre, space, constructions):
    """What the ARTIFACT says fits, with the reason — never a decision.

    Reuses the preflight's family-fit comparison, which ranks by ROLE COVERAGE (how much of a family's own
    declared spine the artifact actually carries), never by fewest findings. Ranking by fewest findings
    would crown whichever profile demanded least, which is the failure the calibration tranche removed.
    """
    fam = pre.get("family_fit_comparison") or {}
    if fam.get("no_profile_describes_this_artifact"):
        return {
            "has_recommendation": False,
            "reason": " ".join(str(fam.get("no_profile_reason") or "").split()),
            "unhomed": True,
        }
    # DIMENSION PURITY. Rank over CONSTRUCTION profiles only, re-deriving the winner rather than taking the
    # preflight's, whose comparison spans every composition including emphasis variants.
    rows = {r.get("control_profile"): r for r in (fam.get("rows") or []) if r.get("evaluated")}
    pure = {pid: r for pid, r in rows.items()
            if pid in constructions and r.get("describes_this_artifact")}
    if not pure:
        return {"has_recommendation": False, "unhomed": True,
                "reason": ("no ACCEPTED construction profile describes this artifact. Emphasis variants and "
                           "non-active constructions are excluded from this comparison by design, so a "
                           "match among them is not a construction match.")}
    def _key(item):
        f = item[1]["fit"]
        return (f["required_roles_unbound"],
                -(f["roles_bound"] / float(f["roles_declared"] or 1)),
                f["unmatched_headings"])
    best = sorted(pure.items(), key=_key)[0][0]
    bf = pure[best]["fit"]
    tied = sorted(pid for pid, r in pure.items()
                  if r["fit"]["required_roles_unbound"] == bf["required_roles_unbound"]
                  and r["fit"]["unmatched_headings"] == bf["unmatched_headings"])
    br = pure.get(best) or {}
    fit = br.get("fit") or {}
    alts = [t for t in tied if t != best]
    return {
        "has_recommendation": bool(best),
        "unhomed": False,
        "recommended_composition": best,
        "recommended_page_construction": (space.get(best) or {}).get("page_construction"),
        "recommended_emphasis": (space.get(best) or {}).get("emphasis", []),
        "recommended_production_stage": (space.get(best) or {}).get("production_stage"),
        "why": ("the artifact carries %s of this family's %s declared roles (%d required role(s) unbound, "
                "%d unmatched heading(s)); ranked by ROLE COVERAGE, never by fewest findings"
                % (fit.get("roles_bound"), fit.get("roles_declared"),
                   fit.get("required_roles_unbound", 0), fit.get("unmatched_headings", 0))),
        "meaningful_alternatives": alts,
        "alternatives_note": (
            "Alternatives are other ACCEPTED CONSTRUCTIONS whose fit is indistinguishable on this measure. A "
            "tie is not a preference."),
        "compared_over": sorted(constructions),
        "excluded_from_comparison": (
            "emphasis variants (a different dimension, invisible to anatomy fit) and constructions whose "
            "anatomy profile is not `lifecycle: active`"),
        "this_is_not_a_decision": (
            "A recommendation describes the ARTIFACT. Which construction this page should be held to is a "
            "human judgement about the course, and no evidence here can make it."),
    }


def _observed_stage(pre, base):
    """The stage the ARTIFACT is in, read from its structure — not from anything it declares.

    The generated-draft anatomy describes what the bounded runtime emits; a produced page binds only a
    minority of it. This uses the coverage the preflight already computed, so it is artifact state rather
    than a self-report. The observer deliberately exposes front-matter field NAMES and never their values,
    so a page cannot simply claim a stage.
    """
    fam = pre.get("family_fit_comparison") or {}
    rows = {r.get("control_profile"): r for r in (fam.get("rows") or []) if r.get("evaluated")}
    draft_pid = None
    for pid, v in _all_compositions(base).items():
        if v["production_stage"] == GENERATED_DRAFT:
            draft_pid = pid
            break
    r = rows.get(draft_pid) or {}
    describes_draft = bool(r.get("describes_this_artifact"))
    fit = r.get("fit") or {}
    return {
        "observed_current": GENERATED_DRAFT if describes_draft else ORDINARY,
        "observed_basis": (
            "the generated-draft anatomy %s this artifact (%s of %s declared roles bound). Read from "
            "structure; the observer never exposes declared front-matter VALUES, so a page cannot claim a "
            "stage it is not in."
            % ("describes" if describes_draft else "does not describe",
               fit.get("roles_bound"), fit.get("roles_declared"))),
        "observed_is_evidence_not_a_choice": (
            "The current stage is a fact about the artifact. Only the REQUESTED next stage is a human "
            "choice, and it is constrained by the allowed transitions."),
    }


def _stage_transition(observed, requested):
    """Constrain the requested next stage. An unsupported transition BLOCKS; it is never relabelled."""
    pair = (observed, requested)
    if pair in ALLOWED_STAGE_TRANSITIONS:
        return {"observed_current": observed, "requested_next": requested,
                "resolved_transition": "%s -> %s" % pair,
                "transition_status": G_PASSED_AUTOMATED,
                "basis": ALLOWED_STAGE_TRANSITIONS[pair]}
    return {"observed_current": observed, "requested_next": requested,
            "resolved_transition": "%s -> %s" % pair,
            "transition_status": G_BLOCKED,
            "basis": ("this repository supports no such transition. Accepting the requested LABEL anyway "
                      "would let a plan describe a stage the artifact is not in and cannot reach. "
                      "Supported: %s" % sorted("%s -> %s" % k for k in ALLOWED_STAGE_TRANSITIONS)),
            "supported": sorted("%s -> %s" % k for k in ALLOWED_STAGE_TRANSITIONS)}


def _planner_operation():
    """What THIS operation is. Deliberately not an Authoring operation."""
    return {
        "purpose": "diagnose",
        "authorization": "diagnose",
        "lane": None,
        "lane_note": ("a planner has NO owner lane. Describing an Authoring operation does not make this one: "
                      "taking the lane of the thing being described is how a read-only tool acquires a write "
                      "posture nobody granted."),
        "writes": "its own plan record only",
        "may_not": ["create or revise a page", "render", "execute page code", "open a change batch",
                    "promote, publish or release", "read private assessment content"],
    }


def _planned_operation(request):
    """What the FUTURE operation would be, and what it would REQUIRE. Recording is not granting."""
    return {
        "purpose": "author",
        "lane": "authoring",
        "target_surface": str(request.get("target_surface") or "public"),
        "authorization_required": PLANNED_AUTHORIZATION,
        "authorization_status": "not_granted",
        "authorization_grant_ref": None,
        "human_grant_required": True,
        "granted_by_this_plan": False,
        "recording_is_not_granting": (
            "This records that a future weekly Authoring run would need `%s` authorization. It does not "
            "grant it, and nothing in this record can. The requirement is written down precisely BECAUSE it "
            "is unmet: a plan that omitted it until it was granted would hide the one thing standing "
            "between a selection and a run." % PLANNED_AUTHORIZATION),
        "three_things_that_are_not_each_other": (
            "a RECOMMENDATION is not a SELECTION; a SELECTION is not an AUTHORIZATION; an AUTHORIZATION is "
            "not an EXECUTION. This plan can reach the second and records the need for the third."),
    }


# =====================================================================================================
# prepare
# =====================================================================================================
def _require(req, field):
    v = req.get(field)
    if v is None or (isinstance(v, str) and not v.strip()):
        raise RunPlanError("the run request declares no %s" % field)
    return v


def prepare(request, root=None):
    """Prepare one read-only Run Plan from a human request. Writes nothing outside the returned record."""
    base = root or ROOT
    if request.get("schema_type") != REQUEST_SCHEMA:
        raise RunPlanError("not a %s request" % REQUEST_SCHEMA)
    course_root = os.path.abspath(_require(request, "course_root"))
    target = str(_require(request, "target_page")).replace("\\", "/")
    if not os.path.isdir(course_root):
        raise RunPlanError("course_root does not exist: %s" % course_root)
    if not os.path.isfile(os.path.join(course_root, *target.split("/"))):
        raise RunPlanError("target_page does not exist: %s/%s" % (course_root, target))
    if str(request.get("lane") or "authoring") != "authoring":
        raise RunPlanError("RP-1 plans WEEKLY AUTHORING only; lane=%r is out of scope and is refused rather "
                           "than approximated" % request.get("lane"))
    auth = str(request.get("authorization") or "diagnose")
    if auth != "diagnose":
        raise RunPlanError("RP-1 is read-only and plans at authorization=diagnose. A request asking for %r "
                           "is refused: a planner that could raise its own authorization would be the "
                           "self-escalation the authority model forbids." % auth)

    space = _all_compositions(base)
    constructions = construction_profiles(base)
    before = _course_digest(course_root)

    # ONE preflight, through the existing engine. The composition passed in is a NEUTRAL vantage point for
    # observing the artifact; the recommendation comes from the family-fit comparison across every
    # composition, not from this one.
    vantage = "control_profile:authoring_weekly_course_page"
    pre = pf.preflight_page(course_root, target, vantage, compare_all=True, root=base)
    after = _course_digest(course_root)
    drift = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))

    rec = _recommendation(pre, space, constructions)
    stage = _observed_stage(pre, base)
    transition = _stage_transition(stage["observed_current"],
                                   str(request.get("production_stage") or stage["observed_current"]))
    transition.update({k: v for k, v in stage.items() if k != "observed_current"})
    plan = {
        "schema_type": SCHEMA,
        "mode": "read_only",
        "planner_operation": _planner_operation(),
        "planned_operation": _planned_operation(request),
        "production_stage": transition,
        "runnable": False,
        "why_not_runnable": (
            "Runnable requires BOTH a human construction selection AND the authorization the planned "
            "operation needs. RP-1 can reach the first and can only RECORD the need for the second."),
        "request": {
            "intent": request.get("intent"),
            "purpose": "author",
            "lane": "authoring",
            "target_surface": str(request.get("target_surface") or "public"),
            "authorization": auth,
            "review_cadence": str(request.get("review_cadence") or "checkpointed"),
            "course_root": course_root.replace("\\", "/"),
            "target_page": target,
        },
        "course_evidence": {
            "observation": pre.get("observation"),
            "source_digest": (pre.get("observation") or {}).get("source_digest"),
            "observed_by": "scripts/_artifact_observation.py via scripts/authoring_preflight.py",
            "provenance": ("observed from the artifact on disk, not from the request. A declaration in the "
                           "request cannot satisfy course-observation evidence."),
            "vantage_composition": vantage,
            "vantage_note": ("the composition the observation was taken through; the RECOMMENDATION comes "
                             "from the comparison across every composition, not from this one"),
        },
        "recommendation": rec,
        "construction_space": sorted(
            {(v["page_construction"], tuple(v["emphasis"]), v["production_stage"], v["anatomy_lifecycle"])
             for v in space.values()}),
        "selection": None,
        "resolved_composition": None,
        "no_write_evidence": {
            "course_files_hashed": len(before),
            "course_byte_identical": not drift,
            "differences": drift[:5],
            "claim": ("'we intended not to write' and 'we did not write' are different claims; only the "
                      "second is evidence, and this is the second"),
        },
        "grants_no_authority": {
            "may_create_or_revise_a_page": False,
            "may_render": False,
            "may_execute_page_code": False,
            "may_open_a_change_batch": False,
            "may_promote_or_release": False,
            "may_read_private_assessment_content": False,
            "may_decide_the_construction": False,
        },
        "limitations": (
            "A prepared plan is evidence about an artifact and a record of intent. It certifies no pedagogy, "
            "no correctness, no accessibility, and no readiness, and it authorizes nothing."),
    }

    if drift:
        raise RunPlanError("the read-only preparation MODIFIED the course: %s" % drift[:3])

    # --- an unsupported production-stage transition blocks, before anything is selected ------------
    if transition["transition_status"] == G_BLOCKED:
        plan["plan_state"] = BLOCKED
        plan["gates"] = _gates(course_ok=True, recommended=False, selected=False, resolved=False,
                               blocked_reason="unsupported production-stage transition")
        plan["decisions"] = list(pre.get("human_decisions_required") or [])
        plan["why_blocked"] = (
            "The requested production stage cannot be reached from the stage the artifact is observed to be "
            "in: %s. %s" % (transition["resolved_transition"], transition["basis"]))
        return plan

    # --- the unhomed boundary: block, never fall back --------------------------------------------
    if rec.get("unhomed"):
        homing = pre.get("artifact_family_homing") or {}
        plan["plan_state"] = BLOCKED
        plan["gates"] = _gates(course_ok=True, recommended=False, selected=False, resolved=False,
                               blocked_reason="no construction describes this artifact")
        plan["decisions"] = [homing.get("blocking_decision")] + list(pre.get("human_decisions_required") or [])
        plan["why_blocked"] = (
            "No page construction on disk describes this artifact, so there is nothing to recommend and "
            "nothing may be installed as a fallback. Routing it to the nearest-fitting family would answer "
            "an open owner decision by implication, on the evidence of one page. The lab/workshop family is "
            "the recorded instance of this question and remains unhomed.")
        return plan

    plan["decisions"] = list(pre.get("human_decisions_required") or [])
    sel = request.get("page_construction_selection")
    if not sel:
        plan["plan_state"] = PREPARED
        plan["gates"] = _gates(course_ok=True, recommended=True, selected=False, resolved=False)
        plan["awaiting"] = {
            "decision": "page_construction_selection",
            "decision_authority": "human_reserved",
            "what_matthew_must_decide": (
                "which page construction this week is held to, and whether any emphasis applies"),
            "the_recommendation_is_not_the_answer": (
                "The plan records a recommendation and its evidence. It does NOT record a selection, and "
                "nothing downstream may read it as one. There is no house default: by the ratified decision "
                "`house_default_for_a_new_weekly_page` (option C), a request naming no construction surfaces "
                "this decision rather than proceeding."),
        }
        return plan

    return _apply_selection(plan, request, space, base)


def _apply_selection(plan, request, space, base):
    """Record an EXPLICIT human selection and resolve it. Never invents or overrides one."""
    prov = request.get("selection_provenance") or {}
    who = str(prov.get("selected_by") or "").strip()
    if not who:
        raise RunPlanError("a construction selection was supplied with no `selection_provenance.selected_by`. "
                           "A selection nobody can be asked about is not a human decision.")
    if who.lower() in ("harness", "model", "claude", "runtime", "process", "recommendation", "automatic"):
        raise RunPlanError("selection_provenance.selected_by is %r, which is not a named human. The harness "
                           "may prepare a plan; only a person may select its construction." % who)
    construction = str(request.get("page_construction_selection"))
    emphasis = list(request.get("emphasis") or [])
    want_emphasis = sorted(emphasis)
    stage = str(request.get("production_stage") or ORDINARY)

    match = _match_composition(space, construction, emphasis, stage)

    # --- lifecycle: a proposed construction may not enter ordinary production silently ---------
    life = match["anatomy_lifecycle"]
    if stage == ORDINARY and life != "active":
        raise RunPlanError(
            "construction %r resolves to anatomy profile %s whose lifecycle is %r. A construction that is "
            "not ACTIVE may not enter ordinary production: its required roles evaluate at advisory posture, "
            "so a plan built on it would look governed while blocking nothing. Ratify it, or plan at "
            "production_stage=%s." % (construction, match["anatomy_profile"], life, GENERATED_DRAFT))

    pid = match["composition"]
    resolved = oe.resolve_settings(pid, root=base)
    provenance = oe.provenance_record(pid, resolved, root=base)
    capability = oe.page_construction_capability(pid, resolved, root=base)
    if not capability.get("evaluable_for_ordinary_weekly_production"):
        raise RunPlanError("the selected composition cannot govern an ordinary weekly page: %s"
                           % capability.get("blocking_decision", {}).get("decision"))

    rec = plan.get("recommendation") or {}
    # AGREEMENT IS ABOUT THE CONSTRUCTION, because that is what the recommendation is about. Family fit is
    # ranked by ANATOMY coverage, which is deliberately blind to emphasis: compositions sharing one anatomy
    # profile tie by construction. Reporting "you disagreed" because a human ADDED an emphasis to the very
    # construction that was recommended would be false, and would train a reader to ignore the notice that
    # matters — a genuine construction disagreement.
    rec_constr = rec.get("recommended_page_construction")
    disagrees = bool(rec.get("has_recommendation")) and rec_constr != construction
    emphasis_added = sorted(set(want_emphasis) - set(rec.get("recommended_emphasis") or []))
    plan["selection"] = {
        "page_construction": construction,
        "emphasis": sorted(emphasis),
        "production_stage": stage,
        "selected_composition": pid,
        "selected_by": who,
        "selected_on": prov.get("date"),
        "basis": prov.get("basis"),
        "decision_authority": "human_reserved",
        "agrees_with_recommendation": not disagrees,
        "emphasis_added_beyond_recommendation": emphasis_added,
        "emphasis_note": (
            ("The human added emphasis %s. This is NOT a disagreement: anatomy fit ranks constructions and "
             "is deliberately blind to emphasis, so the recommendation had no view to disagree with. "
             "Emphasis binds because it was explicitly selected." % emphasis_added)
            if emphasis_added else None),
        "disagreement_is_preserved": (
            ("The human selected construction %r; the artifact-fit recommendation was %r. The SELECTION "
             "governs. The recommendation is kept beside it, unaltered, because a planner that quietly "
             "replaced a human choice with a better-fitting one would be deciding, not advising — and "
             "because the course may be meant to rise to a standard it does not yet meet."
             % (construction, rec_constr)) if disagrees else None),
    }
    plan["resolved_composition"] = {
        "composition": pid,
        "profile_chain": [e.get("id") for e in oe.profile_chain(pid, root=base)],
        "anatomy_profile": match["anatomy_profile"],
        "anatomy_lifecycle": life,
        "selected_controls": _selected_control_set(pid, base),
        "expectation_provenance": provenance.get("expectations"),
        "emphasis_controls": ([VISUAL_STANDARD] if EMPHASIS_VISUAL in emphasis else []),
        "emphasis_binding": (
            "The emphasis binds because this composition SELECTS the control, an explicit recorded choice. "
            "Discipline names, course titles, directory names and filename stems never bind it."),
        "invariant_evidence_policy": {
            "locked_groups": oe.invariant_layer_groups(resolved),
            "inherited_not_selected": (
                "The invariant claim-integrity layer is INHERITED from control_profile:base_invariant and is "
                "locked: no descendant may re-declare it in either direction, and no operator selects it. It "
                "is reported here so a reader can see it applied, not so anyone can choose it."),
        },
        "resolved_by": "scripts/_observed_expectations.py (the canonical resolver)",
    }
    plan["required"] = _required_surface(pid, resolved, base)
    plan["plan_state"] = SELECTED
    plan["gates"] = _gates(course_ok=True, recommended=bool(rec.get("has_recommendation")),
                           selected=True, resolved=True)
    return plan


def _required_surface(pid, resolved, base):
    """Checks, gates and obligations the ordinary weekly path owes — derived, not transcribed."""
    groups = oe.page_construction_groups(resolved)
    return {
        "checks": ["check:page_observed_anatomy", "check:page_observed_visual_evidence"],
        "checks_note": ("the ordinary observed-evidence obligations for a weekly page; each compares a "
                        "declaration against the artifact rather than against itself"),
        "expectation_groups": sorted(groups),
        "receipts_expected": ["one observed-evidence receipt per executed check, carrying the profile id and "
                              "version that supplied every value"],
        "human_reserved_regardless": [
            "mathematical and statistical correctness", "pedagogical adequacy",
            "interpretation quality", "rendered accessibility conformance", "source rights", "release"],
    }


def _gates(course_ok, recommended, selected, resolved, blocked_reason=None):
    """Readiness in the CANONICAL gate_status words. No new ladder."""
    return {
        "course_observed": G_PASSED_AUTOMATED if course_ok else G_BLOCKED,
        "construction_recommended": (
            G_BLOCKED if blocked_reason else (G_PASSED_AUTOMATED if recommended else G_NOT_STARTED)),
        "construction_selected": G_PASSED_BY_HUMAN if selected else (
            G_BLOCKED if blocked_reason else G_NOT_STARTED),
        "composition_resolved": G_PASSED_AUTOMATED if resolved else (
            G_BLOCKED if blocked_reason else G_NOT_STARTED),
        "production_stage_transition": G_BLOCKED if blocked_reason else G_PASSED_AUTOMATED,
        "downstream_authorization": G_NOT_STARTED,
        "gate_note": ("`construction_selected` is the only gate a human can close here, and it is "
                      "`not_started` until a person selects — never `passed_automated` because the evidence "
                      "was strong. `downstream_authorization` is ALWAYS `not_started` in RP-1: this planner "
                      "records that the future run needs authorization and has no path that grants it."),
    }


# =====================================================================================================
# durable record + downstream consumption
# =====================================================================================================
def save(plan, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(plan, fh, sort_keys=False, allow_unicode=True, width=110)
    return path


def load(path):
    with open(path, encoding="utf-8") as fh:
        d = yaml.safe_load(fh) or {}
    if d.get("schema_type") != SCHEMA:
        raise RunPlanError("not a %s record: %s" % (SCHEMA, path))
    return d


class StalePlan(RunPlanError):
    """The plan was valid when written and is not valid now. Never silently refreshed."""


def _effective_resolution(pid, base):
    """Everything a consumer depends on, re-derived from canonical records right now."""
    resolved = oe.resolve_settings(pid, root=base)
    _p, anat = oe.anatomy_profile_path(resolved, root=base)
    return {
        "composition": pid,
        "profile_chain": [e.get("id") for e in oe.profile_chain(pid, root=base)],
        "anatomy_profile": str(anat.get("id") or ""),
        "anatomy_lifecycle": str(anat.get("lifecycle") or ""),
        "selected_controls": _selected_control_set(pid, base),
        "invariant_locked_groups": oe.invariant_layer_groups(resolved),
    }


def consume(plan, root=None):
    """The downstream seam, FAIL-CLOSED.

    It re-resolves through the canonical resolver rather than trusting the stored chain, and it re-observes
    the artifact rather than trusting the recorded digest. A plan is a claim about a moment; consuming one
    asserts that the moment still holds. Every way that can stop being true refuses:

      * no explicit human selection             -> not consumable (a recommendation is not a decision)
      * the artifact's bytes have changed       -> STALE
      * canonical re-resolution differs         -> SUPERSEDED
      * the stored composition was tampered     -> INVALID
      * a selected identity is no longer usable -> SUPERSEDED

    A stale plan is NEVER quietly updated to the new composition. Refreshing it would transfer a human's
    decision onto material they never saw — the same error as writing a recommendation into a selection,
    one step further downstream.
    """
    base = root or ROOT
    if plan.get("plan_state") != SELECTED or not plan.get("selection"):
        raise RunPlanError("this plan carries no human selection, so there is nothing to consume. A PREPARED "
                           "plan is not runnable, and its recommendation is not a decision.")
    sel = plan["selection"]
    pid = sel.get("selected_composition")
    stored = plan.get("resolved_composition") or {}

    if pid not in _all_compositions(base):
        raise StalePlan("INVALID: the stored composition %r is not a composition this repository offers." % pid)
    if stored.get("composition") != pid:
        raise StalePlan("INVALID: the selection names %r but resolved_composition names %r. A record that "
                        "disagrees with itself is tampered or corrupt." % (pid, stored.get("composition")))

    req = plan.get("request") or {}
    course_root, target = req.get("course_root"), req.get("target_page")
    bound = (plan.get("course_evidence") or {}).get("source_digest")
    if course_root and target and bound:
        full = os.path.join(course_root, *str(target).split("/"))
        if not os.path.isfile(full):
            raise StalePlan("STALE: the target artifact %s no longer exists." % target)
        import _artifact_observation as ao
        now = ((ao.observe_instructional_file(course_root, target) or {})
               .get("provenance") or {}).get("source_digest")
        if now != bound:
            raise StalePlan(
                "STALE: the target artifact changed since this plan was resolved (bound %s, now %s). The "
                "human selected a construction for the page as it was, and it is not that page now. Prepare "
                "a new plan; this one is not silently refreshed."
                % (str(bound)[:12], str(now)[:12]))

    now_res = _effective_resolution(pid, base)
    if sel.get("production_stage") == ORDINARY and now_res["anatomy_lifecycle"] != "active":
        raise StalePlan("SUPERSEDED: the selected construction's anatomy profile is now %r, not `active`, so "
                        "it may no longer govern ordinary production." % now_res["anatomy_lifecycle"])

    drift = []
    for field in ("profile_chain", "anatomy_profile", "selected_controls"):
        if stored.get(field) is not None and stored.get(field) != now_res[field]:
            drift.append(field)
    was_locked = (stored.get("invariant_evidence_policy") or {}).get("locked_groups")
    if was_locked is not None and was_locked != now_res["invariant_locked_groups"]:
        drift.append("invariant_locked_groups")
    if drift:
        raise StalePlan(
            "SUPERSEDED: canonical re-resolution no longer reproduces what this plan recorded (%s changed). "
            "The governing records moved under the plan. A changed resolution requires a newly prepared or "
            "explicitly reviewed plan; updating this one in place would present new governance as though a "
            "human had approved it." % ", ".join(drift))

    po = plan.get("planned_operation") or {}
    out = dict(now_res)
    out.update({
        "page_construction": sel["page_construction"],
        "emphasis": sorted(sel.get("emphasis") or []),
        "production_stage": sel["production_stage"],
        "checks": (plan.get("required") or {}).get("checks"),
        "selected_by": sel.get("selected_by"),
        "consumable": True,
        "authorization_required": po.get("authorization_required"),
        "authorization_status": po.get("authorization_status"),
        "runnable": False,
        "runnable_note": ("consumable is not runnable: the planned operation still requires %r "
                          "authorization, which this plan records and does not grant."
                          % po.get("authorization_required")),
    })
    return out


def runnable(plan, root=None, grant=None, ledger_root=None):
    """True only if the plan is consumable AND the authority the planned run needs has actually been granted.

    RUNNABILITY IS A JOINT PROPERTY OF A PLAN, A GRANT, AND THE WORLD — never a field on the plan. AW-1
    added the grant path, and the shape it did NOT take matters as much as the one it did: nothing writes
    `authorization_status: granted` into the plan record. Doing so would make a plan that had been
    authorized indistinguishable from one that had authorized itself, and — because the grant binds the
    plan's own immutable digest — the write would break the very binding it claimed to record. So the plan
    stays exactly as the human left it, and this function measures the three together.

    `grant=None` keeps RP-1's original meaning intact: a plan that merely CLAIMS its authorization was
    granted is still not runnable, because the claim is a field in a record and a grant is a human act.
    That path is what the RP-1 regressions exercise, and it stays false for every plan RP-1 can produce.

    Never mutates the plan, the grant, or the exercise ledger.
    """
    try:
        consume(plan, root=root)
    except RunPlanError:
        return False
    if grant is None:
        # A PLAN'S OWN CLAIM IS NOT A GRANT. Before AW-1 this branch returned True when the record said
        # `authorization_status: granted` — harmless while nothing consumed the answer, and exactly the
        # `selection = authorization` collapse the moment something did. A record that could authorize
        # itself by carrying a field is the same failure as a recommendation written into a selection, and
        # `runnable()` now gates a write. There is no path here that returns True without a grant.
        return False
    import authoring_draft_grant as adg
    return bool(adg.runnable_verdict(plan, grant, root=root, consume=consume,
                                     ledger_root=ledger_root)["runnable"])



# =====================================================================================================
# the human-facing surface
# =====================================================================================================
def render(plan):
    """What Matthew reads. Control identifiers stay in the record; this is the decision surface."""
    r = plan.get("request") or {}
    L = []
    L.append("WEEKLY AUTHORING RUN PLAN  (read-only — plans, does not act)")
    L.append("  intent : %s" % (r.get("intent") or "(none stated)"))
    L.append("  course : %s" % r.get("course_root"))
    L.append("  page   : %s" % r.get("target_page"))
    obs = plan.get("course_evidence", {}).get("observation") or {}
    L.append("  observed: %s H2 section(s), %s prose words, %s counted visual(s), %s executable block(s)"
             % (obs.get("level_2_sections"), obs.get("prose_words"),
                obs.get("counted_visuals"), obs.get("executable_blocks")))
    st = plan.get("production_stage") or {}
    L.append("  stage   : observed %s -> requested %s  [%s]"
             % (st.get("observed_current"), st.get("requested_next"), st.get("transition_status")))
    L.append("")
    state = plan.get("plan_state")
    rec = plan.get("recommendation") or {}
    if state == BLOCKED:
        L.append("STATUS: BLOCKED — needs an owner decision")
        L.append("  %s" % " ".join(str(plan.get("why_blocked")).split()))
        L.append("  Nothing was routed and no construction was installed as a fallback.")
        return "\n".join(L)
    if rec.get("has_recommendation"):
        L.append("RECOMMENDED CONSTRUCTION (evidence about the page — NOT a decision)")
        L.append("  %s" % rec.get("recommended_page_construction"))
        L.append("  why: %s" % " ".join(str(rec.get("why")).split()))
        if rec.get("meaningful_alternatives"):
            L.append("  ties: %s   (accepted CONSTRUCTIONS only — emphasis is a separate dimension)"
                 % ", ".join(a.replace("control_profile:authoring_weekly_course_page", "").lstrip("_")
                             or "(base)" for a in rec["meaningful_alternatives"]))
    L.append("")
    if state == PREPARED:
        a = plan.get("awaiting") or {}
        L.append("STATUS: PREPARED — awaiting your selection")
        L.append("  YOU MUST DECIDE: %s" % a.get("what_matthew_must_decide"))
        L.append("  The harness has NOT selected anything. There is no default.")
        L.append("  Until you choose, this plan is not runnable and nothing downstream may consume it.")
    elif state == SELECTED:
        s = plan.get("selection") or {}
        L.append("STATUS: RESOLVED — your selection is recorded")
        L.append("  you selected : %s%s" % (s.get("page_construction"),
                                            ("  + emphasis: %s" % ", ".join(s["emphasis"]))
                                            if s.get("emphasis") else ""))
        L.append("  stage        : %s" % s.get("production_stage"))
        L.append("  selected by  : %s%s" % (s.get("selected_by"),
                                            (" on %s" % s["selected_on"]) if s.get("selected_on") else ""))
        if not s.get("agrees_with_recommendation"):
            L.append("  NOTE: this construction DIFFERS from the recommendation. Your selection governs;")
            L.append("        the recommendation is kept beside it, unchanged.")
        elif s.get("emphasis_added_beyond_recommendation"):
            L.append("  NOTE: you added an emphasis. That is not a disagreement — anatomy fit cannot see")
            L.append("        emphasis, so the recommendation had no view on it.")
        L.append("  resolved to  : %s" % (plan.get("resolved_composition") or {}).get("anatomy_profile"))
        inv = ((plan.get("resolved_composition") or {}).get("invariant_evidence_policy") or {})
        L.append("  locked policy: %s  (inherited, not chosen)" % ", ".join(inv.get("locked_groups") or []))
    stale = plan.get("consumption_status")
    if stale:
        L.append("")
        L.append("CONSUMPTION: %s" % stale)
    po = plan.get("planned_operation") or {}
    L.append("")
    L.append("THE RUN THIS PLANS (not this operation)")
    L.append("  it would be   : purpose=%s lane=%s surface=%s"
             % (po.get("purpose"), po.get("lane"), po.get("target_surface")))
    L.append("  it would need : %r authorization — status: %s"
             % (po.get("authorization_required"), po.get("authorization_status")))
    L.append("  granted here  : NO. This plan RECORDS the requirement and cannot grant it.")
    pl = plan.get("planner_operation") or {}
    L.append("  this planner  : purpose=%s authorization=%s lane=%s (a planner has no owner lane)"
             % (pl.get("purpose"), pl.get("authorization"), pl.get("lane")))
    L.append("  runnable      : %s" % bool(plan.get("runnable")))
    L.append("")
    L.append("  A RECOMMENDATION is not a SELECTION. A SELECTION is not an AUTHORIZATION.")
    L.append("  An AUTHORIZATION is not an EXECUTION.")
    L.append("")
    L.append("THIS PLAN WILL NOT: create or revise the page · render · run page code · open a change")
    L.append("batch · promote, publish or release · read private assessment content.")
    nw = plan.get("no_write_evidence") or {}
    L.append("Course verified byte-identical after inspection: %s (%s files hashed)."
             % (nw.get("course_byte_identical"), nw.get("course_files_hashed")))
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--request", required=True, help="a weekly_authoring_run_request YAML file")
    ap.add_argument("--emit", default=None, help="write the plan record here (never inside the course)")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    with open(a.request, encoding="utf-8") as fh:
        req = yaml.safe_load(fh) or {}
    try:
        plan = prepare(req)
    except RunPlanError as e:
        print("RUN PLAN REFUSED: %s" % e, file=sys.stderr)
        return 2
    if a.emit:
        course = os.path.realpath(plan["request"]["course_root"])
        if os.path.realpath(a.emit).startswith(course + os.sep):
            print("REFUSED: --emit lies inside the course root", file=sys.stderr)
            return 2
        save(plan, a.emit)
    if not a.quiet:
        print(render(plan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
