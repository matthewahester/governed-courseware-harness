#!/usr/bin/env python3
"""curriculum-agent-v3 — SUPERSEDED-PLAN CLASSIFICATION and the reinspection linkage record.

    persisted plan  vs  re-derived plan   ->   ONE typed state
                                               current | superseded | tampered | malformed | unsupported

Every Polish process reconstructs its run plan from durable state AND re-derives it from the bounded
resolver, refusing to run against a plan that has moved (`polish_workbench.reresolve_and_verify`). That
guard is correct and stays exactly as it is. What it could not do was SAY WHY it fired, so a real,
historically valid inspection whose governing control had simply been revised was indistinguishable from
corrupt or hand-edited state — and a user with a completed review had no route back to it.

This module supplies the missing distinction and nothing else. It is a CLASSIFIER and a RECORD BUILDER:

  * it never resolves anything at a superseded version, and never marks a superseded control current,
    executable, or selectable — a historical pin is read as EVIDENCE, exactly like any other durable state
    (OPERATING_RULES.md §4);
  * it never writes into a historical run directory, and it records a re-verifiable digest over that
    directory's durable evidence so a later reader can be shown whether it stayed unchanged;
  * it grants nothing. A link record carries an explicit all-false `grants` block, and the authorization a
    reinspection rests on is re-read from the operation spec through the ordinary current path — the
    historical operation's recorded authorization is copied in as HISTORY and is never inherited;
  * it decides no human question. A prior human answer carries forward as BINDING only when its COMPLETE
    authority basis is still exactly valid; otherwise it is preserved as historical context and the
    question is reopened through the ordinary route.

It contains no course identifier, no proof id, no fixture path, and no adapter import: the entry-type
adapters live in `polish_reinspect.py`, which imports this module rather than the other way round, so the
reporting layers can consume the contrast without an import cycle.
"""
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_closure as pc  # noqa: E402  (canonical digest + repo-relative path guard)
import polish_engine as pe  # noqa: E402
import polish_profile_eval as pev  # noqa: E402
import polish_resolver as pr  # noqa: E402
import polish_workbench as wb  # noqa: E402
import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROTOCOL_VERSION = "0.1.0"
LINK_SCHEMA = "polish_reinspection_link"
INDEX_SCHEMA = "polish_reinspection_index"

LINK_FILE = "reinspection_link.yml"
INDEX_FILE = "reinspection_index.yml"

# ---- the FIVE typed plan states ---------------------------------------------------------------------
# They are a classification of durable state, NOT a readiness ladder and NOT a gate_status. Only the
# second is a state a human may act on; the last three are refusals, each for its own stated reason.
PLAN_CURRENT = "current"            # the persisted plan re-derives exactly — ordinary resumption applies
PLAN_SUPERSEDED = "superseded"      # historically valid; the governing controls have since moved
PLAN_TAMPERED = "tampered"          # the persisted record fails its OWN integrity, or diverges unexplained
PLAN_MALFORMED = "malformed"        # missing, empty, corrupt, or not the shape of a plan at all
PLAN_UNSUPPORTED = "unsupported"    # a real divergence this seam may not honestly call the same operation
PLAN_STATES = (PLAN_CURRENT, PLAN_SUPERSEDED, PLAN_TAMPERED, PLAN_MALFORMED, PLAN_UNSUPPORTED)

# The fields that make a resolved plan THIS operation rather than another one. A movement in any of them
# is not a control revision: it is a different operation, and calling the old one "the same inspection
# under current controls" would be false. Reinspection refuses rather than guessing.
PLAN_IDENTITY_FIELDS = ("lane", "authorization", "target_surface", "owner")

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")

# Durable evidence a historical operation must keep byte-identical for its linkage to stay valid. The
# session log is deliberately EXCLUDED (it is append-only by design and grows on every later read-only
# process), and so are the regenerable views (`run_report.md`, `workspace.yml`) — re-rendering a report
# from unchanged evidence is not a change to the evidence. The reinspection ALSO proves, separately, that
# it wrote nothing at all into the historical directory while it ran; the two claims are different and
# both are recorded.
EVIDENCE_FILES = ("findings_ledger.yml", "baseline.yml", "selected_control_set.yml",
                  "resolved_run_plan.yml", "human_decision_trace.yml", "check_result_trace.yml",
                  "evaluation_summary.yml", "finding_closures.yml", "sweep_state.yml",
                  "change_batch.yml", "recheck_receipts.yml")
EVIDENCE_DIRS = ("observations", "summaries")


class SupersessionError(Exception):
    """Any fail-closed supersession / reinspection-linkage violation."""


def _today():
    return datetime.date.today().isoformat()


def _pins_of(scs, plan):
    """The version pins a run recorded, in one comparable shape. Reading only; nothing is resolved here."""
    controls = {}
    for c in (scs.get("selected_controls") or []):
        ref = str(c.get("ref") or "")
        if ref:
            controls[ref] = {"resolved_version": str(c.get("resolved_version") or ""),
                             "canonical_path": str(c.get("canonical_path") or ""),
                             "role": c.get("role"), "applicability": c.get("applicability")}
    templates = {str(t.get("ref") or ""): str(t.get("resolved_version") or "")
                 for t in (plan.get("template_profiles") or [])}
    cp = scs.get("control_profile") or {}
    rb = plan.get("runbook") or {}
    return {
        "controls": controls,
        "template_profiles": templates,
        "control_profile": {"ref": str(cp.get("ref") or ""),
                            "resolved_version": str(cp.get("resolved_version") or "")},
        "runbook": {"ref": str(rb.get("ref") or ""), "resolved_version": str(rb.get("resolved_version") or "")},
        "operation": {f: plan.get(f) for f in PLAN_IDENTITY_FIELDS},
    }


def exercised_controls(scs):
    """{control_ref: version} for the controls a run actually EXERCISED.

    Not the controls it merely pinned. The invariant floor is pinned on every run, so the exercised set is
    the one that grounds a profile-only expectation (`polish_profile_eval._grounded`) — which is why it,
    and not the full pinned set, is what a recorded human answer's authority basis depends on.
    """
    return {str(c.get("ref")): str(c.get("resolved_version") or "")
            for c in (scs.get("selected_controls") or [])
            if c.get("applicability") == "exercised" and c.get("ref")}


