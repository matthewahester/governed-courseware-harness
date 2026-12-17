#!/usr/bin/env python3
"""curriculum-agent-v3 — the reusable Polish workbench runtime (proof-neutral, durable-state-first).

ONE runtime for the interactive Polish lifecycle documented in docs/polish-model.md. Every proof scenario
(public-course repair; discovery + cross-process resumption; and any later authorized proof) drives THIS
module rather than re-implementing Polish behaviour. The runtime owns:

  * open/initialize a durable Polish workspace under `_state/polish/<run>/`;
  * inspect an artifact set read-only (an inspection may NEVER write the artifact);
  * create + transition findings through ONE validated lifecycle state machine;
  * ask + persist targeted questions; record a scoped, human-supplied answer (immutable, non-broadening);
  * select / defer findings;
  * create + preview an owner-scoped change batch;
  * validate authorization / owner / surface / manifest / baseline (delegating hash-gating to polish_engine);
  * apply a bounded repair and record focused rechecks;
  * produce bounded rollback evidence from DISK-persisted preimages (never process memory);
  * resume + reinspect entirely from durable state, re-resolving the plan and re-hashing the artifacts;
  * assemble the reused run-report / check-result-trace / human-decision-trace records.

It reuses the existing contracts (polish_workspace, polish_findings_ledger, polish_change_batch, the shared
run report + traces + resolved plan + selected control set). It creates NO parallel session/history object
beyond the append-only cross-process `session_log` (the demonstrated gap: proving a separate process resumed).

It is INTENTIONALLY free of scenario content: no proof id, fixture path, finding id, answer text,
domain terminology, or fixed finding count appears here — those are the caller's (the proof driver's) inputs.
It reads and writes only within the run directory it is given; it opens no private/AP content, renders
nothing, and certifies no human-reserved decision. Every guard fails closed by raising WorkbenchError.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402
import polish_engine as pe  # noqa: E402
import polish_resolver as pr  # noqa: E402
import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)


class WorkbenchError(Exception):
    """Any fail-closed Polish-workbench violation (illegal transition, stale baseline, unscoped/model/broad
    answer, missing durable state, evidence loss, unauthorized/cross-owner batch, incoherent resumption)."""


# ---- the ONE finding lifecycle state machine (docs/polish-model.md §2, §5) ----------------------
# Dispositions are the workflow enum from contract:polish_findings_ledger — a process position, NOT a
# gate_status and NOT a second readiness ladder. A transition not listed here is illegal and fails closed.
LEGAL_TRANSITIONS = {
    "open":           {"selected", "deferred", "awaiting_human", "suppressed", "rejected", "routed"},
    "awaiting_human": {"answered", "deferred"},
    "answered":       {"selected", "resolved", "deferred"},
    "selected":       {"resolved", "deferred"},
    "deferred":       {"selected", "awaiting_human"},
    "resolved":       set(),   # terminal
    "suppressed":     set(),
    "rejected":       set(),
    "routed":         set(),
}
NEED_REASON = {"deferred", "suppressed", "rejected", "routed"}
RESUMABLE = {"open", "awaiting_human", "answered", "selected", "deferred"}
FINDING_CLASSES = {"mechanical", "interpretive", "correctness_sensitive", "assessment_sensitive", "human_reserved"}
SELECTABLE_FOR_REPAIR = {"selected", "answered"}

# recheck gate_status values automation may assert (a human-reserved certification may never be claimed here)
AUTOMATED_GATE = {"not_applicable", "not_started", "evidence_missing", "warning", "blocked",
                  "ready_for_human_review", "passed_automated", "deferred_with_reason"}

# --- generic answer-safety lexicons (NOT scenario content): reject a non-human or over-reaching answer ---
# A model-authored answer masquerading as human input is refused; a scope that reaches beyond its named
# finding, or that tries to confer operating/proof/write authority, is refused. These are general safety
# properties of "record a human answer", not any one proof's terminology.
MODEL_TOKENS = ("model", "automated", "assistant", "claude", "gpt", "gemini", "copilot", "codex", "cursor", "ai-generated", "llm")
OVERBROAD_PHRASES = ("all findings", "every finding", "any finding", "entire course", "whole course",
                     "real course", "all artifacts", "everything")
AUTHORITY_CLAIM_PHRASES = ("authoriz", "grant ", "granting", "unlock", "release", "produce_private",
                           "promote_public", "proof 2", "proof_2", "ap polish", "private content", "write access")


# ============================ durable-state I/O (everything from / to DISK) =====================
def sp(run, *parts):
    return os.path.join(run, *parts)


def load_yaml(path):
    if not os.path.exists(path):
        raise WorkbenchError("durable state missing on disk: %s" % path)
    try:
        with open(path, encoding="utf-8") as f:
            d = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise WorkbenchError("durable state malformed/corrupt on disk: %s (%s)" % (path, str(e).splitlines()[0]))
    if d is None:
        raise WorkbenchError("durable state empty/corrupt on disk: %s" % path)
    return d


def dump_yaml(data, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        yaml.safe_dump(data, f, sort_keys=True, default_flow_style=False, width=100000, allow_unicode=True)


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def artifact_full(run, artifact_ref):
    return sp(run, *artifact_ref.replace("\\", "/").split("/"))


def artifact_hash(run, artifact_ref):
    return pe.sha256_bytes(read_text(artifact_full(run, artifact_ref)).encode("utf-8"))


# ---- record file names in the run directory (canonical; a driver may snapshot under its own names) ----
WORKSPACE = "workspace.yml"
LEDGER = "findings_ledger.yml"
BASELINE = "baseline.yml"
CHANGE_BATCH = "change_batch.yml"
SELECTED_CONTROL_SET = "selected_control_set.yml"
RESOLVED_RUN_PLAN = "resolved_run_plan.yml"
CHECK_RESULT_TRACE = "check_result_trace.yml"
HUMAN_DECISION_TRACE = "human_decision_trace.yml"
SESSION_LOG = "session_log.yml"
RUN_REPORT = "run_report.md"


def load_workspace(run):
    return load_yaml(sp(run, WORKSPACE))


def load_ledger(run):
    return load_yaml(sp(run, LEDGER))


def load_baseline(run):
    return load_yaml(sp(run, BASELINE))


def save_workspace(run, ws):
    dump_yaml(ws, sp(run, WORKSPACE))


def save_ledger(run, led):
    dump_yaml(led, sp(run, LEDGER))


def save_baseline(run, bl):
    dump_yaml(bl, sp(run, BASELINE))


# ============================ append-only cross-process session log =============================
# VOLATILE session-log fields — genuine runtime process evidence that legitimately varies run to run. They are
# kept REAL in live _state (never falsified); only the committed synthetic EXPECTED-OUTPUT fixtures normalize
# them (see normalize_session_log / emit_record) so a normal run does not churn the committed tree.
VOLATILE_SESSION_FIELDS = ("pid",)


def append_session(run, phase, note, date):
    """Append one process invocation to the append-only session log — the durable evidence that a SEPARATE
    process resumed from disk (its real pid distinguishes separate processes). Never rewrites an earlier
    session; the count is monotonic."""
    path = sp(run, SESSION_LOG)
    log = load_yaml(path) if os.path.exists(path) else {"sessions": []}
    log["sessions"].append({"session": len(log["sessions"]) + 1, "phase": phase, "pid": os.getpid(),
                            "date": date, "note": note})
    dump_yaml(log, path)
    return log


def normalize_session_log(data):
    """Return a copy of a session log with the VOLATILE fields (process id) replaced by a deterministic
    placeholder, for the committed synthetic EXPECTED-OUTPUT fixtures. This never rewrites live _state evidence
    (which keeps the real pid); it only produces a deterministic snapshot so a normal --emit does not churn the
    committed tree (no manual git restore needed after a run)."""
    out = {k: v for k, v in data.items() if k != "sessions"}
    out["sessions"] = []
    for s in (data.get("sessions") or []):
        s2 = dict(s)
        for f in VOLATILE_SESSION_FIELDS:
            if f in s2:
                s2[f] = "<%s>" % f
        out["sessions"].append(s2)
    return out


def emit_record(run, name, dst_path):
    """Copy a durable record from the run dir to a committed-fixture path — normalizing the volatile session
    fields for the session log so the committed expected-output fixture is deterministic across runs. Live
    _state is untouched (it keeps the real process evidence)."""
    src = sp(run, name)
    if name == SESSION_LOG:
        dump_yaml(normalize_session_log(load_yaml(src)), dst_path)
    else:
        with open(src, "rb") as rf, open(dst_path, "wb") as wf:
            wf.write(rf.read())


# ============================ resolution (reused bounded resolver) ===============================
def _pinned_template(plan, template_kind=None):
    """Choose which pinned template profile is THIS operation's expectation.

    Historic behaviour (no `template_kind` given) is the first pinned profile. A caller that consumes a
    specific kind names it, and the selection fails closed if the resolver pinned no such kind — which is
    what stops an operation from silently evaluating against whatever profile happened to sort first.
    """
    tps = plan.get("template_profiles") or []
    if not tps:
        raise WorkbenchError("the resolved run plan pins no template profile")
    if template_kind is None:
        return tps[0]["canonical_path"]
    # match on the AUTHORITATIVE pinned kind only — never on the profile id's spelling, which is a naming
    # convention and not a guarantee of what the record actually declares
    hits = [t for t in tps if t.get("template_kind") == template_kind]
    if len(hits) == 1:
        return hits[0]["canonical_path"]
    if not hits:
        raise WorkbenchError("the resolved run plan pins no template profile of kind %r (pinned: %s)"
                             % (template_kind, [t.get("ref") for t in tps]))
    raise WorkbenchError("the resolved run plan pins %d template profiles of kind %r — the operation's "
                         "expectation would be ambiguous" % (len(hits), template_kind))


def resolve_plan(run, root, selection_relpath, persist=True, template_kind=None):
    """Resolve the requested operation through the bounded resolver (check:run_resolution) into a
    version-pinned selected control set + resolved run plan; load the pinned template-profile expectation.
    Persisted to the run directory so a later process reconstructs the plan from disk."""
    request = load_yaml(os.path.join(root, selection_relpath))
    # Resolve against THIS root's canonical records. Passing `root` and then resolving against the
    # resolver's module default meant the two could be different trees — the plan would be derived from
    # one repository while the operation ran in another, and every version pin would silently describe
    # records the run never read. Every production caller passes the repository root, so this is the
    # same resolution it always performed, now actually bound to the root it was given.
    resolved = pr.resolve(request, root=root)
    scs = resolved["selected_control_set"]
    plan = resolved["resolved_run_plan"]
    tp_path = _pinned_template(plan, template_kind)
    expectation = load_yaml(os.path.join(root, tp_path))
    if persist:
        dump_yaml(scs, sp(run, SELECTED_CONTROL_SET))
        dump_yaml(plan, sp(run, RESOLVED_RUN_PLAN))
    return scs, plan, expectation, tp_path


def reresolve_and_verify(run, root, selection_relpath, template_kind=None):
    """Every process reconstructs the plan from disk AND re-derives it from the resolver, refusing to run
    against a STALE persisted selected-control-set / resolved run plan (fail closed on drift)."""
    persisted_scs = load_yaml(sp(run, SELECTED_CONTROL_SET))
    persisted_plan = load_yaml(sp(run, RESOLVED_RUN_PLAN))
    scs, plan, expectation, tp_path = resolve_plan(run, root, selection_relpath, persist=False,
                                                   template_kind=template_kind)
    if yaml.safe_dump(persisted_scs, sort_keys=True) != yaml.safe_dump(scs, sort_keys=True):
        raise WorkbenchError("stale/mismatched selected_control_set on disk — refusing to resume against a moved plan")
    if yaml.safe_dump(persisted_plan, sort_keys=True) != yaml.safe_dump(plan, sort_keys=True):
        raise WorkbenchError("stale/mismatched resolved_run_plan on disk — refusing to resume against a moved plan")
    return scs, plan, expectation, tp_path


# ============================ workspace + artifact staging ======================================
def init_workspace(run, spec, date):
    """Create a durable workspace from a caller-supplied SPEC (workspace_id, course_ref, target_artifacts,
    selected_tools, scope/boundaries/non_goals, authorization, private_content_grants). Writes an empty
    ledger + a baseline; records nothing scenario-specific of its own."""
    os.makedirs(sp(run, "working"), exist_ok=True)
    auth = spec.get("authorization") or {}
    if not auth.get("value") or not auth.get("granted_by"):
        raise WorkbenchError("workspace authorization incomplete (value + granted_by required)")
    if auth.get("value") == "release":
        raise WorkbenchError("workspace authorization may not be release")
    ws = {
        "workspace_id": spec["workspace_id"],
        "course_ref": spec["course_ref"],
        "target_artifacts": spec["target_artifacts"],
        "selected_tools": spec["selected_tools"],
        "preferences": spec.get("preferences", {}),
        "allowed_scope": spec.get("allowed_scope", ""),
        "no_change_boundaries": spec.get("no_change_boundaries", ""),
        "non_goals": spec.get("non_goals", ""),
        "authorization": auth,
        "private_content_grants": spec.get("private_content_grants", []),
        "active_questions": [],
        "current_focus": spec.get("current_focus", "workspace initialized; inspection pending"),
        "findings_ledger_ref": LEDGER,
        "session_log_ref": SESSION_LOG,   # governed companion (append-only cross-process log), not a parallel object
        "run_report_refs": [],
    }
    ledger = {"ledger_id": spec["ledger_id"], "workspace_ref": spec["workspace_id"],
              "inspected_artifact_set": [], "findings": [], "original_finding_ids": [],
              "no_change_ledger": spec.get("no_change_ledger", []), "linked_change_groups": []}
    # OPTIONAL: a read-only operation declares its ledger an inspection ledger, so the structural check
    # asks it for the inspection invariants (no batch, no resolution) instead of the repair ones. Absent =
    # repair, so every previously-produced ledger keeps byte-identical shape and identical semantics.
    if spec.get("ledger_mode"):
        ledger["ledger_mode"] = spec["ledger_mode"]
    baseline = {"artifacts": [], "discovery_hash": None, "repaired_hash": None}
    save_workspace(run, ws)
    save_ledger(run, ledger)
    save_baseline(run, baseline)
    return ws, ledger, baseline


def stage_artifact(run, src_abspath, artifact_ref):
    """Copy a committed input into the live working copy under the run dir — the committed input is NEVER
    mutated. Returns the working artifact's SHA-256."""
    dst = artifact_full(run, artifact_ref)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    write_text(dst, read_text(src_abspath))
    return artifact_hash(run, artifact_ref)


