#!/usr/bin/env python3
"""check:instructor_guide_profile — read-only STRUCTURAL + AUTHORITY-SAFETY check of an instructor guide
profile (`template_kind: instructor_guide_profile`), per docs/instructor-guide-model.md.

A profile is keyed by artifact type + granularity + surface + audience (model §8) and declares four things a
guide is assembled from: the CLOSED register vocabulary, the CLOSED teaching/presentation control sets, the
CLOSED assessment metadata projection, and the structural roles. The central invariant is REGISTER
ATTRIBUTION: every role carries exactly ONE register (total and exclusive), and a role drawing on more than
one declares `mixed` and NAMES its contributors, so `mixed` is a declared shape and never an unlabelled blur.

This checker REUSES the runtime guards rather than re-implementing them: authority-safety comes from
`polish_profile_eval.profile_authority_escalations` (so the static and runtime halves cannot drift), the
private-path predicate from `polish_page_anatomy.is_private_path`, and the private-field lexicon from the
shared boundary core `_boundary_terms.PRIVATE_FIELDS`. It also enforces that a `proposed` LIFECYCLE profile carries no
selection (so it can never be silently treated as active), that an `active` profile names an external human
selection, and that every section-variable slot is declared value-free.

Evidence, not certification. It certifies no pedagogy, no correctness, no pacing, and no release readiness.
Exit 0 = clean. Writes nothing. With no args it validates every instructor-guide profile under
template_profiles/.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_page_anatomy as pa  # noqa: E402
import polish_profile_eval as pev  # noqa: E402
from _boundary_terms import PRIVATE_FIELDS  # noqa: E402

TEMPLATE_KIND = "instructor_guide_profile"
LIFECYCLES = ("proposed", "active", "deprecated")
PROTECTED = {"boundary", "release", "correctness", "source", "security"}

# --- the CLOSED vocabularies (model §§3,5,7). A ninth member is a WIDER CLAIM and belongs in
# policy:instructor_guide before it belongs in a profile, so an out-of-set id is refused here. ---
REGISTERS = ("derived", "selected", "guide_suggestion", "common", "section_variable", "mixed")
ATTRIBUTABLE = ("derived", "selected", "guide_suggestion", "common", "section_variable")  # `mixed` is a container
# A register's instructor-facing DISPLAY LABEL is part of the control, not decoration. `common` must not
# render as the bare word "common" (which reads as a shared teaching default) when it means a sealed-syllabus
# commitment a colleague cannot decline; `guide_suggestion` must say DRAFT/UNREVIEWED at the point of use.
LABEL_MUST_CONTAIN = {"common": ("commitment",), "guide_suggestion": ("draft", "unreview")}
GRANULARITIES = ("one_meeting", "one_week")
# `course_version_instructor` (added 2026-07-28) is the SECTION-NEUTRAL audience: any instructor teaching a
# given course version, not one named colleague holding one named section. It is a THIRD audience rather than a
# relabelling of `co_instructor`, because the two differ in exactly the way the section-variable rule turns on:
# a co_instructor guide is prepared FROM one section FOR another and therefore MUST name the recipient's empty
# slots, while a course-version guide belongs to no section at all and must carry no section slot to fill.
AUDIENCES = ("self", "co_instructor", "course_version_instructor")
# The audience that FORBIDS the recipient-slot block rather than requiring it. Stated as its own constant so
# the two rules read as one decision with two branches, never as an omission on one side.
SECTION_NEUTRAL_AUDIENCE = "course_version_instructor"
APPLICABILITIES = ("required", "advisory", "conditional", "not_applicable")
TEACHING_CONTROL_IDS = ("interaction_model", "class_time_stance", "meeting_emphasis", "named_confusion",
                        "scope_boundary", "fallback_depth", "site_role")
PRESENTATION_CONTROL_IDS = ("granularity", "audience", "output_extent", "role_set", "register_legend")
PROJECTION_FIELDS = ("assessment_ref", "manifest_path", "assessment_type", "slot", "week",
                     "declared_minutes", "declared_band", "companion_exists", "workflow_status")
# A teaching choice has one of two rhythms, and they are not interchangeable. A `term` control is chosen once
# and holds; a `meeting` control is chosen per meeting and may NEVER be carried forward from a sibling
# meeting or a previous term — reusing one silently would be the harness inventing a teaching decision.
SELECTION_SCOPES = ("term", "meeting")

REQUIRED_INHERITED = ("control:boundary_public_private_lms", "control:release_human_authority",
                      "policy:instructor_guide")
ROLE_FIELDS = ("role_id", "preferred_label", "register", "applicability", "order_index",
               "claim_ceiling", "non_claim")
SECTION_VARIABLE_ROLE = "section_variables"
# A required role means one of two DIFFERENT things, and a single `applicability` field carried both
# until this was split out. `content` = the slot must appear AND its content has standing. `presence` =
# the slot must appear, and drafted content may fill it WITHOUT being endorsed. Any required role that
# can be filled by `guide_suggestion` must declare `presence` explicitly, so the weaker meaning is a
# stated claim rather than something a reader has to infer from prose.
REQUIRED_KINDS = ("content", "presence")
# The axis a role repeats along in an assembled guide. `guide` (the default) appears once; `meeting` is
# instantiated once per scheduled meeting a WEEK guide covers.
ROLE_SCOPES = ("guide", "meeting")
RENDER_AS = ("list", "prose")

# A guide PREPARES evidence for a human's teaching decision. These field names would make it a verdict about
# teaching, pacing, or a colleague, which no profile may assert (model §10).
FORBIDDEN_OVERCLAIM = ("certified_effective", "pedagogy_verdict", "teaching_quality", "is_effective",
                       "guaranteed_minutes", "will_fit", "fits_the_period", "recommended_for_instructor",
                       "instructor_must", "completeness_certified",
                       # a rendered extent nothing in this repository can measure, asserted as measured
                       "rendered_pages_verified", "extent_verified", "measured_extent",
                       # a draft asserting it is anything but a draft
                       "guide_suggestion_approved", "draft_endorsed", "reviewed_by_harness")
# The v0.1.0 source-line gate. A source-line count measures what nobody experiences and is defeated by
# reflowing prose; compactness is now a PREFERRED RENDERED target and source length is advisory guidance.
RETIRED_LENGTH_KEYS = ("length_ceiling", "max_body_lines")
# Activation is an EXTERNAL human selection; a profile may never record its own (model §8, contract §lifecycle).
FORBIDDEN_SELF_SELECTION = ("activated", "is_active", "selected_for_instructor", "confirmed_selection",
                            "control_selection")
# A guide never carries a value for a slot that belongs to the RECEIVING instructor (model §6).
SLOT_VALUE_KEYS = ("value", "default", "example", "example_value", "current_value", "sample")


def _scan_private(node, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() in PRIVATE_FIELDS:
                hits.append(path + str(k))
            hits += _scan_private(v, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _scan_private(v, path)
    elif isinstance(node, str):
        if pa.is_private_path(node):
            hits.append("%s -> %s (private path)" % (path.rstrip("."), node))
    return hits


def _keys_hit(node, forbidden, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k) in forbidden:
                hits.append(path + str(k))
            hits += _keys_hit(v, forbidden, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _keys_hit(v, forbidden, path)
    return hits


def _tracked_path_problem(ref, label):
    """A repo-relative tracked path, no URL, no traversal, not _state, and it must exist."""
    r = str(ref or "")
    if "://" in r or r.lower().startswith(("http", "ftp")):
        return "%s %r looks like a URL — it must be a tracked repo-relative path, never fetched live" % (label, r)
    norm = r.replace("\\", "/")
    if os.path.isabs(norm) or ".." in norm.split("/"):
        return "%s must be a repo-relative path with no traversal (found %r)" % (label, r)
    if norm.split("/")[0] == "_state":
        return "%s points into _state — tracked evidence is not durable state" % label
    if not os.path.exists(os.path.join(ROOT, norm)):
        return "%s %r does not resolve to a tracked file" % (label, r)
    return None


def validate(path):
    b = os.path.basename(path)
    errs = []

    def err(msg):
        errs.append("%s: %s" % (b, msg))

    try:
        d = yaml.safe_load(open(path, encoding="utf-8"))
    except yaml.YAMLError as e:
        return ["%s: malformed YAML (%s)" % (b, str(e).splitlines()[0])]
    if not isinstance(d, dict):
        return ["%s: profile is not a mapping" % b]

    # --- identity / kind / key / lifecycle -------------------------------------------------------------
    if not d.get("id"):
        err("missing id")
    if d.get("kind") != "template_profile":
        err("kind must be template_profile (found %r)" % d.get("kind"))
    if d.get("template_kind") != TEMPLATE_KIND:
        err("template_kind must be %s (found %r)" % (TEMPLATE_KIND, d.get("template_kind")))
    for f in ("version", "surface", "title", "intended_artifact_family", "selection_evidence",
              "artifact_type", "granularity", "audience"):
        if not str(d.get(f) or "").strip():
            err("missing %s" % f)
    if d.get("surface") != "private":
        err("surface must be private — an instructor guide has no public render path (found %r)" % d.get("surface"))
    if d.get("granularity") not in GRANULARITIES:
        err("granularity must be one of %s (found %r)" % (list(GRANULARITIES), d.get("granularity")))
    aud = d.get("audience")
    if aud not in AUDIENCES:
        err("audience must be one of %s (found %r)" % (list(AUDIENCES), aud))
    life = d.get("lifecycle")
    if life not in LIFECYCLES:
        err("lifecycle must be one of %s (found %r)" % (list(LIFECYCLES), life))
    pv = d.get("provenance")
    if not (isinstance(pv, dict) and (pv.get("v3_native") or pv.get("v2_source"))):
        err("missing provenance (v2_source or v3_native)")

    # --- lifecycle / selection: a proposed profile can NEVER be silently treated as active -------------
    sdr = d.get("selection_decision_ref")
    if life == "active":
        if not str(sdr or "").strip():
            err("lifecycle is active but no selection_decision_ref — a profile is active ONLY under a "
                "recorded human teaching/presentation selection; lifecycle grounds nothing on its own")
        else:
            p = _tracked_path_problem(sdr, "selection_decision_ref")
            if p:
                err(p)
    elif life == "proposed" and str(sdr or "").strip():
        err("lifecycle is proposed but a selection_decision_ref is present — a proposed profile has not been "
            "selected; carrying a selection ref would let it be read as active")

    # --- authority safety: REUSED runtime guard, so static and runtime cannot drift --------------------
    for h in pev.profile_authority_escalations(d):
        err(h)
    dno = set(d.get("does_not_override") or [])
    if not PROTECTED.issubset(dno):
        err("does_not_override missing %s" % sorted(PROTECTED - dno))
    inh = list(d.get("inherited_controls") or [])
    for c in REQUIRED_INHERITED:
        if c not in inh:
            err("inherited_controls must include %s" % c)

    # --- overclaim / self-selection field names --------------------------------------------------------
    for h in _keys_hit(d, FORBIDDEN_OVERCLAIM):
        err("carries an overclaim field %r — a guide prepares evidence for a human's teaching decision and "
            "asserts no pedagogy, pacing, or completeness verdict" % h)
    for h in _keys_hit(d, FORBIDDEN_SELF_SELECTION):
        err("carries a self-selection field %r — selection is an EXTERNAL human record "
            "(contract:instructor_guide_control_selection); a profile never selects itself" % h)

    # --- private-content lexicon + private paths (the shared boundary core, not a second lexicon) ------
    priv = sorted(set(_scan_private(d)))
    if priv:
        err("carries private assessment content field(s)/path(s): %s" % priv)

    # --- the CLOSED register vocabulary ----------------------------------------------------------------
    declared_regs = []
    for r in (d.get("registers") or []):
        if not isinstance(r, dict) or not r.get("register_id"):
            err("registers entry missing register_id")
            continue
        rid = r.get("register_id")
        if rid not in REGISTERS:
            err("register %r is outside the closed register vocabulary %s" % (rid, list(REGISTERS)))
        if not str(r.get("gloss") or "").strip():
            err("register %r has no gloss — an unexplained mark is noise to the colleague reading it" % rid)
        label = str(r.get("display_label") or "").strip()
        if not label:
            err("register %r has no display_label — the instructor-facing label is part of the control, and "
                "a reader who never sees it reads the register_id instead" % rid)
        else:
            need = LABEL_MUST_CONTAIN.get(rid)
            if need and not any(w in label.lower() for w in need):
                err("register %r has display_label %r, which contains none of %s. `common` must read as a "
                    "COURSE COMMITMENT (the bare word 'common' reads as a shared teaching default when it "
                    "means a sealed-syllabus commitment nobody may decline), and `guide_suggestion` must say DRAFT / "
                    "UNREVIEWED at the point of use" % (rid, label, list(need)))
        declared_regs.append(rid)
    for rid in REGISTERS:
        if rid not in declared_regs:
            err("registers omits %r — the vocabulary is closed and complete, not a subset a profile picks from" % rid)

    # --- the CLOSED control sets -----------------------------------------------------------------------
    def _controls(block, governed, label, scoped):
        seen = []
        for c in (d.get(block) or []):
            if not isinstance(c, dict) or not c.get("control_id"):
                err("%s entry missing control_id" % block)
                continue
            cid = c.get("control_id")
            if cid not in governed:
                err("%s %r is outside the closed %s set %s — a further control is a WIDER CLAIM about what "
                    "the harness may carry on a human's behalf and belongs in policy:instructor_guide first"
                    % (label, cid, label, list(governed)))
            if cid in seen:
                err("%s %r declared twice" % (label, cid))
            seen.append(cid)
            if not (c.get("option_set") or c.get("value_shape")):
                err("%s %r declares neither an option_set nor a value_shape — an unselectable control" % (label, cid))
            if scoped and c.get("selection_scope") not in SELECTION_SCOPES:
                err("%s %r has selection_scope %r, outside %s — a control whose rhythm is undeclared can be "
                    "carried forward from a sibling meeting, which is the harness inventing a teaching decision"
                    % (label, cid, c.get("selection_scope"), list(SELECTION_SCOPES)))
        for cid in governed:
            if cid not in seen:
                err("%s omits %r — the set is closed and complete" % (block, cid))
        return seen

    _controls("teaching_controls", TEACHING_CONTROL_IDS, "teaching control", True)
    _controls("presentation_controls", PRESENTATION_CONTROL_IDS, "presentation control", False)

    # --- the CLOSED assessment metadata projection (bind, do not absorb) --------------------------------
    proj = d.get("assessment_projection")
    if not isinstance(proj, dict):
        err("missing assessment_projection — a profile must declare, explicitly, what it may read from a "
            "private assessment (OPERATING_RULES §7: by path, role, and status only)")
    else:
        fields = []
        for f in (proj.get("projected_fields") or []):
            name = f.get("field") if isinstance(f, dict) else f
            if name not in PROJECTION_FIELDS:
                err("assessment_projection field %r is outside the closed projection %s — widening it is a "
                    "wider claim about what may be carried out of a private artifact" % (name, list(PROJECTION_FIELDS)))
            fields.append(name)
        if not fields:
            err("assessment_projection declares no projected_fields")
        if not proj.get("excluded_and_why"):
            err("assessment_projection has no excluded_and_why — an exclusion that is not recorded is a "
                "silent omission, and the manifest prose case is exactly the one that must be stated")
        # A field declared but not obtainable must SAY SO. Otherwise the field name makes an unavailable
        # datum look structured, and the guide's most likely next move is to lift it out of prose.
        unavailable = [f.get("field") for f in (proj.get("projected_fields") or [])
                       if isinstance(f, dict) and f.get("availability") == "requires_structured_source"]
        if unavailable and not str(proj.get("availability_note") or "").strip():
            err("assessment_projection marks %s as requiring a structured source but carries no "
                "availability_note — a projected field that cannot be obtained must say so, or a guide will "
                "fill it from prose the projection excludes" % sorted(unavailable))
        for f in ("claim_ceiling", "non_claim"):
            if not str(proj.get(f) or "").strip():
                err("assessment_projection missing %s" % f)

    # --- the named, mandatory-EMPTY recipient slots ----------------------------------------------------
    svs = d.get("section_variable_slots")
    if aud == "co_instructor" and not isinstance(svs, dict):
        err("audience is co_instructor but no section_variable_slots block — a recipient who never sees the "
            "slot never learns the field was theirs to fill")
    # The other branch of the same decision. A SECTION-NEUTRAL guide belongs to no section, so there is no
    # recipient whose slot could be left empty: a named-and-empty slot there would invite an instructor to
    # write a section fact into a document written for every section, which is the section-variable rule's own
    # failure mode arriving from the opposite direction.
    if aud == SECTION_NEUTRAL_AUDIENCE and svs is not None:
        err("audience is %s but the profile declares section_variable_slots — a section-neutral guide has no "
            "receiving section, so a named recipient slot has nobody to belong to" % SECTION_NEUTRAL_AUDIENCE)
    if isinstance(svs, dict):
        if svs.get("value_policy") != "must_be_empty":
            err("section_variable_slots.value_policy must be must_be_empty (found %r)" % svs.get("value_policy"))
        if svs.get("belongs_to") != "receiving_instructor":
            err("section_variable_slots.belongs_to must be receiving_instructor (found %r)" % svs.get("belongs_to"))
        ids = svs.get("slot_ids") or []
        if not ids:
            err("section_variable_slots declares no slot_ids")
        for s in ids:
            if not isinstance(s, str):
                err("section_variable_slots.slot_ids must be bare ids carrying no value (found %r) — a slot "
                    "that ships with a value is the producing section's fact inside the recipient's document" % (s,))
        for h in _keys_hit(svs, SLOT_VALUE_KEYS):
            err("section_variable_slots carries %r — a slot is named and left empty; a default or example "
                "value is copied forward exactly as reliably as a real one" % h)

    # --- the structural roles: register attribution is TOTAL and EXCLUSIVE -----------------------------
    roles = d.get("roles") or []
    if not roles:
        err("profile declares no roles")
    seen_ids, seen_order = [], []
    for r in roles:
        if not isinstance(r, dict):
            err("roles entry is not a mapping")
            continue
        rid = r.get("role_id") or "<no role_id>"
        for f in ROLE_FIELDS:
            if r.get(f) is None or (isinstance(r.get(f), str) and not r.get(f).strip()):
                err("role %s missing %s" % (rid, f))
        if rid in seen_ids:
            err("role %s declared twice" % rid)
        seen_ids.append(rid)
        oi = r.get("order_index")
        if oi in seen_order:
            err("role %s repeats order_index %r — a guide's role order must be total" % (rid, oi))
        seen_order.append(oi)

        reg = r.get("register")
        if reg not in REGISTERS:
            err("role %s has register %r, outside the closed vocabulary %s — attribution is TOTAL: a role "
                "with no register is a structural error, never a default" % (rid, reg, list(REGISTERS)))
        contrib = r.get("contributing_registers")
        if reg == "mixed":
            if not isinstance(contrib, list) or len(contrib) < 2:
                err("role %s declares register mixed but names fewer than two contributing_registers — "
                    "`mixed` is a CONTAINER declaration, never an unlabelled blur" % rid)
            else:
                for c in contrib:
                    if c not in ATTRIBUTABLE:
                        err("role %s contributing_registers carries %r; contributors must be attributable "
                            "registers %s (a mixed role may not contribute to itself)" % (rid, c, list(ATTRIBUTABLE)))
            # `mixed` is a container, and a container that does not oblige per-claim marks is a blur with a
            # label on it. The DECLARATION is checkable here; enforcing it against a rendered guide is an
            # implementation-tranche obligation and is not claimed by this checker.
            if r.get("child_claim_attribution") != "required":
                err("role %s is mixed but does not declare child_claim_attribution: required — a mixed role "
                    "must expose SEPARATELY ATTRIBUTED CHILD CLAIMS, or it obscures the attribution the whole "
                    "model exists to make legible" % rid)
        elif contrib:
            err("role %s names contributing_registers but its register is %r, not mixed — attribution is "
                "EXCLUSIVE: a role carries one register or declares itself mixed" % (rid, reg))

        app = r.get("applicability")
        if app not in APPLICABILITIES:
            err("role %s has applicability %r, outside %s" % (rid, app, list(APPLICABILITIES)))
        # A role whose OWN register is guide_suggestion may never be required: drafted filler is not
        # structurally obligatory, full stop.
        if reg == "guide_suggestion" and app == "required":
            err("role %s carries register `guide_suggestion` and applicability `required` — drafted, unreviewed filler "
                "may never be structurally obligatory; a guide_suggestion role is advisory or conditional" % rid)
        # The MIXED route is the one a one-word edit would otherwise slip through: `register: mixed` over
        # [.., guide_suggestion] with applicability required reaches the same place without tripping the
        # predicate above. It is LEGITIMATE — a slot may be required while its content is drafted — but
        # only when the profile SAYS SO, so the weaker meaning is declared and not merely intended.
        drafted_contrib = reg == "mixed" and isinstance(contrib, list) and "guide_suggestion" in contrib
        rk = r.get("required_kind")
        if rk is not None and rk not in REQUIRED_KINDS:
            err("role %s has required_kind %r, outside %s" % (rid, rk, list(REQUIRED_KINDS)))
        if app == "required" and drafted_contrib and rk != "presence":
            err("role %s is required and can be filled by a `guide_suggestion` child, but does not declare "
                "required_kind: presence — requiring a slot that drafted content may fill obliges the guide "
                "to CARRY something, never anybody to have CHECKED it, and that weaker claim must be "
                "declared rather than left to prose a checker cannot read" % rid)
        if rk == "presence" and not drafted_contrib:
            err("role %s declares required_kind: presence but no `guide_suggestion` contributor — the weaker "
                "claim exists only for slots drafted content may fill, and asserting it elsewhere quietly "
                "lowers a role that should carry full standing" % rid)
        if app == "conditional" and not str(r.get("condition") or "").strip():
            err("role %s is conditional but states no condition — an unstated condition is a role that is "
                "present or absent for no recorded reason" % rid)
        if app == "required" and not isinstance(r.get("authority_basis"), dict):
            err("role %s is required but carries no authority_basis — a required role is grounded in an "
                "inherited control the run pins or an active human-selected profile, never in the profile "
                "asserting it" % rid)
        ab = r.get("authority_basis")
        if isinstance(ab, dict) and ab.get("kind") == "inherited_control":
            if ab.get("ref") not in inh:
                err("role %s cites inherited control %r that this profile does not inherit"
                    % (rid, ab.get("ref")))
        if reg == "derived" and not str(r.get("source_basis") or "").strip():
            err("role %s is derived but names no source_basis — a derivation states the artifact it was "
                "read from, or it is not a derivation" % rid)
        if reg == "selected" and r.get("control_ref") not in TEACHING_CONTROL_IDS:
            err("role %s is selected but its control_ref %r is not a governed teaching control %s — a "
                "selected role is carried by a recorded human selection, never inferred"
                % (rid, r.get("control_ref"), list(TEACHING_CONTROL_IDS)))
        # A role's SCOPE is the axis a guide repeats it along. `guide` roles appear once; `meeting` roles are
        # instantiated once per scheduled meeting the guide covers. Declared rather than inferred, because a
        # role silently repeated is a role a reader cannot tell apart from three separate roles.
        rsc = r.get("scope")
        if rsc is not None and rsc not in ROLE_SCOPES:
            err("role %s has scope %r, outside %s" % (rid, rsc, list(ROLE_SCOPES)))
        if rsc == "meeting" and d.get("granularity") != "one_week":
            err("role %s declares scope `meeting` but the profile's granularity is %r — a per-meeting role "
                "repeats along an axis a one-meeting guide does not have" % (rid, d.get("granularity")))

        # `render_as` is optional, but when supplied it is executable presentation grammar rather than
        # decorative prose. Rejecting an unknown value keeps a selected profile from silently falling back to
        # a hard-coded layout in one renderer but not the other.
        if r.get("render_as") is not None and r.get("render_as") not in RENDER_AS:
            err("role %s has render_as %r, outside %s â€” a selected profile may choose only a supported "
                "list/prose presentation grammar" % (rid, r.get("render_as"), list(RENDER_AS)))

    if aud == "co_instructor" and SECTION_VARIABLE_ROLE not in seen_ids:
        err("audience is co_instructor but no %s role — the recipient's slots must appear in the guide "
            "itself, not only in the profile" % SECTION_VARIABLE_ROLE)
    if aud == SECTION_NEUTRAL_AUDIENCE and SECTION_VARIABLE_ROLE in seen_ids:
        err("audience is %s but the profile declares a %s role — a section-neutral guide names no section's "
            "fields" % (SECTION_NEUTRAL_AUDIENCE, SECTION_VARIABLE_ROLE))

    # --- the meeting axis a WEEK guide repeats its per-meeting roles along ------------------------------
    ms = d.get("meeting_scopes")
    if d.get("granularity") == "one_week":
        if not isinstance(ms, list) or not ms:
            err("granularity is one_week but the profile declares no meeting_scopes — a week guide that does "
                "not say which meetings it covers cannot report a missing one, and slot coverage is OBSERVED "
                "PER MEETING rather than filled in from the modal week")
        else:
            ids = [m.get("scope_id") if isinstance(m, dict) else m for m in ms]
            if len(set(ids)) != len(ids):
                err("meeting_scopes repeats a scope_id %r — the meeting axis must be total" % ids)
            for m in ms:
                if not isinstance(m, dict) or not str(m.get("scope_id") or "").strip():
                    err("meeting_scopes entry declares no scope_id (found %r)" % (m,))
                elif not str(m.get("preferred_label") or "").strip():
                    err("meeting scope %r declares no preferred_label" % m.get("scope_id"))
        if not any(str(r.get("scope") or "") == "meeting" for r in roles if isinstance(r, dict)):
            err("granularity is one_week but no role declares scope `meeting` — a week guide with no "
                "per-meeting role is a week summary, not a set of teaching pages")
    elif ms is not None:
        err("meeting_scopes is declared but granularity is %r — the meeting axis exists only for a week guide"
            % d.get("granularity"))

    # --- the PREFERRED RENDERED extent (replaces the v0.1.0 source-line gate) ---------------------------
    # What is checkable is that a target and its basis are DECLARED. Whether any guide MEETS the target is not
    # checkable here and is not claimed: nothing in this repository renders anything.
    oe = d.get("output_extent")
    if not isinstance(oe, dict):
        err("missing output_extent — compactness is a declared PREFERRED RENDERED target (what a colleague "
            "holds), not a house style and not a source-line gate")
    else:
        for f in ("preferred_rendered_target", "counting_basis", "enforcement_reality"):
            if not str(oe.get(f) or "").strip():
                err("output_extent missing %s" % f)
        if oe.get("source_length_posture") != "advisory_guidance_never_a_gate":
            err("output_extent.source_length_posture must be advisory_guidance_never_a_gate (found %r) — a "
                "source-line count measures what nobody experiences and is defeated by reflowing prose"
                % oe.get("source_length_posture"))
    for h in _keys_hit(d, RETIRED_LENGTH_KEYS):
        err("carries the retired source-line gate %r — compactness is a rendered target and source length is "
            "advisory guidance; no finding may be raised for a line count" % h)

    # --- the non-claims a guide must carry -------------------------------------------------------------
    nc = " ".join(str(x) for x in (d.get("non_claims") or []))
    if not nc.strip():
        err("missing non_claims")
    else:
        low = nc.lower()
        if not ("fit" in low and ("time" in low or "band" in low or "minute" in low)):
            err("non_claims does not disclaim that the meeting will FIT THE TIME — a declared band is what a "
                "manifest declares, and reporting it is not predicting it")
        if "adopt" not in low:
            err("non_claims does not disclaim that another instructor should ADOPT any of it — a guide is a "
                "proposal between colleagues, never an instruction")

    if not str(d.get("limitations") or "").strip():
        err("missing limitations")
    return errs


def _profiles():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "template_profiles", "**", "*.yml"), recursive=True)):
        try:
            d = yaml.safe_load(open(p, encoding="utf-8"))
        except yaml.YAMLError:
            continue
        if isinstance(d, dict) and d.get("template_kind") == TEMPLATE_KIND:
            out.append(p)
    return out


def self_test():
    errs = []
    canon = _profiles()
    if not canon:
        errs.append("self-test found no canonical instructor-guide profiles")
    for p in canon:
        e = validate(p)
        if e:
            errs.append("clean instructor-guide profile rejected: %s" % e)
    bad = sorted(glob.glob(os.path.join(ROOT, "examples", "instructor_guide_profile_fixtures", "*.bad.yml")))
    if not bad:
        errs.append("self-test found no instructor-guide-profile bad fixtures")
    for p in bad:
        b = os.path.basename(p)
        found = validate(p)
        if not found:
            errs.append("bad instructor-guide-profile fixture %s was NOT rejected" % b)
            continue
        # "It was rejected" is weaker evidence than "it was rejected for the reason it exists to prove".
        # A fixture that starts failing for some OTHER reason is a checker that drifted, and without this
        # the self-test would stay green through exactly that drift.
        try:
            d = yaml.safe_load(open(p, encoding="utf-8")) or {}
        except yaml.YAMLError:
            d = {}
        want = str(d.get("expect_error_contains") or "").strip()
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains — a fixture that does not say "
                        "WHICH defect it proves cannot detect a checker that drifted" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s was rejected, but for the wrong reason: expected an error containing "
                        "%r; got %r" % (b, want, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profile")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif a.profile:
        errs += validate(a.profile)
    else:
        for p in _profiles():
            errs += validate(p)
    print("check:instructor_guide_profile")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