# ============================ integrity of the PERSISTED record =================================
def persisted_integrity_problems(scs, plan, catalog=None, request_id=None):
    """Does the persisted plan verify its OWN shape and internal coherence? [] means it does.

    This is the tamper test, and it is deliberately independent of what the CURRENT controls say: a record
    written years ago must still be able to demonstrate that it is the record the resolver wrote, not one
    somebody edited afterwards. Every clause below is a way an edited record would betray itself.
    """
    probs = []
    if not isinstance(scs, dict) or not isinstance(plan, dict):
        return ["the persisted plan is not a pair of records"]

    entries = scs.get("selected_controls")
    if not isinstance(entries, list) or not entries:
        probs.append("selected_control_set carries no selected_controls")
        entries = []
    seen = set()
    for i, c in enumerate(entries):
        where = "selected_controls[%d]" % i
        if not isinstance(c, dict):
            probs.append("%s is not a record" % where)
            continue
        ref = str(c.get("ref") or "")
        if not ref:
            probs.append("%s carries no ref" % where)
            continue
        if ref in seen:
            probs.append("%s repeats control %s — a resolved set pins each control once" % (where, ref))
        seen.add(ref)
        ver = str(c.get("resolved_version") or "")
        if not SEMVER_RE.match(ver):
            probs.append("%s pins %s at %r, which is not a resolved version" % (where, ref, ver))
        if not str(c.get("canonical_path") or ""):
            probs.append("%s pins %s with no canonical_path" % (where, ref))
        if c.get("role") not in ("invariant_floor", "operation"):
            probs.append("%s pins %s with role %r, which the resolver never writes"
                         % (where, ref, c.get("role")))

    floor = scs.get("invariant_floor")
    if not isinstance(floor, list) or not floor:
        probs.append("selected_control_set records no invariant_floor")
    else:
        missing = sorted(set(map(str, floor)) - seen)
        if missing:
            probs.append("the recorded invariant floor names control(s) the set does not pin: %s" % missing)
    cp = scs.get("control_profile") or {}
    if not cp.get("ref") or not SEMVER_RE.match(str(cp.get("resolved_version") or "")):
        probs.append("selected_control_set records no pinned control profile")
    if not (scs.get("expanded_from") or []):
        probs.append("selected_control_set records no profile expansion chain")
    if scs.get("resolved_by") != "check:run_resolution":
        probs.append("selected_control_set claims resolved_by %r, which is not the bounded resolver"
                     % scs.get("resolved_by"))
    if request_id is not None and str(scs.get("for_operation") or "") != str(request_id):
        probs.append("selected_control_set was resolved for %r, not for this operation's selection request %r"
                     % (scs.get("for_operation"), request_id))

    rb = plan.get("runbook") or {}
    if not rb.get("ref") or not SEMVER_RE.match(str(rb.get("resolved_version") or "")):
        probs.append("resolved_run_plan pins no runbook at a version")
    for f in PLAN_IDENTITY_FIELDS:
        if not plan.get(f):
            probs.append("resolved_run_plan records no %s" % f)
    if plan.get("lane") != plan.get("owner"):
        probs.append("resolved_run_plan records lane %r and owner %r — the resolver never writes a "
                     "mismatched pair" % (plan.get("lane"), plan.get("owner")))
    if not pr.lane_may_target(plan.get("lane"), plan.get("target_surface")):
        probs.append("resolved_run_plan binds lane %r to target_surface %r, which the resolver forbids"
                     % (plan.get("lane"), plan.get("target_surface")))
    try:
        pr.verify_trace_obligations(plan, entries, plan.get("template_profiles") or [])
    except pr.ResolverError as e:
        probs.append("the persisted plan's trace obligations no longer cover its own selections (%s)" % e)

    # A canonical path is a LOCATION, not a version: revising a control does not move its record. So a
    # persisted pin whose path disagrees with the still-registered record's path was re-aimed by hand.
    if catalog:
        for ref, pin in _pins_of(scs, plan)["controls"].items():
            rec = catalog.get(ref)
            if rec and pin["canonical_path"] and rec.get("canonical_path") != pin["canonical_path"]:
                probs.append("the persisted pin for %s points at %s, but that record is canonically at %s "
                             "— a version revision never moves a record" % (ref, pin["canonical_path"],
                                                                            rec.get("canonical_path")))
    return probs


# ============================ the delta ==========================================================
def plan_delta(historical_scs, historical_plan, current_scs, current_plan, catalog=None):
    """Describe, structurally, how a persisted plan differs from the currently-resolved one.

    The point of the structure is that "a governing control was revised" and "somebody changed which
    operation this is" are different facts, and only the first is something a reinspection may act on.
    """
    hp = _pins_of(historical_scs, historical_plan)
    cp = _pins_of(current_scs, current_plan)
    moved, added, removed, identity, unknown = [], [], [], [], []
    identity_supersessions = []

    for ref, pin in sorted(hp["controls"].items()):
        if catalog is not None and ref not in catalog:
            unknown.append(ref)
        cur = cp["controls"].get(ref)
        if cur is None:
            removed.append({"kind": "control", "ref": ref, "from": pin["resolved_version"]})
        elif cur["resolved_version"] != pin["resolved_version"]:
            moved.append({"kind": "control", "ref": ref, "from": pin["resolved_version"],
                          "to": cur["resolved_version"],
                          "exercised_historically": pin.get("applicability") == "exercised",
                          "exercised_currently": cur.get("applicability") == "exercised"})
    for ref, cur in sorted(cp["controls"].items()):
        if ref not in hp["controls"]:
            added.append({"kind": "control", "ref": ref, "to": cur["resolved_version"]})

    for ref, ver in sorted(hp["template_profiles"].items()):
        if catalog is not None and ref not in catalog:
            unknown.append(ref)
        cur = cp["template_profiles"].get(ref)
        if cur is None:
            removed.append({"kind": "template_profile", "ref": ref, "from": ver})
        elif cur != ver:
            moved.append({"kind": "template_profile", "ref": ref, "from": ver, "to": cur})
    for ref, ver in sorted(cp["template_profiles"].items()):
        if ref not in hp["template_profiles"]:
            added.append({"kind": "template_profile", "ref": ref, "to": ver})

    # A RENAME IS NOT A REMOVAL PLUS AN ADDITION, and it is not a different operation either.
    #
    # When a record is renamed, the historical plan pins the retired id and the current plan pins the
    # successor, so the loops above naturally produce a removed/added PAIR. Reported that way it reads as
    # "one profile stopped governing and an unrelated one started", which is not what happened and which
    # made R20 report the revision as non-isolated. Reporting it as an `identity_change` would be worse:
    # that bucket means the OPERATION identity moved (a different control_profile or runbook) and classifies
    # the plan UNSUPPORTED — "this is no longer the same operation" — which a rename plainly is not.
    #
    # So a pair the catalog can prove is a supersession is collapsed into its own bucket. It keeps
    # SUPERSEDED semantics (the operation is carried forward), it stays visible as its own fact rather than
    # dissolving into churn, and the proof comes from the successor's declared `superseded_ids` rather than
    # from name similarity.
    if catalog is not None:
        for rem in list(removed):
            entry = catalog.get(rem["ref"])
            successor = (entry or {}).get("superseded_by")
            if not successor:
                continue
            match = next((a for a in added if a["kind"] == rem["kind"] and a["ref"] == successor), None)
            if match is None:
                continue
            removed.remove(rem)
            added.remove(match)
            identity_supersessions.append({
                "kind": rem["kind"], "from": rem["ref"], "to": successor,
                "from_version": rem.get("from"), "to_version": match.get("to"),
                "superseded_on": (entry or {}).get("superseded_on"),
                "superseded_by_decision": (entry or {}).get("superseded_by_decision"),
                "decision_record": (entry or {}).get("decision_record"),
            })

    for label, key in (("control_profile", "control_profile"), ("runbook", "runbook")):
        h, c = hp[key], cp[key]
        if h["ref"] != c["ref"]:
            identity.append("%s changed from %s to %s" % (label, h["ref"] or "(none)", c["ref"] or "(none)"))
        elif h["resolved_version"] != c["resolved_version"]:
            moved.append({"kind": label, "ref": h["ref"], "from": h["resolved_version"],
                          "to": c["resolved_version"]})
        if catalog is not None and h["ref"] and h["ref"] not in catalog:
            unknown.append(h["ref"])

    for f in PLAN_IDENTITY_FIELDS:
        if hp["operation"].get(f) != cp["operation"].get(f):
            identity.append("the operation's %s changed from %r to %r"
                            % (f, hp["operation"].get(f), cp["operation"].get(f)))

    return {"version_movements": moved, "added_refs": added, "removed_refs": removed,
            "identity_changes": identity, "identity_supersessions": identity_supersessions,
            "unknown_refs": sorted(set(unknown)), "historical_pins": hp, "current_pins": cp}


