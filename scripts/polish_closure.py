#!/usr/bin/env python3
"""curriculum-agent-v3 — the Polish REPAIR CLOSURE protocol.

The protocol dispatches only checks in the trusted registry (`TRUSTED_CHECKS`) below, and the ONE
originating analyzer registered today is `check:format_consistency_page_anatomy` (`ANALYZER_CHECK_ID`) —
the single analyzer surface `reconcile_closure` treats as the finding's originator. The record shapes and
the dispatch mechanism do not name a specific analyzer, but the protocol is not exercised against any
other analyzer family, and this module does not generalize to hypothetical ones.

    inspection finding -> typed HANDOFF -> preview-bound repair + Apply -> TRUSTED check dispatch
                       -> durable RECEIPT -> mechanically reconciled CLOSURE

Before this module, an inspection finding, the repair operation that fixed it, the checks that were run,
and the conclusion "closed" lived in four places that agreed **by convention**: a shared finding-id string,
a human reading two ledgers, and a `required_checks` list that was digest-bound but never executed. Every
one of those is a place where a repair could be believed rather than verified.

Four separations this module enforces, none of which may be collapsed:

* **A handoff constrains; it never authorizes.** It binds WHICH finding, on WHICH artifact, under WHICH
  profile and version, with WHICH checks required. It carries no writable scope, no preview id, and no
  grant — write authority stays where it was, in a separate human-approved, preview-bound authorization.
* **Only code dispatches a check.** `required_checks` resolves through `TRUSTED_CHECKS`, a registry defined
  in this file. An operation spec, a course file, durable state, a report, or a fixture may NAME a check;
  none of them may supply one. There is no path, no command, no hook, and no plugin loader here, so there
  is nothing for untrusted data to point at.
* **A receipt records what was actually executed, and is re-verified rather than believed.** It binds the
  implementation and its version, the source finding, the repair operation and batch, the pinned profile
  and version, the LIVE target and its postimage hash, and the typed result. At closure time every one of
  those is re-derived from current reality; a receipt whose bound facts no longer hold closes nothing.
* **Closure is reconciled, never asserted.** `verified_closed` requires a valid handoff, an applied batch,
  an executed passing receipt for EVERY required check, and a live artifact that still matches. Anything
  less gets its own honest typed disposition and says why.

An HONEST LIMIT, stated so it is not mistaken for a stronger claim: a receipt is auditable and re-derived,
not cryptographically unforgeable. Its digest is recomputed on load, so a hand-edited field is caught. The
real defence is that closure re-checks the receipt's claims against the live artifact, the applied batch,
and the pinned profile — facts an editor of `_state` cannot fabricate without actually performing the
repair. This is the same discipline the preview digest uses, and it is evidence, not certification.
"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_engine as pe  # noqa: E402
import polish_lineends as le  # noqa: E402
import polish_page_anatomy as pa  # noqa: E402
import polish_profile_eval as pev  # noqa: E402


class ClosureError(Exception):
    """Fail-closed closure-protocol violation (unregistered check, unbound handoff, forged or stale
    receipt, closure claimed without evidence)."""


PROTOCOL_VERSION = "0.2.0"

HANDOFF_SCHEMA = "polish_repair_handoff"
RECEIPT_SCHEMA = "polish_recheck_receipt"
EPISODE_SCHEMA = "polish_recheck_episode"
CLOSURE_SCHEMA = "polish_finding_closure"

# ---- typed closure dispositions ---------------------------------------------------------------------
# These describe WHAT IS KNOWN about one finding right now. They are not a readiness ladder, are never
# conflated with gate_status or the ledger's workflow disposition, and none of them certifies anything.
#
# The two non-closed-but-repaired dispositions are DISJOINT, and the axis between them is deliberately
# "did verification return an answer?" — because the two demand different human actions:
#
#   repair_applied_unverified  the write landed and verification RESOLVED NEGATIVELY, or was never
#                              attempted at all. Something is KNOWN and it is not good enough.
#   verification_incomplete    a verification episode exists, nothing in it failed, and it still does not
#                              satisfy the requirement against the CURRENT basis. The answer is UNKNOWN,
#                              and re-running the recheck against current reality is what resolves it.
#
# An unknown is never a pass, and neither of them is ever `verified_closed`.
VERIFIED_CLOSED = "verified_closed"                    # handoff + applied batch + all receipts + live match
REPAIR_APPLIED_UNVERIFIED = "repair_applied_unverified"  # written; verification answered NO, or never ran
VERIFICATION_INCOMPLETE = "verification_incomplete"    # written; verification did not COMPLETE on this basis
REPRODUCED_AFTER_REPAIR = "reproduced_after_repair"    # the analyzer still reports it
CLOSURE_INVALIDATED = "closure_invalidated"            # was closed; the artifact or evidence no longer holds
NOT_CLOSED = "not_closed"                              # no repair evidence at all
CLOSURE_DISPOSITIONS = (VERIFIED_CLOSED, REPAIR_APPLIED_UNVERIFIED, VERIFICATION_INCOMPLETE,
                        REPRODUCED_AFTER_REPAIR, CLOSURE_INVALIDATED, NOT_CLOSED)

ANALYZER_CHECK_ID = "check:format_consistency_page_anatomy"

RESULT_PASSED = "passed_automated"
RESULT_FAILED = "failed"
RESULT_NOT_APPLICABLE = "not_applicable"
CHECK_RESULTS = (RESULT_PASSED, RESULT_FAILED, RESULT_NOT_APPLICABLE)

# ---- protocol version, distinguished from the canonical record (contract) version -------------------
# PROTOCOL_VERSION is the RUNTIME protocol every current builder stamps into a record instance; it is a
# different thing from a contract's own `version:`, which is the version of that record's SHAPE. Today
# both are 0.2.0 and move together, but a shape change and a protocol change are distinct events.
#
# Structural validation and runtime re-derivation accept ONLY a supported protocol_version. A record at any
# other value — missing, a recognized historical version like "0.1.0", or an unrecognized string — does not
# structurally validate and does not re-derive, so a closure can never rest on evidence produced under a
# protocol this code does not implement. Real historical evidence recorded under an older protocol is
# PRESERVED exactly as it is; it simply does not produce a fresh verified_closed under the current protocol
# until a real operation re-records it. `_HISTORICAL_PROTOCOLS` is named only so the refusal can say which.
SUPPORTED_PROTOCOLS = (PROTOCOL_VERSION,)
_HISTORICAL_PROTOCOLS = ("0.1.0",)

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _is_sha256(s):
    """True iff `s` is a lowercase 64-hex SHA-256 digest string."""
    return isinstance(s, str) and bool(_SHA256_RE.match(s))


def protocol_problem(pv, record_kind):
    """One fail-closed message if `pv` is not the current supported protocol version, else None."""
    if pv in SUPPORTED_PROTOCOLS:
        return None
    if not pv:
        return ("%s carries no protocol_version — the current protocol is %s and an unversioned record "
                "cannot be shown to implement it" % (record_kind, PROTOCOL_VERSION))
    if pv in _HISTORICAL_PROTOCOLS:
        return ("%s was recorded under historical protocol %s, which the current protocol (%s) does not "
                "re-derive; the record is preserved as history and does not produce a current "
                "verified_closed until a real operation re-records it" % (record_kind, pv, PROTOCOL_VERSION))
    return ("%s carries unsupported protocol_version %r — the current protocol is %s"
            % (record_kind, pv, PROTOCOL_VERSION))


# ============================ canonical json / digests ==========================================
def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)


def _digest(obj):
    return pe.sha256_bytes(_canon(obj).encode("utf-8"))


def path_escapes(rel):
    """True when a declared repo-relative path is not actually repo-relative.

    `os.path.isabs` alone is not enough and the difference is platform-specific: on Windows,
    `ntpath.isabs("/etc/passwd")` is FALSE — a bare leading slash is drive-RELATIVE there — so a
    POSIX-absolute path would slip a guard that trusted it. The leading separator and the drive-letter
    form are therefore tested explicitly, on every platform.
    """
    p = str(rel or "").replace("\\", "/")
    if not p:
        return True
    if p.startswith("/") or p.startswith("//"):
        return True
    if len(p) > 1 and p[1] == ":":
        return True
    if os.path.isabs(p):
        return True
    return ".." in p.split("/")


def _short(value, limit=80):
    """Bound what a refusal message may echo from an untrusted record. Refusal reasons are DISCLOSED —
    they reach the run report and the operator console — so a hostile record must not be able to use that
    channel to republish itself."""
    s = " ".join(str(value).split())
    return s if len(s) <= limit else s[:limit] + "..."


# ============================ the TRUSTED check registry ========================================
# The complete set of checks this protocol can dispatch. It is a dict of CODE, in this file. There is no
# loader, no entry point, no path, and no command anywhere in this module, so an operation, a course file,
# durable state, a report, or a fixture has nothing to point at: it may NAME one of these ids and nothing
# else. An id that is not a key here is refused rather than skipped — a silently-skipped required check is
# how "verified" becomes a lie.
#
# Each implementation receives ONLY the frozen CheckContext the dispatcher built from verified inputs. No
# implementation reads a spec, a state file, or the course tree on its own.

_CHECK_ID_RE = re.compile(r"^check:[a-z0-9_]+$")

# Ids used by operations authored BEFORE this protocol existed. They are code-defined aliases, not data:
# durable state written by an earlier run still resolves, and nothing new should use them.
LEGACY_CHECK_ALIASES = {
    "check:public_boundary(key-free)": "check:public_boundary_key_free",
    "check:public_boundary(key-free scan)": "check:public_boundary_key_free",
    "check:polish_change_batch(owner-scope+boundary)": "check:polish_change_batch",
    "check:external_repair_applied(postimage+transform)": "check:external_repair_applied",
    "check:live_artifact_intact(raw postimage == expected_output)": "check:live_artifact_intact",
    "check:format_consistency_page_anatomy_recheck": "check:format_consistency_page_anatomy",
}


def _chk_change_batch(ctx):
    """Owner scope + surface boundary still hold for the applied batch."""
    ok = bool(ctx["owner_scope_ok"])
    return ok, ("owner-scoped to lane %r on surface %r" % (ctx["owner_lane"], ctx["target_surface"])
                if ok else "the applied batch is not owner-scoped to its declared lane/surface")


def _chk_repair_applied(ctx):
    """The approved transform actually took: the canonical postimage matches and no anchor survives."""
    post_ok = ctx["sandbox_canonical_sha256"] == ctx["declared_postimage_sha256"]
    anchors = [a for a in (ctx["anchors"] or []) if a and a in ctx["live_text"]]
    ok = post_ok and not anchors
    if ok:
        return True, "canonical postimage matches the approved postimage and no pre-repair anchor survives"
    if not post_ok:
        return False, "the applied canonical postimage does not match the approved postimage"
    return False, "a pre-repair anchor is still present after the repair (%d)" % len(anchors)


def _chk_key_free(ctx):
    """The public result carries no answer-key/private marker."""
    hits = sorted(ctx["key_leaks"] or [])
    return (not hits), ("no answer-key or private marker on the public result" if not hits
                        else "the public result carries private marker(s): %s" % hits[:3])


def _chk_live_intact(ctx):
    """The LIVE artifact holds exactly the approved output bytes.

    This is the check that distinguishes a real repair from a sandbox one: it is computed from the bytes
    at the live path under the artifact root, never from the _state working copy.
    """
    ok = bool(ctx["live_exists"]) and ctx["live_postimage_sha256"] == ctx["expected_output_sha256"]
    if ok:
        return True, "the live artifact holds exactly the approved output bytes"
    if not ctx["live_exists"]:
        return False, "the live artifact does not exist at the approved target"
    return False, "the live artifact does not hold the approved output bytes (it changed after Apply)"


def _chk_page_anatomy(ctx):
    """Re-run the page-anatomy analyzer over the LIVE artifact under the pinned profile.

    This is what makes closure evidential rather than merely mechanical: the same analyzer that raised the
    finding re-observes the repaired page and the expected outcome must hold for the SAME semantic role.
    A repair that changed the bytes but destroyed the role fails here.
    """
    profile = ctx["profile"]
    if not profile:
        return None, "no course-family profile is pinned for this repair; the analyzer check is not applicable"
    role_id = ctx["expected_role_id"]
    if not role_id:
        return None, "the handoff names no semantic role; the analyzer check is not applicable"
    if not ctx["expected_outcome"] and not ctx["expected_mismatch_absent"]:
        # With no stated post-repair expectation there is nothing to compare the observation against, and
        # the checks below would fall through to a pass while the detail line reported whatever it found.
        # `not_applicable` is the honest answer, and reconcile_closure refuses to count it as satisfying a
        # required check.
        return None, ("the handoff states no post-repair expectation for role %r; the analyzer check "
                      "verifies nothing" % role_id)
    obs = pa.observe(ctx["live_target"], ctx["live_text"], profile_scope=pev.profile_id(profile))
    leaks = pa.observation_private_leaks(obs)
    if leaks:
        raise ClosureError("observation of the repaired artifact carries private content: %s" % leaks)
    res = pev.evaluate_page(obs, profile, ctx["live_target"], ctx["grounded_control_refs"],
                            ctx["profile_decisions"])
    rows = [e for e in res["evaluations"] if e.get("role_id") == role_id]
    if not rows:
        return False, ("the semantic role %r is no longer recognized on the repaired artifact — the repair "
                       "changed the bytes but lost the role" % role_id)
    want = ctx["expected_outcome"]
    got = [e.get("outcome") for e in rows]
    kinds = [e.get("mismatch_kind") for e in rows if e.get("mismatch_kind")]
    if want and want not in got:
        return False, ("the analyzer expected outcome %r for role %r after the repair, observed %s"
                       % (want, role_id, got))
    if ctx["expected_mismatch_absent"] and ctx["expected_mismatch_absent"] in kinds:
        return False, ("the repaired artifact still reports %r for role %r"
                       % (ctx["expected_mismatch_absent"], role_id))
    return True, ("the analyzer re-observed role %r on the LIVE artifact and it %s"
                  % (role_id, ", ".join(sorted(set(got)))))


TRUSTED_CHECKS = {
    "check:polish_change_batch": {
        "impl": _chk_change_batch, "version": "0.1.0",
        "title": "the applied batch is still owner-scoped and within its surface",
    },
    "check:external_repair_applied": {
        "impl": _chk_repair_applied, "version": "0.1.0",
        "title": "the approved transform took and no pre-repair anchor survives",
    },
    "check:public_boundary_key_free": {
        "impl": _chk_key_free, "version": "0.1.0",
        "title": "the public result carries no answer-key or private marker",
    },
    "check:live_artifact_intact": {
        "impl": _chk_live_intact, "version": "0.1.0",
        "title": "the LIVE artifact holds exactly the approved output bytes",
    },
    "check:format_consistency_page_anatomy": {
        "impl": _chk_page_anatomy, "version": "0.1.0",
        "title": "the originating analyzer re-observes the repaired artifact under the pinned profile",
    },
}


def resolve_check_id(check_id):
    """Resolve a NAMED check to a trusted implementation, or fail closed.

    Every refusal path below exists because the alternative is worse than an error: an unresolvable id that
    were merely skipped would let a repair claim it satisfied a check nobody ran.
    """
    raw = check_id
    if not isinstance(check_id, str) or not check_id.strip():
        raise ClosureError("a required check id must be a non-empty string")
    cid = LEGACY_CHECK_ALIASES.get(check_id.strip(), check_id.strip())
    # Belt and braces on top of the registry lookup: refuse anything SHAPED like a path, a command, or an
    # import target, so a hostile id is rejected for what it is rather than merely missing from the dict.
    if not _CHECK_ID_RE.match(cid):
        raise ClosureError("required check %r is not a governed check id — this protocol dispatches only "
                           "registered internal implementations, never a path, module, command, or hook"
                           % _short(raw))
    entry = TRUSTED_CHECKS.get(cid)
    if entry is None:
        raise ClosureError("required check %r is not in the trusted check registry %s — a check that cannot "
                           "be dispatched may not be treated as satisfied"
                           % (_short(cid), sorted(TRUSTED_CHECKS)))
    return cid, entry


# ============================ the typed repair handoff ==========================================
def build_handoff(source_operation_id, finding, analyzer_id, profile, artifact_root_id, target,
                  owner_lane, target_surface, required_checks, observation_evidence=None,
                  expected_role_id=None, expected_outcome=None, expected_mismatch_absent=None, date=None):
    """Create the typed handoff from a SELECTED, repairable inspection finding.

    It constrains a repair and authorizes nothing. Note what is deliberately absent: no writable_scope, no
    authorized_preview_id, no grant, no ceiling. Write authority is a separate, human-approved,
    preview-bound decision, and putting even a hint of it here would make the handoff a second route to it.
    """
    if not finding or not finding.get("finding_id"):
        raise ClosureError("a handoff must name the source finding")
    checks = [resolve_check_id(c)[0] for c in (required_checks or [])]
    if not checks:
        raise ClosureError("a handoff must require at least one trusted check — a repair that requires no "
                           "check could never be verified, only asserted")
    body = {
        "schema_type": HANDOFF_SCHEMA,
        "protocol_version": PROTOCOL_VERSION,
        "source_operation_id": source_operation_id,
        "source_finding_ref": finding["finding_id"],
        "source_finding_class": finding.get("finding_class"),
        "analyzer_id": analyzer_id,
        "profile_ref": pev.profile_id(profile) if profile else None,
        "profile_version": (profile or {}).get("version"),
        "artifact_root_id": artifact_root_id,
        "target": target,
        "owner_lane": owner_lane,
        "target_surface": target_surface,
        "required_checks": sorted(set(checks)),
        "expected_role_id": expected_role_id,
        "expected_outcome": expected_outcome,
        "expected_mismatch_absent": expected_mismatch_absent,
        "observation_evidence": observation_evidence or {},
        "baseline_ref": finding.get("baseline_ref"),
        "date": date,
        "grants": {
            "write_authorization": False, "private_content": False, "release_authority": False,
            "operating_authorization": False,
        },
        "limitations": ("Constrains a repair; confers nothing. Write authority remains a separate, "
                        "human-approved, preview-bound authorization."),
    }
    body["handoff_digest"] = _digest({k: v for k, v in body.items() if k != "handoff_digest"})
    return body


HANDOFF_FORBIDDEN_FIELDS = ("writable_scope", "write_authorized", "authorized_preview_id",
                            "write_authorization", "private_content_grant", "authorization_ceiling",
                            "grants_write", "release_authority", "proof_id")


def handoff_problems(handoff, profile=None, artifact_root_id=None, finding_id=None, finding=None,
                     require_profile=True):
    """Fail-closed verification of a handoff against the run that is about to honour it. [] means it binds.

    Pass `finding` (the record, not just its id) wherever it is available: the handoff's post-repair
    expectation must describe the SUBJECT OF THAT FINDING. Without that comparison the analyzer check can
    be required, run, and pass — against a different role than the one that was broken.
    """
    probs = []
    if not isinstance(handoff, dict):
        return ["repair handoff is not a record"]
    if handoff.get("schema_type") != HANDOFF_SCHEMA:
        probs.append("schema_type %r is not %r" % (_short(handoff.get("schema_type")), HANDOFF_SCHEMA))
    pp = protocol_problem(handoff.get("protocol_version"), "repair handoff")
    if pp:
        probs.append(pp)
    for f in HANDOFF_FORBIDDEN_FIELDS:
        if f in handoff:
            probs.append("carries %r — a handoff constrains a repair and confers no authority; write "
                         "authority is a separate human-approved, preview-bound grant" % f)
    g = handoff.get("grants") or {}
    for k in ("write_authorization", "private_content", "release_authority", "operating_authorization"):
        if g.get(k) is not False:
            probs.append("grants.%s must be exactly false (found %r)" % (k, _short(g.get(k))))
    for f in ("source_operation_id", "source_finding_ref", "analyzer_id", "target", "owner_lane",
              "target_surface", "artifact_root_id"):
        if not str(handoff.get(f) or "").strip():
            probs.append("missing %s" % f)
    # The target must be a repo-relative path inside the artifact root, and never private material. A
    # handoff naming a private path would aim the whole downstream chain — checks, receipts, closure — at
    # content no Polish operation of this shape may open.
    tgt = str(handoff.get("target") or "").replace("\\", "/")
    if tgt:
        if path_escapes(tgt):
            probs.append("target %r is absolute or escapes the artifact root" % _short(tgt))
        if pa.is_private_path(tgt):
            probs.append("target %r is a private path — a repair handoff addresses public artifacts, and "
                         "private assessment material is never opened by this chain" % _short(tgt))
    if str(handoff.get("target_surface")) == "public" and tgt and pa.is_private_path(tgt):
        probs.append("a public-surface handoff names a private target")
    # the digest is recomputed, so an edited handoff is caught rather than believed
    stored = handoff.get("handoff_digest")
    recomputed = _digest({k: v for k, v in handoff.items() if k != "handoff_digest"})
    if not stored:
        probs.append("carries no handoff_digest")
    elif stored != recomputed:
        probs.append("handoff_digest does not recompute — the handoff was edited after it was created")
    # it must bind to THIS run
    if finding_id is not None and str(handoff.get("source_finding_ref")) != str(finding_id):
        probs.append("names finding %r, not the finding under repair %r"
                     % (_short(handoff.get("source_finding_ref")), _short(finding_id)))
    if artifact_root_id is not None and str(handoff.get("artifact_root_id")) != str(artifact_root_id):
        probs.append("names artifact root %r, not this run's %r — a handoff from a different course "
                     "grounds nothing here" % (_short(handoff.get("artifact_root_id")), _short(artifact_root_id)))
    if profile is None:
        # Fail CLOSED on a missing profile rather than skipping the binding: a handoff that pins a
        # profile and is then verified against none has had its strongest expectation check quietly
        # waived. `require_profile=False` is for STRUCTURAL validation only, where a record is checked
        # for shape with no run to bind it to — never on a path that decides a closure.
        if require_profile and str(handoff.get("profile_ref") or "").strip():
            probs.append("pins profile %r but no profile was supplied to verify against — the profile "
                         "binding cannot be skipped" % _short(handoff.get("profile_ref")))
    else:
        if str(handoff.get("profile_ref")) != str(pev.profile_id(profile)):
            probs.append("names profile %r, not the pinned %r"
                         % (_short(handoff.get("profile_ref")), pev.profile_id(profile)))
        if str(handoff.get("profile_version")) != str(profile.get("version")):
            probs.append("was made against profile version %r; the pinned profile is version %r, so its "
                         "expectations may differ" % (_short(handoff.get("profile_version")),
                                                      profile.get("version")))
    # The handoff's expectation must be ABOUT the finding it names.
    if isinstance(finding, dict):
        want_role = finding.get("expectation_ref")
        want_kind = finding.get("mismatch_kind")
        if want_role and str(handoff.get("expected_role_id") or "") != str(want_role):
            probs.append("expects role %r but the finding is about %r — an analyzer check bound to the "
                         "wrong role can pass while the reported defect stands"
                         % (_short(handoff.get("expected_role_id")), _short(want_role)))
        if want_kind and handoff.get("expected_mismatch_absent") and \
                str(handoff["expected_mismatch_absent"]) != str(want_kind):
            probs.append("requires %r to be absent, but the finding reports %r"
                         % (_short(handoff.get("expected_mismatch_absent")), _short(want_kind)))
    checks = handoff.get("required_checks") or []
    if not checks:
        probs.append("requires no trusted check")
    for c in checks:
        try:
            resolve_check_id(c)
        except ClosureError as e:
            probs.append(str(e))
    return probs


# ============================ trusted dispatch + receipts =======================================
def build_check_context(handoff, batch, artifact_root, live_target, profile=None,
                        profile_decisions=None, grounded_control_refs=None, owner_scope_ok=None,
                        sandbox_canonical_sha256=None, key_leaks=None):
    """Assemble the FROZEN context a trusted check may see.

    Everything here is derived by the dispatcher from verified inputs. The live bytes are read from the
    artifact root — never from the _state working copy — because a check that passes against a sandbox copy
    proves nothing about the course.
    """
    dc = (batch or {}).get("declarative_change") or {}
    la = (batch or {}).get("live_artifact") or {}
    full = os.path.join(artifact_root, *str(live_target).split("/"))
    exists = os.path.isfile(full)
    raw = pe.read_bytes(full) if exists else b""
    text = le.to_canonical_text(raw) if exists else ""
    return {
        "live_target": live_target,
        "live_abspath": os.path.realpath(full),
        "live_exists": exists,
        "live_bytes": raw,
        "live_text": text,
        "live_postimage_sha256": pe.sha256_bytes(raw) if exists else None,
        "expected_output_sha256": la.get("expected_output_bytes_sha256"),
        "declared_postimage_sha256": dc.get("declared_postimage_sha256"),
        "sandbox_canonical_sha256": sandbox_canonical_sha256,
        "anchors": [t.get("anchor") for t in (dc.get("transforms") or []) if isinstance(t, dict)],
        "owner_scope_ok": owner_scope_ok,
        "owner_lane": (batch or {}).get("owner_lane") or handoff.get("owner_lane"),
        "target_surface": (batch or {}).get("target_surface") or handoff.get("target_surface"),
        "key_leaks": key_leaks or [],
        "profile": profile,
        "profile_decisions": profile_decisions or (),
        "grounded_control_refs": grounded_control_refs or set(),
        "expected_role_id": handoff.get("expected_role_id"),
        "expected_outcome": handoff.get("expected_outcome"),
        "expected_mismatch_absent": handoff.get("expected_mismatch_absent"),
    }


def dispatch_required_checks(handoff, ctx, repair_operation_id, batch_ref, profile=None, date=None):
    """Execute EVERY required check through the trusted registry and return one receipt each.

    A check that raises is a FAILED receipt, not a missing one: the difference between "ran and failed" and
    "never ran" is exactly what closure needs to distinguish, so it is recorded rather than lost.
    """
    receipts = []
    for cid in (handoff.get("required_checks") or []):
        resolved, entry = resolve_check_id(cid)
        try:
            ok, detail = entry["impl"](ctx)
            if ok is None:
                result = RESULT_NOT_APPLICABLE
            else:
                result = RESULT_PASSED if ok else RESULT_FAILED
            executed = True
        except Exception as e:                                            # noqa: BLE001
            # A raising check is a FAILED receipt, never a missing one — including a ClosureError. Letting
            # it propagate here discarded every receipt accumulated so far, so a boundary violation on the
            # last check erased the evidence that the earlier ones ran. The caller still fails closed on
            # the FAILED result; what changes is that the evidence survives to say why.
            result, detail, executed = RESULT_FAILED, "the check raised %s: %s" % (type(e).__name__, e), True
        receipts.append(build_receipt(
            check_id=resolved, check_version=entry["version"], handoff=handoff,
            repair_operation_id=repair_operation_id, batch_ref=batch_ref, ctx=ctx,
            profile=profile, result=result, detail=detail, executed=executed, date=date))
    return receipts


def build_receipt(check_id, check_version, handoff, repair_operation_id, batch_ref, ctx,
                  profile=None, result=RESULT_FAILED, detail="", executed=False, date=None):
    if result not in CHECK_RESULTS:
        raise ClosureError("check result %r is not one of %s" % (_short(result), list(CHECK_RESULTS)))
    # A receipt asserts checked_live_artifact, which is only honest if the LIVE artifact under the artifact
    # root was read and hashed. A missing, unreadable, or non-SHA-256 live hash means there was no live
    # state for the check to have examined, so no valid receipt exists — fail closed at construction rather
    # than stamp checked_live_artifact: true beside a null hash.
    live_pv = ctx.get("live_postimage_sha256")
    if not _is_sha256(live_pv):
        raise ClosureError(
            "cannot build a live-artifact receipt for %s: live_postimage_sha256 is %s"
            % (check_id, "absent" if live_pv is None else "not a valid SHA-256"))
    body = {
        "schema_type": RECEIPT_SCHEMA,
        "protocol_version": PROTOCOL_VERSION,
        "check_id": check_id,
        "check_impl": (TRUSTED_CHECKS.get(check_id) or {}).get("impl").__name__
                      if TRUSTED_CHECKS.get(check_id) else None,
        "check_version": check_version,
        "source_finding_ref": handoff.get("source_finding_ref"),
        "source_operation_id": handoff.get("source_operation_id"),
        "handoff_digest": handoff.get("handoff_digest"),
        "repair_operation_id": repair_operation_id,
        "repair_batch_ref": batch_ref,
        "profile_ref": pev.profile_id(profile) if profile else handoff.get("profile_ref"),
        "profile_version": (profile or {}).get("version") or handoff.get("profile_version"),
        "artifact_root_id": handoff.get("artifact_root_id"),
        "live_target": ctx.get("live_target"),
        "live_postimage_sha256": ctx.get("live_postimage_sha256"),
        "expected_output_sha256": ctx.get("expected_output_sha256"),
        "checked_live_artifact": True,
        "executed": bool(executed),
        "result": result,
        "detail": detail,
        "date": date,
        "limitations": "Evidence that a named check ran and what it observed. It certifies nothing.",
    }
    body["receipt_digest"] = _digest({k: v for k, v in body.items() if k != "receipt_digest"})
    return body


def receipt_problems(receipt, handoff, batch=None, live_postimage_sha256=None, profile=None,
                     repair_operation_id=None):
    """Fail-closed re-verification of ONE receipt against current reality. [] means it still holds.

    The stored fields are treated as claims, not facts: every binding below is re-derived from the handoff,
    the applied batch, the pinned profile, and the live artifact as they are NOW.
    """
    probs = []
    if not isinstance(receipt, dict):
        return ["recheck receipt is not a record"]
    if receipt.get("schema_type") != RECEIPT_SCHEMA:
        probs.append("schema_type %r is not %r" % (_short(receipt.get("schema_type")), RECEIPT_SCHEMA))
    pp = protocol_problem(receipt.get("protocol_version"), "recheck receipt")
    if pp:
        probs.append(pp)
    if not _is_sha256(receipt.get("live_postimage_sha256")):
        probs.append("live_postimage_sha256 is missing or not a valid SHA-256 — a receipt cannot claim it "
                     "examined the live artifact without recording the exact bytes it saw")
    stored = receipt.get("receipt_digest")
    recomputed = _digest({k: v for k, v in receipt.items() if k != "receipt_digest"})
    if not stored:
        probs.append("carries no receipt_digest")
    elif stored != recomputed:
        probs.append("receipt_digest does not recompute — the receipt was edited after it was issued")
    cid = receipt.get("check_id")
    try:
        _cid, entry = resolve_check_id(cid)
        # The receipt must have been issued by the implementation the registry means TODAY. A version bump
        # is supposed to invalidate old receipts — that is the whole point of recording the version — and a
        # fabricated receipt naming a plausible check should not verify clean either.
        if str(receipt.get("check_version") or "") != str(entry.get("version") or ""):
            probs.append("was issued by check version %r; the registry now defines %r, so it did not "
                         "verify what this check currently means"
                         % (_short(receipt.get("check_version")), entry.get("version")))
        impl_name = getattr(entry.get("impl"), "__name__", None)
        if impl_name and str(receipt.get("check_impl") or "") != str(impl_name):
            probs.append("names implementation %r; the registry binds this check to %r"
                         % (_short(receipt.get("check_impl")), impl_name))
    except ClosureError as e:
        probs.append("names a check that cannot be dispatched: %s" % e)
    if not receipt.get("executed"):
        probs.append("records that the check did NOT execute")
    if receipt.get("result") not in CHECK_RESULTS:
        probs.append("result %r is not a governed check result" % _short(receipt.get("result")))
    if not receipt.get("checked_live_artifact"):
        probs.append("was not produced against the LIVE artifact (a check that passed against a sandbox "
                     "copy proves nothing about the course)")
    # --- bindings, all re-derived ---
    if str(receipt.get("source_finding_ref")) != str(handoff.get("source_finding_ref")):
        probs.append("names finding %r, not the handoff's %r"
                     % (_short(receipt.get("source_finding_ref")), _short(handoff.get("source_finding_ref"))))
    if str(receipt.get("handoff_digest")) != str(handoff.get("handoff_digest")):
        probs.append("was issued against a different handoff (digest mismatch)")
    if str(receipt.get("artifact_root_id")) != str(handoff.get("artifact_root_id")):
        probs.append("names a different artifact root than the handoff")
    if str(receipt.get("live_target")) != str(handoff.get("target")):
        probs.append("names target %r, not the handoff's %r — a check run against another path closes "
                     "nothing" % (_short(receipt.get("live_target")), _short(handoff.get("target"))))
    if repair_operation_id is not None and str(receipt.get("repair_operation_id")) != str(repair_operation_id):
        probs.append("was issued by a different repair operation")
    if batch is not None:
        bref = batch.get("batch_id")
        if str(receipt.get("repair_batch_ref")) != str(bref):
            probs.append("names batch %r, not the applied %r"
                         % (_short(receipt.get("repair_batch_ref")), _short(bref)))
        la = batch.get("live_artifact") or {}
        if la.get("expected_output_bytes_sha256") and \
                str(receipt.get("expected_output_sha256")) != str(la["expected_output_bytes_sha256"]):
            probs.append("was issued against a different approved output than the applied batch")
    if profile is not None:
        if str(receipt.get("profile_ref")) != str(pev.profile_id(profile)):
            probs.append("was issued under a different profile than the pinned one")
        if str(receipt.get("profile_version")) != str(profile.get("version")):
            probs.append("was issued under profile version %r; the pinned profile is version %r"
                         % (_short(receipt.get("profile_version")), profile.get("version")))
    if live_postimage_sha256 is not None and \
            str(receipt.get("live_postimage_sha256")) != str(live_postimage_sha256):
        probs.append("was issued against a different artifact state — the live file has changed since the "
                     "check ran, so its result no longer describes what is on disk")
    return probs


# ============================ the APPEND-ONLY recheck episode ledger ============================
# A recheck is REPEATABLE by design, so the durable evidence must be a LEDGER, not a slot. Overwriting
# `recheck_receipts.yml` on every recheck destroyed the very thing closure needs to reason about: whether
# a repair failed once and then held, or held once and then broke. Both histories collapsed to "the last
# thing that happened", and neither could be told from the other afterwards.
#
# An EPISODE is one dispatch of the required checks at one point in time, against one stated BASIS. The
# basis is what makes an episode answerable: it records the handoff, the batch, the pinned profile and
# version, the live target, and the live postimage the checks actually ran against. An episode whose basis
# no longer matches current reality is STALE — it is retained as history and refused as current evidence,
# because a check that passed against bytes that are no longer on disk proves nothing about what is.
#
# Two ordering rules, and they govern different things on purpose:
#   * WITHIN one episode, the WORST receipt for a check governs — a passing duplicate may not mask a
#     failing run of the same check in the same dispatch.
#   * ACROSS episodes, the LATEST APPLICABLE TRUSTWORTHY episode governs — a stale pass may not mask a
#     current failure, and a stale failure may not veto a current pass.
# Neither rule ever deletes an episode. History is append-only; only the CURRENT reading moves.

def episode_basis(handoff, batch, profile, live_target, live_postimage_sha256):
    """The facts an episode's checks were run against. Closure compares this with reality, field by field."""
    return {
        "handoff_digest": (handoff or {}).get("handoff_digest"),
        "repair_batch_ref": (batch or {}).get("batch_id"),
        "profile_ref": pev.profile_id(profile) if profile else (handoff or {}).get("profile_ref"),
        "profile_version": (profile or {}).get("version") or (handoff or {}).get("profile_version"),
        "live_target": live_target,
        "live_postimage_sha256": live_postimage_sha256,
    }


