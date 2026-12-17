#!/usr/bin/env python3
"""curriculum-agent-v3 — the GENERIC course-family PROFILE EVALUATOR (layer 3 of the Format and Course
Consistency Polish tool family).

    artifact extraction -> structural observation -> PROFILE EVALUATION -> Polish findings + questions
                                                     ^^^^^^^^^^^^^^^^^^

Given a structural observation (`polish_page_anatomy.observe`) and a declarative course-family profile
(`template_kind: course_family_page_anatomy`), this module resolves the page's VARIANT, binds observed
headings to declared SEMANTIC ROLES, and emits TYPED EVALUATION OUTCOMES. It creates no findings, writes no
state, and knows no course.

Load-bearing separations this module enforces:

* **Semantic role != exact label.** A role is present when an accepted label or an accepted anchor matched.
  A difference between the matched alias and the family's preferred label is a *separate*, low-severity
  style outcome — never a "missing role".
* **The engine owns the outcome type; the profile owns the expectation.** A profile declares WHAT is
  expected and how it applies; it may not choose the outcome class, may not set a finding class, and may
  not raise a severity above the engine's ceiling for that mismatch kind. A profile cannot become an
  authority layer (`profile_authority_escalations`).
* **A `required` expectation is only blocking when it is GROUNDED.** Unless the requirement is grounded in
  an inherited control that is actually in the run's selected control set, or in an INDEPENDENT human
  profile decision recorded outside the profile, the engine DOWNGRADES it to advisory and records why.
* **A profile defines expectations; it never confers authority over its own expectations.** Profile data
  — including any field the profile author writes in the profile's own file — cannot ground a `required`
  expectation. Grounding for a profile-only expectation comes from a separate human decision record that
  names the course, the profile, the profile VERSION, and a scope the profile itself declares. Neither
  operation specs, reports, durable state, fixtures, observations, nor analyzer output may supply it.
* **An unresolved human decision suppresses blocking, never evidence.** Roles affected by an open decision
  are evaluated at the decision's conservative posture and reported as `human_decision_needed`.
* **A page may not talk its way into an easier variant.** A variant that relaxes any expectation may only
  be selected by durable profile-declared rules, never by page metadata.
"""
import fnmatch
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_page_anatomy as pa  # noqa: E402
from polish_engine import sha256_bytes  # noqa: E402
import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)


class ProfileEvalError(Exception):
    """Fail-closed evaluation violation (malformed/unusable profile, ungoverned selector, ambiguity the
    engine may not resolve on its own)."""


# ============================ the governed vocabularies (engine-owned) =========================
# Typed evaluation outcomes. NOT a readiness ladder and NOT a gate_status — these describe how one
# expectation compared with one observation.
OUTCOMES = (
    "conforms",
    "advisory_difference",
    "probable_inconsistency",
    "intentional_exception",
    "not_applicable",
    "human_decision_needed",
    "insufficient_evidence",
)

# How an expectation APPLIES. Also not a ladder: these are applicability modes, not readiness rungs.
APPLICABILITY = ("required", "advisory", "optional", "topic_dependent", "not_applicable", "human_decision_pending")

# How STRONGLY each mode applies. Used only to CLAMP a human posture decision to what the profile already
# declared for a variant — a decision grounds an expectation, it never extends one to a variant the
# profile excluded. This is not a readiness ladder and is never compared with gate_status.
APPLICABILITY_RANK = {"not_applicable": 0, "optional": 1, "topic_dependent": 1, "advisory": 2, "required": 3}

SEVERITIES = ("none", "low", "medium", "high")
SEVERITY_RANK = {s: i for i, s in enumerate(SEVERITIES)}

# Only these outcomes become Polish findings. Everything else is preserved as evaluation evidence
# (and, for a no-change outcome, in the ledger's no_change_ledger) — never silently discarded.
FINDING_OUTCOMES = ("probable_inconsistency", "human_decision_needed", "insufficient_evidence")

# The mismatch kinds the engine can produce, with the ENGINE-owned finding class and severity ceiling.
# A profile may lower a severity; it may never raise one past the ceiling, and it may never set the class.
MISMATCH_KINDS = {
    "missing_required_role":      {"class": "mechanical",   "ceiling": "medium", "default": "medium"},
    "preferred_label_difference": {"class": "mechanical",   "ceiling": "low",    "default": "low"},
    "role_order_violation":       {"class": "mechanical",   "ceiling": "low",    "default": "low"},
    "heading_level_mismatch":     {"class": "mechanical",   "ceiling": "low",    "default": "low"},
    "cardinality_violation":      {"class": "mechanical",   "ceiling": "medium", "default": "low"},
    "title_policy_violation":     {"class": "mechanical",   "ceiling": "medium", "default": "medium"},
    "duplicate_visible_title":    {"class": "mechanical",   "ceiling": "medium", "default": "medium"},
    "ambiguous_role_match":       {"class": "interpretive", "ceiling": "low",    "default": "low"},
    "unresolved_variant":         {"class": "interpretive", "ceiling": "medium", "default": "low"},
    "unresolved_profile_decision": {"class": "interpretive", "ceiling": "low",   "default": "low"},
    "anchor_only_match":          {"class": "mechanical",   "ceiling": "low",    "default": "none"},
    "unmatched_heading":          {"class": "mechanical",   "ceiling": "low",    "default": "none"},
    "missing_optional_pattern":   {"class": "mechanical",   "ceiling": "low",    "default": "none"},
    "missing_advisory_role":      {"class": "mechanical",   "ceiling": "low",    "default": "none"},
}

# Variant-selection sources. `profile_declared_path_pattern` is DURABLE PROFILE DATA (trusted).
# `artifact_metadata` reads the page itself (untrusted for any relaxation).
TRUSTED_VARIANT_SOURCES = ("profile_declared_path_pattern",)
PAGE_ASSERTED_VARIANT_SOURCES = ("artifact_metadata",)
VARIANT_SOURCES = TRUSTED_VARIANT_SOURCES + PAGE_ASSERTED_VARIANT_SOURCES

TITLE_POLICY_VALUES = {
    "yaml_title": ("required", "optional", "prohibited"),
    "markdown_h1": ("required", "optional", "prohibited", "prohibited_as_duplicate"),
}

# `human_profile_decision` is grounded ONLY by an independent, human-authored decision record supplied to
# the run — never by a field the profile writes about itself. There is deliberately no basis kind that a
# profile can satisfy out of its own file.
AUTHORITY_BASIS_KINDS = ("inherited_control", "department_invariant", "human_profile_decision")

# A recorded human decision must name a human. A model-authored "approval" is a fabricated human verdict —
# the same property the workbench enforces on recorded answers and decisions.
MODEL_AUTHOR_TOKENS = ("model", "automated", "assistant", "agent", "ai-generated", "llm", "harness")

# ---- the INDEPENDENT course-family profile decision -------------------------------------------------
# A profile packages expectations. Whether that profile APPLIES to a course, and whether its profile-only
# expectations are blocking, are separate human calls recorded OUTSIDE the profile. These constants
# describe that separate record; the engine reads it, and refuses anything that fails to bind.
PROFILE_DECISION_SCHEMA = "polish_course_family_profile_decision"
PROFILE_DECISION_TYPE = "course_family_profile_decision"
# How the decision reached the harness. Both are human-authored; neither may be synthesised by the harness.
PROFILE_DECISION_SOURCES = ("direct_human_response", "explicit_decision_file")
# A posture decision may name only a scope the PROFILE ITSELF declares — an expectation group written on
# the expectations, or one of the profile's own open decision ids. A decision therefore cannot invent a
# scope, and cannot reach an expectation the profile never placed in that scope.
PROFILE_DECISION_SCOPE_KINDS = ("expectation_group", "profile_decision")

