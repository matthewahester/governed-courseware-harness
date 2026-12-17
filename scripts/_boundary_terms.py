#!/usr/bin/env python3
"""curriculum-agent-v3 — the SHARED boundary CORE: the private/boundary lexicons for the public-artifact leak
gates (Tranche 4B1) PLUS the three-surface (public/private/LMS) decision model (Tranche 5A). ONE source of
truth so the leak scanners (check:public_boundary_scan and every future private/AP scanner) and the
surface-decision model (check:boundary_model) cannot drift into parallel, divergent implementations. Not a
check itself (no record); imported by scripts/check_public_boundary_scan.py, scripts/check_boundary_model.py,
and the shell/outline/template/accessibility checkers.

The lexicons are a HEURISTIC default-deny surface for SYNTHETIC artifacts; a hit is boundary EVIDENCE, never
human release authority, and the genuinely ambiguous boundary call stays human-reserved. The model is
documented in docs/boundary-model.md.
"""

# forbidden mapping KEYS anywhere in a public artifact or a template profile — private assessment content that
# must never sit on a public surface (matched exactly, case-insensitively, at any depth).
PRIVATE_FIELDS = {
    "key", "keys", "answer_key", "answer_keys", "grading_key", "grading_keys", "item_text", "item_stem",
    "stem", "stems", "options", "distractors", "solution", "solutions", "points", "point_value",
    "point_values", "points_per_item", "correct_answer", "correct_answers", "due_date", "due_dates",
    "rubric", "rubric_detail", "scoring_detail", "bank_item", "bank_items", "secure_variant",
    "secure_variants", "secure_exam", "secure_exams",
    # answer sheets, grades, and student PII must never sit on a public surface
    "answers", "grades", "gradebook", "gradebooks", "roster", "rosters", "student_roster", "student_rosters",
    "student_data",
    # model/worked answers + mark schemes (unambiguously private key material)
    "model_answer", "model_answers", "worked_solution", "worked_solutions", "mark_scheme", "marking_scheme",
    "answer_sheet", "expected_result", "expected_results",
    # LMS mechanics (submission/gradebook integration) — never on a public surface, never in an AP student draft
    "lms_id", "lms_url", "lms_assignment_id", "canvas_id", "blackboard_id", "moodle_id", "submission_url",
    "assignment_url", "gradebook_sync",
}

# private PATH substrings never allowed on a public surface / render allow-list / nav target (case-insensitive).
PRIVATE_PATHS = ("/lms/", "assessment_production/", "_state/", "run_reports/", "bank/", "item_bank/",
                 "_key.", "-key.", "/keys", "answer-key", "answer_key", "solutions/", "solution/", "_secure")

# private PATH SEGMENTS (an exact "/"- or "."-delimited component) never allowed on a public surface — catches
# a bare directory (e.g. "solutions", "keys") that carries no trailing slash to match PRIVATE_PATHS. Kept to
# UNAMBIGUOUS private-content names only; lane/dir names (assessment_production, lms, bank) stay covered by the
# slash-form PRIVATE_PATHS so a legitimate `owner: assessment_production` value is not mis-flagged as a path.
PRIVATE_SEGMENTS = {"solutions", "solution", "keys", "key", "secure", "answer-key"}


def path_leaks(value):
    """Return the private-path hits in one string value (substring PRIVATE_PATHS + exact path SEGMENTS)."""
    low = str(value).lower()
    hits = [p for p in PRIVATE_PATHS if p in low]
    segs = set(low.replace("\\", "/").replace(".", "/").split("/"))
    hits += ["segment:%s" % s for s in sorted(segs & PRIVATE_SEGMENTS)]
    return hits

# graded-content phrases scanned in NON-prose value fields (a hit is a leak).
CONTENT_LEAKS = ("answer key", "answer_key", "answer-key", "due date", "due_date", "item stem", "distractor",
                 "secure variant", "secure exam", "points per item", "submission contract", "grading rubric",
                 "grading key", "solution is", "correct answer")

# HIGH-CONFIDENCE leak phrases scanned EVEN IN prose fields — unambiguous private content that cannot be
# excused by a descriptive field name (an overview/summary/description may not carry these).
HIGH_CONFIDENCE_LEAKS = ("answer key", "answer-key", "solution is", "correct answer", "grading key")

# EXACT field names (lowercased) whose free-text VALUE may legitimately NAME private content to prohibit it or
# defer it to the LMS (e.g. "the LMS is authoritative for due dates"). These are scanned for the
# HIGH_CONFIDENCE_LEAKS only, not the softer CONTENT_LEAKS. It is an EXACT whitelist — a field merely
# CONTAINING "summary"/"overview" (e.g. answer_summary, key_description) does NOT inherit the exemption.
PROSE_FIELDS = {
    "note", "boundary_note", "public_private_boundary_note", "lms_authoritative_note", "limitations",
    "public_prep_path", "assessment_overview_descriptive", "public_policy_summary", "outcomes_overview",
    "course_identity_summary", "summary", "structural_rule", "safety_rule", "ownership_rule",
    "reconciliation_rule", "reason", "gloss", "purpose", "footer_note", "note_to_self",
}


