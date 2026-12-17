#!/usr/bin/env python3
"""curriculum-agent-v3 — Polish OPERATOR INTERFACE (one thin command surface over the shared workbench).

`python scripts/polish_cli.py <command> [options]` lets an operator exercise the full, existing Polish lifecycle
WITHOUT importing Python or calling the proof drivers directly. It is a GENERIC front end: it re-implements NO
lifecycle, authorization, persistence, application, rollback, or reporting logic — every command delegates to
scripts/polish_workbench.py (the runtime) and, for the scenario-specific inputs (workspace spec, detectors,
transform, recheck, report prose), to a SCENARIO ADAPTER from scripts/polish_scenarios.py. This file therefore
contains no proof id, fixture path, finding id, expected answer, or detection/transform content of its own.

Every invocation RECONSTRUCTS its context from durable `_state/polish/<run>/` state and re-resolves the run plan
+ re-hashes the current artifacts (it never trusts a persisted plan claim). It never infers authorization,
owner lane, target surface, private-content permission, proof authorization, or a human answer. It records ONE
session per process invocation (real pid). It clearly distinguishes read-only inspection, a pending question, a
preview, an authorized write, recheck evidence, and human-reserved decisions; deferred findings are shown as a
normal group, never as failures. Human-readable output is the default; `--json` emits machine-readable output.
Expected authorization / state / lifecycle failures print a specific fail-closed message (exit 3), not a traceback.

Exposes the three AUTHORIZED synthetic proof fixtures as DEMONSTRATIONS only; it adds no fourth proof, marks no
production executor runnable, opens no new private content, and certifies no human-reserved decision.

READ-ONLY INSPECTION FAMILIES reach the operator through `open --spec` on their own entry types, and every
posture, count, view, claim ceiling, and non-claim they display is READ from their adapter and profile — this
file restates none of it, so the operator surface cannot drift away from the doctrine that owns it. For
`accessibility_readiness_operation` that means: source-level accessibility EVIDENCE for public Markdown/Quarto
pages against a selected WCAG target; genuinely LANE-LESS (no owner, no owner-scoped writer, no writable
scope); a PRIVATE output surface (findings/state under `_state/`) declared separately from the PUBLIC surface
it inspects; runnable only against a profile a recorded human technical-target selection ACTIVATED; link-purpose
and media-caption/transcript reviews prepared for, and satisfied only by, a human; and a hard ceiling at
`ready_for_human_review` — the accessibility CONFORMANCE verdict stays human-reserved in
`control:accessibility_rendered_review` and is not reachable from this interface.
"""
import argparse
import json
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402
import polish_resolver as pr  # noqa: E402
import polish_scenarios as ps  # noqa: E402
import polish_external as px  # noqa: E402
import polish_format_consistency as fc  # noqa: E402
import polish_curriculum_sweep as cs  # noqa: E402
import polish_accessibility_readiness as ar  # noqa: E402
import polish_instructor_guide as ig  # noqa: E402
import _ig_render as igr  # noqa: E402
import _ap_projection as apx  # noqa: E402
import polish_closure as pc  # noqa: E402
import polish_lineends as le  # noqa: E402
import polish_supersession as sup  # noqa: E402
import polish_reinspect as rx  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FAIL_CLOSED = (wb.WorkbenchError, pe.PolishError, pr.ResolverError, ps.ScenarioError, px.ExternalOpError,
               fc.FormatConsistencyError, cs.CurriculumSweepError, ar.AccessibilityReadinessError,
               ig.InstructorGuideError, igr.GuideRenderError, apx.ProjectionError,
               le.LineEndingError, pc.ClosureError, sup.SupersessionError, rx.ReinspectError)


class CliError(Exception):
    """A specific, fail-closed operator error (missing state, wrong scenario, illegal request)."""


# ---- context reconstruction (every command rebuilds from disk + re-resolves the plan) -----------
def _require_state(run):
    if not os.path.isdir(run) or not os.path.exists(wb.sp(run, wb.WORKSPACE)):
        raise CliError("no Polish workspace at %s (initialize one first: `init --scenario <id> --state %s`)" % (run, run))


def _scenario_of(run):
    """Return the entry adapter for this workspace. FIVE distinct entry types, never conflated:
    a PROOF scenario (polish_scenarios), a file-supplied EXTERNAL write-capable operation
    (polish_external), a file-supplied READ-ONLY format-consistency inspection
    (polish_format_consistency), a file-supplied READ-ONLY curriculum sweep
    (polish_curriculum_sweep), or a file-supplied READ-ONLY accessibility-readiness inspection
    (polish_accessibility_readiness). Only the first is ever a proof; only the second has a write path."""
    ws = wb.load_workspace(run)
    if ws.get("entry_type") == fc.ENTRY_TYPE:
        return fc.FormatConsistencyOperation.from_workspace(run, ROOT)
    if ws.get("entry_type") == cs.ENTRY_TYPE:
        return cs.CurriculumSweepOperation.from_workspace(run, ROOT)
    if ws.get("entry_type") == ar.ENTRY_TYPE:
        return ar.AccessibilityReadinessOperation.from_workspace(run, ROOT)
    if ws.get("entry_type") == ig.ENTRY_TYPE:
        return ig.InstructorGuidePrepareOperation.from_workspace(run, ROOT)
    if ws.get("entry_type") == "external_operation" or (ws.get("external_operation") and not ws.get("scenario_ref")):
        return px.ExternalOperation.from_workspace(run, ROOT)
    sref = ws.get("scenario_ref")
    if not sref:
        raise CliError("workspace at %s records no scenario_ref" % run)
    return ps.get(sref)


def _spec_entry_type(spec_path):
    """Read ONLY the declared entry type from a spec, so `open` can dispatch to the right adapter before
    that adapter validates the rest of the file."""
    try:
        d = yaml.safe_load(open(spec_path, encoding="utf-8"))
    except (OSError, yaml.YAMLError) as e:
        raise CliError("cannot read operation spec %s (%s)" % (spec_path, str(e).splitlines()[0]))
    if not isinstance(d, dict) or not d.get("entry_type"):
        raise CliError("operation spec %s declares no entry_type" % spec_path)
    return d["entry_type"]


def _display_id(scn):
    """A neutral id for log/report text — a proof id OR an external operation id (never conflated)."""
    return getattr(scn, "proof_id", None) or getattr(scn, "op_id", None) or "?"


def _resolved(run, verify=None):
    """Reconstruct workspace/ledger/baseline from disk AND re-resolve the plan (fail closed on a stale plan)."""
    scn = _scenario_of(run)
    rec = wb.resume(run, ROOT, scn.selection, verify=verify)
    return scn, rec


def _historical(run):
    """Classify this workspace's plan, and return the classification ONLY when it is SUPERSEDED.

    Deliberately narrow. A superseded plan is a valid historical state a human should be told about and
    offered a way forward from. Every OTHER non-current state — malformed, tampered, unsupported — is left
    to the ordinary path, which refuses to resume against a moved plan exactly as it always has: that
    refusal is the guard, and softening it for damaged state would be the one change this seam must not
    make. The distinction itself is still reported, by `polish_supersession` and by `reinspect`.
    """
    try:
        c = rx.classify(run, ROOT)
    except (rx.ReinspectError, wb.WorkbenchError, sup.SupersessionError):
        return None
    return c if sup.is_superseded(c) else None


def _print_historical(run, classification):
    """The plain-language account and the offer. The user supplies no operation id anywhere."""
    ws = wb.load_workspace(run)
    for line in sup.explain(classification, ws):
        print(line)
    print("")
    for line in rx.offer_lines(run, classification, ROOT):
        print(line)


def _finding_view(f):
    return {"finding_id": f.get("finding_id"), "finding_class": f.get("finding_class"),
            "disposition": f.get("disposition"), "priority": f.get("priority"),
            "decision_authority": f.get("decision_authority"), "tool_family": f.get("tool_family"),
            "evidence": f.get("evidence"), "disposition_reason": f.get("disposition_reason"),
            "change_batch_refs": f.get("change_batch_refs") or [],
            "human_answers": [{"answered_by": a.get("answered_by"), "scope": a.get("scope"), "answer": a.get("answer")}
                              for a in (f.get("human_answers") or [])],
            "active_question_ref": f.get("active_question_ref")}


GROUPS = [("actionable", ("selected",)), ("awaiting_human", ("awaiting_human", "answered")),
          ("deferred", ("deferred", "open")), ("resolved", ("resolved",)),
          ("other", ("suppressed", "rejected", "routed"))]


def _grouped(ledger):
    out = {}
    for name, disps in GROUPS:
        g = [_finding_view(f) for f in ledger.get("findings", []) if f.get("disposition") in disps]
        if g:
            out[name] = g
    return out


# ============================ commands ============================
def cmd_scenarios(a):
    data = [{"proof_id": ps.get(p).proof_id, "title": ps.get(p).title, "selection": ps.get(p).selection,
             "input_artifact": ps.get(p).input_artifact, "target": ps.get(p).spec()["target_artifacts"][0]["surface"]}
            for p in ps.authorized_scenarios()]
    if a.json:
        return data
    print("Authorized Polish demonstration scenarios (the three authorized operational proofs; no fourth):")
    for d in data:
        print("  - %-28s [%s]  %s" % (d["proof_id"], d["target"], d["input_artifact"]))
    return None


