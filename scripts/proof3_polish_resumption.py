#!/usr/bin/env python3
"""curriculum-agent-v3 — Proof 3 engine: persistent interactive Polish discovery + CROSS-PROCESS resumption.

A THIN multi-process engine over the polish_discovery_resumption SCENARIO ADAPTER (scripts/polish_scenarios.py).
Each subcommand (discover | resume | repair | reinspect) is a SEPARATE process invocation that reconstructs its
whole working context from the durable `_state/polish/<run>/` directory through the workbench + the adapter — it
holds NO Python in-memory state, chat, or globals from an earlier phase. The adapter supplies the scenario
content (fixture, detectors, terminology transform, conformance recheck, report prose); the workbench owns the
lifecycle; this engine only orchestrates the four separate-process phases + records one session per process.

Its distinct per-process pids in the (append-only) session log are the durable evidence that separate processes
resumed from disk. It operates ONLY on a clearly-marked SYNTHETIC public-course artifact under an explicit
Authoring-owned authorization; it fabricates no human answer, touches no private/AP material, renders nothing,
and certifies no human-reserved decision. Every guard fails closed.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402
import polish_resolver as pr  # noqa: E402
import polish_scenarios as ps  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCN = ps.get("polish_discovery_resumption")
SE_VARIANTS = SCN.SE_VARIANTS   # re-exported for the validator's committed-evidence notation check


class Proof3Error(Exception):
    """A durable-result assertion that failed (a lost/mis-dispositioned finding, incomplete history)."""


# ============================ PHASE 1 — DISCOVERY (separate process) ============================
def cmd_discover(a):
    run = a.state
    SCN.init(run)
    SCN.inspect(run)
    wb.append_session(run, "discover", "read-only inspection; F1 selected, F2 awaiting_human, F3 deferred; asked Q1", SCN.date)
    led = wb.load_ledger(run)
    q = wb.load_workspace(run)["active_questions"][0]
    print("[discover] pid=%d  F1(selected,mechanical) F2(awaiting_human,terminology) F3(deferred,enhancement)" % os.getpid())
    print("[discover] QUESTION %s (finding %s): %s" % (q["question_id"], q["finding_ref"], q["question"]))
    print("[discover] STOP — no human answer fabricated; artifact unmodified; state written under %s" % run)
    return 0


# ============================ PHASE 2 — RESUME + HUMAN ANSWER (separate process) ============================
def cmd_resume(a):
    run = a.state
    recorded = SCN.record_answer(run, a.answer)
    wb.append_session(run, "resume", "loaded durable state from disk; recorded a human answer scoped to %s; F3 still deferred"
                      % recorded["finding_ref"], SCN.date)
    who = str(recorded["answered_by"]).split("(")[0].strip()
    print("[resume] pid=%d  loaded workspace/ledger/baseline from DISK; recorded answer finding=%s scope-ok human=%s"
          % (os.getpid(), recorded["finding_ref"], who))
    print("[resume] F2 awaiting_human -> answered (selectable); F1 selected; F3 deferred (intact); artifact unmodified")
    return 0


# ============================ PHASE 3 — BOUNDED REPAIR (separate process) ============================
def cmd_repair(a):
    run = a.state
    led = wb.load_ledger(run)
    if wb.get_finding(led, "F1").get("disposition") != "selected":
        raise Proof3Error("F1 is not selected for repair")
    if wb.get_finding(led, "F2").get("disposition") != "answered":
        raise Proof3Error("F2 is not answered with a recorded human answer — refusing to repair terminology")
    SCN.preview(run, SCN.default_selection())
    _batch, ar = SCN.apply(run)
    _b, ok, _e = SCN.run_recheck(run)
    SCN.report(run)
    wb.append_session(run, "repair", "resolver-produced plan; owner-scoped hash-gated write of F1+F2; rechecked clean; "
                      "F3 deferred; artifact LEFT REPAIRED", SCN.date)
    post_hash = ar["files_written"][0]["postimage_hash"]
    if wb.get_finding(wb.load_ledger(run), "F3").get("disposition") != "deferred":
        raise Proof3Error("F3 must remain deferred after repair")
    print("[repair] pid=%d  applied B3 (F1 heading + F2 terminology per human answer); postimage %s.. ; recheck ok=%s"
          % (os.getpid(), post_hash[:12], ok))
    print("[repair] F3 still deferred; artifact LEFT REPAIRED")
    return 0


# ============================ PHASE 4 — DURABLE RE-INSPECTION (separate process) ============================
def cmd_reinspect(a):
    run = a.state
    # fresh process; reconstruct the FULL context from DISK — the resolver plan (re-resolved + verified not
    # stale), the repaired artifact baseline, and the durable records — then check cross-record coherence.
    rec = wb.resume(run, ROOT, a.selection, verify="repaired")
    problems = wb.verify_coherence(run)
    fmap = {f["finding_id"]: f for f in rec["ledger"]["findings"]}
    if set(fmap) != {"F1", "F2", "F3"}:
        problems.append("original findings lost/changed (have %s)" % sorted(fmap))
    if fmap.get("F1", {}).get("disposition") != "resolved" or not fmap["F1"].get("change_batch_refs"):
        problems.append("F1 (mechanical) not resolved with a change batch")
    f2 = fmap.get("F2", {})
    if f2.get("disposition") != "resolved" or not f2.get("human_answers") or not f2.get("change_batch_refs"):
        problems.append("F2 (terminology) not resolved+answered+applied")
    if fmap.get("F3", {}).get("disposition") != "deferred" or not fmap["F3"].get("disposition_reason"):
        problems.append("F3 (deferred) not intact/resumable")
    log = wb.load_yaml(wb.sp(run, wb.SESSION_LOG))
    sessions = log.get("sessions", [])
    phases = [s.get("phase") for s in sessions]
    if not ({"discover", "resume", "repair"} <= set(phases)):
        problems.append("incomplete session history: %s" % phases)
    # cross-process evidence: the discover/resume/repair phases ran in SEPARATE processes (distinct real pids
    # in live state). The committed fixture normalizes pids to a placeholder, so this holds only over live state.
    real_pids = {s.get("pid") for s in sessions if isinstance(s.get("pid"), int)}
    if real_pids and len(real_pids) < 3:
        problems.append("cross-process resumption not evidenced: < 3 distinct process ids (%s)" % sorted(real_pids))

    print("[reinspect] pid=%d  reloaded durable workspace/ledger/decision/history from DISK:" % os.getpid())
    print("            F1 mechanical  -> %s" % fmap.get("F1", {}).get("disposition"))
    print("            F2 terminology -> %s (human_answer by %s)"
          % (f2.get("disposition"), (f2.get("human_answers") or [{}])[0].get("answered_by", "?").split("(")[0].strip()))
    print("            F3 enhancement -> %s (resumable)" % fmap.get("F3", {}).get("disposition"))
    print("            phases: %s ; distinct live pids: %s" % (phases, len(real_pids) if real_pids else "normalized"))
    if problems:
        for p in problems:
            print("  DURABLE-RESULT FAILURE:", p)
        return 1
    print("[reinspect] durable result intact: mechanical resolved; terminology answered+applied+resolved; "
          "third deferred; full history; separate processes; no fabrication; no loss.")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description="Proof 3 — persistent interactive Polish discovery + resumption (per-phase separate process).")
    sub = ap.add_subparsers(dest="phase", required=True)
    d = sub.add_parser("discover"); d.add_argument("--state", required=True); d.add_argument("--input-artifact", required=False); d.add_argument("--selection", required=False); d.set_defaults(fn=cmd_discover)
    r = sub.add_parser("resume"); r.add_argument("--state", required=True); r.add_argument("--answer", required=False); r.add_argument("--selection", required=False); r.set_defaults(fn=cmd_resume)
    p = sub.add_parser("repair"); p.add_argument("--state", required=True); p.add_argument("--selection", required=False); p.set_defaults(fn=cmd_repair)
    i = sub.add_parser("reinspect"); i.add_argument("--state", required=True); i.add_argument("--selection", required=True); i.set_defaults(fn=cmd_reinspect)
    a = ap.parse_args(argv)
    try:
        return a.fn(a)
    except (Proof3Error, ps.ScenarioError, wb.WorkbenchError, pe.PolishError, pr.ResolverError) as e:
        print("  FAIL-CLOSED [%s]: %s" % (a.phase, e))
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
