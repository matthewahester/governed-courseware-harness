#!/usr/bin/env python3
"""check:weekly_instructor_guide_profile — the authoritative document-shape record.

CANDIDATE checker of the Weekly Instructor Guide kernel v0.1 (corrective mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-002). Validates one weekly_instructor_guide_profile record
(contract:weekly_instructor_guide_profile): its exact identity block, the closed register /
teaching-control / decision-kind / condition vocabularies, the presentation block (including the
governed footer text and the unresolved-question lead), the schedule-derived meeting axis, the
closed synthetic-only assessment-projection reference, and the closed role set whose labels, order,
multiplicity, applicability, presentation policies, register constraints, source constraints, and
human-control constraints materially govern document validation and rendering. Evidence, not
certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pathlib  # noqa: E402
import _authoring_runtime as art  # noqa: E402  (the ONE link/junction/reparse detector)
import _boundary_terms as bt  # noqa: E402
import _weekly_teaching_guide_format as tfmt  # noqa: E402  (the second format's declarations)
import authoring_draft_grant as _adg  # noqa: E402  (the ONE byte-digest primitive)
import check_weekly_instructor_guide_instructor_input as input_check  # noqa: E402


def _is_link_like(path):
    return art._is_link_like(pathlib.Path(path))


def _file_digest(path):
    return _adg.file_digest(path)

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_profile"
TEMPLATE_KIND = "weekly_instructor_guide_profile"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")
CANONICAL_PROFILE = os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_guide.yml")
# The SECOND content format (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001): selected and active since the
# 2026-10-02 owner epoch, and read here only for its self-test. The canonical record above is the first
# format's, which this self-test still treats as canonical and every plan bound to an earlier epoch keeps.
TEACHING_PROFILE = os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_teaching_guide.yml")
# the teaching format's SECOND EDITION (0.2.0): active since the 2026-12-09 owner epoch, read here only
# for its self-test
TEACHING_PROFILE_V2 = os.path.join(ROOT, "template_profiles",
                                   "instructor_guide.weekly_teaching_guide_v2.yml")

REGISTERS = ("derived", "selected", "guide_suggestion", "common", "section_variable", "mixed")
ATTRIBUTABLE = ("derived", "selected", "guide_suggestion", "common")
LABEL_MUST_CONTAIN = {"common": ("commitment",), "guide_suggestion": ("draft", "unreview")}
# THE PROFILE IS THE CONTROL AUTHORITY (corrected V01-005). The earlier arrangement validated the
# profile AGAINST a hard-coded runtime table, which made the declaration an enforced mirror rather
# than the authority this record claims to be. What is validated here now is the declaration
# GRAMMAR — read through the one normalizer every consumer uses — plus the only thing a profile
# cannot decide for itself: whether the value shapes it names are shapes this runtime can actually
# enforce. Which controls exist, what they are scoped to, and what they type are the profile's call.
SELECTION_SCOPES = input_check.SELECTION_SCOPES
VALUE_SHAPES = tuple(sorted(input_check.VALUE_SHAPES))
# The ONE kind this runtime binds structurally: it is the kind that carries a control_ref. Every
# other kind a profile declares is the profile's own call, validated for well-formedness only.
# The control-bearing kind is whichever kind the PROFILE declares with carrier
# `control_ref`; this module no longer names one (V01-006).
KIND_RX = input_check.KIND_RX
SOURCES = ("syllabus", "schedule", "public_course", "projection", "profile")
APPLICABILITIES = ("required", "conditional", "advisory")
PRESENTATION_POLICIES = ("body_only", "body_or_record", "record_only")
UNRESOLVED_TREATMENTS = ("render_question_at_point_of_use",)
CONDITIONS = ("projection_available", "schedule_irregularity",
              "projection_places_assessment_at_meeting")
ROLE_SCOPES = ("guide", "meeting")
RENDER_AS = ("list", "prose")
PROJECTION_FIELDS = ("assessment_ref", "public_label", "family", "week", "meeting_hint",
                     "sequence", "public_learning_targets", "preparation_needs",
                     "resource_conditions")
REQUIRED_INHERITED = ("control:boundary_public_private_lms", "control:release_human_authority",
                      "policy:instructor_guide", "policy:weekly_instructor_guide")
PROTECTED = ("boundary", "release", "correctness", "source", "security")
NO_AUTHORITY_KEYS = ("write_authorization", "correctness_certification",
                     "accessibility_certification", "release_authority", "operating_authorization")
ROLE_FIELDS = ("role_id", "scope", "label", "render_as", "register", "contributing_registers",
               "child_claim_attribution", "allowed_sources", "allowed_controls",
               "allowed_decision_kinds", "applicability", "condition_id", "required_kind",
               "presentation_policy", "unresolved_treatment", "order_index", "claim_ceiling",
               "non_claim", "allows_visuals", "max_claims")
PRESENTATION_KEYS = ("body_marks", "status_banner", "drafted_point_of_use_cue",
                     "unresolved_question_lead", "title_rule", "footer_text", "notes_lines")
APPENDIX_KEYS = ("heading", "intro_text", "chooser", "disclaimer_position")
RESERVE_KEYS = ("plan_declared", "min_per_meeting", "flexible_allowed", "total_not_fixed",
                "problem_fields", "origin_literal")
# The three-layer grammar's structural obligations: these roles must exist with the stated
# applicability, and NO feedback role may exist at all (product reconciliation V01-003).
REQUIRED_GUIDE_ROLES = ("week_identity", "week_learning_goals", "week_arc",
                        "provenance_and_limits")
# The three learning authorities are DIFFERENT things and are never merged: official course
# outcomes (syllabus), this week's instructional goals (public course), and an assessment's own
# public targets (the closed projection, carried by the assessment roles).
LEARNING_AUTHORITY_ROLES = {"course_outcomes": "syllabus", "week_learning_goals": "public_course"}
REQUIRED_MEETING_ROLES = ("meeting_focus", "meeting_prompts", "meeting_flow",
                          "meeting_anchor_example", "meeting_misconception",
                          "meeting_quiet_room", "meeting_scope_line", "meeting_closing_check")



# ---------------------------------------------------------------------------------------------------
# THE ONE PROFILE-PIN INVARIANT (V01-006)
# ---------------------------------------------------------------------------------------------------
# Independent review found three different pin gates with three different strengths, and the weakest
# of them — the package checker's — accepted any path merely BEGINNING with `template_profiles/`,
# then hashed and loaded whatever that resolved to. `template_profiles/../../../../Windows/win.ini`
# satisfied it. Every site now shares the invariant below, and NOTHING here opens or hashes a file
# until the lexical and filesystem containment screens have passed.
PIN_KEYS = ("ref", "template_kind", "version", "record_path", "record_sha256")
PROFILES_DIRNAME = "template_profiles"
# A closed component name. One rule closes '', '.', '..', a drive-qualified component
# ('C:'), an NTFS alternate-data-stream name ('x.yml:evil'), and every separator smuggling shape.
PIN_COMPONENT_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
PIN_REF_RX = re.compile(r"^template_profile:[a-z0-9_]+$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")


def pin_syntax_problems(pin, expected_kind, where="the profile pin"):
    """EVERY lexical problem with a profile pin. Touches no filesystem at all, so a caller may run
    it before deciding whether any path is safe to look at. Returns a list of problems."""
    problems = []
    if not isinstance(pin, dict):
        return ["%s is not a mapping" % where]
    for k in PIN_KEYS:
        if k not in pin:
            problems.append("%s omits %s — the pin is exact identity, kind, version, path, AND "
                            "digest; an optional binding is not a binding" % (where, k))
    for k in pin:
        if str(k) not in PIN_KEYS:
            problems.append("%s carries unknown key %r; the pin grammar is closed" % (where, k))
    if expected_kind is not None and pin.get("template_kind") != expected_kind:
        problems.append("%s.template_kind must be %s (found %r) — the content and print authorities "
                        "are separate closed kinds, and a legacy instructor_guide_profile (including "
                        "the active weekly-packet profile) can never satisfy this kernel"
                        % (where, expected_kind, pin.get("template_kind")))
    ref = str(pin.get("ref") or "")
    if not ref.strip():
        problems.append("%s.ref is unfilled" % where)
    elif not PIN_REF_RX.match(ref):
        problems.append("%s.ref %r is not a template_profile id" % (where, ref))
    if not str(pin.get("version") or "").strip():
        problems.append("%s.version is unfilled — the pin is exact id AND version" % where)
    if not SHA256_RX.match(str(pin.get("record_sha256") or "")):
        problems.append("%s.record_sha256 must be 64 lowercase hex (found %r) — a profile this "
                        "kernel reads its shape and its control authority from is bound by exact "
                        "digest, never resolved by searching for a matching identity"
                        % (where, pin.get("record_sha256")))
    raw = pin.get("record_path")
    if not isinstance(raw, str) or not raw.strip():
        problems.append("%s.record_path is unfilled" % where)
        return problems
    if "\\" in raw:
        problems.append("%s.record_path %r carries a backslash — pins record forward-slash "
                        "repository-relative paths, and a separator is refused rather than "
                        "normalized" % (where, raw))
        return problems
    parts = raw.split("/")
    if parts[0] != PROFILES_DIRNAME or len(parts) < 2:
        problems.append("%s.record_path %r is not a %s/ path" % (where, raw, PROFILES_DIRNAME))
        return problems
    for seg in parts:
        if not PIN_COMPONENT_RX.match(seg):
            problems.append("%s.record_path %r carries the component %r, which is not a plain "
                            "repository name — this one rule refuses an empty, dot, dot-dot, "
                            "drive-qualified, colon-bearing, or otherwise escaping component"
                            % (where, raw, seg))
            return problems
    if not raw.lower().endswith(".yml"):
        problems.append("%s.record_path %r is not a .yml record" % (where, raw))
    return problems


def resolve_pin_path(pin, root, expected_kind, where="the profile pin"):
    """Resolve a pin to an absolute path, or refuse. Returns (path_or_None, problems).

    ORDER IS THE WHOLE POINT: lexical screens first (no filesystem touch at all), then a per-segment
    link sweep and a REAL-PATH containment test beneath the exact repository template_profiles
    directory, then a regular-file test — and only then may a caller open or hash the file. A path
    that cannot escape template_profiles/ cannot name an outside file, which is also why no
    size-bounded digest primitive is needed."""
    problems = list(pin_syntax_problems(pin, expected_kind, where))
    if problems:
        return None, problems
    parts = str(pin.get("record_path")).split("/")
    profiles_dir = os.path.join(root, PROFILES_DIRNAME)
    # Per-SEGMENT link sweep: an intermediate junction is followed silently by a final-component
    # test alone, so every segment is screened, outermost first.
    walked = root
    for seg in parts:
        walked = os.path.join(walked, seg)
        if _is_link_like(walked):
            problems.append("%s.record_path traverses %r, which is a link, junction, or reparse "
                            "point — it is never followed, opened, or hashed" % (where, seg))
            return None, problems
    candidate = os.path.join(root, *parts)
    try:
        resolved = os.path.realpath(candidate)
        base = os.path.realpath(profiles_dir)
    except OSError as e:
        return None, problems + ["%s.record_path could not be resolved (%s)" % (where, e)]
    if os.path.normcase(resolved) != os.path.normcase(base) and \
            not os.path.normcase(resolved).startswith(os.path.normcase(base) + os.sep):
        problems.append("%s.record_path resolves outside the repository's %s directory — nothing "
                        "outside it is opened or hashed" % (where, PROFILES_DIRNAME))
        return None, problems
    if not os.path.isfile(resolved):
        problems.append("%s.record_path names no regular template profile record" % where)
        return None, problems
    return resolved, problems


def load_pinned_record(pin, root, expected_kind, where="the profile pin", strict_selected=True):
    """The complete safe pin resolution: containment, DIGEST BEFORE CONTENT, then identity.

    Returns (record_or_None, problems). The digest is compared before the bytes are parsed, so a
    substituted record never reaches YAML and no refusal message is derived from unverified bytes.
    `strict_selected` additionally asserts the SELECTED posture the kernel requires — private
    surface, lifecycle `active`, and a selection_decision_ref naming a governed owner decision — so
    a produced package and a live run cannot disagree about what a valid pin is.

    CHANGED at V01-019 (normal-path activation). This gate previously required lifecycle `proposed`
    and validation_scope `synthetic_fixture_only`, because no human had selected either profile and
    an unselected candidate was the only honest posture. Matt Hester's recorded owner decision of
    2026-08-28 selected both, so the gate now requires the SELECTED posture and refuses a `proposed`
    profile as a standing authority — the exact inverse. `validation_scope` is deliberately no longer
    asserted here: it states what EVIDENCE exists (still synthetic), not what the profile may be used
    for, and conflating the two is what made the old gate read as an authorization."""
    path, problems = resolve_pin_path(pin, root, expected_kind, where)
    if path is None:
        return None, problems
    digest = _file_digest(path)
    if digest != str(pin.get("record_sha256")):
        problems.append("PROFILE DRIFT: the pinned record hashes to %s.. and the pin binds %s.. — "
                        "a changed profile is a material change, and unverified bytes are never "
                        "parsed, validated, or returned as an authority"
                        % (digest[:12], str(pin.get("record_sha256"))[:12]))
        return None, problems
    try:
        with open(path, encoding="utf-8") as fh:
            record = yaml.safe_load(fh)
    except (OSError, yaml.YAMLError) as e:
        return None, problems + ["the pinned record is not readable YAML (%s)"
                                 % str(e).splitlines()[0]]
    if not isinstance(record, dict):
        return None, problems + ["the pinned record is not a mapping"]
    if record.get("id") != pin.get("ref"):
        problems.append("the pinned record carries id %r and the pin binds %r — the path and the "
                        "identity must name the same record" % (record.get("id"), pin.get("ref")))
    if record.get("template_kind") != expected_kind:
        problems.append("the pinned record carries template_kind %r, not %s — the content and print "
                        "authorities are separate closed kinds, and a legacy Instructor Guide "
                        "profile can never satisfy this kernel"
                        % (record.get("template_kind"), expected_kind))
    if str(record.get("version")) != str(pin.get("version")):
        problems.append("PROFILE DRIFT: the pinned record carries version %s and the pin binds %s "
                        "— the pin is exact id AND version"
                        % (record.get("version"), pin.get("version")))
    if record.get("surface") != "private":
        problems.append("the pinned record is not on the private document surface")
    if strict_selected:
        if record.get("lifecycle") != "active":
            problems.append("the pinned record has lifecycle %r, not active — the normal path pins "
                            "the SELECTED profiles, and an unselected profile is never silently "
                            "treated as a standing authority" % record.get("lifecycle"))
        back = str(record.get("selection_decision_ref") or "").replace("\\", "/")
        if not back:
            problems.append("the pinned record names no selection_decision_ref — a profile is "
                            "active ONLY under a recorded owner decision, and a selection is never "
                            "fabricated")
        elif not back.startswith("decisions/") or os.path.isabs(back) \
                or ".." in [p for p in back.split("/") if p]:
            problems.append("the pinned record names selection_decision_ref %r, which is outside "
                            "the governed decisions/ route" % back)
    return (record if not problems else None), problems

def _scan_private_keys(node, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() in bt.PRIVATE_FIELDS:
                hits.append(path + str(k))
            hits += _scan_private_keys(v, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _scan_private_keys(v, path)
    return hits


def validate_record(d):
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(d, dict):
        return ["profile is not a mapping"]
    # THE SECOND FORMAT (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001) is switched on ONLY by the record's
    # own `teaching_format` declaration. Without one, every rule below reads exactly as before; with
    # one, the closed role and reserve grammars admit the format's added words, the first format's
    # meeting-role floor gives way to the format's own section table, and the format's declaration
    # checks run (`tfmt.profile_problems`).
    teaching = tfmt.declares_teaching_format(d)
    if d.get("kind") != "template_profile":
        err("kind must be template_profile (found %r)" % d.get("kind"))
    if d.get("template_kind") != TEMPLATE_KIND:
        err("template_kind must be %s (found %r) — this kernel's profile is its OWN closed kind, "
            "and a legacy instructor_guide_profile can never satisfy it" % (TEMPLATE_KIND, d.get("template_kind")))
    for f in ("id", "version", "title", "intended_artifact_family", "artifact_type",
              "selection_evidence", "limitations"):
        if not str(d.get(f) or "").strip():
            err("missing %s" % f)
    if d.get("surface") != "private":
        err("surface must be private (found %r)" % d.get("surface"))
    if d.get("granularity") != "one_week":
        err("granularity must be one_week (found %r)" % d.get("granularity"))
    if d.get("audience") != "course_offering_instructor":
        err("audience must be course_offering_instructor — the product represents one private "
            "guide for one ACTUAL course offering (found %r)" % d.get("audience"))
    if d.get("lifecycle") not in ("proposed", "active"):
        err("lifecycle must be proposed or active (found %r)" % d.get("lifecycle"))
    if d.get("lifecycle") == "proposed":
        if d.get("validation_scope") != "synthetic_fixture_only":
            err("a proposed profile must declare validation_scope synthetic_fixture_only — it "
                "supports explicitly synthetic validation and authorizes no real production")
        if d.get("selection_decision_ref") is not None:
            err("lifecycle is proposed but a selection_decision_ref is present — a proposed "
                "profile has not been selected, and a selection is never fabricated")
    if d.get("lifecycle") == "active":
        # ADDED V01-019. A profile is active ONLY under a recorded owner decision, and the binding is
        # two-way: check:weekly_instructor_guide_default_authority verifies from the decision's side
        # that it selects this profile at this exact version. Here we verify only that the profile
        # names a governed decision back — a claim of activation with no external record behind it is
        # exactly the self-escalation OPERATING_RULES.md section 5 forbids.
        sdr = d.get("selection_decision_ref")
        if sdr is None or not str(sdr).strip():
            err("lifecycle is active but no selection_decision_ref — a profile is active ONLY under "
                "a recorded owner decision naming it, and a selection is never fabricated")
        else:
            route = str(sdr).replace("\\", "/")
            if not route.startswith("decisions/") or os.path.isabs(route) \
                    or ".." in [p for p in route.split("/") if p] or "\\" in str(sdr):
                err("selection_decision_ref %r is outside the governed decisions/ route" % sdr)
            elif not route.lower().endswith(".yml"):
                err("selection_decision_ref %r is not a .yml record" % sdr)
        # validation_scope stays HONEST rather than being widened by activation: selection is not
        # validation. A selected profile whose evidence is still synthetic says so.
        if d.get("validation_scope") != "synthetic_fixture_only":
            err("an active profile must still declare validation_scope synthetic_fixture_only while "
                "its lifecycle evidence is synthetic — selecting a profile is not validating it, and "
                "widening this field would relabel synthetic evidence as something it is not")
    pv = d.get("provenance")
    if not (isinstance(pv, dict) and (pv.get("v3_native") or pv.get("v2_source"))):
        err("missing provenance (v2_source or v3_native)")
    if d.get("overrides_controls") is not False:
        err("overrides_controls must be exactly false")
    dno = set(d.get("does_not_override") or [])
    missing = [p for p in PROTECTED if p not in dno]
    if missing:
        err("does_not_override missing %s" % missing)
    gna = d.get("grants_no_authority")
    if not isinstance(gna, dict):
        err("missing grants_no_authority")
    else:
        for k in NO_AUTHORITY_KEYS:
            if gna.get(k) is not False:
                err("grants_no_authority.%s must be exactly false (found %r)" % (k, gna.get(k)))
    inh = list(d.get("inherited_controls") or [])
    for c in REQUIRED_INHERITED:
        if c not in inh:
            err("inherited_controls must include %s" % c)

    declared_regs = []
    for r in (d.get("registers") or []):
        if not isinstance(r, dict) or not r.get("register_id"):
            err("registers entry missing register_id")
            continue
        rid = r.get("register_id")
        if rid not in REGISTERS:
            err("register %r is outside the closed vocabulary %s" % (rid, list(REGISTERS)))
        label = str(r.get("display_label") or "").strip()
        if not label:
            err("register %r has no display_label" % rid)
        else:
            need = LABEL_MUST_CONTAIN.get(rid)
            if need and not any(w in label.lower() for w in need):
                err("register %r display_label %r contains none of %s" % (rid, label, list(need)))
        if not str(r.get("gloss") or "").strip():
            err("register %r has no gloss" % rid)
        declared_regs.append(rid)
    for rid in REGISTERS:
        if rid not in declared_regs:
            err("registers omits %r — the vocabulary is closed and complete" % rid)

    # The declaration grammar, read through THE normalizer every consumer uses. Validating the
    # profile with the same reader that the instructor-input, plan, and document checks consume
    # means a declaration that validates here is exactly the declaration they will enforce.
    controls, control_problems = input_check.normalize_controls(d)
    for problem in control_problems:
        err(problem)
    kinds, kind_problems = input_check.normalize_decision_kinds(d)
    for problem in kind_problems:
        err(problem)
    # DECISION KINDS ARE THE PROFILE'S DECLARATION, read through THE normalizer every consumer
    # uses (V01-006). The earlier block validated only well-formedness of bare names and silently
    # dropped malformed entries, so a record could declare a kind carrying semantics nothing could
    # enforce. `normalize_decision_kinds` refuses a carrier this runtime cannot bind, a value shape
    # nothing validates, a missing or duplicated control-bearing kind, and an unknown key.
    declared_kinds = [k.get("kind") for k in (d.get("decision_kinds") or []) if isinstance(k, dict)]
    non_control_kinds = tuple(k for k, spec in sorted(kinds.items())
                              if spec.get("carrier") != "control_ref")

    pres = d.get("presentation")
    if not isinstance(pres, dict):
        err("missing presentation block")
    else:
        for k in pres:
            if str(k) not in PRESENTATION_KEYS:
                err("presentation carries unknown key %r" % k)
        if pres.get("body_marks") != "none":
            err("presentation.body_marks must be none")
        for k in ("status_banner", "drafted_point_of_use_cue", "unresolved_question_lead",
                  "title_rule", "footer_text"):
            if teaching and k == "drafted_point_of_use_cue":
                continue  # the teaching format prints no per-claim cue; tfmt.profile_problems
            if not str(pres.get(k) or "").strip():
                err("presentation missing %s" % k)
        banner = " ".join(str(pres.get("status_banner") or "").lower().split())
        if banner and ("review copy" not in banner or "approved" not in banner):
            err("presentation.status_banner must state the review-copy posture and that nothing "
                "is approved for teaching use")
        n = pres.get("notes_lines")
        if not isinstance(n, int) or isinstance(n, bool) or not (0 <= n <= 8):
            err("presentation.notes_lines must be an integer between 0 and 8 — the notes area is "
                "optional and bounded, and zero is valid")
        footer = " ".join(str(pres.get("footer_text") or "").lower().split())
        for needle in ("draft", "unreviewed", "no review event"):
            if needle not in footer:
                err("presentation.footer_text does not state %r — the footer carries the "
                    "machine-drafted disclosure and the no-review-event statement" % needle)

    appendix = d.get("appendix")
    if not isinstance(appendix, dict):
        err("missing appendix block — the instructor-only extra-practice appendix is part of the "
            "governed grammar")
    else:
        for k in appendix:
            if str(k) not in APPENDIX_KEYS:
                err("appendix carries unknown key %r" % k)
        heading = " ".join(str(appendix.get("heading") or "").lower().split())
        if "not assigned or graded" not in heading:
            err("appendix.heading does not state 'not assigned or graded' — the appendix is "
                "clearly marked unassigned and ungraded")
        intro = " ".join(str(appendix.get("intro_text") or "").lower().split())
        if "reserve" not in intro or "not answer keys" not in intro:
            err("appendix.intro_text must state the reserve posture and that answer cues are "
                "preparation notes, not answer keys")
        if appendix.get("chooser") != "renderer_derived":
            err("appendix.chooser must be the closed literal renderer_derived — the routing "
                "summary is derived from the problem cards so it cannot drift from them")
        if appendix.get("disclaimer_position") != "end_of_appendix":
            err("appendix.disclaimer_position must be end_of_appendix")

    reserve = d.get("extra_problem_reserve")
    if not isinstance(reserve, dict):
        err("missing extra_problem_reserve — the structured reserve is profile-governed")
    else:
        import check_weekly_instructor_guide_extra_problems as epc
        for k in reserve:
            if str(k) not in (tfmt.TEACHING_RESERVE_KEYS if teaching else RESERVE_KEYS):
                err("extra_problem_reserve carries unknown key %r" % k)
        if reserve.get("plan_declared") is not True:
            err("extra_problem_reserve.plan_declared must be exactly true — the plan declares its "
                "reserve target")
        mpm = reserve.get("min_per_meeting")
        # (the teaching format's floors are per objective and per week: tfmt.profile_problems)
        if not teaching and (not isinstance(mpm, int) or isinstance(mpm, bool) or mpm < 1):
            err("extra_problem_reserve.min_per_meeting must be a positive integer floor")
        if reserve.get("flexible_allowed") is not True:
            err("extra_problem_reserve.flexible_allowed must be exactly true — additional "
                "flexible problems are permitted")
        if reserve.get("total_not_fixed") is not True:
            err("extra_problem_reserve.total_not_fixed must be exactly true — no fixed total is "
                "imposed")
        if not teaching and tuple(reserve.get("problem_fields") or ()) != epc.PROBLEM_FIELDS:
            # (the teaching format's own closed problem grammar is checked by tfmt.profile_problems)
            err("extra_problem_reserve.problem_fields must equal the closed problem grammar %s"
                % list(epc.PROBLEM_FIELDS))
        if " ".join(str(reserve.get("origin_literal") or "").split()) != epc.ORIGIN_LITERAL:
            err("extra_problem_reserve.origin_literal must be the exact guide-authored origin "
                "literal")

    msd = d.get("meeting_scope_derivation")
    if not isinstance(msd, dict):
        err("missing meeting_scope_derivation — the meeting axis is schedule-derived, never a "
            "declared weekday list")
    else:
        for k in msd:
            if str(k) not in ("source", "ordering", "scope_id_basis", "note"):
                err("meeting_scope_derivation carries unknown key %r" % k)
        if msd.get("source") != "schedule_calendar":
            err("meeting_scope_derivation.source must be schedule_calendar")
        if msd.get("ordering") != "schedule_order":
            err("meeting_scope_derivation.ordering must be schedule_order")
        if msd.get("scope_id_basis") != "schedule_meeting_label":
            err("meeting_scope_derivation.scope_id_basis must be schedule_meeting_label")
        if not str(msd.get("note") or "").strip():
            err("meeting_scope_derivation carries no note")
    if d.get("meeting_scopes") is not None:
        err("declares meeting_scopes — a declared weekday/meeting list is a rhythm assumption "
            "this profile kind forbids; the schedule is the only meeting authority")

    proj = d.get("assessment_projection")
    if not isinstance(proj, dict):
        err("missing assessment_projection")
    else:
        if proj.get("projection_contract") != "contract:weekly_instructor_guide_assessment_projection":
            err("assessment_projection.projection_contract must name the closed projection contract")
        fields = [f.get("field") if isinstance(f, dict) else f
                  for f in (proj.get("projected_fields") or [])]
        for name in fields:
            if name not in PROJECTION_FIELDS:
                err("assessment_projection field %r is outside the closed projection %s"
                    % (name, list(PROJECTION_FIELDS)))
        for name in PROJECTION_FIELDS:
            if name not in fields:
                err("assessment_projection omits projected field %r — the set is closed and "
                    "complete" % name)
        if "workflow_status" in fields:
            err("assessment_projection carries workflow_status — an Assessment Program internal "
                "production-state field was removed from this channel and may not return")
        for f in ("excluded_and_why", "synthetic_only", "claim_ceiling", "non_claim"):
            if not str(proj.get(f) or "").strip():
                err("assessment_projection missing %s" % f)

    conds = [c.get("condition_id") for c in (d.get("condition_vocabulary") or [])
             if isinstance(c, dict)]
    if tuple(conds) != CONDITIONS:
        err("condition_vocabulary must be exactly %s in order (found %r)" % (list(CONDITIONS), conds))

    roles = d.get("roles") or []
    if not roles:
        err("profile declares no roles")
    seen_ids = []
    # The teaching format adds one role scope, `objective` (a role instantiated once per learning
    # objective); a first-format record is read against exactly the two scopes it always was.
    role_scopes = ROLE_SCOPES + ((tfmt.OBJECTIVE_SCOPE,) if teaching else ())
    order_by_scope = {s: [] for s in role_scopes}
    meeting_roles = 0
    role_fields = ROLE_FIELDS + (tfmt.EXTRA_ROLE_FIELDS if teaching else ())
    render_as_vocab = tfmt.RENDER_AS if teaching else RENDER_AS
    for r in roles:
        if not isinstance(r, dict):
            err("roles entry is not a mapping")
            continue
        rid = str(r.get("role_id") or "<no role_id>")
        for k in r:
            if str(k) not in role_fields:
                err("role %s carries unknown field %r; the role grammar is closed" % (rid, k))
        for f in ("role_id", "scope", "label", "render_as", "register", "applicability",
                  "presentation_policy", "order_index", "claim_ceiling", "non_claim"):
            if r.get(f) is None or (isinstance(r.get(f), str) and not r.get(f).strip()):
                err("role %s missing %s" % (rid, f))
        if rid in seen_ids:
            err("role %s declared twice" % rid)
        seen_ids.append(rid)
        scope = r.get("scope")
        if scope not in role_scopes:
            err("role %s has scope %r, outside %s" % (rid, scope, list(role_scopes)))
        else:
            oi = r.get("order_index")
            if oi in order_by_scope[scope]:
                err("role %s repeats order_index %r in its scope block — role order must be total"
                    % (rid, oi))
            order_by_scope[scope].append(oi)
            if scope == "meeting":
                meeting_roles += 1
        if r.get("render_as") not in render_as_vocab:
            err("role %s has render_as %r" % (rid, r.get("render_as")))
        reg = r.get("register")
        contrib = r.get("contributing_registers")
        if reg == "mixed":
            if not isinstance(contrib, list) or len(contrib) < 2 or \
                    any(c not in ATTRIBUTABLE for c in contrib):
                err("role %s is mixed but does not name two or more attributable "
                    "contributing_registers" % rid)
            if r.get("child_claim_attribution") != "required":
                err("role %s is mixed but does not declare child_claim_attribution: required" % rid)
        elif reg in ATTRIBUTABLE:
            if contrib:
                err("role %s names contributing_registers but is not mixed" % rid)
        elif reg == "section_variable":
            err("role %s carries register section_variable — this guide binds one actual course "
                "offering and no role may carry a different offering's slot" % rid)
        else:
            err("role %s has register %r, outside the closed vocabulary" % (rid, reg))
        effective = list(contrib) if reg == "mixed" and isinstance(contrib, list) else [reg]
        if "section_variable" in effective:
            err("role %s admits section_variable claims" % rid)
        needs_sources = "derived" in effective or "common" in effective
        srcs = r.get("allowed_sources")
        if needs_sources:
            if not isinstance(srcs, list) or not srcs or any(s not in SOURCES for s in srcs):
                err("role %s admits derived or common claims but declares no closed "
                    "allowed_sources from %s" % (rid, list(SOURCES)))
        elif srcs is not None:
            err("role %s declares allowed_sources but admits no derived or common claim" % rid)
        needs_controls = "selected" in effective
        ac = r.get("allowed_controls")
        adk = r.get("allowed_decision_kinds")
        if needs_controls:
            if ac is not None and adk is not None:
                err("role %s declares both allowed_controls and allowed_decision_kinds" % rid)
            elif isinstance(ac, list) and ac:
                # A role reference is validated against THIS PROFILE'S OWN declared controls, not
                # against a closed set held elsewhere: the record is internally consistent or it is
                # not, and no second table decides that for it.
                for c in ac:
                    if c not in controls:
                        err("role %s allows control %r, which this profile's own teaching_controls "
                            "block does not declare (%s)" % (rid, c, sorted(controls)))
            elif isinstance(adk, list) and adk:
                # Validated against THIS PROFILE'S own declared kinds, minus the control-bearing
                # one — a role that admits a decision kind by name admits one the record declares.
                for k in adk:
                    if k not in non_control_kinds:
                        err("role %s allows decision kind %r, which is not one of this profile's "
                            "own declared non-control kinds (%s)"
                            % (rid, k, list(non_control_kinds)))
            else:
                err("role %s admits selected claims but declares no allowed_controls or "
                    "allowed_decision_kinds — the human-control relationship is closed, never "
                    "implied" % rid)
        elif ac is not None or adk is not None:
            err("role %s declares a human-control relationship but admits no selected claim" % rid)
        app = r.get("applicability")
        if app not in APPLICABILITIES:
            err("role %s has applicability %r, outside %s" % (rid, app, list(APPLICABILITIES)))
        if app == "conditional":
            if r.get("condition_id") not in CONDITIONS:
                err("role %s is conditional but names no machine-evaluable condition_id from %s"
                    % (rid, list(CONDITIONS)))
        elif r.get("condition_id") is not None:
            err("role %s names a condition_id but is not conditional" % rid)
        drafted_contrib = reg == "guide_suggestion" or (
            reg == "mixed" and isinstance(contrib, list) and "guide_suggestion" in contrib)
        if reg == "guide_suggestion" and app == "required":
            err("role %s carries register guide_suggestion and applicability required — drafted, "
                "unreviewed filler may never be structurally obligatory" % rid)
        rk = r.get("required_kind")
        if app == "required" and drafted_contrib and reg == "mixed" and rk != "presence":
            err("role %s is required and can be filled by a guide_suggestion child, but does not "
                "declare required_kind: presence" % rid)
        if rk is not None and rk != "presence":
            err("role %s has required_kind %r; the only declared weaker kind is presence" % (rid, rk))
        if r.get("presentation_policy") not in PRESENTATION_POLICIES:
            err("role %s has presentation_policy %r, outside %s"
                % (rid, r.get("presentation_policy"), list(PRESENTATION_POLICIES)))
        ut = r.get("unresolved_treatment")
        if ut is not None:
            if ut not in UNRESOLVED_TREATMENTS:
                err("role %s has unresolved_treatment %r" % (rid, ut))
            if not needs_controls or not isinstance(ac, list):
                err("role %s declares unresolved_treatment but binds no teaching control — only a "
                    "control-bearing role has an unresolved question to render" % rid)
        av = r.get("allows_visuals")
        if av is not None and av is not True:
            err("role %s declares allows_visuals %r; the only declared value is true, and its "
                "absence means the role admits no visual" % (rid, av))
        mc = r.get("max_claims")
        if mc is not None and (not isinstance(mc, int) or isinstance(mc, bool)
                               or not (1 <= mc <= 8)):
            err("role %s declares max_claims %r; a claim bound is an integer between 1 and 8" % (rid, mc))
        if "feedback" in rid.lower():
            err("role %s is a feedback role — there is no dedicated feedback surface in the "
                "teacher-facing artifact; post-use observations live in an internal "
                "human-authored record outside it" % rid)
    # (a teaching-format record has no meeting role at all: its teaching sections are one per
    # learning objective, held to the format's closed tables by tfmt.profile_problems)
    if meeting_roles == 0 and not teaching:
        err("no role has scope meeting — a week guide with no per-meeting role is a week summary, "
            "not a set of teaching pages")
    by_id = {r.get("role_id"): r for r in roles if isinstance(r, dict)}
    for rid in (tfmt.TEACHING_REQUIRED_GUIDE_ROLES if teaching else REQUIRED_GUIDE_ROLES):
        r = by_id.get(rid)
        if r is None:
            err("roles omit %s — the week layer's structural grammar is closed and complete" % rid)
        elif r.get("scope") != "guide" or r.get("applicability") != "required":
            err("role %s must be a required guide-scope role" % rid)
    # The first format's meeting floor. A teaching-format record is held instead to its format's own
    # closed section table, in class order (tfmt.profile_problems, run below).
    for rid in (() if teaching else REQUIRED_MEETING_ROLES):
        r = by_id.get(rid)
        if r is None:
            err("roles omit %s — the meeting layer's structural grammar is closed and complete" % rid)
        elif r.get("scope") != "meeting" or r.get("applicability") != "required":
            err("role %s must be a required meeting-scope role" % rid)
    # (the teaching format's overview names the week's own learning objectives and declares no
    # course-outcomes role; the authorities are still never merged under one role)
    for rid, expected_source in (tfmt.TEACHING_LEARNING_AUTHORITY_ROLES if teaching
                                 else LEARNING_AUTHORITY_ROLES).items():
        r = by_id.get(rid)
        if r is None:
            err("roles omit %s — official course outcomes, this week's public-course goals, and an "
                "assessment's own public targets are three different things with three different "
                "authorities, and they are never merged under one role" % rid)
        elif list(r.get("allowed_sources") or []) != [expected_source]:
            err("role %s must draw from exactly [%r] — merging learning authorities is what the "
                "split exists to prevent" % (rid, expected_source))
    if not str(d.get("control_declarations_are_material") or "").strip():
        err("missing control_declarations_are_material — the profile states, and the runtime "
            "enforces, that selection_scope, option_set, and value_shape are consumed rather than "
            "decorative")
    prompts = by_id.get("meeting_prompts")
    if isinstance(prompts, dict) and prompts.get("max_claims") is None:
        err("meeting_prompts declares no max_claims — the prompt set is small and "
            "profile-governed, never open-ended")
    notes = by_id.get("meeting_notes_space")
    if isinstance(notes, dict) and notes.get("applicability") != "advisory":
        err("meeting_notes_space must be advisory — the notes area is optional and bounded, and "
            "zero is valid")

    oe = d.get("output_extent")
    if not isinstance(oe, dict):
        err("missing output_extent")
    else:
        for f in ("preferred_rendered_target", "counting_basis", "enforcement_reality"):
            if not str(oe.get(f) or "").strip():
                err("output_extent missing %s" % f)
        if oe.get("source_length_posture") != "advisory_guidance_never_a_gate":
            err("output_extent.source_length_posture must be advisory_guidance_never_a_gate")
        if oe.get("target_is_a_preference_not_a_validity_ceiling") is not True:
            err("output_extent.target_is_a_preference_not_a_validity_ceiling must be true")

    nc = " ".join(str(x) for x in (d.get("non_claims") or [])).lower()
    if not nc.strip():
        err("missing non_claims")
    else:
        if not ("fit" in nc and "time" in nc):
            err("non_claims does not disclaim that a meeting will FIT THE TIME")
        if "adopt" not in nc:
            err("non_claims does not disclaim that another instructor should ADOPT any of it")
        if "privacy" not in nc and "personal information" not in nc:
            err("non_claims does not state the privacy-screening limitation — screens and an "
                "attestation reduce risk and never prove absence")

    if teaching:
        for problem in tfmt.profile_problems(d):
            err(problem)

    for h in sorted(set(_scan_private_keys(d))):
        err("carries a PRIVATE field name at %s" % h)
    return errs


def roles_by_id(profile):
    return {r.get("role_id"): r for r in (profile.get("roles") or []) if isinstance(r, dict)}


def validate_path(path):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable profile: %s" % e]
    return validate_record(d)


def load_canonical():
    with open(CANONICAL_PROFILE, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def self_test():
    import copy
    errs = []
    canonical = load_canonical()
    found = validate_record(canonical)
    if found:
        errs.append("canonical proposed profile rejected: %s" % found[:3])

    bad = sorted(glob.glob(os.path.join(FIXTURES, "profile.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad profile fixtures under %s" % FIXTURES)
    for p in bad:
        b = os.path.basename(p)
        found = validate_path(p)
        if not found:
            errs.append("bad profile fixture %s was NOT rejected" % b)
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                dd = yaml.safe_load(fh) or {}
        except yaml.YAMLError:
            dd = {}
        want = str((dd or {}).get("expect_error_contains") or "").strip() if isinstance(dd, dict) else ""
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s was rejected for the wrong reason: wanted %r, got %r"
                        % (b, want, found[:3]))

    def _role(m, rid):
        return next(r for r in m["roles"] if r["role_id"] == rid)

    mutations = {
        "legacy kind": lambda m: m.update({"template_kind": "instructor_guide_profile"}),
        "proposed without synthetic scope": lambda m: m.update({"validation_scope": "real_course"}),
        # V01-019: the canonical record is now ACTIVE AND SELECTED, so the "fabricated selection"
        # negative reaches its proposed branch only by demoting the lifecycle first.
        "fabricated selection on a proposed profile": lambda m: m.update(
            {"lifecycle": "proposed", "selection_decision_ref": "decisions/x.yml"}),
        # V01-019: the ACTIVE branch. Each of these breaks exactly one obligation of the SELECTED
        # posture on an otherwise-canonical active record.
        "active without any selection": lambda m: m.pop("selection_decision_ref"),
        "active with an empty selection": lambda m: m.update({"selection_decision_ref": "   "}),
        "active selecting outside the governed route": lambda m: m.update(
            {"selection_decision_ref": "template_profiles/instructor_guide.weekly_guide.yml"}),
        "active selecting an escaping route": lambda m: m.update(
            {"selection_decision_ref": "decisions/../scripts/x.yml"}),
        "active selecting a non-record": lambda m: m.update(
            {"selection_decision_ref": "decisions/instructor_guide/x.txt"}),
        "active selecting through a backslash route": lambda m: m.update(
            {"selection_decision_ref": "decisions\\instructor_guide\\epoch.yml"}),
        "active relabelling synthetic evidence": lambda m: m.update(
            {"validation_scope": "real_course"}),
        "declared weekday list": lambda m: m.update({"meeting_scopes": [{"scope_id": "monday"}]}),
        "workflow_status resurrected": lambda m: m["assessment_projection"]["projected_fields"].append(
            {"field": "workflow_status", "gloss": "x"}),
        "projection field widened": lambda m: m["assessment_projection"]["projected_fields"].append(
            {"field": "manifest_path", "gloss": "x"}),
        "missing synthetic_only": lambda m: m["assessment_projection"].pop("synthetic_only"),
        "audience regression": lambda m: m.update({"audience": "course_version_instructor"}),
        "role outside closure duplicated": lambda m: m["roles"].append(
            dict(_role(m, "week_identity"), role_id="week_identity")),
        "guide_suggestion role required": lambda m: _role(m, "shared_example").update(
            {"applicability": "required"}),
        "selected without control relationship": lambda m: _role(m, "meeting_focus").pop(
            "allowed_controls"),
        "control outside closed set": lambda m: _role(m, "meeting_focus").update(
            {"allowed_controls": ["grading_policy"]}),
        "derived role without sources": lambda m: _role(m, "week_identity").pop("allowed_sources"),
        "conditional without condition": lambda m: _role(m, "assessment_overview").pop("condition_id"),
        "unresolved treatment without control": lambda m: _role(m, "week_identity").update(
            {"unresolved_treatment": "render_question_at_point_of_use"}),
        "presentation policy outside set": lambda m: _role(m, "week_identity").update(
            {"presentation_policy": "always_print"}),
        "order collision in scope": lambda m: _role(m, "week_learning_goals").update(
            {"order_index": 10}),
        "footer without no-review statement": lambda m: m["presentation"].update(
            {"footer_text": "A draft for instructor use."}),
        "mixed without child attribution": lambda m: _role(m, "week_arc").pop(
            "child_claim_attribution"),
        "section_variable admitted": lambda m: _role(m, "week_arc").update(
            {"contributing_registers": ["derived", "section_variable"]}),
        "no meeting role": lambda m: m.update(
            {"roles": [r for r in m["roles"] if r["scope"] != "meeting"]}),
        "notes area unbounded": lambda m: m["presentation"].update({"notes_lines": 12}),
        "notes role made required": lambda m: _role(m, "meeting_notes_space").update(
            {"applicability": "required"}),
        "feedback role added": lambda m: m["roles"].append(dict(
            _role(m, "meeting_notes_space"), role_id="meeting_feedback_page", order_index=999)),
        "appendix chooser hand-authored": lambda m: m["appendix"].update(
            {"chooser": "hand_authored"}),
        "appendix ungraded marker lost": lambda m: m["appendix"].update(
            {"heading": "Extra practice"}),
        "reserve floor removed": lambda m: m["extra_problem_reserve"].update(
            {"min_per_meeting": 0}),
        "reserve fields widened": lambda m: m["extra_problem_reserve"]["problem_fields"].append(
            "solution"),
        "origin literal drifted": lambda m: m["extra_problem_reserve"].update(
            {"origin_literal": "written fresh for this course"}),
        "prompt bound removed": lambda m: _role(m, "meeting_prompts").pop("max_claims"),
        "core meeting role missing": lambda m: m["roles"].remove(_role(m, "meeting_closing_check")),
        "learning authorities merged": lambda m: _role(m, "course_outcomes").update(
            {"allowed_sources": ["syllabus", "public_course"]}),
        "course outcomes role dropped": lambda m: m["roles"].remove(_role(m, "course_outcomes")),
        # V01-005, HONESTLY RESTATED. Two cases here previously asserted that a declaration must
        # MIRROR a hard-coded runtime table ("control scope decoration", "option set decoration").
        # Independent review found that arrangement backwards: it made the profile an enforced
        # declaration rather than the authority. A profile MAY now declare a different scope or a
        # different option set — that is the point — so those two assertions are replaced here by
        # the grammar properties a profile genuinely cannot decide for itself. The materiality the
        # old cases were reaching for is proven in check_weekly_instructor_guide_instructor_input's
        # self-test instead, and proven in BOTH directions: tightening a declaration refuses a
        # record the canonical profile admits, and widening one admits a value it refused.
        "an unenforceable value shape": lambda m: next(
            c for c in m["teaching_controls"] if c["control_id"] == "scope_boundary").update(
            {"value_shape": "free text"}),
        "a control declaring neither an option set nor a shape": lambda m: next(
            c for c in m["teaching_controls"] if c["control_id"] == "meeting_emphasis").pop(
            "value_shape"),
        "a control declaring both an option set and a shape": lambda m: next(
            c for c in m["teaching_controls"] if c["control_id"] == "meeting_emphasis").update(
            {"option_set": ["a_choice", "another_choice"]}),
        "an unknown selection scope": lambda m: next(
            c for c in m["teaching_controls"] if c["control_id"] == "meeting_emphasis").update(
            {"selection_scope": "semester"}),
        "a repeated control id": lambda m: m["teaching_controls"].append(
            dict(next(c for c in m["teaching_controls"] if c["control_id"] == "site_role"))),
        "an unknown control-declaration key": lambda m: next(
            c for c in m["teaching_controls"] if c["control_id"] == "site_role").update(
            {"mood": "hopeful"}),
        "no teaching controls at all": lambda m: m.update({"teaching_controls": []}),
        "a role allowing a control this profile never declares": lambda m: m["teaching_controls"]
        .remove(next(c for c in m["teaching_controls"] if c["control_id"] == "interaction_model")),
        "materiality statement dropped": lambda m: m.pop("control_declarations_are_material"),
        "allows_visuals falsy": lambda m: _role(m, "week_arc").update({"allows_visuals": "yes"}),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(canonical)
        try:
            mutate(m)
        except Exception as e:
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m):
            errs.append("mutation not caught: %s" % name)
    errs.extend(_teaching_format_self_test(canonical))
    errs.extend(_second_edition_self_test())
    return errs


def _second_edition_self_test():
    """The teaching format's SECOND EDITION (0.2.0): the record validates and stays proposed and
    unselected; its record features and wording limits are material, arrive together, and may be held
    tighter than the format's ceilings but never looser; and the first edition admits none of them."""
    import copy
    errs = []
    try:
        with open(TEACHING_PROFILE_V2, encoding="utf-8") as fh:
            second = yaml.safe_load(fh)
        first = load_teaching()
    except (OSError, yaml.YAMLError) as e:
        return ["the second-edition profile cannot be read: %s" % e]
    found = validate_record(second)
    if found:
        errs.append("the second-edition profile is rejected: %s" % found[:3])
    # (2026-12-09 activation) re-aimed from "stays proposed and unselected" at the actual activation
    selected_by = "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml"
    if second.get("lifecycle") != "active" or second.get("selection_decision_ref") != selected_by:
        errs.append("the second-edition profile is not active under the 2026-12-09 owner epoch "
                    "(lifecycle %r, selection_decision_ref %r)"
                    % (second.get("lifecycle"), second.get("selection_decision_ref")))
    if tfmt.wording_of(second) is None or tfmt.record_features_of(second) != tfmt.RECORD_FEATURES:
        errs.append("the second-edition profile does not declare its record features and wording")
    if tfmt.wording_of(first) is not None or tfmt.record_features_of(first):
        errs.append("the first edition declares the second edition's record features or wording")
    if (second.get("presentation") or {}).get("notes_lines") != 0:
        errs.append("the second-edition profile prints notes boxes")

    def _w(m):
        return m["teaching_format"]["wording"]

    mutations = {
        "a proposed lifecycle still naming a selection": lambda m: m.update({"lifecycle": "proposed"}),
        "active with no selection named": lambda m: m.pop("selection_decision_ref"),
        "record features without wording": lambda m: m["teaching_format"].pop("wording"),
        "wording without record features": lambda m: m["teaching_format"].pop("record_features"),
        "a record feature dropped": lambda m: m["teaching_format"].update(
            {"record_features": list(tfmt.RECORD_FEATURES[:-1])}),
        "an unknown record feature": lambda m: m["teaching_format"]["record_features"].append(
            "sidebars"),
        "a cap looser than the format's ceiling": lambda m: _w(m)["caps"].update(
            {"takeaway_words": 40}),
        "a budget looser than the format's ceiling": lambda m: _w(m)["budgets"].update(
            {"solution_words": 200}),
        "a budget above its cap": lambda m: (_w(m)["budgets"].update({"wrong_turn_words": 20}),
                                             _w(m)["caps"].update({"wrong_turn_words": 15})),
        "a cap dropped": lambda m: _w(m)["caps"].pop("whole_example_words"),
        "a cap on the whole guide": lambda m: _w(m)["caps"].update({"whole_guide_words": 9000}),
        "the whole guide's budget looser than the format's": lambda m: _w(m)["budgets"].update(
            {"whole_guide_words": 12000}),
        "a counted limit looser than the format's": lambda m: _w(m)["counts"].update(
            {"example_steps": 12}),
        "a counted limit that is not a number": lambda m: _w(m)["counts"].update(
            {"lecture_beats": "five"}),
        "table cells counted as words": lambda m: _w(m).update({"counting": "every_token"}),
        "an unknown wording key": lambda m: _w(m).update({"watch_phrases": ["display below"]}),
        "parts left out of the problem grammar": lambda m: m["extra_problem_reserve"].update(
            {"problem_fields": list(tfmt.PROBLEM_FIELDS)}),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(second)
        try:
            mutate(m)
        except Exception as e:  # noqa: BLE001
            errs.append("second-edition mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m):
            errs.append("second-edition mutation not caught: %s" % name)
    # a stricter profile is admitted
    m = copy.deepcopy(second)
    m["teaching_format"]["wording"]["caps"]["takeaway_words"] = 22
    m["teaching_format"]["wording"]["counts"]["example_steps"] = 5
    if validate_record(m):
        errs.append("a second-edition profile held tighter than the format is refused: %s"
                    % validate_record(m)[:2])
    # the first edition admits none of the second edition's grammar
    first_mutations = {
        "parts on the first edition": lambda m: m["extra_problem_reserve"].update(
            {"problem_fields": list(tfmt.PROBLEM_FIELDS) + ["parts"]}),
        "wording on the first edition": lambda m: m["teaching_format"].update(
            {"wording": copy.deepcopy(second["teaching_format"]["wording"])}),
    }
    for name, mutate in first_mutations.items():
        m = copy.deepcopy(first)
        mutate(m)
        if not validate_record(m):
            errs.append("first-edition mutation not caught: %s" % name)
    return errs


def load_teaching():
    with open(TEACHING_PROFILE, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _teaching_format_self_test(canonical):
    """The SECOND format (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001): the selected record validates,
    every teaching-format declaration is material, and the FIRST format's closed grammar does not
    widen because a second format exists."""
    import copy
    errs = []
    try:
        teaching = load_teaching()
    except (OSError, yaml.YAMLError) as e:
        return ["the teaching-format profile cannot be read: %s" % e]
    found = validate_record(teaching)
    if found:
        errs.append("the teaching-format profile is rejected: %s" % found[:3])
    # (2026-10-02 activation) re-aimed from "stays proposed and unselected" at the actual activation,
    # with the same two facts: the record is ACTIVE and names back the owner epoch that selected it
    selected_by = "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-10-02.yml"
    if teaching.get("lifecycle") != "active" or teaching.get("selection_decision_ref") != selected_by:
        errs.append("the teaching-format profile is not active under the 2026-10-02 owner epoch "
                    "(lifecycle %r, selection_decision_ref %r)"
                    % (teaching.get("lifecycle"), teaching.get("selection_decision_ref")))
    if tfmt.teaching_format_of(canonical) is not None or tfmt.declares_teaching_format(canonical):
        errs.append("the standing first-format profile declares the teaching format")

    def _trole(m, rid):
        return next(r for r in m["roles"] if r["role_id"] == rid)

    def _variety(m):
        return m["extra_problem_reserve"]["variety"]

    def _reuse(m):
        return m["extra_problem_reserve"]["variety"]["number_reuse"]

    def _spine(m):
        return m["teaching_format"]["objective_spine"]

    def _blocks(m):
        return m["teaching_format"]["structured_blocks"]

    teaching_mutations = {
        "format id drifted": lambda m: m["teaching_format"].update({"format_id": "teaching_guide_2"}),
        "authoring standard unnamed": lambda m: m["teaching_format"].pop("authoring_standard"),
        "unknown declaration key": lambda m: m["teaching_format"].update({"mood": "brisk"}),
        "gathered label empty": lambda m: m["teaching_format"].update(
            {"gathered_questions_label": "  "}),
        "mechanical note softened": lambda m: m["teaching_format"].update(
            {"mechanical_checks_note": "These checks keep the guide good."}),
        "graded work let back in": lambda m: m["teaching_format"].update({"graded_work": "placed"}),
        "section neutrality switched off": lambda m: m["teaching_format"].update(
            {"section_neutral": False}),
        "the spine on another role": lambda m: _spine(m).update({"objectives_role": "week_arc"}),
        "the spine's section label empty": lambda m: _spine(m).update({"section_label": "  "}),
        "a required objective section missing": lambda m: m["roles"].remove(
            _trole(m, "objective_lecture")),
        "objective sections out of order": lambda m: _trole(m, "objective_warm_up").update(
            {"order_index": 155}),
        "an advisory section made required": lambda m: _trole(m, "objective_notes_space").update(
            {"applicability": "required"}),
        "a meeting section added": lambda m: m["roles"].append(dict(
            next(r for r in canonical["roles"] if r["role_id"] == "meeting_prompts"),
            order_index=205)),
        "a conditional overview section": lambda m: _trole(m, "shared_example").update(
            {"applicability": "conditional", "condition_id": "projection_available"}),
        "a point-of-use question declared": lambda m: _trole(m, "week_arc").update(
            {"unresolved_treatment": "render_question_at_point_of_use"}),
        "a meeting-scoped control on a section": lambda m: _trole(m, "week_arc").update(
            {"allowed_controls": ["class_time_stance", "interaction_model", "meeting_emphasis"]}),
        "a per-claim cue declared": lambda m: m["presentation"].update(
            {"drafted_point_of_use_cue": "Draft - check the numbers before class."}),
        "review line without the caution": lambda m: m["presentation"].update(
            {"status_banner": "Instructor review copy. Everything below is drafted and unreviewed, "
                              "and nothing here has been approved for teaching use."}),
        "review line without unreviewed": lambda m: m["presentation"].update(
            {"status_banner": "Instructor review copy. Nothing here has been approved for teaching "
                              "use. Check the numbers before class."}),
        "problem grammar widened": lambda m: m["extra_problem_reserve"]["problem_fields"].append(
            "posture"),
        "a per-meeting reserve floor declared": lambda m: m["extra_problem_reserve"].update(
            {"min_per_meeting": 2}),
        "the per-objective floor at zero": lambda m: m["extra_problem_reserve"].update(
            {"min_per_objective": 0}),
        "the weekly floor below six": lambda m: m["extra_problem_reserve"].update({"min_total": 5}),
        "task types altered": lambda m: m["extra_problem_reserve"].update(
            {"task_types": ["compute", "interpret", "classify"]}),
        "levels altered": lambda m: m["extra_problem_reserve"].update(
            {"levels": ["quick", "standard", "harder"]}),
        "variety weakened to two task types": lambda m: _variety(m).update({"min_task_types": 2}),
        "variety weakened above half": lambda m: _variety(m).update({"max_task_type_share": 0.6}),
        "reuse threshold weakened to four": lambda m: _reuse(m).update({"threshold": 4}),
        "a reuse comparison dropped": lambda m: _reuse(m).update(
            {"compared_with": ["worked_examples", "public_page"]}),
        "an unknown ignore rule": lambda m: _reuse(m).update({"ignores": ["all_numbers"]}),
        "variety relabelled as a teaching judgment": lambda m: _variety(m).update(
            {"rule_kind": "pedagogical"}),
        "distinct settings switched off": lambda m: _variety(m).update({"distinct_settings": False}),
        "objectives not numbered": lambda m: _trole(m, "week_learning_goals").update(
            {"render_as": "list"}),
        "objectives from the syllabus": lambda m: _trole(m, "week_learning_goals").update(
            {"allowed_sources": ["syllabus"]}),
        "objectives without their floor": lambda m: _trole(m, "week_learning_goals").pop(
            "min_claims"),
        "confusions admitting the page's words": lambda m: _trole(m, "objective_confusions").update(
            {"register": "mixed", "contributing_registers": ["derived", "guide_suggestion"],
             "child_claim_attribution": "required", "allowed_sources": ["public_course"]}),
        "confusions without student_says": lambda m: _trole(m, "objective_confusions").pop(
            "claim_extensions"),
        "a quick check not labeled ungraded": lambda m: _trole(m, "objective_quick_check").update(
            {"label": "Quick check"}),
        "a quick check that repeats its own lead-in": lambda m: _trole(
            m, "objective_quick_check").update({"lead_in": "It is not an exit ticket: nothing is "
                                                          "handed in or graded."}),
        "claim extension outside the vocabulary": lambda m: _trole(m, "objective_lecture").update(
            {"claim_extensions": ["subheading", "problem_refs"]}),
        "extension on a role with no drafted claim": lambda m: _trole(
            m, "week_learning_goals").update({"claim_extensions": ["board"]}),
        "homework without the separation screen": lambda m: _trole(
            m, "homework_questions").pop("content_screen"),
        "worked examples hosted by another role": lambda m: _blocks(m)["worked_examples"].update(
            {"role_id": "objective_lecture"}),
        "worked-example floor of zero": lambda m: _blocks(m)["worked_examples"].update(
            {"min_per_objective": 0}),
        "two quick checks per objective": lambda m: _blocks(m)["quick_check"].update(
            {"per_objective": 2}),
        "a lead-in that is not one short line": lambda m: _trole(m, "week_learning_goals").update(
            {"lead_in": "x" * 400}),
        "an unknown render word": lambda m: _trole(m, "objective_lecture").update(
            {"render_as": "table"}),
        "a day of the week in a label": lambda m: _trole(m, "objective_warm_up").update(
            {"label": "Monday warm-up"}),
        "class minutes in a lead-in": lambda m: _trole(m, "week_learning_goals").update(
            {"lead_in": "In fifty minutes, students should be able to:"}),
        # corrective 002
        "the week map undeclared": lambda m: m["teaching_format"].pop("week_map"),
        "the week map's lead without the quick-check statement": lambda m: m["teaching_format"][
            "week_map"].update({"lead_in": "Each objective's section at a glance."}),
        "class minutes in the week map's lead": lambda m: m["teaching_format"]["week_map"].update(
            {"lead_in": "Plan about twenty minutes for each objective. A quick check is not an exit "
                        "ticket, and nothing is handed in or graded."}),
        "a class count in a place to stop": lambda m: m["teaching_format"]["stopping_points"].update(
            {"label": "End of the first class"}),
        "a day in the week map's label": lambda m: m["teaching_format"]["week_map"].update(
            {"label": "Monday map"}),
        "places to stop undeclared": lambda m: m["teaching_format"].pop("stopping_points"),
        "takeaways not required": lambda m: m["teaching_format"]["takeaways"].update(
            {"required_at_every_objective": False}),
        "takeaways hosted by another role": lambda m: m["teaching_format"]["takeaways"].update(
            {"role_id": "objective_lecture"}),
        "the takeaways section missing": lambda m: m["roles"].remove(
            _trole(m, "objective_takeaways")),
        "one takeaway allowed": lambda m: _trole(m, "objective_takeaways").update({"min_claims": 1}),
        "four takeaways allowed": lambda m: _trole(m, "objective_takeaways").update(
            {"max_claims": 4}),
        "a takeaway carrying an extension": lambda m: _trole(m, "objective_takeaways").update(
            {"claim_extensions": ["board"]}),
        "takeaways after the warm-up": lambda m: _trole(m, "objective_takeaways").update(
            {"order_index": 115}),
        "the warm-up without its week-map topic": lambda m: _trole(m, "objective_warm_up").update(
            {"claim_extensions": ["board"]}),
        "a topic on another role": lambda m: _trole(m, "objective_lecture").update(
            {"claim_extensions": ["subheading", "board", "topic"]}),
        "the shared example in three objectives": lambda m: m["teaching_format"].update(
            {"shared_example_max_objectives": 3}),
        "honest claims switched off": lambda m: m["teaching_format"].update(
            {"honest_claims": "anything_goes"}),
        "self-contained problems switched off": lambda m: m["teaching_format"].update(
            {"self_contained_problems": False}),
        "materials drawing on the syllabus": lambda m: _trole(m, "week_materials").update(
            {"allowed_sources": ["public_course", "syllabus"]}),
        "the quiet-room control read again": lambda m: _trole(m, "week_arc").update(
            {"contributing_registers": ["derived", "selected", "guide_suggestion"],
             "allowed_controls": ["interaction_model"]}),
        "the site's role read by a section": lambda m: _trole(m, "week_arc").update(
            {"contributing_registers": ["derived", "selected", "guide_suggestion"],
             "allowed_controls": ["site_role"]}),
        "the real-data field out of the grammar": lambda m: m["extra_problem_reserve"][
            "problem_fields"].remove("data_source"),
    }
    for name, mutate in teaching_mutations.items():
        m = copy.deepcopy(teaching)
        try:
            mutate(m)
        except Exception as e:  # noqa: BLE001
            errs.append("teaching-format mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m):
            errs.append("teaching-format mutation not caught: %s" % name)

    # the FIRST format's closed grammar does not widen because a second format exists
    def _role(m, rid):
        return next(r for r in m["roles"] if r["role_id"] == rid)
    first_format_mutations = {
        "min_claims on a first-format role": lambda m: _role(m, "meeting_prompts").update(
            {"min_claims": 1}),
        "a numbered render on a first-format role": lambda m: _role(m, "meeting_prompts").update(
            {"render_as": "numbered"}),
        "a claim extension on a first-format role": lambda m: _role(m, "meeting_flow").update(
            {"claim_extensions": ["board"]}),
        "a teaching reserve key on a first-format record": lambda m: m["extra_problem_reserve"]
        .update({"levels": list(tfmt.LEVELS)}),
        "the teaching problem grammar on a first-format record": lambda m: m[
            "extra_problem_reserve"].update({"problem_fields": list(tfmt.PROBLEM_FIELDS)}),
        "a per-objective floor on a first-format record": lambda m: m["extra_problem_reserve"]
        .update({"min_per_objective": 1}),
        "an objective-scope role on a first-format record": lambda m: _role(
            m, "meeting_prompts").update({"scope": "objective"}),
        "no per-meeting floor on a first-format record": lambda m: m["extra_problem_reserve"].pop(
            "min_per_meeting"),
    }
    for name, mutate in first_format_mutations.items():
        m = copy.deepcopy(canonical)
        try:
            mutate(m)
        except Exception as e:  # noqa: BLE001
            errs.append("first-format mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m):
            errs.append("first-format mutation not caught (the closed grammar widened): %s" % name)
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a weekly_instructor_guide_profile YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_profile self-test: %s" % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