def open_workspace(run):
    """Reconstruct the working context ENTIRELY from disk (workspace + ledger + baseline). A missing or
    corrupt record fails closed — resumption never falls back to process memory."""
    return {"workspace": load_workspace(run), "ledger": load_ledger(run), "baseline": load_baseline(run)}


def verify_artifact_baseline(run, baseline, which):
    """Refuse to proceed if a target artifact's current on-disk hash no longer matches the recorded baseline
    (`discovery` before repair, `repaired` after). This is the stale/tampered-baseline guard for resumption."""
    key = {"discovery": "discovery_hash", "repaired": "repaired_hash"}[which]
    recorded = baseline.get(key)
    for a in baseline.get("artifacts", []):
        cur = artifact_hash(run, a["artifact_ref"])
        exp = a.get(key, recorded)
        if exp is not None and cur != exp:
            raise WorkbenchError("artifact %s hash changed since %s (on-disk %s.. != recorded %s..) — refusing to "
                                 "resume against a moved baseline" % (a["artifact_ref"], which, cur[:12], str(exp)[:12]))
    return True


# ============================ inspection (read-only; may NEVER write) ============================
def begin_inspection(run, artifact_ref):
    """Return (text, base_hash) for a read-only inspection over a working artifact."""
    text = read_text(artifact_full(run, artifact_ref))
    return text, pe.sha256_bytes(text.encode("utf-8"))