def cmd_init(a):
    if not a.scenario:
        raise CliError("init requires --scenario <one of: %s>" % ", ".join(ps.authorized_scenarios()))
    scn = ps.get(a.scenario)                              # unknown/unauthorized scenario -> ScenarioError (fail closed)
    rec = scn.init(a.state)
    wb.append_session(a.state, "init", "workspace initialized from scenario %s via the operator CLI" % scn.proof_id, scn.date)
    plan = rec["plan"]
    data = {"workspace": scn.workspace_id, "scenario": scn.proof_id, "state": a.state,
            "runbook": plan["runbook"]["ref"], "lane": plan["lane"], "authorization": plan["authorization"],
            "target_surface": plan["target_surface"], "artifact": scn.artifact_ref}
    if a.json:
        return data
    print("Initialized Polish workspace %s (scenario %s) at %s" % (scn.workspace_id, scn.proof_id, a.state))
    print("  resolved: runbook %s ; lane %s ; authorization %s ; surface %s" %
          (plan["runbook"]["ref"], plan["lane"], plan["authorization"], plan["target_surface"]))
    print("  next: `inspect --state %s` (read-only)" % a.state)
    return None


def cmd_open(a):
    """Open a file-supplied operation from its spec — init a fresh workspace or reopen an existing one, both
    read-only toward the course. Dispatches on the spec's declared entry_type: a proof-neutral EXTERNAL
    operation (write-capable only under a separate grant), a READ-ONLY format-consistency inspection, a
    READ-ONLY accessibility-readiness inspection, a READ-ONLY curriculum sweep (no read-only kind has a write
    path at all), or an Instructor Guide Prepare operation. No proof/scenario is registered by any of them.

    A curriculum sweep spec has its own branch since CURR-HARNESS-V1-AUDIT-FIX-001: without one it fell through
    to the external operation's opener and was refused with that adapter's unrelated spec errors."""
    if not a.spec:
        raise CliError("open requires --spec <operation spec>.yml (a proof-neutral operation spec)")
    spec_path = a.spec if os.path.isabs(a.spec) else os.path.join(ROOT, a.spec)
    declared = _spec_entry_type(spec_path)
    if declared == fc.ENTRY_TYPE:
        return _open_format_consistency(a, spec_path)
    if declared == ar.ENTRY_TYPE:
        return _open_accessibility_readiness(a, spec_path)
    if declared == cs.ENTRY_TYPE:
        return _open_curriculum_sweep(a, spec_path)
    if declared == ig.ENTRY_TYPE:
        return _open_instructor_guide(a, spec_path)
    adapter = px.ExternalOperation.open(a.state, ROOT, spec_path)   # validates the spec; fail-closed on any violation
    v = adapter.verify()
    plan, git = v["resolved_run_plan"], v["git"]
    ha = adapter.spec.get("human_authorization") or {}
    authorities = {"proof_authorization": None, "real_operation_authorization": ha.get("authorized_by"),
                   "private_content_access": bool(adapter.spec.get("private_content_grants")),
                   "artifact_write_authority": adapter.write_authorized}
    data = {"operation": adapter.op_id, "entry_type": adapter.entry_type, "state": a.state,
            "runbook": plan["runbook"]["ref"], "lane": plan["lane"], "authorization": plan["authorization"],
            "target_surface": plan["target_surface"], "baseline_verified": v["baseline_verified"],
            "authorities": authorities, "readable_scope": adapter.readable_scope,
            "writable_scope": adapter.writable_scope, "course_git": git}
    if a.json:
        return data
    print("Opened EXTERNAL operation %s (entry_type %s — NOT a proof) at %s" % (adapter.op_id, adapter.entry_type, a.state))
    print("  resolved: runbook %s ; lane %s ; authorization %s ; surface %s ; %s baseline verified" %
          (plan["runbook"]["ref"], plan["lane"], plan["authorization"], plan["target_surface"], v["baseline_verified"]))
    print("  authorities (none implies another): proof=NO ; real-operation=%s ; private-content=%s ; artifact-write=%s" %
          (authorities["real_operation_authorization"], authorities["private_content_access"], adapter.write_authorized))
    print("  scope: readable %s ; writable %s" % (adapter.readable_scope, adapter.writable_scope or "[] (read-only)"))
    if git.get("available"):
        print("  course working tree (reported, untouched): modified %s ; untracked %s" %
              (git.get("modified") or [], git.get("untracked") or []))
        if git.get("declared_write_targets_dirty"):
            print("  REFUSE-ON-APPLY: declared write target(s) are dirty/changed: %s" % git["declared_write_targets_dirty"])
    print("  verbs: Inspect (status/findings) · Prepare (preview/show) · Apply (approve -> apply) · Promote (separate, human-reserved)")
    print("  next (read-only): `preview` then `show --state %s` ; approve with `approve --by \"<name>\" --response \"<their words>\"` --state %s" % (a.state, a.state))
    return None


def _open_format_consistency(a, spec_path):
    """Open a READ-ONLY Format and Course Consistency inspection. It has no writable scope and no
    write-authorization path, so no write authority is displayed or displayable."""
    adapter = fc.FormatConsistencyOperation.open(a.state, ROOT, spec_path)
    v = adapter.verify()
    plan, git = v["resolved_run_plan"], v["git"]
    ha = adapter.spec.get("human_authorization") or {}
    data = {"operation": adapter.op_id, "entry_type": adapter.entry_type, "state": a.state,
            "runbook": plan["runbook"]["ref"], "lane": plan["lane"], "authorization": plan["authorization"],
            "target_surface": plan["target_surface"], "baseline_verified": v["baseline_verified"],
            "tool_family": fc.TOOL_FAMILY, "analyzers": adapter.analyzers,
            "course_family_profile": "%s @ %s (%s)" % (v["profile"].get("id"), v["profile"].get("version"),
                                                       v["profile"].get("lifecycle")),
            "corpus_size": v["corpus_size"], "readable_scope": adapter.readable_scope,
            "excluded_paths": adapter.excluded_paths,
            "authorities": {"proof_authorization": None,
                            "real_operation_authorization": ha.get("authorized_by"),
                            "private_content_access": False, "artifact_write_authority": False},
            "course_git": git}
    if a.json:
        return data
    print("Opened READ-ONLY format-consistency operation %s (entry_type %s — NOT a proof, NOT a writer) at %s"
          % (adapter.op_id, adapter.entry_type, a.state))
    print("  resolved: runbook %s ; lane %s ; authorization %s ; surface %s ; %s baseline verified"
          % (plan["runbook"]["ref"], plan["lane"], plan["authorization"], plan["target_surface"],
             v["baseline_verified"]))
    print("  tool family %s ; analyzers %s" % (fc.TOOL_FAMILY, adapter.analyzers))
    print("  course-family profile: %s" % data["course_family_profile"])
    print("  corpus: %d artifact(s) matching %s ; excluded %s"
          % (v["corpus_size"], adapter.readable_scope, adapter.excluded_paths))
    print("  authorities (none implies another): proof=NO ; real-operation=%s ; private-content=NO ; "
          "artifact-write=NO (this entry type has no write path)" % ha.get("authorized_by"))
    if git.get("available"):
        print("  course working tree (reported, untouched): branch %s ; head %s ; modified %s ; untracked %s"
              % (git.get("branch"), git.get("head"), git.get("modified") or [], git.get("untracked") or []))
    print("  verbs: Inspect (inspect/findings/questions/show/report) · Prepare/Apply are REFUSED here — a "
          "repair is a separate, separately-authorized owner-scoped operation")
    print("  next: `inspect --state %s` (read-only)" % a.state)
    return None


