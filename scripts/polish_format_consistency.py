#!/usr/bin/env python3
"""curriculum-agent-v3 — the Format and Course Consistency Polish OPERATION adapter (layer 4).

    artifact extraction -> structural observation -> profile evaluation -> POLISH FINDINGS + QUESTIONS
                                                                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A file-supplied, PROOF-NEUTRAL, READ-ONLY operation over an existing public artifact set. It is a sibling
of the external write-operation adapter, not a subclass and not a proof scenario: it registers no scenario,
declares `proof_id = None`, and has NO write path at all — `preview`/`approve`/`apply` fail closed by
construction, because repairing something this inspection finds is a separate, separately-authorized
owner-scoped operation with its own preview, preview-bound approval, and recheck.

It is generic. The course-specific semantics of every family it inspects live in that family's declarative
profile; this module contains no course identifier (`family_specific_tokens`).

Durable state, the finding lifecycle, questions, sessions, and reporting are the ORDINARY Polish workbench
records — there is no parallel report object and no second readiness ladder.
"""
import fnmatch
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import polish_closure as pc  # noqa: E402  (typed handoff, trusted checks, receipts, closure)
import polish_engine as pe  # noqa: E402
import polish_page_anatomy as pa  # noqa: E402
import polish_profile_eval as pev  # noqa: E402
import polish_supersession as sup  # noqa: E402  (supersession classification + the reinspection linkage)
import polish_workbench as wb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCHEMA_TYPE = "polish_format_consistency_operation"
ENTRY_TYPE = "format_consistency_operation"
TOOL_FAMILY = "T1_format_and_course_consistency"
KNOWN_ANALYZERS = ("page_anatomy",)
TEMPLATE_KIND = "course_family_page_anatomy"
CLOSURE_FILE = "finding_closures.yml"
# The checks a page-anatomy repair must satisfy. The last one is the point: the analyzer that RAISED the
# finding re-observes the repaired artifact, so closure rests on the finding's own semantics rather than on
# "the bytes we asked for are the bytes on disk".
DEFAULT_REPAIR_CHECKS = ("check:polish_change_batch", "check:external_repair_applied",
                         "check:public_boundary_key_free", "check:live_artifact_intact",
                         "check:format_consistency_page_anatomy")
GOVERNED_BY = "policy:polish_format_consistency"
AUTH_KINDS = ("read_only_inspection",)
CEILINGS = ("diagnose",)
DEPTHS = ("normal", "detailed", "audit")
# ONE surface model, shared with the bounded resolver and the write engine. OWNER and SURFACE are
# ORTHOGONAL (docs/run-model.md section 3a); see _boundary_terms.LANE_PERMITTED_SURFACES for why the
# old 1:1 lane->surface map was wrong and what replaced it.
from _boundary_terms import LANE_PERMITTED_SURFACES, lane_may_target  # noqa: E402

REQUIRED_SPEC_FIELDS = ("schema_type", "entry_type", "operation_id", "human_authorization", "artifact_root",
                        "readable_scope", "excluded_paths", "operation", "analyzers", "course_family_profile",
                        "resolver_selection_request", "workspace_location", "permitted_checks", "inspection_depth")

# A spec that carries ANY of these is trying to grow a write path. There is no such path in this entry
# type, so the spec is refused rather than "ignored" — a silently-ignored write field is a trap.
FORBIDDEN_SPEC_FIELDS = ("writable_scope", "write_authorization_ref", "write_authorized", "repair_record",
                         "private_content_grants", "proof_id", "adapter", "findings_seed",
                         # A spec may POINT AT a human-authored profile decision; it may not restate,
                         # inline, or re-aim one. `course_identity` is DERIVED from the artifact root —
                         # letting a spec set it would let a decision made for one course ground blocking
                         # expectations while inspecting another.
                         "course_identity", "profile_decisions", "profile_posture", "profile_approval",
                         "posture_decisions", "selection")

# The private markers an inspection spec must exclude, each paired with a PROBE PATH the spec's patterns
# must actually exclude. Read-only is not enough on its own: the corpus enumerator must never even open
# private material, and the check must be behavioural so a decoy pattern cannot satisfy it textually.
REQUIRED_EXCLUSION_PROBES = (
    ("assessment_production", "assessment_production/item.qmd"),
    ("answer keys", "notes/unit_key.md"),
    ("secure items", "notes/secure_exam.qmd"),
    ("LMS material", "lms/export.qmd"),
    ("holds", "holds/held.qmd"),
)

MODEL_TOKENS = pev.MODEL_AUTHOR_TOKENS


class FormatConsistencyError(Exception):
    """Any fail-closed violation of a Format and Course Consistency operation."""


# ============================ spec validation (the SINGLE source of the shape rules) ============
def course_identity_of(artifact_root):
    """The identity a profile decision binds to, DERIVED from the resolved artifact root.

    Deliberately not configurable. A decision names the course it was made for; if the run could choose
    what "this course" means, that clause would bind nothing.
    """
    return os.path.basename(os.path.realpath(artifact_root).rstrip("/\\"))


def _decision_ref_problems(ref, excluded_paths, root=ROOT):
    """Fail-closed checks for a spec-supplied profile-decision path.

    Held to the same discipline as readable_scope: repo-relative, no traversal, realpath-contained, and
    never a private/excluded path. Without this the decision loader would be the one unhardened read in a
    module whose corpus enumerator, observer, and exclusion probes are all hardened.
    """
    errs = []
    r = str(ref or "")
    if not r:
        return ["profile_decision_refs contains an empty path"]
    if pc.path_escapes(r):
        errs.append("profile_decision_refs entry is absolute or escapes the repository "
                    "(must be repo-relative; note a bare leading slash is NOT absolute on Windows)")
        return errs
    norm = r.replace("\\", "/")
    full = os.path.realpath(os.path.join(root, norm))
    if os.path.commonpath([full, os.path.realpath(root)]) != os.path.realpath(root):
        errs.append("profile_decision_refs entry resolves outside the repository")
        return errs
    if pa.is_private_path(norm) or _excluded(norm, excluded_paths or []):
        errs.append("profile_decision_refs entry is an excluded/private path — a decision is public "
                    "governance evidence and is never read from private material")
    if norm.split("/")[0] == "_state":
        errs.append("profile_decision_refs entry points into _state — durable state is evidence, not "
                    "authority; a human-authored decision file lives in the tracked tree")
    return errs


def validate_spec(spec_path, root=ROOT):
    """Return a list of structural/authority errors for one operation spec (empty = valid)."""
    errs = []
    if not os.path.exists(spec_path):
        return ["operation spec not found: %s" % spec_path]
    try:
        d = yaml.safe_load(open(spec_path, encoding="utf-8"))
    except yaml.YAMLError as e:
        return ["operation spec is malformed YAML (%s)" % str(e).splitlines()[0]]
    if not isinstance(d, dict):
        return ["operation spec is not a mapping"]

    for f in REQUIRED_SPEC_FIELDS:
        if f not in d:
            errs.append("missing required field: %s" % f)
    if d.get("schema_type") != SCHEMA_TYPE:
        errs.append("schema_type must be %s (found %r)" % (SCHEMA_TYPE, d.get("schema_type")))
    if d.get("entry_type") != ENTRY_TYPE:
        errs.append("entry_type must be %s (found %r)" % (ENTRY_TYPE, d.get("entry_type")))
    for f in FORBIDDEN_SPEC_FIELDS:
        if f in d:
            errs.append("carries %r — a format-consistency inspection has NO write path and NO private-content "
                        "path; it may not be converted into one by a spec field" % f)

    ha = d.get("human_authorization") or {}
    if ha.get("authorization_kind") not in AUTH_KINDS:
        errs.append("human_authorization.authorization_kind must be one of %s (found %r)"
                    % (list(AUTH_KINDS), ha.get("authorization_kind")))
    who = str(ha.get("authorized_by") or "").strip()
    if not who:
        errs.append("human_authorization.authorized_by must name a human")
    elif any(t in who.lower() for t in MODEL_TOKENS):
        errs.append("human_authorization.authorized_by %r reads as a model, not a human" % who)
    for f in ("authorization_ref", "date", "scope_statement"):
        if not str(ha.get(f) or "").strip():
            errs.append("human_authorization.%s is required" % f)

    op = d.get("operation") or {}
    if op.get("purpose") != "polish":
        errs.append("operation.purpose must be polish (found %r)" % op.get("purpose"))
    lane, surface = op.get("owner_lane"), op.get("target_surface")
    if lane not in LANE_PERMITTED_SURFACES:
        errs.append("operation.owner_lane must be one of %s (found %r)"
                    % (sorted(LANE_PERMITTED_SURFACES), lane))
    elif not lane_may_target(lane, surface):
        errs.append("operation.owner_lane %r does not bind target_surface %r" % (lane, surface))
    if surface != "public":
        errs.append("operation.target_surface must be public — this family inspects PUBLIC pages only "
                    "(found %r)" % surface)
    if op.get("authorization_ceiling") not in CEILINGS:
        errs.append("operation.authorization_ceiling must be one of %s (found %r)"
                    % (list(CEILINGS), op.get("authorization_ceiling")))

    ans = d.get("analyzers") or []
    if not isinstance(ans, list) or not ans:
        errs.append("analyzers must be a non-empty list")
    else:
        for a in ans:
            if a not in KNOWN_ANALYZERS:
                errs.append("unknown analyzer %r (available in this tranche: %s)" % (a, list(KNOWN_ANALYZERS)))
    if d.get("inspection_depth") not in DEPTHS:
        errs.append("inspection_depth must be one of %s (found %r)" % (list(DEPTHS), d.get("inspection_depth")))
    if not str(d.get("course_family_profile") or "").startswith("template_profile:"):
        errs.append("course_family_profile must name a template_profile id (found %r)" % d.get("course_family_profile"))

    aroot = d.get("artifact_root")
    if not aroot:
        errs.append("artifact_root is required")
    else:
        full = aroot if os.path.isabs(aroot) else os.path.join(root, aroot)
        if not os.path.isdir(full):
            errs.append("artifact_root is not a directory: %s" % aroot)
        else:
            ra = os.path.realpath(full)
            for p in (d.get("readable_scope") or []):
                if os.path.isabs(str(p)) or ".." in str(p).replace("\\", "/").split("/"):
                    errs.append("readable_scope pattern escapes the artifact root: %s" % p)
                if pa.is_private_path(str(p)):
                    errs.append("readable_scope pattern reaches a private-marked path: %s" % p)
            base = os.path.realpath(os.path.join(ra, "."))
            if base != ra:
                errs.append("artifact_root does not resolve to itself (symlink/junction ambiguity)")
    if not (d.get("readable_scope") or []):
        errs.append("readable_scope must name at least one pattern")

    # BEHAVIOURAL, not textual: each private marker must actually cause a representative path to be
    # excluded. A substring test over the joined patterns would be satisfied by a decoy that excludes
    # nothing (e.g. a pattern that merely CONTAINS the word "secure").
    excluded = d.get("excluded_paths") or []
    for marker, probe in REQUIRED_EXCLUSION_PROBES:
        if not _excluded(probe, excluded):
            errs.append("excluded_paths does not actually exclude %r (probe path %r is not excluded) — "
                        "private material must be excluded by the spec, not merely left unread"
                        % (marker, probe))

    pdr = d.get("profile_decision_refs")
    if pdr is not None:
        if not isinstance(pdr, list):
            errs.append("profile_decision_refs must be a list of repo-relative paths")
        else:
            for ref in pdr:
                errs += _decision_ref_problems(ref, d.get("excluded_paths") or [], root)

    sel = d.get("resolver_selection_request")
    if not sel:
        errs.append("resolver_selection_request is required")
    if not (d.get("permitted_checks") or []):
        errs.append("permitted_checks must name at least one check")
    return errs