# A decision record is an authority BINDING, not an authority SOURCE for anything else: it may not carry a
# write grant, a preview id, a release/gate verdict, or a certification. Refused outright if it does.
FORBIDDEN_DECISION_FIELDS = (
    "write_authorization", "write_authorized", "writable_scope", "authorized_preview_id", "grants_write",
    "certifies", "certifies_accessibility", "certifies_correctness", "release_gate", "release_authority",
    "gate_status", "auto_apply", "auto_repair", "private_content_grant", "proof_id", "overrides",
    "overrides_controls",
)

# A profile that declares any of these is attempting to become an authority layer. Refused outright.
# `approved_by` / `approval_ref` are here deliberately: a profile that records its own approval is exactly
# the self-authorization this model forbids. Approval of a profile is an INDEPENDENT human decision record
# (PROFILE_DECISION_SCHEMA), never a field the approved thing writes about itself.
FORBIDDEN_PROFILE_FIELDS = (
    "write_authorization", "writable_scope", "authorized_preview_id", "grants_write", "authorization",
    "certifies", "certifies_accessibility", "certifies_correctness", "release_gate", "release_authority",
    "gate_status", "auto_apply", "auto_repair", "private_content_grant", "proof_id", "overrides",
    "approved_by", "approval_ref", "human_approved", "profile_approved", "selected_for_course",
)
# ...unless they appear inside the mandatory `grants_no_authority` disclaimer block, where each must be false.
REQUIRED_NO_AUTHORITY_KEYS = ("write_authorization", "correctness_certification", "accessibility_certification",
                              "release_authority", "operating_authorization")


# ============================ profile access helpers ==========================================
def profile_id(profile):
    return profile.get("id") or profile.get("profile_id")


def _roles(profile):
    return list(profile.get("structural_roles") or [])


def _variants(profile):
    return list(profile.get("variants") or [])


def default_variant(profile):
    for v in _variants(profile):
        if v.get("default"):
            return v.get("variant_id")
    return None


def _match_policy(profile):
    mp = profile.get("match_policy") or {}
    return (mp.get("default_mode") or "normalized",
            tuple(mp.get("prefix_separators") or pa.DEFAULT_PREFIX_SEPARATORS))


def role_applicability(role, variant_id):
    app = role.get("applicability") or {}
    if isinstance(app, str):
        return app
    if variant_id and variant_id in app:
        return app[variant_id]
    return app.get("default")


def severity_for(profile, kind):
    """Profile-tunable severity, capped by the engine ceiling for this mismatch kind."""
    spec = MISMATCH_KINDS[kind]
    declared = ((profile.get("finding_behavior") or {}).get(kind) or {}).get("severity")
    sev = declared if declared in SEVERITIES else spec["default"]
    if SEVERITY_RANK[sev] > SEVERITY_RANK[spec["ceiling"]]:
        sev = spec["ceiling"]
    return sev


def profile_authority_escalations(profile):
    """Adversarial guard: a profile that tries to confer authority. Returns the offending paths (empty = safe).

    Checked here (runtime, fail-closed) AND statically by `check:course_family_page_profile`, so a profile
    cannot slip in through either door alone.
    """
    hits = []
    gna = profile.get("grants_no_authority")
    if not isinstance(gna, dict):
        hits.append("grants_no_authority: missing (a profile must declare, explicitly, that it grants nothing)")
    else:
        for k in REQUIRED_NO_AUTHORITY_KEYS:
            if gna.get(k) is not False:
                hits.append("grants_no_authority.%s must be exactly false (found %r)" % (k, gna.get(k)))

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                here = path + str(k)
                if str(k) in FORBIDDEN_PROFILE_FIELDS and not path.startswith("grants_no_authority."):
                    hits.append("%s: a profile may not carry %r (profiles organize expectations; they confer no authority)"
                                % (here, k))
                walk(v, here + ".")
        elif isinstance(node, list):
            for v in node:
                walk(v, path)

    for key, val in profile.items():
        if key == "grants_no_authority":
            continue
        walk({key: val}, "")
    if profile.get("overrides_controls") is not False:
        hits.append("overrides_controls must be exactly false")
    return sorted(set(hits))


# ============================ variant resolution ==============================================
def variant_relaxes(profile, variant_id):
    """True when `variant_id` weakens ANY expectation relative to the profile's default variant.

    Computed from the profile's own data — never declared by the profile and never asserted by a page. This
    is what makes "a page may not self-select an easier variant" a structural property rather than a promise.
    """
    base = default_variant(profile)
    if variant_id == base:
        return False
    rank = {"required": 3, "advisory": 2, "topic_dependent": 1, "optional": 1,
            "human_decision_pending": 1, "not_applicable": 0, None: 0}
    for role in _roles(profile):
        if rank.get(role_applicability(role, variant_id), 0) < rank.get(role_applicability(role, base), 0):
            return True
    for exc in (profile.get("permitted_exceptions") or []):
        if exc.get("scope") == "variant" and exc.get("variant") == variant_id:
            if exc.get("excuses_roles") or exc.get("allows_unmatched_headings"):
                return True
    # a variant that scopes an expected pattern AWAY also expects less of the page than the baseline does
    for pat in (profile.get("optional_patterns") or []):
        scoped = pat.get("applies_to_variants")
        if scoped and (base in scoped) and (variant_id not in scoped):
            return True
    return False


def _selector_matches(rule, rel_path, observation, profile):
    src = rule.get("source")
    if src not in VARIANT_SOURCES:
        raise ProfileEvalError("ungoverned variant selector source %r (governed: %s)" % (src, list(VARIANT_SOURCES)))
    if src == "profile_declared_path_pattern":
        pat = rule.get("pattern")
        if not pat:
            raise ProfileEvalError("profile_declared_path_pattern selector carries no pattern")
        return fnmatch.fnmatch(str(rel_path).replace("\\", "/"), str(pat)), "path %s ~ %s" % (rel_path, pat)
    field = rule.get("field")
    trusted = set(profile.get("trusted_metadata_fields") or [])
    if field not in trusted:
        raise ProfileEvalError("artifact_metadata selector reads field %r which the profile does not list in "
                               "trusted_metadata_fields — page content may not steer variant selection" % field)
    fm_val = (observation.get("artifact") or {}).get("variant_evidence", {}).get("metadata", {}).get(field)
    want = rule.get("equals")
    return (fm_val == want), "front_matter %s=%r (want %r)" % (field, fm_val, want)