# =====================================================================================================
# THREE-SURFACE BOUNDARY DECISION MODEL (Tranche 5A) — docs/boundary-model.md
# The public / private / LMS surfaces are DISTINCT. A decision to place/read content across them is
# DEFAULT-DENY: it is allowed only when the target surface and the authorization are affirmatively
# compatible AND no protected content crosses to a wider surface. This same core serves the public leak
# scan today and future private/AP operations, so there is one model, not parallel ones.
# =====================================================================================================
import os as _os
import sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _control_model import AUTH_RANK  # noqa: E402  the run-authorization ladder — ONE source (no drift)

SURFACES = ("public", "private", "lms")
CONTENT_CLASSES = ("public", "private", "lms")
# a write to a surface needs at least its floor authorization (default-deny).
SURFACE_MIN_AUTH = {"private": "produce_private", "public": "promote_public", "lms": "release"}

# --- OWNER LANE -> PERMITTED SURFACES (the single source of truth) -----------------------------------
# OWNER and SURFACE are ORTHOGONAL: ownership answers who is RESPONSIBLE for an artifact, surface answers
# who may SEE it. Two copies of a 1:1 map (`authoring -> public`, `assessment_production -> private`) used
# to live in scripts/polish_resolver.py and scripts/polish_engine.py, and that map silently made "not
# student-facing" imply "assessment-owned" — so a private instructor guide, which is course material with no
# graded content in it at all, could only be written by the lane that owns keys and rubrics.
#
# That was narrower than this repository's own doctrine. docs/boundary-model.md section 1 has always defined
# the private surface as "Authoring/AP planning + graded internals", and docs/run-model.md section 6 has
# always described Authoring as DRAFTING PRIVATELY and promoting. The code was behind the doctrine, not the
# other way round, so widening it corrects an implementation rather than relaxing a boundary.
#
# WHAT IS UNCHANGED. Nothing private reaches a public surface. `lms` is permitted to NO lane, because release
# and LMS publication are human-reserved (OPERATING_RULES section 8). Every surface keeps its authorization
# floor above, so an Authoring PRIVATE write is a LOWER authorization than promoting public, never a higher
# one — permitting it escalates nothing.
#
# WHAT SEPARATES THE OWNERS now that the surface does not do it alone (docs/run-model.md section 3a):
# PATH (an authoring batch may not write a private ASSESSMENT path), GRANT (the named private-content grant
# stays keyed to the AP LANE, never to the private surface), and the AUTHORIZATION FLOOR above.
#
# It lives HERE, beside SURFACES and SURFACE_MIN_AUTH, so the resolver (resolution time) and the engine
# (write time) read ONE map and cannot drift into two.
LANE_PERMITTED_SURFACES = {
    "authoring": ("public", "private"),
    "assessment_production": ("private",),
}


def lane_may_target(lane, target_surface):
    """True iff `lane` is a governed owner lane permitted to write `target_surface`. Default-deny: an
    unknown lane or an unpermitted surface is False, never a pass-through."""
    return target_surface in LANE_PERMITTED_SURFACES.get(lane, ())

# the PROTECTED private/assessment content taxonomy (the categories the boundary protects), grouped for
# documentation + future private scanners. Every term below is drawn from the ENFORCED lexicons
# (PRIVATE_FIELDS field names + the underscore-normalized CONTENT_LEAKS phrases) — it is a grouping of the
# enforced terms, NOT a parallel list. check:boundary_model asserts this subset relation so the taxonomy can
# never silently drift from what the leak scan actually enforces.
PROTECTED_CONTENT = {
    "answer_keys": ("key", "keys", "answer_key", "answer_keys", "grading_key", "correct_answer", "solution", "solutions"),
    "rubrics": ("rubric", "rubric_detail", "scoring_detail"),
    "secure_items": ("secure_variant", "secure_variants", "secure_exam", "secure_exams", "bank_item", "bank_items"),
    "point_values": ("points", "point_value", "point_values", "points_per_item"),
    "due_dates": ("due_date", "due_dates"),
    "submission_mechanics": ("submission_contract",),
    "student_records": ("roster", "rosters", "student_roster", "student_rosters", "grades", "gradebook",
                        "gradebooks", "student_data", "answers"),
    "private_assessment_internals": ("item_text", "item_stem", "stem", "stems", "options", "distractors"),
}
PROTECTED_CATEGORIES = tuple(PROTECTED_CONTENT.keys())