def load_spec(spec_path, root=ROOT):
    errs = validate_spec(spec_path, root)
    if errs:
        raise FormatConsistencyError("format-consistency operation spec is not valid: %s" % "; ".join(errs))
    return yaml.safe_load(open(spec_path, encoding="utf-8"))


# ============================ corpus scoping ====================================================
def _rel(root, full):
    return os.path.relpath(full, root).replace(os.sep, "/")


def enumerate_corpus(artifact_root, readable_scope, excluded_paths):
    """Enumerate the inspectable corpus, fail-closed on any escape or private path.

    An excluded path is never opened, never hashed, and never enumerated — so an operation cannot "look at"
    private material and then filter it out of the report.
    """
    real_root = os.path.realpath(artifact_root)
    out = []
    for dirpath, dirnames, filenames in os.walk(real_root):
        # PRUNE excluded/private directories before descending: the walk must not even enumerate the
        # names inside them. "Bind, do not absorb" applies to directory listings too — an inspection that
        # walked assessment_production/ and then filtered it out would still have read the file names.
        kept = []
        for d in dirnames:
            if d == ".git":
                continue
            rel_dir = _rel(real_root, os.path.join(dirpath, d))
            if _excluded(rel_dir + "/", excluded_paths) or _excluded(rel_dir, excluded_paths) \
                    or pa.is_private_path(rel_dir + "/"):
                continue
            kept.append(d)
        dirnames[:] = kept
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = _rel(real_root, full)
            if _excluded(rel, excluded_paths) or pa.is_private_path(rel):
                continue
            if not any(fnmatch.fnmatch(rel, str(p)) for p in readable_scope):
                continue
            real_full = os.path.realpath(full)
            try:
                contained = os.path.commonpath([real_full, real_root]) == real_root
            except ValueError:
                contained = False
            if not contained:
                raise FormatConsistencyError("corpus path escapes the artifact root: %s" % rel)
            out.append(rel)
    return sorted(out)


def _excluded(rel, patterns):
    """Case-INSENSITIVE exclusion match.

    Deliberate and strictly widening, for the same reason as `is_private_path`: on a case-insensitive
    filesystem `Assessment_Production/` IS `assessment_production/`, so a case-sensitive literal
    comparison would walk straight past a differently-cased private directory. (`fnmatch` already
    case-folds on Windows but not on POSIX, so relying on it alone would make the boundary
    platform-dependent — which is worse than either behaviour.)
    """
    p = str(rel).replace("\\", "/").casefold()
    for raw in (patterns or []):
        pat = str(raw).replace("\\", "/").casefold()
        if pat.endswith("/"):
            if p.startswith(pat) or ("/" + pat) in ("/" + p):
                return True
            pat = pat.rstrip("/")
        if fnmatch.fnmatchcase(p, pat) or fnmatch.fnmatchcase(os.path.basename(p), pat):
            return True
        if pat and (p == pat or p.startswith(pat + "/") or ("/" + pat + "/") in ("/" + p)):
            return True
    return False