def _open_curriculum_sweep(a, spec_path):
    """Open a READ-ONLY Curriculum Sweep: one bounded pass over the top-level public shells of the courses its
    named portfolio registry marks active. Like the other inspections it has no writable scope and no
    write-authorization path, so no write authority is displayed or displayable.

    The adapter opens (or reopens) the workspace and re-resolves and binds the plan itself; every fact below is
    READ from that adapter, its registry and the plan it persisted, and `inspect` is the portfolio pass."""
    adapter = cs.CurriculumSweepOperation.open(a.state, ROOT, spec_path)
    plan = wb.load_yaml(wb.sp(a.state, wb.RESOLVED_RUN_PLAN))
    ha = adapter.spec.get("human_authorization") or {}
    active, excluded = cs.active_courses(adapter.registry), cs.excluded_courses(adapter.registry)
    data = {"operation": adapter.op_id, "entry_type": adapter.entry_type, "state": a.state,
            "runbook": plan["runbook"]["ref"], "lane": plan["lane"], "authorization": plan["authorization"],
            "target_surface": plan["target_surface"], "tool_family": adapter.tool_family,
            "portfolio_registry": adapter.registry_rel, "active_courses": len(active),
            "excluded_courses": len(excluded), "readable_scope": adapter.readable_scope,
            "excluded_paths": adapter.excluded_paths, "sweep_depth": adapter.depth,
            "authorities": {"proof_authorization": None,
                            "real_operation_authorization": ha.get("authorized_by"),
                            "private_content_access": False, "artifact_write_authority": False}}
    if a.json:
        return data
    print("Opened READ-ONLY curriculum sweep %s (entry_type %s — NOT a proof, NOT a writer) at %s"
          % (adapter.op_id, adapter.entry_type, a.state))
    print("  resolved: runbook %s ; lane %s ; authorization %s ; surface %s"
          % (plan["runbook"]["ref"], plan["lane"], plan["authorization"], plan["target_surface"]))
    print("  portfolio: %d active course(s) from %s (%d excluded) ; top-level shell files %s ; depth %s"
          % (len(active), adapter.registry_rel, len(excluded), adapter.readable_scope, adapter.depth))
    print("  authorities (none implies another): proof=NO ; real-operation=%s ; private-content=NO ; "
          "artifact-write=NO (this entry type has no write path)" % ha.get("authorized_by"))
    print("  verbs: Inspect (inspect/show/report) · Prepare/Apply are REFUSED here — a portfolio pass routes to "
          "a Course Review; any repair is a separate, separately-authorized owner-scoped operation")
    print("  next: `inspect --state %s` (the read-only portfolio pass)" % a.state)
    return None


def _open_instructor_guide(a, spec_path):
    """Open an Instructor Guide PREPARE operation — the first OWNER-SCOPED entry type on this surface.

    Unlike the three read-only inspection entry types it declares an owner lane (`authoring`) and produces a
    private artifact, so what it may write is stated positively rather than left to be inferred: its whole
    write set is its own run directory under `_state/`. It still has NO course-write path — no writable
    scope, no write-authorization grant, and no change batch — so `approve` / `apply` / `rollback` fail
    closed on it exactly as they do on an inspection, and the four verbs stop at Prepare.

    Every fact below is READ from the adapter's own verify(); the CLI restates no doctrine of its own.
    """
    adapter = ig.InstructorGuidePrepareOperation.open(a.state, ROOT, spec_path)
    v = adapter.verify(a.state)
    plan, act, git = v["resolved_run_plan"], v["activation"], v["git"]
    ha = adapter.spec.get("human_authorization") or {}
    data = {"operation": adapter.op_id, "entry_type": adapter.entry_type, "state": a.state,
            "runbook": plan["runbook"]["ref"], "lane": plan["lane"], "owner": plan["owner"],
            "authorization": plan["authorization"], "target_surface": plan["target_surface"],
            "tool_family": ig.TOOL_FAMILY,
            "instructor_guide_profile": "%s @ %s" % (act.get("profile_ref"), act.get("profile_version")),
            "activation": {"decision_maker": act.get("decision_maker"), "date": act.get("date"),
                           "binding": act.get("binding")},
            "meeting": adapter.meeting,
            "artifact_roots": v["roots"], "course_git": git,
            "authorities": {"proof_authorization": None,
                            "real_operation_authorization": ha.get("authorized_by"),
                            "private_content_access": "closed nine-field projection only "
                                                      "(no named grant held, and none needed)",
                            "artifact_write_authority": False},
            "write_set": "this run directory under _state/ — no course repository, no public surface, no LMS",
            "verbs_available": ["inspect", "prepare", "report"],
            "verbs_refused": ["approve", "apply", "rollback"]}
    if a.json:
        return data
    print("Opened INSTRUCTOR GUIDE PREPARE %s (entry_type %s — NOT a proof) at %s"
          % (adapter.op_id, adapter.entry_type, a.state))
    print("  resolved: runbook %s ; lane %s ; authorization %s ; surface %s"
          % (plan["runbook"]["ref"], plan["lane"], plan["authorization"], plan["target_surface"]))
    print("  profile %s @ %s ACTIVE under a signed selection by %s (%s)"
          % (act.get("profile_ref"), act.get("profile_version"), act.get("decision_maker"), act.get("date")))
    print("  writes ONLY: %s" % data["write_set"])
    print("  approve / apply / rollback FAIL CLOSED: this operation has no course-write path at all")
    return None


def _open_accessibility_readiness(a, spec_path):
    """Open a READ-ONLY Accessibility Readiness inspection. Like the format-consistency sibling it has no
    writable scope and no write-authorization path, so no write authority is displayed or displayable — and
    unlike it, it is GENUINELY LANE-LESS, its OUTPUT surface (private: findings/state under _state/) is
    declared SEPARATELY from the PUBLIC surface it inspects, and it runs only against a profile a recorded
    human technical-target selection activated.

    Every fact below is READ from the adapter's own verify() and the pinned profile — the CLI restates no
    posture, evidence class, claim ceiling, or non-claim of its own, so this surface cannot drift away from
    the doctrine that owns them.
    """
    adapter = ar.AccessibilityReadinessOperation.open(a.state, ROOT, spec_path)
    v = adapter.verify()
    plan, git, prof, act = v["resolved_run_plan"], v["git"], v["profile"], v["activation"] or {}
    ha = adapter.spec.get("human_authorization") or {}
    # the human-assisted items and the deliberately-unevaluated conditions come from the PROFILE, not from here
    assisted = [c.get("check_id") for c in (prof.get("checks") or []) if c.get("satisfied_by") == "human"]
    excluded = [c.get("check_id") for c in (prof.get("excluded_checks") or [])]
    conf = prof.get("conformance") or {}
    data = {"operation": adapter.op_id, "entry_type": adapter.entry_type, "state": a.state,
            "runbook": plan["runbook"]["ref"], "lane": plan["lane"], "authorization": plan["authorization"],
            "output_target_surface": plan["target_surface"], "inspected_surface": ar.INSPECTED_SURFACE,
            "tool_family": ar.TOOL_FAMILY, "analyzers": adapter.analyzers,
            "accessibility_profile": "%s @ %s (%s)" % (prof.get("id"), prof.get("version"),
                                                       prof.get("lifecycle")),
            "selected_technical_target": prof.get("selected_technical_target"),
            "forward_targets": [f.get("target") for f in (prof.get("forward_targets") or [])],
            "technology": prof.get("technology"),
            "activation": {"decision_maker": act.get("decision_maker"), "date": act.get("date"),
                           "selected_technical_target": act.get("selected_technical_target")},
            "corpus_size": v["corpus_size"], "readable_scope": adapter.readable_scope,
            "excluded_paths": adapter.excluded_paths, "inspection_depth": adapter.depth,
            "human_assisted_checks": assisted,
            "not_evaluated_at_source_level": excluded,
            "claim_ceiling": conf.get("claim_ceiling"),
            "conformance_verdict_authority": conf.get("verdict_authority"),
            "conformance_verdict_reachable_here": False,
            "authorities": {"proof_authorization": None,
                            "real_operation_authorization": ha.get("authorized_by"),
                            "private_content_access": False, "artifact_write_authority": False},
            "course_git": git}
    if a.json:
        return data
    print("Opened READ-ONLY accessibility-readiness operation %s (entry_type %s — NOT a proof, NOT a writer) at %s"
          % (adapter.op_id, adapter.entry_type, a.state))
    print("  resolved: runbook %s ; lane %s (LANE-LESS: no owner, no owner-scoped writer) ; authorization %s"
          % (plan["runbook"]["ref"], plan["lane"], plan["authorization"]))
    print("  surfaces (declared separately): OUTPUT %s (findings/state under _state/) ; INSPECTED %s (the course pages read)"
          % (plan["target_surface"], ar.INSPECTED_SURFACE))
    print("  tool family %s ; analyzers %s ; inspection depth %s" % (ar.TOOL_FAMILY, adapter.analyzers, adapter.depth))
    print("  accessibility profile: %s ; technology %s ; target %s%s"
          % (data["accessibility_profile"], prof.get("technology"), prof.get("selected_technical_target"),
             (" ; forward %s (advisory)" % ", ".join(data["forward_targets"])) if data["forward_targets"] else ""))
    print("  activated by a recorded human technical-target selection: %s on %s (this is what GROUNDS the "
          "profile's required checks)" % (act.get("decision_maker"), act.get("date")))
    print("  corpus: %d page(s) matching %s ; excluded %s"
          % (v["corpus_size"], adapter.readable_scope, adapter.excluded_paths))
    print("  authorities (none implies another): proof=NO ; real-operation=%s ; private-content=NO ; "
          "artifact-write=NO (this entry type has no write path)" % ha.get("authorized_by"))
    print("  human-assisted items (automation PREPARES evidence and never satisfies them): %s"
          % (", ".join(assisted) or "none"))
    print("  NOT evaluated at source level (routed to the human-reserved rendered review): %s"
          % (", ".join(excluded) or "none"))
    print("  claim ceiling: %s — the accessibility CONFORMANCE verdict is human-reserved in %s and is NOT "
          "reachable from this operation; no output says accessible / WCAG-ADA compliant / screen-reader certified"
          % (conf.get("claim_ceiling"), conf.get("verdict_authority")))
    if git.get("available"):
        print("  course working tree (reported, untouched): head %s ; dirty %s"
              % (git.get("head"), git.get("dirty")))
    else:
        print("  course working tree: %s" % git.get("note"))
    print("  verbs: Inspect (inspect/findings/questions/show/report/recheck) · Prepare/Apply are REFUSED here — "
          "a repair is a separate, separately-authorized owner-scoped operation under lane: authoring")
    print("  next: `inspect --state %s` (read-only), then `show --state %s --level normal|detailed|audit`"
          % (a.state, a.state))
    return None