def create_finding(ledger, finding_id, artifact_ref, baseline_ref, tool_family, finding_class, evidence,
                   decision_authority, priority, disposition, disposition_reason=None, active_question_ref=None):
    """Add a finding at a LEGAL initial disposition. Evidence must be non-empty (a finding may never be
    created without its evidence). Duplicate finding ids fail closed."""
    if any(f.get("finding_id") == finding_id for f in ledger["findings"]):
        raise WorkbenchError("duplicate finding id: %s" % finding_id)
    if finding_class not in FINDING_CLASSES:
        raise WorkbenchError("invalid finding_class %r for %s" % (finding_class, finding_id))
    if disposition not in ("open", "selected", "deferred", "awaiting_human"):
        raise WorkbenchError("finding %s created at a non-initial disposition %r" % (finding_id, disposition))
    if not str(evidence or "").strip():
        raise WorkbenchError("finding %s created without evidence" % finding_id)
    if disposition in NEED_REASON and not disposition_reason:
        raise WorkbenchError("finding %s created %s without a disposition_reason" % (finding_id, disposition))
    if disposition == "awaiting_human" and not active_question_ref:
        raise WorkbenchError("finding %s created awaiting_human without an active_question_ref" % finding_id)
    f = {"finding_id": finding_id, "artifact_ref": artifact_ref, "baseline_ref": baseline_ref,
         "tool_family": tool_family, "finding_class": finding_class, "evidence": evidence,
         "decision_authority": decision_authority, "priority": priority, "disposition": disposition,
         "human_answers": [], "change_batch_refs": [], "recheck_history": []}
    if disposition_reason:
        f["disposition_reason"] = disposition_reason
    if active_question_ref:
        f["active_question_ref"] = active_question_ref
    ledger["findings"].append(f)
    return f


def get_finding(ledger, finding_id):
    f = next((x for x in ledger["findings"] if x.get("finding_id") == finding_id), None)
    if f is None:
        raise WorkbenchError("unknown finding id: %s" % finding_id)
    return f


def finalize_inspection(run, artifact_ref, base_hash, ledger, workspace, date, no_change_ledger=None):
    """Close a read-only inspection: assert the artifact was NOT mutated (an inspection has no writer), pin the
    original finding-id set (so a later disappearance fails closed), and persist the durable records + baseline."""
    if artifact_hash(run, artifact_ref) != base_hash:
        raise WorkbenchError("inspection modified the artifact (an inspection is read-only, no lane, no writer)")
    if not ledger["findings"]:
        raise WorkbenchError("inspection produced no findings")
    ledger["original_finding_ids"] = sorted(f["finding_id"] for f in ledger["findings"])
    ledger["inspected_artifact_set"] = [{"artifact_ref": artifact_ref, "baseline_ref": base_hash}]
    if no_change_ledger is not None:
        ledger["no_change_ledger"] = no_change_ledger
    baseline = load_baseline(run)
    baseline["artifacts"] = [{"artifact_ref": artifact_ref}]
    baseline["discovery_hash"] = base_hash
    save_ledger(run, ledger)
    save_workspace(run, workspace)
    save_baseline(run, baseline)
    return baseline


# ============================ finding lifecycle transitions =====================================
def corpus_digest(pairs):
    """A canonical digest over an ORDERED SET of (artifact_ref, hash) pairs — the corpus analogue of a
    single artifact's discovery hash. Order-independent (sorted) so it depends on the corpus, not on how
    the caller happened to enumerate it."""
    payload = "\n".join("%s %s" % (r, h) for r, h in sorted(pairs))
    return pe.sha256_bytes(payload.encode("utf-8"))