def build_episode(receipts, handoff, batch, profile, ctx, episode_seq, prev_episode_digest=None,
                  repair_operation_id=None, date=None):
    """Create one append-only recheck EPISODE wrapping the receipts of a single dispatch.

    `prev_episode_digest` chains this episode to the one before it, so a ledger cannot be silently
    re-written in the middle: dropping or editing an earlier episode breaks every later link.
    """
    if not isinstance(episode_seq, int) or episode_seq < 0:
        raise ClosureError("an episode sequence must be a non-negative integer (got %r)" % _short(episode_seq))
    receipts = list(receipts or [])
    if not receipts:
        raise ClosureError("a recheck episode must carry at least one receipt — an episode that dispatched "
                           "nothing records nothing")
    body = {
        "schema_type": EPISODE_SCHEMA,
        "protocol_version": PROTOCOL_VERSION,
        "episode_seq": episode_seq,
        "prev_episode_digest": prev_episode_digest,
        "source_finding_ref": (handoff or {}).get("source_finding_ref"),
        "artifact_root_id": (handoff or {}).get("artifact_root_id"),
        "repair_operation_id": repair_operation_id,
        "required_checks": list((handoff or {}).get("required_checks") or []),
        "basis": episode_basis(handoff, batch, profile, (ctx or {}).get("live_target"),
                               (ctx or {}).get("live_postimage_sha256")),
        "receipts": receipts,
        "date": date,
        "limitations": ("Evidence of ONE recheck dispatch against ONE stated basis. It certifies nothing, "
                        "and it is superseded — never deleted — by a later applicable episode."),
    }
    body["episode_digest"] = _digest({k: v for k, v in body.items() if k != "episode_digest"})
    return body