def cmd_inspect(a):
    _require_state(a.state)
    hist = _historical(a.state)
    if hist:
        if a.json:
            return {"plan_state": hist["state"], "historical": True,
                    "reasons": hist["reasons"], "reinspect_available": True}
        _print_historical(a.state, hist)
        return None
    scn = _scenario_of(a.state)
    if not hasattr(scn, "inspect"):
        # A portfolio pass IS this entry type's inspection; the verb is the same one.
        scn.run_sweep(a.state)
        scn.report(a.state)
        wb.append_session(a.state, "inspect", "read-only portfolio pass via the operator CLI (%s)"
                          % _display_id(scn), scn.date)
        return cmd_show(a)
    scn.inspect(a.state)                                  # read-only; the workbench asserts the artifact is unmodified
    wb.append_session(a.state, "inspect", "read-only inspection via the operator CLI (%s)" % _display_id(scn), scn.date)
    return cmd_findings(a)


def cmd_status(a):
    _require_state(a.state)
    hist = _historical(a.state)
    if hist:
        if a.json:
            return {"plan_state": hist["state"], "historical": True, "reasons": hist["reasons"],
                    "workspace": hist.get("workspace_id"), "operation": hist.get("operation_id"),
                    "reinspect_available": True}
        _print_historical(a.state, hist)
        return None
    scn, rec = _resolved(a.state)
    ws, led, plan, scs = rec["workspace"], rec["ledger"], rec["resolved_run_plan"], rec["selected_control_set"]
    ta = (ws["target_artifacts"] or [{}])[0]
    aref = getattr(scn, "artifact_ref", None)
    cur_hash = wb.artifact_hash(a.state, aref) if aref and os.path.exists(wb.artifact_full(a.state, aref)) else None
    bl = wb.load_baseline(a.state)
    floor = [c["ref"] for c in scs["selected_controls"] if c.get("role") == "invariant_floor"]
    ops = [c["ref"] for c in scs["selected_controls"] if c.get("role") == "operation"]
    blockers = []
    hdt = wb.sp(a.state, wb.HUMAN_DECISION_TRACE)
    if os.path.exists(hdt):
        blockers = [{"decision_id": d.get("decision_id"), "decision_type": d.get("decision_type"), "status": d.get("status")}
                    for d in wb.load_yaml(hdt).get("decisions", []) if d.get("status") != "passed_by_human"]
    data = {"workspace": ws["workspace_id"], "scenario": ws.get("scenario_ref"),
            "entry_type": ws.get("entry_type", "proof"), "operation": ws.get("operation_spec_ref"),
            "course_ref": ws["course_ref"],
            "purpose": "polish", "lane": plan["lane"], "authorization": plan["authorization"],
            "target_surface": plan["target_surface"],
            "artifact": {"ref": ta["artifact_ref"], "role": ta.get("role"), "surface": ta.get("surface"),
                         "owner": ta.get("owner"), "current_hash": cur_hash, "discovery_hash": bl.get("discovery_hash"),
                         "repaired_hash": bl.get("repaired_hash")},
            "private_content_grants": ws.get("private_content_grants") or [],
            "selected_controls": {"invariant_floor": floor, "operation": ops},
            "template_profiles": [t["ref"] for t in plan["template_profiles"]],
            "current_focus": ws.get("current_focus"),
            "findings": _grouped(led), "active_questions": ws.get("active_questions") or [],
            "human_reserved_pending": blockers}
    if a.json:
        return data
    print("Polish workspace %s  [%s]" % (ws["workspace_id"],
          ("scenario %s" % ws.get("scenario_ref")) if ws.get("scenario_ref") else ("external operation %s" % ws.get("workspace_id"))))
    print("  scope:         %s" % ws["course_ref"])
    print("  run:           purpose polish ; lane %s ; authorization %s ; target surface %s" %
          (plan["lane"], plan["authorization"], plan["target_surface"]))
    print("  artifact:      %s [%s/%s owner=%s]  hash=%s" %
          (ta["artifact_ref"], ta.get("role"), ta.get("surface"), ta.get("owner"),
           (cur_hash or "-")[:12] + ".." if cur_hash else "-"))
    if ws.get("private_content_grants"):
        for g in ws["private_content_grants"]:
            print("  private grant: %s covers %s (read %s)  [read != write]" %
                  (g.get("grant_id"), g.get("material_ref"), g.get("read_permission")))
    print("  controls:      floor %s + operation %s" % ([c.split(":", 1)[1] for c in floor], [c.split(":", 1)[1] for c in ops]))
    print("  templates:     %s" % [t["ref"].split(":", 1)[1] for t in plan["template_profiles"]])
    _print_findings(_grouped(led), ws.get("active_questions") or [])
    if blockers:
        print("  human-reserved (PREPARED, not finalized): %s" % ", ".join("%s(%s)" % (b["decision_type"], b["status"]) for b in blockers))
    print("  focus:         %s" % ws.get("current_focus"))
    return None


def cmd_findings(a):
    _require_state(a.state)
    led = wb.load_ledger(a.state)
    grouped = _grouped(led)
    ws = wb.load_workspace(a.state)
    if a.json:
        return {"findings": grouped, "active_questions": ws.get("active_questions") or []}
    _print_findings(grouped, ws.get("active_questions") or [])
    return None


def _evidence_line(ev):
    """One short human line for a finding's evidence, whichever shape the producing family recorded.

    The proof/external families record evidence as a STRING; the read-only analyzer families record a typed
    MAPPING (check_id, message, posture, non_claim, ...). Slicing the mapping raised a TypeError, so `findings`
    (and therefore `inspect`, which ends in it) traced back on an analyzer workspace instead of printing —
    exactly the traceback this interface promises never to emit. The mapping is summarised to its identifying
    check and message; nothing is discarded, the full typed record stays in `show --level detailed`.
    """
    if isinstance(ev, dict):
        head = ev.get("check_id") or ev.get("finding_kind") or "evidence"
        msg = str(ev.get("message") or ev.get("note") or "")
        return ("%s: %s" % (head, msg))[:96] if msg else str(head)[:96]
    return str(ev or "")[:96]


def _print_findings(grouped, questions):
    if not grouped:
        print("  findings:      (none yet — run `inspect`)")
        return
    labels = {"actionable": "ACTIONABLE (selected)", "awaiting_human": "AWAITING A HUMAN DECISION",
              "deferred": "DEFERRED / OPEN (resumable; not a failure)", "resolved": "RESOLVED (repaired + rechecked)",
              "other": "SUPPRESSED / REJECTED / ROUTED"}
    for name, _ in GROUPS:
        if name in grouped:
            print("  %s:" % labels[name])
            for f in grouped[name]:
                print("    - %s [%s/%s] %s" % (f["finding_id"], f["finding_class"], f["priority"],
                                               _evidence_line(f.get("evidence"))))
                if f.get("disposition_reason"):
                    print("        reason: %s" % f["disposition_reason"][:96])
                if f.get("human_answers"):
                    print("        human answer (%s): %s" % (f["human_answers"][0]["answered_by"], f["human_answers"][0]["answer"]))


def cmd_questions(a):
    _require_state(a.state)
    ws = wb.load_workspace(a.state)
    qs = [q for q in (ws.get("active_questions") or []) if q.get("status") == "awaiting_human"]
    if a.json:
        return {"pending_questions": qs}
    if not qs:
        print("No pending human questions.")
    for q in qs:
        print("PENDING QUESTION %s (finding %s): %s" % (q["question_id"], q["finding_ref"], q["question"]))
        print("  -> record a scoped human answer with: `answer --state %s --answer-file <path>`" % a.state)
    return None


def cmd_answer(a):
    _require_state(a.state)
    scn = _scenario_of(a.state)
    # An operation kind that takes no answers (a curriculum sweep, an accessibility-readiness inspection, an
    # Instructor Guide Prepare) declares no answer_decision at all; reading it raised AttributeError and traced
    # back (CURR-HARNESS-V1-AUDIT-FIX-001). Such an operation is refused here by name, like a scenario whose
    # answer_decision is None; FAIL_CLOSED is not widened to hide the attribute error.
    if not getattr(scn, "answer_decision", None):
        raise CliError("%s has no pending-question / human-answer step (a %s takes no answers)"
                       % (_display_id(scn), getattr(scn, "entry_type", None) or "proof scenario"))
    recorded = scn.record_answer(a.state, a.answer_file)   # workbench validates scope/human/immutability; fabricates none
    wb.append_session(a.state, "answer", "recorded a scoped human answer for %s via the operator CLI" % recorded["finding_ref"], scn.date)
    data = {"finding": recorded["finding_ref"], "answered_by": recorded["answered_by"], "scope": recorded["scope"]}
    if a.json:
        return data
    print("Recorded a HUMAN-SUPPLIED answer for finding %s (by %s), scoped to that finding only." %
          (recorded["finding_ref"], recorded["answered_by"]))
    print("  the finding is now `answered` and selectable for repair.")
    return None