def finalize_corpus_inspection(run, artifact_hashes, ledger, workspace, date, no_change_ledger=None):
    """Close a read-only inspection over a MULTI-ARTIFACT corpus.

    The single-artifact `finalize_inspection` above is unchanged and remains the path every existing
    operation uses. This is its corpus generalisation, with the same three guarantees: every inspected
    artifact must be byte-unchanged (an inspection has no writer), the inspection must have produced
    findings, and the original finding-id set is pinned so a later disappearance fails closed.

    `artifact_hashes` is an ordered mapping {artifact_ref: base_hash}. Per-artifact discovery hashes are
    recorded on each baseline entry, which `verify_artifact_baseline` already prefers over the top-level
    hash, so resumption re-verifies every page rather than only the first.
    """
    if not artifact_hashes:
        raise WorkbenchError("corpus inspection over an empty artifact set")
    for ref, base_hash in artifact_hashes.items():
        if artifact_hash(run, ref) != base_hash:
            raise WorkbenchError("inspection modified %s (an inspection is read-only, no lane, no writer)" % ref)
    if not ledger["findings"]:
        raise WorkbenchError("inspection produced no findings")
    ledger["original_finding_ids"] = sorted(f["finding_id"] for f in ledger["findings"])
    ledger["inspected_artifact_set"] = [{"artifact_ref": r, "baseline_ref": h}
                                        for r, h in sorted(artifact_hashes.items())]
    if no_change_ledger is not None:
        ledger["no_change_ledger"] = no_change_ledger
    baseline = load_baseline(run)
    baseline["artifacts"] = [{"artifact_ref": r, "discovery_hash": h} for r, h in sorted(artifact_hashes.items())]
    baseline["discovery_hash"] = corpus_digest(artifact_hashes.items())
    baseline["corpus_size"] = len(artifact_hashes)
    save_ledger(run, ledger)
    save_workspace(run, workspace)
    save_baseline(run, baseline)
    return baseline


def refresh_finding_evidence(ledger, finding_id, evidence, seen_in_run=None):
    """Re-inspection REFINES an existing finding instead of creating a duplicate.

    Evidence is updated in place and the observation is timestamped with the run that reproduced it; the
    finding's identity, disposition, history, answers, and batch links are all left exactly as they were.
    This is the durable half of "the same issue is not rediscovered as new on every run" — the other half
    is the deterministic id (`polish_profile_eval.finding_identity`).
    """
    f = get_finding(ledger, finding_id)
    if not str(evidence or "").strip():
        raise WorkbenchError("refusing to blank the evidence of finding %s" % finding_id)
    changed = f.get("evidence") != evidence
    f["evidence"] = evidence
    hist = f.setdefault("observation_history", [])
    hist.append({"run": seen_in_run, "evidence_changed": bool(changed)})
    f["last_reproduced_in"] = seen_in_run
    # `last_reproduced_in` and `not_reproduced_in` are both keyed by the RUN, and a workspace is inspected
    # repeatedly, so on a second pass a finding could carry both and assert "still present" and "gone" at
    # once. This flag is the unambiguous CURRENT answer; the two run fields stay as history.
    f["currently_reproduced"] = True
    f.pop("not_reproduced_in", None)
    return f


def mark_findings_not_reproduced(ledger, reproduced_ids, seen_in_run=None):
    """Record, without changing any disposition, which previously-recorded findings this run did NOT
    reproduce. Negative evidence is preserved: a finding never silently disappears, and automation never
    resolves one on its own (resolution requires an applied, rechecked batch)."""
    out = []
    for f in ledger.get("findings", []):
        if f.get("finding_id") in set(reproduced_ids or []):
            f.pop("not_reproduced_in", None)
            f["currently_reproduced"] = True
            continue
        if f.get("disposition") == "resolved":
            continue
        f["not_reproduced_in"] = seen_in_run
        # The unambiguous current answer. Without it a finding reproduced on an earlier pass of the SAME
        # workspace keeps `last_reproduced_in` set to that run and gains `not_reproduced_in` with the same
        # value — two fields asserting opposite things about one finding.
        f["currently_reproduced"] = False
        out.append(f.get("finding_id"))
    return sorted(out)


def transition_finding(ledger, finding_id, to, reason=None, change_batch_ref=None, recheck=None):
    """The ONE validated lifecycle transition. Refuses an illegal (from -> to) edge, a resolution without an
    applied batch + recheck (and, for an interpretive finding, without a recorded human answer), and a
    reason-requiring disposition with no reason. Attaches change-batch / recheck evidence (append-only)."""
    f = get_finding(ledger, finding_id)
    frm = f.get("disposition")
    if frm not in LEGAL_TRANSITIONS:
        raise WorkbenchError("finding %s has an unknown current disposition %r" % (finding_id, frm))
    if to not in LEGAL_TRANSITIONS[frm]:
        raise WorkbenchError("illegal finding lifecycle transition for %s: %s -> %s" % (finding_id, frm, to))
    # validate against the PROSPECTIVE state before mutating anything (transitions are atomic: a fail-closed
    # transition leaves the finding untouched, never partially stamped with evidence it did not earn).
    batches = list(f.get("change_batch_refs") or [])
    if change_batch_ref and change_batch_ref not in batches:
        batches.append(change_batch_ref)
    rechecks = list(f.get("recheck_history") or [])
    if recheck:
        rechecks.append(recheck)
    if to == "resolved":
        if not batches:
            raise WorkbenchError("finding %s cannot be resolved without an applied change batch" % finding_id)
        if not rechecks:
            raise WorkbenchError("finding %s cannot be resolved without recheck evidence" % finding_id)
        if f.get("finding_class") == "interpretive" and not f.get("human_answers"):
            raise WorkbenchError("interpretive finding %s cannot be resolved without a recorded human answer" % finding_id)
    if to == "answered" and not f.get("human_answers"):
        raise WorkbenchError("finding %s cannot become answered without a recorded human answer" % finding_id)
    if to in NEED_REASON and not (reason or f.get("disposition_reason")):
        raise WorkbenchError("finding %s -> %s requires a disposition_reason" % (finding_id, to))
    # all guards passed -> mutate atomically
    f["change_batch_refs"] = batches
    f["recheck_history"] = rechecks
    if to in NEED_REASON and reason:
        f["disposition_reason"] = reason
    f["disposition"] = to
    return f


# ============================ targeted questions + human answers =================================
def ask_question(workspace, ledger, finding_id, question_id, question_text, date):
    """Record a targeted question for a latent human decision and move the finding to awaiting_human. A
    question is only asked where a human decision is latent; a resumed session does not re-ask."""
    f = get_finding(ledger, finding_id)
    # only a finding that may legally move to awaiting_human may be questioned (atomic: the transition is
    # validated FIRST, so an illegal source disposition raises before any question is appended).
    if f.get("disposition") not in ("open", "deferred"):
        raise WorkbenchError("cannot ask a question about finding %s in disposition %r" % (finding_id, f.get("disposition")))
    transition_finding(ledger, finding_id, "awaiting_human")
    q = {"question_id": question_id, "artifact_ref": f["artifact_ref"], "finding_ref": finding_id,
         "question": question_text, "status": "awaiting_human"}
    workspace.setdefault("active_questions", []).append(q)
    f["active_question_ref"] = question_id
    return q