def resolve_variant(profile, rel_path, observation):
    """Resolve the page's variant declaratively. Returns an evidence-bearing record.

    Fail-closed/review-required by construction: no rule -> the declared default (or `unresolved`); more
    than one variant -> `unresolved` (ambiguous); a relaxing variant selected only by page metadata ->
    refused and recorded as an attempted downgrade.
    """
    matched, evidence, refused = [], {}, []
    for v in _variants(profile):
        vid = v.get("variant_id")
        rules = list(v.get("selection_rules") or [])
        decisive, corroborating = [], []
        for rule in rules:
            ok, why = _selector_matches(rule, rel_path, observation, profile)
            entry = {"source": rule.get("source"), "matched": ok, "evidence": why,
                     "role": rule.get("role", "decisive")}
            (corroborating if rule.get("role") == "corroborating" else decisive).append(entry)
        evidence[vid] = {"decisive": decisive, "corroborating": corroborating,
                         "relaxes_default_expectations": variant_relaxes(profile, vid)}
        if not decisive:
            continue
        if not all(d["matched"] for d in decisive):
            continue
        # ANY page-asserted decisive rule taints the selection of a RELAXING variant. Using `all` here
        # would let a profile launder a metadata selector by pairing it with one broad path pattern
        # (e.g. "**/*.qmd"), which is exactly the downgrade this rule exists to prevent.
        page_asserted = any(d["source"] in PAGE_ASSERTED_VARIANT_SOURCES for d in decisive)
        if page_asserted and variant_relaxes(profile, vid):
            refused.append(vid)
            evidence[vid]["refused"] = ("a RELAXING variant may not be selected with ANY page-asserted "
                                        "metadata among its decisive rules; it requires durable "
                                        "profile-declared rules only")
            continue
        matched.append(vid)

    if len(matched) == 1:
        vid = matched[0]
        return {"variant_id": vid, "resolution": "selected", "evidence": evidence,
                "relaxes_default_expectations": variant_relaxes(profile, vid), "refused_variants": refused}
    if len(matched) > 1:
        # two variants claim the page. `review_required` (the default) refuses to pick the convenient one;
        # `default_variant` falls back to the NON-RELAXING baseline, which is never the easier choice.
        if profile.get("unresolved_variant_behavior") == "default_variant" and default_variant(profile):
            return {"variant_id": default_variant(profile), "resolution": "ambiguous_resolved_to_default",
                    "evidence": evidence, "candidates": sorted(matched),
                    "relaxes_default_expectations": False, "refused_variants": refused}
        return {"variant_id": None, "resolution": "unresolved_ambiguous", "evidence": evidence,
                "candidates": sorted(matched), "refused_variants": refused}
    dv = default_variant(profile)
    if dv:
        # matching no special rule IS the baseline case. The default variant is, by construction, the
        # non-relaxing one (`variant_relaxes` measures every other variant against it), so falling back to
        # it can never be an escape hatch.
        return {"variant_id": dv, "resolution": "default_variant", "evidence": evidence,
                "relaxes_default_expectations": False, "refused_variants": refused}
    return {"variant_id": None, "resolution": "unresolved_no_default", "evidence": evidence,
            "refused_variants": refused}


# ============================ role binding (label / anchor matching) ==========================
def bind_roles(observation, profile, variant_id):
    """Bind observed headings to declared semantic roles. Returns the `structural_roles` projection plus the
    ambiguity report. Deterministic: only the three governed match modes, plus governed anchor matching.

    A heading that matches two roles is NEVER silently assigned — it is reported as ambiguous.
    """
    default_mode, seps = _match_policy(profile)
    bindings, ambiguous = [], []
    for h in observation.get("headings", []):
        hits = []
        for role in _roles(profile):
            rid = role.get("role_id")
            mode = role.get("match_mode") or default_mode
            role_seps = tuple(role.get("prefix_separators") or seps)
            labels = list(role.get("accepted_labels") or [])
            pref = role.get("preferred_label")
            if pref and pref not in labels:
                labels.append(pref)
            matched_label = None
            for cand in labels:
                if pa.label_matches(h["observed_label"], cand, mode, role_seps):
                    matched_label = cand
                    break
            if matched_label is not None:
                hits.append({"role_id": rid, "matched_via": "label", "matched_alias": matched_label,
                             "match_mode": mode,
                             "confidence": "high" if mode in ("exact", "normalized") else "medium"})
                continue
            anchors = [str(a) for a in (role.get("accepted_anchors") or [])]
            if h.get("anchor") and h["anchor"] in anchors:
                hits.append({"role_id": rid, "matched_via": "anchor", "matched_alias": None,
                             "match_mode": "governed_anchor", "confidence": "medium"})
        if len(hits) > 1:
            ambiguous.append({"heading": h["observed_label"], "normalized": h["normalized_label"],
                              "order": h["order"], "line": h.get("line"),
                              "candidate_roles": sorted(x["role_id"] for x in hits)})
            bindings.append({"observed_label": h["observed_label"], "normalized_role": None,
                             "level": h["level"], "location": {"order": h["order"], "line": h.get("line")},
                             "confidence": "ambiguous", "matched_via": None, "matched_alias": None,
                             "match_mode": None, "anchor": h.get("anchor"),
                             "candidate_roles": sorted(x["role_id"] for x in hits)})
            continue
        if hits:
            hit = hits[0]
            bindings.append({"observed_label": h["observed_label"], "normalized_role": hit["role_id"],
                             "level": h["level"], "location": {"order": h["order"], "line": h.get("line")},
                             "confidence": hit["confidence"], "matched_via": hit["matched_via"],
                             "matched_alias": hit["matched_alias"], "match_mode": hit["match_mode"],
                             "anchor": h.get("anchor")})
        else:
            bindings.append({"observed_label": h["observed_label"], "normalized_role": None,
                             "level": h["level"], "location": {"order": h["order"], "line": h.get("line")},
                             "confidence": "unmatched", "matched_via": None, "matched_alias": None,
                             "match_mode": None, "anchor": h.get("anchor")})
    return bindings, ambiguous


# ============================ posture / authority grounding ===================================
def unresolved_decisions(profile):
    return [d for d in (profile.get("unresolved_decisions") or [])
            if str(d.get("status") or "unresolved").lower() == "unresolved"]


def _decision_for_role(profile, role_id):
    for d in unresolved_decisions(profile):
        if role_id in (d.get("affects_roles") or []):
            return d
    return None


def _decision_for_pattern(profile, pattern_id):
    for d in unresolved_decisions(profile):
        if pattern_id in (d.get("affects_patterns") or []):
            return d
    return None


# ============================ INDEPENDENT human profile decisions =============================
# A course-family profile DEFINES expectations. Two further things are human calls, and they are recorded
# OUTSIDE the profile so the profile can never make them itself:
#
#     course-family profile      -> defines expectations
#     profile SELECTION decision -> this profile applies to this course and scope
#     profile POSTURE decision   -> whether named profile-only expectations are blocking or advisory
#
# The engine reads verified decisions; it never authors one, and it accepts none that fails to bind to the
# course, the profile id, the profile VERSION, and a scope the profile itself declares.
def declared_expectation_groups(profile):
    """The expectation-group anchors this profile DECLARES on its own expectations.

    A human posture decision may name only one of these (or one of the profile's own open decision ids) —
    which is what stops a decision from inventing a scope or reaching an expectation the profile never
    placed in it.
    """
    groups = set()
    for r in _roles(profile):
        g = r.get("expectation_group")
        if g:
            groups.add(str(g))
    for p in (profile.get("optional_patterns") or []):
        g = p.get("expectation_group")
        if g:
            groups.add(str(g))
    g = (profile.get("title_policy") or {}).get("expectation_group")
    if g:
        groups.add(str(g))
    return groups


def declared_decision_ids(profile):
    """Every decision id the profile declares — answered or not. A posture decision may reference one."""
    return {str(d.get("decision_id")) for d in (profile.get("unresolved_decisions") or [])
            if d.get("decision_id")}


def _decision_options(profile, decision_id):
    for d in (profile.get("unresolved_decisions") or []):
        if str(d.get("decision_id")) == str(decision_id):
            return [str(o.get("option_id")) for o in (d.get("decision_options") or []) if o.get("option_id")]
    return []