def episode_problems(episode, handoff=None, batch=None, profile=None, live_postimage_sha256=None):
    """Fail-closed re-verification of ONE episode. [] means it is trustworthy AND applicable right now.

    `stale` is reported through the same channel as a forgery on purpose: neither may support a closure,
    and the reasons say which it was.
    """
    probs = []
    if not isinstance(episode, dict):
        return ["recheck episode is not a record"]
    if episode.get("schema_type") != EPISODE_SCHEMA:
        probs.append("schema_type %r is not %r" % (_short(episode.get("schema_type")), EPISODE_SCHEMA))
    pp = protocol_problem(episode.get("protocol_version"), "recheck episode")
    if pp:
        probs.append(pp)
    if not isinstance(episode.get("episode_seq"), int):
        probs.append("carries no integer episode_seq — an unordered episode cannot be the latest one")
    stored = episode.get("episode_digest")
    recomputed = _digest({k: v for k, v in episode.items() if k != "episode_digest"})
    if not stored:
        probs.append("carries no episode_digest")
    elif stored != recomputed:
        probs.append("episode_digest does not recompute — the episode was edited after it was recorded")
    receipts = episode.get("receipts") or []
    if not receipts:
        probs.append("carries no receipts")
    # --- the basis, compared field by field against reality as it is NOW ---
    basis = episode.get("basis") or {}
    if not _is_sha256(basis.get("live_postimage_sha256")):
        probs.append("basis live_postimage_sha256 is missing or not a valid SHA-256 — the basis cannot "
                     "name a live artifact state it does not record")
    if handoff is not None:
        if str(basis.get("handoff_digest")) != str(handoff.get("handoff_digest")):
            probs.append("was run against a different handoff (basis digest mismatch)")
        if str(basis.get("live_target")) != str(handoff.get("target")):
            probs.append("was run against target %r, not the handoff's %r"
                         % (_short(basis.get("live_target")), _short(handoff.get("target"))))
    if batch is not None and str(basis.get("repair_batch_ref")) != str(batch.get("batch_id")):
        probs.append("was run against batch %r, not the applied %r"
                     % (_short(basis.get("repair_batch_ref")), _short(batch.get("batch_id"))))
    if profile is not None:
        if str(basis.get("profile_ref")) != str(pev.profile_id(profile)):
            probs.append("was run under a different profile than the pinned one")
        if str(basis.get("profile_version")) != str(profile.get("version")):
            probs.append("was run under profile version %r; the pinned profile is version %r"
                         % (_short(basis.get("profile_version")), profile.get("version")))
    if live_postimage_sha256 is not None and \
            str(basis.get("live_postimage_sha256")) != str(live_postimage_sha256):
        probs.append("is STALE: it was run against artifact state %s.., and the live artifact is now %s.. — "
                     "a check that passed against bytes that are no longer on disk proves nothing about "
                     "what is" % (str(basis.get("live_postimage_sha256"))[:12],
                                  str(live_postimage_sha256)[:12]))
    return probs


