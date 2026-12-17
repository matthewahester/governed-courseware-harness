#!/usr/bin/env python3
"""Read-only structural check of a produced polish_workspace instance. Evidence, not certification.
Exit 0 = clean; exit 1 = structural findings. Writes nothing."""
import os
import sys
import yaml

REQUIRED = ["workspace_id", "course_ref", "target_artifacts", "selected_tools",
            "authorization", "current_focus", "findings_ledger_ref"]


def _validate_session_log(path):
    """Validate the governed companion session log (append-only, monotonic, contiguous 1..n; required per-entry
    fields). A referenced-but-missing/malformed log fails closed."""
    errs = []
    if not os.path.exists(path):
        return ["session_log_ref points to a missing session log: %s" % os.path.basename(path)]
    d = yaml.safe_load(open(path, encoding="utf-8"))
    sessions = d.get("sessions") if isinstance(d, dict) else None
    if not sessions:
        return ["session log has no sessions (an append-only cross-process log must record >= 1 invocation)"]
    for i, s in enumerate(sessions, 1):
        if not isinstance(s, dict):
            errs.append("session log entry %d is not a mapping" % i)
            continue
        for f in ("session", "phase", "pid", "date"):
            if s.get(f) in (None, ""):
                errs.append("session log entry %d missing %s" % (i, f))
        if s.get("session") != i:
            errs.append("session log is not append-only/contiguous at position %d (session=%r)" % (i, s.get("session")))
    return errs


def validate(path):
    errs = []
    d = yaml.safe_load(open(path, encoding="utf-8"))
    if not isinstance(d, dict):
        return ["workspace is not a mapping"]
    for f in REQUIRED:
        if d.get(f) in (None, "", [], {}):
            errs.append("missing/empty field: %s" % f)
    auth = d.get("authorization") or {}
    if auth.get("value") == "release":
        errs.append("workspace authorization may not be release")
    if not auth.get("value") or not auth.get("granted_by"):
        errs.append("workspace authorization incomplete")
    # a private-content grant is NAMED, never inherited from authorization
    grants = d.get("private_content_grants") or []
    for ta in (d.get("target_artifacts") or []):
        if ta.get("owner") == "assessment_production":
            g = next((g for g in grants if g.get("material_ref") == ta.get("artifact_ref")), None)
            if not g:
                errs.append("private target %s lacks a named private-content grant" % ta.get("artifact_ref"))
            elif str(g.get("read_permission") or "").lower() != "granted":
                errs.append("private target %s grant does not affirmatively grant read (read_permission != granted; read != write)"
                            % ta.get("artifact_ref"))
    # the session_log companion (when referenced) is a governed append-only log, validated beside the workspace
    ref = d.get("session_log_ref")
    if ref:
        errs += _validate_session_log(os.path.join(os.path.dirname(os.path.abspath(path)), str(ref)))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True)
    a = ap.parse_args(argv)
    errs = validate(a.path)
    print("check:polish_workspace_structure -- %s" % a.path)
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