def _transition(a, to, reason=None):
    _require_state(a.state)
    if not a.finding:
        raise CliError("this command requires --finding <id>")
    led = wb.load_ledger(a.state)
    ws = wb.load_workspace(a.state)
    if to in ("deferred", "rejected") and not reason:
        raise CliError("`%s` requires --reason (a substantive reason)" % a.cmd)
    frm = wb.get_finding(led, a.finding).get("disposition")
    wb.transition_finding(led, a.finding, to, reason=reason)   # illegal lifecycle transition -> WorkbenchError (fail closed)
    wb.save_ledger(a.state, led)
    wb.append_session(a.state, a.cmd, "%s finding %s (%s -> %s) via the operator CLI" % (a.cmd, a.finding, frm, to), _scenario_of(a.state).date)
    data = {"finding": a.finding, "from": frm, "to": to}
    if a.json:
        return data
    print("Finding %s: %s -> %s." % (a.finding, frm, to))
    return None


def cmd_select(a):
    return _transition(a, "selected")


def cmd_defer(a):
    return _transition(a, "deferred", reason=a.reason)


def cmd_reject(a):
    return _transition(a, "rejected", reason=a.reason)


def cmd_reopen(a):
    return _transition(a, "selected")   # re-select a deferred finding (deferred -> selected)


def cmd_preview(a):
    _require_state(a.state)
    scn, _ = _resolved(a.state, verify="discovery")
    # An adapter with NO write path offers no default selection to preview, because there is nothing it could
    # ever prepare. Reaching for one raised AttributeError and traced back; asking the adapter's OWN preview to
    # refuse keeps the fail-closed message where it belongs (the adapter states why it has no write path) and
    # keeps every write-capable family's behaviour byte-identical.
    fids = (a.finding.split(",") if a.finding
            else (scn.default_selection() if hasattr(scn, "default_selection") else None))
    batch, diff = scn.preview(a.state, fids)               # owner-scoped batch; NO write
    if "batch_id" not in batch:
        # A PREPARE render, not a change batch (CURR-HARNESS-V1-AUDIT-FIX-001): see _preview_render.
        return _preview_render(a, scn, batch, diff)
    wb.append_session(a.state, "preview", "previewed owner-scoped batch %s over %s via the operator CLI" % (batch["batch_id"], fids), scn.date)
    data = {"batch_id": batch["batch_id"], "owner_lane": batch["owner_lane"], "target_surface": batch["target_surface"],
            "selected_fixes": batch["selected_fixes"], "authorization": batch["authorization"],
            "baseline_manifest": batch["baseline_manifest"], "diff": diff}
    if a.json:
        return data
    print("PREVIEW (no write): owner-scoped change batch %s" % batch["batch_id"])
    print("  owner lane %s ; target surface %s ; selected %s" % (batch["owner_lane"], batch["target_surface"], batch["selected_fixes"]))
    if batch["authorization"].get("private_content_grant_ref"):
        print("  private-content grant: %s (read != write)" % batch["authorization"]["private_content_grant_ref"])
    print("  WHAT WOULD CHANGE (unified diff):\n%s" % "".join("    " + ln for ln in diff.splitlines(keepends=True)))
    print("  authorize + apply with: `apply --state %s`" % a.state)
    return None


def _preview_render(a, scn, desc, rendered):
    """The preview of an operation that builds NO change batch: an Instructor Guide Prepare operation's preview
    renders its private review artifact into the run directory and returns that render's descriptor (guide,
    pages, Markdown, PDF, profile application) and the rendered Markdown. Reading a batch id from it raised
    KeyError after the render files were already written (CURR-HARNESS-V1-AUDIT-FIX-001). The descriptor is
    reported as the adapter returned it; there is nothing to approve or apply."""
    wb.append_session(a.state, "preview", "previewed a private review render of %s via the operator CLI"
                      % _display_id(scn), scn.date)
    data = dict(desc, entry_type=getattr(scn, "entry_type", None), change_batch=None)
    if a.json:
        return data
    print("PREPARED (private review render into the run directory; no change batch): %s"
          % (desc.get("guide_ref") or _display_id(scn)))
    for key in sorted(k for k in desc if k != "guide_ref"):
        print("  %-20s %s" % (key + ":", desc[key]))
    print("  rendered Markdown: %d line(s)" % len(str(rendered or "").splitlines()))
    print("  this operation has no course-write path: approve / apply / rollback fail closed")
    print("  next: `report --state %s`" % a.state)
    return None


def cmd_apply(a):
    _require_state(a.state)
    scn, _ = _resolved(a.state, verify="discovery")
    batch, ar = scn.apply(a.state)                         # refuses without a preview / owner-scope / grant / matching preimage
    wb.append_session(a.state, "apply", "applied owner-scoped batch %s via the operator CLI" % batch["batch_id"], scn.date)
    fw = ar["files_written"][0]
    la = batch.get("live_artifact") or {}
    data = {"batch_id": batch["batch_id"], "sandbox_target": fw["target_file"], "sandbox_postimage": fw["postimage_hash"],
            "live_target": la.get("target"), "live_postimage": la.get("actual_output_bytes_sha256"),
            "commit_or_publish_included": False}
    if a.json:
        return data
    if la.get("target"):
        print("APPLIED (authorized, preview-bound, atomic) batch %s: wrote the LIVE working-tree file %s (output %s..)" %
              (batch["batch_id"], la.get("target"), str(la.get("actual_output_bytes_sha256") or "-")[:12]))
        print("  the course working tree was modified. NO commit or publication is included.")
    else:
        print("APPLIED (authorized owner-scoped write) batch %s: wrote %s (postimage %s..)" %
              (batch["batch_id"], fw["target_file"], fw["postimage_hash"][:12]))
    print("  run focused rechecks with: `recheck --state %s`" % a.state)
    return None


def cmd_approve(a):
    """Plain-language approval capture: record a human approval of the CURRENTLY-DISPLAYED preview as a durable,
    preview-bound write authorization — no hand-written YAML, ids, lanes, ceilings, or hashes. External ops only."""
    _require_state(a.state)
    scn = _scenario_of(a.state)
    if not hasattr(scn, "approve"):
        raise CliError("`approve` applies to an external Polish operation (a real file-supplied write op), not a proof scenario")
    if not a.by:
        raise CliError("approve requires --by \"<human decision-maker>\" (the person approving the change)")
    # THE HUMAN'S OWN WORDS, NEVER AN ASSUMED YES (CURR-HARNESS-V1-AUDIT-FIX-001). --response used to default to
    # "yes", so an approval could be recorded with words nobody said. It is now required, recorded literally, and
    # a blank one is refused here before anything is read or written.
    if not (a.response or "").strip():
        raise CliError("approve requires --response \"<the human's literal answer>\" (recorded exactly as given; "
                       "an approval is never assumed)")
    res = scn.approve(a.state, a.by, a.response, a.answer)   # fail-closed on decline / no preview / digest drift
    wb.append_session(a.state, "approve", "recorded human approval of preview %s by %s via the operator CLI"
                      % (res["authorized_preview_id"][:12], a.by), scn.date)
    if a.json:
        return res
    print("APPROVED preview %s.. by %s (recorded — Apply is a separate, digest-verified step)." %
          (res["authorized_preview_id"][:12], a.by))
    if res.get("answered_findings"):
        print("  recorded a DISTINCT human answer for finding(s) %s (the substantive decision), linked to — not merged "
              "with — the write approval." % res["answered_findings"])
    print("  a preview-bound write authorization was materialized (the human decided; the interface wrote the record).")
    print("  apply exactly what was approved with: `apply --state %s`" % a.state)
    return None


def cmd_show(a):
    """Progressive disclosure: the same durable state at three levels — normal (the decision summary), detailed
    (diffs/findings/checks), audit (hashes/digest/manifest/authorization record). External ops only."""
    _require_state(a.state)
    scn = _scenario_of(a.state)
    if not hasattr(scn, "decision_views"):
        raise CliError("`show` applies to an external Polish operation")
    views = scn.decision_views(a.state)
    level = (a.level or "normal").lower()
    if level not in views:
        raise CliError("unknown --level %r (one of: normal, detailed, audit)" % level)
    hist = _historical(a.state)
    if a.json:
        out = {level: views[level]}
        if hist:
            out["historical"] = {"plan_state": hist["state"], "reasons": hist["reasons"],
                                 "reinspect_available": True}
        return out
    if hist:
        # The reading below is the one this operation recorded under ITS controls. Saying so before the
        # numbers is the difference between a historical result and a current one.
        for line in sup.explain(hist, wb.load_workspace(a.state)):
            print(line)
        print("")
        print("What follows is that HISTORICAL reading, unchanged:")
        print("")
    _print_view(level, views[level])
    if hist:
        print("")
        for line in rx.offer_lines(a.state, hist, ROOT):
            print(line)
    return None


