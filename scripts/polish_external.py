#!/usr/bin/env python3
"""curriculum-agent-v3 — Polish EXTERNAL-OPERATION adapter (proof-neutral; file-supplied real operations).

This is the "explicitly referenced adapter OUTSIDE the generic runtime" that lets the operator CLI open a
bounded REAL Polish operation from files, instead of a registered proof scenario (polish_scenarios.py). Like a
scenario adapter, it supplies inputs and ORCHESTRATES them THROUGH the shared workbench (polish_workbench.py) —
it re-implements NO lifecycle, authority, persistence, application, rollback, trace, or reporting logic. Unlike
a scenario adapter it holds NO proof id / fixture path / finding id / answer / course path / repair text of its
own: every course-specific input comes from the validated external-operation SPEC and its DECLARATIVE records
(a findings seed, a declarative repair record). It is proof-neutral and course-neutral.

Distinct entry type from a proof: `proof_id` is always None; an external operation may never be treated as a
proof, widen the proof ceiling, or self-grant authority. Read-only operations may init/reopen, verify hashes +
the resolved plan, load findings/questions, display, and PREVIEW; they write ONLY under the declared
_state/polish/ workspace. A course write requires a SEPARATE explicit write authorization and a non-empty
writable manifest — apply() fails closed otherwise. Every guard fails closed by raising ExternalOpError.
"""
import difflib
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402
import polish_lineends as le  # noqa: E402  (the SINGLE source of line-ending / byte-identity semantics)
import check_polish_external_operation_structure as ceos  # noqa: E402  (SINGLE source of the spec shape rules)
import polish_closure as pc  # noqa: E402  (trusted check dispatch, receipts, closure reconciliation)
from _control_model import AUTH_RANK  # noqa: E402  (the shared run-authorization ladder — bind resolution to the ceiling)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOVERNED_BY = "policy:polish_change_envelope"
# ONE surface model, shared with the bounded resolver and the write engine. OWNER and SURFACE are
# ORTHOGONAL (docs/run-model.md section 3a); see _boundary_terms.LANE_PERMITTED_SURFACES for why the
# old 1:1 lane->surface map was wrong and what replaced it.
from _boundary_terms import LANE_PERMITTED_SURFACES, lane_may_target  # noqa: E402,F401
GRANT_SCHEMA = "polish_write_authorization"
# a materialized grant records a human DECISION; the interface that WROTE the file is recorded separately so the
# record is never mis-claimed as hand-authored (see docs/polish-change-authorization-model.md §3).
RECORDED_BY = "polish_operator_interface"
DECISION_SOURCES = ("direct_human_approval", "explicit_grant_file")
# plain-language approval capture: an affirmative decision applies; a decline is recorded, never applied.
AFFIRM_TOKENS = ("yes", "approve", "approved", "apply", "confirm", "confirmed", "go ahead", "do it", "ok", "okay")
DECLINE_TOKENS = ("no", "don't", "do not", "stop", "cancel", "decline", "hold", "wait", "reject")
# a coarse key/solution/private leak lexicon for the focused post-write public-boundary recheck (evidence only).
KEY_LEAK_TOKENS = ("answer key", "correct answer", "worked solution", "solution:", "rubric score", "points:",
                   "grade:", "secure variant", "student id", "\\answerkey")


class ExternalOpError(Exception):
    """A fail-closed external-operation violation (bad spec, out-of-scope target, stale baseline, refused write)."""


# ============================ spec loading + runtime scope guards ================================
def load_spec(spec_path, root=ROOT):
    """Load + FULLY validate an external-operation spec. Structural shape is validated by the shared structural
    check (single source of truth, no drift); then runtime guards confirm the artifact root exists and every
    scope path really resolves UNDER that root (the strongest root-escape guard). Fail closed."""
    if not os.path.exists(spec_path):
        raise ExternalOpError("external-operation spec not found: %s" % spec_path)
    errs = ceos.validate(spec_path)
    if errs:
        raise ExternalOpError("external-operation spec is not structurally valid: %s" % "; ".join(errs))
    spec = yaml.safe_load(open(spec_path, encoding="utf-8"))
    aroot = os.path.abspath(spec["artifact_root"])
    if not os.path.isdir(aroot):
        raise ExternalOpError("artifact_root does not exist or is not a directory: %s" % spec["artifact_root"])
    ra = os.path.realpath(aroot)
    for p in (spec.get("readable_scope") or []) + (spec.get("writable_scope") or []):
        full = os.path.realpath(os.path.join(aroot, p))
        try:
            contained = os.path.commonpath([full, ra]) == ra
        except ValueError:                       # different drives on Windows -> definitively outside the root
            contained = False
        if not contained:
            raise ExternalOpError("scope path resolves outside artifact_root: %s" % p)
    return spec


def _norm(p):
    s = str(p).replace("\\", "/")
    return s[2:] if s.startswith("./") else s


def _in_scope(path, scope):
    """EXACT (normalized) membership — no basename fallback, so 'evil/page.qmd' can never satisfy a scope that
    only lists 'notes/page.qmd'."""
    s = _norm(path)
    return any(s == _norm(e) for e in (scope or []))


