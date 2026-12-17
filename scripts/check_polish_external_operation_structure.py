#!/usr/bin/env python3
"""curriculum-agent-v3 — structural check of a file-supplied Polish EXTERNAL-OPERATION spec.

Read-only. Evidence, not certification. Exit 0 = clean; exit 1 = structural findings. Writes nothing.

This is the SINGLE SOURCE of the external-operation spec's shape rules: the CLI/workbench runtime
(scripts/polish_external.py) DELEGATES to validate() so the structural check and the runtime cannot drift
(the same pattern the resolver uses with _control_model). It enforces only STRUCTURE + fail-closed authority
separation; it certifies no authorization, boundary decision, or write.
"""
import os
import re
import sys

import yaml

# --- known enums (kept local + tiny; the auth ladder mirrors _control_model.RUN_AUTHORIZATIONS minus the
# human-reserved / out-of-Polish-remit ceilings) ---
PURPOSES = {"polish", "diagnose", "author", "assess", "review"}
LANES = {None, "none", "authoring", "assessment_production"}
CEILINGS = {"diagnose", "draft", "produce_private"}          # NEVER promote_public / release for an external op
SURFACES = {"public", "private"}
PHASES = {"inspection", "preview", "repair", "recheck", "rollback"}
AUTH_KINDS = {"real_operation", "write_repair"}              # NEVER 'proof'
# ONE surface model, shared with the bounded resolver and the write engine. OWNER and SURFACE are
# ORTHOGONAL (docs/run-model.md section 3a); see _boundary_terms.LANE_PERMITTED_SURFACES for why the
# old 1:1 lane->surface map was wrong and what replaced it.
from _boundary_terms import LANE_PERMITTED_SURFACES, lane_may_target  # noqa: E402
import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)

REQUIRED = ("schema_type", "entry_type", "operation_id", "human_authorization", "artifact_root",
            "readable_scope", "writable_scope", "excluded_paths", "operation",
            "resolver_selection_request", "workspace_location", "permitted_checks", "current_phase")

# a spec RECORDS scope + authorization; it must never carry executable code. Strong code markers only, so
# ordinary prose ("define", "the class of ...") does not false-trip.
CODE_MARKERS = (re.compile(r"\bimport\s+\w"), re.compile(r"\bdef\s+\w+\s*\("), re.compile(r"\bclass\s+\w+\s*[:(]"),
                re.compile(r"\blambda\b"), re.compile(r"\bexec\s*\("), re.compile(r"\beval\s*\("),
                re.compile(r"__import__"), re.compile(r"\bsubprocess\b"), re.compile(r"os\.system"),
                re.compile(r"```"))
# an external op must never self-grant: the authorizer may not be the operation / a machine / a generated
# artifact/process (state, report, fixture, prior output) / 'self'.
NON_HUMAN_AUTHORIZERS = ("self", "operation", "spec", "external_operation", "automated", "model",
                         "assistant", "ai", "the operation", "this operation", "system",
                         "state", "report", "run_report", "fixture", "output", "prior output", "prior_output")
# tokens that mark a non-human (model/AI) authorizer — a machine may not self-grant the real-operation
# authorization the op runs on. Focused on model IDENTITY names so ordinary human names are not over-matched,
# and matched by WORDS: the tokens and the standalone `ai` probe are ONE screen, so a value is refused only when
# a token substring or the `ai` probe finds it AND scripts/_name_screen.py's shared name matcher (rule B) finds
# a marker of the tokens plus "ai" in it. So "Claude Code" and "claudebot" are refused and "Claudette Dubois"
# passes. NON_HUMAN_AUTHORIZERS above stays a whole-value rule.
NON_HUMAN_AUTHORIZER_TOKENS = ("model", "automated", "assistant", "claude", "gpt", "gemini", "llm",
                               "ai-generated", "ai assistant", "chatbot", "copilot", "codex", "cursor", "self-grant")
_AI_STANDALONE = re.compile(r"\bai\b")
# the only adapter reference an external op may name is the built-in declarative adapter (never a .py path).
ALLOWED_ADAPTERS = {"polish_external:declarative"}
# workbench-GENERATED / state records a write-authorization grant may never be (a grant is a SEPARATE
# human-authored file, never one of the op's own generated outputs — that would be a state/report-authored grant).
GENERATED_RECORDS = {"workspace.yml", "findings_ledger.yml", "change_batch.yml", "baseline.yml", "run_report.md",
                     "session_log.yml", "check_result_trace.yml", "human_decision_trace.yml", "resolved_run_plan.yml",
                     "selected_control_set.yml", "resolved_full.yml", "external_operation.yml", "selection_request.yml",
                     "repair_record.yml", "candidate_repair_record.yml", "findings_seed.yml",
                     "reinspection_link.yml", "reinspection_index.yml"}


