#!/usr/bin/env python3
"""curriculum-agent-v3 — REINSPECTION: carry a superseded read-only inspection forward under current controls.

    historical operation (preserved, untouched)
        -> classify its persisted plan            (polish_supersession)
        -> [only if SUPERSEDED] mint a NEW operation identity
        -> open it through the ORDINARY current path for its own entry type
        -> re-establish the LIVE artifact basis and run the ORDINARY analyzer
        -> carry prior human decisions ONLY where their complete authority basis still holds
        -> write the durable linkage record and the ordinary run report

This module is a thin driver. It re-implements no analyzer, no evaluation, no reporting, and no legacy
reader: a reinspection is the operation's own current entry type, opened from the operation's own spec, so
whatever the current analyzer does is what a reinspection does. There is deliberately no "legacy checker" —
one would be a second engine whose answers could differ from the real one, which is the failure this
harness exists to refuse.

What it does NOT do, by construction:

  * it never resolves, revives, or executes a superseded control — the historical pins are read as evidence
    and the new operation is resolved entirely from the current canonical records;
  * it never writes into the historical run directory, and it proves that with a before/after digest over
    every byte of it;
  * it never repins or edits a historical plan, ledger, receipt, decision, or closure;
  * it inherits no authorization — the new operation's authorization is re-read from the operation spec
    through the ordinary path, and the historical grant is recorded as history;
  * it adds no owner lane, no proof, and no top-level lifecycle verb: a reinspection is a bounded form of
    INSPECT over a new operation identity (docs/polish-model.md §11), and the entry types it can carry
    forward are exactly the two read-only ones that already exist.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_curriculum_sweep as cs  # noqa: E402
import polish_format_consistency as fc  # noqa: E402
import polish_profile_eval as pev  # noqa: E402
import polish_supersession as sup  # noqa: E402
import polish_workbench as wb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RUN_SUFFIX = "_r%d"


class ReinspectError(Exception):
    """Any fail-closed refusal to carry a historical operation forward."""


# The entry types a reinspection may carry forward. This is a dict defined HERE, in code — not a loader,
# a path, an entry point, or a hook — for the same reason `polish_closure.TRUSTED_CHECKS` is: durable
# state, an operation spec, or a course file must have nothing to point at. An entry type absent from this
# dict is UNSUPPORTED and is refused, never improvised.
#
# Both entries are read-only inspections. A write-capable operation is deliberately not carried forward:
# its authorization is preview-bound to an exact change set, and re-establishing a live artifact basis
# under it would be inheriting a write approval given for bytes that no longer exist.
ADAPTERS = {
    fc.ENTRY_TYPE: {
        "cls": fc.FormatConsistencyOperation,
        "error": fc.FormatConsistencyError,
        "analyze": lambda op, run: op.inspect(run),
        "title": "read-only format and course consistency inspection",
        "has_profile_decisions": True,
    },
    cs.ENTRY_TYPE: {
        "cls": cs.CurriculumSweepOperation,
        "error": cs.CurriculumSweepError,
        "analyze": lambda op, run: op.run_sweep(run),
        "title": "read-only curriculum sweep",
        "has_profile_decisions": False,
    },
}


def adapter_for(entry_type):
    spec = ADAPTERS.get(str(entry_type or ""))
    if spec is None:
        raise ReinspectError(
            "entry type %r has no reinspection path. Only a READ-ONLY inspection is carried forward "
            "(%s); a write-capable operation's authorization is bound to an exact previewed change set "
            "and may not be re-established against a live artifact basis that has moved."
            % (entry_type, ", ".join(sorted(ADAPTERS))))
    return spec


# ============================ historical reading (read-only) ====================================
def open_historical(historical_run, root=ROOT):
    """Reconstruct the historical operation's adapter WITHOUT verifying or persisting its plan.

    `from_workspace` deliberately does not re-resolve — it is the one constructor that can look at a
    superseded operation without tripping the drift guard, which is exactly what classification needs.
    """
    if not os.path.isdir(historical_run) or not os.path.exists(wb.sp(historical_run, wb.WORKSPACE)):
        raise ReinspectError("no Polish workspace at %s" % historical_run)
    ws = wb.load_workspace(historical_run)
    entry_type = ws.get("entry_type")
    spec = adapter_for(entry_type)
    try:
        op = spec["cls"].from_workspace(historical_run, root)
    except spec["error"] as e:
        raise ReinspectError("the historical operation at %s cannot be read: %s" % (historical_run, e))
    return ws, op, spec


def classify(historical_run, root=ROOT):
    """Classify one historical run's persisted plan. Read-only; resolves nothing at a historical version."""
    ws, op, _spec = open_historical(historical_run, root)
    result = sup.classify_plan(historical_run, root, op.selection)
    result["entry_type"] = ws.get("entry_type")
    result["operation_id"] = op.op_id
    result["workspace_id"] = ws.get("workspace_id")
    return result