def _short(value, limit=60):
    """Bound what a rejection message may echo back from a loaded decision file.

    Rejection reasons are DISCLOSED — they reach the evaluation summary, the run report, and the operator
    console. A malformed or hostile decision file must not be able to use that channel to republish its
    own contents, so every interpolated value is collapsed to one line and truncated.
    """
    s = " ".join(str(value).split())
    return s if len(s) <= limit else s[:limit] + "..."


def profile_decision_problems(decision, profile, course_identity=None):
    """Fail-closed verification of ONE independent human profile decision. [] means it binds.

    Every clause below is a way a decision could otherwise be forged, mis-aimed, or stretched. A decision
    that fails ANY of them grounds nothing; the caller keeps it as disclosed, rejected evidence rather than
    discarding it, so a mis-aimed decision is visible rather than silently inert.
    """
    probs = []
    if not isinstance(decision, dict):
        return ["profile decision is not a record"]

    # ---- it must be the right kind of record, authored by a human, through a governed route -------
    st = str(decision.get("schema_type") or "")
    if st != PROFILE_DECISION_SCHEMA:
        probs.append("schema_type %r is not %r" % (_short(st), PROFILE_DECISION_SCHEMA))
    dt = str(decision.get("decision_type") or "")
    if dt != PROFILE_DECISION_TYPE:
        probs.append("decision_type %r is not %r" % (_short(dt), PROFILE_DECISION_TYPE))
    src = str(decision.get("decision_source") or "")
    if src not in PROFILE_DECISION_SOURCES:
        probs.append("decision_source %r is not one of %s" % (_short(src), list(PROFILE_DECISION_SOURCES)))
    who = str(decision.get("decision_maker") or "").strip()
    if not who:
        probs.append("no decision_maker — a profile decision is a HUMAN call and must name the human")
    # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Ed Modelski" passes
    elif any(t in who.lower() for t in MODEL_AUTHOR_TOKENS) and _name_screen.matches(who, MODEL_AUTHOR_TOKENS):
        probs.append("decision_maker %r reads as model-authored, not human" % _short(who))
    if not str(decision.get("date") or "").strip():
        probs.append("no date recorded")

    # ---- it may bind authority; it may never CONFER any -------------------------------------------
    for f in FORBIDDEN_DECISION_FIELDS:
        if f in decision:
            probs.append("carries %r — a profile decision binds profile posture only; it confers no write, "
                         "release, gate, or certification authority" % f)

    # ---- it must bind to THIS course, THIS profile, THIS profile version --------------------------
    pref = str(decision.get("profile_ref") or "")
    if pref != str(profile_id(profile)):
        probs.append("profile_ref %r does not name the pinned profile %r" % (_short(pref), profile_id(profile)))
    pver = str(decision.get("profile_version") or "")
    actual_ver = str(profile.get("version") or "")
    if not pver:
        probs.append("no profile_version — a decision must bind to the profile version it was made against")
    elif pver != actual_ver:
        probs.append("profile_version %r is stale: the pinned profile is version %r, so this decision was "
                     "made against different expectations and grounds nothing" % (_short(pver), actual_ver))
    ci = str(decision.get("course_identity") or "")
    if not ci:
        probs.append("no course_identity — a decision must name the course it was made for")
    elif course_identity is not None and ci != str(course_identity):
        probs.append("course_identity %r does not name this run's course %r" % (_short(ci), course_identity))

    # ---- selection ---------------------------------------------------------------------------------
    sel = decision.get("selection")
    if not isinstance(sel, dict):
        probs.append("no selection block — a decision must say whether the profile applies to this course")
    elif sel.get("selected") is not True and (decision.get("posture_decisions") or []):
        probs.append("carries posture_decisions while selection.selected is not true — a profile that was "
                     "not selected for this course cannot have its expectations made blocking")

    # ---- posture decisions: governed posture, PROFILE-DECLARED scope only ---------------------------
    groups = declared_expectation_groups(profile)
    dec_ids = declared_decision_ids(profile)
    for i, post in enumerate(decision.get("posture_decisions") or []):
        where = "posture_decisions[%d]" % i
        if not isinstance(post, dict):
            probs.append("%s is not a record" % where)
            continue
        kind = str(post.get("scope_kind") or "")
        ref = str(post.get("scope_ref") or "")
        posture = str(post.get("posture") or "")
        if kind not in PROFILE_DECISION_SCOPE_KINDS:
            probs.append("%s scope_kind %r is not one of %s" % (where, _short(kind), list(PROFILE_DECISION_SCOPE_KINDS)))
        elif kind == "expectation_group" and ref not in groups:
            probs.append("%s names expectation_group %r, which this profile does not declare on any "
                         "expectation (declared: %s) — a decision may not invent a scope"
                         % (where, _short(ref), sorted(groups) or "none"))
        elif kind == "profile_decision" and ref not in dec_ids:
            probs.append("%s names profile decision %r, which this profile does not declare (declared: %s)"
                         % (where, _short(ref), sorted(dec_ids) or "none"))
        if posture not in APPLICABILITY:
            probs.append("%s posture %r is not a governed applicability mode %s"
                         % (where, _short(posture), list(APPLICABILITY)))
        elif posture == "human_decision_pending":
            probs.append("%s posture is human_decision_pending — a recorded human decision cannot leave "
                         "itself pending" % where)
        # When the decision answers one of the profile's OWN open decisions, it must choose one of the
        # options that decision actually offered — not a fourth option invented at answer time.
        if kind == "profile_decision" and ref in dec_ids:
            opts = _decision_options(profile, ref)
            chosen = post.get("selected_option_id")
            if opts and not chosen:
                probs.append("%s answers profile decision %r without naming a selected_option_id (offered: %s)"
                             % (where, _short(ref), opts))
            elif chosen and opts and str(chosen) not in opts:
                probs.append("%s selects option %r, which decision %r does not offer (offered: %s)"
                             % (where, _short(chosen), _short(ref), opts))
    return probs


def verify_profile_decisions(decisions, profile, course_identity=None):
    """Split supplied decisions into (accepted, rejected). Rejected entries carry their reasons.

    Nothing is discarded: a decision that does not bind is reported, so a stale or mis-aimed decision is
    disclosed rather than quietly ignored.
    """
    accepted, rejected = [], []
    for d in (decisions or []):
        probs = profile_decision_problems(d, profile, course_identity)
        if probs:
            rejected.append({"decision": d, "problems": probs})
        else:
            accepted.append(d)
    return accepted, rejected


def _target_scopes(profile, role=None, pattern=None, expectation=None):
    """Every scope anchor that legitimately covers ONE expectation, from PROFILE data only."""
    scopes = set()
    if role is not None:
        g = role.get("expectation_group")
        if g:
            scopes.add(("expectation_group", str(g)))
        rid = role.get("role_id")
        for d in (profile.get("unresolved_decisions") or []):
            if rid and rid in (d.get("affects_roles") or []):
                scopes.add(("profile_decision", str(d.get("decision_id"))))
    if pattern is not None:
        g = pattern.get("expectation_group")
        if g:
            scopes.add(("expectation_group", str(g)))
        pid = pattern.get("pattern_id")
        for d in (profile.get("unresolved_decisions") or []):
            if pid and pid in (d.get("affects_patterns") or []):
                scopes.add(("profile_decision", str(d.get("decision_id"))))
    if expectation is not None:
        g = (profile.get("title_policy") or {}).get("expectation_group")
        if g:
            scopes.add(("expectation_group", str(g)))
    return scopes