# ============================ the external-operation adapter =====================================
class ExternalOperation:
    proof_id = None                      # an external operation is NEVER a proof (fail closed if treated as one)
    entry_type = "external_operation"
    answer_decision = ("EXT-HD", "external_operation_answer")

    def __init__(self, run, root, spec, spec_path):
        self.run = run
        self.root = root
        self.spec = spec
        self.spec_path = spec_path
        self.op_id = spec["operation_id"]
        self.date = str((spec.get("human_authorization") or {}).get("date") or "external")
        self.artifact_root = os.path.abspath(spec["artifact_root"])
        self.readable_scope = spec.get("readable_scope") or []
        self.writable_scope = spec.get("writable_scope") or []
        self.excluded_paths = spec.get("excluded_paths") or []
        op = spec.get("operation") or {}
        self.owner_lane = op.get("owner_lane")
        self.target_surface = op.get("target_surface")
        self.ceiling = op.get("authorization_ceiling")
        self.purpose = op.get("purpose")
        self.write_authorized = bool((spec.get("human_authorization") or {}).get("write_authorized", False))
        self.phase = spec.get("current_phase")
        # the resolver request lives IN the workspace; selection is its path RELATIVE TO ROOT (resolve_plan joins root+selection)
        self.selection = os.path.relpath(os.path.join(run, spec["resolver_selection_request"]), root).replace(os.sep, "/")
        self.permitted_checks = spec.get("permitted_checks") or []
        # the repair target's run-relative working path (staged read-only from the course)
        self._target_course_rel = self._repair_target() or (self.readable_scope[0] if self.readable_scope else None)
        self.artifact_ref = ("working/" + os.path.basename(self._target_course_rel)) if self._target_course_rel else None
        # The eventual owner lane of a repair. It is taken from the DECLARED owner lane and is never
        # derived from the surface: `target_surface == private` no longer implies Assessment Production,
        # because Authoring owns private authoring support too (docs/run-model.md section 3a). An
        # undeclared/ungoverned lane leaves this None so the write path fails closed downstream rather
        # than being GUESSED into an owner. Read-only ops never write with it.
        self.batch_owner = self.owner_lane if self.owner_lane in LANE_PERMITTED_SURFACES else None

    # ---- classmethods: reconstruct / open ------------------------------------------------------
    @classmethod
    def from_workspace(cls, run, root):
        """Lightweight reconstruction from durable state (no side effects) for CLI command dispatch."""
        ws = wb.load_workspace(run)
        if ws.get("scenario_ref"):
            raise ExternalOpError("workspace %s is a PROOF scenario, not an external operation" % run)
        ref = ws.get("operation_spec_ref")
        if not ref:
            raise ExternalOpError("external workspace not yet opened (run `open --spec <file> --state <run>` first)")
        return cls(run, root, load_spec(os.path.join(run, ref), root), os.path.join(run, ref))

    @classmethod
    def open(cls, run, root, spec_path):
        """Initialize a fresh external workspace OR reopen an existing one — both READ-ONLY toward the course."""
        spec = load_spec(spec_path, root)
        self = cls(run, root, spec, spec_path)
        if os.path.exists(wb.sp(run, wb.WORKSPACE)):
            self._reopen()
        else:
            self._init()
        return self

    # ---- init / reopen -------------------------------------------------------------------------
    def _repair_target(self):
        rr = self._repair_record_data()
        return rr.get("target_file") if rr else None

    def _repair_record_data(self):
        ref = self.spec.get("repair_record")
        if not ref:
            return None
        p = os.path.join(self.run, ref)
        if not os.path.exists(p):
            raise ExternalOpError("declarative repair_record not found: %s" % ref)
        rr = wb.load_yaml(p) or {}   # wb.load_yaml fails closed (WorkbenchError) on a malformed record — not a traceback
        code = ceos._scan_code(rr)   # a declarative change request is DATA — never executable code/hooks/commands
        if code:
            raise ExternalOpError("declarative repair_record contains executable code at %s (a change request is data, not code)" % ", ".join(sorted(set(code))[:5]))
        if rr.get("adapter") is not None:
            raise ExternalOpError("declarative repair_record may not name an adapter (no code path is supplied by a change request)")
        return rr

    def _stage_read_only(self):
        """Copy the READ-ONLY course target into the workspace working copy. Refuses a target outside the declared
        readable scope, or matching an excluded/private path (never opens private content)."""
        tgt = self._target_course_rel
        if not tgt:
            raise ExternalOpError("no readable target to stage")
        if not _in_scope(tgt, self.readable_scope):
            raise ExternalOpError("target %r is not in the declared readable scope" % tgt)
        if ceos._matches_excluded(tgt, self.excluded_paths):
            raise ExternalOpError("target %r is an excluded/private path (refusing to open)" % tgt)
        src = os.path.join(self.artifact_root, tgt)
        if not os.path.exists(src):
            raise ExternalOpError("readable target does not exist in the course: %s" % tgt)
        return wb.stage_artifact(self.run, src, self.artifact_ref)

    # ---- line-ending / byte-identity model (explicit hash semantics; fail-closed on ambiguity) --------
    def _source_line_ending_model(self):
        """The explicit byte-identity model of the external SOURCE (course) file: raw-bytes hash, source line
        endings, BOM, canonical-text hash, and the output policy for a future live PROMOTE. Ambiguous/unsupported
        representation (mixed endings, non-UTF-8) FAILS CLOSED — never silently normalized."""
        src = os.path.join(self.artifact_root, self._target_course_rel)
        try:
            model = le.source_model(pe.read_bytes(src))
        except le.LineEndingError as e:
            raise ExternalOpError("source %r has an unsupported/ambiguous representation: %s" % (self._target_course_rel, e))
        return model

    def _assert_canonical_working_copy(self, run):
        """The governed _state working copy MUST be canonical LF (staged via wb.stage_artifact, never a raw
        copyfile that preserves CRLF). A non-canonical working copy would make the 'expected postimage' and the
        'physical bytes' conventions disagree (the pilot gotcha) — so fail closed here rather than write ambiguously."""
        full = wb.artifact_full(run, self.artifact_ref)
        if not os.path.exists(full):
            raise ExternalOpError("working copy %r is missing — cannot verify a canonical byte convention" % self.artifact_ref)
        raw = pe.read_bytes(full)
        if not le.is_canonical(raw):
            raise ExternalOpError("working copy %r is not canonical LF (restage via stage_artifact) — refusing an "
                                  "ambiguous byte convention" % self.artifact_ref)

    def _byte_model(self, ws):
        """The recorded line-ending model (from the workspace), with a canonical-LF default if a legacy workspace
        predates the model. Only the two policy-bearing fields enter the preview digest. A corrupted/unsupported
        policy or source-ending in the durable _state record FAILS CLOSED here (never escapes as a traceback)."""
        m = ws.get("line_ending_model") or {}
        policy = m.get("output_line_ending_policy", "preserve_source")
        sle = m.get("source_line_endings", "lf")
        if policy not in le.VALID_POLICIES:
            raise ExternalOpError("durable line-ending model has an unsupported output_line_ending_policy %r" % policy)
        if sle not in ("lf", "crlf", "none"):
            raise ExternalOpError("durable line-ending model has an unsupported source_line_endings %r" % sle)
        return {"source_line_endings": sle, "output_line_ending_policy": policy,
                "utf8_bom": bool(m.get("utf8_bom", False)),
                "source_bytes_sha256": m.get("source_bytes_sha256"),
                "canonical_text_sha256": m.get("canonical_text_sha256")}

    # ---- canonical preview digest (the exact-preview binding an approval names) -----------------------
    def _repair_handoff(self):
        """Load and VERIFY the typed handoff this repair is honouring, if the spec names one.

        The spec may POINT AT a handoff; it never authors one, and a handoff that does not bind to this
        run's artifact root, finding, and pinned profile version is refused rather than downgraded.
        """
        ref = self.spec.get("repair_handoff_ref")
        if not ref:
            return None
        r = str(ref).replace("\\", "/")
        # Held to the same discipline as every other spec-supplied path in this module: run-relative, no
        # traversal, no absolute path. A handoff is governance evidence, not a place to point anywhere.
        if pc.path_escapes(r):
            raise ExternalOpError("repair_handoff_ref %r is absolute or escapes the run directory"
                                  % pc._short(ref))
        p = os.path.join(self.run, r)
        if not os.path.exists(p):
            raise ExternalOpError("repair_handoff_ref names a handoff that does not exist — a missing "
                                  "handoff cannot be treated as an unconstrained repair")
        h = wb.load_yaml(p)
        root_id = os.path.basename(os.path.realpath(self.artifact_root).rstrip("/\\"))
        probs = pc.handoff_problems(h, profile=self._pinned_profile(h), artifact_root_id=root_id)
        if probs:
            raise ExternalOpError("repair handoff does not bind to this run: %s" % "; ".join(probs))
        return h

    def _pinned_profile(self, handoff):
        """Load the course-family profile the handoff names, from the CANONICAL template_profiles tree.

        Read from a tracked canonical record by id, never from the operation or from durable state, and the
        version must match what the handoff was made against — otherwise the analyzer check would re-run
        under different expectations than the ones that raised the finding.
        """
        if not handoff or not handoff.get("profile_ref"):
            return None
        want_id, want_ver = handoff["profile_ref"], str(handoff.get("profile_version") or "")
        tp_dir = os.path.join(self.root, "template_profiles")
        if not os.path.isdir(tp_dir):
            return None
        for fn in sorted(os.listdir(tp_dir)):
            if not fn.endswith(".yml"):
                continue
            d = wb.load_yaml(os.path.join(tp_dir, fn))
            if isinstance(d, dict) and d.get("id") == want_id:
                if want_ver and str(d.get("version")) != want_ver:
                    raise ExternalOpError(
                        "the handoff was made against profile version %r but the canonical profile is %r — "
                        "re-running the analyzer under different expectations would not re-prove the finding"
                        % (want_ver, d.get("version")))
                return d
        raise ExternalOpError("the handoff names profile %r, which is not a canonical template profile"
                              % want_id)

    def _required_checks(self, rr):
        return rr.get("required_checks") or ["check:polish_change_batch", "check:public_boundary(key-free)",
                                             "check:external_repair_applied"]

    # risk_category is DESCRIPTIVE, never authorization-bearing: it is DERIVED from the findings' trusted
    # finding_class (never asserted by the spec/request), validated against this fixed set, and used ONLY as a
    # batch-coherence label — it gates nothing and cannot be self-lowered to obtain a more permissive path.
    RISK_CATEGORIES = ("bounded_mechanical", "interpretive", "correctness_sensitive", "human_sensitive")

    def _risk_category(self, led, fids):
        classes = {wb.get_finding(led, f).get("finding_class") for f in fids}
        if classes & {"assessment_sensitive", "human_reserved"}:
            return "human_sensitive"
        if "correctness_sensitive" in classes:
            return "correctness_sensitive"
        if "interpretive" in classes:
            return "interpretive"
        return "bounded_mechanical"

    def _preview_digest(self, dc, selected_fixes, pre_raw, post_raw, byte_model, required_checks):
        """The canonical, deterministic digest of the EXACT authorization-bearing preview. Recomputed identically
        at preview, approve, and apply from the reviewed repair record over the current preimage — so an approval
        binds to one exact preview and any later alteration fails closed."""
        fields = {
            "operation_id": self.op_id,
            "artifact_root_id": _norm(self.spec["artifact_root"]),
            "owner_lane": self.batch_owner,
            "target_surface": self.target_surface,
            "authorization_ceiling": self.ceiling,
            "course_target": dc.get("course_target"),
            "sandbox_target": self.artifact_ref,
            "finding_refs": sorted(selected_fixes),
            "transform_kind": dc.get("kind"),
            "transform_payload": dc.get("transforms") if dc.get("kind") == "replacement" else dc.get("unified_diff"),
            "preimage_canonical_sha256": pre_raw,
            "postimage_canonical_sha256": post_raw,
            "required_checks": sorted(required_checks),
            "source_line_endings": byte_model["source_line_endings"],
            "output_line_ending_policy": byte_model["output_line_ending_policy"],
            "utf8_bom": bool(byte_model.get("utf8_bom")),   # a BOM/policy change materially changes the live output
            # bind the raw-source identity into the grant-authorized digest so the live raw-byte TOCTOU reference is
            # tamper-resistant (a _state edit of the workspace source hash breaks the digest/grant match), not merely
            # cross-checked against another tamperable _state field.
            "source_bytes_sha256": byte_model.get("source_bytes_sha256"),
        }
        return wb.canonical_digest(fields)

    def _init(self):
        os.makedirs(self.run, exist_ok=True)
        ha = self.spec.get("human_authorization") or {}
        wsspec = {
            "workspace_id": self.op_id, "ledger_id": self.op_id + "-LEDGER",
            "course_ref": os.path.basename(self.artifact_root.rstrip("/\\")) + " (external real operation)",
            "target_artifacts": [{"artifact_ref": self.artifact_ref, "source_path": self._target_course_rel,
                                  "role": "public_course_page" if self.target_surface == "public" else "private_artifact",
                                  "surface": self.target_surface, "owner": self.batch_owner, "baseline_ref": None}],
            "selected_tools": ["T_external_operation"],
            "allowed_scope": "; ".join(self.readable_scope),
            "no_change_boundaries": "read-only; writes only under _state/polish/; course untouched",
            "non_goals": "no apply; no render; no deploy; no commit unless a separate write authorization exists",
            "authorization": {"value": self.ceiling, "granted_by": ha.get("authorized_by"),
                              "date": ha.get("date"), "scope": ha.get("scope_statement")},
            "private_content_grants": [], "current_focus": "external operation opened (read-only)",
        }
        ws, led, _bl = wb.init_workspace(self.run, wsspec, self.date)
        base_hash = self._stage_read_only()
        self._assert_canonical_working_copy(self.run)     # staged copy must be canonical LF (fail closed otherwise)
        model = self._source_line_ending_model()          # explicit byte-identity model (fail closed on ambiguity)
        ws["line_ending_model"] = model
        ws["target_artifacts"][0]["line_ending_model"] = model
        ws["target_artifacts"][0]["baseline_ref"] = base_hash
        ws["entry_type"] = self.entry_type
        ws["operation_spec_ref"] = os.path.relpath(self.spec_path, self.run).replace(os.sep, "/")
        # establish the discovery baseline UNCONDITIONALLY (not only when findings are seeded) — else a spec with
        # no findings_seed would leave discovery_hash None and the stale-baseline guard would pass vacuously.
        bl = wb.load_baseline(self.run)
        bl["artifacts"] = [{"artifact_ref": self.artifact_ref}]
        bl["discovery_hash"] = base_hash
        wb.save_baseline(self.run, bl)
        _scs, plan, _exp, _tp = wb.resolve_plan(self.run, self.root, self.selection, persist=True)
        self._bind_resolution(plan)
        self._seed_findings(ws, led, base_hash)
        wb.save_workspace(self.run, ws)
        wb.append_session(self.run, "open", "external operation %s initialized (read-only) via the operator CLI" % self.op_id, self.date)

    def _seed_findings(self, ws, led, base_hash):
        """Load DECLARATIVE seed findings (never detection code) on a fresh init, then finalize the read-only
        inspection. A reopen (findings already present) never re-seeds."""
        ref = self.spec.get("findings_seed")
        if not ref:
            return
        p = os.path.join(self.run, ref)
        if not os.path.exists(p):
            raise ExternalOpError("findings_seed not found: %s" % ref)
        seed = wb.load_yaml(p) or {}   # fail closed (WorkbenchError) on a missing/malformed seed — not a traceback
        text, bh = wb.begin_inspection(self.run, self.artifact_ref)
        for fs in (seed.get("findings") or []):
            q = fs.get("question")
            if q:
                wb.create_finding(led, fs["finding_id"], self.artifact_ref, base_hash, fs.get("tool_family", "T_external_operation"),
                                  fs["finding_class"], fs["evidence"], fs.get("decision_authority", "reviewer"),
                                  fs.get("priority", "medium"), "open")
                wb.ask_question(ws, led, fs["finding_id"], q["id"], q["text"], self.date)
            else:
                wb.create_finding(led, fs["finding_id"], self.artifact_ref, base_hash, fs.get("tool_family", "T_external_operation"),
                                  fs["finding_class"], fs["evidence"], fs.get("decision_authority", "reviewer"),
                                  fs.get("priority", "medium"), fs.get("disposition", "open"),
                                  disposition_reason=fs.get("disposition_reason"))
        wb.finalize_inspection(self.run, self.artifact_ref, bh, led, ws, self.date)

    def _reopen(self):
        ws = wb.load_workspace(self.run)
        if ws.get("scenario_ref"):
            raise ExternalOpError("refusing to open a PROOF workspace as an external operation: %s" % self.run)
        # (re)persist the resolved plan so later commands can re-resolve + detect drift; then verify the baseline.
        _scs, plan, _exp, _tp = wb.resolve_plan(self.run, self.root, self.selection, persist=True)
        self._bind_resolution(plan)
        which = "repaired" if wb.load_baseline(self.run).get("repaired_hash") else "discovery"
        wb.verify_artifact_baseline(self.run, wb.load_baseline(self.run), which)
        ws["entry_type"] = self.entry_type
        ws["operation_spec_ref"] = os.path.relpath(self.spec_path, self.run).replace(os.sep, "/")
        wb.save_workspace(self.run, ws)
        wb.append_session(self.run, "open", "external operation %s reopened from durable state (read-only) via the operator CLI" % self.op_id, self.date)

    def _bind_resolution(self, plan):
        """An external operation is proof-NEUTRAL and bounded by its DECLARED ceiling/surface. The resolver reads
        its runbook/proof_id/authorization from the SEPARATE selection-request file, so fail closed if the
        resolved plan rides a proof-gated pilot, the request declares a proof_id, the resolved authorization
        exceeds the declared ceiling, or the resolved surface differs from the spec's declared surface. (Without
        this, a proof-neutral spec could resolve the ap_polish_proof_2 pilot at produce_private past its ceiling.)"""
        rb = wb.load_yaml(os.path.join(self.root, plan["runbook"]["canonical_path"]))
        if rb.get("proof_pilot"):
            raise ExternalOpError("external operation may not resolve a proof-gated pilot runbook %s (proof_pilot=%r)"
                                  % (plan["runbook"]["ref"], rb.get("proof_pilot")))
        req = wb.load_yaml(os.path.join(self.root, self.selection))
        if req.get("proof_id"):
            raise ExternalOpError("external-operation request declares proof_id %r — an external operation is never a proof" % req.get("proof_id"))
        if AUTH_RANK.get(plan["authorization"], 99) > AUTH_RANK.get(self.ceiling, 0):
            raise ExternalOpError("resolved authorization %r exceeds the declared authorization_ceiling %r"
                                  % (plan["authorization"], self.ceiling))
        if plan["target_surface"] != self.target_surface:
            raise ExternalOpError("resolved target_surface %r != the spec's declared target_surface %r"
                                  % (plan["target_surface"], self.target_surface))
        return plan

    # ---- verification (hashes + resolver plan + dirty tree) ------------------------------------
    def verify(self):
        """Verify the artifact baseline hash AND that the persisted resolved plan re-resolves (fail closed on
        drift), and REPORT the course working-tree status without touching it."""
        which = "repaired" if wb.load_baseline(self.run).get("repaired_hash") else "discovery"
        rec = wb.resume(self.run, self.root, self.selection, verify=which)   # re-resolve + baseline verify (fail closed)
        self._bind_resolution(rec["resolved_run_plan"])
        return {"baseline_verified": which, "plan_reresolved": True,
                "workspace": rec["workspace"], "resolved_run_plan": rec["resolved_run_plan"],
                "git": self.git_report()}

    def git_report(self):
        """Read-only report of the course working tree (path NAMES only; never opens file contents). NORMAL
        untracked mode is PINNED (--untracked-files=normal) so an untracked private/excluded directory is reported
        as ONE collapsed entry, never enumerating the private file names inside it; any reported path that is a leaf
        under an excluded directory is additionally redacted. Distinguishes UNRELATED pre-existing dirt (reported,
        untouched) from a DECLARED write target (checked at apply time), normalizing the repo-top-relative
        porcelain paths against the artifact_root-relative writable_scope."""
        def run_git(args):
            # Git writes path names and ref names as the UTF-8 bytes it stores them as; decoding them with the
            # platform's codec (cp1252 on a Windows desktop) raised on a byte it does not define, and the broad
            # except below then reported a dirty tree as git-unavailable (CURR-HARNESS-V1-AUDIT-FIX-001).
            return subprocess.run(["git", "-C", self.artifact_root] + args, capture_output=True, encoding="utf-8",
                                  errors="replace", timeout=30)
        try:
            r = run_git(["status", "--porcelain", "--untracked-files=normal", "--", "."])
            prefix = run_git(["rev-parse", "--show-prefix"]).stdout.strip().replace("\\", "/")
        except Exception:  # noqa: BLE001
            return {"available": False, "modified": [], "untracked": []}
        if r.returncode != 0:
            return {"available": False, "modified": [], "untracked": []}

        def redact(p):
            q = p.replace("\\", "/")
            if not ceos._matches_excluded(q, self.excluded_paths):
                return q
            ql = q.lower()
            for pat in self.excluded_paths:                       # collapse a private LEAF to its excluded directory
                d = str(pat).replace("\\", "/").rstrip("/").lower()
                if d and (ql == d or ql == d + "/"):
                    return q                                      # the excluded DIR itself — report it (that IS the signal)
                if d and ql.startswith(d + "/"):
                    return d + "/ [private leaf name redacted]"
            return "[private path — name redacted]"

        def rel(p):   # repo-top-relative porcelain path -> artifact_root-relative (for declared-write-target match)
            q = p.replace("\\", "/")
            return q[len(prefix):] if prefix and q.startswith(prefix) else q
        modified, untracked, dirty_declared = [], [], set()
        declared = set(self.writable_scope)
        for ln in r.stdout.splitlines():
            code, path = ln[:2], ln[3:]
            if rel(path) in declared:
                dirty_declared.add(rel(path))
            (untracked if code.strip() == "??" else modified).append(redact(path))
        return {"available": True, "modified": modified, "untracked": untracked,
                "declared_write_targets_dirty": sorted(dirty_declared)}

    # ---- read-only lifecycle the CLI drives ----------------------------------------------------
    def default_selection(self):
        rr = self._repair_record_data() or {}
        if rr.get("selected_fixes"):
            return list(rr["selected_fixes"])
        led = wb.load_ledger(self.run)
        picks = [f["finding_id"] for f in led.get("findings", []) if f.get("disposition") in ("selected", "answered", "awaiting_human")]
        return picks[:1] or [f["finding_id"] for f in led.get("findings", [])][:1]

    def inspect(self, run):
        """Read-only: verify the baseline is unchanged and return the ledger (never re-detects on a reopen)."""
        which = "repaired" if wb.load_baseline(run).get("repaired_hash") else "discovery"
        wb.verify_artifact_baseline(run, wb.load_baseline(run), which)
        return wb.load_ledger(run)

    # ---- declarative, bounded transformation (NO executable code; unique-match enforced) --------
    def _apply_transforms(self, text, transforms):
        """Exactly ONE bounded exact old-text -> new-text replacement with a UNIQUE (single-location) match."""
        transforms = transforms or []
        if len(transforms) != 1:
            raise ExternalOpError("a declarative replacement must be exactly ONE bounded transform (got %d)" % len(transforms))
        t = transforms[0]
        anchor = t.get("anchor", t.get("old"))
        repl = t.get("replacement", t.get("new"))
        if anchor is None or repl is None:
            raise ExternalOpError("declarative transform missing old/new (anchor/replacement)")
        if t.get("occurrences", 1) != 1:
            raise ExternalOpError("a declarative replacement must be a UNIQUE single-location match (occurrences must be 1)")
        n = text.count(anchor)
        if n != 1:
            raise ExternalOpError("declarative old-text matches %d location(s), expected exactly 1 (ambiguous/zero-match): %r" % (n, anchor))
        return text.replace(anchor, repl, 1)

    def _apply_unified_diff(self, text, diff, target):
        """Apply a single-file unified diff by CONTEXT (reconstruct each hunk's old/new block and replace the old
        block, which must occur exactly once). Refuses a diff that touches more than the one declared target."""
        lines = diff.splitlines()
        heads = [ln for ln in lines if ln.startswith("--- ") or ln.startswith("+++ ")]
        if len([ln for ln in lines if ln.startswith("--- ")]) != 1 or len([ln for ln in lines if ln.startswith("+++ ")]) != 1:
            raise ExternalOpError("unified diff must touch exactly ONE file (the declared target)")
        for h in heads:
            fn = h[4:].strip().split("\t")[0]
            fn = fn[2:] if fn[:2] in ("a/", "b/") else fn
            if fn not in (target, "/dev/null"):
                raise ExternalOpError("unified diff references %r, not the declared target %r (a diff may not touch more than the declared target)" % (fn, target))
        hunks, cur = [], None
        for ln in lines:
            if ln.startswith("@@"):
                if cur:
                    hunks.append(cur)
                cur = {"old": [], "new": []}
            elif cur is not None and heads and ln not in heads:
                if ln.startswith("-"):
                    cur["old"].append(ln[1:])
                elif ln.startswith("+"):
                    cur["new"].append(ln[1:])
                elif ln.startswith(" "):
                    cur["old"].append(ln[1:]); cur["new"].append(ln[1:])
        if cur:
            hunks.append(cur)
        if not hunks:
            raise ExternalOpError("unified diff has no hunks")
        out = text
        for h in hunks:
            old_block, new_block = "\n".join(h["old"]), "\n".join(h["new"])
            if old_block == new_block:
                continue
            n = out.count(old_block)
            if n != 1:
                raise ExternalOpError("unified-diff hunk context matches %d location(s), expected exactly 1 (ambiguous/stale)" % n)
            out = out.replace(old_block, new_block, 1)
        return out

    def _derive_postimage(self, preimage, rr):
        """Compute the postimage from the declarative repair record. Returns (postimage_text, declarative_change).
        The declarative_change carries course_target so a re-derived (dc_fresh) unified-diff apply has its target.
        The postimage MUST stay canonical LF: a replacement/diff that would introduce a carriage return is refused
        (the guard covers BOTH the preimage — via _assert_canonical_working_copy — and the postimage bytes)."""
        ct = rr.get("target_file")
        if rr.get("transforms"):
            post, dc = self._apply_transforms(preimage, rr["transforms"]), {"kind": "replacement", "transforms": rr["transforms"], "course_target": ct}
        elif rr.get("unified_diff"):
            post, dc = self._apply_unified_diff(preimage, rr["unified_diff"], ct), {"kind": "unified_diff", "unified_diff": rr["unified_diff"], "course_target": ct}
        else:
            raise ExternalOpError("declarative repair_record has neither `transforms` nor a `unified_diff`")
        if "\r" in post:
            raise ExternalOpError("the declarative repair would introduce a carriage return — the governed _state "
                                  "write must stay canonical LF (refused)")
        return post, dc

    def _apply_declarative(self, text, dc):
        """Apply the change STORED IN THE PREVIEWED BATCH (never re-read from the repair_record at apply time)."""
        if dc.get("kind") == "replacement":
            return self._apply_transforms(text, dc.get("transforms"))
        if dc.get("kind") == "unified_diff":
            return self._apply_unified_diff(text, dc.get("unified_diff"), dc.get("course_target"))
        raise ExternalOpError("previewed batch carries an unknown declarative change kind %r" % dc.get("kind"))

    def _anchors_absent(self, text, dc):
        if dc.get("kind") == "replacement":
            return all(t.get("anchor", t.get("old")) not in text for t in (dc.get("transforms") or []))
        return True   # a unified-diff repair is asserted by the postimage hash

    def _key_leaks(self, text):
        low = text.lower()
        return [t for t in KEY_LEAK_TOKENS if t.lower() in low]

    # ---- preview (read-only; builds the WRITE-READY previewed batch apply reuses verbatim) ------
    def preview(self, run, fids):
        """Reproduce the declarative repair as a PREVIEW (a unified diff over the read-only working copy). NO
        course write; the preview record is persisted only under the workspace. The preview target must be in the
        declared READABLE scope (a write would additionally require the WRITABLE scope, checked at apply). The
        previewed batch stores the declarative change + expected pre/postimage hashes so apply reuses it verbatim."""
        rec = wb.resume(run, self.root, self.selection, verify="discovery")
        self._bind_resolution(rec["resolved_run_plan"])
        ws, led = rec["workspace"], rec["ledger"]
        rr = self._repair_record_data()
        if not rr:
            raise ExternalOpError("no declarative repair_record to preview")
        target = rr.get("target_file")
        if not _in_scope(target, self.readable_scope):
            raise ExternalOpError("preview target %r is not in the declared readable scope" % target)
        if ceos._matches_excluded(target, self.excluded_paths):
            raise ExternalOpError("preview target %r is an excluded/private path" % target)
        self._assert_canonical_working_copy(run)          # the _state working copy must be canonical LF
        preimage = wb.read_text(wb.artifact_full(run, self.artifact_ref))
        postimage, dc = self._derive_postimage(preimage, rr)
        # optional asserted-hash consistency (fail closed if the record's asserted hashes disagree with reality).
        # pre_raw / post_raw are the CANONICAL-text (LF) hashes — the meaning stated in polish_lineends.
        pre_raw = pe.sha256_bytes(pe.read_bytes(wb.artifact_full(run, self.artifact_ref)))
        post_raw = pe.sha256_bytes(postimage.encode("utf-8"))
        for label, asserted, actual in (("preimage", rr.get("preimage_sha256"), pre_raw),
                                        ("postimage", rr.get("postimage_sha256"), post_raw)):
            if asserted and asserted != actual:
                raise ExternalOpError("declarative repair_record asserted %s %s.. != actual %s.." % (label, str(asserted)[:12], actual[:12]))
        diff = "".join(difflib.unified_diff(preimage.splitlines(keepends=True), postimage.splitlines(keepends=True),
                                            fromfile="a/" + target, tofile="b/" + target, n=1))
        byte_model = self._byte_model(ws)
        required_checks = self._required_checks(rr)
        dc2 = dict(dc); dc2["course_target"] = target
        digest = self._preview_digest(dc2, list(fids), pre_raw, post_raw, byte_model, required_checks)
        batch = self._assemble_preview_batch(run, ws, led, list(fids), target, dc, pre_raw, post_raw, rr,
                                             byte_model, required_checks, digest)
        wb.preview_change_batch(batch, [{"target_file": self.artifact_ref, "kind": "diff", "body": diff}])
        wb.save_change_batch(run, batch)
        return batch, diff

    def _assemble_preview_batch(self, run, ws, led, fids, course_target, dc, pre_raw, post_raw, rr,
                                byte_model, required_checks, digest):
        """Assemble the WRITE-READY previewed change batch. The physical write target is the SANDBOXED working copy
        under _state (baseline_manifest.target_file = the run-relative working path), so a real apply never touches
        the course file directly; the course-relative target + writable-scope membership are recorded for policy.
        The declarative change + expected pre/postimage hashes + the canonical preview_digest + the byte-identity
        model are stored so apply reuses this batch verbatim and binds to this EXACT preview."""
        ws_auth = ws.get("authorization") or {}
        b = pe.read_bytes(wb.artifact_full(run, self.artifact_ref))
        gated = [f["finding_id"] for f in led.get("findings", []) if f.get("finding_id") in fids and f.get("disposition") == "awaiting_human"]
        dc = dict(dc); dc["course_target"] = course_target
        # the future-live-PROMOTE expected output bytes under the recorded policy (the _state write itself is LF).
        expected_output = le.expected_output_bytes_sha256(
            self._postimage_text(run, dc), byte_model["output_line_ending_policy"],
            byte_model["source_line_endings"], byte_model["utf8_bom"])
        return {
            "batch_id": self.op_id + "-batch", "workspace_ref": ws["workspace_id"], "ledger_ref": led["ledger_id"],
            "selected_fixes": list(fids), "owner_lane": self.batch_owner, "target_surface": self.target_surface,
            "authorization": {"value": ws_auth.get("value"), "granted_by": ws_auth.get("granted_by"), "date": ws_auth.get("date", self.date)},
            "baseline_manifest": [{"target_file": self.artifact_ref, "course_target": course_target,
                                   "preimage_hash": pe.sha256_bytes(b), "size": len(b), "owner": self.batch_owner}],
            "governed_by": GOVERNED_BY, "lifecycle": "drafted",
            "preview_digest": digest,          # the exact-preview binding an approval names (authorized_preview_id)
            "coherence": {"axes": {"owner_lane": self.batch_owner, "target_surface": self.target_surface,
                                   "authorization_ceiling": self.ceiling, "private_content_posture":
                                   "private" if self.target_surface == "private" else "public",
                                   "commit_boundary": "apply_to_working_tree_no_commit",
                                   "risk_category": self._risk_category(led, fids)},
                          "risk_category_semantics": "descriptive label derived from finding_class; NOT authorization-bearing"},
            "byte_identity": {"convention": "governed _state write is canonical LF; PROMOTE re-materializes per policy",
                              "canonical_preimage_sha256": pre_raw, "canonical_postimage_sha256": post_raw,
                              "source_bytes_sha256": byte_model.get("source_bytes_sha256"),
                              "source_line_endings": byte_model["source_line_endings"],
                              "utf8_bom": byte_model["utf8_bom"],
                              "output_line_ending_policy": byte_model["output_line_ending_policy"],
                              "expected_output_bytes_sha256": expected_output},
            "declarative_change": {**dc, "declared_preimage_sha256": pre_raw, "declared_postimage_sha256": post_raw,
                                   "course_target": course_target, "finding_refs": list(fids),
                                   "required_checks": required_checks,
                                   "rollback_preimage_location": "preimages/" + self.op_id + "-batch"},
            "apply_gate": ("apply requires a preview-bound write authorization (materialize it with `approve`, or a "
                           "SEPARATE human-authored write_authorization grant) covering this exact preview"
                           + ("; findings %s are awaiting_human (gated on their question)" % gated if gated else "")),
        }

    def _postimage_text(self, run, dc):
        """Re-derive the canonical postimage TEXT from the stored declarative change over the current working copy
        (for the expected-output-bytes computation; identical to what apply materializes into the sandbox)."""
        preimage = wb.read_text(wb.artifact_full(run, self.artifact_ref))
        return self._apply_declarative(preimage, dc)

    # ---- the SEPARATE, human-authored write-authorization grant (the ONLY source of write authority) ----
    def _load_write_grant(self):
        """Load + validate the SEPARATE human-authored write-authorization grant the spec REFERENCES. Returns the
        grant dict, or None if the op has no grant (read-only). A spec may reference the grant but may NEVER author
        it, and a read-only real-operation authorization can never become write by editing the spec or the state:
        the grant is a distinct human-authored file, matched to THIS operation, with its own writable scope."""
        ref = self.spec.get("write_authorization_ref")
        if not ref:
            return None
        if os.path.basename(str(ref)) in ceos.GENERATED_RECORDS or "/working/" in str(ref).replace("\\", "/"):
            raise ExternalOpError("write_authorization_ref may not point at a generated/state record: %s" % ref)
        p = os.path.join(self.run, ref)
        if not os.path.exists(p):
            raise ExternalOpError("write-authorization grant not found: %s (a write requires a SEPARATE human-authored grant)" % ref)
        g = wb.load_yaml(p)
        if not isinstance(g, dict):
            raise ExternalOpError("write-authorization grant is not a mapping")
        if ceos._scan_code(g):
            raise ExternalOpError("write-authorization grant contains executable code (a grant is a data record)")
        if g.get("schema_type") != GRANT_SCHEMA:
            raise ExternalOpError("write-authorization grant has wrong schema_type %r (expected %r)" % (g.get("schema_type"), GRANT_SCHEMA))
        if g.get("write_authorized") is not True:
            raise ExternalOpError("write-authorization grant does not affirmatively set write_authorized: true")
        if g.get("operation_id") != self.op_id:
            raise ExternalOpError("write-authorization grant is for operation %r, not %r (a grant for another operation)" % (g.get("operation_id"), self.op_id))
        who = str(g.get("authorized_by") or "")
        if ceos.non_human_authorizer(who, self.op_id):
            raise ExternalOpError("write-authorization grant has no genuine human authorizer (a machine/state/report may not grant a write): %r" % who)
        for f in ("authorization_ref", "date", "owner_lane", "target_surface", "authorization_ceiling"):
            if not str(g.get(f) or "").strip():
                raise ExternalOpError("write-authorization grant missing %s" % f)
        gscope = g.get("writable_scope")
        if not isinstance(gscope, list) or not gscope:
            raise ExternalOpError("write-authorization grant has an empty/absent writable_scope")
        for w in gscope:
            if not ceos._is_relative_safe(w):
                raise ExternalOpError("write-authorization grant writable path escapes the root/is absolute: %r" % w)
            full = os.path.realpath(os.path.join(self.artifact_root, w))
            try:
                inside = os.path.commonpath([full, os.path.realpath(self.artifact_root)]) == os.path.realpath(self.artifact_root)
            except ValueError:
                inside = False
            if not inside:
                raise ExternalOpError("write-authorization grant writable path resolves outside artifact_root: %r" % w)
        if g.get("owner_lane") != self.batch_owner:
            raise ExternalOpError("grant owner_lane %r != the operation owner lane %r" % (g.get("owner_lane"), self.batch_owner))
        if g.get("target_surface") != self.target_surface:
            raise ExternalOpError("grant target_surface %r != the operation target_surface %r" % (g.get("target_surface"), self.target_surface))
        if AUTH_RANK.get(g.get("authorization_ceiling"), 99) > AUTH_RANK.get(self.ceiling, 0):
            raise ExternalOpError("grant authorization_ceiling %r exceeds the operation ceiling %r" % (g.get("authorization_ceiling"), self.ceiling))
        cs = g.get("change_scope")   # the grant MUST name its own non-empty change/finding scope (no fail-open)
        if not isinstance(cs, dict) or not (cs.get("finding_refs") or []):
            raise ExternalOpError("write-authorization grant must name a non-empty change_scope.finding_refs (its own finding scope)")
        if not str(cs.get("target") or "").strip():
            raise ExternalOpError("write-authorization grant change_scope must name a target")
        # The named private-content grant is keyed to the AP LANE, not to the private surface
        # (docs/run-model.md section 3a rule 2): an Authoring-private write is authoring SUPPORT and needs
        # none, and the path guard in enforce_owner_scope / check:polish_change_batch is what keeps that
        # true. An UNGOVERNED lane on a private surface still demands one — fail closed, never guess.
        _needs_grant = (self.batch_owner == "assessment_production"
                        or (self.batch_owner is None and self.target_surface == "private"))
        if _needs_grant and not self.spec.get("private_content_grants"):
            raise ExternalOpError("a private ASSESSMENT write requires a named private-content grant "
                                  "(independent of the write authorization)")
        # --- provenance of the DECISION vs the MATERIALIZATION (a record of a human decision is never claimed
        # to be hand-authored). The digest MATCH itself is enforced in apply (it needs the previewed batch). ---
        ds = g.get("decision_source")
        if ds is not None and ds not in DECISION_SOURCES:
            raise ExternalOpError("write-authorization grant decision_source %r is not one of %s" % (ds, list(DECISION_SOURCES)))
        if ds == "direct_human_approval" and not str(g.get("recorded_by") or "").strip():
            raise ExternalOpError("a direct_human_approval grant must record recorded_by (the interface that materialized it)")
        dm = g.get("decision_maker")
        if dm is not None and ceos.non_human_authorizer(str(dm), self.op_id):
            raise ExternalOpError("write-authorization grant decision_maker %r is not a genuine human" % dm)
        # EXACT-PREVIEW BINDING IS MANDATORY for every general external write grant (the legacy digest-optional
        # bypass is removed): a grant with no exact preview digest fails closed. The digest MATCH is enforced in
        # apply (it needs the previewed batch); here we require it be present + well-formed.
        apid = g.get("authorized_preview_id")
        if not apid or not re.match(r"^[0-9a-f]{64}$", str(apid)):
            raise ExternalOpError("write-authorization grant must name authorized_preview_id (the exact canonical "
                                  "preview digest) — a general external write is preview-bound; a grant without it is refused")
        return g

    def _record_write_authorization(self, run, grant, batch):
        """Record the human write authorization as a passed_by_human decision (never fabricated; append-only). It
        carries the authorized_preview_id (the exact-preview binding) + the decision/materialization provenance,
        and names the linked substantive-answer decision (EXT-HD) when one exists — the two events stay distinct."""
        path = wb.sp(run, wb.HUMAN_DECISION_TRACE)
        existing = (wb.load_yaml(path).get("decisions", []) if os.path.exists(path) else [])
        answer_link = next((d.get("decision_id") for d in existing
                            if d.get("decision_id") == "EXT-HD" and d.get("status") == "passed_by_human"), None)
        decisions = [d for d in existing if d.get("decision_id") != "EXT-WA"]
        cs = grant.get("change_scope") or {}
        src = grant.get("decision_source") or "explicit_grant_file"
        how = ("a plain-language human approval, materialized by %s" % (grant.get("recorded_by") or RECORDED_BY)) \
            if src == "direct_human_approval" else "a SEPARATE human-authored write_authorization grant (%s)" % self.spec.get("write_authorization_ref")
        decisions.append({
            "decision_id": "EXT-WA", "decision_type": "external_write_authorization",
            "prepared_evidence": "%s authorized the owner-scoped write of %s for findings %s, bound to preview %s%s"
                                 % (how, cs.get("target"), batch.get("selected_fixes"),
                                    (batch.get("preview_digest") or "-")[:16] + "..",
                                    (" (linked substantive answer %s)" % answer_link) if answer_link else ""),
            "status": "passed_by_human", "decision_maker": grant.get("authorized_by"),
            "decision_source": src, "recorded_by": grant.get("recorded_by"),
            "authorized_preview_id": grant.get("authorized_preview_id") or batch.get("preview_digest"),
            "linked_answer_decision": answer_link,
            "date": grant.get("date", self.date), "scope": "write of %s (findings %s) only" % (cs.get("target"), batch.get("selected_fixes"))})
        wb.save_human_decision_trace(run, wb.build_human_decision_trace(
            decisions, "external write authorization: bound to an exact preview digest; the human DECIDES and the "
                       "interface MATERIALIZES the record — automation never self-grants a write."))

    # ---- plain-language approval capture (materialize the preview-bound authorization record) ----------
    @staticmethod
    def _is_affirmative(response):
        """A concise human response is affirmative unless it is (or contains) a decline. `approve` refuses a blank
        response before this is consulted, so no affirmative is ever assumed here."""
        r = str(response or "yes").strip().lower()
        if any(t in r for t in DECLINE_TOKENS):
            return False
        return any(t in r for t in AFFIRM_TOKENS) or r == ""

    def approve(self, run, decision_maker, response, answer_text=None):
        """Record a human approval of the CURRENTLY-DISPLAYED preview as a durable, preview-bound authorization —
        WITHOUT the operator hand-writing YAML, repeating ids/lanes/ceilings, or restating hashes. The human
        supplies the decision (`decision_maker` + an affirmative `response`, and `answer_text` if a question is
        open); the interface MATERIALIZES the grant + records the linked, typed events. It does NOT apply — Apply
        stays a separate, digest-verified step (`apply`).

        `response` is REQUIRED and is the human's literal answer, recorded as given in the grant's
        authorization_ref (CURR-HARNESS-V1-AUDIT-FIX-001: it used to default to "yes", so an approval could be
        recorded in words nobody said). A blank response is refused before anything is read or written."""
        if ceos.non_human_authorizer(str(decision_maker or ""), self.op_id):
            raise ExternalOpError("approve requires a genuine human decision_maker (--by); a machine/state/report may not approve a write")
        if not str(response or "").strip():
            raise ExternalOpError("approve requires the human's literal response (--response); it is recorded exactly "
                                  "as given and an approval is never assumed")
        if not self._is_affirmative(response):
            self._record_decline(run, decision_maker, response)
            raise ExternalOpError("approval declined (%r) — nothing authorized; the preview stands, unapplied" % response)
        rec = wb.resume(run, self.root, self.selection, verify="discovery")
        self._bind_resolution(rec["resolved_run_plan"])
        ws, led = rec["workspace"], rec["ledger"]
        self._assert_canonical_working_copy(run)
        if not os.path.exists(wb.sp(run, wb.CHANGE_BATCH)):
            raise ExternalOpError("approve requires a PREVIEWED change batch — run `preview` first")
        batch = wb.load_yaml(wb.sp(run, wb.CHANGE_BATCH))
        if batch.get("lifecycle") != "previewed":
            raise ExternalOpError("approve requires a PREVIEWED change batch (lifecycle=%r) — run `preview` first" % batch.get("lifecycle"))
        ref = self.spec.get("write_authorization_ref")
        if not ref:
            raise ExternalOpError("the operation spec declares no write_authorization_ref — the interface cannot materialize an approval (a read-only operation)")
        # coherence: one approval may cover this batch only if it is a single coherent authorization unit.
        ok, why = wb.change_batch_coherent([(batch.get("coherence") or {}).get("axes") or {}])
        if not ok:
            raise ExternalOpError("cannot approve as one batch: %s" % why)
        # RECOMPUTE the digest fresh over the reviewed change + current preimage; approve the EXACT current preview.
        rr = self._repair_record_data()
        preimage = wb.read_text(wb.artifact_full(run, self.artifact_ref))
        postimage, dc_fresh = self._derive_postimage(preimage, rr)
        post_raw = pe.sha256_bytes(postimage.encode("utf-8"))
        pre_raw = pe.sha256_bytes(pe.read_bytes(wb.artifact_full(run, self.artifact_ref)))
        dc_fresh2 = dict(dc_fresh); dc_fresh2["course_target"] = rr.get("target_file")
        digest = self._preview_digest(dc_fresh2, batch.get("selected_fixes", []), pre_raw, post_raw,
                                      self._byte_model(ws), self._required_checks(rr))
        if batch.get("preview_digest") != digest:
            raise ExternalOpError("the displayed preview has changed since it was rendered — re-run `preview` before approving")
        # (1) the SUBSTANTIVE answer (a distinct human event), when a question is open on a selected finding
        answered = self._record_open_answers(run, ws, led, batch, decision_maker, answer_text)
        wb.save_workspace(run, ws); wb.save_ledger(run, led)
        # (2) MATERIALIZE the preview-bound write authorization grant (the human decides; the interface writes it)
        grant = self._materialize_grant(run, ref, batch, decision_maker, digest, response)
        self._record_write_authorization(run, grant, batch)
        return {"authorized_preview_id": digest, "grant_ref": ref, "decision_maker": decision_maker,
                "answered_findings": answered, "selected_fixes": batch.get("selected_fixes")}

    def _record_open_answers(self, run, ws, led, batch, decision_maker, answer_text):
        """Record a scoped human answer for each SELECTED finding still awaiting_human — a distinct passed_by_human
        answer event, linked to (but never merged with) the write authorization. Requires --answer for the content."""
        awaiting = [fid for fid in batch.get("selected_fixes", [])
                    if wb.get_finding(led, fid).get("disposition") == "awaiting_human"]
        if not awaiting:
            return []
        if not str(answer_text or "").strip():
            raise ExternalOpError("finding(s) %s await a human answer — supply --answer \"<the intended meaning>\" "
                                  "so the substantive decision is recorded distinctly from the write approval" % awaiting)
        for fid in awaiting:
            q = next((x for x in ws.get("active_questions", [])
                      if x.get("finding_ref") == fid and x.get("status") == "awaiting_human"), None)
            answer = {"answer_id": "HA-" + fid, "finding_ref": fid,
                      "question_ref": q.get("question_id") if q else None, "answered_by": decision_maker,
                      "date": self.date, "scope": "finding %s only" % fid, "answer": answer_text}
            did, dt = self.answer_decision
            wb.record_human_answer(run, ws, led, answer, self.date, decision_id=did, decision_type=dt)
        return awaiting

    def _materialize_grant(self, run, ref, batch, decision_maker, digest, response):
        """Write the durable polish_write_authorization grant derived ENTIRELY from the previewed batch + spec and
        bound to the preview digest. The record captures the human DECISION; recorded_by names the interface that
        materialized it (never claimed hand-authored). apply re-validates it independently via _load_write_grant."""
        m = batch.get("baseline_manifest", [{}])[0]
        course_target = m.get("course_target")
        grant = {
            "schema_type": GRANT_SCHEMA, "operation_id": self.op_id, "write_authorized": True,
            "authorized_by": decision_maker, "decision_maker": decision_maker,
            "decision_source": "direct_human_approval", "recorded_by": RECORDED_BY,
            "authorization_ref": "direct human approval via the operator interface of preview %s (response: %r)" % (digest[:16] + "..", str(response)),
            "date": self.date, "owner_lane": batch.get("owner_lane"), "target_surface": batch.get("target_surface"),
            "authorization_ceiling": self.ceiling, "authorized_preview_id": digest,
            "writable_scope": [course_target],
            "change_scope": {"finding_refs": list(batch.get("selected_fixes", [])), "target": course_target},
        }
        p = os.path.join(run, ref)
        os.makedirs(os.path.dirname(p) or run, exist_ok=True)
        wb.dump_yaml(grant, p)
        return grant

    def _record_decline(self, run, decision_maker, response):
        """Record a declined approval as a deferred_with_reason decision (never applied; the preview is retained)."""
        if not os.path.exists(wb.sp(run, wb.WORKSPACE)):
            return
        path = wb.sp(run, wb.HUMAN_DECISION_TRACE)
        decisions = [d for d in (wb.load_yaml(path).get("decisions", []) if os.path.exists(path) else [])
                     if d.get("decision_id") != "EXT-WA"]
        decisions.append({"decision_id": "EXT-WA-DECLINED", "decision_type": "external_write_authorization",
                          "prepared_evidence": "the human declined to approve the previewed write (%r); nothing applied" % str(response),
                          "status": "deferred_with_reason", "decision_maker": decision_maker,
                          "date": self.date, "scope": "no write authorized"})
        wb.save_human_decision_trace(run, wb.build_human_decision_trace(
            decisions, "a declined write approval: the human decided NOT to authorize; the preview is retained, unapplied."))

    # ---- progressive disclosure: normal / detailed / audit views over one durable state ----------------
    def decision_views(self, run):
        """Derive the three disclosure levels from the SAME durable state. `normal` is the decision summary the
        ordinary interaction shows; `detailed` adds diffs/findings/checks; `audit` adds hashes/digest/manifest/
        authorization record/state transitions. Read-only."""
        ws = wb.load_workspace(run)
        led = wb.load_ledger(run)
        bl = wb.load_baseline(run)
        batch = wb.load_yaml(wb.sp(run, wb.CHANGE_BATCH)) if os.path.exists(wb.sp(run, wb.CHANGE_BATCH)) else {}
        hdt = wb.sp(run, wb.HUMAN_DECISION_TRACE)
        decisions = wb.load_yaml(hdt).get("decisions", []) if os.path.exists(hdt) else []
        manifest = batch.get("baseline_manifest") or []
        dc = batch.get("declarative_change") or {}
        bi = batch.get("byte_identity") or {}
        applied = batch.get("lifecycle") in ("applied", "rechecked")
        unresolved = [f.get("finding_id") for f in led.get("findings", [])
                      if f.get("finding_class") in ("interpretive", "correctness_sensitive", "assessment_sensitive",
                                                     "human_reserved") and f.get("disposition") not in ("resolved", "suppressed", "rejected")]
        approved = next((d for d in decisions if d.get("decision_id") == "EXT-WA"), None)
        la = batch.get("live_artifact") or {}
        change_word = {"replacement": "exact text replacement", "unified_diff": "unified-diff patch"}.get(dc.get("kind"), dc.get("kind"))
        normal = {
            "summary": ("This will modify the course working tree. No commit or publication is included."
                        if (batch and not applied) else
                        ("The course working tree was modified. No commit or publication was included." if applied else None)),
            "files_affected": [m.get("course_target") for m in manifest] or [],
            "change_type": change_word, "change_count": len(manifest),
            "public_or_private": self.target_surface,
            "private_access_used": bool(self.spec.get("private_content_grants")),
            "working_tree_will_change": bool(batch) and not applied,
            "working_tree_modified": bool(applied and la.get("state") == "applied"),
            "commit_or_publish_included": False,   # Apply modifies the working tree ONLY; commit/publish are separate
            "reversible": True,
            "unresolved_human_sensitive": unresolved,
            "approved": bool(approved), "authorized_preview_id": batch.get("preview_digest"),
            "applied": applied,
            "question": ("Apply these changes?" if (batch and not approved) else None),
        }
        detailed = {
            "reasons": [{"finding_id": f.get("finding_id"), "finding_class": f.get("finding_class"),
                         "evidence": f.get("evidence"), "disposition": f.get("disposition")} for f in led.get("findings", [])],
            "diff": next((p.get("body") for p in (batch.get("preview") or []) if p.get("kind") == "diff"), None),
            "required_checks": dc.get("required_checks"),
            "recheck_result": batch.get("recheck_result"),
            "open_questions": [q for q in (ws.get("active_questions") or []) if q.get("status") == "awaiting_human"],
            "warnings": {"course_working_tree": self.git_report()},
        }
        audit = {
            "preview_digest": batch.get("preview_digest"),
            "byte_identity": bi,
            "baseline": {"discovery_hash": bl.get("discovery_hash"), "repaired_hash": bl.get("repaired_hash")},
            "baseline_manifest": manifest,
            "declarative_change": {k: dc.get(k) for k in ("kind", "declared_preimage_sha256", "declared_postimage_sha256", "course_target")},
            "authorization_record": approved,
            "decisions": decisions,
            "lifecycle": batch.get("lifecycle"),
            "rollback_info": batch.get("rollback_info"),
            "sandbox": batch.get("sandbox"),
            "live_artifact": {k: v for k, v in la.items() if k != "live_batch"},   # omit the nested batch echo
            "sandbox_vs_live": {"sandbox_target": (batch.get("sandbox") or {}).get("target") or (manifest[0].get("target_file") if manifest else None),
                                "live_course_target": la.get("target") or (manifest[0].get("course_target") if manifest else None),
                                "note": "Prepare touches only the _state sandbox; Apply writes the live artifact-root "
                                        "working tree (governed, atomic, exact-byte reversible). Commit / publish / "
                                        "deploy / LMS are NOT included in Apply — they are separate, later authority."},
        }
        return {"normal": normal, "detailed": detailed, "audit": audit}

    # ---- live artifact-root write (through the shared workbench; TOCTOU + atomic + governed rollback) ----
    def _live_abspath(self, course_target):
        """Resolve the LIVE artifact-root target and fail closed on ANY escape: lexical `..` / absolute path,
        an excluded/private (case-folded) path, a symlink target, or a realpath that escapes the artifact root
        (defeats symlink / Windows junction / reparse-point redirection). Returns the resolved absolute path."""
        if not ceos._is_relative_safe(course_target):
            raise ExternalOpError("live target %r is absolute or escapes the artifact root (lexical)" % course_target)
        if ceos._matches_excluded(course_target, self.excluded_paths):
            raise ExternalOpError("live target %r is an excluded/private path" % course_target)
        full = os.path.join(self.artifact_root, course_target)
        if not os.path.exists(full):
            raise ExternalOpError("live target does not exist in the artifact root: %s" % course_target)
        if os.path.islink(full):
            raise ExternalOpError("live target %r is a symbolic link — refusing (write only a real file)" % course_target)
        aroot = os.path.realpath(self.artifact_root)
        real = os.path.realpath(full)
        try:
            contained = os.path.commonpath([real, aroot]) == aroot
        except ValueError:                          # different drives (Windows) -> definitively outside
            contained = False
        if not contained:
            raise ExternalOpError("live target %r resolves outside the artifact root (symlink/junction/escape) — refusing" % course_target)
        # a reparse point (junction / symlink) ANYWHERE in the path must not redirect the physical write to a
        # DIFFERENT in-root path than the approved lexical target, and never into an EXCLUDED/private subtree. The
        # lexical exclusion check above is not enough: `notes/page.qmd` with a junction notes->holds resolves into the
        # excluded `holds/`. Re-check exclusion AND require the resolved relpath equal the approved target.
        rel_real = os.path.relpath(real, aroot).replace(os.sep, "/")
        if rel_real.lower() != _norm(course_target).lower():
            raise ExternalOpError("live target %r resolves via a reparse point to a different in-root path %r — refusing"
                                  % (course_target, rel_real))
        if ceos._matches_excluded(rel_real, self.excluded_paths):
            raise ExternalOpError("live target %r resolves into an excluded/private path %r — refusing" % (course_target, rel_real))
        return real

    def _live_batch(self, batch, course_target, live_pre_raw, live_pre_size):
        """A DISTINCT workbench batch rooted at the ARTIFACT ROOT (not _state); its preimage archive lives under
        _state/polish/<run>/preimages/<op>-live so governed rollback restores exact bytes WITHOUT git. Its manifest
        binds the live preimage to the PREVIEWED source identity, so the workbench's verify_preimages is the
        immediate-before-write TOCTOU gate."""
        return {"batch_id": self.op_id + "-live", "workspace_ref": batch.get("workspace_ref"),
                "ledger_ref": batch.get("ledger_ref"), "selected_fixes": list(batch.get("selected_fixes", [])),
                "owner_lane": batch["owner_lane"], "target_surface": batch["target_surface"],
                "authorization": dict(batch.get("authorization") or {}),
                "baseline_manifest": [{"target_file": course_target, "preimage_hash": live_pre_raw,
                                       "size": live_pre_size, "owner": batch["owner_lane"]}],
                "governed_by": GOVERNED_BY, "lifecycle": "drafted"}

    def _apply_live(self, run, batch, postimage_text, byte_model, course_target, sandbox_canon_pre):
        """Write the approved postimage into the LIVE artifact-root working tree. The TOCTOU reference hashes come
        from TRUSTED / digest-bound state — the workspace source identity (byte_model, set at open) and the
        digest-bound sandbox canonical preimage (sandbox_canon_pre, which IS an input to the preview digest the grant
        authorizes) — NOT from the persisted (untrusted _state) change batch. It re-reads the live target NOW and
        verifies its raw + canonical preimage still equal those trusted references; recomputes the expected output
        from the REVIEWED postimage; writes atomically through the workbench (which archives the exact live preimage
        + hash-gates); verifies the live raw-byte postimage == the recomputed expected output. On ANY failure the
        workbench restores the exact live bytes and we fail closed. Returns (live_batch, actual_live_postimage)."""
        self._live_abspath(course_target)           # escape / symlink / junction / exclusion guards (fail closed)
        src_id = byte_model.get("source_bytes_sha256")     # trusted: the source identity recorded at open
        canon_id = sandbox_canon_pre                        # digest-bound: the sandbox canonical preimage (in the digest)
        if not (src_id and canon_id):
            raise ExternalOpError("previewed byte-identity is incomplete — refusing a live write")
        # the persisted batch is UNTRUSTED _state: require its byte-identity references AGREE with the trusted /
        # digest-bound state (a tampered byte_identity that pre-approves the current out-of-band live bytes is caught).
        bi = batch.get("byte_identity") or {}
        if bi.get("source_bytes_sha256") != src_id or bi.get("canonical_preimage_sha256") != canon_id:
            raise ExternalOpError("the previewed byte-identity disagrees with the trusted workspace/digest state — refusing (tampered _state)")
        # RECOMPUTE the expected live output from the REVIEWED postimage + trusted policy (never trust the batch field)
        expected_out = le.expected_output_bytes_sha256(postimage_text, byte_model["output_line_ending_policy"],
                                                       byte_model["source_line_endings"], byte_model["utf8_bom"])
        full = os.path.join(self.artifact_root, course_target)
        live_bytes = pe.read_bytes(full)            # TOCTOU: the CURRENT live bytes, read immediately before writing
        if pe.sha256_bytes(live_bytes) != src_id:
            raise ExternalOpError("the live target changed since preview (raw preimage != trusted source identity) — refusing (TOCTOU)")
        try:
            live_canon_raw = le.sha256_bytes(le.to_canonical_text(live_bytes).encode("utf-8"))
        except le.LineEndingError as e:
            raise ExternalOpError("the live target has an unsupported/ambiguous representation: %s" % e)
        if live_canon_raw != canon_id:
            raise ExternalOpError("the live target's canonical text changed since preview (!= digest-bound preimage) — refusing")
        out_bytes = le.materialize(postimage_text, byte_model["output_line_ending_policy"],
                                   byte_model["source_line_endings"], byte_model["utf8_bom"])
        if pe.sha256_bytes(out_bytes) != expected_out:
            raise ExternalOpError("the materialized live output does not match the recomputed expected output — refusing")
        live_batch = self._live_batch(batch, course_target, src_id, len(live_bytes))

        def live_transform(_tf, _pre):
            return out_bytes                        # the EXACT approved output bytes (not re-derived from live)
        ar = wb.apply_change_batch(run, self.artifact_root, live_batch, live_transform, self.date)
        actual = ar["files_written"][0]["postimage_hash"]
        if actual != expected_out:
            wb.rollback_change_batch(run, self.artifact_root, live_batch)   # exact governed restore
            raise ExternalOpError("live postimage %s.. != expected %s.. — rolled back" % (actual[:12], expected_out[:12]))
        return live_batch, actual

    def _rollback_live(self, run, batch):
        """Restore the LIVE artifact-root target to its exact governed preimage from the _state archive (never git).
        Idempotent-safe: returns None if nothing was applied live. The persisted live_batch lives under _state and is
        UNTRUSTED, so a live ROLLBACK RE-APPLIES the same escape guards as a live APPLY: it hard-binds the write to
        the single approved course target (re-derived from the REVIEWED repair record — a tampered manifest/target
        cannot substitute another file) and re-runs the lexical/absolute/excluded/symlink/realpath-containment guards
        (a junction/symlink swap or a `../victim` manifest target fails closed rather than writing outside the root)."""
        la = batch.get("live_artifact") or {}
        lb = la.get("live_batch")
        if not lb:
            return None
        rr = self._repair_record_data() or {}
        ct = rr.get("target_file")                  # the APPROVED target, from the reviewed repair record (trusted)
        if not ct:
            raise ExternalOpError("cannot roll back the live artifact: no reviewed repair target")
        if [e.get("target_file") for e in (lb.get("baseline_manifest") or [])] != [ct]:
            raise ExternalOpError("live rollback manifest is not bound to the single approved target %r — refusing" % ct)
        self._live_abspath(ct)                       # lexical/absolute/excluded/symlink/realpath-containment (fail closed)
        restored = wb.rollback_change_batch(run, self.artifact_root, lb)
        la["state"] = "rolled_back"
        la["rollback_state"] = "exercised"
        la["live_batch"] = lb
        batch["live_artifact"] = la
        return restored

    def rollback(self, run):
        """Governed COMPLETE rollback for an external op: restore the LIVE artifact AND the sandbox from _state
        archives (never git), then reconcile the ledger + baseline. The CLI `rollback` delegates here for an
        external operation so a live write is always reversible by exact governed bytes."""
        batch = wb.load_yaml(wb.sp(run, wb.CHANGE_BATCH))
        live_restored = self._rollback_live(run, batch)
        sandbox_restored = wb.rollback_and_reconcile(run, run, batch)   # sandbox restore + ledger/baseline reconcile
        wb.save_change_batch(run, batch)
        return {"live": live_restored, "sandbox": sandbox_restored}

    # ---- authorized apply (workbench-routed, hash-gated; writes the sandbox AND the live artifact root) ----
    def apply(self, run):
        """Apply the ALREADY-PREVIEWED batch under a valid SEPARATE write-authorization grant. Re-resolves + binds,
        revalidates grant/owner/surface/writable-membership/finding-lifecycle/current-preimage/current-plan, asserts
        the recomputed postimage matches the previewed expectation, then performs the enforced hash-gated write
        THROUGH the workbench (on the sandboxed _state working copy — never the course). Fails closed everywhere."""
        rec = wb.resume(run, self.root, self.selection, verify="discovery")   # current plan + current preimage (fail closed)
        self._bind_resolution(rec["resolved_run_plan"])
        led, ws = rec["ledger"], rec["workspace"]
        self._assert_canonical_working_copy(run)          # sandbox working copy must be canonical LF
        if not os.path.exists(wb.sp(run, wb.CHANGE_BATCH)):
            raise ExternalOpError("apply requires a PREVIEWED change batch — preview first (no change batch on disk)")
        batch = wb.load_yaml(wb.sp(run, wb.CHANGE_BATCH))
        if batch.get("lifecycle") != "previewed":
            raise ExternalOpError("apply requires a PREVIEWED change batch (lifecycle=%r) — preview first; apply never regenerates the change" % batch.get("lifecycle"))
        grant = self._load_write_grant()
        if grant is None:
            raise ExternalOpError("apply refused: external operation %s has NO write-authorization grant — it is read-only. A write requires a preview-bound authorization (materialize it with `approve`, or a SEPARATE human-authored write_authorization record)." % self.op_id)
        # RE-DERIVE the change from the REVIEWED declarative repair_record over the CURRENT sandbox preimage, and refuse
        # if the previewed batch's stored change or its expected postimage differs — so a tampered PERSISTED batch (its
        # transform, declared postimage, or manifest path are all under _state) may never substitute a different change.
        rr = self._repair_record_data()
        course_target = rr.get("target_file")
        preimage = wb.read_text(wb.artifact_full(run, self.artifact_ref))
        postimage, dc_fresh = self._derive_postimage(preimage, rr)
        post_raw = pe.sha256_bytes(postimage.encode("utf-8"))
        dc = batch.get("declarative_change") or {}
        if (dc.get("kind"), dc.get("transforms"), dc.get("unified_diff"), dc.get("course_target")) != \
                (dc_fresh.get("kind"), dc_fresh.get("transforms"), dc_fresh.get("unified_diff"), course_target):
            raise ExternalOpError("the previewed change batch does not match the reviewed declarative repair record — refusing")
        if dc.get("declared_postimage_sha256") != post_raw:
            raise ExternalOpError("the previewed batch's expected postimage does not match the reviewed change over the current preimage — refusing (stale/altered)")
        # EXACT-PREVIEW BINDING: recompute the canonical preview digest FRESH from the reviewed change over the
        # current preimage; require the persisted batch AND (if named) the authorization to bind to THIS preview.
        pre_raw = pe.sha256_bytes(pe.read_bytes(wb.artifact_full(run, self.artifact_ref)))
        dc_fresh2 = dict(dc_fresh); dc_fresh2["course_target"] = course_target
        fresh_digest = self._preview_digest(dc_fresh2, batch.get("selected_fixes", []), pre_raw, post_raw,
                                            self._byte_model(ws), self._required_checks(rr))
        if batch.get("preview_digest") != fresh_digest:
            raise ExternalOpError("the previewed batch digest does not match the reviewed change over the current preimage — refusing (preview altered after preview)")
        apid = grant.get("authorized_preview_id")   # guaranteed present by _load_write_grant (preview-bound)
        if apid != fresh_digest:
            raise ExternalOpError("the write authorization names a different preview digest (%s.. != %s..) — refusing (the approval was for a different/earlier preview)" % (str(apid)[:12], fresh_digest[:12]))
        if batch.get("owner_lane") != grant["owner_lane"] or batch.get("target_surface") != grant["target_surface"]:
            raise ExternalOpError("previewed batch owner/surface does not match the write grant")
        if not _in_scope(course_target, grant["writable_scope"]):
            raise ExternalOpError("write target %r is not in the grant's writable scope %s" % (course_target, grant["writable_scope"]))
        if ceos._matches_excluded(course_target, self.excluded_paths):
            raise ExternalOpError("write target %r is an excluded/private path" % course_target)
        # finding scope: the grant MUST name a non-empty change scope (enforced in _load_write_grant) and every selected
        # finding must be within it — UNCONDITIONAL (no fail-open when the grant omits/empties change_scope).
        gfr = set((grant.get("change_scope") or {}).get("finding_refs") or [])
        if not set(batch.get("selected_fixes", [])).issubset(gfr):
            raise ExternalOpError("previewed batch selects findings outside the grant's change scope %s" % sorted(gfr))
        for fid in batch.get("selected_fixes", []):
            if wb.get_finding(led, fid).get("disposition") not in ("selected", "answered"):
                raise ExternalOpError("selected finding %s is not selectable (an unresolved/deferred/inspection finding may not be written)" % fid)
        # HARD-BIND the physical write to the SANDBOXED working copy: the batch manifest MUST be exactly the single
        # run-relative working copy (never a persisted '../..'-escaping path), and it must resolve strictly under run.
        if [e.get("target_file") for e in batch.get("baseline_manifest", [])] != [self.artifact_ref]:
            raise ExternalOpError("previewed batch manifest is not bound to the single sandbox working copy %r — refusing" % self.artifact_ref)
        full = os.path.realpath(wb.artifact_full(run, self.artifact_ref))
        try:
            contained = os.path.commonpath([full, os.path.realpath(run)]) == os.path.realpath(run)
        except ValueError:                        # different drives (Windows) -> definitively outside the sandbox
            contained = False
        if not contained:
            raise ExternalOpError("the physical write target escapes the workspace sandbox — refusing")

        def transform_fn(_tf, pre_bytes):
            return self._apply_declarative(pre_bytes.decode("utf-8"), dc_fresh).encode("utf-8")
        # (1) materialize the canonical _state postimage (the sandbox working copy) — internal preparation
        ar = wb.apply_change_batch(run, run, batch, transform_fn, self.date)   # enforced owner-scope + preimage hash-gate + disk preimages
        for fw in ar["files_written"]:                                        # verify EVERY written file, not just [0]
            if fw["postimage_hash"] != post_raw:
                wb.rollback_change_batch(run, run, batch)                      # bounded exact rollback; fail closed
                raise ExternalOpError("an applied file (%r) postimage != expected — rolled back" % fw.get("target_file"))
        # (2) write the LIVE artifact-root working tree (TOCTOU + atomic + verify + governed rollback). On ANY
        # failure, revert the sandbox too so the operation is all-or-nothing (nothing left applied).
        try:
            live_batch, live_actual = self._apply_live(run, batch, postimage, self._byte_model(ws), course_target, pre_raw)
        except (ExternalOpError, pe.PolishError, wb.WorkbenchError) as e:
            wb.rollback_change_batch(run, run, batch)
            wb.save_change_batch(run, batch)
            raise ExternalOpError("live artifact-root write failed (%s) — the sandbox was reverted; nothing applied" % e)
        batch["sandbox"] = {"target": self.artifact_ref, "preimage_sha256": pre_raw,
                            "postimage_sha256": ar["files_written"][0]["postimage_hash"], "state": "applied"}
        batch["live_artifact"] = {"artifact_root": _norm(self.spec["artifact_root"]), "target": course_target,
                                  "source_bytes_sha256": self._byte_model(ws).get("source_bytes_sha256"),
                                  "expected_output_bytes_sha256": live_actual,   # the VERIFIED live output (== recomputed expected)
                                  "actual_output_bytes_sha256": live_actual,
                                  "line_ending_policy": self._byte_model(ws)["output_line_ending_policy"],
                                  "state": "applied", "rollback_state": "available", "live_batch": live_batch}
        wb.save_change_batch(run, batch)
        self._record_write_authorization(run, grant, batch)
        return batch, ar

    def _resolve_selected(self, led, batch, recheck):
        """Resolve ONLY the batch's selected findings (with change-batch + recheck evidence). A deferred/unselected
        finding is NEVER silently marked repaired."""
        for fid in batch.get("selected_fixes", []):
            f = wb.get_finding(led, fid)
            if f.get("disposition") == "resolved" and batch["batch_id"] in (f.get("change_batch_refs") or []):
                # RE-verification of the batch that already resolved this finding: append the fresh recheck
                # evidence instead of re-resolving. Re-running the checks must be repeatable, and the new
                # evidence is what proves the closure still holds; a second transition would be a lie about
                # what happened. A finding resolved by a DIFFERENT batch still falls through and is refused.
                f.setdefault("recheck_history", []).append(recheck)
                continue
            if f.get("disposition") not in ("selected", "answered"):
                raise ExternalOpError("finding %s is not selectable for repair (disposition=%s)" % (fid, f.get("disposition")))
            wb.transition_finding(led, fid, "resolved", change_batch_ref=batch["batch_id"], recheck=recheck)
        for f in led.get("findings", []):
            if f["finding_id"] not in batch.get("selected_fixes", []) and f.get("disposition") == "resolved":
                raise ExternalOpError("non-selected finding %s is resolved — refusing (a deferred/unselected finding is never silently repaired)" % f["finding_id"])

    RECHECK_LEDGER = "recheck_receipts.yml"

    def _append_recheck_episode(self, run, receipts, handoff, batch, profile, ctx):
        """Record ONE recheck episode in the run's APPEND-ONLY ledger.

        The prior ledger is loaded and re-verified before anything is written: `pc.append_episode` refuses
        to extend a history that was edited, so a rewritten earlier episode is caught here rather than
        being laundered by the append that follows it. Nothing is ever removed — an episode that later
        goes stale is superseded by sequence, not deleted.
        """
        path = wb.sp(run, self.RECHECK_LEDGER)
        prior = wb.load_yaml(path) if os.path.exists(path) else {}
        episodes = list((prior or {}).get("episodes") or [])
        if not episodes and (prior or {}).get("receipts"):
            # A ledger written before episodes existed carries a bare receipt list. Adopt it as episode 0
            # rather than discarding it: it is real evidence of a real dispatch. The first well-formed
            # receipt supplies the basis — indexing blindly would raise on a ledger whose `receipts` key
            # holds anything other than records, and a malformed prior ledger must fail as a refusal
            # rather than as an AttributeError.
            rows = [r for r in (prior.get("receipts") or []) if isinstance(r, dict)]
            if not rows:
                raise ExternalOpError(
                    "the recheck ledger at %s carries a `receipts` key that holds no records — it cannot "
                    "be adopted as prior evidence, and appending past it would silently discard whatever "
                    "is there" % self.RECHECK_LEDGER)
            legacy = pc._synthetic_episode(rows, handoff, batch, profile, rows[0].get("live_target"),
                                           rows[0].get("live_postimage_sha256"), date=None)
            if legacy:
                episodes = [legacy]
        seq = (max(int(e.get("episode_seq", -1)) for e in episodes) + 1) if episodes else 0
        episode = pc.build_episode(receipts, handoff, batch, profile, ctx, seq,
                                   prev_episode_digest=(episodes[-1].get("episode_digest")
                                                        if episodes else None),
                                   repair_operation_id=self.op_id, date=self.date)
        episodes = pc.append_episode(episodes, episode)
        wb.dump_yaml({"episodes": episodes,
                      # The flattened receipts of the CURRENT governing episode are retained under the
                      # historical key so a reader (or a pre-ledger consumer) still finds them. They are a
                      # projection of the ledger, never a second source of truth.
                      "receipts": episodes[-1]["receipts"],
                      "note": ("APPEND-ONLY durable evidence of what the required checks actually did, one "
                               "episode per recheck dispatch. Each episode records the BASIS it ran "
                               "against; each receipt is RE-VERIFIED against the handoff, the applied "
                               "batch, the pinned profile, and the live artifact before it can support a "
                               "closure. Episodes are superseded by sequence, never deleted.")},
                     path)
        return episode

    # ---- focused rechecks over the APPLIED artifact; leaves the repair applied (rollback available) ----
    def run_recheck(self, run):
        rec = wb.resume(run, self.root, self.selection)
        self._bind_resolution(rec["resolved_run_plan"])
        ws, led = rec["workspace"], rec["ledger"]
        batch = wb.load_yaml(wb.sp(run, wb.CHANGE_BATCH))
        # `rechecked` is accepted as well as `applied`: re-verification must be REPEATABLE. The checks are
        # computed from the live artifact and the reviewed repair record every time, so running them again
        # is how a closure claimed earlier is re-tested against the artifact as it is now — and how a file
        # that drifted after a passing recheck is caught rather than remembered as fine.
        if batch.get("lifecycle") not in ("applied", "rechecked"):
            raise ExternalOpError("no applied change batch to recheck (lifecycle=%r) — apply first" % batch.get("lifecycle"))
        dc = batch.get("declarative_change") or {}
        applied_text = wb.read_text(wb.artifact_full(run, self.artifact_ref))
        applied_raw = pe.sha256_bytes(pe.read_bytes(wb.artifact_full(run, self.artifact_ref)))
        applied_hash = wb.artifact_hash(run, self.artifact_ref)
        scope_ok = wb.owner_scope_ok(batch)   # re-assert owner-scope/boundary via the workbench (not the raw engine)
        postimage_ok = applied_raw == dc.get("declared_postimage_sha256")   # sandbox canonical == approved postimage
        anchors_gone = self._anchors_absent(applied_text, dc)
        keyfree = not self._key_leaks(applied_text)
        # LIVE integrity: the intended live result must still hold EXACTLY the approved output bytes (the checks run
        # against the applied result; a live file tampered between apply and recheck fails closed here).
        la = batch.get("live_artifact") or {}
        lfull = os.path.join(self.artifact_root, la.get("target")) if la.get("target") else None
        live_ok = bool(lfull) and os.path.exists(lfull) and pe.sha256_file(lfull) == la.get("expected_output_bytes_sha256")

        # ---- TRUSTED DISPATCH of the checks this repair actually REQUIRED ------------------------
        # Before this, `required_checks` was digest-bound and never iterated: a check could be declared
        # required and never run while a different one ran and was never required, and the report printed
        # the two lists side by side so satisfaction was implied. Now every required id is resolved through
        # the code-defined registry in polish_closure and EXECUTED, and the receipts are what closure reads.
        # ANY refusal from here on happens AFTER the live write. It must take the same fail-closed
        # path as a failing check — revert live + sandbox — or a governed refusal would be strictly
        # worse than a failure: the write stands, unverified, with the mandatory recheck bypassed.
        try:
            handoff = self._repair_handoff()
            profile = self._pinned_profile(handoff)
            # BOTH sources of obligation count, and neither may shed the other's. The repair record's
            # required_checks are bound into the preview digest — they are what the HUMAN approved — while the
            # handoff carries what the inspection says must hold. Dispatching only one of them silently drops
            # the other: a handoff naming fewer checks than the approved repair record would let the approver's
            # requirements vanish while the run still reported success.
            rr_required = sorted({pc.resolve_check_id(c)[0]
                                  for c in self._required_checks(self._repair_record_data() or {})})
            required = sorted(set(rr_required) | set((handoff or {}).get("required_checks") or []))
            if handoff is not None:
                shed = sorted(set(rr_required) - set(handoff.get("required_checks") or []))
                if shed:
                    raise ExternalOpError(
                        "the repair handoff does not carry check(s) the APPROVED repair record requires: %s — "
                        "a requirement the human saw in the preview may not be dropped by the handoff. Fail "
                        "closed rather than quietly verifying less than was approved." % shed)
            eff_handoff = handoff or pc.build_handoff(
                source_operation_id=self.op_id, finding=({"finding_id": (dc.get("finding_refs") or ["unknown"])[0]}),
                analyzer_id="external_operation", profile=profile,
                artifact_root_id=os.path.basename(os.path.realpath(self.artifact_root).rstrip("/\\")),
                target=(batch.get("live_artifact") or {}).get("target") or dc.get("course_target"),
                owner_lane=self.owner_lane, target_surface=self.target_surface,
                required_checks=required, date=self.date)
            ctx = pc.build_check_context(
                eff_handoff, batch, self.artifact_root,
                (batch.get("live_artifact") or {}).get("target") or dc.get("course_target"),
                profile=profile, owner_scope_ok=scope_ok,
                sandbox_canonical_sha256=applied_raw, key_leaks=self._key_leaks(applied_text))
            receipts = pc.dispatch_required_checks(eff_handoff, ctx, self.op_id, batch["batch_id"],
                                                   profile=profile, date=self.date)
            # A recheck is REPEATABLE (`rechecked` is accepted above as an input lifecycle), so the durable
            # evidence is an APPEND-ONLY ledger of episodes rather than a slot that the next recheck
            # overwrites. Overwriting destroyed exactly the history closure needs: whether this repair
            # failed once and then held, or held once and then broke, collapsed to "the last thing
            # written" and could not be told apart afterwards. Note the ledger is appended to on a FAILING
            # recheck too — the rollback below reverts the artifact, not the record that the attempt
            # happened.
            self._append_recheck_episode(run, receipts, eff_handoff, batch, profile, ctx)
        except (ExternalOpError, pc.ClosureError, wb.WorkbenchError, pe.PolishError) as e:
            self._rollback_live(run, batch)
            wb.rollback_change_batch(run, run, batch)
            wb.save_change_batch(run, batch)
            wb.save_workspace(run, ws)
            raise ExternalOpError("the required-check dispatch could not complete (%s) — the live "
                                  "artifact + sandbox were reverted; nothing resolved" % e)

        def gs(x):
            return "passed_automated" if x else "warning"
        recheck_result = [
            {"batch_ref": batch["batch_id"], "check_id": "check:polish_change_batch", "gate_status": gs(scope_ok), "date": self.date},
            {"check_id": "check:external_repair_applied", "gate_status": gs(postimage_ok and anchors_gone)},
            {"check_id": "check:public_boundary_key_free", "gate_status": gs(keyfree)},
            {"check_id": "check:live_artifact_intact", "gate_status": gs(live_ok)},
        ]
        # Every DISPATCHED required check joins the recorded evidence under its own id, so a required check
        # can no longer be satisfied by a differently-named one that happened to run.
        seen = {r["check_id"] for r in recheck_result}
        for rc in receipts:
            if rc["check_id"] not in seen:
                recheck_result.append({"check_id": rc["check_id"],
                                       "gate_status": gs(rc["result"] == pc.RESULT_PASSED),
                                       "receipt_digest": rc["receipt_digest"]})
                seen.add(rc["check_id"])
        dispatched_ok = all(rc["result"] == pc.RESULT_PASSED for rc in receipts)
        unsatisfied = [rc["check_id"] for rc in receipts if rc["result"] != pc.RESULT_PASSED]
        ok = scope_ok and postimage_ok and anchors_gone and keyfree and live_ok and dispatched_ok
        wb.record_rechecks(batch, recheck_result, "check_result_trace.yml", "run_report.md")
        wb.save_check_result_trace(run, wb.build_check_result_trace(
            [{"check_id": rr["check_id"], "input_artifacts": [self.artifact_ref], "phase": "post_apply", "gate_status": rr["gate_status"]}
             for rr in recheck_result], "focused external rechecks; gate_status DERIVED from the actual checks."))
        # a FAILED focused recheck is FAIL-CLOSED: revert BOTH the live artifact and the sandbox (exact governed
        # bytes) and refuse to resolve — a boundary-violating / ineffective repair is never left standing.
        if not ok:
            self._rollback_live(run, batch)
            wb.rollback_change_batch(run, run, batch)
            wb.save_change_batch(run, batch)
            wb.save_workspace(run, ws)
            failing = [rr["check_id"] for rr in recheck_result if rr["gate_status"] != "passed_automated"]
            raise ExternalOpError("focused recheck FAILED (%s%s) — the live artifact + sandbox were "
                                  "reverted; nothing resolved"
                                  % (failing, "; required-but-unsatisfied: %s" % unsatisfied
                                     if unsatisfied else ""))
        # ok: retain the repair, resolve the selected findings with the FULL recheck evidence, bounded rollback available
        wb.mark_rollback_available(batch)
        la["rollback_state"] = "available"; batch["live_artifact"] = la
        bl = wb.load_baseline(run)
        ws["target_artifacts"][0]["baseline_ref"] = applied_hash
        bl["repaired_hash"] = applied_hash
        evidence = {"batch_ref": batch["batch_id"], "check_id": "check:external_focused_rechecks",
                    "gate_status": "passed_automated", "date": self.date, "results": recheck_result}
        self._resolve_selected(led, batch, evidence)
        ws["current_focus"] = "external repair applied + rechecked OK; retained, bounded rollback available"
        ws.setdefault("run_report_refs", []).append("run_report.md")
        wb.save_baseline(run, bl)
        wb.save_change_batch(run, batch)
        wb.save_ledger(run, led)
        wb.save_workspace(run, ws)
        return batch, ok, None

    def record_answer(self, run, answer_file=None):
        """Record a scoped human answer through the workbench (never fabricated). Enables a future write pilot's
        question (e.g. a repair go/no-go) — the workbench validates scope/human/immutability."""
        if not answer_file:
            raise ExternalOpError("answer requires --answer-file <path> for an external operation")
        rec = wb.resume(run, self.root, self.selection, verify="discovery")
        ws, led = rec["workspace"], rec["ledger"]
        answer = wb.load_yaml(os.path.join(self.root, answer_file) if not os.path.isabs(answer_file) else answer_file)
        did, dt = self.answer_decision
        recorded = wb.record_human_answer(run, ws, led, answer, self.date, decision_id=did, decision_type=dt)
        wb.save_workspace(run, ws)
        wb.save_ledger(run, led)
        return recorded

    def report(self, run):
        """Assemble the honest six-section run report from durable state (reuses the workbench skeleton)."""
        rec = wb.resume(run, self.root, self.selection)
        ws, led, plan = rec["workspace"], rec["ledger"], rec["resolved_run_plan"]
        bl = wb.load_baseline(run)
        git = self.git_report()
        batch = wb.load_yaml(wb.sp(run, wb.CHANGE_BATCH)) if os.path.exists(wb.sp(run, wb.CHANGE_BATCH)) else {}
        applied = batch.get("lifecycle") in ("applied", "rechecked")   # truthful even in the post-apply/pre-recheck window
        by_disp = {}
        for f in led.get("findings", []):
            by_disp.setdefault(f.get("disposition"), []).append(f.get("finding_id"))
        la = batch.get("live_artifact") or {}
        if applied:
            dc = batch.get("declarative_change") or {}
            phase = "recheck pending" if not bl.get("repaired_hash") else "rechecked; retained (exact-byte rollback available)"
            live_state = la.get("state", "applied")
            if live_state == "rolled_back":
                changed = ("- net: NONE — the live artifact-root target %r was written then EXACT-BYTE ROLLED BACK "
                           "(governed restore from the _state preimage archive, not git). No commit/publish.\n"
                           "- findings NOT resolved (recheck failed or an explicit rollback was requested)."
                           % dc.get("course_target"))
            else:
                changed = ("- APPLIED (authorized, exact-preview-bound, hash-gated, atomic) to the LIVE artifact-root "
                           "working-tree file %r: live source %s.. -> live output %s.. [%s].\n"
                           "- the canonical _state postimage was prepared internally (sandbox %s..).\n"
                           "- NO commit / publish / deploy / LMS is included; a governed exact-byte rollback is available.\n"
                           "- findings %s selected for this change (resolved after a clean recheck)."
                           % (dc.get("course_target"), str(la.get("source_bytes_sha256") or "-")[:12],
                              str(la.get("actual_output_bytes_sha256") or "-")[:12], phase,
                              str((batch.get("sandbox") or {}).get("postimage_sha256") or "-")[:12], batch.get("selected_fixes")))
            gates = ("- owner-scope / public boundary / change-envelope / live preimage hash-gate / TOCTOU: passed_automated (evidence only).\n"
                     "- focused rechecks: %s\n- required checks: %s"
                     % ([r.get("gate_status") for r in batch.get("recheck_result", [])],
                        (batch.get("declarative_change") or {}).get("required_checks", [])))
        else:
            changed = ("- net: NONE — the artifact root is byte-for-byte unchanged; the read-only working copy is staged "
                       "under _state/polish/. discovery baseline %s..\n- a candidate repair is PREVIEWED only (no write; "
                       "Apply requires a preview-bound write authorization)." % (bl.get("discovery_hash") or "-")[:16])
            gates = ("- external-op spec structural check: passed (evidence only).\n- apply: NOT run "
                     "(no preview-bound write-authorization grant; apply fails closed).\n- permitted checks: %s" % (self.permitted_checks or []))
        sections = {
            "Run identity":
                "- external operation %s (entry_type external_operation, NOT a proof); purpose %s; owner lane %s; "
                "authorization ceiling %s; target surface %s\n- course: %s (read-only source); authorized by %s\n"
                "- resolved runbook %s@%s; template %s"
                % (self.op_id, self.purpose, self.owner_lane, self.ceiling, self.target_surface,
                   os.path.basename(self.artifact_root), (self.spec.get("human_authorization") or {}).get("authorized_by"),
                   plan["runbook"]["ref"], plan["runbook"]["resolved_version"],
                   ", ".join(t["ref"] for t in plan.get("template_profiles", [])) or "-"),
            "Changed files": changed,
            "Unresolved issues":
                "- findings by disposition: %s" % ({k: v for k, v in by_disp.items()} or "(none)"),
            "Warnings":
                "- course working tree (reported, untouched): modified %s ; untracked %s"
                % (git.get("modified") or [], git.get("untracked") or []),
            "Gates": gates,
            "Human-reserved decisions":
                "- correctness, accessibility, source legality, and the public/deploy boundary remain human-reserved; "
                "a course write is authorized ONLY by a separate human-authored write-authorization grant (never by automation).",
        }
        text = wb.assemble_run_report("Run report — external Polish operation %s" % self.op_id, sections)
        wb.save_run_report(run, text)
        return text