def describe_delta(delta):
    """One human sentence per difference, in the order a reader would ask about them."""
    out = []
    for m in delta.get("version_movements") or []:
        out.append("%s %s was revised %s -> %s" % (m["kind"].replace("_", " "), m["ref"], m["from"], m["to"]))
    for a in delta.get("added_refs") or []:
        out.append("%s %s is now governing and was not pinned then" % (a["kind"].replace("_", " "), a["ref"]))
    for r in delta.get("removed_refs") or []:
        out.append("%s %s no longer governs; it was pinned at %s" % (r["kind"].replace("_", " "), r["ref"],
                                                                     r.get("from")))
    for sup in delta.get("identity_supersessions") or []:
        out.append("%s %s was renamed to %s on %s by decision %r; the earlier pin stays readable through the "
                   "successor's declared supersession alias"
                   % (sup["kind"].replace("_", " "), sup["from"], sup["to"],
                      sup.get("superseded_on") or "an earlier date",
                      sup.get("superseded_by_decision") or "a recorded decision"))
    out.extend(delta.get("identity_changes") or [])
    for u in delta.get("unknown_refs") or []:
        out.append("%s was pinned then and is not a canonical record now" % u)
    return out


# ============================ classification =====================================================
def classify_plan(run, root, selection_relpath, catalog=None, registry=None):
    """Classify one durable run's persisted plan into exactly one of the five typed states.

    It re-derives the CURRENT plan through the ordinary bounded resolver and compares. It never resolves
    anything at a historical version: the historical pins are read as evidence, and a superseded control is
    never made current, executable, or selectable by anything here.
    """
    scs_path, plan_path = wb.sp(run, wb.SELECTED_CONTROL_SET), wb.sp(run, wb.RESOLVED_RUN_PLAN)
    result = {"state": None, "run": run, "reasons": [], "delta": None,
              "protocol_version": PROTOCOL_VERSION}

    try:
        persisted_scs = wb.load_yaml(scs_path)
        persisted_plan = wb.load_yaml(plan_path)
    except wb.WorkbenchError as e:
        result["state"] = PLAN_MALFORMED
        result["reasons"] = [str(e)]
        return result
    if not isinstance(persisted_scs, dict) or not isinstance(persisted_plan, dict):
        result["state"] = PLAN_MALFORMED
        result["reasons"] = ["the persisted selected_control_set / resolved_run_plan is not a record"]
        return result

    sel_full = os.path.join(root, str(selection_relpath).replace("\\", "/"))
    if pc.path_escapes(str(selection_relpath)) or not os.path.exists(sel_full):
        result["state"] = PLAN_UNSUPPORTED
        result["reasons"] = ["the operation's selection request is missing or not repo-relative (%s) — the "
                             "current plan cannot be derived, so nothing may be concluded about the "
                             "historical one" % selection_relpath]
        return result

    cat = catalog if catalog is not None else pr.load_canonical(root)
    reg = registry if registry is not None else pr.load_registry(root)
    request = wb.load_yaml(sel_full)

    # ORDER MATTERS. Unreadable historical controls are established FIRST, from the persisted pins alone,
    # because a pin naming a record that no longer exists also breaks the CURRENT resolution — and the
    # resolver's "unknown id" would then explain the failure as a problem with today's plan rather than as
    # the real one: what changed cannot be shown, so the earlier operation cannot be honestly described.
    _hp = _pins_of(persisted_scs, persisted_plan)
    unknown = sorted(({r for r in _hp["controls"] if r not in cat}
                      | {r for r in _hp["template_profiles"] if r not in cat}
                      | {r for r in (_hp["control_profile"]["ref"], _hp["runbook"]["ref"])
                         if r and r not in cat}))
    if unknown:
        result["state"] = PLAN_UNSUPPORTED
        result["reasons"] = ["the historical controls are not readable: %s no longer resolve(s) to a "
                             "canonical record, so what changed cannot be shown and the earlier "
                             "operation cannot be honestly described" % ", ".join(unknown)]
        result["delta"] = {"unknown_refs": unknown, "version_movements": [], "added_refs": [],
                           "removed_refs": [], "identity_changes": [], "identity_supersessions": [],
                           "historical_pins": _hp,
                           "current_pins": {}}
        return result

    integrity = persisted_integrity_problems(persisted_scs, persisted_plan, cat,
                                             request_id=request.get("id"))
    if integrity:
        result["state"] = PLAN_TAMPERED
        result["reasons"] = integrity
        return result

    try:
        resolved = pr.resolve(request, cat, reg, root)
    except pr.ResolverError as e:
        result["state"] = PLAN_UNSUPPORTED
        result["reasons"] = ["the operation no longer resolves under the current controls (%s) — a "
                             "reinspection must run under a plan the resolver actually grants" % e]
        return result
    current_scs, current_plan = resolved["selected_control_set"], resolved["resolved_run_plan"]

    import yaml as _yaml
    same = (_yaml.safe_dump(persisted_scs, sort_keys=True) == _yaml.safe_dump(current_scs, sort_keys=True)
            and _yaml.safe_dump(persisted_plan, sort_keys=True) == _yaml.safe_dump(current_plan, sort_keys=True))

    delta = plan_delta(persisted_scs, persisted_plan, current_scs, current_plan, cat)
    result["delta"] = delta
    result["current_scs"] = current_scs
    result["current_plan"] = current_plan
    result["persisted_scs"] = persisted_scs
    result["persisted_plan"] = persisted_plan

    if same:
        result["state"] = PLAN_CURRENT
        result["reasons"] = ["the persisted plan re-derives exactly; ordinary resumption applies"]
        return result

    if delta["unknown_refs"]:
        result["state"] = PLAN_UNSUPPORTED
        result["reasons"] = ["the historical controls are not readable: %s no longer resolve(s) to a "
                             "canonical record, so what changed cannot be shown and the earlier "
                             "operation cannot be honestly described" % ", ".join(delta["unknown_refs"])]
        return result
    if delta["identity_changes"]:
        result["state"] = PLAN_UNSUPPORTED
        result["reasons"] = ["this is no longer the same operation: %s" % "; ".join(delta["identity_changes"])]
        return result
    if delta["version_movements"] or delta["added_refs"] or delta["removed_refs"]             or delta.get("identity_supersessions"):
        result["state"] = PLAN_SUPERSEDED
        result["reasons"] = describe_delta(delta)
        return result

    # Byte-different, and the structured comparison accounts for none of it. An unexplained divergence is
    # refused rather than assumed benign — that is the whole reason the guard exists.
    result["state"] = PLAN_TAMPERED
    result["reasons"] = ["the persisted plan differs from the current resolution in a way no control "
                         "revision explains; refusing to treat an unexplained divergence as historical"]
    return result