def decided_posture(profile, decisions, role=None, pattern=None, expectation=None):
    """The posture an INDEPENDENT human decision assigns to this expectation, or (None, None).

    Two deliberate limits:

    * It applies only to a PROFILE-ONLY expectation (`human_profile_decision` basis). A requirement
      inherited from a department control is not the profile's to relax, so a profile decision cannot
      weaken it — that would turn a family style preference into a control override.
    * It applies only where the decision's scope and the expectation's PROFILE-DECLARED scope intersect.
    """
    if pattern is not None:
        # An optional pattern is profile-only BY CONSTRUCTION — the contract permits it only `advisory` or
        # `topic_dependent`, so it never carries an authority_basis and can never be control-grounded.
        pass
    else:
        # The test is whether the expectation is CONTROL-grounded, not whether it names a basis at all.
        # An expectation with no authority_basis is profile-only by definition — and that is exactly the
        # shape of a role the profile marks `human_decision_pending`, i.e. the role an open decision is
        # usually about. Excluding it here would make the profile's own open decisions unanswerable.
        holder = role if role is not None else (profile.get("title_policy") or {})
        basis_kind = str((holder.get("authority_basis") or {}).get("kind") or "")
        if basis_kind in ("inherited_control", "department_invariant"):
            return None, None
    scopes = _target_scopes(profile, role=role, pattern=pattern, expectation=expectation)
    if not scopes:
        return None, None
    # Collect EVERY matching posture entry rather than taking the first. List order is not authority: a
    # decision that carries both a narrow answer and a broad group entry covering the same expectation
    # must resolve the same way regardless of how the human happened to order them.
    matches = []
    for pd in (decisions or []):
        if not (pd.get("selection") or {}).get("selected"):
            continue
        for post in (pd.get("posture_decisions") or []):
            key = (str(post.get("scope_kind") or ""), str(post.get("scope_ref") or ""))
            if key in scopes:
                matches.append((pd, post, key))
    if not matches:
        return None, None

    def _why(pd, post, key):
        return ("human profile decision by %s (%s %s%s) — recorded independently of the profile"
                % (pd.get("decision_maker"), key[0], key[1],
                   ", option %s" % post["selected_option_id"] if post.get("selected_option_id") else ""))

    # SPECIFICITY, not order: an answer to one of the profile's own open decisions is expectation-specific
    # and beats a broad expectation_group entry.
    specific = [m for m in matches if m[2][0] == "profile_decision"]
    pool = specific or matches
    postures = {str(p.get("posture")) for _pd, p, _k in pool}
    if len(postures) > 1:
        # Two equally-specific human entries disagree about the same expectation. The engine will not pick
        # a winner: it falls back to the profile's own declaration and says why.
        return None, ("conflicting human profile decisions for this expectation (%s) at the same scope "
                      "specificity — no posture is applied until a human resolves the conflict"
                      % ", ".join(sorted(postures)))
    pd, post, key = pool[0]
    return str(post.get("posture")), _why(pd, post, key)


def answered_decision_ids(decisions):
    """Profile decision ids a verified human decision has ANSWERED — no longer open for this run."""
    out = set()
    for pd in (decisions or []):
        if not (pd.get("selection") or {}).get("selected"):
            continue
        for post in (pd.get("posture_decisions") or []):
            if str(post.get("scope_kind")) == "profile_decision" and post.get("scope_ref"):
                out.add(str(post["scope_ref"]))
    return out


def _grounded(profile, authority_basis, grounded_control_refs, decisions=None,
              role=None, pattern=None, expectation=None):
    """Is this expectation's stated authority basis actually grounded? Returns (bool, reason_if_not).

    `grounded_control_refs` must be the controls the run actually EXERCISES, not merely the ones it
    resolved. The invariant control floor is pinned on every run, so accepting a merely-pinned control
    would let any profile ground any expectation by citing a floor control it has no real relationship to.

    `decisions` must be ALREADY-VERIFIED independent human profile decisions (`verify_profile_decisions`).
    This function reads NO field of the profile as evidence of human approval — that is the whole point of
    the separation. A profile cannot ground itself out of its own file, and neither can an operation spec,
    a report, durable state, a fixture, an observation, or analyzer output, because none of them is a
    verified human decision record bound to this course, profile, and version.
    """
    ab = authority_basis or {}
    kind, ref = ab.get("kind"), ab.get("ref")
    if kind in ("inherited_control", "department_invariant"):
        if ref in set(profile.get("inherited_controls") or []) and ref in set(grounded_control_refs or []):
            return True, None
        return False, ("authority_basis names %r, which is not both declared in inherited_controls and "
                       "EXERCISED by the run's selected control set" % ref)
    if kind == "human_profile_decision":
        posture, why = decided_posture(profile, decisions, role=role, pattern=pattern, expectation=expectation)
        if posture == "required":
            return True, None
        if posture:
            return False, ("an independent human profile decision sets this expectation to %r, not required "
                           "(%s)" % (posture, why))
        return False, ("no independent human profile decision grounds this expectation: a profile-only "
                       "expectation is blocking only when a separate human decision — bound to this course, "
                       "this profile id, and this profile version, naming a scope the profile itself "
                       "declares — records it as required")
    return False, "no valid authority_basis"


def title_posture(profile, grounded_control_refs, decisions=None):
    """Title-policy expectations are blocking only when grounded, exactly like a required role."""
    tp = profile.get("title_policy") or {}
    ok, why = _grounded(profile, tp.get("authority_basis"), grounded_control_refs, decisions,
                        expectation="title_policy")
    if ok:
        return "required", None
    return "advisory", "title-policy expectation downgraded to advisory: %s" % why


def effective_posture(profile, role, variant_id, grounded_control_refs, decisions=None):
    """The posture actually used, plus the reason for any downgrade.

    A `required` expectation only stays required when grounded in (a) an inherited control that this
    profile declares AND the run's selected control set actually pins, (b) a department invariant likewise
    pinned, or (c) an INDEPENDENT human profile decision that records it as required. Otherwise it is
    evaluated at advisory posture and the downgrade is recorded as evidence. Writing `required` in a
    profile therefore cannot, by itself, create blocking authority — and neither can approving that
    profile from inside the profile, because no such field is read.

    Precedence, first match wins:
      1. an independent human decision that has ANSWERED an open profile decision covering this role;
      2. an open (unanswered) profile decision -> its conservative posture, never `required`;
      3. `human_decision_pending` -> the recorded decision's posture, else advisory;
      4. a declared posture other than `required` -> used as written;
      5. `required` -> kept only if grounded, else downgraded to advisory with the reason.

    Note what a posture decision deliberately CANNOT do: invent a requirement. It grounds (or declines to
    ground) an expectation the PROFILE declared, and it answers a decision the PROFILE left open. Where the
    profile says an expectation is advisory, optional, or not-applicable for this variant, that stands —
    otherwise a group-level decision would silently create requirements on pages the profile excluded.
    """
    declared = role_applicability(role, variant_id)
    answered = answered_decision_ids(decisions)
    decided, why_decided = decided_posture(profile, decisions, role=role)

    def _from_decision(posture):
        # CLAMP to what the profile declared FOR THIS VARIANT. A human answering an open decision is
        # answering it in general; the profile still owns WHERE the expectation applies. Without this, an
        # answer of "required" would create blocking findings on exactly the variants the profile
        # deliberately excluded (e.g. an orientation unit the family exempts by design).
        if declared not in (None, "human_decision_pending") and \
                APPLICABILITY_RANK.get(posture, 0) > APPLICABILITY_RANK.get(declared, 0):
            return declared, ("a human profile decision recorded %r, but this profile declares the "
                              "expectation %r for this variant; a decision grounds an expectation, it "
                              "does not extend one to a variant the profile excluded"
                              % (posture, declared))
        return posture, (None if posture == "required" else
                         "posture set to %r by an independent human profile decision: %s"
                         % (posture, why_decided))

    d = _decision_for_role(profile, role.get("role_id"))
    if d and str(d.get("decision_id")) in answered:
        # A real human answered this open decision. Its conservative posture no longer applies; the
        # recorded answer does, and if that answer is `required` the expectation is genuinely grounded.
        if decided:
            return _from_decision(decided)
        if why_decided:                      # conflicting equally-specific decisions — disclose, don't guess
            return (d.get("conservative_behavior") or "advisory"), why_decided
        d = None
    if d:
        return (d.get("conservative_behavior") or "advisory"), \
               "unresolved profile decision %s — conservative posture until a human answers" % d.get("decision_id")
    if declared == "human_decision_pending":
        if decided:
            return _from_decision(decided)
        return "advisory", "expectation marked human_decision_pending with no open decision record — advisory"
    if declared != "required":
        return declared, None
    ok, why = _grounded(profile, role.get("authority_basis"), grounded_control_refs, decisions, role=role)
    if ok:
        return "required", None
    return "advisory", "required expectation downgraded to advisory: %s" % why