def append_episode(existing, episode):
    """Append ONE episode to a ledger, or fail closed. Never edits, reorders, or drops an existing entry.

    Append-only is enforced here rather than trusted to the caller, because "the file was rewritten" and
    "a new episode was recorded" are indistinguishable on disk after the fact. Every prior episode must
    still verify structurally, the chain link must match, and the sequence must strictly increase.
    """
    existing = list(existing or [])
    for i, e in enumerate(existing):
        # Structural verification only: prior episodes are HISTORY and are expected to be stale, so they
        # are not re-bound to current reality here. A history that no longer verifies STRUCTURALLY, though,
        # means the ledger was edited, and appending to it would launder that edit.
        sp = episode_problems(e)
        if sp:
            raise ClosureError("the recheck ledger cannot be appended to: episode %d does not verify (%s) — "
                               "an append-only ledger that was edited is no longer evidence" % (i, sp[:2]))
    if not isinstance(episode, dict) or episode.get("schema_type") != EPISODE_SCHEMA:
        raise ClosureError("only a %s record may be appended to the recheck ledger" % EPISODE_SCHEMA)
    if existing:
        # The HEAD of the ledger must be a genuine first episode. Without this, appending to a ledger that
        # had been truncated to its tail would launder the truncation forward: the new episode chains
        # cleanly to the tail, the ledger reaches length two, the chain walk then passes from the tail
        # onward, and the deleted history becomes permanently undetectable.
        if existing[0].get("prev_episode_digest") is not None:
            raise ClosureError("the recheck ledger's first episode claims a predecessor, so earlier "
                               "episodes were removed — appending to a truncated history would make the "
                               "removal permanent and undetectable")
        last = existing[-1]
        if int(episode.get("episode_seq", -1)) <= int(last.get("episode_seq", -1)):
            raise ClosureError("episode_seq %r does not advance past the ledger's last episode %r — an "
                               "append-only ledger may not rewind"
                               % (_short(episode.get("episode_seq")), _short(last.get("episode_seq"))))
        if str(episode.get("prev_episode_digest")) != str(last.get("episode_digest")):
            raise ClosureError("the appended episode does not chain to the ledger's last episode — either "
                               "an earlier episode was rewritten or this one was recorded against a "
                               "different history")
    elif episode.get("prev_episode_digest") is not None:
        raise ClosureError("the first episode in a ledger may not claim a predecessor")
    return existing + [episode]