def is_superseded(classification):
    return (classification or {}).get("state") == PLAN_SUPERSEDED


def explain(classification, workspace=None):
    """The plain-language account an ordinary interaction shows. No ids the user must type back."""
    st = (classification or {}).get("state")
    lines = []
    if st == PLAN_CURRENT:
        return ["This operation's plan is current."]
    if st == PLAN_SUPERSEDED:
        auth = ((workspace or {}).get("authorization") or {})
        when = auth.get("date")
        lines.append("This inspection is HISTORICAL. It is preserved exactly as it ran%s."
                     % (" on %s" % when if when else ""))
        lines.append("")
        lines.append("It was pinned to controls that have since been revised:")
        for r in (classification.get("reasons") or []):
            lines.append("  - %s" % r)
        lines.append("")
        lines.append("Its findings, answers, and closure are unchanged and will stay unchanged. The "
                     "earlier operation cannot be resumed, because resuming it would run today's work "
                     "under yesterday's controls.")
        return lines
    if st == PLAN_TAMPERED:
        lines.append("This workspace's durable plan does NOT verify its own integrity. It is not a "
                     "historical inspection; it is state that has been altered or has decayed.")
    elif st == PLAN_MALFORMED:
        lines.append("This workspace's durable plan is missing, empty, or corrupt on disk.")
    elif st == PLAN_UNSUPPORTED:
        lines.append("This workspace cannot be classified as a historical inspection.")
    else:
        lines.append("This workspace's plan state could not be determined.")
    for r in (classification.get("reasons") or []):
        lines.append("  - %s" % r)
    lines.append("")
    lines.append("No reinspection is offered: a reinspection carries a historical operation forward, and "
                 "that is only honest when the earlier operation is intact.")
    return lines


# ============================ historical evidence digest =========================================
def evidence_digest(run):
    """A re-verifiable digest over a run's durable EVIDENCE (see EVIDENCE_FILES / EVIDENCE_DIRS).

    Deliberately not the whole directory: the append-only session log grows on every later read-only
    process, and the run report is a regenerable view. Digesting those would make an ordinary re-read look
    like a mutation, and a linkage that cried wolf would teach a reader to ignore it.
    """
    rows = {}
    for name in EVIDENCE_FILES:
        p = wb.sp(run, name)
        if os.path.exists(p):
            rows[name] = pe.sha256_bytes(pe.read_bytes(p))
    for d in EVIDENCE_DIRS:
        full = wb.sp(run, d)
        if not os.path.isdir(full):
            continue
        for dirpath, dirnames, filenames in os.walk(full):
            dirnames.sort()
            for fn in sorted(filenames):
                p = os.path.join(dirpath, fn)
                rel = os.path.relpath(p, run).replace(os.sep, "/")
                rows[rel] = pe.sha256_bytes(pe.read_bytes(p))
    return {"files": len(rows), "digest": pc._digest(rows), "index": sorted(rows)}


def directory_digest(run):
    """Every byte under a run directory. Used ONLY for the reinspection-time before/after assertion —
    'we intended not to write' and 'we did not write' are different claims and only the second is
    evidence."""
    rows = {}
    for dirpath, dirnames, filenames in os.walk(run):
        dirnames.sort()
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, run).replace(os.sep, "/")
            try:
                rows[rel] = pe.sha256_bytes(pe.read_bytes(p))
            except OSError:
                rows[rel] = "UNREADABLE"
    return rows