# ============================ exceptions ======================================================
def _matching_exceptions(profile, rel_path, variant_id):
    out = []
    for exc in (profile.get("permitted_exceptions") or []):
        scope = exc.get("scope")
        if scope == "variant" and exc.get("variant") == variant_id:
            out.append(exc)
        elif scope == "course_wide":
            out.append(exc)
        elif scope == "page_specific":
            pats = exc.get("path_patterns") or []
            if any(fnmatch.fnmatch(str(rel_path).replace("\\", "/"), str(p)) for p in pats):
                out.append(exc)
    return out


def _excusing_exception(exceptions, role_id):
    """An exception excuses ONLY the roles it names. It can never suppress an unrelated finding."""
    for exc in exceptions:
        if role_id in (exc.get("excuses_roles") or []):
            return exc
    return None


# ============================ the evaluation ==================================================
def _ev(outcome, kind, profile, **extra):
    rec = {"outcome": outcome}
    if kind:
        spec = MISMATCH_KINDS[kind]
        rec.update({"mismatch_kind": kind, "finding_class": spec["class"], "severity": severity_for(profile, kind)})
    rec.update(extra)
    return rec


def evaluate_page(observation, profile, rel_path=None, grounded_control_refs=None, profile_decisions=None):
    """Compare ONE structural observation with the selected course-family profile.

    Returns {variant, role_bindings, evaluations[], ambiguities[]} where every evaluation carries its typed
    outcome, its evidence, and (for a mismatch) the engine-owned class and the capped severity. No finding
    is created here and no state is written.

    `profile_decisions` must already be VERIFIED (`verify_profile_decisions`) — this function trusts what it
    is handed, and its caller is responsible for never handing it an unverified record.
    """
    esc = profile_authority_escalations(profile)
    if esc:
        raise ProfileEvalError("profile %s is not authority-safe: %s" % (profile_id(profile), "; ".join(esc)))
    rel = rel_path or (observation.get("artifact") or {}).get("path")
    evals = []

    variant = resolve_variant(profile, rel, observation)
    vid = variant.get("variant_id")
    if vid is None:
        evals.append(_ev("insufficient_evidence", "unresolved_variant", profile, role_id=None,
                         artifact=rel, evidence="variant could not be resolved (%s); the page is not evaluated "
                         "against role expectations until a human resolves the variant" % variant["resolution"],
                         expected="exactly one variant resolves from durable profile rules",
                         observed=variant.get("candidates") or variant["resolution"]))
        return {"artifact": rel, "variant": variant, "role_bindings": [], "evaluations": evals, "ambiguities": []}

    bindings, ambiguities = bind_roles(observation, profile, vid)
    exceptions = _matching_exceptions(profile, rel, vid)
    applied_exceptions = []
    # Roles that an AMBIGUOUS heading might be. Their label is literally on the page, so reporting them
    # "absent" would be a false missing-role finding; the honest outcome is insufficient_evidence.
    ambiguous_roles = {r for a in ambiguities for r in a["candidate_roles"]}

    # ---- title policy -------------------------------------------------------------------------
    # Blocking only when grounded, exactly like a required role: a profile cannot make its own title
    # preference a blocking expectation.
    tp = profile.get("title_policy") or {}
    t = observation.get("title") or {}
    t_posture, t_downgrade = title_posture(profile, grounded_control_refs, profile_decisions)
    t_out = "probable_inconsistency" if t_posture == "required" else "advisory_difference"

    def tbase_for(expectation):
        # `expectation` distinguishes the three independent title-policy branches. Without it every title
        # evaluation on one page would key finding identity on the same (kind, artifact, "") tuple and the
        # second one would collide with the first.
        b = {"role_id": None, "artifact": rel, "variant": vid, "effective_applicability": t_posture,
             "expectation": expectation}
        if t_downgrade:
            b["posture_downgrade_reason"] = t_downgrade
        return b
    yaml_req = tp.get("yaml_title")
    has_yaml = bool(t.get("yaml_title"))
    if yaml_req == "required" and not has_yaml:
        evals.append(_ev(t_out, "title_policy_violation", profile,
                         expected="a YAML front-matter title", observed="none",
                         evidence="profile title_policy.yaml_title=required; the page front matter has no title",
                         **tbase_for("title_policy.yaml_title")))
    elif yaml_req == "prohibited" and has_yaml:
        evals.append(_ev(t_out, "title_policy_violation", profile,
                         expected="no YAML front-matter title", observed=t.get("yaml_title"),
                         evidence="profile title_policy.yaml_title=prohibited", **tbase_for("title_policy.yaml_title")))
    else:
        evals.append(_ev("conforms", None, profile,
                         observed=("yaml_title present" if has_yaml else "no yaml_title"), expected=yaml_req,
                         **tbase_for("title_policy.yaml_title")))

    h1n = int(t.get("markdown_h1_count") or 0)
    h1_req = tp.get("markdown_h1")
    if h1_req == "required" and h1n == 0:
        evals.append(_ev(t_out, "title_policy_violation", profile,
                         expected="a visible Markdown H1", observed="0 H1 headings",
                         evidence="profile title_policy.markdown_h1=required", **tbase_for("title_policy.markdown_h1")))
    elif h1_req == "prohibited" and h1n > 0:
        evals.append(_ev(t_out, "title_policy_violation", profile,
                         expected="no Markdown H1", observed="%d H1 heading(s)" % h1n,
                         evidence="profile title_policy.markdown_h1=prohibited", **tbase_for("title_policy.markdown_h1")))
    elif h1_req == "prohibited_as_duplicate" and h1n > 0 and has_yaml:
        evals.append(_ev(t_out, "duplicate_visible_title", profile,
                         expected="exactly one visible title source (the YAML title)",
                         observed="yaml_title + %d Markdown H1 heading(s): %s" % (h1n, t.get("markdown_h1_labels")),
                         evidence="profile title_policy.markdown_h1=prohibited_as_duplicate and both sources are present",
                         **tbase_for("title_policy.duplicate_visible_title")))
    else:
        evals.append(_ev("conforms", None, profile, observed="%d H1" % h1n, expected=h1_req,
                         **tbase_for("title_policy.markdown_h1")))

    combos = tp.get("permitted_title_source_combinations")
    if combos:
        actual = sorted(t.get("visible_title_sources") or [])
        if not any(sorted(c) == actual for c in combos):
            evals.append(_ev(t_out, "title_policy_violation", profile,
                             expected="one of the permitted title-source combinations %s" % combos,
                             observed=actual,
                             evidence="observed visible title sources are not a permitted combination",
                             **tbase_for("title_policy.permitted_title_source_combinations")))

    # ---- roles ---------------------------------------------------------------------------------
    order_policy = profile.get("order_policy", "advisory")
    present_order = []
    for role in _roles(profile):
        rid = role.get("role_id")
        posture, downgrade = effective_posture(profile, role, vid, grounded_control_refs, profile_decisions)
        matches = [b for b in bindings if b.get("normalized_role") == rid]
        decision = _decision_for_role(profile, rid)
        base = {"role_id": rid, "artifact": rel, "variant": vid, "declared_applicability": role_applicability(role, vid),
                "effective_applicability": posture}
        if downgrade:
            base["posture_downgrade_reason"] = downgrade
        if decision:
            base["related_decision"] = decision.get("decision_id")

        if not matches:
            if rid in ambiguous_roles:
                # a heading on this page may BE this role; the engine will not report it absent
                evals.append(_ev("insufficient_evidence", "ambiguous_role_match", profile,
                                 expected="role %s" % rid, observed="an ambiguous heading may be this role",
                                 candidate_of=[a["heading"] for a in ambiguities if rid in a["candidate_roles"]],
                                 evidence="this role is one of several a heading on the page matches; it is "
                                          "NOT reported absent while the ambiguity is unresolved", **base))
                continue
            exc = _excusing_exception(exceptions, rid)
            if exc:
                # An exception may not SILENTLY excuse an expectation that is genuinely blocking here.
                # When the role's effective posture is a grounded `required`, the excuse becomes a human
                # decision (recorded, question-bearing) rather than a no-change — otherwise a profile could
                # waive a department-grounded requirement by writing an exception into its own file.
                if posture == "required" and not exc.get("requires_human_confirmation"):
                    evals.append(_ev("human_decision_needed", "unresolved_profile_decision", profile,
                                     expected="role %s (grounded required)" % rid, observed="absent",
                                     exception_id=exc.get("exception_id"),
                                     exception_rationale=exc.get("rationale"),
                                     evidence="a permitted exception claims to excuse a GROUNDED required "
                                              "expectation without requiring human confirmation; the excuse "
                                              "is surfaced for a human rather than applied silently", **base))
                    continue
                applied_exceptions.append(exc.get("exception_id"))
                evals.append(_ev("intentional_exception", None, profile, expected="role %s" % rid,
                                 observed="absent", exception_id=exc.get("exception_id"),
                                 exception_rationale=exc.get("rationale"),
                                 requires_human_confirmation=bool(exc.get("requires_human_confirmation")),
                                 evidence="absence is a permitted, documented exception for variant %r" % vid, **base))
                continue
            if posture == "not_applicable":
                evals.append(_ev("not_applicable", None, profile, expected="role %s" % rid, observed="absent",
                                 evidence="the role does not apply to variant %r" % vid, **base))
            elif posture == "optional":
                evals.append(_ev("conforms", None, profile, expected="role %s (optional)" % rid, observed="absent",
                                 evidence="an optional role's absence is not a difference", **base))
            elif posture == "topic_dependent":
                evals.append(_ev("not_applicable", None, profile, expected="role %s (topic-dependent)" % rid,
                                 observed="absent",
                                 evidence="topic-dependent role; no topic condition asserted it for this page", **base))
            elif posture == "required":
                evals.append(_ev("probable_inconsistency", "missing_required_role", profile,
                                 expected="role %s present as an H%s section" % (rid, role.get("expected_level")),
                                 observed="absent",
                                 evidence="a grounded required family role is absent from this page", **base))
            elif decision:
                evals.append(_ev("human_decision_needed", "unresolved_profile_decision", profile,
                                 expected="role %s (posture pending a human decision)" % rid, observed="absent",
                                 evidence="absence is NOT reported as a failure while decision %s is open"
                                          % decision.get("decision_id"), **base))
            else:
                evals.append(_ev("advisory_difference", "missing_advisory_role", profile,
                                 expected="role %s (advisory)" % rid, observed="absent",
                                 evidence="an advisory family role is absent; recorded, never blocking", **base))
            continue

        card = role.get("cardinality") or {}
        cmax = card.get("max", 1)
        if cmax is not None and len(matches) > int(cmax):
            evals.append(_ev("probable_inconsistency", "cardinality_violation", profile,
                             expected="at most %s occurrence(s) of role %s" % (cmax, rid),
                             observed="%d occurrences at orders %s" % (len(matches), [m["location"]["order"] for m in matches]),
                             evidence="the role appears more often than the profile permits", **base))

        m = matches[0]
        present_order.append((role.get("order_index"), m["location"]["order"], rid))

        exp_level = role.get("expected_level")
        if exp_level is not None and int(m["level"]) != int(exp_level):
            kind_outcome = "probable_inconsistency" if posture == "required" else "advisory_difference"
            evals.append(_ev(kind_outcome, "heading_level_mismatch", profile,
                             expected="H%s" % exp_level, observed="H%s" % m["level"],
                             evidence="the role is present but at a different heading level", **base))

        if m["matched_via"] == "anchor":
            evals.append(_ev("advisory_difference", "anchor_only_match", profile,
                             expected="an accepted label for role %s" % rid, observed=m["observed_label"],
                             evidence="the role was recognized by its governed anchor %r; the visible label matches "
                                      "no accepted alias" % m.get("anchor"), **base))
            continue

        pref = role.get("preferred_label")
        policy = role.get("label_policy", "preferred_enforced")
        if pref and policy == "preferred_enforced" and m["observed_label"] != pref:
            evals.append(_ev("probable_inconsistency", "preferred_label_difference", profile,
                             expected=pref, observed=m["observed_label"], matched_alias=m.get("matched_alias"),
                             match_mode=m.get("match_mode"),
                             evidence="the semantic role IS present (matched alias %r under mode %r); only the "
                                      "displayed label differs from the family's preferred label"
                                      % (m.get("matched_alias"), m.get("match_mode")), **base))
        else:
            evals.append(_ev("conforms", None, profile, expected=pref or rid, observed=m["observed_label"],
                             match_mode=m.get("match_mode"), matched_alias=m.get("matched_alias"),
                             evidence="role present and its label is accepted by the family profile", **base))

    # ---- role order -----------------------------------------------------------------------------
    ordered = [x for x in present_order if x[0] is not None]
    ordered_by_profile = sorted(ordered, key=lambda x: x[0])
    if order_policy != "none" and ordered:
        observed_seq = [x[2] for x in sorted(ordered, key=lambda x: x[1])]
        expected_seq = [x[2] for x in ordered_by_profile]
        if observed_seq != expected_seq:
            out = "probable_inconsistency" if order_policy == "strict_relative" else "advisory_difference"
            evals.append(_ev(out, "role_order_violation", profile, role_id=None, artifact=rel, variant=vid,
                             expected=expected_seq, observed=observed_seq,
                             evidence="the roles present appear in a different relative order than the profile declares"))
        else:
            evals.append(_ev("conforms", None, profile, expectation="role order", artifact=rel, variant=vid,
                             observed=observed_seq, expected=expected_seq))

    # ---- unmatched headings ----------------------------------------------------------------------
    allows_extra = any(e.get("allows_unmatched_headings") for e in exceptions)
    for b in bindings:
        if b.get("normalized_role") is not None or b.get("confidence") == "ambiguous":
            continue
        if allows_extra:
            exc = next(e for e in exceptions if e.get("allows_unmatched_headings"))
            applied_exceptions.append(exc.get("exception_id"))
            evals.append(_ev("intentional_exception", None, profile, role_id=None, artifact=rel, variant=vid,
                             expected="a declared family role", observed=b["observed_label"],
                             exception_id=exc.get("exception_id"), exception_rationale=exc.get("rationale"),
                             evidence="variant %r permits additional, unlisted sections" % vid))
        else:
            evals.append(_ev("advisory_difference", "unmatched_heading", profile, role_id=None, artifact=rel,
                             variant=vid, expected="a declared family role", observed=b["observed_label"],
                             evidence="the heading matches no declared role; recorded, never blocking"))

    # ---- ambiguity --------------------------------------------------------------------------------
    for amb in ambiguities:
        evals.append(_ev("insufficient_evidence", "ambiguous_role_match", profile, role_id=None, artifact=rel,
                         variant=vid, expected="a single semantic role", observed=amb["heading"],
                         candidate_roles=amb["candidate_roles"],
                         evidence="the heading matches %s declared roles; the engine will not choose one — a human "
                                  "or a profile fix must disambiguate" % len(amb["candidate_roles"])))

    # ---- optional / topic-dependent patterns ------------------------------------------------------
    feats = observation.get("features") or {}
    for pat in (profile.get("optional_patterns") or []):
        pid = pat.get("pattern_id")
        posture = pat.get("posture", "advisory")
        d = _decision_for_pattern(profile, pid)
        # A verified human decision that ANSWERED the open decision retires it: the recorded posture
        # replaces the conservative one, and the pattern stops being reported as awaiting a human. A
        # decision that answered nothing here leaves the profile's declared posture alone — it grounds
        # and answers, it does not invent.
        p_decided, p_why = decided_posture(profile, profile_decisions, pattern=pat)
        if d and str(d.get("decision_id")) in answered_decision_ids(profile_decisions):
            if p_decided:
                # An optional PATTERN may never be `required` — the contract permits only advisory or
                # topic_dependent, and the engine caps it here rather than letting one scope decision
                # (which may legitimately cover a role AND some patterns) promote a pattern past its
                # declared ceiling. The clamp is disclosed, not silent.
                if p_decided == "required":
                    base_clamp = ("a human profile decision recorded `required` for this scope; an optional "
                                  "pattern is capped at advisory, so it is evaluated at advisory posture")
                    posture, p_why = "advisory", base_clamp
                else:
                    posture = p_decided
            d = None
        else:
            p_decided = None
        scope_ok = (not pat.get("applies_to_variants")) or vid in (pat.get("applies_to_variants") or [])
        base = {"pattern_id": pid, "artifact": rel, "variant": vid, "effective_applicability": posture}
        if p_decided:
            base["posture_decided_by"] = p_why
        if d:
            base["related_decision"] = d.get("decision_id")
        if not scope_ok:
            evals.append(_ev("not_applicable", None, profile, expected="pattern %s" % pid,
                             observed="out of variant scope", evidence="pattern is scoped to other variants", **base))
            continue
        present = _pattern_present(pat, feats, observation)
        if present:
            evals.append(_ev("conforms", None, profile, expected="pattern %s" % pid, observed="present",
                             evidence="the common family pattern is present", **base))
        elif posture == "topic_dependent":
            evals.append(_ev("not_applicable", None, profile, expected="pattern %s (topic-dependent)" % pid,
                             observed="absent", evidence="topic-dependent pattern; not expected on this page", **base))
        elif d:
            evals.append(_ev("human_decision_needed", "unresolved_profile_decision", profile,
                             expected="pattern %s" % pid, observed="absent",
                             evidence="absence is NOT a failure while decision %s is open" % d.get("decision_id"), **base))
        else:
            evals.append(_ev("advisory_difference", "missing_optional_pattern", profile,
                             expected="pattern %s (advisory)" % pid, observed="absent",
                             evidence="a common but non-required family pattern is absent; never blocking", **base))

    return {"artifact": rel, "variant": variant, "role_bindings": bindings, "evaluations": evals,
            "ambiguities": ambiguities, "applied_exceptions": sorted(set(applied_exceptions))}