def _generation_of(ws):
    ident = ws.get("operation_identity") or {}
    try:
        return int(ident.get("generation") or 1)
    except (TypeError, ValueError):
        return 1


def _base_operation_id(ws, op):
    ident = ws.get("operation_identity") or {}
    return str(ident.get("base_operation_id") or op.spec.get("operation_id") or op.op_id)


def next_identity(historical_run, root=ROOT):
    """The NEW internal operation identity a reinspection would mint, and where it would live.

    Deterministic and derived, never typed by a human: a user who asks to inspect again should not have to
    know, invent, or repeat an operation id. Generations chain (an original is generation 1), so a
    repeated reinspection continues from the latest generation rather than colliding with it.
    """
    ws, op, spec = open_historical(historical_run, root)
    gen = _generation_of(ws) + 1
    base = _base_operation_id(ws, op)
    # Kept in the caller's own separator style rather than normpath'd: a run path is written into the
    # durable link and the named index, and mixing separators there would make one record's paths compare
    # unequal to another's on a platform that did not produce them.
    new_run = _posix(historical_run) + (RUN_SUFFIX % gen)
    op_id = "%s%s" % (base, RUN_SUFFIX % gen)
    return {
        "operation_id": op_id,
        "workspace_id": "%s-workspace" % op_id,
        "ledger_id": "%s-ledger" % op_id,
        "generation": gen,
        "base_operation_id": base,
        "reinspection_of": _posix(historical_run),
        "entry_type": ws.get("entry_type"),
        "new_run": new_run,
        "adapter_title": spec["title"],
    }


# ============================ profile / course pins for the carry decision =======================
def _profile_pin(op):
    """The profile identity a Course Review's decisions bind to, plus the record's own artifact digest.

    Binding only the id and the pinned version cannot notice that the canonical record itself moved under
    an unchanged pin — the same reason the sweep's cache basis carries `profile_artifact_digest`.
    """
    if not hasattr(op, "profile_ref"):
        return {}
    try:
        _scs, _plan, profile, tp_path = wb.reresolve_and_verify(op.run, op.root, op.selection,
                                                                template_kind=fc.TEMPLATE_KIND)
    except (wb.WorkbenchError, Exception):                              # noqa: BLE001
        return {"ref": op.profile_ref, "version": None, "artifact_digest": None,
                "note": "the historical profile pin could not be re-read under the current plan"}
    import polish_engine as pe
    full = os.path.join(op.root, tp_path)
    return {"ref": pev.profile_id(profile), "version": profile.get("version"),
            "artifact_digest": pe.sha256_bytes(pe.read_bytes(full)), "canonical_path": tp_path,
            "record": profile}


def _historical_profile_pin(historical_scs, historical_plan, op):
    """The profile pin as the HISTORICAL operation recorded it — read from its own persisted plan.

    Nothing is resolved here. A historical template-profile version is a fact the earlier run wrote down,
    and reading it is reading evidence; resolving it would be running under a superseded pin.
    """
    for t in (historical_plan.get("template_profiles") or []):
        if t.get("template_kind") == fc.TEMPLATE_KIND or t.get("ref") == getattr(op, "profile_ref", None):
            return {"ref": t.get("ref"), "version": t.get("resolved_version"),
                    "artifact_digest": None, "canonical_path": t.get("canonical_path")}
    return {}