def non_human_authorizer(who, op_id=""):
    """True if `who` is NOT a genuine human authorizer (empty, a machine/AI, 'self'/the operation itself). The
    SINGLE authorizer gate reused by the spec check AND the runtime write-grant validation (no drift)."""
    w = str(who or "").strip().lower()
    if not w:
        return True
    return (w in NON_HUMAN_AUTHORIZERS or (op_id and w == str(op_id).lower())
            or ((any(t in w for t in NON_HUMAN_AUTHORIZER_TOKENS) or bool(_AI_STANDALONE.search(w)))
                and _name_screen.matches(who, NON_HUMAN_AUTHORIZER_TOKENS + ("ai",))))


def _is_relative_safe(p):
    """A scope path must be relative, under the root, and never escape via absolute or '..' segments."""
    s = str(p).replace("\\", "/")
    if not s or s.startswith("/") or re.match(r"^[a-zA-Z]:", s):   # absolute (posix or windows drive)
        return False
    parts = [seg for seg in s.split("/") if seg not in ("", ".")]
    return ".." not in parts


def _matches_excluded(path, excluded):
    # Case-FOLDED on ALL branches: this is a security boundary and the repo runs on case-insensitive filesystems
    # (win32/macOS), where 'Assessment_Production/' and 'assessment_production/' are the SAME directory. Under-
    # matching a private/excluded path must fail closed. This is the SINGLE exclusion source for the checker's
    # public-op guard AND the runtime staging/preview guards, so folding here closes the hole in both.
    import fnmatch
    s = str(path).replace("\\", "/").lower()
    base = os.path.basename(s)
    for pat in excluded:
        p = str(pat).replace("\\", "/").lower()
        if fnmatch.fnmatch(s, p) or fnmatch.fnmatch(base, p):
            return True
        d = p.rstrip("/")
        if d and (s == d or s.startswith(d + "/")):   # a directory-prefix exclusion
            return True
    return False