# ============================ outcome snapshots (one durable state, read-only) ===================
def outcome_snapshot(run):
    """What a run CONCLUDED, read from its own durable records and nothing else.

    Two shapes, because the two implemented read-only scopes keep their outcome in different records: a
    Course Review keeps it in the findings ledger, a Curriculum Sweep in its sweep state. Both are read
    without re-running anything, so a historical snapshot is the historical answer and never a fresh one.
    """
    ledger_p, sweep_p = wb.sp(run, wb.LEDGER), wb.sp(run, "sweep_state.yml")
    if os.path.exists(sweep_p):
        s = wb.load_yaml(sweep_p) or {}
        by_kind = {}
        for f in (s.get("findings") or []):
            by_kind[f.get("finding_kind")] = by_kind.get(f.get("finding_kind"), 0) + 1
        return {"kind": "sweep_state", "date": s.get("date"),
                "active_courses": len(s.get("active_courses") or []),
                "courses_reviewed": len(s.get("courses_reviewed") or []),
                "courses_unavailable": list(s.get("courses_unavailable") or []),
                "findings_total": len(s.get("findings") or []),
                "findings_by_kind": dict(sorted(by_kind.items())),
                "finding_ids": sorted(f.get("finding_id") for f in (s.get("findings") or [])),
                "profile_coverage": (s.get("profile_coverage") or {}).get("coverage_fraction"),
                "control": s.get("control"), "analyzer": s.get("analyzer")}
    if os.path.exists(ledger_p):
        led = wb.load_yaml(ledger_p) or {}
        findings = led.get("findings") or []
        by_disp = {}
        for f in findings:
            by_disp[f.get("disposition")] = by_disp.get(f.get("disposition"), 0) + 1
        summary_p = wb.sp(run, "evaluation_summary.yml")
        counts = (wb.load_yaml(summary_p) or {}).get("outcome_counts") if os.path.exists(summary_p) else None
        return {"kind": "inspection_ledger",
                "findings_total": len(findings),
                "findings_by_disposition": dict(sorted(by_disp.items())),
                "finding_ids": sorted(f.get("finding_id") for f in findings),
                "answered_findings": sorted(f.get("finding_id") for f in findings if f.get("human_answers")),
                "outcome_counts": counts or {}}
    return {"kind": "none", "note": "this run recorded no inspection outcome"}


def outcome_delta(historical, current):
    """How the CURRENT reading differs from the HISTORICAL one. Neither replaces the other."""
    h_ids = set(historical.get("finding_ids") or [])
    c_ids = set(current.get("finding_ids") or [])
    return {
        "still_reported": sorted(h_ids & c_ids),
        "no_longer_reported": sorted(h_ids - c_ids),
        "newly_reported": sorted(c_ids - h_ids),
        "historical_total": historical.get("findings_total"),
        "current_total": current.get("findings_total"),
        "note": ("the historical outcome is what the earlier operation concluded under its own controls; "
                 "the current outcome is what today's controls and today's artifacts produce. Neither "
                 "overwrites the other."),
    }


# ============================ decision carry =====================================================
CARRY_BINDING = "binding"
CARRY_HISTORICAL_CONTEXT = "historical_context"


def decision_carry(historical_ledger, historical_scs, current_scs,
                   historical_profile_pin, current_profile_pin, historical_course_identity,
                   current_course_identity, current_profile=None, current_finding_ids=None):
    """Decide, per recorded human answer, whether it may still BIND or is only historical context.

    An answer carries forward as binding ONLY when its COMPLETE authority basis is still exactly valid.
    The basis is not "the answer looks fine" — it is every fact the answer was verified against when it
    grounded anything, restated here so a change in any one of them is visible:

      1. the course identity it named;
      2. the profile it named, its VERSION, and the profile record's own artifact digest (a record edited
         underneath an unchanged version pin is a changed basis);
      3. the profile-declared scope it named, and the option that scope actually offered — re-verified
         against the CURRENT profile, never believed;
      4. that it was human-supplied, scoped to its finding, non-broadening, and claimed no authority;
      5. every control the run EXERCISED, at the same ref and the same version — posture grounding is
         computed from the exercised set, so a revised governing control changes what "grounded" meant;
      6. that the finding the answer is scoped to is still reported at all.

    Anything short of all six and the answer becomes historical context with its reasons stated, and the
    question is reopened through the ordinary route. Nothing is deleted, and nothing is silently reused.
    """
    h_ex, c_ex = exercised_controls(historical_scs), exercised_controls(current_scs)
    control_failures = []
    for ref in sorted(set(h_ex) | set(c_ex)):
        if ref not in c_ex:
            control_failures.append("the run no longer exercises %s (it was exercised at %s when the "
                                    "answer was given)" % (ref, h_ex[ref]))
        elif ref not in h_ex:
            control_failures.append("the run now exercises %s at %s, which it did not exercise when the "
                                    "answer was given" % (ref, c_ex[ref]))
        elif h_ex[ref] != c_ex[ref]:
            control_failures.append("the exercised control %s was revised %s -> %s since the answer was "
                                    "given" % (ref, h_ex[ref], c_ex[ref]))

    profile_failures = []
    hp, cp = historical_profile_pin or {}, current_profile_pin or {}
    if str(hp.get("ref") or "") != str(cp.get("ref") or ""):
        profile_failures.append("the course-family profile changed from %s to %s"
                                % (hp.get("ref"), cp.get("ref")))
    elif str(hp.get("version") or "") != str(cp.get("version") or ""):
        profile_failures.append("the course-family profile was revised %s -> %s"
                                % (hp.get("version"), cp.get("version")))
    elif hp.get("artifact_digest") and cp.get("artifact_digest") \
            and hp["artifact_digest"] != cp["artifact_digest"]:
        profile_failures.append("the pinned profile record itself changed at the same version %s"
                                % cp.get("version"))
    if str(historical_course_identity or "") != str(current_course_identity or ""):
        profile_failures.append("the course identity changed from %r to %r"
                                % (historical_course_identity, current_course_identity))

    rows = []
    for f in (historical_ledger.get("findings") or []):
        answers = f.get("human_answers") or []
        if not answers:
            continue
        fid = f.get("finding_id")
        for ans in answers:
            failures = list(profile_failures) + list(control_failures)
            scope = str(ans.get("scope") or "")
            if not ans.get("human_supplied"):
                failures.append("the recorded answer is not marked human-supplied")
            if str(fid) not in scope:
                failures.append("the recorded answer's scope does not name its finding")
            low = scope.lower()
            if any(p in low for p in wb.OVERBROAD_PHRASES):
                failures.append("the recorded answer's scope is over-broad")
            if any(p in low for p in wb.AUTHORITY_CLAIM_PHRASES):
                failures.append("the recorded answer's scope claims operating/proof/write authority")
            # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher
            if any(t in str(ans.get("answered_by") or "").lower() for t in wb.MODEL_TOKENS) \
                    and _name_screen.matches(ans.get("answered_by"), wb.MODEL_TOKENS):
                failures.append("the recorded answer reads as model-authored, not human")
            pd = (ans.get("notation") or {}).get("profile_decision")
            if isinstance(pd, dict) and current_profile is not None:
                candidate = dict(pd)
                candidate["decision_maker"] = ans.get("answered_by")
                candidate["date"] = ans.get("date") or candidate.get("date")
                probs = pev.profile_decision_problems(candidate, current_profile, current_course_identity)
                failures += ["the embedded profile decision does not bind under the current profile: %s" % p
                             for p in probs]
            if current_finding_ids is not None and fid not in set(current_finding_ids):
                failures.append("the finding this answer is scoped to is not reported by the current "
                                "inspection, so there is nothing for it to govern")
            rows.append({
                "finding_ref": fid,
                "answer_id": ans.get("answer_id"),
                "carried_as": CARRY_HISTORICAL_CONTEXT if failures else CARRY_BINDING,
                "reopened": bool(failures),
                "basis_failures": failures,
                "historical_answer": {"answered_by": ans.get("answered_by"), "date": ans.get("date"),
                                      "scope": scope, "answer": ans.get("answer"),
                                      "question_ref": ans.get("question_ref")},
                "note": ("carried forward as a binding decision: its complete authority basis is "
                         "unchanged" if not failures else
                         "preserved as historical context only; the question is reopened because the "
                         "authority basis it was given under has moved"),
            })
    return rows