def record_human_answer(run, workspace, ledger, answer, date, decision_id, decision_type):
    """Record a scoped, human-supplied answer. Fails closed if: the referenced finding does not exist / is not
    awaiting_human; no matching OPEN question exists (an answer before its question); the answerer is not a
    genuine human (a model-authored answer); the scope does not name the finding, reaches beyond it, or claims
    operating/proof/write authority; or the finding already carries an answer (silent overwrite refused —
    history is append-only). Records an immutable, human-supplied answer + a passed_by_human decision trace."""
    fid = answer.get("finding_ref")
    f = next((x for x in ledger["findings"] if x.get("finding_id") == fid), None)
    if f is None:
        raise WorkbenchError("human answer references unknown finding %r" % fid)
    if f.get("disposition") != "awaiting_human":
        raise WorkbenchError("human answer references finding %s which is not awaiting_human (disposition=%s)"
                             % (fid, f.get("disposition")))
    q = next((x for x in workspace.get("active_questions", [])
              if x.get("finding_ref") == fid and x.get("status") == "awaiting_human"), None)
    if q is None:
        raise WorkbenchError("no open question for finding %s — an answer may not precede its question" % fid)
    if answer.get("question_ref") != q.get("question_id"):
        raise WorkbenchError("human answer question_ref %r does not match the open question %r for %s"
                             % (answer.get("question_ref"), q.get("question_id"), fid))
    who = str(answer.get("answered_by") or "")
    # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Claudette Dubois"
    # passes while "Claude Code" refuses
    if not who.strip() or (any(t in who.lower() for t in MODEL_TOKENS) and _name_screen.matches(who, MODEL_TOKENS)):
        raise WorkbenchError("human answer has no genuine human answered_by (a model-authored answer is refused)")
    scope = str(answer.get("scope") or "")
    if fid not in scope:
        raise WorkbenchError("human answer scope does not name its finding %s (an answer may not be reassigned)" % fid)
    low = scope.lower()
    if any(p in low for p in OVERBROAD_PHRASES):
        raise WorkbenchError("human answer scope is over-broad (%r) — it may govern ONLY its named finding" % scope)
    if any(p in low for p in AUTHORITY_CLAIM_PHRASES):
        raise WorkbenchError("human answer may not confer operating/proof/write authority (scope=%r)" % scope)
    if f.get("human_answers"):
        raise WorkbenchError("finding %s already carries a human answer (append-only; a silent overwrite is refused)" % fid)

    recorded = {"answer_id": answer.get("answer_id", "HA1"), "finding_ref": fid,
                "question_ref": answer.get("question_ref"), "answered_by": who,
                "date": answer.get("date", date), "scope": scope, "answer": answer.get("answer"),
                "human_supplied": True, "notation": answer.get("notation", {})}
    f.setdefault("human_answers", []).append(recorded)          # append-only
    q["status"] = "answered"
    transition_finding(ledger, fid, "answered")

    # append (never overwrite) a passed_by_human decision to the shared human-decision trace
    path = sp(run, HUMAN_DECISION_TRACE)
    trace = load_yaml(path) if os.path.exists(path) else {"decisions": [],
             "note": "human-reserved answers: automation PREPARES the question; only a human FINALIZES. Append-only."}
    trace["decisions"].append({
        "decision_id": decision_id, "decision_type": decision_type,
        "prepared_evidence": "finding %s: %s; the run asked a targeted question and recorded a human answer "
                             "rather than fabricating one" % (fid, f.get("evidence")),
        "status": "passed_by_human", "decision_maker": who, "date": answer.get("date", date),
        "scope": scope, "answer": answer.get("answer"),
        "non_production_designation": "SYNTHETIC proof — no real course content is governed"})
    dump_yaml(trace, path)
    workspace["human_decision_trace_ref"] = HUMAN_DECISION_TRACE
    return recorded


# ============================ owner-scoped change batch =========================================
def create_change_batch(run, workspace, batch_id, selected_fids, ledger, target_refs, governed_by, date):
    """Build a one-owner change batch from the workspace's owner/surface/authorization and the CURRENT on-disk
    preimages of its declared targets. Every selected finding must be selectable (selected|answered)."""
    ws_auth = workspace.get("authorization") or {}
    ta = workspace.get("target_artifacts") or []
    owner_by_ref = {a["artifact_ref"]: a for a in ta}
    # every batch target must be a DECLARED workspace artifact (an undeclared target may not enter the batch),
    # and each resolves to exactly one owner (one-owner batch; never a cross-owner batch).
    undeclared = [r for r in target_refs if r not in owner_by_ref]
    if undeclared:
        raise WorkbenchError("change-batch target(s) not a declared workspace artifact: %s" % undeclared)
    lanes = {owner_by_ref[r]["owner"] for r in target_refs}
    if len(lanes) != 1:
        raise WorkbenchError("a change batch has exactly one owner; targets resolve to owners %s" % sorted(lanes))
    lane = lanes.pop()
    # The SURFACE comes from the declared target artifacts, exactly as the OWNER does — it is NOT derived
    # from the lane. Deriving it was only ever possible because a 1:1 lane->surface map existed, and that
    # map is what wrongly made "not student-facing" imply "assessment-owned" (docs/run-model.md section
    # 3a). Authoring owns both public course pages and private authoring support, so the lane cannot say
    # which. One batch carries one surface, mirroring the one-owner rule.
    surfaces = {owner_by_ref[r].get("surface") for r in target_refs}
    if len(surfaces) != 1 or None in surfaces:
        raise WorkbenchError("a change batch has exactly one target surface; targets resolve to %s "
                             "(a declared workspace artifact must name its surface)"
                             % sorted(str(x) for x in surfaces))
    surface = surfaces.pop()
    if not pe.lane_may_target(lane, surface):
        raise WorkbenchError("owner %r may not target surface %r" % (lane, surface))
    for fid in selected_fids:
        f = get_finding(ledger, fid)
        if f.get("disposition") not in SELECTABLE_FOR_REPAIR:
            raise WorkbenchError("finding %s is not selectable for repair (disposition=%s)" % (fid, f.get("disposition")))
    manifest = []
    for ref in target_refs:
        full = artifact_full(run, ref)
        b = pe.read_bytes(full)
        # stamp each entry's owner from the workspace so the owner-scope guard's cross-owner clause is active.
        manifest.append({"target_file": ref, "preimage_hash": pe.sha256_bytes(b), "size": len(b), "owner": lane})
    batch = {"batch_id": batch_id, "workspace_ref": workspace["workspace_id"], "ledger_ref": ledger["ledger_id"],
             "selected_fixes": list(selected_fids), "owner_lane": lane, "target_surface": surface,
             "authorization": {"value": ws_auth.get("value"), "granted_by": ws_auth.get("granted_by"),
                               "date": ws_auth.get("date", date)},
             "baseline_manifest": manifest, "governed_by": governed_by, "lifecycle": "drafted"}
    grant = ws_auth.get("private_content_grant_ref")
    if lane == "assessment_production" and grant:
        batch["authorization"]["private_content_grant_ref"] = grant
    return batch