# ============================ the reinspection ===================================================
def reinspect(historical_run, root=ROOT, date=None, state_root=None, new_run=None):
    """Carry ONE superseded read-only inspection forward. Returns a result record.

    Fails closed unless the historical plan classifies as SUPERSEDED: a malformed, tampered, or otherwise
    unsupported workspace is not a historical inspection, and carrying one forward would launder damaged
    state into a fresh operation wearing the current controls' authority.
    """
    ws_hist, op_hist, spec = open_historical(historical_run, root)
    classification = sup.classify_plan(historical_run, root, op_hist.selection)
    state = classification.get("state")
    if state == sup.PLAN_CURRENT:
        raise ReinspectError(
            "this operation's plan is current — there is nothing to carry forward. Resume it normally; a "
            "reinspection exists for an operation whose governing controls have moved.")
    if state != sup.PLAN_SUPERSEDED:
        raise ReinspectError(
            "refusing to reinspect: this workspace classifies as %s, not as a historically valid "
            "superseded inspection. %s" % (state, " ".join(classification.get("reasons") or [])))

    ident = next_identity(historical_run, root)
    target = new_run or ident["new_run"]
    if os.path.exists(target):
        existing = ""
        if os.path.exists(wb.sp(target, sup.LINK_FILE)):
            existing = (" It already carries a reinspection link; open %s instead." % target)
        raise ReinspectError("a generation-%d reinspection already exists at %s.%s"
                             % (ident["generation"], target, existing))

    # The link index is verified BEFORE any work begins, not after. Appending is the last step, so a
    # broken index discovered there would leave a half-finished reinspection on disk that nothing links
    # to — refusing up front costs nothing and leaves the tree exactly as it was.
    index_root = state_root or _state_root_of(historical_run)
    idx_probs = sup.index_problems(sup.load_index(index_root))
    if idx_probs:
        raise ReinspectError("the reinspection index at %s does not verify, so a new linkage could not be "
                             "recorded: %s" % (index_root, "; ".join(idx_probs[:3])))

    # Whole-directory before/after evidence. "We intended not to write" and "we did not write" are
    # different claims, and only the second is evidence.
    before = sup.directory_digest(historical_run)
    hist_ledger = wb.load_ledger(historical_run)
    hist_scs = classification["persisted_scs"]
    hist_plan = classification["persisted_plan"]
    hist_outcome = sup.outcome_snapshot(historical_run)
    hist_evidence = sup.evidence_digest(historical_run)
    hist_auth = dict(ws_hist.get("authorization") or {})

    identity = {k: ident[k] for k in ("operation_id", "workspace_id", "ledger_id", "generation",
                                      "base_operation_id", "reinspection_of")}
    spec_ref = ws_hist.get("operation_spec_ref")
    spec_path = spec_ref if os.path.isabs(str(spec_ref)) else os.path.join(root, str(spec_ref))

    # THE ORDINARY CURRENT PATH. `open` resolves the operation from the current canonical records and the
    # current registry, pins the current controls and profiles, and stages from the live artifact root —
    # exactly as a first-time open would. There is no legacy mode and no historical resolution.
    try:
        op_new = spec["cls"].open(target, root, spec_path, identity=identity)
        spec["analyze"](op_new, target)
    except spec["error"] as e:
        raise ReinspectError("the reinspection could not be opened or run under the current controls: %s" % e)

    cur_scs = classification["current_scs"]
    carry_rows, replayed = [], []
    if spec["has_profile_decisions"]:
        cur_pin = _profile_pin(op_new)
        hist_pin = _historical_profile_pin(hist_scs, hist_plan, op_hist)
        cur_ledger = wb.load_ledger(target)
        cur_ids = [f.get("finding_id") for f in (cur_ledger.get("findings") or [])]
        carry_rows = sup.decision_carry(
            hist_ledger, hist_scs, cur_scs, hist_pin, cur_pin,
            getattr(op_hist, "course_identity", None), getattr(op_new, "course_identity", None),
            current_profile=cur_pin.get("record"), current_finding_ids=cur_ids)
        # A carried decision re-enters through the ORDINARY human-answer route, which re-verifies the
        # human, the open question, the scope, and the append-only rule. Nothing is written straight into
        # the new ledger, so a carried answer is held to exactly the standard a fresh one is.
        for row in carry_rows:
            answer = sup.carryable_answer(row, hist_ledger)
            if not answer:
                continue
            rec = wb.open_workspace(target)
            did, dtype = op_new.answer_decision
            try:
                wb.record_human_answer(target, rec["workspace"], rec["ledger"], answer, op_new.date,
                                       did, dtype)
            except wb.WorkbenchError as e:
                # The ordinary route refused the replay — most often because the current inspection did
                # not re-ask that question, so there is nothing open for the answer to attach to. That is
                # a fact about the new inspection, not a licence to write the answer in by another route:
                # the row is DEMOTED to historical context with the refusal as its reason.
                row["carried_as"] = sup.CARRY_HISTORICAL_CONTEXT
                row["reopened"] = True
                row["basis_failures"] = list(row.get("basis_failures") or []) + [
                    "the current inspection would not accept the earlier answer through the ordinary "
                    "human-answer route (%s)" % e]
                continue
            wb.save_ledger(target, rec["ledger"])
            wb.save_workspace(target, rec["workspace"])
            replayed.append(row["finding_ref"])
        if replayed:
            # Re-run the ordinary analyzer so the carried decision actually grounds what it grounds. This
            # is the same open -> inspect -> answer -> inspect sequence an operator drives by hand.
            spec["analyze"](op_new, target)

    cur_outcome = sup.outcome_snapshot(target)
    artifact_basis = _artifact_basis(historical_run, target, op_new)
    link = sup.build_link(
        historical={
            "run": _posix(historical_run), "operation_id": op_hist.op_id,
            "workspace_id": ws_hist.get("workspace_id"), "entry_type": ws_hist.get("entry_type"),
            "operation_spec_ref": spec_ref,
            "generation": _generation_of(ws_hist),
            "authorization_recorded": hist_auth,
            "pins": sup._pins_of(hist_scs, hist_plan),
            "evidence_digest": hist_evidence,
            "outcome": hist_outcome,
            "note": ("recorded as HISTORY. The authorization above authorized the earlier operation; the "
                     "reinspection rests on the authorization its own spec supplies, re-read now."),
        },
        current={
            "run": _posix(target), "operation_id": op_new.op_id, "workspace_id": op_new.workspace_id,
            "entry_type": op_new.entry_type, "operation_spec_ref": spec_ref,
            "generation": ident["generation"],
            "pins": sup._pins_of(cur_scs, classification["current_plan"]),
            "outcome": cur_outcome,
        },
        classification=classification, artifact_basis=artifact_basis, carry_rows=carry_rows,
        generation=ident["generation"],
        prev_link_digest=_prev_link_digest(historical_run),
        date=date)

    wb.dump_yaml(link, wb.sp(target, sup.LINK_FILE))
    ws_new = wb.load_workspace(target)
    ws_new["operation_identity"] = identity
    ws_new["reinspection_link_ref"] = sup.LINK_FILE
    ws_new["historical_run_ref"] = _posix(historical_run)
    ws_new["current_focus"] = (
        "%s under current controls, carrying forward the historical operation %s (generation %d)"
        % (ws_new.get("current_focus") or spec["title"], op_hist.op_id, ident["generation"]))
    wb.save_workspace(target, ws_new)

    link_ref = "%s/%s" % (_posix(target), sup.LINK_FILE)
    entry = sup.append_index(index_root, link, link_ref)

    op_new.report(target)
    wb.append_session(target, "reinspect",
                      "carried the superseded operation %s forward under current controls (generation %d)"
                      % (op_hist.op_id, ident["generation"]), op_new.date)

    after = sup.directory_digest(historical_run)
    drift = sorted(set(before) ^ set(after)) + sorted(r for r in before if before.get(r) != after.get(r))
    if drift:
        raise ReinspectError("the reinspection modified the HISTORICAL operation it was carrying forward "
                             "(this seam has no writer there — investigate): %s" % drift[:8])

    problems = sup.link_problems(link, root)
    if problems:
        raise ReinspectError("the linkage record this reinspection produced does not verify: %s"
                             % "; ".join(problems[:4]))

    return {
        "historical_run": _posix(historical_run), "historical_operation_id": op_hist.op_id,
        "new_run": _posix(target), "new_operation_id": op_new.op_id, "generation": ident["generation"],
        "entry_type": op_new.entry_type,
        "supersession": link["supersession"],
        "artifact_basis": artifact_basis,
        "decision_carry": carry_rows,
        "decisions_reopened": [r["finding_ref"] for r in carry_rows if r.get("reopened")],
        "decisions_carried_binding": replayed,
        "link": link, "link_ref": link_ref, "index_entry": entry,
        "historical_operation_untouched": True,
        "course_files_written": [],
        "contrast": sup.historical_contrast(link, root, current_run=target),
    }