def carryable_answer(row, historical_ledger):
    """The exact answer record to replay through the ORDINARY human-answer route, or None.

    A carried answer is re-recorded by `wb.record_human_answer`, which re-verifies the human, the scope,
    the open question, and the absence of a silent overwrite. Rebuilding it here rather than copying the
    stored dict wholesale keeps the engine-owned fields (`human_supplied`, the recorded date) out of the
    caller's hands.
    """
    if row.get("carried_as") != CARRY_BINDING:
        return None
    for f in (historical_ledger.get("findings") or []):
        if f.get("finding_id") != row.get("finding_ref"):
            continue
        for ans in (f.get("human_answers") or []):
            if ans.get("answer_id") == row.get("answer_id"):
                return {"answer_id": ans.get("answer_id"), "finding_ref": ans.get("finding_ref"),
                        "question_ref": ans.get("question_ref"), "answered_by": ans.get("answered_by"),
                        "date": ans.get("date"), "scope": ans.get("scope"), "answer": ans.get("answer"),
                        "notation": ans.get("notation") or {}}
    return None


# ============================ the linkage record =================================================
FORBIDDEN_LINK_FIELDS = ("write_authorization_ref", "writable_scope", "write_authorized",
                         "private_content_grants", "proof_id", "authorization_inherited",
                         "control_overrides", "repin", "reactivate")

GRANTS_KEYS = ("write_authorization", "private_content", "release_authority",
               "operating_authorization", "inherited_authorization")


def build_link(historical, current, classification, artifact_basis, carry_rows,
               generation, prev_link_digest=None, date=None):
    """Assemble the durable record that binds a new inspection to the historical one it carries forward.

    It is a BINDING, not a permission: `grants` is an explicit all-false block, the historical
    authorization is recorded under `historical.authorization_recorded` as history, and the current
    operation's authorization is the one its own spec supplies through the ordinary path.
    """
    if generation < 2:
        raise SupersessionError("a reinspection link starts at generation 2 (got %r)" % generation)
    body = {
        "schema_type": LINK_SCHEMA,
        "protocol_version": PROTOCOL_VERSION,
        "generation": int(generation),
        "date": date or _today(),
        "historical": dict(historical),
        "current": dict(current),
        "supersession": {
            "state": classification.get("state"),
            "reasons": list(classification.get("reasons") or []),
            "version_movements": list((classification.get("delta") or {}).get("version_movements") or []),
            "added_refs": list((classification.get("delta") or {}).get("added_refs") or []),
            "removed_refs": list((classification.get("delta") or {}).get("removed_refs") or []),
            "classified_by": "polish_supersession@%s" % PROTOCOL_VERSION,
        },
        "artifact_basis": dict(artifact_basis),
        "decision_carry": list(carry_rows or []),
        "grants": {k: False for k in GRANTS_KEYS},
        "prev_link_digest": prev_link_digest,
        "limitations": ("A binding between two operations. It confers no authorization, revives no "
                        "superseded control, repins nothing, and certifies nothing. The historical "
                        "operation's durable evidence and recorded outcome are preserved "
                        "unchanged; this record says what carried forward and "
                        "what did not."),
    }
    body["link_id"] = "RIL-%s" % pc._digest({"h": historical.get("run"), "c": current.get("run"),
                                             "g": generation})[:12]
    body["link_digest"] = pc._digest({k: v for k, v in body.items() if k != "link_digest"})
    return body