def _scan_code(node, path="spec"):
    """Recursively scan every string leaf for executable-code markers."""
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            hits += _scan_code(v, "%s.%s" % (path, k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            hits += _scan_code(v, "%s[%d]" % (path, i))
    elif isinstance(node, str):
        for rx in CODE_MARKERS:
            if rx.search(node):
                hits.append(path)
                break
    return hits


def validate(path):
    errs = []
    try:
        d = yaml.safe_load(open(path, encoding="utf-8"))
    except yaml.YAMLError as e:
        return ["external-operation spec malformed/corrupt: %s" % str(e).splitlines()[0]]
    if not isinstance(d, dict):
        return ["external-operation spec is not a mapping"]

    for f in REQUIRED:
        if f == "writable_scope":
            if f not in d or not isinstance(d.get(f), list):   # PRESENT + a list; MAY be empty (read-only op)
                errs.append("writable_scope must be present as a list (empty for a read-only operation)")
        elif d.get(f) in (None, "", [], {}):
            errs.append("missing/empty field: %s" % f)

    if d.get("schema_type") not in (None, "polish_external_operation"):
        errs.append("schema_type must be 'polish_external_operation' (got %r)" % d.get("schema_type"))
    # entry-type: an external operation may NEVER declare itself a proof/scenario
    et = d.get("entry_type")
    if et is not None and et != "external_operation":
        errs.append("entry_type must be 'external_operation' (an external op is never a proof/scenario; got %r)" % et)
    oid = str(d.get("operation_id") or "")
    if oid and not re.match(r"^[A-Za-z0-9_.\-]+$", oid):
        errs.append("operation_id must be a safe token (no path separators/spaces): %r" % oid)

    # --- human authorization: present, human, NOT self-granting ---
    ha = d.get("human_authorization")
    if not isinstance(ha, dict):
        errs.append("human_authorization must be a mapping (a recorded human authorization)")
        ha = {}
    who = str(ha.get("authorized_by") or "").strip()
    if not who:
        errs.append("human_authorization.authorized_by is required (an external op has no authority without a recorded human authorizer)")
    elif non_human_authorizer(who, oid):
        errs.append("human_authorization.authorized_by %r is not a human authorizer (a machine/spec may not authorize itself)" % who)
    ak = ha.get("authorization_kind")
    if ak not in AUTH_KINDS:
        errs.append("human_authorization.authorization_kind must be one of %s (never 'proof'; got %r)" % (sorted(AUTH_KINDS), ak))
    for rf in ("authorization_ref", "date", "scope_statement"):
        if not str(ha.get(rf) or "").strip():
            errs.append("human_authorization.%s is required" % rf)
    write_auth = ha.get("write_authorized", False)
    if not isinstance(write_auth, bool):
        errs.append("human_authorization.write_authorized must be a boolean")
        write_auth = False

    # --- operation attributes ---
    op = d.get("operation") or {}
    if not isinstance(op, dict):
        errs.append("operation must be a mapping")
        op = {}
    if op.get("purpose") not in PURPOSES:
        errs.append("operation.purpose unknown: %r" % op.get("purpose"))
    lane = op.get("owner_lane")
    if lane not in LANES:
        errs.append("operation.owner_lane unknown: %r" % lane)
    ceil = op.get("authorization_ceiling")
    if ceil not in CEILINGS:
        errs.append("operation.authorization_ceiling unknown or out of Polish remit (never release/promote_public): %r" % ceil)
    surface = op.get("target_surface")
    if surface not in SURFACES:
        errs.append("operation.target_surface unknown: %r" % surface)
    if lane in LANE_PERMITTED_SURFACES and surface and not lane_may_target(lane, surface):
        errs.append("operation lane/target_surface mismatch: lane %s is not owner-scoped for surface %s" % (lane, surface))

    # --- scope: relative, under root, non-empty readable ---
    rd = d.get("readable_scope") or []
    wr = d.get("writable_scope") or []
    if not isinstance(rd, list) or not rd:
        errs.append("readable_scope must be a non-empty list of relative paths under artifact_root")
        rd = rd if isinstance(rd, list) else []
    if not isinstance(wr, list):
        errs.append("writable_scope must be a list (empty for a read-only operation)")
        wr = []
    for p in rd + wr:
        if not _is_relative_safe(p):
            errs.append("scope path escapes the root or is absolute (must be relative, no '..'): %r" % p)
    excluded = d.get("excluded_paths") or []
    if not isinstance(excluded, list) or not excluded:
        errs.append("excluded_paths must be a non-empty list of private/excluded paths")
        excluded = excluded if isinstance(excluded, list) else []

    # --- the SPEC carries NO write authority: writable_scope must be empty and write_authorized must be false.
    # Write authority + the writable scope live ONLY in a SEPARATE human-authored write-authorization grant
    # (write_authorization_ref); the spec may REFERENCE it but may never author/grant a write itself. This is what
    # makes a read-only real-operation authorization non-convertible to write by editing the spec or the state. ---
    if wr:
        errs.append("writable_scope must be empty in the spec — write authority + the writable scope live in a "
                    "SEPARATE write-authorization grant (write_authorization_ref); the spec may reference it, never carry it")
    if write_auth:
        errs.append("human_authorization.write_authorized must be false — the spec may not self-authorize a write; "
                    "write authority lives in the separate write-authorization grant")
    war = d.get("write_authorization_ref")
    if war is not None:
        if not _is_relative_safe(war):
            errs.append("write_authorization_ref must be a relative path under the workspace")
        elif os.path.basename(str(war)) in GENERATED_RECORDS:
            errs.append("write_authorization_ref may not point at a generated/state record (a write grant is a "
                        "SEPARATE human-authored file): %s" % war)

    # --- a public operation may name no private/excluded path in readable/writable scope ---
    if surface == "public":
        for p in rd + wr:
            if _matches_excluded(p, excluded):
                errs.append("public operation names a private/excluded path in scope: %r" % p)

    # --- no executable code anywhere in the spec ---
    code = _scan_code(d)
    if code:
        errs.append("operation spec contains executable code at: %s (a spec records scope + authorization only)" % ", ".join(sorted(set(code))[:5]))
    # --- an adapter reference, if present, must be a known declarative adapter (never a .py path/unregistered) ---
    adapter = d.get("adapter")
    if adapter is not None:
        a = str(adapter)
        if a.endswith(".py") or "/" in a or "\\" in a or a not in ALLOWED_ADAPTERS:
            errs.append("operation spec references an unregistered/code adapter %r (only %s allowed)" % (a, sorted(ALLOWED_ADAPTERS)))

    # --- phase + workspace + resolver request shape ---
    if d.get("current_phase") not in PHASES:
        errs.append("current_phase unknown: %r (one of %s)" % (d.get("current_phase"), sorted(PHASES)))
    if not _is_relative_safe(d.get("resolver_selection_request") or ""):
        errs.append("resolver_selection_request must be a relative path under the workspace")
    if not isinstance(d.get("permitted_checks"), list):
        errs.append("permitted_checks must be a list")
    for opt in ("findings_seed", "repair_record", "repair_handoff_ref"):
        if d.get(opt) is not None and not _is_relative_safe(d.get(opt)):
            errs.append("%s must be a relative path under the workspace" % opt)
    # A spec may POINT AT the typed handoff it is honouring; it may never restate one inline, because an
    # inline handoff would be the operation constraining itself and the binding would prove nothing.
    for inline in ("repair_handoff", "required_checks", "recheck_receipts", "finding_closure",
                   "trusted_checks", "check_impl", "check_registry"):
        if inline in d:
            errs.append("operation spec carries %r — a spec may reference a repair handoff and may NAME "
                        "required checks in its declarative repair record, but it may not restate a "
                        "handoff, a receipt, a closure, or the trusted check registry inline" % inline)
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True)
    a = ap.parse_args(argv)
    errs = validate(a.path)
    print("check:polish_external_operation_structure -- %s" % a.path)
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