def _posix(path):
    """One separator style for every path this seam writes into a durable record."""
    return str(path).replace("\\", "/").rstrip("/")


def _state_root_of(run):
    """Where the NAMED link index lives: the directory the run directories sit in."""
    return os.path.dirname(_posix(run)) or "."


def _prev_link_digest(historical_run):
    """A generation beyond the second chains to the link that produced the run being carried forward."""
    p = wb.sp(historical_run, sup.LINK_FILE)
    if not os.path.exists(p):
        return None
    return (wb.load_yaml(p) or {}).get("link_digest")


def _artifact_basis(historical_run, new_run, op_new):
    """Evidence that the LIVE artifact basis was re-established rather than inherited.

    The historical corpus digest is read from the earlier run's own baseline; the current one is what the
    ordinary analyzer just hashed off the live artifact root. Where they differ, the material genuinely
    moved between the two operations, and the reinspection is describing today's artifacts.
    """
    def _digest_of(run):
        try:
            bl = wb.load_baseline(run)
        except wb.WorkbenchError:
            return None, 0
        return bl.get("discovery_hash"), int(bl.get("corpus_size") or len(bl.get("artifacts") or []))

    h_digest, h_size = _digest_of(historical_run)
    c_digest, c_size = _digest_of(new_run)
    basis = {
        "re_established": True,
        "method": ("re-read from the live artifact root by the ordinary current analyzer at reinspection "
                   "time; nothing was carried over from the historical staging copy"),
        "historical_corpus_digest": h_digest, "historical_corpus_size": h_size,
        "current_corpus_digest": c_digest, "current_corpus_size": c_size,
        "artifacts_changed_since_historical": bool(h_digest and c_digest and h_digest != c_digest),
    }
    root_ref = getattr(op_new, "artifact_root", None)
    if root_ref:
        basis["artifact_root"] = root_ref
    reg = getattr(op_new, "registry_rel", None)
    if reg:
        basis["portfolio_registry"] = reg
    return basis


