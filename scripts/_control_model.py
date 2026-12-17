#!/usr/bin/env python3
"""curriculum-agent-v3 — the SHARED, canonical control-model constants + record validator. ONE source of
truth so check:control_model (static conformance) and the bounded resolver (runtime fail-closed) cannot drift.
Not a check itself (no record); imported by scripts/check_control_model.py and scripts/polish_resolver.py.

It encodes the retained v2 control model in v3 terms (docs/control-model.md): the retained control TYPES,
the control-LEVEL ladder, the decision-AUTHORITY ladder, the lifecycle values, and the rule that automation
PREPARES evidence but never FINALIZES a human-reserved decision. It introduces NO new authority and NO new
status/readiness ladder — the level and authority ladders are exactly the v2 ones (docs/vocabulary.md).
"""

# --- retained control TYPES (the `kind` of a canonical control record) ---
CONTROL_TYPES = (
    "policy_control",          # a governance/process rule (Polish envelope, route/disposition, narrative-charter)
    "boundary_control",        # the public/private/LMS boundary
    "release_control",         # the human-reserved release bar
    "source_authority",        # per-source role/license/allowed-operations
    "accessibility_control",   # rendered-accessibility review (human-reserved verdict)
    "correctness_control",     # verification-record -> key-audit-trail; the math/stat sign-off (human-reserved).
                               #   DISTINCT from assessment_control — correctness EVIDENCE is never collapsed into
                               #   assessment-production policy. The first instance is
                               #   control:verification_record_key_audit_trail (Tranche 5C1).
    "course_profile",          # course-family layout/house-style consistency (advisory)
    "assessment_control",      # assessment-structure-before-lessons sequencing (NOT correctness)
    "pedagogy_pattern",        # advisory pedagogy patterns (worked examples, multiple representations, stats visual)
)

# --- control-LEVEL ladder (ordinal; reused from v2 unchanged — NO new ladder) ---
CONTROL_LEVELS = ("reference", "advisory", "required_trace", "strict_completeness", "blocking_gate")
LEVEL_RANK = {name: i for i, name in enumerate(CONTROL_LEVELS)}

# --- decision-AUTHORITY ladder (ordinal; reused from v2 unchanged) ---
DECISION_AUTHORITIES = ("automated", "reviewer", "human_reserved")
AUTHORITY_RANK = {name: i for i, name in enumerate(DECISION_AUTHORITIES)}

# --- run-AUTHORIZATION ladder (ordinal; docs/vocabulary.md run attribute — a DISTINCT concept from the
# control decision-authority ladder above). Hoisted here as the single source so the bounded resolver and the
# shared boundary core (surface_decision) cannot drift into divergent copies. ---
RUN_AUTHORIZATIONS = ("diagnose", "draft", "produce_private", "promote_public", "release")
AUTH_RANK = {name: i for i, name in enumerate(RUN_AUTHORIZATIONS)}

# --- lifecycle values (a retired/deprecated control may not govern a run — enforced in the resolver _pin) ---
LIFECYCLES = ("active", "deferred", "retired", "deprecated")

# --- automation PREPARES evidence, never FINALIZES a human-reserved decision (record-level guard) ---
# A control record may not assert that automation certifies/finalizes a human-reserved matter. These truthy
# fields (or an authority of `automated` on a control whose type is human-reserved by nature) are refused.
FINALIZE_FORBIDDEN_FIELDS = ("certifies", "finalizes_human_reserved", "auto_finalize", "auto_certify",
                             "automated_signoff", "automated_finalization")
# control types whose decision is human-reserved by nature — an `automated` authority on one is a lowering.
# correctness_control is included: the mathematical/statistical correctness sign-off is human-reserved (render/
# lint is never correctness), so a correctness control may never be automated.
HUMAN_RESERVED_BY_NATURE = ("release_control", "accessibility_control", "correctness_control")


def _truthy(v):
    return v is True or str(v).strip().lower() in ("true", "yes", "on", "1")


def validate_control_record(d):
    """Return a list of control-model conformance errors for one control record (a dict). Empty = conformant.
    Static structural checks only — it certifies no correctness, quality, or release."""
    errs = []
    if not isinstance(d, dict):
        return ["control record is not a mapping"]
    cid = d.get("id") or "<no id>"
    kind = d.get("kind")
    if kind not in CONTROL_TYPES:
        errs.append("control %s has an unknown control type (kind=%r); retained types are %s"
                    % (cid, kind, list(CONTROL_TYPES)))
    if not d.get("version"):
        errs.append("control %s has no version (a control must be version-pinned)" % cid)
    for f in ("title", "owner"):
        if not str(d.get(f) or "").strip():
            errs.append("control %s has no %s (every control record carries id/kind/version/title/owner)" % (cid, f))
    lvl = d.get("default_control_level")
    if lvl not in CONTROL_LEVELS:
        errs.append("control %s has an invalid default_control_level %r (ladder: %s)"
                    % (cid, lvl, list(CONTROL_LEVELS)))
    auth = d.get("decision_authority")
    if auth not in DECISION_AUTHORITIES:
        errs.append("control %s has an invalid decision_authority %r (ladder: %s)"
                    % (cid, auth, list(DECISION_AUTHORITIES)))
    lifecycle = d.get("lifecycle", "active")
    if lifecycle not in LIFECYCLES:
        errs.append("control %s has an invalid lifecycle %r (%s)" % (cid, lifecycle, list(LIFECYCLES)))
    pv = d.get("provenance")
    if not (isinstance(pv, dict) and (pv.get("v3_native") or pv.get("v2_source"))):
        errs.append("control %s has no provenance (v2_source or v3_native)" % cid)
    # automation never finalizes a human-reserved decision
    for f in FINALIZE_FORBIDDEN_FIELDS:
        if _truthy(d.get(f)):
            errs.append("control %s asserts %s (automation PREPARES evidence but never FINALIZES a "
                        "human-reserved decision)" % (cid, f))
    if kind in HUMAN_RESERVED_BY_NATURE and auth == "automated":
        errs.append("control %s is a %s but declares decision_authority: automated — a human-reserved-by-nature "
                    "control may never be automated" % (cid, kind))
    return errs