def link_problems(link, root=ROOT):
    """Re-verify a linkage record against reality. [] means it binds.

    Nothing here is believed on sight: the digest must recompute, both runs must exist and be what the
    record says they are, and the historical operation's durable evidence must still hash to what it
    hashed when the link was written. A link that cannot show the historical operation unchanged is an
    INVALID LINK, because its whole claim is that the earlier operation was carried forward intact.
    """
    probs = []
    if not isinstance(link, dict):
        return ["reinspection link is not a record"]
    if link.get("schema_type") != LINK_SCHEMA:
        probs.append("schema_type %r is not %r" % (link.get("schema_type"), LINK_SCHEMA))
    for f in FORBIDDEN_LINK_FIELDS:
        if f in link:
            probs.append("carries %r — a reinspection link binds two operations and confers nothing" % f)
    grants = link.get("grants")
    if not isinstance(grants, dict) or sorted(grants) != sorted(GRANTS_KEYS) \
            or any(grants.get(k) is not False for k in GRANTS_KEYS):
        probs.append("the grants block must be present and every key false (found %r)" % (grants,))
    if (link.get("supersession") or {}).get("state") != PLAN_SUPERSEDED:
        probs.append("the link records supersession state %r — only a SUPERSEDED plan may be carried "
                     "forward" % (link.get("supersession") or {}).get("state"))
    try:
        gen = int(link.get("generation"))
    except (TypeError, ValueError):
        gen = 0
    if gen < 2:
        probs.append("generation %r is not a reinspection generation (the original is generation 1)"
                     % link.get("generation"))
    if gen == 2 and link.get("prev_link_digest") is not None:
        probs.append("a first reinspection may not claim a predecessor link")
    if gen > 2 and not link.get("prev_link_digest"):
        probs.append("generation %d names no predecessor link, so the chain back to the original "
                     "operation cannot be walked" % gen)

    stored = link.get("link_digest")
    recomputed = pc._digest({k: v for k, v in link.items() if k != "link_digest"})
    if not stored:
        probs.append("carries no link_digest")
    elif stored != recomputed:
        probs.append("link_digest does not recompute — the record was edited after it was written")

    hist, cur = link.get("historical") or {}, link.get("current") or {}
    for label, side in (("historical", hist), ("current", cur)):
        for f in ("run", "operation_id", "workspace_id", "entry_type"):
            if not side.get(f):
                probs.append("%s side records no %s" % (label, f))
    if hist.get("run") and cur.get("run") and \
            os.path.normpath(str(hist["run"])) == os.path.normpath(str(cur["run"])):
        probs.append("both sides name the same run — a reinspection is a NEW operation identity")
    if hist.get("operation_id") and hist.get("operation_id") == cur.get("operation_id"):
        probs.append("both sides name the same operation identity")
    if hist.get("entry_type") and cur.get("entry_type") and hist["entry_type"] != cur["entry_type"]:
        probs.append("the two sides are different entry types (%s vs %s) — a reinspection carries an "
                     "operation forward, it does not convert it" % (hist["entry_type"], cur["entry_type"]))

    for label, side in (("historical", hist), ("current", cur)):
        run = side.get("run")
        if not run:
            continue
        full = run if os.path.isabs(str(run)) else os.path.join(root, str(run).replace("\\", "/"))
        if not os.path.isdir(full):
            probs.append("the %s run directory named by this link does not exist: %s" % (label, run))
            continue
        try:
            ws = wb.load_workspace(full)
        except wb.WorkbenchError as e:
            probs.append("the %s run's workspace is not readable (%s)" % (label, e))
            continue
        if str(ws.get("workspace_id") or "") != str(side.get("workspace_id") or ""):
            probs.append("the %s run holds workspace %r, not the %r this link names"
                         % (label, ws.get("workspace_id"), side.get("workspace_id")))
        if str(ws.get("entry_type") or "") != str(side.get("entry_type") or ""):
            probs.append("the %s run is entry_type %r, not the %r this link names"
                         % (label, ws.get("entry_type"), side.get("entry_type")))
        recorded = side.get("evidence_digest")
        if recorded:
            now = evidence_digest(full)
            if now["digest"] != recorded.get("digest"):
                probs.append("the %s operation's durable evidence has CHANGED since this link was "
                             "written (%s.. -> %s..) — the link's claim that it was carried forward "
                             "intact no longer holds" % (label, str(recorded.get("digest"))[:12],
                                                         now["digest"][:12]))
        elif label == "historical":
            probs.append("the historical side records no evidence digest, so its preservation cannot "
                         "be re-verified")

    if not isinstance(link.get("decision_carry"), list):
        probs.append("decision_carry must be a list (an empty list means no human decision existed)")
    else:
        for i, row in enumerate(link["decision_carry"]):
            if row.get("carried_as") not in (CARRY_BINDING, CARRY_HISTORICAL_CONTEXT):
                probs.append("decision_carry[%d] carried_as %r is not a governed carry mode"
                             % (i, row.get("carried_as")))
            if row.get("carried_as") == CARRY_BINDING and row.get("basis_failures"):
                probs.append("decision_carry[%d] claims to bind while recording basis failures %s"
                             % (i, row["basis_failures"][:2]))
            if row.get("carried_as") == CARRY_HISTORICAL_CONTEXT and not row.get("basis_failures"):
                probs.append("decision_carry[%d] was demoted to historical context with no stated reason"
                             % i)
    return probs


# ============================ the append-only link index =========================================
def index_path(state_root):
    return os.path.join(state_root, INDEX_FILE)


def load_index(state_root):
    p = index_path(state_root)
    if not os.path.exists(p):
        return {"schema_type": INDEX_SCHEMA, "protocol_version": PROTOCOL_VERSION, "entries": [],
                "note": ("A NAMED append-only index from a historical run to the reinspection that "
                         "carries it forward. It is a lookup, never an authority: every entry is "
                         "re-verified against the canonical link record in the new run before it is "
                         "believed, and an entry that does not re-verify is disclosed, never used.")}
    d = wb.load_yaml(p)
    if not isinstance(d, dict):
        raise SupersessionError("the reinspection index at %s is not a record" % p)
    return d


def append_index(state_root, link, link_ref):
    """Append one entry, chained to its predecessor's digest. Fails closed on a broken existing chain."""
    idx = load_index(state_root)
    probs = index_problems(idx)
    if probs:
        raise SupersessionError("refusing to extend a reinspection index that does not verify: %s"
                                % "; ".join(probs[:3]))
    entries = idx.setdefault("entries", [])
    prev = entries[-1]["entry_digest"] if entries else None
    entry = {"seq": len(entries) + 1,
             "historical_run": link["historical"]["run"],
             "historical_operation_id": link["historical"]["operation_id"],
             "new_run": link["current"]["run"],
             "new_operation_id": link["current"]["operation_id"],
             "generation": link["generation"],
             "link_ref": link_ref,
             "link_digest": link["link_digest"],
             "date": link.get("date"),
             "prev_entry_digest": prev}
    entry["entry_digest"] = pc._digest({k: v for k, v in entry.items() if k != "entry_digest"})
    entries.append(entry)
    idx["schema_type"] = INDEX_SCHEMA
    idx["protocol_version"] = PROTOCOL_VERSION
    wb.dump_yaml(idx, index_path(state_root))
    return entry


def index_problems(index):
    """Re-walk the index chain unconditionally, including for an index of one.

    Gating the walk on 'more than one entry' would leave exactly the hole the chain exists to close: an
    index truncated to its final entry has nothing to compare against, yet that surviving entry still
    names a predecessor that is gone.
    """
    probs = []
    if not isinstance(index, dict):
        return ["the reinspection index is not a record"]
    if index.get("schema_type") != INDEX_SCHEMA:
        probs.append("schema_type %r is not %r" % (index.get("schema_type"), INDEX_SCHEMA))
    entries = index.get("entries")
    if entries is None:
        return probs + ["the index carries no entries list"]
    if not isinstance(entries, list):
        return probs + ["the index entries are not a list"]
    prev = None
    for i, e in enumerate(entries, 1):
        if not isinstance(e, dict):
            probs.append("index entry %d is not a record" % i)
            continue
        if e.get("seq") != i:
            probs.append("index entry %d is not append-only/contiguous (seq=%r)" % (i, e.get("seq")))
        stored = e.get("entry_digest")
        recomputed = pc._digest({k: v for k, v in e.items() if k != "entry_digest"})
        if not stored:
            probs.append("index entry %d carries no entry_digest" % i)
        elif stored != recomputed:
            probs.append("index entry %d does not recompute — the index was edited after it was written" % i)
        if i == 1 and e.get("prev_entry_digest") is not None:
            probs.append("the first index entry claims a predecessor — a truncated index would otherwise "
                         "be permanent and undetectable")
        if i > 1 and e.get("prev_entry_digest") != prev:
            probs.append("index entry %d does not link to entry %d" % (i, i - 1))
        prev = stored
    return probs