# ============================ what an ordinary interaction shows =================================
def offer_lines(historical_run, classification, root=ROOT):
    """The offer that follows the historical explanation. No operation id the user has to supply."""
    try:
        ident = next_identity(historical_run, root)
    except ReinspectError as e:
        return ["A reinspection is not available here: %s" % e]
    if os.path.exists(ident["new_run"]):
        return ["This operation has already been carried forward to %s (generation %d)."
                % (ident["new_run"], ident["generation"]),
                "Open that one to see the current reading; this one stays as history."]
    return [
        "Inspect again under the CURRENT controls?",
        "  This creates a NEW operation, pinned to today's controls, profiles, and registry inputs, and",
        "  re-reads the live course material. The earlier operation is left exactly as it is and is",
        "  linked from the new one. Any earlier human decision is carried only as historical context",
        "  unless its complete authority basis is still valid; otherwise the question is asked again.",
        "",
        "  run:  reinspect --state %s" % historical_run,
    ]


def main(argv):
    import argparse
    import json
    ap = argparse.ArgumentParser(description="Carry a superseded read-only Polish inspection forward.")
    ap.add_argument("--state", required=True, help="the historical run directory")
    ap.add_argument("--date", default=None)
    ap.add_argument("--classify-only", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        c = classify(a.state, ROOT)
        if a.classify_only:
            out = {k: c.get(k) for k in ("state", "reasons", "entry_type", "operation_id")}
        else:
            res = reinspect(a.state, ROOT, date=a.date)
            out = {k: res[k] for k in ("historical_run", "new_run", "new_operation_id", "generation",
                                       "decisions_reopened", "decisions_carried_binding")}
    except (ReinspectError, sup.SupersessionError, wb.WorkbenchError) as e:
        sys.stderr.write("FAIL-CLOSED: %s: %s\n" % (type(e).__name__, e))
        return 3
    print(json.dumps(out, indent=2, sort_keys=True, default=str) if a.json else out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