def verify_ledger_chain(episodes):
    """Re-walk an episode ledger end to end. [] means the recorded history is internally intact."""
    probs = []
    prev = None
    for i, e in enumerate(episodes or []):
        sp = episode_problems(e)
        if sp:
            probs.append("episode %d: %s" % (i, sp[0]))
            prev = e
            continue
        if prev is None:
            if e.get("prev_episode_digest") is not None:
                probs.append("episode 0 claims a predecessor it cannot have")
        else:
            if int(e.get("episode_seq", -1)) <= int(prev.get("episode_seq", -1)):
                probs.append("episode %d does not advance the sequence" % i)
            if str(e.get("prev_episode_digest")) != str(prev.get("episode_digest")):
                probs.append("episode %d does not chain to episode %d — the ledger was rewritten"
                             % (i, i - 1))
        prev = e
    return probs


def latest_applicable_episode(episodes, handoff, batch, profile, live_postimage_sha256):
    """Select the ONE episode that may speak for the present, and say why each other one may not.

    Returns (episode_or_None, rejections) where rejections is an ordered list of (seq, reasons) for every
    episode that was set aside. Nothing is discarded: an episode that cannot be current is still history.
    """
    rejections = []
    applicable = []
    for e in (episodes or []):
        probs = episode_problems(e, handoff=handoff, batch=batch, profile=profile,
                                 live_postimage_sha256=live_postimage_sha256)
        if probs:
            rejections.append((e.get("episode_seq") if isinstance(e, dict) else None, probs))
        else:
            applicable.append(e)
    if not applicable:
        return None, rejections
    latest = max(applicable, key=lambda e: int(e.get("episode_seq", -1)))
    return latest, rejections