# ============================ the adapter =======================================================
class FormatConsistencyOperation:
    """A read-only Format and Course Consistency inspection. NEVER a proof (`proof_id` stays None)."""

    proof_id = None
    entry_type = ENTRY_TYPE
    tool_family = TOOL_FAMILY
    answer_decision = ("FCD", "format_consistency_decision_answer")

    def __init__(self, run, root, spec, spec_path, identity=None):
        self.run, self.root, self.spec, self.spec_path = run, root, spec, spec_path
        # The operation's identity is the spec's, UNLESS a caller supplies a minted one. The only caller
        # that does is a reinspection, which must be a NEW internal operation rather than a second run of
        # the same one — two operations sharing an identity would let the later one's records be read as
        # the earlier one's. The identity is persisted on the workspace, so every later process
        # reconstructs it from disk rather than re-deriving the spec's.
        self.identity = dict(identity) if identity else None
        self.base_op_id = spec["operation_id"]
        self.generation = 1
        self.op_id = spec["operation_id"]
        if self.identity:
            self.op_id = str(self.identity["operation_id"])
            self.base_op_id = str(self.identity.get("base_operation_id") or self.base_op_id)
            self.generation = int(self.identity.get("generation") or 1)
        ha = spec.get("human_authorization") or {}
        self.date = ha.get("date") or "read-only"
        self.title = spec.get("title") or "Format and course consistency inspection"
        aroot = spec["artifact_root"]
        self.artifact_root = os.path.realpath(aroot if os.path.isabs(aroot) else os.path.join(root, aroot))
        self.readable_scope = list(spec.get("readable_scope") or [])
        self.excluded_paths = list(spec.get("excluded_paths") or [])
        self.analyzers = list(spec.get("analyzers") or [])
        self.profile_ref = spec["course_family_profile"]
        self.depth = spec.get("inspection_depth", "normal")
        op = spec.get("operation") or {}
        self.owner_lane, self.target_surface = op.get("owner_lane"), op.get("target_surface")
        self.ceiling, self.purpose = op.get("authorization_ceiling"), op.get("purpose")
        self.permitted_checks = list(spec.get("permitted_checks") or [])
        self.workspace_id = "%s-workspace" % self.op_id
        self.ledger_id = "%s-ledger" % self.op_id
        # selection request lives beside the spec; the run dir holds a copy so a later process re-resolves it
        self.selection = os.path.relpath(
            os.path.join(os.path.dirname(spec_path), spec["resolver_selection_request"]), root).replace(os.sep, "/")
        # A course-family profile decision binds to the COURSE, not to the run. The identity is derived
        # SOLELY from the resolved artifact root — never read from the spec, because a spec-supplied
        # identity would let one line of YAML redirect a decision recorded for course A onto course B and
        # silently ground blocking expectations there. `course_identity` is a forbidden spec field for the
        # same reason (see FORBIDDEN_SPEC_FIELDS); this is derivation, not configuration.
        self.course_identity = course_identity_of(self.artifact_root)
        # Human-authored profile decision files the spec POINTS AT (it never authors one). Each is
        # verified against the pinned profile before it grounds anything.
        self.profile_decision_refs = list(spec.get("profile_decision_refs") or [])
        self.corpus = enumerate_corpus(self.artifact_root, self.readable_scope, self.excluded_paths)
        if not self.corpus:
            raise FormatConsistencyError("the declared readable_scope matched no artifact under %s" % self.artifact_root)
        self.artifact_ref = "working/" + self.corpus[0]
        self.corpus_scope_ref = "corpus:" + ",".join(self.readable_scope)

    # ---- lifecycle -----------------------------------------------------------------------------
    @classmethod
    def open(cls, run, root, spec_path, identity=None):
        spec = load_spec(spec_path, root)
        if identity is None and os.path.exists(wb.sp(run, wb.WORKSPACE)):
            identity = (wb.load_workspace(run) or {}).get("operation_identity")
        self = cls(run, root, spec, spec_path, identity=identity)
        if os.path.exists(wb.sp(run, wb.WORKSPACE)):
            existing = wb.load_workspace(run)
            if existing.get("entry_type") != ENTRY_TYPE:
                raise FormatConsistencyError("the workspace at %s is not a format-consistency operation "
                                             "(entry_type=%r)" % (run, existing.get("entry_type")))
            if existing.get("workspace_id") != self.workspace_id:
                raise FormatConsistencyError("workspace id mismatch: on disk %r, spec %r"
                                             % (existing.get("workspace_id"), self.workspace_id))
            self._verify_plan()
            wb.append_session(run, "reopen", "reopened format-consistency operation %s from durable state" % self.op_id,
                              self.date)
            return self
        self._init(run)
        return self

    @classmethod
    def from_workspace(cls, run, root):
        ws = wb.load_workspace(run)
        if ws.get("entry_type") != ENTRY_TYPE:
            raise FormatConsistencyError("workspace at %s is not a format-consistency operation" % run)
        ref = ws.get("operation_spec_ref")
        if not ref:
            raise FormatConsistencyError("workspace at %s records no operation_spec_ref" % run)
        spec_path = ref if os.path.isabs(ref) else os.path.join(root, ref)
        spec = load_spec(spec_path, root)
        return cls(run, root, spec, spec_path, identity=ws.get("operation_identity"))

    def _init(self, run):
        os.makedirs(wb.sp(run, "working"), exist_ok=True)
        os.makedirs(wb.sp(run, "observations"), exist_ok=True)
        scs, plan, profile, tp_path = wb.resolve_plan(run, self.root, self.selection, template_kind=TEMPLATE_KIND)
        self._bind(plan, profile, tp_path)
        ha = self.spec.get("human_authorization") or {}
        spec_rel = os.path.relpath(self.spec_path, self.root).replace(os.sep, "/")
        targets = []
        for rel in self.corpus:
            targets.append({"artifact_ref": "working/" + rel, "role": "public_lesson_page",
                            "surface": "public", "owner": self.owner_lane,
                            "baseline_ref": "course:%s" % rel})
        ws, ledger, baseline = wb.init_workspace(run, {
            "workspace_id": self.workspace_id, "ledger_id": self.ledger_id,
            "ledger_mode": "inspection",
            "course_ref": {"artifact_root": self.artifact_root, "bound_by": "path, role and status only",
                           "git": self.git_report()},
            "target_artifacts": targets,
            "selected_tools": [TOOL_FAMILY],
            "preferences": {"analyzers": self.analyzers, "inspection_depth": self.depth,
                            "course_family_profile": self.profile_ref},
            "allowed_scope": "read-only inspection of the declared public corpus; no course file is written",
            "no_change_boundaries": "the course working tree, private assessment material, and every excluded path",
            "non_goals": "repair, preview, apply, render, publish, deploy, or any certification",
            "authorization": {"value": self.ceiling, "granted_by": ha.get("authorized_by"),
                              "date": ha.get("date"), "scope": ha.get("scope_statement")},
            "private_content_grants": [],
            "current_focus": "workspace initialized; read-only inspection pending",
        }, self.date)
        ws["entry_type"] = ENTRY_TYPE
        ws["operation_spec_ref"] = spec_rel
        ws["scenario_ref"] = None
        ws["analyzer_family"] = TOOL_FAMILY
        ws["governed_by"] = GOVERNED_BY
        if self.identity:
            ws["operation_identity"] = dict(self.identity)
        wb.save_workspace(run, ws)
        for rel in self.corpus:
            wb.stage_artifact(run, os.path.join(self.artifact_root, *rel.split("/")), "working/" + rel)
        wb.append_session(run, "open", "opened read-only format-consistency operation %s over %d artifact(s)"
                          % (self.op_id, len(self.corpus)), self.date)
        return {"workspace": ws, "ledger": ledger, "baseline": baseline}

    def _bind(self, plan, profile, tp_path):
        """Fail closed on any mismatch between the spec, the resolved plan, and the pinned profile."""
        rb = wb.load_yaml(os.path.join(self.root, plan["runbook"]["canonical_path"]))
        if rb.get("proof_pilot"):
            raise FormatConsistencyError("a format-consistency operation may not resolve a proof-gated pilot "
                                         "runbook %s" % plan["runbook"]["ref"])
        req = wb.load_yaml(os.path.join(self.root, self.selection))
        if req.get("proof_id"):
            raise FormatConsistencyError("the selection request declares proof_id %r — this operation is never "
                                         "a proof" % req.get("proof_id"))
        if plan["target_surface"] != self.target_surface:
            raise FormatConsistencyError("resolved target_surface %r != the spec's %r"
                                         % (plan["target_surface"], self.target_surface))
        if plan["lane"] != self.owner_lane:
            raise FormatConsistencyError("resolved lane %r != the spec's owner_lane %r"
                                         % (plan["lane"], self.owner_lane))
        if plan["authorization"] != self.ceiling:
            raise FormatConsistencyError("resolved authorization %r != the declared ceiling %r"
                                         % (plan["authorization"], self.ceiling))
        pid = pev.profile_id(profile)
        if pid != self.profile_ref:
            raise FormatConsistencyError("the resolver pinned %r but the spec selects %r — refusing to inspect "
                                         "against a profile the operation did not declare" % (pid, self.profile_ref))
        if profile.get("template_kind") != TEMPLATE_KIND:
            raise FormatConsistencyError("pinned profile %s is not a %s profile" % (pid, TEMPLATE_KIND))
        if profile.get("surface") != self.target_surface:
            raise FormatConsistencyError("pinned profile surface %r != the operation surface %r"
                                         % (profile.get("surface"), self.target_surface))
        esc = pev.profile_authority_escalations(profile)
        if esc:
            raise FormatConsistencyError("pinned profile %s is not authority-safe: %s" % (pid, "; ".join(esc)))
        prof_errs = _profile_structure_errors(os.path.join(self.root, tp_path))
        if prof_errs:
            raise FormatConsistencyError("pinned profile %s fails check:course_family_page_profile: %s"
                                         % (pid, "; ".join(prof_errs)))
        return plan, profile, tp_path

    def _verify_plan(self):
        scs, plan, profile, tp_path = wb.reresolve_and_verify(self.run, self.root, self.selection,
                                                              template_kind=TEMPLATE_KIND)
        self._bind(plan, profile, tp_path)
        return scs, plan, profile, tp_path

    def verify(self):
        scs, plan, profile, tp_path = self._verify_plan()
        baseline = wb.load_baseline(self.run)
        if not baseline.get("artifacts"):
            # a freshly-opened workspace has nothing baselined yet; reporting "verified" here would be a
            # vacuous truth (the loop has nothing to check), which reads as stronger evidence than it is
            verified = "not_yet_baselined"
        else:
            try:
                wb.verify_artifact_baseline(self.run, baseline, "discovery")
                verified = True
            except wb.WorkbenchError:
                verified = False
        return {"resolved_run_plan": plan, "selected_control_set": scs, "profile": profile,
                "profile_path": tp_path, "baseline_verified": verified, "git": self.git_report(),
                "corpus_size": len(self.corpus)}

    # ---- independent human profile decisions ------------------------------------------------------
    def profile_decisions(self, run, profile, ledger=None):
        """Collect and VERIFY the independent human decisions available to this run.

        Two sources, both human-authored, neither of them the profile:

          * files the spec POINTS AT (`profile_decision_refs`) — the harness never authors one;
          * a decision carried on a recorded human ANSWER in this workspace's ledger, which is how a
            decision survives into later resumed runs.

        The ledger route is safe precisely because `wb.record_human_answer` is the only way in: it refuses
        a non-human answerer, refuses an answer that precedes its question, requires the scope to name the
        finding, and refuses a silent overwrite. A decision planted directly into state therefore has no
        matching question/finding to attach to — and is re-verified against the pinned profile id, VERSION,
        and course identity here regardless. Returns (accepted, rejected).
        """
        supplied = []
        for ref in self.profile_decision_refs:
            # Re-checked HERE as well as in validate_spec: the spec on disk may have changed since it was
            # validated, and this is the read that actually opens a file.
            bad = _decision_ref_problems(ref, self.excluded_paths, self.root)
            if bad:
                raise FormatConsistencyError("profile_decision_refs entry refused: %s" % "; ".join(bad))
            p = os.path.join(self.root, str(ref).replace("\\", "/"))
            if not os.path.exists(p):
                raise FormatConsistencyError("a profile_decision_refs entry does not exist — a missing "
                                             "decision silently returns every profile-only expectation to "
                                             "advisory, so this fails closed instead")
            d = wb.load_yaml(p)
            if isinstance(d, dict):
                d = dict(d)
                # `_source` is engine-owned provenance. A decision file that supplies its own would
                # misattribute where the decision came from in the disclosed output.
                d.pop("_source", None)
                d["_source"] = "spec:%s" % ref
                supplied.append(d)
        led = ledger if ledger is not None else wb.load_ledger(run)
        for f in (led.get("findings") or []):
            for ans in (f.get("human_answers") or []):
                pd = (ans.get("notation") or {}).get("profile_decision")
                if isinstance(pd, dict):
                    pd = dict(pd)
                    # The ANSWER's identity always wins over anything the embedded decision claims about
                    # itself. Using setdefault here would let a decision that names a refusable decider
                    # keep it, while an absent one silently inherits the answer's human — two different
                    # provenances presented as one. The recorded human answer is the provenance.
                    pd["decision_maker"] = ans.get("answered_by")
                    pd["date"] = ans.get("date") or pd.get("date")
                    pd.pop("_source", None)
                    pd["_source"] = "recorded_answer:%s" % ans.get("answer_id")
                    supplied.append(pd)
        return pev.verify_profile_decisions(supplied, profile, self.course_identity)

    # ---- the inspection -------------------------------------------------------------------------
    def inspect(self, run):
        """Read-only: observe every artifact, evaluate it against the pinned profile, and record findings,
        questions, and preserved negative evidence. Re-running REFINES rather than duplicates."""
        scs, plan, profile, tp_path = self._verify_plan()
        # the before/after evidence for "this run wrote nothing", captured BEFORE anything is observed
        course_before = {row["artifact"]: row["sha256"] for row in self.course_source_hashes()}
        # only EXERCISED controls ground a blocking expectation — the invariant floor is pinned on every
        # run, so mere presence in the plan would ground anything that cited a floor control
        grounded = {c.get("ref") for c in (scs.get("selected_controls") or [])
                    if c.get("applicability") == "exercised"}
        rec = wb.open_workspace(run)
        ws, led = rec["workspace"], rec["ledger"]
        existing_ids = {f["finding_id"] for f in led.get("findings", [])}
        trusted = set(profile.get("trusted_metadata_fields") or [])
        # INDEPENDENT human profile decisions. Nothing the profile says about itself is read here; a
        # profile-only expectation stays advisory until one of these grounds it.
        decisions, rejected_decisions = self.profile_decisions(run, profile, led)

        # RE-STAGE before observing. The working copies are the artifacts the inspection actually reads;
        # if the course changed since they were staged, a resumed inspection would silently observe stale
        # bytes and its baseline check (staged-vs-recorded) would agree with itself. Re-staging makes the
        # observation current, and the course drift is reported rather than hidden.
        drifted = []
        for rel in self.corpus:
            ref = "working/" + rel
            src = os.path.join(self.artifact_root, *rel.split("/"))
            existing = wb.artifact_hash(run, ref) if os.path.exists(wb.artifact_full(run, ref)) else None
            fresh = wb.stage_artifact(run, src, ref)
            if existing is not None and existing != fresh:
                drifted.append(rel)

        hashes, results, obs_index = {}, [], []
        for rel in self.corpus:
            ref = "working/" + rel
            text, base_hash = wb.begin_inspection(run, ref)
            fm, _, _ = pa.split_front_matter(text)
            metadata = {k: v for k, v in fm.items() if k in trusted}
            obs = pa.observe(rel, text, profile_scope=pev.profile_id(profile),
                             variant_evidence={"metadata": metadata,
                                               "trusted_metadata_fields": sorted(trusted)})
            leaks = pa.observation_private_leaks(obs)
            if leaks:
                raise FormatConsistencyError("observation of %s carries private content: %s" % (rel, leaks))
            res = pev.evaluate_page(obs, profile, rel, grounded, decisions)
            obs["structural_roles"] = res["role_bindings"]
            obs["bound_under"] = {"profile": pev.profile_id(profile), "profile_version": profile.get("version"),
                                  "variant": (res["variant"] or {}).get("variant_id"),
                                  "derived_via": "profile_role_binding",
                                  # The BYTE STATE this observation actually describes. Without it an
                                  # observation is keyed by path alone and cannot be bound to what it saw,
                                  # so a later reader cannot tell whether it predates or postdates a repair.
                                  "observed_artifact_sha256": base_hash,
                                  "observed_in_run": run}
            hashes[ref] = base_hash
            results.append((rel, ref, obs, res))
            obs_index.append({"artifact": rel, "observation_ref": self._save_observation(run, rel, obs, res)})

        reproduced, new_ids, seen_this_run = [], [], set()
        for rel, ref, obs, res in results:
            for ev in res["evaluations"]:
                if ev["outcome"] not in pev.FINDING_OUTCOMES:
                    continue
                # the identity KEY is the expectation this evaluation is about: a role, a pattern, or a
                # named non-role expectation (e.g. one of the three independent title-policy branches)
                key = ev.get("role_id") or ev.get("pattern_id") or ev.get("expectation")
                fid = pev.finding_identity(TOOL_FAMILY, "page_anatomy", pev.profile_id(profile),
                                           ev["mismatch_kind"], rel, key)
                reproduced.append(fid)
                evidence = _finding_evidence(rel, ev, profile)
                if fid in existing_ids:
                    _stamp_subject(wb.refresh_finding_evidence(led, fid, evidence, seen_in_run=run), ev, rel)
                    continue
                if fid in seen_this_run:
                    # two evaluations collapsed onto one identity — refuse rather than crash or drop one
                    raise FormatConsistencyError(
                        "two evaluations produced the same finding identity %s (%s on %s); the identity key "
                        "does not distinguish them" % (fid, ev["mismatch_kind"], rel))
                seen_this_run.add(fid)
                _stamp_subject(
                    wb.create_finding(led, fid, ref, hashes[ref], TOOL_FAMILY, ev["finding_class"], evidence,
                                      _decision_authority(ev), _priority(ev["severity"]), "open"), ev, rel)
                new_ids.append(fid)

        # one course-level finding + one targeted question per STILL-unresolved family decision. A
        # decision a human has answered is no longer open: a resumed session must not re-ask it.
        corpus_hash = wb.corpus_digest(hashes.items())
        answered_ids = pev.answered_decision_ids(decisions)
        for dec in pev.unresolved_decisions(profile):
            if str(dec.get("decision_id")) in answered_ids:
                continue
            fid = pev.finding_identity(TOOL_FAMILY, "page_anatomy", pev.profile_id(profile),
                                       "unresolved_profile_decision", "", dec["decision_id"])
            reproduced.append(fid)
            if fid in seen_this_run:
                raise FormatConsistencyError("duplicate finding identity %s for decision %s"
                                             % (fid, dec["decision_id"]))
            seen_this_run.add(fid)
            evidence = _decision_evidence(dec, profile)
            if fid in existing_ids:
                wb.refresh_finding_evidence(led, fid, evidence, seen_in_run=run)
                continue
            wb.create_finding(led, fid, self.corpus_scope_ref, corpus_hash, TOOL_FAMILY, "interpretive",
                              evidence, "human_reserved", "medium", "open")
            wb.ask_question(ws, led, fid, "Q-%s" % dec["decision_id"], dec["question"], self.date)
            new_ids.append(fid)

        not_reproduced = wb.mark_findings_not_reproduced(led, reproduced, seen_in_run=run)
        no_change = _no_change_ledger(results, profile)
        ws["current_focus"] = ("read-only inspection complete over %d artifact(s); %d finding(s) recorded, "
                               "0 course files changed" % (len(self.corpus), len(led["findings"])))
        ws["observation_index"] = obs_index
        if drifted:
            ws["course_drift_since_last_inspection"] = sorted(drifted)
        wb.finalize_corpus_inspection(run, hashes, led, ws, self.date, no_change_ledger=no_change)
        untouched = self._assert_course_untouched(course_before)
        untouched["course_drift_since_last_inspection"] = sorted(drifted)
        self._save_evaluation_summary(run, results, profile, plan, scs,
                                      {"new": sorted(new_ids), "reproduced": sorted(set(reproduced)),
                                       "not_reproduced": not_reproduced}, untouched,
                                      decisions, rejected_decisions)
        return led

    @staticmethod
    def _observation_name(rel):
        """The ONE mangling rule. Saving and reading must not each invent their own, or a
        read silently returns no observation and the caller treats absence as 'nothing to
        say' rather than as a missing input."""
        return os.path.join("observations", re.sub(r"[^A-Za-z0-9._-]", "_", rel) + ".yml")

    def _save_observation(self, run, rel, obs, res):
        name = self._observation_name(rel)
        payload = {"observation": obs, "variant_resolution": res["variant"],
                   "applied_exceptions": res.get("applied_exceptions") or []}
        if self.depth in ("detailed", "audit"):
            payload["evaluations"] = res["evaluations"]
        else:
            payload["evaluations"] = [e for e in res["evaluations"] if e["outcome"] != "conforms"]
            payload["conforming_count"] = sum(1 for e in res["evaluations"] if e["outcome"] == "conforms")
        wb.dump_yaml(payload, wb.sp(run, name))
        return name.replace(os.sep, "/")

    def _save_evaluation_summary(self, run, results, profile, plan, scs, identity, untouched=None,
                                 decisions=None, rejected_decisions=None):
        counts = {}
        variants = {}
        exceptions = set()
        downgrades = 0
        for rel, ref, obs, res in results:
            variants[rel] = res["variant"].get("variant_id")
            exceptions.update(res.get("applied_exceptions") or [])
            for ev in res["evaluations"]:
                counts[ev["outcome"]] = counts.get(ev["outcome"], 0) + 1
                if ev.get("posture_downgrade_reason"):
                    downgrades += 1
        grounding = _advisory_grounding(results, profile, decisions, rejected_decisions)
        summary = {
            "advisory_grounding": grounding,
            "operation_id": self.op_id, "tool_family": TOOL_FAMILY, "analyzers": self.analyzers,
            "profile": {"ref": pev.profile_id(profile), "version": profile.get("version"),
                        "lifecycle": profile.get("lifecycle"),
                        "inherited_controls": list(profile.get("inherited_controls") or [])},
            "artifact_root": self.artifact_root, "corpus": list(self.corpus),
            "variants_resolved": variants, "outcome_counts": counts,
            "applied_exceptions": sorted(exceptions),
            "posture_downgrades": downgrades,
            "unresolved_decisions": [d["decision_id"] for d in pev.unresolved_decisions(profile)],
            "finding_identity": identity,
            "inherited_control_refs": sorted({c.get("ref") for c in (scs.get("selected_controls") or [])}),
            "runbook": plan["runbook"]["ref"], "lane": plan["lane"], "authorization": plan["authorization"],
            "target_surface": plan["target_surface"],
            "course_files_written": [],
            "course_untouched_verification": untouched or {},
            "inspection_depth": self.depth,
        }
        wb.dump_yaml(summary, wb.sp(run, "evaluation_summary.yml"))
        return summary

    # ---- advisory-grounding aggregation (A2) ------------------------------------------------------
    # One downgrade event per page per expectation is precise and useless to read: a 15-page corpus with
    # ten profile-only expectations produces 150 identical-looking lines. The evidence is kept in full
    # (`events`, plus the per-page observation files); what changes is that ordinary interaction reads the
    # AGGREGATE. Rich internal evidence != verbose ordinary interaction.

    def _summary(self, run):
        return wb.load_yaml(wb.sp(run, "evaluation_summary.yml"))

    def _assert_course_untouched(self, before):
        """Positive proof that THIS inspection wrote nothing: every course artifact is byte-identical to
        the hash taken at the start of this same call.

        `before` is captured before any observation runs, so the comparison is a genuine before/after over
        one run — not a comparison against a stored baseline that a legitimate human edit between sessions
        would trip. The evidence is the file bytes themselves; the git HEAD check below is a second,
        weaker signal and never a substitute for it.
        """
        after = {row["artifact"]: row["sha256"] for row in self.course_source_hashes()}
        missing = sorted(set(before) - set(after))
        if missing:
            raise FormatConsistencyError("course artifact(s) disappeared during a read-only inspection: %s" % missing)
        changed = sorted(r for r in before if before[r] != after.get(r))
        if changed:
            raise FormatConsistencyError("course artifact(s) CHANGED during a read-only inspection (this "
                                         "operation has no writer — investigate): %s" % changed)
        git = self.git_report()
        recorded = self._recorded_head()
        if git.get("available") and recorded and git.get("head") != recorded:
            raise FormatConsistencyError("the course HEAD moved during the inspection (recorded %s, now %s)"
                                         % (recorded, git.get("head")))
        return {"artifacts_verified": len(after), "byte_identical": True}

    def _recorded_head(self):
        try:
            ws = wb.load_workspace(self.run)
            return ((ws.get("course_ref") or {}).get("git") or {}).get("head")
        except wb.WorkbenchError:
            return None

    # ---- the read-only verbs the CLI drives ------------------------------------------------------
    def default_selection(self):
        led = wb.load_ledger(self.run)
        return [f["finding_id"] for f in led.get("findings", [])
                if f.get("disposition") in ("open", "selected")]

    def record_answer(self, run, answer_file=None):
        if not answer_file:
            raise FormatConsistencyError("recording a human answer requires --answer-file (the harness never "
                                         "authors the answer)")
        answer = wb.load_yaml(answer_file if os.path.isabs(answer_file) else os.path.join(self.root, answer_file))
        rec = wb.open_workspace(run)
        did, dtype = self.answer_decision
        out = wb.record_human_answer(run, rec["workspace"], rec["ledger"], answer, self.date, did, dtype)
        # record_human_answer mutates the workspace and ledger IN MEMORY and persists only the
        # human-decision trace; without these two saves a recorded answer would be silently lost on the
        # next resumption while the trace claimed a human had answered.
        wb.save_ledger(run, rec["ledger"])
        wb.save_workspace(run, rec["workspace"])
        wb.append_session(run, "answer", "recorded a human answer to an open family-profile decision", self.date)
        return out

    def run_recheck(self, run):
        """A read-only RE-INSPECTION: the same analyzers over the same corpus, proving the finding set is
        stable (no duplicate ids) and reporting what changed. It certifies nothing and repairs nothing."""
        before = {f["finding_id"] for f in wb.load_ledger(run).get("findings", [])}
        self.inspect(run)
        after_led = wb.load_ledger(run)
        after_ids = [f["finding_id"] for f in after_led.get("findings", [])]
        after = set(after_ids)
        # a genuine duplicate check: the same id present twice in the persisted ledger
        duplicated = sorted({i for i in after_ids if after_ids.count(i) > 1})
        summary = self._summary(run)
        ident = summary.get("finding_identity") or {}
        new_ids = sorted(after - before)
        status = "passed_automated" if not new_ids and not duplicated else "warning"
        result = {"gate_status": status,
                  "duplicated_finding_ids": duplicated,
                  "new_finding_ids": new_ids,
                  "stable_finding_ids": sorted(after & before),
                  "not_reproduced": ident.get("not_reproduced") or [],
                  "course_files_written": [],
                  "note": "re-inspection is read-only; it prepares a human decision and certifies nothing"}
        trace = wb.build_check_result_trace(
            [{"check": "check:course_family_page_profile", "gate_status": "passed_automated",
              "note": "the pinned course-family profile is structurally valid and authority-safe"},
             {"check": "check:polish_findings_ledger", "gate_status": status,
              "note": "finding identity across re-inspection: %d stable, %d new, %d duplicated"
                      % (len(after & before), len(new_ids), len(duplicated))}],
            "read-only re-inspection of %d artifact(s); no course file written" % len(self.corpus))
        wb.save_check_result_trace(run, trace)
        wb.append_session(run, "reinspect", "read-only re-inspection via the format-consistency analyzer", self.date)
        return result

    # ---- the write verbs: absent by construction ---------------------------------------------------
    def _refuse_write(self, verb):
        raise FormatConsistencyError(
            "%s refused: %s is a READ-ONLY format-consistency inspection (authorization ceiling %r, no lane "
            "writer, no writable scope, no write-authorization path). Repairing a finding is a SEPARATE, "
            "separately-authorized owner-scoped Polish operation with its own preview, preview-bound "
            "approval, apply, and recheck." % (verb, self.op_id, self.ceiling))

    def preview(self, run, fids=None):
        self._refuse_write("preview/Prepare")

    def approve(self, run, decision_maker=None, response=None, answer_text=None):
        self._refuse_write("approve")

    def apply(self, run):
        self._refuse_write("apply")

    # ---- the typed handoff out of an inspection ----------------------------------------------------
    def create_handoff(self, run, finding_id, required_checks=None, date=None):
        """Build the typed handoff for ONE selected, repairable finding.

        This is the edge that used to be a bare shared finding-id string. It is created HERE, by the
        operation that actually observed the problem, so the repair inherits the analyzer's own account of
        what is wrong and what must be true afterwards — rather than a human restating it in a seed file.

        It constrains and authorizes nothing: this entry type has no write path, and the handoff carries no
        grant. A repair still needs its own separate, human-approved, preview-bound authorization.
        """
        scs, plan, profile, _tp = self._verify_plan()
        led = wb.load_ledger(run)
        f = wb.get_finding(led, finding_id)
        if f.get("disposition") not in ("selected", "answered"):
            raise FormatConsistencyError(
                "finding %s is %r — only a SELECTED (or answered) finding may be handed off for repair; "
                "selection is a separate human act from repair" % (finding_id, f.get("disposition")))
        if f.get("finding_class") in ("human_reserved",):
            raise FormatConsistencyError("finding %s is human-reserved and may not be handed to an "
                                         "automated repair" % finding_id)
        rel = str(f.get("artifact_ref") or "").replace("working/", "", 1)
        if rel.startswith("corpus:"):
            raise FormatConsistencyError(
                "finding %s is a CORPUS-level finding (%s); a repair handoff addresses one artifact, and a "
                "course-wide decision is not repaired by editing a single file" % (finding_id, rel))
        obs = self._observation_for(run, rel) or {}
        # Prefer the subject the finding recorded when it was RAISED. Reading it from the current
        # observation would silently produce an unbound handoff once the repair has landed — the exact
        # case a replay has to handle.
        ev = [e for e in (obs.get("evaluations") or [])
              if e.get("outcome") in pev.FINDING_OUTCOMES] or [{}]
        role_id = f.get("expectation_ref") or ev[0].get("role_id")
        mismatch = f.get("mismatch_kind") or ev[0].get("mismatch_kind")
        if not role_id:
            # A finding raised before findings carried a typed subject. Recover it MECHANICALLY by
            # inverting the analyzer's own identity function over this profile's declared expectations —
            # not by parsing prose, and not by guessing. A non-unique or absent pre-image stays unrecovered.
            rec = pev.recover_finding_subject(finding_id, TOOL_FAMILY,
                                              (self.analyzers or ["page_anatomy"])[0], profile, rel)
            if rec:
                role_id, mismatch = rec["expectation_ref"], rec["mismatch_kind"]
                f["expectation_ref"], f["mismatch_kind"] = role_id, mismatch
                f["subject_recovered_via"] = "finding_identity_preimage"
                wb.save_ledger(run, led)
        if not role_id:
            raise FormatConsistencyError(
                "finding %s records no typed subject (expectation_ref) and none can be recovered from the "
                "current observation — a handoff that cannot say what must survive the repair would let a "
                "repair that deletes the section count as a fix" % finding_id)
        handoff = pc.build_handoff(
            source_operation_id=self.op_id, finding=f, analyzer_id=(self.analyzers or ["page_anatomy"])[0],
            profile=profile, artifact_root_id=self.course_identity, target=rel,
            owner_lane=self.owner_lane, target_surface=self.target_surface,
            required_checks=required_checks or DEFAULT_REPAIR_CHECKS,
            observation_evidence={"observed_artifact_sha256": (obs.get("bound_under") or {})
                                  .get("observed_artifact_sha256"),
                                  "variant": (obs.get("bound_under") or {}).get("variant"),
                                  "evidence": f.get("evidence")},
            expected_role_id=role_id,
            # After a repair the analyzer must still SEE the role, and must no longer report the mismatch
            # that raised the finding. Naming both is what stops a repair that deletes the section from
            # counting as a fix.
            expected_outcome="conforms", expected_mismatch_absent=mismatch, date=date or self.date)
        wb.append_session(run, "handoff", "created a typed repair handoff for finding %s" % finding_id,
                          self.date)
        return handoff

    def _observation_for(self, run, rel):
        """Return the saved payload for one artifact, or None.

        `bound_under` (which carries the observed artifact hash) lives on the nested
        `observation`, not at the payload root — reading it flat yielded None for every field
        and made the handoff's observation_evidence silently empty.
        """
        p = wb.sp(run, self._observation_name(rel))
        if not os.path.exists(p):
            return None
        payload = wb.load_yaml(p) or {}
        inner = payload.get("observation") or {}
        merged = dict(payload)
        merged["bound_under"] = inner.get("bound_under") or payload.get("bound_under") or {}
        return merged

    # ---- closure reconciliation --------------------------------------------------------------------
    def reconcile_closures(self, run, repair_runs=None, date=None):
        """Reconcile every finding in this ledger into a typed CURRENT closure disposition.

        Evidence is gathered from the linked repair operations' durable state. Nothing here is trusted on
        sight: each handoff, batch, and receipt is re-verified against this run's profile, this course, and
        the live artifact as it is now.
        """
        _scs, _plan, profile, _tp = self._verify_plan()
        led = wb.load_ledger(run)
        prior = {c.get("finding_ref"): c for c in (wb.load_yaml(wb.sp(run, CLOSURE_FILE)) or {}).get("closures", [])} \
            if os.path.exists(wb.sp(run, CLOSURE_FILE)) else {}
        evidence = self._repair_evidence(repair_runs)
        out = []
        for f in led.get("findings", []):
            fid = f.get("finding_id")
            ev = evidence.get(fid) or {}
            cur = self._current_observation(run, f)
            out.append(pc.reconcile_closure(
                f, handoff=ev.get("handoff"), batch=ev.get("batch"), receipts=ev.get("receipts"),
                episodes=ev.get("episodes"),
                artifact_root=self.artifact_root, profile=profile, current_observation=cur,
                previous_closure=prior.get(fid), date=date or self.date))
        wb.dump_yaml({"closures": out,
                      "note": ("one reconciled closure per finding identity. A repeated inspection refines "
                               "these rather than duplicating them, and the ORIGINAL observation is kept.")},
                     wb.sp(run, CLOSURE_FILE))
        wb.append_session(run, "closure", "reconciled %d finding closure(s)" % len(out), self.date)
        return out

    def _current_observation(self, run, finding):
        rel = str(finding.get("artifact_ref") or "").replace("working/", "", 1)
        if rel.startswith("corpus:"):
            return {"scope": rel, "currently_reproduced": finding.get("currently_reproduced")}
        obs = self._observation_for(run, rel) or {}
        return {"artifact": rel,
                "observed_artifact_sha256": (obs.get("bound_under") or {}).get("observed_artifact_sha256"),
                "currently_reproduced": finding.get("currently_reproduced"),
                "outcomes": sorted({e.get("outcome") for e in (obs.get("evaluations") or [])
                                    if e.get("role_id") and e.get("outcome")})}

    def _repair_evidence(self, repair_runs):
        """Load handoff + applied batch + receipts from each named repair run.

        A repair run is named by a HUMAN (or by the operator interface), never discovered by scanning: a
        protocol that went looking for any state directory claiming to close a finding would let a planted
        directory close one.
        """
        out = {}
        for rr in (repair_runs or []):
            rdir = rr if os.path.isabs(rr) else os.path.join(self.root, rr)
            if not os.path.isdir(rdir):
                raise FormatConsistencyError("named repair run %r does not exist" % rr)
            spec_p = os.path.join(rdir, "external_operation.yml")
            batch_p = os.path.join(rdir, "change_batch.yml")
            if not (os.path.exists(spec_p) and os.path.exists(batch_p)):
                raise FormatConsistencyError("named repair run %r is not a completed external repair "
                                             "operation (no spec and/or no change batch)" % rr)
            spec = wb.load_yaml(spec_p) or {}
            batch = wb.load_yaml(batch_p) or {}
            # A directory that merely CONTAINS two files is not a completed repair. Validate the spec
            # through the canonical checker, require the batch to be an applied/rechecked batch that
            # belongs to that same operation, and require the live-apply evidence a real run leaves —
            # otherwise a planted state directory could be named and its claims believed.
            import check_polish_external_operation_structure as ceos
            spec_errs = ceos.validate(spec_p)
            if spec_errs:
                raise FormatConsistencyError("named repair run %r is not a valid external operation: %s"
                                             % (rr, spec_errs[:3]))
            if str(batch.get("lifecycle")) not in ("applied", "rechecked"):
                raise FormatConsistencyError("named repair run %r has no applied change batch (lifecycle=%r)"
                                             % (rr, batch.get("lifecycle")))
            if str(batch.get("workspace_ref") or "") != str(spec.get("operation_id") or ""):
                raise FormatConsistencyError(
                    "named repair run %r contains a change batch belonging to a different operation "
                    "(batch workspace_ref=%r, spec operation_id=%r)"
                    % (rr, batch.get("workspace_ref"), spec.get("operation_id")))
            la = batch.get("live_artifact") or {}
            if not la.get("target") or not la.get("expected_output_bytes_sha256"):
                raise FormatConsistencyError("named repair run %r carries no live-apply evidence" % rr)
            if os.path.realpath(spec.get("artifact_root") or "") != os.path.realpath(self.artifact_root):
                raise FormatConsistencyError(
                    "named repair run %r targets a different artifact root than this inspection" % rr)
            href = spec.get("repair_handoff_ref")
            handoff = wb.load_yaml(os.path.join(rdir, str(href))) if href and \
                os.path.exists(os.path.join(rdir, str(href))) else None
            rec_p = os.path.join(rdir, "recheck_receipts.yml")
            ledger = (wb.load_yaml(rec_p) or {}) if os.path.exists(rec_p) else {}
            # The APPEND-ONLY episode ledger is the evidence; the flat `receipts` key is the pre-ledger
            # form and is passed through unchanged so durable state written before episodes existed still
            # reconciles. Whichever arrives, the closure protocol re-verifies it rather than believing it.
            episodes = list(ledger.get("episodes") or [])
            receipts = list(ledger.get("receipts") or [])
            for fid in ((batch.get("declarative_change") or {}).get("finding_refs") or []):
                out[fid] = {"handoff": handoff, "batch": batch, "receipts": receipts,
                            "episodes": episodes, "repair_run": rr}
        return out

    # ---- ONE reconciled closure state, consumed by every report level -------------------------------
    def reconciled_closure_state(self, run):
        """Reconcile the stored closures ONCE, and hand the same object to normal, detailed, and audit.

        Every level previously bucketed the stored records for itself, and only the normal view re-verified
        them — so a hand-edited or stale closure was reported as UNVERIFIABLE in the summary and printed as
        its own claim in the detailed and audit views. Three readings of one file is the two-ledgers
        problem in miniature. There is now one reading; the levels differ only in how much of it they show.
        """
        path = wb.sp(run, CLOSURE_FILE)
        stored = (wb.load_yaml(path) or {}).get("closures", []) if os.path.exists(path) else []
        verified, unverifiable, by_disp = [], [], {}
        for c in stored:
            probs = pc.closure_problems(c)
            if probs:
                # Bucketed as UNVERIFIABLE rather than reported as whatever it claims. A closure record
                # that does not recompute is durable state that failed its own integrity check, and it may
                # not speak for a finding at any verbosity level.
                unverifiable.append({"finding_ref": c.get("finding_ref"), "problems": probs,
                                     "claimed_disposition": c.get("current_disposition")})
                continue
            verified.append(c)
            by_disp.setdefault(c.get("current_disposition"), []).append(c.get("finding_ref"))
        counts = {d: len(by_disp.get(d) or []) for d in pc.CLOSURE_DISPOSITIONS}
        counts["closure_unverifiable"] = len(unverifiable)
        return {
            "closures": verified,
            "unverifiable": unverifiable,
            "by_disposition": by_disp,
            "counts": counts,
            "protocol_version": pc.PROTOCOL_VERSION,
            "dispositions_governed": list(pc.CLOSURE_DISPOSITIONS),
        }

    # ---- the historical operation this one carries forward, if any -----------------------------------
    def reinspection_contrast(self, run):
        """ONE derivation of historical-vs-current, or None when this is not a reinspection.

        Every report level below reads THIS object. A second reading of the linkage would let the normal
        view and the audit view disagree about what the earlier operation concluded — the two-ledgers
        problem, one level up.
        """
        ws = wb.load_workspace(run)
        ref = ws.get("reinspection_link_ref")
        if not ref:
            return None
        p = wb.sp(run, str(ref))
        if not os.path.exists(p):
            return {"link_verifies": False,
                    "link_problems": ["the workspace names a reinspection link that is not on disk: %s"
                                      % ref],
                    "historical_operation": {"run": ws.get("historical_run_ref")},
                    "current_operation": {"run": run}, "historical_outcome": {"kind": "none"},
                    "current_outcome": sup.outcome_snapshot(run),
                    "outcome_delta": {"still_reported": [], "no_longer_reported": [],
                                      "newly_reported": []},
                    "decision_carry": [], "decisions_reopened": [], "decisions_carried_binding": []}
        return sup.historical_contrast(wb.load_yaml(p), self.root, current_run=run)

    # ---- reporting: three levels from ONE durable state ---------------------------------------------
    def decision_views(self, run):
        s = self._summary(run)
        led, ws = wb.load_ledger(run), wb.load_workspace(run)
        baseline = wb.load_baseline(run)
        counts = s.get("outcome_counts") or {}
        findings = led.get("findings", [])
        by_kind = {}
        for f in findings:
            k = _kind_of(f)
            by_kind.setdefault(k, []).append(f)
        questions = ws.get("active_questions") or []
        variants = s.get("variants_resolved") or {}
        recognized = sorted({v for v in variants.values() if v})
        ag = s.get("advisory_grounding") or {}
        # ONE reconciliation, read by all three levels below. Closures are durable STATE, so a stored
        # record's claim is re-verified before it is counted anywhere; a hand-edited or stale closure is
        # bucketed as UNVERIFIABLE rather than reported as its claim, at every verbosity.
        rec = self.reconciled_closure_state(run)
        closures = rec["closures"]
        by_disp = rec["by_disposition"]
        unverifiable = rec["unverifiable"]
        # ONE reading of the historical linkage, shared by all three levels below.
        contrast = self.reinspection_contrast(run)
        # A workspace written before the aggregate existed carries only the scalar downgrade count. Report
        # THAT rather than silently showing "0 advisory expectations" beside a summary that says 134 —
        # a stale view must be visibly stale, never quietly reassuring. Re-inspecting regenerates the
        # aggregate.
        legacy_grounding = bool(s.get("posture_downgrades")) and not ag

        normal = {
            "scope_inspected": {"artifact_root": s["artifact_root"], "patterns": self.readable_scope,
                                "pages_inspected": len(s.get("corpus") or [])},
            "profile_selected": "%s @ %s (%s)" % (s["profile"]["ref"], s["profile"]["version"],
                                                  s["profile"]["lifecycle"]),
            "variants_recognized": recognized,
            "probable_inconsistencies": counts.get("probable_inconsistency", 0),
            "advisory_differences": counts.get("advisory_difference", 0),
            "intentional_exceptions": len(s.get("applied_exceptions") or []),
            "intentional_exception_waivers": counts.get("intentional_exception", 0),
            "unresolved_human_decisions": len([q for q in questions if q.get("status") == "awaiting_human"]),
            "human_decision_needed_evaluations": counts.get("human_decision_needed", 0),
            "insufficient_evidence": counts.get("insufficient_evidence", 0),
            # A2: the normal view states HOW MANY expectations are advisory and why-in-one-line. It does
            # not replay one downgrade event per page per expectation; that evidence lives in the audit
            # view and in observations/, undiminished.
            "profile_expectations_advisory": ag.get("expectations_currently_advisory", 0),
            "advisory_grounding_detail_available": not legacy_grounding,
            "legacy_posture_downgrade_count": s.get("posture_downgrades", 0) if legacy_grounding else None,
            "profiles_selected": ag.get("profiles_selected", 0),
            "profile_decisions_recorded": len(ag.get("decisions_recorded") or []),
            "profile_decisions_rejected": len(ag.get("decisions_rejected") or []),
            "posture_downgrades": s.get("posture_downgrades", 0),
            "findings_recorded": len(findings),
            # The concise closure answer: how many findings are mechanically verified closed, and how many
            # were written but not verified. A reader should not have to open two ledgers to learn this.
            "verified_closed": rec["counts"][pc.VERIFIED_CLOSED],
            "repair_applied_unverified": rec["counts"][pc.REPAIR_APPLIED_UNVERIFIED],
            "verification_incomplete": rec["counts"][pc.VERIFICATION_INCOMPLETE],
            "reproduced_after_repair": rec["counts"][pc.REPRODUCED_AFTER_REPAIR],
            "closure_invalidated": rec["counts"][pc.CLOSURE_INVALIDATED],
            "not_closed": rec["counts"][pc.NOT_CLOSED],
            "closure_unverifiable": rec["counts"]["closure_unverifiable"],
            "course_files_changed": 0,
            "any_write_performed": False,
            # The historical outcome NEVER replaces the current one. A reinspection reports both, so a
            # reader can see what the earlier operation concluded and what today's controls and today's
            # artifacts conclude, without opening the earlier workspace.
            "carries_forward_historical_operation": bool(contrast),
            "historical_summary": (None if not contrast else {
                "historical_operation_id": contrast["historical_operation"]["operation_id"],
                "historical_run": contrast["historical_operation"]["run"],
                "generation": contrast.get("generation"),
                "historical_findings_total": (contrast["historical_outcome"] or {}).get("findings_total"),
                "current_findings_total": (contrast["current_outcome"] or {}).get("findings_total"),
                "still_reported": len(contrast["outcome_delta"]["still_reported"]),
                "no_longer_reported": len(contrast["outcome_delta"]["no_longer_reported"]),
                "newly_reported": len(contrast["outcome_delta"]["newly_reported"]),
                "decisions_reopened": contrast.get("decisions_reopened") or [],
                "decisions_carried_binding": contrast.get("decisions_carried_binding") or [],
                "historical_evidence_preserved_unchanged":
                    contrast["historical_operation"].get("evidence_preserved_unchanged"),
                "linkage_verifies": contrast.get("link_verifies"),
            }),
            "next_useful_decision": _next_decision(findings, questions),
        }
        detailed = {
            "findings_by_type": {k: [_finding_row(f) for f in v] for k, v in sorted(by_kind.items())},
            "variant_resolution": variants,
            "intentional_exceptions": [e for e in (led.get("no_change_ledger") or [])
                                       if e.get("kind") == "intentional_exception"],
            "advisory_differences": [e for e in (led.get("no_change_ledger") or [])
                                     if e.get("kind") == "advisory_difference"],
            "refuted_candidates": [e for e in (led.get("no_change_ledger") or [])
                                   if e.get("kind") == "refuted_candidate"],
            "not_applicable": [e for e in (led.get("no_change_ledger") or [])
                               if e.get("kind") == "not_applicable"],
            "open_questions": questions,
            "analyzers": s.get("analyzers"),
            # A2: advisory behaviour GROUPED — one row per expectation/variant, not one per page.
            # the linked finding -> repair -> check evidence, one row per finding
            "closures": [{"finding_ref": c.get("finding_ref"),
                          "current_disposition": c.get("current_disposition"),
                          "repair_operation_id": c.get("repair_operation_id"),
                          "repair_batch_ref": c.get("repair_batch_ref"),
                          "required_checks": c.get("required_checks"),
                          "receipts": c.get("receipts"),
                          # Which recheck episode this reading rests on, how many were recorded, and what
                          # the finding's history was — so "closed" and "closed, then broke, then fixed"
                          # are distinguishable without opening the ledger.
                          "governing_episode_seq": c.get("governing_episode_seq"),
                          "recheck_episode_count": c.get("recheck_episode_count"),
                          "superseded_episodes": c.get("superseded_episodes"),
                          "historical_verified_closure": c.get("historical_verified_closure"),
                          "closure_history": c.get("closure_history"),
                          "reasons": c.get("reasons")} for c in closures],
            # Surfaced at THIS level too, not only in the summary count: a record that failed its own
            # integrity check is a thing to look at, and a detailed view that omitted it would read as
            # though every stored closure were sound.
            "closures_unverifiable": unverifiable,
            "advisory_grounding_by_expectation": ag.get("by_expectation") or [],
            "profile_decisions_recorded": ag.get("decisions_recorded") or [],
            "profile_decisions_rejected": ag.get("decisions_rejected") or [],
            # historical vs current, finding by finding, plus why each earlier human decision did or did
            # not carry. Same object the normal view summarised and the audit view prints whole.
            "historical_contrast": (None if not contrast else {
                "historical_operation": contrast["historical_operation"],
                "supersession": contrast["supersession"],
                "artifact_basis": contrast["artifact_basis"],
                "historical_outcome": contrast["historical_outcome"],
                "current_outcome": contrast["current_outcome"],
                "outcome_delta": contrast["outcome_delta"],
                "decision_carry": contrast["decision_carry"],
            }),
        }
        audit = {
            "corpus": [{"artifact": a["artifact_ref"], "discovery_hash": a.get("discovery_hash")}
                       for a in baseline.get("artifacts", [])],
            "corpus_digest": baseline.get("discovery_hash"),
            "course_source_hashes": self.course_source_hashes(),
            "profile": s.get("profile"),
            "inherited_control_refs": s.get("inherited_control_refs"),
            "runbook": s.get("runbook"), "lane": s.get("lane"), "authorization": s.get("authorization"),
            "target_surface": s.get("target_surface"),
            "observation_index": ws.get("observation_index"),
            "evaluation_trace_note": ("per-artifact observations, role-matching evidence, and variant-selection "
                                      "evidence are in observations/ (inspection_depth=%s)" % s.get("inspection_depth")),
            "finding_identity": s.get("finding_identity"),
            # A2: every individual page-by-expectation downgrade event, retained in full. The normal and
            # detailed views summarise these; nothing here is collapsed or dropped.
            "advisory_grounding": ag,
            # THE COMPLETE CHAIN, per finding:
            #   finding -> handoff -> preview -> authorization -> live batch -> trusted check execution
            #           -> receipt -> closure
            "closure_chain": closures,
            "closure_records_unverifiable": unverifiable,
            "closure_reconciliation": {
                "counts": rec["counts"],
                "by_disposition": rec["by_disposition"],
                "dispositions_governed": rec["dispositions_governed"],
                "note": ("one canonical derivation (polish_closure.reconcile_closure) produced every "
                         "disposition shown at every level of this report; the levels differ in how much "
                         "of that ONE reconciled state they display, never in how it was computed"),
            },
            "trusted_check_registry": sorted(pc.TRUSTED_CHECKS),
            "closure_protocol_version": pc.PROTOCOL_VERSION,
            "finding_lifecycle": [{"finding_id": f["finding_id"], "disposition": f.get("disposition"),
                                   "currently_reproduced": f.get("currently_reproduced"),
                                   "class": f.get("finding_class"), "priority": f.get("priority"),
                                   "last_reproduced_in": f.get("last_reproduced_in"),
                                   "not_reproduced_in": f.get("not_reproduced_in"),
                                   "active_question_ref": f.get("active_question_ref")} for f in findings],
            "preserved_negative_evidence": led.get("no_change_ledger") or [],
            "run_state": {"session_log": wb.load_yaml(wb.sp(run, wb.SESSION_LOG)).get("sessions", []),
                          "workspace_id": ws.get("workspace_id"), "entry_type": ws.get("entry_type")},
            "untouched_verification": {
                "course_files_written": [], "change_batch": None, "write_path_present": False,
                "course_git": self.git_report(),
                "byte_comparison": s.get("course_untouched_verification") or {},
                "note": "every course artifact was re-hashed at the end of the inspection and compared with "
                        "the hash taken before it began; this entry type also has no writable scope and no "
                        "write-authorization path, and preview/approve/apply fail closed",
            },
            "authorization_record": {k: v for k, v in (self.spec.get("human_authorization") or {}).items()},
            # the complete linkage: historical pins, current pins, the supersession delta, the
            # re-established artifact basis, every decision-carry decision and its reasons, and the
            # re-verification of the historical operation's own durable evidence
            "historical_contrast": contrast,
            "operation_identity": (wb.load_workspace(run).get("operation_identity") or
                                   {"operation_id": self.op_id, "generation": self.generation,
                                    "base_operation_id": self.base_op_id}),
        }
        return {"normal": normal, "detailed": detailed, "audit": audit}

    def course_source_hashes(self):
        """Hash the COURSE originals (raw bytes, unmodified) — the untouched-verification evidence."""
        out = []
        for rel in self.corpus:
            full = os.path.join(self.artifact_root, *rel.split("/"))
            out.append({"artifact": rel, "sha256": pe.sha256_file(full), "size": os.path.getsize(full)})
        return out

    def report(self, run):
        v = self.decision_views(run)
        n, d = v["normal"], v["detailed"]
        s = self._summary(run)
        lines = [
            "%d page(s) inspected using %s." % (n["scope_inspected"]["pages_inspected"], n["profile_selected"]),
            "",
            "%d probable inconsistenc%s" % (n["probable_inconsistencies"],
                                            "y" if n["probable_inconsistencies"] == 1 else "ies"),
            "%d advisory difference(s)" % n["advisory_differences"],
            "%d intentional exception(s)" % n["intentional_exceptions"],
            "%d unresolved profile decision(s)" % n["unresolved_human_decisions"],
            "%d course file(s) changed" % n["course_files_changed"],
        ]
        sections = {
            "Run identity": ("operation %s (entry type %s — not a proof) · runbook %s · lane %s · "
                             "authorization %s · surface %s · tool family %s · analyzers %s · profile %s @ %s (%s)"
                             % (self.op_id, ENTRY_TYPE, s.get("runbook"), s.get("lane"),
                                s.get("authorization"), s.get("target_surface"), TOOL_FAMILY,
                                ", ".join(self.analyzers), s["profile"]["ref"], s["profile"]["version"],
                                s["profile"]["lifecycle"])),
            "Changed files": "None. This is a read-only inspection: it has no writable scope and no "
                             "write-authorization path, and preview/approve/apply fail closed.",
            "Unresolved issues": _rows_by_disposition(d["findings_by_type"]),
            "Warnings": "\n".join(
                ["- %s" % e.get("detail") for e in d["advisory_differences"]]
                + (["- %d profile expectation(s) are currently ADVISORY: no independent human profile "
                    "decision grounds them (%d evaluation event(s) across %d page(s); see the detailed "
                    "view for the per-expectation grouping)"
                    % (n["profile_expectations_advisory"], n.get("posture_downgrades", 0),
                       (s.get("advisory_grounding") or {}).get("pages_inspected", 0))]
                   if n.get("profile_expectations_advisory") else [])
                + (["- %d recorded profile decision(s) did NOT bind and ground nothing; see the detailed view"
                    % n["profile_decisions_rejected"]] if n.get("profile_decisions_rejected") else [])
                + (["- %d expectation evaluation(s) were downgraded to ADVISORY by an EARLIER run; this "
                    "workspace predates the per-expectation grouping, so re-run `inspect` for the detail"
                    % n["legacy_posture_downgrade_count"]]
                   if n.get("legacy_posture_downgrade_count") else [])) or "None.",
            "Gates": ("check:course_family_page_profile passed_automated (the pinned profile is well-formed "
                      "and authority-safe). No release, accessibility, correctness, or source gate is "
                      "asserted or closed by this run."),
            "Human-reserved decisions": "\n".join(
                "- %s: %s" % (q.get("question_id"), q.get("question")) for q in d["open_questions"]) or "None.",
        }
        text = wb.assemble_run_report("Polish — format and course consistency (%s)" % self.op_id, sections)
        text = text.rstrip("\n") + "\n\n## Summary\n\n" + "\n".join(lines) + "\n"
        # A distinct heading, never one of the six required separated sections: the run report's
        # separation rule counts each of those exactly once (check:run_report_structure).
        hc = v.get("audit", {}).get("historical_contrast") if isinstance(v.get("audit"), dict) else None
        if hc:
            text += "\n## Historical operation carried forward\n\n" + "\n".join(
                sup.contrast_lines(hc)) + "\n"
        wb.save_run_report(run, text)
        ws = wb.load_workspace(run)
        refs = list(ws.get("run_report_refs") or [])
        if wb.RUN_REPORT not in refs:
            refs.append(wb.RUN_REPORT)
        ws["run_report_refs"] = refs
        wb.save_workspace(run, ws)
        return text          # the CLI prints the report text, exactly as for every other entry type

    # ---- the course working tree: REPORTED, never touched --------------------------------------------
    def git_report(self):
        # Git writes path names and branch names as the UTF-8 bytes it stores them as (status --porcelain prints
        # paths raw when core.quotePath is off; rev-parse --abbrev-ref always prints the branch raw). Decoding with
        # the platform's codec (cp1252 on a Windows desktop) raised UnicodeDecodeError on a byte it does not define,
        # which nothing below catches; all three calls decode UTF-8 with replacement (CURR-HARNESS-V1-AUDIT-FIX-001).
        try:
            head = subprocess.run(["git", "-C", self.artifact_root, "rev-parse", "HEAD"],
                                  capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            if head.returncode != 0:
                return {"available": False}
            st = subprocess.run(["git", "-C", self.artifact_root, "status", "--porcelain"],
                                capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            modified, untracked, withheld = [], [], 0
            for line in (st.stdout or "").splitlines():
                if not line.strip():
                    continue
                path = line[3:].strip().strip('"')
                # Report the SHAPE of the working tree without enumerating private material. A dirty
                # private tree is reported as a count and a marker; naming each private file here would
                # put an enumeration of private paths into the durable record and the operator console.
                if _excluded(path, self.excluded_paths) or pa.is_private_path(path):
                    withheld += 1
                    continue
                (untracked if line.startswith("??") else modified).append(path)
            br = subprocess.run(["git", "-C", self.artifact_root, "rev-parse", "--abbrev-ref", "HEAD"],
                                capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            out = {"available": True, "head": head.stdout.strip()[:12],
                   "branch": (br.stdout or "").strip(), "modified": sorted(modified),
                   "untracked": sorted(untracked),
                   "note": "reported for evidence; this operation writes nothing here"}
            if withheld:
                out["private_or_excluded_entries_withheld"] = withheld
                out["withheld_note"] = ("%d working-tree entr%s under an excluded/private path %s NOT named "
                                        "here (bind by path, role and status — do not enumerate private "
                                        "material)" % (withheld, "y" if withheld == 1 else "ies",
                                                       "is" if withheld == 1 else "are"))
            return out
        except (OSError, subprocess.SubprocessError):
            return {"available": False}


# ============================ helpers ===========================================================
def _profile_structure_errors(path):
    import check_course_family_page_profile as ccfp
    return ccfp.validate(path)


def _stamp_subject(finding, ev, rel):
    """Record WHAT a finding is about in typed fields, not only in its prose evidence.

    A repair handoff has to say which semantic role must survive the repair and which mismatch must not
    reappear. Deriving that from the CURRENT observation fails exactly when it matters most — after the
    repair, the mismatch is gone, so there is nothing left to read. Stamping it on the finding at the
    moment it is raised keeps the subject available for the whole lifecycle.
    """
    if not isinstance(finding, dict):
        return finding
    finding["expectation_ref"] = ev.get("role_id") or ev.get("pattern_id") or ev.get("expectation")
    finding["mismatch_kind"] = ev.get("mismatch_kind")
    finding["target_artifact"] = rel
    finding["expected_after_repair"] = "conforms"
    return finding


def _advisory_grounding(results, profile, decisions=None, rejected_decisions=None):
    """Aggregate every posture-downgrade event into a shape a human can actually read.

    Returns counts for the normal view, a per-expectation grouping for the detailed view, and the full
    untruncated event list for the audit view. The individual events are never deleted or collapsed —
    they are also still on disk, one file per page, in `observations/`.
    """
    by_key, events = {}, []
    for rel, ref, obs, res in results:
        for ev in res["evaluations"]:
            key = ev.get("role_id") or ev.get("pattern_id") or ev.get("expectation")
            reason = ev.get("posture_downgrade_reason")
            variant = ev.get("variant")
            slot = by_key.setdefault((str(key), str(variant)), {
                "expectation": key, "variant": variant,
                "expectation_group": _expectation_group_of(profile, key),
                "declared_applicability": ev.get("declared_applicability"),
                "effective_applicability": ev.get("effective_applicability"),
                "pages_evaluated": 0, "pages_conforming": 0, "pages_differing": 0,
                "pages_downgraded": 0, "reasons": set(), "related_decision": ev.get("related_decision"),
            })
            slot["pages_evaluated"] += 1
            if ev["outcome"] == "conforms":
                slot["pages_conforming"] += 1
            elif ev["outcome"] in ("advisory_difference", "probable_inconsistency", "human_decision_needed"):
                slot["pages_differing"] += 1
            if reason:
                slot["pages_downgraded"] += 1
                slot["reasons"].add(reason)
                events.append({"artifact": rel, "expectation": key, "variant": variant,
                               "declared_applicability": ev.get("declared_applicability"),
                               "effective_applicability": ev.get("effective_applicability"),
                               "reason": reason})

    answered = pev.answered_decision_ids(decisions)
    groups = []
    for (_k, _v), slot in sorted(by_key.items()):
        if not slot["pages_downgraded"]:
            continue
        rd = slot.get("related_decision")
        slot["human_decision_status"] = ("answered" if rd and str(rd) in answered
                                         else "awaiting_human" if rd else "no_decision_recorded")
        slot["reasons"] = sorted(slot["reasons"])
        groups.append(slot)

    open_decisions = [d["decision_id"] for d in pev.unresolved_decisions(profile)
                      if str(d.get("decision_id")) not in answered]
    return {
        # --- the normal view reads these four numbers, never the events ---
        "profiles_selected": 1,
        # DISTINCT expectations, not (expectation, variant) rows: a human asks "how many of this family's
        # expectations are advisory right now", and the same expectation seen under two variants is one
        # expectation. The per-variant split is what the detailed view is for.
        "expectations_currently_advisory": len({g["expectation"] for g in groups}),
        "advisory_rows": len(groups),
        "unresolved_profile_decisions": len(open_decisions),
        "pages_inspected": len(results),
        # --- the detailed view reads this grouping ---
        "by_expectation": groups,
        "decisions_recorded": [{"decision_maker": d.get("decision_maker"),
                                "decision_source": d.get("decision_source"),
                                "profile_ref": d.get("profile_ref"),
                                "profile_version": d.get("profile_version"),
                                "course_identity": d.get("course_identity"),
                                "source": d.get("_source"),
                                "posture_decisions": d.get("posture_decisions") or []}
                               for d in (decisions or [])],
        # a decision that did NOT bind is disclosed, never silently dropped
        "decisions_rejected": [{"problems": r["problems"], "source": (r["decision"] or {}).get("_source")}
                               for r in (rejected_decisions or [])],
        # --- the audit view reads the complete, untruncated event list ---
        "downgrade_events": len(events),
        "events": events,
    }


def _expectation_group_of(profile, key):
    for r in (profile.get("structural_roles") or []):
        if r.get("role_id") == key:
            return r.get("expectation_group")
    for p in (profile.get("optional_patterns") or []):
        if p.get("pattern_id") == key:
            return p.get("expectation_group")
    if str(key or "").startswith("title_policy"):
        return (profile.get("title_policy") or {}).get("expectation_group")
    return None


def _decision_authority(ev):
    return {"mechanical": "automated", "interpretive": "reviewer"}.get(ev.get("finding_class"), "reviewer")


def _priority(severity):
    return {"none": "low", "low": "low", "medium": "medium", "high": "high"}.get(severity, "medium")


def _kind_of(f):
    m = re.search(r"^FC-([a-z]+)-", str(f.get("finding_id") or ""))
    return m.group(1) if m else "other"


def _finding_row(f):
    return {"finding_id": f["finding_id"], "artifact_ref": f.get("artifact_ref"),
            "disposition": f.get("disposition"), "class": f.get("finding_class"),
            "priority": f.get("priority"), "summary": str(f.get("evidence") or "").split("\n")[0],
            "active_question_ref": f.get("active_question_ref")}


def _finding_evidence(rel, ev, profile):
    parts = ["%s: %s" % (rel, ev["mismatch_kind"].replace("_", " "))]
    if ev.get("role_id"):
        parts.append("semantic role: %s" % ev["role_id"])
    if ev.get("pattern_id"):
        parts.append("pattern: %s" % ev["pattern_id"])
    parts.append("expected: %s" % ev.get("expected"))
    parts.append("observed: %s" % ev.get("observed"))
    parts.append("variant: %s" % ev.get("variant"))
    parts.append("applicability: declared %s / effective %s"
                 % (ev.get("declared_applicability"), ev.get("effective_applicability")))
    if ev.get("posture_downgrade_reason"):
        parts.append("posture: %s" % ev["posture_downgrade_reason"])
    parts.append("severity: %s" % ev.get("severity"))
    parts.append("profile: %s @ %s" % (pev.profile_id(profile), profile.get("version")))
    parts.append("basis: %s" % ev.get("evidence"))
    parts.append("human-reserved: this finding prepares a human decision; it certifies no correctness, "
                 "accessibility, source legality, or release readiness")
    return "\n".join(str(p) for p in parts)


def _decision_evidence(dec, profile):
    opts = "; ".join("%s = %s (%s)" % (o.get("option_id"), o.get("label"), o.get("consequence"))
                     for o in (dec.get("decision_options") or []))
    return "\n".join([
        "open course-family profile decision: %s" % dec["decision_id"],
        "question: %s" % dec.get("question"),
        "why a human: %s" % dec.get("why_human_input_is_needed"),
        "affected expectations: roles %s ; patterns %s"
        % (dec.get("affects_roles") or [], dec.get("affects_patterns") or []),
        "options: %s" % opts,
        "recommended option (a recommendation, NOT a decision): %s" % dec.get("recommended_option"),
        "current conservative behaviour until answered: %s" % dec.get("current_behavior_until_answered"),
        "profile: %s @ %s" % (pev.profile_id(profile), profile.get("version")),
        "the harness does not answer this; it waits for a real human answer",
    ])


def _no_change_ledger(results, profile):
    """Preserve the evidence that produced NO finding: intentional exceptions, advisory differences,
    not-applicable expectations, conforming roles, and the candidate findings this family profile refutes."""
    out = []
    conforming = {}
    for rel, ref, obs, res in results:
        for ev in res["evaluations"]:
            o = ev["outcome"]
            if o == "intentional_exception":
                out.append({"entry_id": "nc-exc-%s-%s" % (ev.get("exception_id"), _slug(rel)),
                            "kind": "intentional_exception", "artifact": rel,
                            "exception_id": ev.get("exception_id"),
                            "detail": "%s: %s (observed %r)" % (ev.get("exception_id"), ev.get("expected"),
                                                                ev.get("observed")),
                            "evidence": ev.get("exception_rationale") or ev.get("evidence"),
                            "requires_human_confirmation": ev.get("requires_human_confirmation", False)})
            elif o == "advisory_difference":
                out.append({"entry_id": "nc-adv-%s-%s" % (ev.get("mismatch_kind"), _slug(rel)),
                            "kind": "advisory_difference", "artifact": rel,
                            "detail": "%s on %s: expected %r, observed %r"
                                      % (ev.get("mismatch_kind"), rel, ev.get("expected"), ev.get("observed")),
                            "evidence": ev.get("evidence"),
                            "why_no_finding": "an advisory expectation is recorded, never blocking"})
            elif o == "not_applicable":
                out.append({"entry_id": "nc-na-%s-%s" % (ev.get("role_id") or ev.get("pattern_id"), _slug(rel)),
                            "kind": "not_applicable", "artifact": rel,
                            "detail": "%s does not apply to this page" % (ev.get("role_id") or ev.get("pattern_id")),
                            "evidence": ev.get("evidence")})
            elif o == "conforms" and (ev.get("role_id") or ev.get("pattern_id")):
                key = ev.get("role_id") or ev.get("pattern_id")
                conforming[key] = conforming.get(key, 0) + 1
    for key, n in sorted(conforming.items()):
        out.append({"entry_id": "nc-ok-%s" % key, "kind": "conforming_expectation",
                    "detail": "%s conforms on %d page(s)" % (key, n),
                    "evidence": "no change proposed"})
    out.extend(_refuted_candidates(results, profile))
    return out


def _refuted_candidates(results, profile):
    """The findings a DIFFERENT profile would have raised here, recorded with the evidence that refutes
    them — so a future review does not re-raise them and a reader can see what was deliberately not flagged."""
    out = []
    tp = profile.get("title_policy") or {}
    if tp.get("markdown_h1") in ("prohibited", "prohibited_as_duplicate"):
        pages = [rel for rel, ref, obs, res in results if int(obs["title"]["markdown_h1_count"]) == 0]
        if pages:
            out.append({"entry_id": "nc-refuted-missing_h1", "kind": "refuted_candidate",
                        "candidate": "the page is missing a visible Markdown H1 page title",
                        "artifacts": pages,
                        "refuted_by": "This family's title model is title_policy.markdown_h1=%s with a %s YAML "
                                      "title: the absence of an H1 is the convention, and adding one would "
                                      "duplicate the rendered page title. %d/%d page(s) have 0 H1 headings."
                                      % (tp.get("markdown_h1"), tp.get("yaml_title"), len(pages), len(results))})
    alias_rows = []
    for rel, ref, obs, res in results:
        for ev in res["evaluations"]:
            if ev["outcome"] == "conforms" and ev.get("match_mode") in ("normalized", "normalized_prefix") \
                    and ev.get("role_id"):
                alias_rows.append("%s:%s" % (rel, ev["role_id"]))
    if alias_rows:
        out.append({"entry_id": "nc-refuted-label_variation", "kind": "refuted_candidate",
                    "candidate": "the section label does not match the expected section name exactly",
                    "artifacts": sorted(alias_rows),
                    "refuted_by": "The label is an ACCEPTED alias (or an accepted per-topic suffix) for the "
                                  "declared semantic role under this family's governed match policy. A "
                                  "semantic role is evaluated separately from its display label."})
    declared_roles = sorted(r.get("role_id") for r in (profile.get("structural_roles") or []))
    out.append({"entry_id": "nc-refuted-foreign_vocabulary", "kind": "refuted_candidate",
                "candidate": "the pages are missing the generic public-page sections (e.g. Overview, Practice)",
                "artifacts": ["<corpus>"],
                "refuted_by": "This corpus was evaluated against its OWN course-family profile, whose declared "
                              "roles are %s. A generic page profile's section vocabulary is not an expectation "
                              "for this family and produced no finding." % declared_roles})
    return out


def _slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "-", str(s)).strip("-")[:60]


def _rows_by_disposition(by_kind):
    """Group the report's unresolved-issue list by workflow disposition, so a deferred or rejected finding
    is never presented alongside an open one as if it were the same thing."""
    rows = [r for v in by_kind.values() for r in v]
    if not rows:
        return "None."
    groups = {}
    for r in rows:
        groups.setdefault(r.get("disposition") or "unknown", []).append(r)
    out = []
    for disp in sorted(groups):
        out.append("%s:" % disp)
        for r in sorted(groups[disp], key=lambda x: x["finding_id"]):
            out.append("  - %s [%s/%s] %s" % (r["finding_id"], r.get("class"), r.get("priority"), r["summary"]))
    return "\n".join(out)


def _next_decision(findings, questions):
    awaiting = [q for q in questions if q.get("status") == "awaiting_human"]
    if awaiting:
        return ("Answer the open course-family profile question %s (or defer it); the affected expectations "
                "stay advisory until you do." % awaiting[0].get("question_id"))
    openish = [f for f in findings if f.get("disposition") in ("open", "selected")]
    if openish:
        return ("Select a finding to repair (e.g. %s) and open a SEPARATE owner-scoped Polish repair "
                "operation for it — this inspection cannot write." % openish[0]["finding_id"])
    return "No open finding and no open question; nothing is pending."


def family_specific_tokens(path=None):
    """Executable evidence that the OPERATION adapter is course-agnostic."""
    return pa.family_specific_tokens(path or os.path.abspath(__file__))