def _print_historical_summary(v):
    """Show the historical/current contrast in the NORMAL view, in a few lines.

    A reinspection has two outcomes and neither may stand in for the other: what the earlier operation
    concluded under its own controls, and what this one concludes under today's. Reporting only the
    second would present a revised reading as though nothing had preceded it.
    """
    h = v.get("historical_summary")
    if not h:
        return
    print("")
    print("  carries forward:              %s (generation %s)"
          % (h["historical_operation_id"], h.get("generation")))
    # Says exactly what was re-verified. The digest behind this covers the historical run's durable
    # evidence and the outcome it recorded — not its append-only session log, which legitimately
    # grows whenever anyone reads it, and not its regenerable views. "The operation is unchanged"
    # would be a wider claim than the check makes.
    print("  its durable evidence and recorded outcome: %s"
          % ("preserved unchanged"
             if h.get("historical_evidence_preserved_unchanged")
             else "CHANGED since the linkage was written — see --level audit"))
    print("  historical outcome:           %s finding(s)  ->  current outcome: %s finding(s)"
          % (h.get("historical_findings_total"), h.get("current_findings_total")))
    print("  still reported %d · no longer reported %d · newly reported %d"
          % (h["still_reported"], h["no_longer_reported"], h["newly_reported"]))
    if h.get("decisions_reopened"):
        print("  earlier decision(s) reopened: %s (carried as historical context only)"
              % ", ".join(h["decisions_reopened"]))
    if h.get("decisions_carried_binding"):
        print("  earlier decision(s) still binding: %s" % ", ".join(h["decisions_carried_binding"]))
    if h.get("linkage_verifies") is False:
        print("  linkage does NOT verify — see --level detailed")


def _print_view(level, v):
    # ACCESSIBILITY READINESS first: its normal view also carries `scope_inspected`, so it is discriminated on
    # `conformance_verdict` — a key only this family's view has. Every line below is a field the ADAPTER
    # computed; the CLI derives no posture, count, ceiling, or non-claim of its own.
    if level == "normal" and "conformance_verdict" in v:
        si = v["scope_inspected"]
        act = v.get("activation") or {}
        print("Accessibility readiness summary (EVIDENCE, not certification)")
        print("  %d page(s) inspected using %s." % (si["pages_inspected"], v["profile_selected"]))
        print("")
        print("  required posture grounded:    %s (human target selection by %s)"
              % (v.get("required_posture_grounded_by_selection"), act.get("decision_maker")))
        print("  findings by check:            %s" % (v.get("findings_by_check") or "(none)"))
        print("  required-automated findings:  %d" % v.get("required_automated_findings", 0))
        print("  boundary-safety ERRORs:       %d (a leak is never weakened by an accessibility need)"
              % v.get("boundary_safety_errors", 0))
        print("  assisted reviews awaiting human: %d (automation prepares evidence, never satisfies them)"
              % v.get("required_assisted_reviews_awaiting_human", 0))
        print("  posture downgrades:           %d" % v.get("posture_downgrades", 0))
        print("  findings recorded:            %d" % v.get("findings_recorded", 0))
        print("  not evaluated at source level: %s"
              % (", ".join(v.get("excluded_source_level_checks") or []) or "none"))
        print("  institutional policy:         %s" % v.get("institutional_policy"))
        print("  legal applicability:          %s" % v.get("legal_applicability"))
        print("  conformance verdict:          %s" % v.get("conformance_verdict"))
        print("  course files changed:         %d (this entry type has no writable scope; any write performed: %s)"
              % (v.get("course_files_changed", 0), v.get("any_write_performed")))
        # No historical/reinspection contrast line here: this tranche adds no reinspection linkage for this
        # family, and printing the helper would imply a carry-forward path it does not yet have.
        print("")
        print("  next: %s" % v.get("next_useful_decision"))
    elif level == "normal" and "scope_inspected" in v:
        si = v["scope_inspected"]
        print("Inspection summary")
        print("  %d page(s) inspected using %s." % (si["pages_inspected"], v["profile_selected"]))
        print("")
        print("  variants recognized:          %s" % ", ".join(v["variants_recognized"] or ["(none)"]))
        print("  probable inconsistencies:     %d" % v["probable_inconsistencies"])
        print("  advisory differences:         %d" % v["advisory_differences"])
        print("  intentional exceptions:       %d (%d waived expectation(s))"
              % (v["intentional_exceptions"], v.get("intentional_exception_waivers", 0)))
        print("  unresolved human decisions:   %d" % v["unresolved_human_decisions"])
        print("  insufficient evidence:        %d" % v["insufficient_evidence"])
        print("  findings recorded:            %d" % v.get("findings_recorded", 0))
        # The aggregate, not one line per page per expectation. The individual evaluation events stay in
        # the audit view and in observations/ — summarising them here does not discard them.
        if v.get("profile_expectations_advisory"):
            print("  profile expectations advisory: %d (no independent human profile decision grounds them "
                  "yet; see --level detailed)" % v["profile_expectations_advisory"])
        elif v.get("legacy_posture_downgrade_count"):
            print("  posture downgrades:           %d evaluation event(s) recorded by an EARLIER run; "
                  "re-run `inspect` for the per-expectation grouping"
                  % v["legacy_posture_downgrade_count"])
        if v.get("profile_decisions_recorded"):
            print("  profile decisions recorded:   %d" % v["profile_decisions_recorded"])
        if v.get("profile_decisions_rejected"):
            print("  profile decisions REJECTED:   %d (recorded but not binding; see --level detailed)"
                  % v["profile_decisions_rejected"])
        # The closure answer, in one line each, and only when there is something to say.
        if v.get("verified_closed"):
            print("  verified closed:              %d finding(s) — repair applied and every required "
                  "recheck passed" % v["verified_closed"])
        for key, label in (("repair_applied_unverified", "repaired, verification answered NO / never ran"),
                           ("verification_incomplete", "verification INCOMPLETE (re-run the recheck)"),
                           ("reproduced_after_repair", "still reported after repair"),
                           ("closure_invalidated", "closure INVALIDATED (artifact changed since)"),
                           ("closure_unverifiable", "closure record does NOT verify (re-run closure)")):
            if v.get(key):
                print("  %-28s %d finding(s)" % (label + ":", v[key]))
        print("  course files changed:         %d (no write was performed)" % v["course_files_changed"])
        _print_historical_summary(v)
        print("")
        print("  next: %s" % v["next_useful_decision"])
    elif level == "normal" and "portfolio_swept" in v:
        ps_ = v["portfolio_swept"]
        print("Portfolio sweep summary")
        print("  %d active course(s) from %s (%d excluded)."
              % (ps_["active_courses"], ps_["registry"], ps_["excluded_courses"]))
        print("")
        print("  courses reviewed:             %d" % v["courses_reviewed"])
        print("  courses unavailable:          %d %s"
              % (v["courses_unavailable"], v["unavailable_course_ids"] or ""))
        print("  portfolio findings:           %d %s" % (v["findings_total"], v["findings_by_kind"] or ""))
        print("  course-family profile cover:  %s" % v["profile_coverage"])
        print("  recommended deep reviews:     %d (a recommendation creates nothing)"
              % v["recommended_deep_reviews"])
        print("  course files changed:         %d (this entry type has no writable scope)"
              % v["course_files_changed"])
        for pat in (v.get("systemic_patterns") or []):
            print("  SYSTEMIC: %s affects %d of %d active courses"
                  % (pat["finding_kind"], pat["courses_affected"], pat["of_active"]))
        _print_historical_summary(v)
        print("")
        print("  next: %s" % v["next_useful_decision"])
    elif level == "normal":
        print("Proposed change")
        print("  files:        %s" % (v.get("files_affected") or "(none — nothing previewed)"))
        print("  change:       %s (%d change(s))" % (v.get("change_type"), v.get("change_count") or 0))
        print("  surface:      %s course content" % v.get("public_or_private"))
        print("  private used: %s" % ("yes" if v.get("private_access_used") else "no"))
        print("  commit/pub:   %s (Apply never commits or publishes; Promote is separate)" %
              ("included" if v.get("commit_or_publish_included") else "not included"))
        print("  reversible:   %s" % ("yes" if v.get("reversible") else "no"))
        if v.get("unresolved_human_sensitive"):
            print("  open (human): %s" % v["unresolved_human_sensitive"])
        if v.get("applied"):
            print("  status:       APPLIED to the _state sandbox (course file unwritten)")
        elif v.get("approved"):
            print("  status:       APPROVED (preview %s..) — run `apply`" % (v.get("authorized_preview_id") or "-")[:12])
        elif v.get("question"):
            print("  %s" % v["question"])
    else:
        import json as _json
        print(_json.dumps(v, indent=2, sort_keys=True, default=str))