def episode_check_results(episode):
    """Collapse ONE episode's receipts to at most one governing receipt per check id.

    Within a single dispatch the WORST result governs: a passing duplicate may not mask a failing run of
    the same check. (Across episodes the rule is different and lives in `latest_applicable_episode`.)
    """
    by_id = {}
    for r in (episode or {}).get("receipts") or []:
        if not isinstance(r, dict) or not r.get("check_id"):
            continue
        prev = by_id.get(r["check_id"])
        if prev is None or r.get("result") == RESULT_FAILED or (
                prev.get("result") == RESULT_PASSED and r.get("result") == RESULT_NOT_APPLICABLE):
            by_id[r["check_id"]] = r
    return by_id


def _synthetic_episode(receipts, handoff, batch, profile, live_target, live_postimage_sha256,
                       repair_operation_id=None, date=None):
    """Wrap a bare receipt list as episode 0 so a pre-ledger caller still reconciles.

    Durable state written before the ledger existed carries receipts and no episode. Refusing it outright
    would strand real completed evidence, so it is admitted as a single episode.

    ITS BASIS IS DERIVED, NOT RECORDED, and that distinction matters. Because the caller derives the basis
    from current facts, a synthetic episode cannot be caught by the episode-level STALENESS check — that
    check compares a RECORDED basis against reality, and there is no recorded basis here to disagree.
    Staleness is therefore caught one layer down instead, and is not lost: every receipt inside is
    re-verified by `receipt_problems` against the live postimage, the handoff, the batch, and the pinned
    profile, and a receipt issued against a different artifact state is refused there. The guarantee is
    the same; only the layer that enforces it moves. A genuine episode records its own basis and is
    checked at both layers.
    """
    receipts = [r for r in (receipts or []) if isinstance(r, dict)]
    if not receipts:
        return None
    body = {
        "schema_type": EPISODE_SCHEMA,
        "protocol_version": PROTOCOL_VERSION,
        "episode_seq": 0,
        "prev_episode_digest": None,
        "source_finding_ref": (handoff or {}).get("source_finding_ref"),
        "artifact_root_id": (handoff or {}).get("artifact_root_id"),
        "repair_operation_id": repair_operation_id or receipts[0].get("repair_operation_id"),
        "required_checks": list((handoff or {}).get("required_checks") or []),
        "basis": episode_basis(handoff, batch, profile, live_target, live_postimage_sha256),
        "receipts": receipts,
        "date": date,
        "limitations": ("Reconstructed from a pre-ledger receipt list. Its basis is derived, so every "
                        "receipt in it is re-verified against reality before it supports anything."),
    }
    body["episode_digest"] = _digest({k: v for k, v in body.items() if k != "episode_digest"})
    return body