def _pattern_present(pat, feats, observation):
    kind, value = pat.get("kind"), pat.get("value")
    if kind == "callout_class":
        return int((feats.get("callout_classes") or {}).get(value, 0)) > 0
    if kind == "internal_link":
        return any(str(value) in str(l) for l in (feats.get("internal_links") or []))
    if kind == "code_block":
        return int(feats.get("code_block_count") or 0) > 0
    if kind == "table":
        return int(feats.get("table_count") or 0) > 0
    if kind == "figure":
        return int(feats.get("figure_count") or 0) > 0
    if kind == "front_matter_field":
        return value in (observation.get("front_matter_fields") or [])
    raise ProfileEvalError("unknown optional-pattern kind %r" % kind)


# ============================ stable finding identity ==========================================
def finding_identity(tool_family, analyzer_id, profile_ref, mismatch_kind, artifact, role_or_pattern):
    """A content-independent, deterministic finding id.

    Derived from WHAT the expectation is and WHERE it lives — never from the observed text, a hash, a run
    id, a timestamp, or an ordinal. Re-inspecting unchanged material therefore reproduces the SAME id (so a
    resumed session refines rather than duplicates), while a genuinely different expectation or location
    gets a different one. The profile VERSION is deliberately excluded so a profile patch does not churn
    every open finding's identity; version drift is reported as evidence instead.
    """
    payload = json.dumps([tool_family, analyzer_id, profile_ref, mismatch_kind,
                          str(artifact or ""), str(role_or_pattern or "")],
                         sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return "FC-%s-%s" % (mismatch_kind.replace("_", "")[:10], sha256_bytes(payload.encode("utf-8"))[:12])


def recover_finding_subject(finding_id, tool_family, analyzer_id, profile, artifact):
    """Recover WHICH expectation and mismatch kind a finding id was derived from, or None.

    `finding_identity` is a deterministic function of a small, fully enumerable domain: the expectations
    this profile declares crossed with the engine's own mismatch kinds. So a finding raised before findings
    carried typed subject fields is not guesswork to recover — it is a search over that domain for the
    unique pre-image, using the identity function itself as the authority. If two candidates collide, or
    none matches, this returns None and the caller must fail closed rather than pick one.
    """
    candidates = []
    for r in _roles(profile):
        if r.get("role_id"):
            candidates.append(str(r["role_id"]))
    for p in (profile.get("optional_patterns") or []):
        if p.get("pattern_id"):
            candidates.append(str(p["pattern_id"]))
    for d in (profile.get("unresolved_decisions") or []):
        if d.get("decision_id"):
            candidates.append(str(d["decision_id"]))
    # the named non-role expectations the title policy produces
    for suffix in ("yaml_title", "markdown_h1", "duplicate_visible_title", "combination"):
        candidates.append("title_policy.%s" % suffix)
    hits = []
    for kind in MISMATCH_KINDS:
        for key in candidates:
            if finding_identity(tool_family, analyzer_id, profile_id(profile), kind, artifact, key) == finding_id:
                hits.append((key, kind))
    if len(hits) != 1:
        return None
    return {"expectation_ref": hits[0][0], "mismatch_kind": hits[0][1]}


def family_specific_tokens(path=None):
    """Executable evidence that the EVALUATOR is course-agnostic (see polish_page_anatomy)."""
    return pa.family_specific_tokens(path or os.path.abspath(__file__))