def cmd_recheck(a):
    _require_state(a.state)
    hist = _historical(a.state)
    if hist:
        if a.json:
            return {"plan_state": hist["state"], "historical": True, "reasons": hist["reasons"],
                    "reinspect_available": True}
        _print_historical(a.state, hist)
        return None
    scn, _ = _resolved(a.state)
    if getattr(scn, "entry_type", None) in (fc.ENTRY_TYPE, ar.ENTRY_TYPE):
        return _recheck_read_only(a, scn)
    batch, ok, evidence = scn.run_recheck(a.state)         # focused rechecks; may leave applied or exercise the exact rollback
    scn.report(a.state)
    wb.append_session(a.state, "recheck", "focused rechecks + report via the operator CLI (ok=%s)" % ok, scn.date)
    data = {"batch_id": batch["batch_id"], "recheck_result": batch.get("recheck_result"), "ok": ok,
            "rollback_info": batch.get("rollback_info")}
    if a.json:
        return data
    print("RECHECK EVIDENCE (evidence, not certification) for batch %s: ok=%s" % (batch["batch_id"], ok))
    for rr in batch.get("recheck_result", []):
        print("  - %s: %s" % (rr.get("check_id"), rr.get("gate_status")))
    rb = batch.get("rollback_info") or {}
    print("  rollback: %s (exercised=%s)" % (rb.get("method"), rb.get("exercised")))
    print("  report written; view it with: `report --state %s`" % a.state)
    return None


def _recheck_read_only(a, scn):
    """A read-only re-inspection: no batch, no write, and the finding set must not duplicate.

    Serves BOTH read-only families. Each adapter reports the instability IT checks for — the
    format-consistency inspection names findings it did NOT reproduce, the accessibility inspection names
    finding ids it DUPLICATED — so both are read with `.get` and only the one actually reported is printed.
    Inventing the other family's key here would state a result its adapter never computed.
    """
    res = scn.run_recheck(a.state)
    scn.report(a.state)
    wb.append_session(a.state, "recheck", "read-only re-inspection + report via the operator CLI (%s)"
                      % res["gate_status"], scn.date)
    if a.json:
        return res
    print("RE-INSPECTION EVIDENCE (evidence, not certification): %s" % res["gate_status"])
    print("  stable finding ids: %d ; new: %s"
          % (len(res["stable_finding_ids"]), res["new_finding_ids"] or "none"))
    if "not_reproduced" in res:
        print("  not reproduced: %s" % (res["not_reproduced"] or "none"))
    if "duplicated_finding_ids" in res:
        print("  duplicated: %s" % (res["duplicated_finding_ids"] or "none"))
    print("  course files written: %s" % (res["course_files_written"] or "none — this operation cannot write"))
    print("  report written; view it with: `report --state %s`" % a.state)
    return None


def cmd_report(a):
    _require_state(a.state)
    hist = _historical(a.state)
    if hist:
        # A historical operation's report is READ, never re-rendered. Re-assembling it under today's code
        # could word the earlier operation's conclusions differently from the way it recorded them, which
        # is a quiet form of rewriting history — and this command must leave the run untouched.
        path = wb.sp(a.state, wb.RUN_REPORT)
        text = wb.read_text(path) if os.path.exists(path) else ""
        if a.json:
            return {"run_report": text, "run_report_path": path, "historical": True,
                    "plan_state": hist["state"], "reasons": hist["reasons"],
                    "regenerated": False, "reinspect_available": True}
        _print_historical(a.state, hist)
        print("")
        print("The report it recorded, as recorded (not re-rendered):")
        print("")
        print(text)
        return None
    scn = _scenario_of(a.state)
    text = scn.report(a.state)
    if a.json:
        return {"run_report": text, "run_report_path": wb.sp(a.state, wb.RUN_REPORT)}
    print(text)
    return None


def cmd_reinspect(a):
    """Inspect again under the CURRENT controls, carrying a superseded operation forward.

    This is a bounded form of the existing INSPECT verb over a NEW internal operation identity, not a
    fifth lifecycle verb: it opens the operation's own entry type through the ordinary current path, runs
    the ordinary analyzer, and produces the ordinary report. It writes nothing into the historical run, it
    inherits no authorization, and it revives no superseded control.
    """
    _require_state(a.state)
    res = rx.reinspect(a.state, ROOT, date=a.date)
    if a.json:
        return {k: res[k] for k in ("historical_run", "historical_operation_id", "new_run",
                                    "new_operation_id", "generation", "entry_type", "supersession",
                                    "artifact_basis", "decision_carry", "decisions_reopened",
                                    "decisions_carried_binding", "link_ref",
                                    "historical_operation_untouched", "course_files_written")}
    print("Inspected again under the current controls.")
    print("")
    print("  new operation:      %s (generation %d)" % (res["new_operation_id"], res["generation"]))
    print("  new workspace:      %s" % res["new_run"])
    print("  carried forward:    %s (left exactly as it was; nothing in it was written)"
          % res["historical_operation_id"])
    print("  controls now pinned: current — the superseded ones were read as evidence only")
    for r in (res["supersession"].get("reasons") or []):
        print("      - %s" % r)
    ab = res["artifact_basis"]
    print("  artifact basis:     re-read from the live material (%s changed since the earlier operation)"
          % ("it has" if ab.get("artifacts_changed_since_historical") else "nothing"))
    if res["decisions_carried_binding"]:
        print("  earlier decisions still binding: %s" % ", ".join(res["decisions_carried_binding"]))
    for row in res["decision_carry"]:
        if not row.get("reopened"):
            continue
        print("  earlier decision on %s is carried as HISTORICAL CONTEXT only; the question is open again:"
              % row["finding_ref"])
        for why in row["basis_failures"][:3]:
            print("      - %s" % why)
    print("  course files written: %s" % (res["course_files_written"] or "none — this is a read-only "
                                          "inspection"))
    print("")
    print("  see it with:  show --state %s --level detailed" % res["new_run"])
    return None


def cmd_resume(a):
    _require_state(a.state)
    hist = _historical(a.state)
    if hist:
        if a.json:
            return {"resumed": False, "plan_state": hist["state"], "historical": True,
                    "reasons": hist["reasons"], "reinspect_available": True}
        _print_historical(a.state, hist)
        return None
    which = "repaired" if wb.load_baseline(a.state).get("repaired_hash") else "discovery"
    scn, rec = _resolved(a.state, verify=which)            # reconstruct + re-resolve plan + re-verify the current baseline
    wb.append_session(a.state, "resume", "resumed from durable state (re-resolved plan; verified %s baseline) via the operator CLI" % which, scn.date)
    if a.json:
        return {"resumed": True, "scenario": scn.proof_id, "baseline_verified": which,
                "findings": _grouped(rec["ledger"])}
    print("Resumed workspace %s from durable state (plan re-resolved; %s baseline verified)." % (rec["workspace"]["workspace_id"], which))
    _print_findings(_grouped(rec["ledger"]), rec["workspace"].get("active_questions") or [])
    return None


def cmd_rollback(a):
    _require_state(a.state)
    scn = _scenario_of(a.state)
    if not os.path.exists(wb.sp(a.state, wb.CHANGE_BATCH)):
        raise CliError("no change batch to roll back")
    batch = wb.load_yaml(wb.sp(a.state, wb.CHANGE_BATCH))
    # For an external operation, the adapter owns a COMPLETE governed rollback: restore the LIVE artifact-root file
    # AND the sandbox from the _state preimage archives (never git), then reconcile the ledger + baseline. For a
    # proof scenario (no live artifact), delegate the sandbox-only complete rollback to the workbench directly.
    live = None
    if hasattr(scn, "rollback"):
        res = scn.rollback(a.state)
        batch = wb.load_yaml(wb.sp(a.state, wb.CHANGE_BATCH))
        live, restored = res.get("live"), res.get("sandbox")
    else:
        restored = wb.rollback_and_reconcile(a.state, a.state, batch)
        wb.save_change_batch(a.state, batch)
    ws = wb.load_workspace(a.state)
    ws["current_focus"] = "batch %s rolled back (live + sandbox); the reverted findings are deferred (re-selectable)" % batch["batch_id"]
    wb.save_workspace(a.state, ws)
    wb.append_session(a.state, "rollback", "explicit governed rollback (live + sandbox) + reconciliation of batch %s via the operator CLI" % batch["batch_id"], scn.date)
    reverted = [f["finding_id"] for f in wb.load_ledger(a.state)["findings"] if batch["batch_id"] in (f.get("change_batch_refs") or [])]
    data = {"batch_id": batch["batch_id"], "restored_sandbox": restored, "restored_live": live,
            "method": (batch.get("rollback_info") or {}).get("method"), "reverted_findings_now_deferred": reverted}
    if a.json:
        return data
    if live:
        print("ROLLED BACK batch %s (governed exact-byte restore from _state archives; NOT git):" % batch["batch_id"])
        print("  live artifact-root file restored: %s ; sandbox restored: %s (byte-for-byte)." % (live, restored))
    else:
        print("ROLLED BACK batch %s (bounded inverse patch from on-disk preimages): restored %s byte-for-byte." %
              (batch["batch_id"], restored))
    print("  reconciled: findings %s reverted to `deferred` (re-selectable); repaired baseline cleared." % reverted)
    return None