# ============================ closure reconciliation ============================================
def reconcile_closure(finding, handoff=None, batch=None, receipts=None, episodes=None, artifact_root=None,
                      profile=None, current_observation=None, previous_closure=None, date=None):
    """Reconcile ONE finding into ONE typed CURRENT disposition from the append-only recheck ledger.

    This is THE canonical derivation. There is exactly one of it, every report level reads its output, and
    no caller may compute a disposition another way — two code paths that both decide "is this closed?"
    is the two-ledgers problem this protocol exists to end, wearing a different hat.

    Two things are preserved no matter what the current reading is:
      * the ORIGINAL inspection observation — history, so "was this ever really broken?" stays answerable;
      * every prior CLOSURE READING, and the fact of any historical `verified_closed` — so a repair that
        was genuinely verified and later broke reports `closure_invalidated` WITHOUT erasing that it once
        held. Losing that would make a regression indistinguishable from a repair that never worked.

    `receipts=` (a bare list) is still accepted and is wrapped as episode 0; `episodes=` is the ledger.
    """
    reasons = []
    receipts = list(receipts or [])
    fid = (finding or {}).get("finding_id")
    if not fid:
        raise ClosureError("closure reconciliation requires a finding")

    # A previous closure is durable STATE, so its history is adopted only if that record still verifies
    # and is about this same finding. Otherwise an attacker-chosen `original_observation` would be
    # inherited forever, rewriting what the finding is recorded as having been.
    prev_ok = bool(previous_closure) and not closure_problems(previous_closure) \
        and str((previous_closure or {}).get("finding_ref")) == str(fid)
    if previous_closure and not prev_ok:
        reasons.append("the previous closure record for this finding did not verify and its history was "
                       "not carried forward")
    hist = [h for h in (finding.get("observation_history") or []) if isinstance(h, dict) and h.get("evidence")]
    original = ((previous_closure or {}).get("original_observation") if prev_ok else None) \
        or (hist[0] if hist else None) \
        or {"evidence": finding.get("evidence"), "baseline_ref": finding.get("baseline_ref")}

    # --- preserved closure history (append-only, and never rewritten by a later reading) ---
    prior_history = list(((previous_closure or {}).get("closure_history") or [])) if prev_ok else []
    if prev_ok:
        prior_history = prior_history + [{
            "date": previous_closure.get("date"),
            "disposition": previous_closure.get("current_disposition"),
            "governing_episode_seq": previous_closure.get("governing_episode_seq"),
            "closure_digest": previous_closure.get("closure_digest"),
        }]
    # A historical verified closure is a FACT about the past and survives every later reading. It is
    # inherited from the prior record's own inherited value first, so it cannot be lost by a single
    # intervening non-closed reading.
    historical_verified = ((previous_closure or {}).get("historical_verified_closure") if prev_ok else None)
    if historical_verified is None and prev_ok and \
            previous_closure.get("current_disposition") == VERIFIED_CLOSED:
        historical_verified = {"date": previous_closure.get("date"),
                               "governing_episode_seq": previous_closure.get("governing_episode_seq"),
                               "closure_digest": previous_closure.get("closure_digest")}

    state = {"governing_episode_seq": None, "episode_count": 0, "receipt_rows": [], "required": [],
             "superseded": []}

    def _result(disposition):
        if historical_verified and disposition != VERIFIED_CLOSED:
            reasons.append("this finding was verified closed on %s (episode %s); that history is preserved "
                           "and is NOT what is being reported now"
                           % (historical_verified.get("date"),
                              historical_verified.get("governing_episode_seq")))
        body = {
            "schema_type": CLOSURE_SCHEMA,
            "protocol_version": PROTOCOL_VERSION,
            "finding_ref": fid,
            "current_disposition": disposition,
            "reasons": reasons,
            "original_observation": original,
            "current_observation": current_observation,
            "closure_history": prior_history,
            "historical_verified_closure": historical_verified,
            "governing_episode_seq": state["governing_episode_seq"],
            "recheck_episode_count": state["episode_count"],
            "superseded_episodes": state["superseded"],
            "handoff_digest": (handoff or {}).get("handoff_digest"),
            "repair_operation_id": (handoff or {}).get("repair_operation_id")
                                   or ((receipts[0] or {}).get("repair_operation_id") if receipts else None),
            "repair_batch_ref": (batch or {}).get("batch_id"),
            "required_checks": state["required"] or list((handoff or {}).get("required_checks") or []),
            "receipts": state["receipt_rows"],
            "date": date,
            "limitations": ("Evidence that a repair was applied and the required trusted checks ran and "
                            "passed. It certifies no correctness, accessibility, source legality, or "
                            "release readiness, and it is not a release or publication decision."),
        }
        body["closure_digest"] = _digest({k: v for k, v in body.items() if k != "closure_digest"})
        return body

    # --- no repair evidence at all ---
    if handoff is None or batch is None:
        reasons.append("no repair handoff and/or applied change batch is linked to this finding")
        return _result(NOT_CLOSED)

    # Derive the expected root identity from the ARTIFACT ROOT this reconciliation is running against.
    # Passing the handoff's own value here would compare the record with itself and verify nothing.
    expected_root_id = os.path.basename(os.path.realpath(artifact_root).rstrip("/\\")) if artifact_root else None
    hp = handoff_problems(handoff, profile=profile, artifact_root_id=expected_root_id, finding_id=fid,
                          finding=finding)
    if hp:
        reasons.extend(["handoff: " + p for p in hp])
        return _result(CLOSURE_INVALIDATED)

    if str(batch.get("lifecycle")) not in ("applied", "rechecked"):
        reasons.append("the linked change batch is %r, not applied" % _short(batch.get("lifecycle")))
        return _result(NOT_CLOSED)

    # --- the live artifact as it is NOW ---
    target = handoff.get("target")
    full = os.path.join(artifact_root or "", *str(target).split("/"))
    if not os.path.isfile(full):
        reasons.append("the repaired artifact no longer exists at %s" % _short(target))
        return _result(CLOSURE_INVALIDATED)
    live_raw = pe.read_bytes(full)
    live_sha = pe.sha256_bytes(live_raw)
    # The inspection observes the CANONICAL text, so its stamp is the canonical hash; the batch records the
    # raw output bytes. Both forms are accepted when matching an observation to what is on disk.
    live_canonical_sha = le.sha256_bytes(le.to_canonical_text(live_raw).encode("utf-8"))
    la = batch.get("live_artifact") or {}
    if la.get("expected_output_bytes_sha256") and live_sha != la["expected_output_bytes_sha256"]:
        reasons.append("the live artifact no longer holds the approved output bytes — it changed after "
                       "the repair was applied, so any earlier closure no longer describes it")
        return _result(CLOSURE_INVALIDATED)

    required = list(handoff.get("required_checks") or [])
    state["required"] = required

    # --- resolve the append-only ledger, then pick the ONE episode that may speak for the present ---
    ledger = list(episodes or [])
    if not ledger and receipts:
        synth = _synthetic_episode(receipts, handoff, batch, profile, target, live_sha,
                                   repair_operation_id=None, date=date)
        if synth:
            ledger = [synth]
    state["episode_count"] = len(ledger)
    # UNCONDITIONAL. Gating this on `len(ledger) > 1` left the exact hole the chain exists to close: a
    # ledger TRUNCATED to its final episode has nothing to compare against, so it was never checked — and
    # a tail episode still carries `prev_episode_digest`, pointing at history that is no longer there. A
    # rewriter who deleted a failing episode 0 and 1 got `verified_closed` with no disclosure. A lone
    # legitimate episode says `prev_episode_digest: null` and walks clean, so nothing legitimate is lost.
    chain = verify_ledger_chain(ledger)
    if chain:
        # A ledger whose recorded history does not hold together is not evidence of anything, and reading
        # "the latest episode" out of a rewritten history would be reading whatever the rewriter chose.
        reasons.extend(["recheck ledger: " + c for c in chain])
        return _result(CLOSURE_INVALIDATED)

    if not ledger:
        reasons.append("the repair was applied and NO recheck episode was ever recorded for it — the "
                       "write happened and the verification was never attempted")
        return _result(REPAIR_APPLIED_UNVERIFIED)

    governing, rejected = latest_applicable_episode(ledger, handoff, batch, profile, live_sha)
    state["superseded"] = [{"episode_seq": seq, "reasons": rs} for seq, rs in rejected]
    for seq, rs in rejected:
        reasons.append("recheck episode %s cannot speak for the present: %s" % (seq, rs[0]))
    if governing is None:
        reasons.append("every recorded recheck episode is stale or does not verify against current "
                       "reality, so nothing currently verifies this repair; re-run the recheck")
        return _result(VERIFICATION_INCOMPLETE)

    state["governing_episode_seq"] = governing.get("episode_seq")

    # --- every REQUIRED check must have an executed, passing, still-valid receipt IN THAT EPISODE ---
    # The repair operation identity comes from the BATCH, not from the receipt being checked — passing the
    # receipt's own value would compare it with itself and verify nothing. When the batch does not declare
    # one, fall back to MUTUAL AGREEMENT: every receipt must name the same repair operation as the first.
    # Without that fallback a receipt smuggled in from a different operation is simply not compared.
    ep_receipts = list(governing.get("receipts") or [])
    batch_op_id = batch.get("workspace_ref") or batch.get("operation_id")
    if not batch_op_id:
        declared = [r.get("repair_operation_id") for r in ep_receipts if r.get("repair_operation_id")]
        batch_op_id = declared[0] if declared else None
    valid = []
    for r in ep_receipts:
        rp = receipt_problems(r, handoff, batch=batch, live_postimage_sha256=live_sha, profile=profile,
                              repair_operation_id=batch_op_id)
        if rp:
            reasons.extend(["receipt %s: %s" % (_short(r.get("check_id"), 40), p) for p in rp])
            continue
        valid.append(r)
    by_id = episode_check_results({"receipts": valid})
    state["receipt_rows"] = [{"check_id": r.get("check_id"), "result": r.get("result"),
                              "executed": r.get("executed"), "check_version": r.get("check_version"),
                              "receipt_digest": r.get("receipt_digest"), "detail": r.get("detail")}
                             for r in valid]

    missing = [c for c in required if c not in by_id]
    failed = [c for c in required if c in by_id and by_id[c].get("result") == RESULT_FAILED]
    # A REQUIRED check that reports `not_applicable` has not verified anything. Counting it as satisfied
    # would let a repair require the very check that proves its point and then pass because that check
    # could not run — which is the failure this protocol exists to prevent, wearing a different hat.
    inapplicable = [c for c in required if c in by_id
                    and by_id[c].get("result") == RESULT_NOT_APPLICABLE]

    # A FAILURE is a resolved negative answer and outranks any incompleteness beside it: if the originating
    # analyzer still reports the defect, the honest headline is that it reproduced, not that some other
    # check has not run yet.
    if failed:
        reasons.append("required check(s) failed in the governing recheck episode: %s" % failed)
        if ANALYZER_CHECK_ID in failed:
            reasons.append("the originating analyzer still reports the issue on the repaired artifact")
            return _result(REPRODUCED_AFTER_REPAIR)
        return _result(REPAIR_APPLIED_UNVERIFIED)

    # Nothing FAILED, and the requirement is still not satisfied: the answer is UNKNOWN rather than no.
    if missing:
        reasons.append("required check(s) produced no valid receipt in the governing recheck episode: %s"
                       % missing)
    if inapplicable:
        reasons.append("required check(s) could not be applied to this repair, so they verified nothing: %s"
                       % inapplicable)
    if missing or inapplicable:
        return _result(VERIFICATION_INCOMPLETE)

    # ---- an anchor the audited record cannot choose ------------------------------------------------
    # Everything above compares a live fact against an expectation carried by the same `_state` records
    # under audit: a fabricated batch whose "approved output" equals the CURRENT (unrepaired) bytes would
    # satisfy all of it with no repair having happened. So closure additionally requires the ANALYZER's
    # own account, taken from the inspection that observed the artifact under a TRACKED canonical profile,
    # to agree that the problem is gone. That is the one input a forged batch cannot author.
    if current_observation is None:
        reasons.append("no current analyzer observation is available for this finding, so the repair is "
                       "unconfirmed by anything other than the records under audit")
        return _result(VERIFICATION_INCOMPLETE)
    if current_observation.get("currently_reproduced") is True:
        reasons.append("the originating analyzer still reproduces this finding on the current artifact")
        return _result(REPRODUCED_AFTER_REPAIR)
    if current_observation.get("currently_reproduced") is None:
        reasons.append("the current analyzer observation does not say whether the finding still "
                       "reproduces; an unknown is not a pass")
        return _result(VERIFICATION_INCOMPLETE)
    obs_sha = current_observation.get("observed_artifact_sha256")
    if obs_sha and str(obs_sha) not in (str(live_sha), str(live_canonical_sha)):
        reasons.append("the current analyzer observation describes a different artifact state than the "
                       "one on disk, so it cannot speak for what is there now")
        return _result(VERIFICATION_INCOMPLETE)

    reasons.append("handoff bound, repair applied, %d required trusted check(s) executed and passed "
                   "against the live artifact in recheck episode %s, and the originating analyzer no "
                   "longer reproduces the finding" % (len(required), state["governing_episode_seq"]))
    return _result(VERIFIED_CLOSED)