def linked_reinspections(state_root, historical_run, root=ROOT):
    """Every VERIFIED reinspection of one historical run, plus the entries that did not verify.

    The index is consulted because it is NAMED; the canonical link record in the new run is what is
    actually believed. An index entry whose link record is absent, unreadable, mis-aimed, or refused by
    `link_problems` is returned as INVALID rather than followed — a lookup table that could quietly assert
    a linkage would be a second authority.
    """
    idx = load_index(state_root)
    idx_probs = index_problems(idx)
    want = os.path.normpath(str(historical_run))
    valid, invalid = [], []
    if idx_probs:
        return {"valid": [], "invalid": [{"entry": None, "problems": idx_probs}],
                "index_problems": idx_probs}
    for e in (idx.get("entries") or []):
        if os.path.normpath(str(e.get("historical_run") or "")) != want:
            continue
        ref = str(e.get("link_ref") or "")
        full = ref if os.path.isabs(ref) else os.path.join(root, ref.replace("\\", "/"))
        if not os.path.exists(full):
            invalid.append({"entry": e, "problems": ["the canonical link record is missing: %s" % ref]})
            continue
        try:
            link = wb.load_yaml(full)
        except wb.WorkbenchError as ex:
            invalid.append({"entry": e, "problems": [str(ex)]})
            continue
        probs = link_problems(link, root)
        if str(link.get("link_digest") or "") != str(e.get("link_digest") or ""):
            probs.append("the index entry's link_digest does not match the canonical link record")
        if os.path.normpath(str((link.get("historical") or {}).get("run") or "")) != want:
            probs.append("the canonical link record does not name this historical run")
        (invalid if probs else valid).append({"entry": e, "link": link, "problems": probs})
    return {"valid": valid, "invalid": invalid, "index_problems": []}


# ============================ the contrast every report level reads ==============================
def historical_contrast(link, root=ROOT, current_run=None):
    """ONE derivation of 'what the earlier inspection concluded vs what this one concludes'.

    Normal, detailed, and audit reporting all read THIS object and differ only in how much of it they
    display. Three readings of one linkage would be the two-ledgers problem again, one level up.
    """
    hist = link.get("historical") or {}
    cur = link.get("current") or {}
    h_run = str(hist.get("run") or "")
    c_run = str(current_run or cur.get("run") or "")
    h_full = h_run if os.path.isabs(h_run) else os.path.join(root, h_run.replace("\\", "/"))
    c_full = c_run if os.path.isabs(c_run) else os.path.join(root, c_run.replace("\\", "/"))
    h_out = outcome_snapshot(h_full) if os.path.isdir(h_full) else {"kind": "none"}
    c_out = outcome_snapshot(c_full) if os.path.isdir(c_full) else {"kind": "none"}
    probs = link_problems(link, root)
    carry = link.get("decision_carry") or []
    return {
        "link_id": link.get("link_id"),
        "link_verifies": not probs,
        "link_problems": probs,
        "generation": link.get("generation"),
        "historical_operation": {"run": h_run, "operation_id": hist.get("operation_id"),
                                 "workspace_id": hist.get("workspace_id"),
                                 "date": (hist.get("authorization_recorded") or {}).get("date"),
                                 "authorization_recorded": hist.get("authorization_recorded"),
                                 "pins": hist.get("pins"),
                                 # Precisely what the digest above covers: the run's durable
                                 # EVIDENCE and the outcome it recorded. It deliberately does not
                                 # cover the append-only session log (which grows on every later
                                 # read-only process) or the regenerable views, so calling it
                                 # "the operation is unchanged" would claim more than it checks.
                                 "evidence_preserved_unchanged":
                                     not any("has CHANGED" in p for p in probs)},
        "current_operation": {"run": c_run, "operation_id": cur.get("operation_id"),
                              "workspace_id": cur.get("workspace_id"), "pins": cur.get("pins")},
        "supersession": link.get("supersession"),
        "artifact_basis": link.get("artifact_basis"),
        "historical_outcome": h_out,
        "current_outcome": c_out,
        "outcome_delta": outcome_delta(h_out, c_out),
        "decision_carry": carry,
        "decisions_reopened": [r["finding_ref"] for r in carry if r.get("reopened")],
        "decisions_carried_binding": [r["finding_ref"] for r in carry
                                      if r.get("carried_as") == CARRY_BINDING],
        "grants": link.get("grants"),
        "note": ("the historical operation's durable evidence and recorded outcome are preserved "
                 "unchanged, and it is NOT re-run; its outcome is read "
                 "from its own durable records. The current outcome is produced by the ordinary current "
                 "analyzer under the current controls and the live artifact basis."),
    }


def contrast_lines(contrast):
    """The few lines ordinary interaction shows. Detail lives in the detailed and audit views."""
    if not contrast:
        return []
    h, c = contrast["historical_outcome"], contrast["current_outcome"]
    d = contrast["outcome_delta"]
    out = ["This inspection carries forward the historical operation %s (generation %s)."
           % (contrast["historical_operation"]["operation_id"], contrast.get("generation")),
           "  historical outcome: %s finding(s); current outcome: %s finding(s)"
           % (h.get("findings_total"), c.get("findings_total")),
           "  still reported: %d · no longer reported: %d · newly reported: %d"
           % (len(d["still_reported"]), len(d["no_longer_reported"]), len(d["newly_reported"]))]
    if contrast.get("decisions_reopened"):
        out.append("  %d earlier human decision(s) are carried as HISTORICAL CONTEXT only and the "
                   "question(s) are reopened: %s"
                   % (len(contrast["decisions_reopened"]), ", ".join(contrast["decisions_reopened"])))
    if contrast.get("decisions_carried_binding"):
        out.append("  %d earlier human decision(s) still bind (their complete authority basis is "
                   "unchanged): %s" % (len(contrast["decisions_carried_binding"]),
                                       ", ".join(contrast["decisions_carried_binding"])))
    if not contrast.get("link_verifies"):
        out.append("  WARNING: the linkage record does not verify: %s"
                   % "; ".join(contrast.get("link_problems") or [])[:200])
    return out


def main(argv):
    """Classify one durable run. Read-only; writes nothing."""
    import argparse
    import json
    ap = argparse.ArgumentParser(description="Classify a durable Polish run's persisted plan.")
    ap.add_argument("--state", required=True)
    ap.add_argument("--selection", required=True,
                    help="repo-relative path to the operation's resolver selection request")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    res = classify_plan(a.state, ROOT, a.selection)
    slim = {k: res[k] for k in ("state", "run", "reasons", "protocol_version")}
    if a.json:
        print(json.dumps(slim, indent=2, sort_keys=True, default=str))
    else:
        print("plan state: %s" % res["state"])
        for line in explain(res):
            print("  %s" % line)
    return 0 if res["state"] in (PLAN_CURRENT, PLAN_SUPERSEDED) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