def cmd_history(a):
    _require_state(a.state)
    path = wb.sp(a.state, wb.SESSION_LOG)
    sessions = wb.load_yaml(path).get("sessions", []) if os.path.exists(path) else []
    if a.json:
        return {"sessions": sessions}
    print("Durable session history (one entry per process invocation; pid is genuine process evidence):")
    for s in sessions:
        print("  #%d [%s] pid=%s  %s" % (s.get("session"), s.get("phase"), s.get("pid"), s.get("note")))
    return None


def cmd_run(a):
    """Convenience DEMONSTRATION: drive the full lifecycle of one authorized scenario end to end."""
    if not a.scenario:
        raise CliError("run requires --scenario <one of: %s>" % ", ".join(ps.authorized_scenarios()))
    scn = ps.get(a.scenario)
    import shutil
    if "_state/polish/" not in a.state.replace("\\", "/"):
        raise CliError("the `run` demonstration requires --state under _state/polish/ (got %r); it resets that dir" % a.state)
    shutil.rmtree(a.state, ignore_errors=True)
    scn.init(a.state)
    wb.append_session(a.state, "init", "demo init via the operator CLI", scn.date)
    scn.inspect(a.state)
    wb.append_session(a.state, "inspect", "demo inspect via the operator CLI", scn.date)
    if scn.answer_decision:
        scn.record_answer(a.state)
        wb.append_session(a.state, "answer", "demo human answer via the operator CLI", scn.date)
    scn.preview(a.state, scn.default_selection())
    wb.append_session(a.state, "preview", "demo preview via the operator CLI", scn.date)
    scn.apply(a.state)
    wb.append_session(a.state, "apply", "demo apply via the operator CLI", scn.date)
    _b, ok, _e = scn.run_recheck(a.state)
    scn.report(a.state)
    wb.append_session(a.state, "recheck", "demo recheck + report via the operator CLI (ok=%s)" % ok, scn.date)
    probs = wb.verify_coherence(a.state)
    data = {"scenario": scn.proof_id, "state": a.state, "recheck_ok": ok, "coherence_problems": probs,
            "findings": {f["finding_id"]: f["disposition"] for f in wb.load_ledger(a.state)["findings"]}}
    if a.json:
        return data
    print("Demonstration %s complete at %s (recheck ok=%s; coherence %s)." %
          (scn.proof_id, a.state, ok, "OK" if not probs else probs))
    print("  findings: %s" % data["findings"])
    print("  inspect the durable state with: `status --state %s`  or  `history --state %s`" % (a.state, a.state))
    return None


def cmd_handoff(a):
    """Create the typed repair handoff for one SELECTED finding, and write it where a repair can honour it."""
    scn = _scenario_of(a.state)
    if not hasattr(scn, "create_handoff"):
        raise CliError("this operation type does not produce repair handoffs")
    h = scn.create_handoff(a.state, a.finding)
    # A relative --out or --state resolves against the current folder, as every other command's paths do, and
    # the path reported is the one written (CURR-HARNESS-V1-AUDIT-FIX-001: both were joined to the repository
    # root here, while the JSON reported the unjoined path, so from any other folder the two disagreed).
    out = os.path.abspath(a.out or os.path.join(a.state, "repair_handoff.yml"))
    wb.dump_yaml(h, out)
    if a.json:
        return {"handoff": h, "written_to": out}
    print("HANDOFF (constrains a repair; authorizes nothing) for finding %s" % h["source_finding_ref"])
    print("  target        : %s  (root %s)" % (h["target"], h["artifact_root_id"]))
    print("  analyzer      : %s ; profile %s @ %s" % (h["analyzer_id"], h.get("profile_ref"),
                                                      h.get("profile_version")))
    print("  after repair  : role %r must be present and %r; %r must not reappear"
          % (h.get("expected_role_id"), h.get("expected_outcome"), h.get("expected_mismatch_absent")))
    print("  requires      : %s" % ", ".join(h["required_checks"]))
    print("  grants        : nothing (write authority stays a separate, preview-bound human approval)")
    print("  written to    : %s" % out)
    return None


def cmd_closure(a):
    """Reconcile findings into typed current closure dispositions from linked repair evidence."""
    scn = _scenario_of(a.state)
    if not hasattr(scn, "reconcile_closures"):
        raise CliError("this operation type does not reconcile closures")
    runs = [r.strip() for r in (a.repair_run or "").split(",") if r.strip()]
    closures = scn.reconcile_closures(a.state, repair_runs=runs)
    if a.json:
        return {"closures": closures}
    open_ones = [c for c in closures if c["current_disposition"] != pc.VERIFIED_CLOSED]
    print("CLOSURE (evidence, not certification)")
    for c in closures:
        print("  %-28s %s" % (c["finding_ref"], c["current_disposition"]))
        if c["current_disposition"] != pc.VERIFIED_CLOSED:
            for r in (c.get("reasons") or [])[:3]:
                print("      - %s" % r)
    print("  %d verified closed ; %d not" % (len(closures) - len(open_ones), len(open_ones)))
    return None


COMMANDS = {
    "handoff": cmd_handoff, "closure": cmd_closure,
    "scenarios": cmd_scenarios, "init": cmd_init, "open": cmd_open, "inspect": cmd_inspect, "status": cmd_status,
    "findings": cmd_findings, "questions": cmd_questions, "answer": cmd_answer, "select": cmd_select,
    "defer": cmd_defer, "reject": cmd_reject, "reopen": cmd_reopen, "preview": cmd_preview, "show": cmd_show,
    "approve": cmd_approve, "apply": cmd_apply, "recheck": cmd_recheck, "report": cmd_report, "resume": cmd_resume,
    "reinspect": cmd_reinspect,
    "rollback": cmd_rollback, "history": cmd_history, "run": cmd_run,
}


def build_parser():
    ap = argparse.ArgumentParser(prog="polish_cli", description="Operator interface for the v3 Polish workbench. "
                                 "Add --json after any subcommand for machine-readable output.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in COMMANDS:
        p = sub.add_parser(name)
        p.add_argument("--json", action="store_true")
        if name not in ("scenarios",):
            p.add_argument("--state", required=(name != "scenarios"))
        if name in ("init", "run"):
            p.add_argument("--scenario")
        if name == "open":
            p.add_argument("--spec", required=True,
                           help="path to a proof-neutral, file-supplied operation spec. Dispatches on its "
                                "entry_type: external_operation (write-capable only under a separate grant), "
                                "format_consistency_operation (read-only), "
                                "accessibility_readiness_operation (read-only, LANE-LESS source-level "
                                "accessibility EVIDENCE against a selected WCAG target: private findings/state "
                                "output, separately declared public inspected surface; requires an ACTIVE "
                                "profile a recorded human target selection activated; link-purpose and "
                                "media-caption reviews are satisfied only by a human; caps at "
                                "ready_for_human_review and reaches NO accessibility-conformance verdict), "
                                "curriculum_sweep_operation (read-only portfolio pass over active courses' "
                                "top-level public shells), or instructor_guide_prepare_operation (a private "
                                "review render into the run directory; no course-write path)")
        if name == "answer":
            p.add_argument("--answer-file", dest="answer_file", default=None)
        if name in ("select", "defer", "reject", "reopen"):
            p.add_argument("--finding", required=True)
            p.add_argument("--reason", default=None)
        if name == "handoff":
            p.add_argument("--finding", required=True)
            p.add_argument("--out", default=None, help="where to write the handoff (default: <state>/repair_handoff.yml)")
        if name == "closure":
            p.add_argument("--repair-run", dest="repair_run", default=None,
                           help="comma-separated repair state dir(s) whose evidence to reconcile")
        if name == "preview":
            p.add_argument("--finding", default=None)
        if name == "approve":
            p.add_argument("--by", required=True, help="the human decision-maker approving the change")
            p.add_argument("--response", required=True,
                           help="the human's literal answer to 'Apply these changes?', recorded exactly as given "
                                "(required; an approval is never assumed, and a decline is recorded and authorizes "
                                "nothing)")
            p.add_argument("--answer", default=None, help="the substantive answer, if a question is open on a selected finding")
        if name == "show":
            p.add_argument("--level", default="normal",
                           help="normal | detailed | audit — progressive disclosure of the SAME durable state, "
                                "rendered by the adapter that owns it (this CLI computes no view of its own)")
        if name == "reinspect":
            p.add_argument("--date", default=None,
                           help="the date to record on the linkage record (default: today)")
    return ap


def main(argv):
    a = build_parser().parse_args(argv)
    try:
        out = COMMANDS[a.cmd](a)
    except FAIL_CLOSED as e:
        _emit_error(a, "%s: %s" % (type(e).__name__, e))
        return 3
    except CliError as e:
        _emit_error(a, str(e))
        return 2
    if getattr(a, "json", False) and out is not None:
        print(json.dumps(out, indent=2, sort_keys=True, default=str))
    return 0


def _emit_error(a, msg):
    if getattr(a, "json", False):
        print(json.dumps({"error": msg, "fail_closed": True}, indent=2))
    else:
        sys.stderr.write("FAIL-CLOSED: %s\n" % msg)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