def preview_change_batch(batch, previews):
    """Attach a preview per declared target (a diff for text/code, a described change for rendered/binary).
    A preview is REQUIRED before authorize/apply."""
    declared = {e["target_file"] for e in batch["baseline_manifest"]}
    covered = {p["target_file"] for p in previews}
    if declared - covered:
        raise WorkbenchError("no preview for target(s): %s" % sorted(declared - covered))
    batch["preview"] = previews
    batch["lifecycle"] = "previewed"
    return batch


# ============================ preview-digest binding + batch coherence ==========================
# The canonical, deterministic identifier of the EXACT previewed change an approval binds to. Proof-neutral:
# the caller supplies the authorization-bearing field mapping (operation id, artifact-root identity, canonical
# targets, owner lane, target surface, ceiling, finding refs, pre/post hashes, transform kind+payload, required
# checks, line-ending policy); this owns ONLY the canonicalization + hash. A digest mismatch at apply means the
# preview was altered after approval (or an approval was issued for a different preview) -> fail closed.
def canonical_digest(fields):
    """SHA-256 over a deterministic JSON canonicalization (sorted keys, no whitespace) of the supplied
    authorization-bearing fields. Lists keep order (a transform payload is order-significant)."""
    payload = json.dumps(fields, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)
    return pe.sha256_bytes(payload.encode("utf-8"))


# One approval covers a batch only when every change shares a compatible lane / surface / ceiling /
# private-content posture / commit-publication boundary / substantive risk category. Differing on ANY axis
# splits into separate single-authorization batches (never one heterogeneous approval). enforce_owner_scope
# already fails closed on a mixed owner/surface MANIFEST; this predicate is the reusable authorization-layer
# rule adding the ceiling / posture / boundary / risk axes. Structural rule, not an optimizer.
COHERENCE_AXES = ("owner_lane", "target_surface", "authorization_ceiling",
                  "private_content_posture", "commit_boundary", "risk_category")


def change_batch_coherent(descriptors):
    """Return (ok, reason) for whether a set of change descriptors may share ONE authorization. Empty -> not
    coherent. Any axis with more than one distinct value -> not coherent (must be split)."""
    if not descriptors:
        return False, "empty batch (no change descriptors to authorize)"
    for axis in COHERENCE_AXES:
        vals = sorted({str(d.get(axis)) for d in descriptors})
        if len(vals) != 1:
            return False, ("batch is not coherent on %s: mixes %s — split into single-authorization batches"
                           % (axis, vals))
    return True, "coherent: one owner_lane/target_surface/ceiling/private-posture/commit-boundary/risk-category"


def validate_batch(root, batch):
    """Validate authorization, owner, surface, manifest, and baseline: owner-scope + hash-gating (delegates to
    the shared polish_engine guards, which fail closed on a bad lane/surface/authorization, a cross-owner or
    private-on-authoring target, a missing/stale preimage, or an empty manifest)."""
    pe.enforce_owner_scope(batch)
    pe.verify_preimages(root, batch)
    return True


def owner_scope_ok(batch):
    """Re-assert ONLY a batch's owner-scope / surface / boundary (NOT its preimages) — for a POST-apply recheck,
    where the preimage has legitimately changed. Returns True/False; the runtime owns this guard so adapters need
    not reach into the raw engine."""
    try:
        pe.enforce_owner_scope(batch)
        return True
    except pe.PolishError:
        return False


def _preimage_dir(run, batch_id):
    return sp(run, "preimages", batch_id)


def _mangle(target_file):
    # collision-free preimage filename: two distinct target paths never map to the same on-disk preimage
    # (a plain separator-substitution could collide "a/b" with a literal "a__b").
    return pe.sha256_bytes(target_file.replace("\\", "/").encode("utf-8")) + ".pre"


def apply_change_batch(run, root, batch, transform, date):
    """Validate, persist each target's preimage to DISK (so rollback never depends on process memory), then
    perform the enforced, owner-scoped, hash-gated write. transform(target_file, preimage_bytes)->bytes."""
    validate_batch(root, batch)
    pdir = _preimage_dir(run, batch["batch_id"])
    os.makedirs(pdir, exist_ok=True)
    for e in batch["baseline_manifest"]:
        pe.write_bytes(os.path.join(pdir, _mangle(e["target_file"])), pe.read_bytes(os.path.join(root, e["target_file"])))
    ar = pe.apply_batch(root, batch, transform)   # REAL write, enforced + hash-gated
    batch["lifecycle"] = "applied"
    batch["application_result"] = {"applied_at": date, "files_written": ar["files_written"], "stale": False}
    return ar


def record_rechecks(batch, recheck_result, conformance_evidence_ref, run_report_ref=None):
    """Record the focused rechecks (only the checks the change could affect + the boundary guard). Automation
    may assert only an automated-permitted gate_status here; a human-reserved certification is refused."""
    for rr in recheck_result:
        if rr.get("gate_status") not in AUTOMATED_GATE:
            raise WorkbenchError("recheck gate_status %r is not automation-permitted (a human-reserved "
                                 "certification may not be claimed)" % rr.get("gate_status"))
    batch["recheck_result"] = recheck_result
    batch["conformance_evidence_ref"] = conformance_evidence_ref
    if run_report_ref:
        batch["run_report_ref"] = run_report_ref
    batch["lifecycle"] = "rechecked"
    return batch


def load_disk_preimages(run, batch):
    """Reconstruct the saved preimages for a batch from DISK (never from process memory)."""
    pdir = _preimage_dir(run, batch["batch_id"])
    saved = {}
    for e in batch["baseline_manifest"]:
        p = os.path.join(pdir, _mangle(e["target_file"]))
        if not os.path.exists(p):
            raise WorkbenchError("no on-disk preimage for %s — cannot produce rollback evidence from disk" % e["target_file"])
        saved[e["target_file"]] = pe.read_bytes(p)
    return saved


def rollback_change_batch(run, root, batch):
    """Bounded, EXACT rollback from the DISK-persisted preimages (inverse patch over this batch's own targets
    only; never a repository-wide reset). Verifies each restored file byte-for-byte against its recorded
    preimage_hash. Records exercised rollback evidence."""
    restored = pe.rollback_batch(root, batch, load_disk_preimages(run, batch))
    batch["lifecycle"] = "rolled_back"
    batch["rollback_info"] = {"method": "inverse_patch", "restores": restored,
                              "verifies_against": "recorded per-file preimage_hash (byte-for-byte)",
                              "note": "bounded to the batch's own target files; restored from on-disk preimages; "
                                      "never a repository-wide reset", "exercised": True}
    return restored