def enforced_lexicon():
    """The set of ENFORCED private terms the leak scan actually matches (PRIVATE_FIELDS field names + the
    underscore-normalized CONTENT_LEAKS phrases). PROTECTED_CONTENT must be a subset of this — the drift guard
    check:boundary_model asserts it."""
    return set(PRIVATE_FIELDS) | {c.replace(" ", "_").replace("-", "_") for c in CONTENT_LEAKS}


def surface_decision(target_surface, authorization, content_class="public",
                     private_read_grant=False, accessibility_need=False, ambiguous=False):
    """Return the boundary decision for placing/reading `content_class` content on `target_surface` under
    `authorization`: one of "allow" | "deny" | "human_reserved". DEFAULT-DENY. Certifies nothing; a "deny" is
    a stop-and-flag boundary EVIDENCE outcome and a "human_reserved" is not an automated allow.

    Rules (in order):
      0. an unknown surface/authorization/content_class -> deny (fail closed);
      1. an AMBIGUOUS boundary call -> human_reserved (never auto-allowed);
      2. private/LMS content targeting a PUBLIC surface -> deny; accessibility_need NEVER overrides this;
      3. touching private/LMS content requires an EXPLICIT private-content READ grant -> deny otherwise
         (read is distinct from write: a general write authorization never implies private read);
      4. DEFAULT-DENY unless authorization is affirmatively compatible with the target surface;
      5. LMS publication is a human-reserved release act -> human_reserved.
    """
    content_class = str(content_class or "").strip().lower()
    target_surface = str(target_surface or "").strip().lower()
    authorization = str(authorization or "").strip().lower()
    # fail closed on ANY unrecognized surface / authorization / content_class (an unknown or mis-cased
    # content_class must never be treated as non-protected — that would fail OPEN).
    if target_surface not in SURFACES or authorization not in AUTH_RANK or content_class not in CONTENT_CLASSES:
        return "deny"
    if ambiguous:
        return "human_reserved"
    if content_class in ("private", "lms") and target_surface == "public":
        return "deny"                                   # accessibility_need is deliberately NOT consulted here
    if content_class in ("private", "lms") and not private_read_grant:
        return "deny"                                   # read != write
    if AUTH_RANK[authorization] < AUTH_RANK[SURFACE_MIN_AUTH[target_surface]]:
        return "deny"                                   # default-deny: not affirmatively compatible
    if target_surface == "lms":
        return "human_reserved"                         # LMS publication is human-reserved
    return "allow"


# PUBLIC render / export output directories — a path with any of these as a "/"- or "\"-delimited SEGMENT (or
# a leading prefix) is a public render/export surface. Segment-matching (not slash-substring) so a repo-ROOT
# `docs/` or `_book/` is caught while a private root like `course_build/` (which merely CONTAINS "build") is
# not. Shared so the AP private-boundary scan and any future render gate use ONE taxonomy (no drift).
PUBLIC_RENDER_SEGMENTS = {"_site", "_book", "docs", "public", "render", "rendered", "export", "exports",
                         "dist", "site", "gh-pages", "_freeze", "_output", "_public"}


def on_public_render_surface(path):
    """True if `path` sits on a PUBLIC render/export surface (a render-output directory). Segment-based +
    prefix-based, so a repo-root `docs/x.html` / `_book/x.html` is caught but a private `course_build/...`
    (which only contains the substring "build") is not. Evidence only — a hit is a boundary leak to flag."""
    low = str(path or "").strip().lower().replace("\\", "/")
    segs = [s for s in low.split("/") if s]
    return bool(segs) and (any(s in PUBLIC_RENDER_SEGMENTS for s in segs) or "_quarto" in low)


import posixpath as _posixpath  # noqa: E402


def normalize_path(p):
    """Canonical POSIX path-equality normalization — collapses ``.``, ``..``, ``//`` and backslashes to one
    form. ONE source of truth so sibling checkers that compare/contain paths (delivery, instructor-companion)
    cannot drift into divergent normalization (a ``./`` or ``//`` spelling must not evade an overlap/root gate)."""
    return _posixpath.normpath(str(p or "").strip().replace("\\", "/")).rstrip("/")


_MEMBER_PATH_KEYS = ("path", "ref", "artifact", "member", "file")


def extract_member_paths(node):
    """Normalize an inventory (a list of path strings, or {path|ref|artifact|member|file} dicts) into
    ``(normalized_paths, unrecognized_count)``. A dict entry carrying NONE of the recognized path keys is
    UNRECOGNIZED — the caller must FAIL CLOSED on it (a silently dropped entry escapes every path gate). ONE
    shared extractor so the recognized-key set cannot diverge between sibling checkers."""
    out, unrecognized = [], 0
    for m in (node or []):
        if isinstance(m, dict):
            v = ""
            for k in _MEMBER_PATH_KEYS:
                if str(m.get(k) or "").strip():
                    v = str(m.get(k)).strip()
                    break
            if v:
                out.append(normalize_path(v))
            else:
                unrecognized += 1
        elif str(m or "").strip():
            out.append(normalize_path(m))
    return out, unrecognized