def closure_problems(closure):
    """Re-verify a stored closure record. A closure that does not recompute is not evidence."""
    probs = []
    if not isinstance(closure, dict):
        return ["closure record is not a record"]
    if closure.get("schema_type") != CLOSURE_SCHEMA:
        probs.append("schema_type %r is not %r" % (_short(closure.get("schema_type")), CLOSURE_SCHEMA))
    pp = protocol_problem(closure.get("protocol_version"), "finding closure")
    if pp:
        probs.append(pp)
    if closure.get("current_disposition") not in CLOSURE_DISPOSITIONS:
        probs.append("current_disposition %r is not governed" % _short(closure.get("current_disposition")))
    stored = closure.get("closure_digest")
    recomputed = _digest({k: v for k, v in closure.items() if k != "closure_digest"})
    if not stored:
        probs.append("carries no closure_digest")
    elif stored != recomputed:
        probs.append("closure_digest does not recompute — the closure record was edited")
    return probs


def reconcile_many(findings, closures_by_finding, date=None, **kw):
    """Reconcile a whole ledger, keeping ONE closure per finding identity.

    Repeated inspection must refine rather than duplicate: a finding that reconciles again keeps its
    identity and its original observation, and only its current disposition and evidence move.
    """
    out = {}
    for f in findings or []:
        fid = f.get("finding_id")
        if not fid or fid in out:
            continue
        prev = (closures_by_finding or {}).get(fid)
        out[fid] = reconcile_closure(f, previous_closure=prev, date=date, **kw)
    return out


def family_specific_tokens(path=None):
    """Executable evidence that the closure protocol is course-agnostic."""
    return pa.family_specific_tokens(path or os.path.abspath(__file__))