def rollback_and_reconcile(run, root, batch, reason=None):
    """A COMPLETE explicit rollback (for an operator-requested reversal of an applied+left-applied repair):
    the bounded byte-exact restore PLUS reconciling the durable ledger + baseline so nothing is left claiming a
    standing repair that has been reverted. Every finding whose applied batch is THIS one and which is resolved
    is returned to `deferred` (re-selectable, retaining its change-batch + recheck evidence), and the repaired
    baseline is cleared. This is the workbench's rollback lifecycle — callers delegate to it, never re-implement it."""
    restored = rollback_change_batch(run, root, batch)         # restore + batch lifecycle rolled_back + rollback_info
    bid = batch["batch_id"]
    led = load_ledger(run)
    for f in led.get("findings", []):
        if bid in (f.get("change_batch_refs") or []) and f.get("disposition") == "resolved":
            f["disposition"] = "deferred"
            f["disposition_reason"] = reason or ("repair (batch %s) reversed by an explicit rollback; re-selectable, "
                                                 "retaining its change-batch + recheck evidence" % bid)
    save_ledger(run, led)
    bl = load_baseline(run)
    bl["repaired_hash"] = None
    save_baseline(run, bl)
    return restored


def mark_rollback_available(batch):
    """Record that a bounded byte-exact rollback is AVAILABLE but intentionally NOT exercised (the scenario
    leaves the repair applied by design). The on-disk preimages remain, so rollback stays reconstructable."""
    batch["rollback_info"] = {"method": "inverse_patch",
                              "restores": [e["target_file"] for e in batch["baseline_manifest"]],
                              "verifies_against": "recorded per-file preimage_hash (byte-for-byte)",
                              "note": "bounded to the batch's own target files; a byte-exact reversal from the "
                                      "on-disk preimages is AVAILABLE but NOT exercised; never a repository-wide reset",
                              "exercised": False}
    return batch


def save_change_batch(run, batch):
    dump_yaml(batch, sp(run, CHANGE_BATCH))


# ============================ traces + run report (reused shapes) ================================
def build_check_result_trace(entries, note):
    return {"trace": entries, "note": note}


def save_check_result_trace(run, trace):
    dump_yaml(trace, sp(run, CHECK_RESULT_TRACE))


HUMAN_DECISION_STATUS = {"ready_for_human_review", "passed_by_human", "blocked", "deferred_with_reason"}


def build_human_decision_trace(decisions, note):
    """Assemble + validate the shared human-decision trace from caller-supplied decision data. Automation may
    PREPARE evidence (ready_for_human_review) but never certify a human-reserved decision; a passed_by_human
    entry REQUIRES a decision_maker. The runtime owns this trace assembly; the caller supplies which decisions
    are prepared for THIS operation."""
    for d in decisions:
        if not d.get("decision_id") or not d.get("decision_type") or not d.get("prepared_evidence"):
            raise WorkbenchError("human-decision entry missing decision_id/decision_type/prepared_evidence")
        if d.get("status") not in HUMAN_DECISION_STATUS:
            raise WorkbenchError("human-decision entry %s has invalid status %r" % (d.get("decision_id"), d.get("status")))
        if d.get("status") == "passed_by_human" and not d.get("decision_maker"):
            raise WorkbenchError("passed_by_human decision %s has no decision_maker" % d.get("decision_id"))
    return {"decisions": decisions, "note": note}


def save_human_decision_trace(run, trace):
    dump_yaml(trace, sp(run, HUMAN_DECISION_TRACE))


def check_manifest_targets(batch, written_paths):
    """Refuse a write target outside the batch's declared manifest (delegates to the shared engine guard)."""
    return pe.check_targets_in_manifest(batch, written_paths)


REPORT_SECTIONS = ("Run identity", "Changed files", "Unresolved issues", "Warnings", "Gates",
                   "Human-reserved decisions")


def assemble_run_report(title, sections):
    """Assemble the honest six-section run report (contract:run_report) — the runtime OWNS the separated
    skeleton (each required section present exactly once); the caller supplies each section's body prose. A
    missing section fails closed here rather than at the downstream structural check."""
    missing = [s for s in REPORT_SECTIONS if s not in sections]
    if missing:
        raise WorkbenchError("run report missing required section(s): %s" % missing)
    out = ["# %s\n" % title]
    for s in REPORT_SECTIONS:
        out.append("## %s\n\n%s\n" % (s, sections[s].rstrip("\n")))
    return "\n".join(out) + "\n"


def save_run_report(run, text):
    write_text(sp(run, RUN_REPORT), text)


# ============================ resume + reinspect + coherence ====================================
def resume(run, root, selection_relpath=None, verify=None):
    """Resume ENTIRELY from durable state: reconstruct workspace/ledger/baseline from disk, optionally
    re-resolve + verify the persisted plan is not stale, and optionally verify the artifact baseline is
    unchanged. Returns the reconstructed records."""
    records = open_workspace(run)
    if selection_relpath is not None:
        scs, plan, expectation, tp_path = reresolve_and_verify(run, root, selection_relpath)
        records.update({"selected_control_set": scs, "resolved_run_plan": plan,
                        "expectation": expectation, "template_profile_path": tp_path})
    if verify is not None:
        verify_artifact_baseline(run, records["baseline"], verify)
    return records


def verify_coherence(run):
    """Cross-record coherence over the durable state (evidence, not certification). Returns a list of problems;
    an empty list means the resumed workbench + ledger are coherent. Enforces the obligation set:

      * no original finding disappeared, and none lost its evidence;
      * every disposition is a legal lifecycle state; a resolved finding points to its applied batch + recheck
        (an interpretive one also to a human answer); a deferred finding remains resumable (carries a reason);
      * the current artifact baseline agrees with the last applied batch (repaired) or discovery;
      * a resolved finding's change_batch ref matches the persisted change batch id (baseline agrees with the
        last applied batch);
      * every recorded human answer stays scoped + human-supplied (not reassigned/broadened);
      * a passed_by_human decision names a decision_maker (no fabricated human verdict);
      * the append-only session log is contiguous and non-empty."""
    problems = []
    ws = load_workspace(run)
    led = load_ledger(run)
    baseline = load_baseline(run)
    findings = {f["finding_id"]: f for f in led.get("findings", [])}

    original = set(led.get("original_finding_ids") or [])
    lost = original - set(findings)
    if lost:
        problems.append("original finding(s) disappeared from the ledger: %s" % sorted(lost))

    batch = None
    if os.path.exists(sp(run, CHANGE_BATCH)):
        batch = load_yaml(sp(run, CHANGE_BATCH))
    applied_batch_id = batch.get("batch_id") if batch else None

    for fid, f in findings.items():
        disp = f.get("disposition")
        if disp not in LEGAL_TRANSITIONS:
            problems.append("finding %s has an invalid disposition %r" % (fid, disp))
        if not str(f.get("evidence") or "").strip():
            problems.append("finding %s lost its evidence" % fid)
        if disp in NEED_REASON and not f.get("disposition_reason"):
            problems.append("finding %s (%s) lost its disposition_reason (not resumable)" % (fid, disp))
        if disp == "resolved":
            if not f.get("change_batch_refs"):
                problems.append("resolved finding %s has no applied change batch" % fid)
            elif applied_batch_id and applied_batch_id not in f["change_batch_refs"]:
                problems.append("resolved finding %s does not point to the applied batch %s" % (fid, applied_batch_id))
            # a resolved finding whose applied batch was rolled back is INCOHERENT (its repair has been reverted)
            if batch and applied_batch_id in (f.get("change_batch_refs") or []) and batch.get("lifecycle") == "rolled_back":
                problems.append("resolved finding %s references a rolled-back batch (its repair was reverted)" % fid)
            if not f.get("recheck_history"):
                problems.append("resolved finding %s has no recheck evidence" % fid)
            if f.get("finding_class") == "interpretive" and not f.get("human_answers"):
                problems.append("interpretive finding %s resolved without a recorded human answer" % fid)
            # a persisted recheck may not claim a human-reserved certification (automation never certifies)
            for rc in (f.get("recheck_history") or []):
                if rc.get("gate_status") not in AUTOMATED_GATE:
                    problems.append("finding %s recheck claims a non-automated gate_status %r" % (fid, rc.get("gate_status")))
        for ha in (f.get("human_answers") or []):
            scope = str(ha.get("scope") or "")
            if not ha.get("human_supplied"):
                problems.append("finding %s carries an answer not marked human-supplied" % fid)
            if fid not in scope:
                problems.append("finding %s answer scope does not name it (reassigned)" % fid)
            if any(p in scope.lower() for p in OVERBROAD_PHRASES):
                problems.append("finding %s answer scope is over-broad" % fid)
            # a persisted answer may not confer operating/proof/write authority, nor be a model-authored verdict
            if any(p in scope.lower() for p in AUTHORITY_CLAIM_PHRASES):
                problems.append("finding %s answer scope claims broader operating/proof/write authority" % fid)
            if any(t in str(ha.get("answered_by") or "").lower() for t in MODEL_TOKENS) \
                    and _name_screen.matches(ha.get("answered_by"), MODEL_TOKENS):
                problems.append("finding %s answer answered_by is a model-authored verdict, not human-supplied" % fid)

    which = "repaired" if baseline.get("repaired_hash") else "discovery"
    try:
        verify_artifact_baseline(run, baseline, which)
    except WorkbenchError as e:
        problems.append(str(e))

    # the current baseline must agree with the LAST applied batch: the repaired baseline hash is one of the
    # applied batch's recorded postimage hashes (a tampered repaired_hash or postimage fails closed here).
    if baseline.get("repaired_hash") and batch:
        posts = {fw.get("postimage_hash") for fw in ((batch.get("application_result") or {}).get("files_written") or [])}
        if posts and baseline["repaired_hash"] not in posts:
            problems.append("repaired baseline hash does not match the last applied batch's postimage(s)")

    if os.path.exists(sp(run, HUMAN_DECISION_TRACE)):
        for d in load_yaml(sp(run, HUMAN_DECISION_TRACE)).get("decisions", []):
            if d.get("status") == "passed_by_human":
                dm = str(d.get("decision_maker") or "")
                if not dm.strip():
                    problems.append("a passed_by_human decision has no decision_maker (fabricated human verdict)")
                elif any(t in dm.lower() for t in MODEL_TOKENS) and _name_screen.matches(dm, MODEL_TOKENS):
                    problems.append("a passed_by_human decision_maker is a model, not a human")

    log = load_yaml(sp(run, SESSION_LOG)) if os.path.exists(sp(run, SESSION_LOG)) else {"sessions": []}
    sessions = log.get("sessions", [])
    if not sessions:
        problems.append("empty session log (no durable process history)")
    for i, s in enumerate(sessions, 1):
        if s.get("session") != i:
            problems.append("session log is not append-only/contiguous at position %d" % i)
    return problems


# ============================ code-purity evidence (adversarial structure) ======================
FORBIDDEN_RUNTIME_TOKENS = (
    # scenario ids / paths that must never be hard-coded into the generic runtime
    "public_course_repair", "polish_discovery_resumption", "examples/polish_proofs", "week01",
    # scenario finding/workspace/ledger/batch ids
    "F1", "F2", "F3", "W1", "W2", "W3", "L1", "L2", "L3", "B1", "B2", "B3",
    # scenario domain terminology + expected answer text (Proofs 1/3 + Proof 2)
    "S.E.", "SEM", "se(x-bar)", "standard error", "\\bar X", "\\sigma/\\sqrt", "Worked Example",
    "ap_polish_proof_2", "assessment_review", "SENTRLABEL", "SENTRAREA", "responsearea", "SENTPHEAD",
)
DRIVER_BYPASS_TOKENS = (
    # a driver/adapter must not reach past the runtime into the raw engine's apply/rollback/owner-scope —
    # those are the runtime's validated responsibility.
    "pe.apply_batch", "pe.rollback_batch", "pe.enforce_owner_scope", "pe.verify_preimages",
    "polish_engine.apply_batch", "polish_engine.rollback_batch",
)
# a hand-ASSIGNMENT of a finding disposition (bypassing transition_finding) — matches `["disposition"] =` but
# NOT the comparison `["disposition"] ==` (reading a disposition for a check is legitimate).
_DISPOSITION_ASSIGN = re.compile(r"\[[\"']disposition[\"']\]\s*=(?!=)")


def runtime_purity_problems(runtime_path=None):
    """A generic runtime that hard-codes a proof id, path, finding id, domain term, or expected answer is a
    defect. Returns the forbidden tokens found in the runtime source (empty = pure). The tokens are matched in
    THIS module's own token list literal too, so the check ignores its own definition block."""
    path = runtime_path or os.path.abspath(__file__)
    text = read_text(path)
    # ignore this module's own definition of the token tuples (between the sentinels) so the literals here
    # are not self-flagged; scan only the executable body.
    start = text.find("FORBIDDEN_RUNTIME_TOKENS")
    end = text.find("def runtime_purity_problems")
    scan = text[:start] + text[end:] if (start != -1 and end != -1) else text
    return [t for t in FORBIDDEN_RUNTIME_TOKENS if t in scan]


def driver_bypass_problems(driver_path):
    """A thin driver/adapter/interface must route lifecycle/authorization/application/rollback through the
    runtime, not the raw engine or a hand-mutation of disposition. Returns the bypasses found (empty = compliant)."""
    text = read_text(driver_path)
    hits = [t for t in DRIVER_BYPASS_TOKENS if t in text]
    if _DISPOSITION_ASSIGN.search(text):
        hits.append('hand-mutation: ["disposition"] = (use transition_finding)')
    return hits
