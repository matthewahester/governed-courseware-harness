#!/usr/bin/env python3
"""check:weekly_instructor_guide_document — attribution and shape against the PINNED PROFILES.

CANDIDATE checker of the Weekly Instructor Guide kernel (corrective mission V01-002;
product-reconciled under CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-003; the
displayed-pacing scan's read surface corrected under CURR-ASSESSMENT-GUIDE-METADATA-V01-003 to the
whole printed surface `_printed_surface` enumerates, with a verdict that names what was read; the
named-assessment timing rule applied uniformly to meetings without a time plan under
CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001). Validates
one Weekly Instructor Guide document record (contract:weekly_instructor_guide_document) AGAINST
THE AUTHORITATIVE CONTENT PROFILE (contract:weekly_instructor_guide_profile) and, for its visuals,
the PINNED PRINT PROFILE's closed primitive vocabulary: the profiles — never the document — own
the allowed role identities, order, labels, multiplicity, applicability, machine-evaluable
conditions, body-versus-record-only treatment, contributing registers, source authorities,
human-control relationships, prompt bounds, notes posture, reserve floor, and visual permissions.
A `selected` claim must be a DETERMINISTIC PROJECTION of one carried human decision — exact text
after one narrow normalization — never a paraphrase and never model judgment. The document is
OFFERING-BOUND: course, offering, term, week, and meetings agree with the plan exactly; dates and
times reach the page only through the plan's schedule-derived instances; and the printed surface
carries no LMS shell, office hours, room, due-date phrase, student data, internal language, or
person the plan does not explicitly carry. Also validates, when given the composed markdown, the
RENDERED half: profile-labeled headings, every body claim printed, no record-only claim printed,
the point-of-use cue where a drafted mathematical claim is read, the unresolved questions rendered
at their point of use, the derived chooser row per problem card, and NO dedicated feedback page.
Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _boundary_terms as bt  # noqa: E402
import _weekly_instructor_guide_screens as screens  # noqa: E402
import _weekly_teaching_guide_format as tfmt  # noqa: E402  (the second format's grammar)
import check_weekly_instructor_guide_extra_problems as epc  # noqa: E402
import check_weekly_instructor_guide_plan_structure as plan_check  # noqa: E402
import check_weekly_instructor_guide_instructor_input as input_check  # noqa: E402
import check_weekly_instructor_guide_print_profile as print_check  # noqa: E402
import check_weekly_instructor_guide_profile as profile_check  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_document"
SCHEMA = "weekly_instructor_guide_document"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")

DOC_KEYS = ("schema_type", "guide_id", "plan_ref", "plan_digest", "course", "week",
            "meeting_scopes", "dropped_meetings", "roles", "open_questions", "visuals",
            "extra_problems", "provenance_and_limits")
# `meeting_time_plans` (CURR-ASSESSMENT-GUIDE-METADATA-V01-001) and `assessment_workload`
# (V01-002): OPTIONAL, and each present exactly when the resolved plan derived it. Each must
# EQUAL the plan's block — the document carries the derivation so the page can display it, never
# a version of its own. V01-002 also reads the printed texts for time claims (see
# flow_timing_problems; since V01-003 the WHOLE printed surface `_printed_surface` enumerates —
# claims, cues, rendered questions, visual strings, labels, theme, footer, lead — never a
# narrower set): the block is the authoritative allocation, and a sentence that times an
# assessment differently, an unreadable time claim, or timed teaching that overfills the meeting
# refuses. Untimed prose is never read.
OPTIONAL_KEYS = ("assessment_refs", plan_check.TIMING_DERIVED_KEY, plan_check.WORKLOAD_DERIVED_KEY)
COURSE_KEYS = ("label", "title", "term", "offering")
COURSE_OPTIONAL = ("instructor",)
WEEK_KEYS = ("number", "theme")
REGISTERS = ("derived", "selected", "guide_suggestion", "common")
PRESENTATIONS = ("body", "record_only")
ROLE_STATUSES = ("satisfied", "unsatisfied_unselected", "not_applicable", "omitted_advisory")
ROLE_KEYS = ("role_id", "scope", "status", "reason", "claims")
CLAIM_KEYS = ("claim_id", "register", "text", "presentation", "source_ref", "decision_ref",
              "drafted", "mathematical", "unverified", "point_of_use_cue",
              "stands_beside_question")
QUESTION_KEYS = ("question_id", "control_ref", "meeting_scope", "question", "status")
VISUAL_KEYS = ("visual_id", "primitive", "placement", "description", "adaptation", "payload")
ADAPTATION_KEYS = ("source_concept", "preserved_information", "source_ref", "posture")
# No control set is held here (V01-005). This checker already receives the PINNED content profile,
# so it reads the governed controls from that record — the same normalizer every other consumer
# uses — and a document is measured against the authority its own plan pinned.

GUIDE_ID_RX = re.compile(r"^wig-[a-z0-9][a-z0-9.-]{2,80}$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
VISUAL_ID_RX = re.compile(r"^v-[a-z0-9][a-z0-9-]{0,40}$")
SOURCE_REF_RX = re.compile(r"^(syllabus:[a-z0-9][a-z0-9-]{0,60}|schedule|public_course:[^\s]+|"
                           r"projection(:[a-z0-9][a-z0-9-]{1,60})?|profile)$")
FORBIDDEN_RENDER_TOKENS = ("[derived]", "[selected]", "[guide_suggestion]", "[common]",
                           "[course]", "[chosen]", "[commitment]", "[yours]",
                           "from the course:", "course commitment:",
                           "a recorded instructor choice", "draft, unreviewed", "yours to fill")
# "digest" is not here (a starch digest, a restriction digest): the clean-output screen reads the same texts
# and refuses its internal phrases, such as "plan digest" and "file digest" (CURR-HARNESS-V1-UX-POLISH-001).
# "register", "governance" and "canonical" left for the same reason: a shift register, data governance and a
# canonical form are subject matter, and "register mark" or "canonical record" still refuses there
# (CURR-HARNESS-V1-FINAL-TIDY-001).
GOVERNANCE_NARRATION_TOKENS = ("harness", "resolver", "runbook", "template_profile", "control_ref",
                               "gate_status", "_state", "sha256", "approval record")
FEEDBACK_PAGE_TOKENS = ("instructor feedback", "after the week")
PROVENANCE_NEEDLES = ("draft", "unreviewed", "no review event")

normalize_statement = input_check.normalize_statement


def _source_kind(source_ref):
    s = str(source_ref or "")
    if s.startswith("syllabus:"):
        return "syllabus"
    if s == "schedule":
        return "schedule"
    if s.startswith("public_course:"):
        return "public_course"
    if s == "projection" or s.startswith("projection:"):
        return "projection"
    if s == "profile":
        return "profile"
    return None


def allowed_person_tokens_for(plan):
    """Exactly the people the PLAN explicitly carries — the optional instructor of record.
    Never inferred from any other record."""
    tokens = set()
    name = str(((plan or {}).get("course") or {}).get("instructor") or "")
    if name.strip():
        tokens.add(name.strip())
        for word in name.split():
            if len(word) >= 3:
                tokens.add(word)
    return tuple(sorted(tokens))


def evaluate_conditions(plan, projection):
    """The machine-evaluable role conditions, from the plan and the bound projection alone."""
    proj_decl = ((plan or {}).get("sources") or {}).get("assessment_projection") or {}
    weekday_by_scope = {m.get("scope_id"): m.get("weekday")
                       for m in ((plan or {}).get("meeting_instances") or [])}
    hints = {}
    for e in ((projection or {}).get("entries") or []):
        hints.setdefault(str(e.get("meeting_hint")), []).append(str(e.get("assessment_ref")))
    per_meeting = {sid: bool(hints.get(str(wd))) for sid, wd in weekday_by_scope.items()}
    return {
        "projection_available": proj_decl.get("status") == "available",
        "schedule_irregularity": bool((plan or {}).get("dropped_meetings")),
        "projection_places_assessment_at_meeting": per_meeting,
        "_weekday_by_scope": weekday_by_scope,
    }


def _visual_strings(visual):
    """Every printable string a visual carries, labeled."""
    out = []
    vid = str(visual.get("visual_id") or "?")

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, path + "." + str(k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, "%s[%d]" % (path, i))
        elif isinstance(node, str):
            out.append(("visual %s %s" % (vid, path.lstrip(".")), node))
    walk(visual.get("payload"), "payload")
    out.append(("visual %s description" % vid, str(visual.get("description") or "")))
    return out


# THE ONE ENUMERATION OF PRINTED TEXT (V01-003). `_printed_surface` is the checker's single account
# of every free text the composed page will carry; `_printed_texts` is its projection for the
# guards that need no attribution, and the displayed-pacing scan reads the SAME list — so the scan
# can never read a narrower surface than the other guards, and a surface added here is read by
# every guard at once. Each text is ATTRIBUTED structurally: a role's or a visual's scope when it is
# one of the record's declared meetings, else guide-level (`None`); nothing is guessed from words.
SURFACE_KINDS = ("claim", "cue", "open_question", "meeting_label", "week_theme",
                 "provenance_footer", "visual", "lead",
                 # the teaching format's added kind (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001): a
                 # drafted claim's board text, subheading, or student quote. A first-format record
                 # never yields it.
                 "claim_detail")


def _printed_surface(d, profile):
    """Every free text the composed page will carry, as (tag, text, scope, kind) — derived from
    the RECORD and the PROFILE, so guards run before anything is written. `scope` is the meeting
    scope_id the text is bound to, or None for a guide-level or otherwise unbound text; `kind`
    is one of SURFACE_KINDS. Dates and times are NOT here: they reach the page only through the
    plan's schedule-derived instances at composition."""
    if tfmt.teaching_format_of(profile) is not None:
        return _printed_surface_teaching(d, profile)
    out = []
    roles = profile_check.roles_by_id(profile)
    scope_ids = {str(s.get("scope_id")) for s in (d.get("meeting_scopes") or [])
                 if isinstance(s, dict)}

    def _bound(scope):
        scope = str(scope or "")
        return scope if scope in scope_ids else None

    for role in (d.get("roles") or []):
        if not isinstance(role, dict):
            continue
        prole = roles.get(role.get("role_id")) or {}
        bound = _bound(role.get("scope"))
        for claim in (role.get("claims") or []):
            if not isinstance(claim, dict):
                continue
            if claim.get("presentation") == "record_only":
                continue
            tag = "claim %s" % claim.get("claim_id")
            out.append((tag, str(claim.get("text") or ""), bound, "claim"))
            if claim.get("point_of_use_cue"):
                out.append((tag + " cue", str(claim.get("point_of_use_cue")), bound, "cue"))
        if prole.get("unresolved_treatment") == "render_question_at_point_of_use":
            for q in (d.get("open_questions") or []):
                if isinstance(q, dict) and q.get("control_ref") in (prole.get("allowed_controls") or []):
                    if str(q.get("meeting_scope") or "") == (str(role.get("scope"))
                                                            if prole.get("scope") == "meeting" else ""):
                        out.append(("open question %s" % q.get("question_id"),
                                    str(q.get("question") or ""), bound, "open_question"))
    for scope in (d.get("meeting_scopes") or []):
        if isinstance(scope, dict):
            out.append(("meeting scope %s" % scope.get("scope_id"), str(scope.get("label") or ""),
                        _bound(scope.get("scope_id")), "meeting_label"))
    out.append(("week theme", str((d.get("week") or {}).get("theme") or ""), None, "week_theme"))
    out.append(("provenance footer", str(d.get("provenance_and_limits") or ""), None,
                "provenance_footer"))
    for v in (d.get("visuals") or []):
        if isinstance(v, dict):
            bound = _bound((v.get("placement") or {}).get("scope")
                           if isinstance(v.get("placement"), dict) else None)
            for tag, text in _visual_strings(v):
                out.append((tag, text, bound, "visual"))
    lead = ((profile.get("presentation") or {}).get("unresolved_question_lead") or "")
    out.append(("unresolved-question lead", str(lead), None, "lead"))
    return out


def _printed_surface_teaching(d, profile):
    """THE SAME ENUMERATION for the teaching format (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001,
    corrective 001), with the format's differences stated rather than approximated:
      * every open question prints ONCE, in the one gathered list on the week overview, so each is
        a GUIDE-LEVEL text;
      * a drafted claim's board text, subheading, and student quote are printed texts of their claim
        (kind `claim_detail`);
      * no meeting label prints (the format has no meeting section), so none is enumerated, and a
        text bound to a learning objective is week-level, never one meeting's;
      * the worked examples and quick checks, like the extra problems, are problem texts, screened
        by the problem-text screens instead.
    The format derives no time plan, so the displayed-pacing scan never reads this surface."""
    out = []
    for role in (d.get("roles") or []):
        if not isinstance(role, dict):
            continue
        for claim in (role.get("claims") or []):
            if not isinstance(claim, dict):
                continue
            if claim.get("presentation") == "record_only":
                continue
            tag = "claim %s" % claim.get("claim_id")
            out.append((tag, str(claim.get("text") or ""), None, "claim"))
            if claim.get("point_of_use_cue"):
                out.append((tag + " cue", str(claim.get("point_of_use_cue")), None, "cue"))
            for ext in ("subheading", "board", "student_says", "topic"):
                if claim.get(ext):
                    out.append(("%s %s" % (tag, ext), str(claim.get(ext)), None, "claim_detail"))
    for q in (d.get("open_questions") or []):
        if isinstance(q, dict):
            out.append(("open question %s" % q.get("question_id"), str(q.get("question") or ""),
                        None, "open_question"))
    out.append(("week theme", str((d.get("week") or {}).get("theme") or ""), None, "week_theme"))
    out.append(("provenance footer", str(d.get("provenance_and_limits") or ""), None,
                "provenance_footer"))
    for v in (d.get("visuals") or []):
        if isinstance(v, dict):
            for tag, text in _visual_strings(v):
                out.append((tag, text, None, "visual"))
    lead = ((profile.get("presentation") or {}).get("unresolved_question_lead") or "")
    out.append(("unresolved-question lead", str(lead), None, "lead"))
    return out


def _printed_texts(d, profile):
    """Every free text the composed page will carry, labeled — the unattributed projection of
    `_printed_surface`, byte-identical to what the guards read before V01-003."""
    return [(tag, text) for tag, text, _scope, _kind in _printed_surface(d, profile)]


def _scan_private(node, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() in bt.PRIVATE_FIELDS:
                hits.append(path + str(k))
            hits += _scan_private(v, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _scan_private(v, path)
    elif isinstance(node, str):
        leaks = bt.path_leaks(node)
        if leaks:
            hits.append("%s -> %r (private path shape)" % (path.rstrip("."), node))
        low = " ".join(node.lower().split())
        for phrase in bt.HIGH_CONFIDENCE_LEAKS:
            if phrase in low:
                hits.append("%s -> carries %r" % (path.rstrip("."), phrase))
                break
    return hits


def _num(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _validate_visual_payload(visual, err):
    vid = str(visual.get("visual_id") or "?")
    primitive = visual.get("primitive")
    payload = visual.get("payload")
    tag = "visual %s" % vid
    if not isinstance(payload, dict):
        err("%s carries no payload mapping" % tag)
        return

    def closed(mapping, allowed, where):
        for k in mapping:
            if str(k) not in allowed:
                err("%s %s carries unknown key %r; the primitive grammar is closed" % (tag, where, k))

    if primitive == "ordered_card_flow":
        closed(payload, ("cards", "strip"), "payload")
        cards = payload.get("cards")
        if not isinstance(cards, list) or not (2 <= len(cards) <= 6):
            err("%s ordered_card_flow needs 2-6 cards" % tag)
        else:
            for i, c in enumerate(cards):
                if not isinstance(c, dict):
                    err("%s cards[%d] is not a mapping" % (tag, i))
                    continue
                closed(c, ("title", "subtitle", "question", "note"), "cards[%d]" % i)
                if not str(c.get("title") or "").strip():
                    err("%s cards[%d] has no title" % (tag, i))
    elif primitive == "semantic_table":
        closed(payload, ("header", "rows", "row_tags", "cell_marks", "legend"), "payload")
        header = payload.get("header")
        rows = payload.get("rows")
        if not isinstance(header, list) or not (2 <= len(header) <= 8):
            err("%s semantic_table needs a 2-8 column header" % tag)
            header = []
        if not isinstance(rows, list) or not (1 <= len(rows) <= 8):
            err("%s semantic_table needs 1-8 rows" % tag)
            rows = []
        for i, r in enumerate(rows):
            if not isinstance(r, list) or (header and len(r) != len(header)):
                err("%s rows[%d] does not match the header width" % (tag, i))
        for t in (payload.get("row_tags") or []):
            if not isinstance(t, dict) or sorted(t) != ["row_index", "tag"] or \
                    not isinstance(t.get("row_index"), int) or \
                    not (0 <= t.get("row_index") < max(len(rows), 1)) or \
                    not str(t.get("tag") or "").strip():
                err("%s carries a malformed row tag — a word-labelled emphasis names a real row" % tag)
        for m in (payload.get("cell_marks") or []):
            ok_shape = (isinstance(m, dict) and sorted(m) == ["col", "mark_label", "row"]
                        and isinstance(m.get("row"), int) and isinstance(m.get("col"), int)
                        and str(m.get("mark_label") or "").strip())
            if not ok_shape or not (0 <= m.get("row") < max(len(rows), 1)) or \
                    (header and not (0 <= m.get("col") < len(header))):
                err("%s carries a malformed cell mark — a word-labelled emphasis names a real cell" % tag)
        for i, k in enumerate(payload.get("legend") or []):
            if not isinstance(k, str) or not k.strip():
                err("%s legend[%d] must be a non-empty line of real text" % (tag, i))
    elif primitive == "card_grid":
        closed(payload, ("cards",), "payload")
        cards = payload.get("cards")
        if not isinstance(cards, list) or not (2 <= len(cards) <= 8):
            err("%s card_grid needs 2-8 cards" % tag)
        else:
            for i, c in enumerate(cards):
                if not isinstance(c, dict):
                    err("%s cards[%d] is not a mapping" % (tag, i))
                    continue
                closed(c, ("eyebrow", "title", "line1", "line2"), "cards[%d]" % i)
                for f in ("eyebrow", "title", "line1"):
                    if not str(c.get(f) or "").strip():
                        err("%s cards[%d] has no %s" % (tag, i, f))
    elif primitive == "comparison_plot":
        closed(payload, ("axis", "marker", "tracks"), "payload")
        axis = payload.get("axis")
        lo = hi = None
        if not isinstance(axis, dict) or sorted(axis) != ["max", "min", "ticks"]:
            err("%s comparison_plot needs axis {min, max, ticks}" % tag)
        else:
            lo, hi = axis.get("min"), axis.get("max")
            if not (_num(lo) and _num(hi) and float(hi) > float(lo)):
                err("%s axis bounds are not an increasing numeric range" % tag)
                lo = hi = None
            ticks = axis.get("ticks")
            if not isinstance(ticks, list) or not (2 <= len(ticks) <= 8) or \
                    any(not _num(t) for t in ticks) or \
                    (lo is not None and any(not (float(lo) <= float(t) <= float(hi)) for t in ticks)):
                err("%s axis ticks must be 2-8 numbers inside the axis range" % tag)
        marker = payload.get("marker")
        if marker is not None:
            if not isinstance(marker, dict) or sorted(marker) != ["label", "value"] or \
                    not str(marker.get("label") or "").strip() or not _num(marker.get("value")):
                err("%s marker must be {label, value} with a real text label — a reference line "
                    "carries a word, never hue alone" % tag)
            elif lo is not None and not (float(lo) <= float(marker.get("value")) <= float(hi)):
                err("%s marker value sits outside the axis" % tag)
        tracks = payload.get("tracks")
        if not isinstance(tracks, list) or not (1 <= len(tracks) <= 4):
            err("%s comparison_plot needs 1-4 named tracks" % tag)
        else:
            for i, t in enumerate(tracks):
                if not isinstance(t, dict):
                    err("%s tracks[%d] is not a mapping" % (tag, i))
                    continue
                closed(t, ("name", "values", "note"), "tracks[%d]" % i)
                if not str(t.get("name") or "").strip():
                    err("%s tracks[%d] has no name" % (tag, i))
                values = t.get("values")
                if not isinstance(values, list) or not (1 <= len(values) <= 15) or \
                        any(not _num(v) for v in values):
                    err("%s tracks[%d] values must be 1-15 numbers" % (tag, i))
                elif lo is not None and any(not (float(lo) <= float(v) <= float(hi)) for v in values):
                    err("%s tracks[%d] carries a value outside the axis — a point off the scale "
                        "is a drawing error, not data" % (tag, i))
    elif primitive == tfmt.CAUSAL_DIAGRAM:
        # (0.2.0) admitted only where the pinned print profile's vocabulary carries it: the calm layout
        for problem in tfmt.causal_diagram_problems(payload, tag):
            err(problem)
    elif primitive == "reasoning_ladder":
        closed(payload, ("rungs",), "payload")
        rungs = payload.get("rungs")
        if not isinstance(rungs, list) or not (2 <= len(rungs) <= 6):
            err("%s reasoning_ladder needs 2-6 rungs" % tag)
        else:
            for i, r in enumerate(rungs):
                if not isinstance(r, dict):
                    err("%s rungs[%d] is not a mapping" % (tag, i))
                    continue
                closed(r, ("step_label", "text", "note"), "rungs[%d]" % i)
                for f in ("step_label", "text"):
                    if not str(r.get(f) or "").strip():
                        err("%s rungs[%d] has no %s" % (tag, i, f))


# =====================================================================================================
# THE DISPLAYED PACING ACROSS EVERY PRINTED TEXT (mission CURR-ASSESSMENT-GUIDE-METADATA-V01-002,
# finding 3; the read SURFACE corrected at V01-003)
#
# The structured time plan is the AUTHORITATIVE allocation. Every printed text the checker
# enumerates (`_printed_surface`: claim texts, point-of-use cues, rendered open questions, visual
# strings, meeting labels, the week theme, the provenance footer, the unresolved-question lead) is
# read sentence by sentence for TIME CLAIMS; untimed prose (no minute or hour figure) is never read
# and stays flexible. On a meeting that carries a time plan, a sentence bound to that meeting which
# names an in-class allocated assessment (by its public label or its family word) and states
# minutes must state the allocation's own figures (the sitting, the handling minutes, or their
# sum) — "quiz first, about 12 minutes" beside a 15-minute allocation is a TIMING CONTRADICTION,
# whether it stands in the flow, a cue, a question, or a visual. Every other minute figure bound to
# the page is declared teaching or activity time, and that sum plus the block's set-aside minutes
# may not exceed the meeting's span (OVERFILLED FLOW). A time-like claim that cannot be read as ONE
# whole figure — a range, a vague quantity, a bare "minutes" — is UNVERIFIABLE TIMING and refuses;
# it is never reported as checked. A timed sentence anywhere naming an entry whose setting the
# assessment plan does not declare refuses (SETTING UNDECLARED). Out-of-class workload is not
# attributed: minutes in a sentence that names it (handing homework back) are class activity like
# any other. A meeting without a time plan has no meeting budget to check — its teaching minutes
# are never summed against its length — and the verdict says so (see the named rule below).
#
# V01-003: a GUIDE-LEVEL sentence (the overview page's roles and questions, guide-placed visuals,
# the week theme, the footer, the lead — everything not bound to one meeting) that names exactly
# one allocated in-class assessment is held to THAT allocation under the same rule ("Friday's quiz
# takes 12 minutes" on the overview page refuses); one that names none has no meeting to be summed
# into and no allocation to be held to, so it is carried in the verdict, with its location and
# text, as NOT checked against any meeting — never refused silently, never reported as checked.
# The verdict names what was read (an inventory per surface kind), so a "checked" meeting is a
# meeting whose every enumerated printed text was read. All of it is a pure function of the guide
# record and the pinned profile, so the run report's recomposition and the package check's
# re-measurement cannot drift from the bytes.
#
# CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 (2026-09-22): THE NAMED RULE, UNIFORMLY. A sentence
# bound to a meeting WITHOUT a time plan is treated exactly as a guide-level sentence: naming one
# allocated in-class assessment, it is held to THAT assessment's allocation (TIMING CONTRADICTION
# otherwise — the V01-003 review's "Wednesday cue: quiz first, about 12 minutes" beside Friday's
# 15-minute allocation now refuses), an unreadable figure or two allocated names beside a figure
# is UNVERIFIABLE TIMING, and a sentence naming none is carried in the verdict, with its location,
# as NOT checked. That checks a named DURATION only — never that the assessment belongs on that
# page, never a move, and never a budget the meeting does not have — so the meeting's verdict stays
# `not_checked`, and it now names what was read, how many named claims agreed with their
# allocations, and which timed sentences were not checked. Before this mission such a page's timed
# sentences were read for SETTING UNDECLARED only.
# =====================================================================================================
_NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
                 "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
                 "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
                 "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
                 "sixty": 60}
_UNIT_RX = re.compile(r"\b(minutes?|mins?|hours?|hrs?)\b", re.I)
_FIGURE_RX = re.compile(r"(\d{1,3}|" + "|".join(_NUMBER_WORDS) + r")\s*[-\u2013]?\s*$", re.I)
_RANGE_RX = re.compile(r"(\d{1,3}|" + "|".join(_NUMBER_WORDS) + r")\s*(?:-|\u2013|to|or)\s*(\d{1,3}|"
                       + "|".join(_NUMBER_WORDS) + r")\s*[-\u2013]?\s*$", re.I)
_HOUR_PHRASE_RX = re.compile(r"(half an|an|a quarter|a half|a quarter of an|half)\s*$", re.I)
_SENTENCE_SPLIT_RX = re.compile(r"(?<=[.!?;])\s+")
# adjectival compounds are not claims
_NOT_CLAIMS = ("minute-by-minute", "minute by minute", "last-minute", "last minute")
_FAMILY_WORDS = {"exit_ticket": ("exit ticket", "exit tickets"), "quiz": ("quiz", "quizzes"),
                 "exam": ("exam", "exams", "midterm", "final exam"),
                 "homework": ("homework", "problem set", "problem sets"),
                 "worksheet": ("worksheet", "worksheets"), "project": ("project", "projects")}


def _time_claims(sentence):
    """(figures, unreadable): every whole-minute figure a sentence states, and the phrases it
    states that cannot be read as one whole figure."""
    text = sentence
    for phrase in _NOT_CLAIMS:
        text = re.sub(re.escape(phrase), " ", text, flags=re.I)
    figures, unreadable = [], []
    for m in _UNIT_RX.finditer(text):
        before = text[:m.start()]
        unit = m.group(1).lower()
        scale = 60 if unit.startswith("h") else 1
        if _RANGE_RX.search(before):
            unreadable.append(text[max(0, m.start() - 24):m.end()].strip())
            continue
        fig = _FIGURE_RX.search(before)
        if fig:
            token = fig.group(1).lower()
            value = int(token) if token.isdigit() else _NUMBER_WORDS[token]
            figures.append(value * scale)
            continue
        if scale == 60:
            hp = _HOUR_PHRASE_RX.search(before)
            if hp:
                phrase = hp.group(1).lower()
                figures.append({"half an": 30, "half": 30, "a half": 30, "an": 60,
                                "a quarter": 15, "a quarter of an": 15}[phrase])
                continue
        unreadable.append(text[max(0, m.start() - 24):m.end()].strip())
    return figures, unreadable


def _names(sentence, label, family):
    low = " ".join(sentence.lower().split())
    if label and re.search(r"\b%s\b" % re.escape(str(label).lower()), low):
        return True
    for word in _FAMILY_WORDS.get(str(family), ()):
        if re.search(r"\b%s\b" % re.escape(word), low):
            return True
    return False


# what the verdict counts, per surface kind, so the run report can name what was read
_INVENTORY_KEY = {"claim": "claims", "cue": "cues", "open_question": "open_questions",
                  "visual": "visual_strings", "meeting_label": "meeting_label",
                  "week_theme": "week_theme", "provenance_footer": "provenance_footer",
                  "lead": "lead"}
MEETING_READ_KINDS = ("claim", "cue", "open_question", "visual", "meeting_label")
GUIDE_READ_KINDS = ("claim", "cue", "open_question", "visual", "week_theme",
                    "provenance_footer", "lead")
GUIDE_LEVEL_LABEL = "guide-level"


def _admissible_figures(allocation):
    sitting = allocation.get("sitting_minutes")
    transition = allocation.get("transition_minutes") or 0
    return sitting, transition, ({sitting, sitting + transition}
                                 | ({transition} if transition else set()))


def _flow_timing_scan(d, profile):
    """(problems, verdicts) over the guide record and the pinned profile — read from the SAME
    printed surface every other printed-text guard reads (`_printed_surface`)."""
    problems, verdicts = [], []
    time_plans = d.get(plan_check.TIMING_DERIVED_KEY)
    workload = d.get(plan_check.WORKLOAD_DERIVED_KEY)
    if time_plans is None and workload is None:
        return problems, verdicts
    if not isinstance(time_plans, list):
        time_plans = []
    if not isinstance(workload, list):
        workload = []
    plans_by_scope = {str(tp.get("scope_id")): tp for tp in time_plans if isinstance(tp, dict)}
    in_class = [(str(a.get("public_label")), str(a.get("family")), a)
                for tp in time_plans if isinstance(tp, dict)
                for a in (tp.get("allocations") or []) if isinstance(a, dict)]
    undeclared = [(str(r.get("public_label")), str(r.get("family")), r)
                  for r in workload if isinstance(r, dict) and r.get("setting") == "undeclared"]
    labels = {str(s.get("scope_id")): str(s.get("label"))
              for s in (d.get("meeting_scopes") or []) if isinstance(s, dict)}
    role_of_claim = {}
    for role in (d.get("roles") or []):
        if isinstance(role, dict):
            for claim in (role.get("claims") or []):
                if isinstance(claim, dict):
                    role_of_claim[str(claim.get("claim_id"))] = str(role.get("role_id"))

    # the surface, bucketed by the meeting it is bound to (None = guide-level); a text enumerated
    # twice under one tag and scope (a question two roles of one scope both render) is read once
    by_scope, seen = {}, set()
    for tag, text, scope, kind in _printed_surface(d, profile):
        if (tag, scope) in seen:
            continue
        seen.add((tag, scope))
        by_scope.setdefault(scope, []).append((tag, text, kind))

    def _locate(tag):
        parts = tag.split()
        if parts and parts[0] == "claim" and len(parts) >= 2:
            role_id = role_of_claim.get(parts[1], "?")
            return "%s (%s)" % (role_id, tag)
        return tag

    def _timed_sentences(items):
        for tag, text, kind in items:
            for sentence in _SENTENCE_SPLIT_RX.split(str(text)):
                sentence = sentence.strip()
                if not sentence or not _UNIT_RX.search(sentence):
                    continue
                figures, unreadable = _time_claims(sentence)
                if not figures and not unreadable:
                    continue  # only an adjectival compound: not a claim
                yield tag, kind, sentence, figures, unreadable

    def _inventory(items, kinds):
        inv = {_INVENTORY_KEY[k]: 0 for k in kinds}
        for _tag, _text, kind in items:
            if kind in kinds:
                inv[_INVENTORY_KEY[kind]] += 1
        return inv

    def _undeclared_problems(where, sentence):
        # an undeclared entry may not be timed by any printed text, anywhere
        for label, family, _row in undeclared:
            if _names(sentence, label, family):
                problems.append(
                    "SETTING UNDECLARED: %s says %r, which times %s, whose setting the assessment "
                    "plan does not declare; no class time is set aside for it and the flow may not "
                    "assume it — declare the setting in a revised assessment plan"
                    % (where, sentence, label))

    def _named_allocations(sentence):
        return [(label, family, a) for label, family, a in in_class
                if _names(sentence, label, family)]

    def _unverifiable_many(where, sentence, named):
        problems.append(
            "UNVERIFIABLE TIMING: %s says %r, which names more than one allocated assessment (%s) "
            "beside a time figure; one timed sentence per assessment, or none"
            % (where, sentence, ", ".join(sorted({l for l, _f, _a in named}))))

    def _unverifiable_unreadable(where, sentence, unreadable):
        problems.append(
            "UNVERIFIABLE TIMING: %s says %r, a time claim this check cannot read as one whole "
            "number of minutes (%s); against a class-time allocation, a timed sentence states one "
            "figure or none, and an unreadable claim is never reported as checked"
            % (where, sentence, "; ".join(repr(u) for u in unreadable)))

    def _contradiction(where, sentence, label, allocation, figures):
        sitting, transition, admissible = _admissible_figures(allocation)
        bad = [f for f in figures if f not in admissible]
        if bad:
            problems.append(
                "TIMING CONTRADICTION: %s says %r, which times %s at %s minute(s), while the time "
                "plan sets aside %s minute(s)%s; the displayed pacing agrees with the authoritative "
                "allocation or the page is refused — revise the text or the allocation, never "
                "quietly either"
                % (where, sentence, label, ", ".join(str(f) for f in bad), sitting,
                   (" plus %s for handing out and collecting" % transition) if transition else ""))
        return not bad

    # --- every meeting page, in the record's order ---------------------------------------------
    for scope in (d.get("meeting_scopes") or []):
        if not isinstance(scope, dict):
            continue
        sid = str(scope.get("scope_id"))
        page = labels.get(sid, sid)
        tp = plans_by_scope.get(sid)
        items = by_scope.get(sid, [])
        prose_minutes, claimed, timed = 0, [], 0
        named_checked, unattributed = 0, []
        for tag, _kind, sentence, figures, unreadable in _timed_sentences(items):
            timed += 1
            where = "the %s page's %s" % (page, _locate(tag))
            _undeclared_problems(where, sentence)
            if tp is None:
                # NO LOCAL TIME PLAN (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001): the guide-level
                # rule, verbatim — a named allocated assessment is held to ITS allocation; a sentence
                # naming none has no allocation to be held to and no budget to be summed into, so it
                # is carried, NOT checked. Nothing here claims the meeting's own time was checked.
                named = _named_allocations(sentence)
                if not named:
                    unattributed.append({"where": where, "sentence": sentence})
                    continue
                if unreadable:
                    _unverifiable_unreadable(where, sentence, unreadable)
                    continue
                if len({label for label, _f, _a in named}) > 1:
                    _unverifiable_many(where, sentence, named)
                    continue
                label, _family, a = named[0]
                if _contradiction(where, sentence, label, a, figures):
                    named_checked += 1
                continue
            if unreadable:
                _unverifiable_unreadable(where, sentence, unreadable)
                continue
            named = _named_allocations(sentence)
            if len({label for label, _f, _a in named}) > 1:
                _unverifiable_many(where, sentence, named)
                continue
            if named:
                label, _family, a = named[0]
                _contradiction(where, sentence, label, a, figures)
                continue
            prose_minutes += sum(figures)
            claimed.append("%s: %s" % (_locate(tag), " + ".join(str(f) for f in figures)))
        if tp is None:
            # the meeting's OWN time was not checked (there is no budget here), and the verdict says
            # exactly which named claims were checked against their allocations and which timed
            # sentences were not checked at all — never "checked" because one named claim was
            verdicts.append({"scope_id": sid, "label": page, "status": "not_checked",
                             "read": _inventory(items, MEETING_READ_KINDS),
                             "timed_sentences": timed, "checked_sentences": named_checked,
                             "unattributed": unattributed})
            continue
        allocated = tp.get("allocated_minutes") or 0
        span = tp.get("meeting_minutes") or 0
        if prose_minutes + allocated > span:
            problems.append(
                "OVERFILLED FLOW: the %s page's timed texts claim %d minute(s) of teaching or "
                "activity (%s) beside the %d minute(s) set aside for graded work, in a %d-minute "
                "meeting; nothing is trimmed to fit — revise the text, the allocation, or the "
                "schedule" % (page, prose_minutes, "; ".join(claimed), allocated, span))
        verdicts.append({"scope_id": sid, "label": page, "status": "checked",
                         "allocated_minutes": allocated, "prose_minutes": prose_minutes,
                         "meeting_minutes": span, "read": _inventory(items, MEETING_READ_KINDS),
                         "timed_sentences": timed})

    # --- the guide-level texts: the overview page and everything not bound to one meeting ------
    items = by_scope.get(None, [])
    checked, unattributed = 0, []
    for tag, _kind, sentence, figures, unreadable in _timed_sentences(items):
        where = "the guide-level %s" % _locate(tag)
        _undeclared_problems(where, sentence)
        named = _named_allocations(sentence)
        if not named:
            # no meeting to be summed into, no allocation to be held to: carried, never hidden
            unattributed.append({"where": where, "sentence": sentence})
            continue
        if unreadable:
            _unverifiable_unreadable(where, sentence, unreadable)
            continue
        if len({label for label, _f, _a in named}) > 1:
            _unverifiable_many(where, sentence, named)
            continue
        label, _family, a = named[0]
        if _contradiction(where, sentence, label, a, figures):
            checked += 1
    verdicts.append({"scope_id": None, "label": GUIDE_LEVEL_LABEL, "status": "guide_level",
                     "read": _inventory(items, GUIDE_READ_KINDS), "checked_sentences": checked,
                     "unattributed": unattributed})
    return problems, verdicts


def flow_timing_problems(d, profile):
    """Every way a printed text disagrees with, or cannot be checked against, the authoritative
    allocation. Empty for a record without timing blocks (every historical guide)."""
    return _flow_timing_scan(d, profile)[0]


def flow_timing_verdicts(d, profile):
    """Per-meeting verdicts for the run report — `checked` (with the figures and the inventory of
    what was read) or `not_checked` (no local time plan, so the meeting's own time was not
    checked; since CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 it also carries what was read, how
    many timed sentences named an allocated assessment and agreed with that allocation, and which
    named none and were NOT checked) — followed by the one guide-level verdict (what was read, how
    many timed sentences were checked against an allocation, and which named no allocated
    assessment and were NOT checked against any meeting). Empty for a record without timing
    blocks, so a historical report is byte-identical."""
    return _flow_timing_scan(d, profile)[1]


# =====================================================================================================
# THE TEACHING FORMAT'S DOCUMENT RULES (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, corrective 001)
#
# Reached only when the pinned content profile declares the teaching format. One guide for the whole
# week, organized by the week's learning objectives: the objective spine, the worked-example and
# quick-check completeness and recomputed arithmetic, the claim-extension rules, the exclusion of
# graded work, and the day- and section-neutral wording screen are structural checks over the record
# — evidence, never a judgment that a section teaches well. Corrective 002 added the planning and
# writing rules; corrective 003 narrowed the honest-claims screen to the text the guide's author writes,
# gave a result table the rule that its statement keeps numbers on the board, refused a place to stop
# after a lecture that does not print, and refused a carried decision the format uses that prints
# nowhere.
# =====================================================================================================
_STRUCTURED_HOSTS = (tfmt.WORKED_EXAMPLES_ROLE, tfmt.QUICK_CHECK_ROLE)
# a quick check is labeled and written so it can never be mistaken for graded work
_GRADED_WORK_WORDS_RX = re.compile(r"\b(?:exit\s+tickets?|quiz|quizzes|exams?|midterms?|graded|"
                                   r"grading|for\s+credit|hand(?:ed)?\s+in|turn(?:ed)?\s+in)\b", re.I)


def _teaching_role_problems(tag, rid, prole, status, claims, d):
    """The teaching format's per-role rules: a standing section carries content; a declared claim
    floor holds; no claim carries a per-claim cue; claim extensions appear only where the profile
    admits them and only on drafted claims, and the required one (a student's words on a drafted
    likely confusion) is present; a role screened for assessment separation carries none."""
    out = []
    mn = prole.get("min_claims")
    if status == "satisfied":
        if isinstance(mn, int) and not isinstance(mn, bool) and len(claims) < mn:
            out.append("%s carries %d claim(s) and the profile requires at least %d for role %s"
                       % (tag, len(claims), mn, rid))
        elif not claims and rid not in _STRUCTURED_HOSTS:
            out.append("%s is satisfied with no claim — a teaching-format section that stands on the "
                       "page carries its content" % tag)
    admitted = list(prole.get("claim_extensions") or [])
    for j, claim in enumerate(claims or []):
        if not isinstance(claim, dict):
            continue
        ctag = "%s.claims[%d]" % (tag, j)
        if claim.get("point_of_use_cue") is not None:
            out.append("%s carries a point_of_use_cue — the teaching format prints no cue after a "
                       "drafted claim; the one review line at the top carries the caution" % ctag)
        drafted = claim.get("register") == "guide_suggestion"
        for ext in tfmt.CLAIM_EXTENSIONS:
            if ext not in claim:
                continue
            if ext not in admitted:
                out.append("%s carries %s, which role %s does not admit (%s)"
                           % (ctag, ext, rid, admitted or "none"))
                continue
            if not drafted:
                out.append("%s carries %s but is not a drafted claim — a human's or a source's words "
                           "gain no drafted text by riding beside it" % (ctag, ext))
                continue
            value = claim.get(ext)
            limit = (tfmt.MAX_SHORT if ext == "subheading" else tfmt.MAX_TOPIC if ext == "topic"
                     else tfmt.MAX_EXTENSION_TEXT)
            if not isinstance(value, str) or not value.strip():
                out.append("%s.%s must be non-empty text" % (ctag, ext))
            elif len(value) > limit:
                out.append("%s.%s is longer than %d characters" % (ctag, ext, limit))
            elif ext in ("subheading", "topic") and "\n" in value.strip():
                out.append("%s.%s must be one line" % (ctag, ext))
        if drafted:
            for ext in tfmt.REQUIRED_EXTENSIONS:
                if ext in admitted and ext not in claim:
                    out.append("%s is a drafted claim of role %s and carries no %s — each likely "
                               "confusion is a thing a student says, and the reply" % (ctag, rid, ext))
        if rid == tfmt.TAKEAWAYS_ROLE:
            out.extend(tfmt.takeaway_problems(claim.get("text"), ctag))
        if prole.get("content_screen") == "assessment_separation":
            texts = [(ctag, str(claim.get("text") or ""))] + [
                ("%s %s" % (ctag, ext), str(claim.get(ext)))
                for ext in ("board", "subheading", "student_says", "topic") if claim.get(ext)]
            for p in screens.assessment_separation_problems(texts):
                out.append("ASSESSMENT CONTENT in %s: %s" % (rid, p))
    # (corrective 002) a role that admits a once-per-instance extension — the warm-up's week-map
    # topic — carries it on exactly one claim of each satisfied instance
    for ext in tfmt.ONCE_PER_ROLE_EXTENSIONS:
        if ext in admitted and status == "satisfied":
            n = sum(1 for c in (claims or []) if isinstance(c, dict) and ext in c)
            if n != 1:
                out.append("%s carries %d %s extension(s); role %s carries exactly one — the week map "
                           "names each objective's warm-up by it" % (tag, n, ext, rid))
    return out


def _shared_example_texts(d):
    """The printed texts of the week's shared example: its claims and any visual placed there."""
    texts = []
    for role in (d.get("roles") or []):
        if isinstance(role, dict) and role.get("role_id") == "shared_example":
            for c in (role.get("claims") or []):
                if isinstance(c, dict):
                    texts.append(str(c.get("text") or ""))
    for v in (d.get("visuals") or []):
        if isinstance(v, dict) and isinstance(v.get("placement"), dict) and \
                v["placement"].get("role_id") == "shared_example":
            texts.extend(text for _tag, text in _visual_strings(v))
    return texts


def _one_line_cell(value, where, limit):
    text = str(value if value is not None else "")
    if not text.strip():
        return ["%s is unfilled" % where]
    if "|" in text or "\n" in text.strip():
        return ["%s carries a line break or a '|' — a table cell is one line of text" % where]
    if len(text) > limit:
        return ["%s is longer than %d characters" % (where, limit)]
    return []


def _objective_scope_problems(d, meeting_scope_ids):
    """THE OBJECTIVE SPINE. The overview's numbered learning objectives (the body claims of
    `week_learning_goals`) are the spine: `objective_scopes` names one section for each of them, in
    the same order, each a stable `o<n>` identity numbered from 1 and bound to exactly one objective.
    No objective goes without a section and no section teaches anything but an objective stated
    above. Returns (problems, the declared objective ids in order)."""
    errs, ids = [], []
    scopes = d.get("objective_scopes")
    claim_ids = [str(c.get("claim_id")) for c in tfmt.objective_claims(d)]
    if not isinstance(scopes, list) or not scopes:
        return (["objective_scopes must be a non-empty list: one section for each of the week's "
                 "learning objectives, in their order"], [])
    used = []
    for i, s in enumerate(scopes):
        tag = "objective_scopes[%d]" % i
        if not isinstance(s, dict) or any(k not in s for k in tfmt.OBJECTIVE_SCOPE_KEYS) or \
                any(str(k) not in tfmt.OBJECTIVE_SCOPE_KEYS + tfmt.OBJECTIVE_SCOPE_OPTIONAL for k in s):
            errs.append("%s must be exactly {scope_id, order_index, objective_claim}, with optional "
                        "stopping_points" % tag)
            continue
        sid = str(s.get("scope_id") or "")
        if not tfmt.OBJECTIVE_ID_RX.match(sid):
            errs.append("%s.scope_id %r is not an objective identity (o1, o2, ...)" % (tag, sid))
        elif sid in ids:
            errs.append("%s repeats objective scope %r" % (tag, sid))
        elif sid in meeting_scope_ids:
            errs.append("%s.scope_id %r is also one of the record's meeting scopes" % (tag, sid))
        else:
            ids.append(sid)
        if s.get("order_index") != i + 1:
            errs.append("%s.order_index must be %d — the sections follow the objectives' order"
                        % (tag, i + 1))
        ref = str(s.get("objective_claim") or "")
        if ref not in claim_ids:
            errs.append("SECTION WITHOUT AN OBJECTIVE: %s.objective_claim %r is not one of the learning "
                        "objectives the overview prints — every section teaches an objective stated "
                        "above" % (tag, ref))
        elif ref in used:
            errs.append("%s teaches objective %r a second time — one section per objective"
                        % (tag, ref))
        used.append(ref)
    missing = [c for c in claim_ids if c not in used]
    if missing:
        errs.append("OBJECTIVE WITHOUT A SECTION: learning objective(s) %s carry no section — every "
                    "objective listed in the overview has its section below" % missing)
    taught = [c for c in used if c in claim_ids]
    if taught != [c for c in claim_ids if c in taught]:
        errs.append("the objective sections are not in the order the learning objectives are listed — "
                    "the numbered list and the sections below follow one order")
    return errs, ids


def _worked_example_problems(d, profile, plan, objective_ids, allowed_persons):
    """THE WORKED EXAMPLES. Each is a closed structure — title, setting, the statement as written on
    the board, an optional small table, numbered steps, the answer, the point to emphasize, and the
    common error — bound to one learning objective, within the profile's per-objective bounds (one or
    two). Wherever its text carries numbers it carries arithmetic evidence, every entry is
    RECOMPUTED, and every declared result is a number the printed steps or answer state. Its texts
    pass the same problem screens as the extra problems (logistics, privacy, assessment separation,
    clean output) and name no day of the week, meeting pattern, or clock time."""
    errs = []
    block = tfmt.structured_block(profile, "worked_examples")
    lo, hi = block.get("min_per_objective", 1), block.get("max_per_objective", 2)
    examples = d.get("worked_examples")
    if not isinstance(examples, list):
        return ["worked_examples must be a list carrying the week's worked examples"]
    members = set()
    for m in ((((plan or {}).get("sources") or {}).get("public_course") or {}).get("members") or []):
        if isinstance(m, dict) and m.get("path"):
            members.add(str(m.get("path")))
    seen, per_objective, order = set(), {sid: 0 for sid in objective_ids}, []
    for i, e in enumerate(examples):
        tag = "worked_examples[%d]" % i
        if not isinstance(e, dict):
            errs.append("%s is not a mapping" % tag)
            continue
        eid = str(e.get("example_id") or "")
        if eid:
            tag = "worked_examples[%s]" % eid
        for k in e:
            if str(k) not in tfmt.EXAMPLE_FIELDS:
                errs.append("%s carries unknown field %r; the worked-example grammar is closed"
                            % (tag, k))
        for f in tfmt.EXAMPLE_REQUIRED:
            if f not in e:
                errs.append("%s missing required field %s — a worked example is complete or it is "
                            "not one" % (tag, f))
        if not tfmt.EXAMPLE_ID_RX.match(eid):
            errs.append("%s example_id %r is not a stable e-number identity (like e1)" % (tag, eid))
        elif eid in seen:
            errs.append("%s repeats example_id %r" % (tag, eid))
        seen.add(eid)
        if e.get("order_index") != i + 1:
            errs.append("%s.order_index must be %d — the worked examples are ordered contiguously "
                        "from 1" % (tag, i + 1))
        sid = str(e.get("objective_scope") or "")
        if sid not in objective_ids:
            errs.append("%s names objective %r, which the record's learning objectives do not declare"
                        % (tag, sid))
        else:
            per_objective[sid] += 1
            order.append(objective_ids.index(sid))
        for f, limit in (("title", tfmt.MAX_SHORT), ("setting", tfmt.MAX_SHORT)):
            errs.extend(_one_line_cell(e.get(f), "%s.%s" % (tag, f), limit))
        for f in ("statement", "answer", "emphasize", "common_error"):
            v = e.get(f)
            if f in e and (not isinstance(v, str) or not v.strip()):
                errs.append("%s.%s must be non-empty text" % (tag, f))
            elif isinstance(v, str) and len(v) > tfmt.MAX_EXAMPLE_TEXT:
                errs.append("%s.%s is longer than %d characters" % (tag, f, tfmt.MAX_EXAMPLE_TEXT))
        steps = e.get("steps")
        if not isinstance(steps, list) or not (1 <= len(steps) <= tfmt.MAX_STEPS):
            errs.append("%s.steps must hold 1 to %d numbered steps" % (tag, tfmt.MAX_STEPS))
            steps = []
        # (0.2.0) a step may carry its own table where the profile admits step tables
        step_keys = tfmt.step_keys_for(profile)
        for j, step in enumerate(steps):
            stag = "%s.steps[%d]" % (tag, j)
            if not isinstance(step, dict) or any(str(k) not in step_keys for k in step) \
                    or "text" not in step:
                errs.append("%s must be {text} with an optional title%s"
                            % (stag, " and an optional table" if "table" in step_keys else ""))
                continue
            if not isinstance(step.get("text"), str) or not step.get("text").strip():
                errs.append("%s.text must be non-empty text" % stag)
            if "title" in step:
                errs.extend(_one_line_cell(step.get("title"), "%s.title" % stag, tfmt.MAX_SHORT))
            if "table" in step:
                errs.extend(tfmt.step_table_problems(step, stag, profile))
        step_tables = [cell for s in steps if isinstance(s, dict) and "table" in s
                       for cell in tfmt.table_texts(s.get("table"))]
        if "table" in e:
            # (corrective 002) the table says whether it is data or a result
            errs.extend(tfmt.table_problems(e.get("table"), tag, keys=tfmt.EXAMPLE_TABLE_KEYS))
            for k, cell in enumerate(tfmt.table_texts(e.get("table"))):
                if "|" in cell or "\n" in cell.strip():
                    errs.append("%s.table cell %d carries a line break or a '|'" % (tag, k))
            # (corrective 003) a result table prints after the steps, so it can never be where the
            # problem's data are: a statement with no numeral of its own keeps its table as data
            if tfmt.table_kind(e) == "result" and not re.search(r"\d", str(e.get("statement") or "")):
                errs.append("RESULT TABLE WITHOUT BOARD DATA: worked example %s's table is a result, "
                            "printed after the steps, but its statement carries no numeral of its own, "
                            "so the data it works from would leave the board — print the table as data "
                            "with the problem, or write the numbers into the statement" % (eid or tag))
        if "ask_the_class" in e:
            errs.extend(_ask_problems(e.get("ask_the_class"), tag, len(steps)))
        # (corrective 002) the statement is written on the board as it stands
        errs.extend(tfmt.pointer_problems([("%s.statement" % tag, str(e.get("statement") or ""))]))
        if "source_ref" in e:
            sref = str(e.get("source_ref") or "")
            if not sref.startswith("public_course:") or \
                    (plan is not None and sref.split(":", 1)[1] not in members):
                errs.append("%s.source_ref %r names no bound public-course member — a worked example "
                            "taken from the page names the page it came from" % (tag, sref))
        texts = tfmt.example_texts(e)
        evidence = e.get("arithmetic_evidence")
        if tfmt.carries_numbers(texts):
            if not isinstance(evidence, list) or not evidence:
                errs.append("%s carries numbers and no arithmetic evidence — a worked example's "
                            "arithmetic is recomputed, never trusted" % tag)
        if "arithmetic_evidence" in e:
            errs.extend(screens.arithmetic_evidence_problems(evidence, tag))
            stated = [str(e.get("statement") or ""), str(e.get("answer") or "")] + \
                tfmt.table_texts(e.get("table")) + \
                [str(s.get("text") or "") for s in steps if isinstance(s, dict)] + tfmt.ask_texts(e) + \
                step_tables
            errs.extend(tfmt.stated_result_problems(evidence, stated, tag))
        labeled = [("%s.%s" % (tag, f), str(e.get(f) or ""))
                   for f in ("title", "setting", "statement", "answer", "emphasize", "common_error")]
        labeled += [("%s.steps[%d]" % (tag, j), "%s %s" % (s.get("title") or "", s.get("text") or ""))
                    for j, s in enumerate(steps) if isinstance(s, dict)]
        labeled += [("%s.table" % tag, cell) for cell in tfmt.table_texts(e.get("table"))]
        labeled += [("%s.ask_the_class" % tag, t) for t in tfmt.ask_texts(e)]
        labeled += [("%s.step table" % tag, cell) for cell in step_tables]
        for where, text in labeled:
            errs.extend(epc._text_problems(text, where, allowed_person_tokens=allowed_persons))
        errs.extend(tfmt.neutrality_problems((), labeled))
    if order != sorted(order):
        errs.append("worked_examples are not in the objectives' order — the examples follow the "
                    "learning objectives they teach")
    for sid in objective_ids:
        n = per_objective.get(sid, 0)
        if n < lo:
            errs.append("WORKED EXAMPLE MISSING: objective %r carries %d worked example(s); the "
                        "teaching format requires at least %d" % (sid, n, lo))
        elif n > hi:
            errs.append("objective %r carries %d worked examples; the profile bounds an objective at %d"
                        % (sid, n, hi))
    return errs


def _ask_problems(asks, tag, n_steps):
    """ASK THE CLASS (corrective 002): one or two questions to pose while working the example, each
    {question, expected_answer} with an optional at_step (the step it prints after; without one it
    prints after the steps). Their texts pass the worked example's screens with the rest of it."""
    errs = []
    if not isinstance(asks, list) or not (1 <= len(asks) <= tfmt.MAX_ASK):
        return ["%s.ask_the_class must hold one or two questions for the class" % tag]
    for i, q in enumerate(asks):
        qtag = "%s.ask_the_class[%d]" % (tag, i)
        if not isinstance(q, dict) or any(f not in q for f in tfmt.ASK_REQUIRED) or \
                any(str(k) not in tfmt.ASK_REQUIRED + tfmt.ASK_OPTIONAL for k in q):
            errs.append("%s must be {question, expected_answer} with an optional at_step" % qtag)
            continue
        for f in tfmt.ASK_REQUIRED:
            v = q.get(f)
            if not isinstance(v, str) or not v.strip():
                errs.append("%s.%s must be non-empty text" % (qtag, f))
            elif len(v) > tfmt.MAX_ASK_TEXT:
                errs.append("%s.%s is longer than %d characters — a question for the class and its "
                            "expected answer are short" % (qtag, f, tfmt.MAX_ASK_TEXT))
        if "at_step" in q:
            at = q.get("at_step")
            if not isinstance(at, int) or isinstance(at, bool) or not (1 <= at <= n_steps):
                errs.append("%s.at_step %r names no step of this example (it has %d)"
                            % (qtag, at, n_steps))
    return errs


def _quick_check_problems(d, profile, objective_ids, allowed_persons):
    """THE QUICK CHECKS. Exactly the profile's number (one) per learning objective, in the
    objectives' order: one short question with its expected answer, for the end of whichever class
    reaches the objective. It is NOT graded work: its words never name an exit ticket, a quiz, an
    exam, grading, or handing anything in, and it carries no scoring fact. Wherever its text carries
    numbers it carries arithmetic evidence, recomputed, whose results the text states. Its texts pass
    the problem screens and name no day of the week, meeting pattern, or clock time."""
    errs = []
    per = tfmt.structured_block(profile, "quick_check").get("per_objective", 1)
    checks = d.get("quick_checks")
    if not isinstance(checks, list):
        return ["quick_checks must be a list holding one quick check for each learning objective"]
    count, order = {sid: 0 for sid in objective_ids}, []
    for i, q in enumerate(checks):
        tag = "quick_checks[%d]" % i
        if not isinstance(q, dict):
            errs.append("%s is not a mapping" % tag)
            continue
        for k in q:
            if str(k) not in tfmt.QUICK_CHECK_FIELDS:
                errs.append("%s carries unknown field %r; the quick-check grammar is closed" % (tag, k))
        for f in tfmt.QUICK_CHECK_REQUIRED:
            if f not in q:
                errs.append("%s missing required field %s — a quick check is a question with its "
                            "expected answer" % (tag, f))
        sid = str(q.get("objective_scope") or "")
        if sid not in objective_ids:
            errs.append("%s names objective %r, which the record's learning objectives do not declare"
                        % (tag, sid))
        else:
            count[sid] += 1
            order.append(objective_ids.index(sid))
        # (corrective 002) its topic names it in the week map: one short line, screened as prose
        if "topic" in q:
            topic = q.get("topic")
            if not isinstance(topic, str) or not topic.strip() or "\n" in topic.strip() or \
                    len(topic) > tfmt.MAX_TOPIC:
                errs.append("%s.topic must be one short line of at most %d characters — the week map "
                            "names each objective's quick check by it" % (tag, tfmt.MAX_TOPIC))
            else:
                errs.extend(epc._text_problems(topic, "%s.topic" % tag,
                                               allowed_person_tokens=allowed_persons))
                errs.extend(tfmt.neutrality_problems([("%s.topic" % tag, topic)]))
        errs.extend(tfmt.pointer_problems([("%s.question" % tag, str(q.get("question") or ""))]))
        texts = []
        for f in ("question", "expected_answer"):
            v = q.get(f)
            if f in q and (not isinstance(v, str) or not v.strip()):
                errs.append("%s.%s must be non-empty text" % (tag, f))
            elif isinstance(v, str) and len(v) > tfmt.MAX_QUICK_CHECK_TEXT:
                errs.append("%s.%s is longer than %d characters — a quick check is short"
                            % (tag, f, tfmt.MAX_QUICK_CHECK_TEXT))
            texts.append(("%s.%s" % (tag, f), str(v or "")))
        evidence = q.get("arithmetic_evidence")
        if tfmt.carries_numbers([t for _w, t in texts]) and (not isinstance(evidence, list)
                                                             or not evidence):
            errs.append("%s carries numbers and no arithmetic evidence — its arithmetic is "
                        "recomputed, never trusted" % tag)
        if "arithmetic_evidence" in q:
            errs.extend(screens.arithmetic_evidence_problems(evidence, tag))
            errs.extend(tfmt.stated_result_problems(evidence, [t for _w, t in texts], tag))
        for where, text in texts:
            errs.extend(epc._text_problems(text, where, allowed_person_tokens=allowed_persons))
            m = _GRADED_WORK_WORDS_RX.search(" ".join(text.split())) or \
                screens.OBLIGATION_RX.search(" ".join(text.split()))
            if m:
                errs.append("GRADED WORK: %s says %r — a quick check is not graded work and is never "
                            "written as an exit ticket, a quiz item, or anything handed in"
                            % (where, m.group(0)))
        errs.extend(tfmt.neutrality_problems((), texts))
    if order != sorted(order):
        errs.append("quick_checks are not in the objectives' order")
    for sid in objective_ids:
        n = count.get(sid, 0)
        if n < per:
            errs.append("QUICK CHECK MISSING: objective %r carries no quick check — each objective "
                        "ends with one short question and its expected answer" % sid)
        elif n > per:
            errs.append("objective %r carries %d quick checks; the profile declares %d per objective"
                        % (sid, n, per))
    return errs


def _adapted_visual(v):
    """Whether a visual is ADAPTED from a source: its adaptation record names the source concept and
    the information it preserves (the print profile's adapted-visual rule). Its payload then carries
    that source's content; a visual without such a record is the guide's own."""
    a = v.get("adaptation")
    return isinstance(a, dict) and bool(str(a.get("source_concept") or "").strip()) and \
        bool(str(a.get("preserved_information") or "").strip())


def _honest_claim_texts(d):
    """THE TEXT THE GUIDE'S AUTHOR WRITES, which is all the honest-claims screen reads (corrective 003,
    findings 1 and 2 of the corrective 002 review): drafted text that prints —
      * claims of register guide_suggestion, with their board, subheading, and topic;
      * the worked examples' titles, statements, steps, tables, questions for the class, answers, and
        points to emphasize;
      * the quick checks' topics, questions, and expected answers;
      * the extra problems' titles, settings, tables, solutions, and follow-ups, and a data source's
        note;
      * the open questions;
      * the author's own visuals: a visual with no adaptation record is read whole, while an ADAPTED
        visual carries its source's content in its payload, so only its description, which the author
        writes, is read.
    Never read: a derived, common, or selected claim, a data source's citation, or an adapted visual's
    payload — a source's or the instructor's own words, which no author may reword, so screening them
    could only stop production with no honest rewording. Still not read, as before: a student's quoted
    words, a common error, an extra problem's wrong turn, and its prompt, each of which may quote the
    overclaim the guide corrects."""
    out = []
    for role in (d.get("roles") or []):
        if not isinstance(role, dict):
            continue
        for c in (role.get("claims") or []):
            if not isinstance(c, dict) or c.get("presentation") == "record_only" or \
                    c.get("register") != "guide_suggestion":
                continue
            tag = "claim %s" % c.get("claim_id")
            out.append((tag, str(c.get("text") or "")))
            for ext in ("board", "subheading", "topic"):
                if c.get(ext):
                    out.append(("%s %s" % (tag, ext), str(c.get(ext))))
    for v in (d.get("visuals") or []):
        if not isinstance(v, dict):
            continue
        if _adapted_visual(v):
            out.append(("visual %s description" % (v.get("visual_id") or "?"),
                        str(v.get("description") or "")))
        else:
            out.extend(_visual_strings(v))
    for q in (d.get("open_questions") or []):
        if isinstance(q, dict):
            out.append(("open question %s" % q.get("question_id"), str(q.get("question") or "")))
    for e in (d.get("worked_examples") or []):
        if not isinstance(e, dict):
            continue
        tag = "worked example %s" % e.get("example_id")
        out += [("%s %s" % (tag, f), str(e.get(f) or ""))
                for f in ("title", "statement", "answer", "emphasize")]
        out += [("%s table" % tag, t) for t in tfmt.table_texts(e.get("table"))]
        out += [("%s step" % tag, "%s %s" % (s.get("title") or "", s.get("text") or ""))
                for s in (e.get("steps") if isinstance(e.get("steps"), list) else [])
                if isinstance(s, dict)]
        out += [("%s ask the class" % tag, t) for t in tfmt.ask_texts(e)]
        # (0.2.0) a step's own table; a first-edition record carries none
        out += [("%s step table" % tag, t)
                for s in (e.get("steps") if isinstance(e.get("steps"), list) else [])
                if isinstance(s, dict) and "table" in s for t in tfmt.table_texts(s.get("table"))]
    for q in (d.get("quick_checks") or []):
        if isinstance(q, dict):
            out += [("quick check %s %s" % (q.get("objective_scope"), f), str(q.get(f) or ""))
                    for f in ("topic", "question", "expected_answer")]
    for p in (d.get("extra_problems") or []):
        if not isinstance(p, dict):
            continue
        tag = "extra problem %s" % str(p.get("problem_id")).upper()
        out += [("%s %s" % (tag, f), str(p.get(f) or ""))
                for f in ("title", "setting", "walkthrough", "follow_up") if p.get(f)]
        out += [("%s table" % tag, t) for t in tfmt.table_texts(p.get("table"))]
        ds = p.get("data_source")
        if isinstance(ds, dict) and ds.get("note"):
            out.append(("%s data_source note" % tag, str(ds.get("note"))))
        # (0.2.0) lettered parts; a first-edition record carries none. Only a part's WALKTHROUGH is read
        # (CURR-HARNESS-V1-AUDIT-FIX-001): a part's prompt is the problem's prompt, exempt above for the
        # same reason — it may quote the overclaim the walkthrough corrects. It used to be read here.
        out += [("%s part %s" % (tag, x.get("label")), str(x.get("walkthrough") or ""))
                for x in tfmt.parts_of(p) if x.get("walkthrough")]
    return out


def _planning_rules(d, profile, objective_ids):
    """Corrective 002's record-wide rules: every objective opens with its required takeaways; the
    places to stop are well formed, and (corrective 003) a place to stop after the lecture needs a
    lecture that prints; the week map's lines name no day, meeting pattern, clock time, or minute or hour
    figure; the shared example reaches at most the profile's number of objectives; and the honest-claims
    screen holds over the text the guide's author writes unless a learning objective names a listed
    inference term (corrective 003)."""
    errs = []
    tf = tfmt.teaching_format_of(profile) or {}
    if (tf.get("takeaways") or {}).get("required_at_every_objective") is True:
        for sid in objective_ids:
            inst = [r for r in (d.get("roles") or []) if isinstance(r, dict)
                    and r.get("role_id") == tfmt.TAKEAWAYS_ROLE and str(r.get("scope")) == sid]
            if not inst or inst[0].get("status") != "satisfied" or not inst[0].get("claims"):
                errs.append("TAKEAWAYS MISSING: objective %r does not open with what students should "
                            "leave with — two or three full-sentence takeaways are required for every "
                            "objective" % sid)
    errs.extend(tfmt.stopping_point_problems(d))
    # (corrective 003) a place to stop follows something the guide prints: the composers print a
    # lecture only when it carries a body claim or a visual, so a stop marked after a lecture recorded
    # not_applicable (or left with nothing to print) would print after nothing
    for i, s in enumerate(d.get("objective_scopes") or []):
        if not isinstance(s, dict) or tfmt.STOP_AFTER_LECTURE not in tfmt.stop_positions(s):
            continue
        sid = str(s.get("scope_id"))
        lecture = next((r for r in (d.get("roles") or []) if isinstance(r, dict)
                        and r.get("role_id") == tfmt.LECTURE_ROLE and str(r.get("scope")) == sid), None)
        if lecture is None or not _shows_teaching(d, profile, lecture):
            if lecture is None:
                why = "its lecture is missing"
            elif lecture.get("status") != "satisfied":
                why = "its lecture is recorded %s" % lecture.get("status")
            else:
                why = "its lecture has nothing to print"
            errs.append("STOP AFTER NOTHING: objective_scopes[%d] marks a place to stop after the lecture, "
                        "but objective %r has no lecture that prints (%s) — a place to stop follows "
                        "something the guide prints, so mark it after one of this objective's worked "
                        "examples instead, or give the lecture its content" % (i, sid, why))
    errs.extend(tfmt.neutrality_problems(tfmt.week_map_texts(d, profile)))
    cfg = tfmt.variety_config(profile)
    errs.extend(tfmt.shared_reach_problems(
        [e for e in (d.get("worked_examples") or []) if isinstance(e, dict)], _shared_example_texts(d),
        objective_ids, tfmt.shared_example_reach(profile), cfg["threshold"], cfg["ignores"]))
    if tf.get("honest_claims") == tfmt.HONEST_CLAIMS_POSTURE and not tfmt.objectives_name_inference(d):
        errs.extend(tfmt.honest_claim_problems(_honest_claim_texts(d)))
    return errs


def _teaching_document_problems(d, profile, control_model, objective_ids=()):
    """The record-wide rules of the teaching format: graded work leaves it (no time-plan, workload,
    or assessment-reference block); its open questions are the week's own choices (no meeting scope
    and no meeting-scoped control) and raise only a control the format reads; and its printed teaching
    prose names no day of the week, meeting pattern, clock time, or minute or hour figure. Then
    corrective 002's planning rules."""
    errs = []
    read = set(tfmt.read_controls(profile))
    present = [k for k in tfmt.GRADED_WORK_DOC_KEYS if d.get(k) is not None]
    if present:
        errs.append("GRADED WORK: the teaching-format guide record carries %s — graded work leaves "
                    "this format: its plan derives no class-time plan or workload, binds no "
                    "assessment projection, and the guide places no graded work" % present)
    for i, q in enumerate(d.get("open_questions") or []):
        if not isinstance(q, dict):
            continue
        tag = "open_questions[%d]" % i
        if q.get("meeting_scope") is not None:
            errs.append("%s is bound to meeting %r — the teaching format serves every section, so its "
                        "choices are the week's, gathered in one list; a question about one meeting "
                        "has no place in it" % (tag, q.get("meeting_scope")))
        spec = control_model.get(q.get("control_ref")) or {}
        if spec.get("selection_scope") == "meeting":
            errs.append("%s raises the meeting-scoped control %r — the teaching format has no meeting "
                        "sections, so only a choice for the whole week is raised"
                        % (tag, q.get("control_ref")))
        elif str(q.get("control_ref")) not in read:
            # (corrective 002) the choices list prints only the open questions the format uses, and
            # a question it would not print is refused rather than dropped
            errs.append("%s raises the control %r, which the teaching format does not read — its "
                        "\"choices\" list carries only the week's open questions the format uses, and "
                        "a question it would not print is refused, never dropped silently"
                        % (tag, q.get("control_ref")))
    # THE SHARED EXAMPLE AND A VISUAL'S PAYLOAD ARE PROBLEM DATA (CURR-HARNESS-V1-AUDIT-FIX-001, Phase 1 decision
    # D5). The shared example's claims (their text, board, subheading, student quote, and topic) state the week's
    # running example, and a visual's payload draws data: "commute minutes", "hours of sleep", "miles per hour",
    # and "kilowatt-hours" are units of that data, not class time, exactly as in a worked example or an extra
    # problem. So they are screened as problem texts — no day of the week, meeting pattern, or clock time, but a
    # minute or hour word may stand as a unit of the data. Every other printed text, the lecture and the warm-up
    # included, stays teaching prose under the blanket rule (no minute or hour word at all), as does a visual's
    # description and a shared-example claim's point-of-use cue (an instruction to the instructor).
    data_tags = set()
    for role in (d.get("roles") or []):
        if isinstance(role, dict) and role.get("role_id") == "shared_example":
            for c in (role.get("claims") or []):
                if isinstance(c, dict):
                    tag = "claim %s" % c.get("claim_id")
                    data_tags.add(tag)
                    data_tags.update("%s %s" % (tag, ext)
                                     for ext in ("subheading", "board", "student_says", "topic"))
    for v in (d.get("visuals") or []):
        if isinstance(v, dict):
            data_tags.update(tag for tag, _text in _visual_strings(v)
                             if tag != "visual %s description" % (v.get("visual_id") or "?"))
    prose, data = [], []
    for label, text, _scope, kind in _printed_surface_teaching(d, profile):
        is_data = label in data_tags and kind in ("claim", "claim_detail", "visual")
        (data if is_data else prose).append((label, text))
    errs.extend(tfmt.neutrality_problems(prose, data))
    errs.extend(_planning_rules(d, profile, list(objective_ids)))
    return errs


def _carried_decision_problems(d, profile, plan):
    """NOTHING THE FORMAT USES PRINTS NOWHERE (corrective 003, finding 9 of the corrective 002 review).
    Every instructor decision the plan carries that the format uses — a decision of a kind, or on a
    control, that one of its sections allows — must print as a selected body claim, in the instructor's
    exact words, in a section that allows it. Plan resolution already refuses, by name, every carried
    decision the format does not use; with this rule, a decision the format does use cannot be carried
    and then print nowhere either (for example, an access decision with the access section omitted or
    holding only drafted text). Reached only under the teaching format and only with a plan."""
    errs = []
    proles = profile_check.roles_by_id(profile)
    unused = {str(dec.get("decision_id"))
              for dec, _why in tfmt.unused_decisions(plan.get("instructor_decisions"), profile)}
    printed = set()
    for role in (d.get("roles") or []):
        if not isinstance(role, dict):
            continue
        for c in (role.get("claims") or []):
            if isinstance(c, dict) and c.get("register") == "selected" and \
                    c.get("presentation") == "body" and c.get("decision_ref") is not None:
                printed.add((str(c.get("decision_ref")), str(role.get("role_id"))))
    for dec in (plan.get("instructor_decisions") or []):
        if not isinstance(dec, dict) or str(dec.get("decision_id")) in unused:
            continue
        did = str(dec.get("decision_id"))
        if dec.get("control_ref") is not None:
            allowing = [rid for rid, r in proles.items()
                        if dec.get("control_ref") in (r.get("allowed_controls") or [])]
        else:
            allowing = [rid for rid, r in proles.items()
                        if dec.get("kind") in (r.get("allowed_decision_kinds") or [])]
        if not any((did, rid) in printed for rid in allowing):
            errs.append("DECISION PRINTS NOWHERE: the plan carries the instructor decision %r (%s), which "
                        "the teaching format uses, but no section prints it — print it, in the "
                        "instructor's exact words, as a selected claim under %s, or remove it from the "
                        "instructor-input record this plan binds"
                        % (did, dec.get("control_ref") or dec.get("kind"),
                           " or ".join(repr(str((proles.get(rid) or {}).get("label") or rid))
                                       for rid in allowing) or "a section that allows it"))
    return errs


def validate_record(d, profile, print_profile=None, plan=None, projection=None, person_tokens=(),
                    public_texts=None):
    """`public_texts` ({path: text} of the bound public course members) is read ONLY under the
    teaching format, for its number-reuse rule; the kernel supplies it wherever it holds the bound
    sources (production and revision), and a first-format record never reads it."""
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(d, dict):
        return ["document is not a mapping"]
    if not isinstance(profile, dict):
        return ["no content profile was supplied — the profile is the document-shape authority "
                "and nothing validates without it"]
    # The control authority for THIS document is the profile the plan pinned, read once here.
    control_model, control_problems = input_check.normalize_controls(profile)
    kind_model, kind_problems = input_check.normalize_decision_kinds(profile)
    for problem in kind_problems:
        err("the pinned content profile's decision-kind declarations do not validate: %s"
            % problem)
    for problem in control_problems:
        err("the pinned content profile's control declarations do not validate: %s" % problem)
    meeting_scoped_controls = tuple(sorted(
        c for c, spec in control_model.items() if spec.get("selection_scope") == "meeting"))
    profile_errs = profile_check.validate_record(profile)
    if profile_errs:
        return ["the supplied content profile does not validate: %s" % profile_errs[0]]
    if print_profile is None:
        return ["no print profile was supplied — the print-presentation authority owns the "
                "visual primitive vocabulary and nothing validates without it"]
    pp_errs = print_check.validate_record(print_profile)
    if pp_errs:
        return ["the supplied print profile does not validate: %s" % pp_errs[0]]
    proles = profile_check.roles_by_id(profile)
    allowed_persons = allowed_person_tokens_for(plan)
    # THE SECOND FORMAT (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001), switched on only by the pinned
    # content profile's own declaration. Its content and print halves come as a PAIR: a
    # teaching-format content profile composes only under a flowing-layout print profile, and the
    # reverse. A first-format pair declares neither, so this refuses nothing that stood before.
    teaching = tfmt.teaching_format_of(profile)
    if (teaching is not None) != (tfmt.flowing_layout_of(print_profile) is not None):
        return ["MISMATCHED PAIR: the content profile %s the teaching format and the print profile "
                "%s the flowing layout — the second format's content and print halves are selected "
                "and pinned together, never mixed with the first format's"
                % ("declares" if teaching is not None else "does not declare",
                   "declares" if tfmt.flowing_layout_of(print_profile) is not None
                   else "does not declare")]
    # (0.2.0) the second edition's halves are a pair too: its content profile composes only under the
    # calm layout, and the calm layout only under it
    if teaching is not None and \
            (tfmt.wording_of(profile) is not None) != (tfmt.calm_layout_of(print_profile) is not None):
        return ["MISMATCHED PAIR: the content profile %s the second edition's wording limits and the "
                "print profile %s the calm layout — the second edition's content and print halves are "
                "selected and pinned together, never mixed with the first edition's"
                % ("declares" if tfmt.wording_of(profile) is not None else "does not declare",
                   "declares" if tfmt.calm_layout_of(print_profile) is not None
                   else "does not declare")]
    doc_keys = DOC_KEYS + OPTIONAL_KEYS + (tfmt.DOC_BLOCK_KEYS if teaching is not None else ())
    claim_keys = CLAIM_KEYS + (tfmt.CLAIM_EXTENSIONS if teaching is not None else ())

    for k in d:
        if str(k).startswith("_"):
            continue
        if str(k) not in doc_keys and str(k) != "expect_error_contains":
            err("carries unknown field %r; the document grammar is closed" % k)
    if d.get("schema_type") != SCHEMA:
        err("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    for f in DOC_KEYS:
        if f not in d:
            err("missing required field %s" % f)
    gid = str(d.get("guide_id") or "")
    if gid and not GUIDE_ID_RX.match(gid):
        err("guide_id %r is outside the wig- vocabulary" % gid)
    digest = str(d.get("plan_digest") or "")
    if digest and not SHA256_RX.match(digest):
        err("plan_digest must be 64 lowercase hex (found %r)" % digest)

    course = d.get("course")
    if course is not None:
        if not isinstance(course, dict) \
                or any(k not in COURSE_KEYS + COURSE_OPTIONAL for k in course) \
                or any(not str(course.get(k) or "").strip() for k in COURSE_KEYS):
            err("course must be exactly {label, title, term, offering} (plus the optional, "
                "explicitly carried instructor), all filled — the guide binds one actual course "
                "offering")
    week = d.get("week")
    if week is not None:
        if not isinstance(week, dict):
            err("week must be a mapping")
        else:
            for k in week:
                if str(k) not in WEEK_KEYS:
                    err("week carries %r — a document record carries no meeting-level date, "
                        "weekday, or start/end field; dates and times live in the plan's "
                        "schedule-derived instances and a date here arrives by another route" % k)
            n = week.get("number")
            if not isinstance(n, int) or isinstance(n, bool):
                err("week.number must be an integer")

    if plan is not None:
        pcourse = plan.get("course") or {}
        if isinstance(course, dict):
            for k in COURSE_KEYS + COURSE_OPTIONAL:
                if str(course.get(k) or "") != str(pcourse.get(k) or ""):
                    err("the document's course %s %r does not equal the plan's %r — complete "
                        "offering identity agreement across plan, document, profiles, and "
                        "rendering" % (k, course.get(k), pcourse.get(k)))
        if isinstance(week, dict):
            for k in ("number", "theme"):
                if week.get(k) != (plan.get("week") or {}).get(k):
                    err("the document's week %s %r does not equal the plan's %r"
                        % (k, week.get(k), (plan.get("week") or {}).get(k)))
        if digest and plan.get("_expected_digest") and digest != str(plan.get("_expected_digest")):
            err("plan_digest does not equal the resolved plan's identity — a document authored "
                "from another plan stages nothing")

    scopes = d.get("meeting_scopes")
    scope_ids = []
    if scopes is not None:
        if not isinstance(scopes, list) or not scopes:
            err("meeting_scopes must be a non-empty list")
        else:
            for i, s in enumerate(scopes):
                tag = "meeting_scopes[%d]" % i
                if not isinstance(s, dict) or sorted(s) != sorted(("scope_id", "label", "order_index")):
                    err("%s must be exactly {scope_id, label, order_index}" % tag)
                    continue
                sid = str(s.get("scope_id") or "")
                if not sid or sid in scope_ids:
                    err("%s.scope_id is missing or repeated" % tag)
                scope_ids.append(sid)
                if s.get("order_index") != i + 1:
                    err("%s.order_index must be %d — meeting order is the schedule's" % (tag, i + 1))
        if plan is not None:
            derived = [(m.get("scope_id"), m.get("label"))
                       for m in (plan.get("meeting_instances") or [])]
            declared = [(s.get("scope_id"), s.get("label")) for s in scopes if isinstance(s, dict)]
            if declared != derived:
                err("meeting_scopes %r do not equal the plan's schedule-derived instances %r — a "
                    "document that invents or drops a meeting refuses" % (declared, derived))

    drops = d.get("dropped_meetings")
    if drops is not None:
        if not isinstance(drops, list):
            err("dropped_meetings must be a list")
        else:
            for i, m in enumerate(drops):
                if not isinstance(m, dict) or sorted(m) != sorted(("weekday", "reason")):
                    err("dropped_meetings[%d] must be exactly {weekday, reason} — the document "
                        "carries no dates" % i)
            if plan is not None:
                plan_drops = [(m.get("weekday"), m.get("reason"))
                              for m in (plan.get("dropped_meetings") or [])]
                doc_drops = [(m.get("weekday"), m.get("reason"))
                             for m in drops if isinstance(m, dict)]
                if doc_drops != plan_drops:
                    err("dropped_meetings do not equal the plan's derived drops")

    questions = d.get("open_questions")
    question_index = {}
    if questions is not None:
        if not isinstance(questions, list):
            err("open_questions must be a list")
        else:
            for i, q in enumerate(questions):
                tag = "open_questions[%d]" % i
                if not isinstance(q, dict):
                    err("%s is not a mapping" % tag)
                    continue
                for k in q:
                    if str(k) not in QUESTION_KEYS:
                        err("%s carries unknown field %r" % (tag, k))
                qid = str(q.get("question_id") or "")
                if not qid or qid in question_index:
                    err("%s question_id is missing or repeated" % tag)
                if q.get("control_ref") not in control_model:
                    err("%s.control_ref %r is not a control the pinned content profile declares"
                        % (tag, q.get("control_ref")))
                ms = q.get("meeting_scope")
                if ms is not None and scope_ids and ms not in scope_ids:
                    err("%s.meeting_scope %r is not a declared meeting scope" % (tag, ms))
                if not str(q.get("question") or "").strip():
                    err("%s.question is unfilled" % tag)
                if q.get("status") != "open":
                    err("%s.status is %r, not open — a question stays OPEN; drafting beside it "
                        "never closes it, and hiding it answers it by silence" % (tag, q.get("status")))
                question_index[qid] = q

    # THE TEACHING FORMAT'S OBJECTIVE SPINE (corrective 001): the record's sections are its learning
    # objectives, declared in `objective_scopes`; a first-format record declares none and reads on.
    objective_ids = []
    if teaching is not None:
        spine_problems, objective_ids = _objective_scope_problems(d, scope_ids)
        for problem in spine_problems:
            err(problem)

    # --- plan-side indexes for binding checks ---------------------------------------------------
    plan_fact_kinds = {}
    plan_members = set()
    plan_decisions = {}
    proj_refs = set()
    conditions = evaluate_conditions(plan, projection)
    if plan is not None:
        syl = ((plan.get("sources") or {}).get("official_syllabus") or {})
        for fact in (syl.get("facts") or []):
            if isinstance(fact, dict) and fact.get("fact_id"):
                plan_fact_kinds[str(fact.get("fact_id"))] = fact.get("kind")
        for m in (((plan.get("sources") or {}).get("public_course") or {}).get("members") or []):
            if isinstance(m, dict) and m.get("path"):
                plan_members.add(str(m.get("path")))
        for dec in (plan.get("instructor_decisions") or []):
            if isinstance(dec, dict) and dec.get("decision_id"):
                plan_decisions[str(dec.get("decision_id"))] = dec
    if projection is not None:
        for e in (projection.get("entries") or []):
            if isinstance(e, dict) and e.get("assessment_ref"):
                proj_refs.add(str(e.get("assessment_ref")))
    proj_hint_by_ref = {str(e.get("assessment_ref")): e.get("meeting_hint")
                        for e in ((projection or {}).get("entries") or []) if isinstance(e, dict)}

    # --- roles against the CONTENT PROFILE -------------------------------------------------------
    roles = d.get("roles")
    cited_proj_refs = set()
    if roles is not None:
        if not isinstance(roles, list) or not roles:
            err("document declares no roles")
            roles = []
        seen_identity = set()
        seen_claims = set()
        rank_sequence = []
        for i, role in enumerate(roles):
            tag = "roles[%d]" % i
            if not isinstance(role, dict):
                err("%s is not a mapping" % tag)
                continue
            for k in role:
                if str(k) not in ROLE_KEYS:
                    err("%s carries unknown field %r — labels, order, and rendering come from the "
                        "PROFILE, never from document fields" % (tag, k))
            rid = str(role.get("role_id") or "")
            prole = proles.get(rid)
            if prole is None:
                err("%s names role %r, which the pinned profile does not declare — the role "
                    "vocabulary is the profile's and it is closed" % (tag, rid))
                continue
            scope = str(role.get("scope") or "")
            if prole.get("scope") == "guide":
                if scope != "guide":
                    err("%s is a guide-scope role but names meeting scope instance %r" % (tag, scope))
            elif prole.get("scope") == tfmt.OBJECTIVE_SCOPE:
                # (a teaching-format section: one instance per learning objective)
                if scope not in objective_ids:
                    err("%s names objective scope %r, which the record's own objective_scopes does "
                        "not declare" % (tag, scope))
            else:
                if scope_ids and scope not in scope_ids:
                    err("%s names scope %r, which the record's own meeting_scopes does not declare"
                        % (tag, scope))
            identity = (scope, rid)
            if identity in seen_identity:
                err("%s repeats role identity (%s, %s) — a role appears once per scope" % (tag, scope, rid))
            seen_identity.add(identity)
            order_ids = objective_ids if prole.get("scope") == tfmt.OBJECTIVE_SCOPE else scope_ids
            scope_rank = 0 if scope == "guide" else (
                1 + order_ids.index(scope) if scope in order_ids else 99)
            rank_sequence.append((scope_rank, prole.get("order_index") or 0))
            status = role.get("status")
            if status not in ROLE_STATUSES:
                err("%s.status %r is outside %s" % (tag, status, list(ROLE_STATUSES)))
            claims = role.get("claims")
            if not isinstance(claims, list):
                err("%s.claims must be a list" % tag)
                claims = []
            mc = prole.get("max_claims")
            if isinstance(mc, int) and len(claims) > mc:
                err("%s carries %d claims and the profile bounds role %s at %d — the set is small "
                    "and profile-governed" % (tag, len(claims), rid, mc))
            if teaching is not None:
                for problem in _teaching_role_problems(tag, rid, prole, status, claims, d):
                    err(problem)
            if status in ("unsatisfied_unselected", "not_applicable", "omitted_advisory"):
                if claims:
                    err("%s has status %r yet it carries claims — an unsatisfied or absent role is "
                        "empty with its reason, never quietly filled" % (tag, status))
                if not str(role.get("reason") or "").strip():
                    err("%s has status %r but states no reason" % (tag, status))
            if status == "unsatisfied_unselected":
                controls = prole.get("allowed_controls") or []
                if controls:
                    q_scope = scope if prole.get("scope") == "meeting" else None
                    matched = any(q.get("control_ref") in controls
                                  and (q.get("meeting_scope") or None) == q_scope
                                  for q in question_index.values())
                    if not matched:
                        err("%s is unsatisfied for its control yet no open question stands for "
                            "(%s, %s) — an unselected control is raised, never hidden"
                            % (tag, controls, scope))

            effective = ([prole.get("register")] if prole.get("register") != "mixed"
                         else list(prole.get("contributing_registers") or []))
            policy = prole.get("presentation_policy")
            for j, claim in enumerate(claims):
                ctag = "%s.claims[%d]" % (tag, j)
                if not isinstance(claim, dict):
                    err("%s is not a mapping" % ctag)
                    continue
                for k in claim:
                    if str(k) not in claim_keys:
                        err("%s carries unknown field %r" % (ctag, k))
                cid = str(claim.get("claim_id") or "")
                if not cid:
                    err("%s missing claim_id" % ctag)
                elif cid in seen_claims:
                    err("%s repeats claim_id %r" % (ctag, cid))
                seen_claims.add(cid)
                reg = claim.get("register")
                if reg is None:
                    err("%s carries NO register — attribution is TOTAL" % ctag)
                    continue
                if isinstance(reg, (list, tuple)):
                    err("%s carries MORE THAN ONE register %r — attribution is EXCLUSIVE" % (ctag, reg))
                    continue
                if reg not in REGISTERS:
                    err("%s.register %r is outside the closed vocabulary %s" % (ctag, reg, list(REGISTERS)))
                    continue
                if reg not in effective:
                    err("%s wears register %r, which role %s does not admit (%s) — the profile "
                        "owns the register relationship" % (ctag, reg, rid, effective))
                if not str(claim.get("text") or "").strip():
                    err("%s.text is unfilled" % ctag)
                pres = claim.get("presentation")
                if pres not in PRESENTATIONS:
                    err("%s.presentation %r is outside %s" % (ctag, pres, list(PRESENTATIONS)))
                elif policy == "body_only" and pres != "body":
                    err("%s is record_only but role %s is body_only — a detail this role owes the "
                        "page may not be quietly suppressed" % (ctag, rid))
                elif policy == "record_only" and pres != "record_only":
                    err("%s is body but role %s is record_only — the profile declares that "
                        "treatment and the page never carries it" % (ctag, rid))

                sref = claim.get("source_ref")
                dref = claim.get("decision_ref")
                if reg in ("derived", "common"):
                    kind = _source_kind(sref)
                    if not str(sref or "").strip():
                        err("%s is %s but names no source_ref" % (ctag, reg))
                    elif not SOURCE_REF_RX.match(str(sref)) or kind is None:
                        err("%s.source_ref %r is outside the closed source grammar" % (ctag, sref))
                    else:
                        allowed = prole.get("allowed_sources") or []
                        if kind not in allowed:
                            err("%s cites source authority %r, which role %s does not permit (%s)"
                                % (ctag, kind, rid, allowed))
                        if reg == "common" and kind != "syllabus":
                            err("%s is common but its source is not the official syllabus — only "
                                "the syllabus makes a claim a course commitment" % ctag)
                        if plan is not None:
                            s = str(sref)
                            if kind == "syllabus":
                                fid = s.split(":", 1)[1]
                                if fid not in plan_fact_kinds:
                                    err("%s.source_ref %r names no bound syllabus fact" % (ctag, sref))
                            if kind == "public_course" and s.split(":", 1)[1] not in plan_members:
                                err("%s.source_ref %r names no bound public-course member" % (ctag, sref))
                            if kind == "projection":
                                if not conditions.get("projection_available"):
                                    err("%s cites the assessment projection but the plan binds "
                                        "none — absence is honest and never filled in" % ctag)
                                elif ":" in s:
                                    ref = s.split(":", 1)[1]
                                    if proj_refs and ref not in proj_refs:
                                        err("%s.source_ref %r names no entry of the bound "
                                            "projection" % (ctag, sref))
                                    else:
                                        cited_proj_refs.add(ref)
                                        if prole.get("scope") == "meeting":
                                            hint = proj_hint_by_ref.get(ref)
                                            wd = conditions.get("_weekday_by_scope", {}).get(scope)
                                            if hint != wd:
                                                err("%s uses %r at meeting %r but the projection "
                                                    "places it at %r — meeting-scoped use must "
                                                    "agree with the hint" % (ctag, ref, scope, hint))
                elif sref is not None:
                    err("%s is %s but carries a source_ref — a drafted or selected claim does not "
                        "wear a derivation's source" % (ctag, reg))

                if reg == "selected":
                    if not str(dref or "").strip():
                        err("%s is selected but names no decision_ref — a selected claim is a "
                            "deterministic projection of a recorded human decision" % ctag)
                    elif plan is not None:
                        dec = plan_decisions.get(str(dref))
                        if dec is None:
                            err("%s.decision_ref %r names no carried instructor decision — "
                                "invented, stale, or cross-week decisions bind nothing"
                                % (ctag, dref))
                        else:
                            if normalize_statement(claim.get("text")) != \
                                    normalize_statement(dec.get("statement")):
                                err("%s does not reproduce the human decision's exact statement "
                                    "after the one narrow normalization — opposite, altered, "
                                    "paraphrased, or invented text rejects; the human's words are "
                                    "the claim" % ctag)
                            controls = prole.get("allowed_controls")
                            kinds = prole.get("allowed_decision_kinds")
                            if controls is not None:
                                # THE CONTROL-BEARING KIND IS THE PROFILE'S, BY NAME OR NOT AT ALL
                                # (V01-007). This was the last consumer holding a literal
                                # `teaching_control`, so renaming the kind in a pinned profile would
                                # have silently stopped enforcing role control permissions here
                                # while every other consumer followed the rename.
                                if dec.get("kind") != input_check.control_bearing_kind(
                                        kind_model) or \
                                        dec.get("control_ref") not in controls:
                                    err("%s cites decision %r of kind %r / control %r, which role "
                                        "%s does not permit (%s)"
                                        % (ctag, dref, dec.get("kind"), dec.get("control_ref"),
                                           rid, controls))
                            # THE MEETING-SCOPE CHAIN, enforced at the point of use: a claim on a
                            # meeting page may cite only a decision bound to THAT meeting, and a
                            # week-level role may not cite a meeting-scoped decision at all.
                            if prole.get("scope") == "meeting":
                                if dec.get("scope") == "meeting":
                                    if str(dec.get("meeting_scope")) != scope:
                                        err("%s cites decision %r, which its instructor bound to "
                                            "meeting %r, on meeting %r — a meeting decision is "
                                            "never reused on another meeting"
                                            % (ctag, dref, dec.get("meeting_scope"), scope))
                                elif str(dec.get("control_ref")) in meeting_scoped_controls:
                                    err("%s cites decision %r for the meeting-scoped control %r, "
                                        "but that decision is %r-scoped — a week-only or term-only "
                                        "decision cannot ground a meeting control"
                                        % (ctag, dref, dec.get("control_ref"), dec.get("scope")))
                            elif dec.get("scope") == "meeting":
                                err("%s is a guide-scope claim citing decision %r, which its "
                                    "instructor bound to meeting %r — a week-level claim never "
                                    "carries one meeting's decision"
                                    % (ctag, dref, dec.get("meeting_scope")))
                            elif kinds is not None:
                                if dec.get("kind") not in kinds:
                                    err("%s cites decision %r of kind %r, which role %s does not "
                                        "permit (%s)" % (ctag, dref, dec.get("kind"), rid, kinds))
                elif dref is not None:
                    err("%s is %s but carries a decision_ref — citing a human record does not "
                        "make model text a human's, and a suggestion carries no authoritative "
                        "decision reference" % (ctag, reg))

                if reg == "guide_suggestion":
                    if claim.get("drafted") is not True:
                        err("%s is guide_suggestion but does not declare drafted: true" % ctag)
                    if claim.get("mathematical") is True:
                        if claim.get("unverified") is not True:
                            err("%s is a drafted mathematical claim but carries no unverified flag" % ctag)
                        cue_default = ((profile.get("presentation") or {})
                                       .get("drafted_point_of_use_cue") or "")
                        # (the teaching format prints no per-claim cue: its one review line carries
                        # the caution, and _teaching_role_problems refuses a cue on any claim)
                        if teaching is None and pres == "body" and not str(
                                claim.get("point_of_use_cue") or cue_default).strip():
                            err("%s is a drafted mathematical body claim but carries no "
                                "point-of-use cue" % ctag)
                    sbq = claim.get("stands_beside_question")
                    if sbq is not None and str(sbq) not in question_index:
                        err("%s.stands_beside_question %r names no open question" % (ctag, sbq))
                else:
                    for k in ("drafted", "mathematical", "unverified", "point_of_use_cue",
                              "stands_beside_question"):
                        if claim.get(k) is not None:
                            err("%s is %s but carries %r — drafted marking never appears on a "
                                "claim that is not a draft" % (ctag, reg, k))
                            break
        if rank_sequence != sorted(rank_sequence):
            err("roles are not in (scope order, profile order) order — the composed document is a "
                "deterministic projection of the record under the profile's own total order")

        # --- multiplicity and applicability from the PROFILE ------------------------------------
        present = {identity for identity in seen_identity}
        for rid, prole in proles.items():
            app = prole.get("applicability")
            targets = (["guide"] if prole.get("scope") == "guide" else
                       objective_ids if prole.get("scope") == tfmt.OBJECTIVE_SCOPE else scope_ids)
            for scope in targets:
                here = (scope, rid)
                if app == "required":
                    if here not in present:
                        err("required role %s is missing at scope %s — the profile owns "
                            "multiplicity and a required instance appears (possibly unsatisfied, "
                            "never absent)" % (rid, scope))
                elif app == "conditional":
                    cid = prole.get("condition_id")
                    if cid == "projection_places_assessment_at_meeting":
                        want = bool(conditions.get(cid, {}).get(scope)) if plan is not None else None
                    else:
                        want = conditions.get(cid) if plan is not None else None
                    if want is True and here not in present:
                        err("conditional role %s is missing at scope %s though its condition %s "
                            "holds — a true condition is presence, exactly" % (rid, scope, cid))
                    if want is False and here in present:
                        err("conditional role %s appears at scope %s though its condition %s does "
                            "not hold — a false condition is absence, exactly" % (rid, scope, cid))

    # --- visuals against BOTH profiles -----------------------------------------------------------
    visuals = d.get("visuals")
    role_instance_ids = {(str(r.get("scope") or ""), str(r.get("role_id") or ""))
                         for r in (d.get("roles") or []) if isinstance(r, dict)}
    if visuals is not None:
        if not isinstance(visuals, list):
            err("visuals must be a list (empty when the guide carries none)")
            visuals = []
        permitted = set(print_check.primitive_ids(print_profile))
        seen_vids = set()
        for i, v in enumerate(visuals):
            tag = "visuals[%d]" % i
            if not isinstance(v, dict):
                err("%s is not a mapping" % tag)
                continue
            for k in v:
                if str(k) not in VISUAL_KEYS:
                    err("%s carries unknown field %r; the visual grammar is closed" % (tag, k))
            vid = str(v.get("visual_id") or "")
            if not VISUAL_ID_RX.match(vid):
                err("%s.visual_id %r is not a v- slug" % (tag, vid))
            elif vid in seen_vids:
                err("%s repeats visual_id %r" % (tag, vid))
            seen_vids.add(vid)
            primitive = v.get("primitive")
            if primitive not in permitted:
                err("%s.primitive %r is outside the pinned print profile's closed primitive "
                    "vocabulary %s — a raw or external visual form is unsupported"
                    % (tag, primitive, sorted(permitted)))
            placement = v.get("placement")
            if not isinstance(placement, dict) or sorted(placement) != ["role_id", "scope"]:
                err("%s.placement must be exactly {scope, role_id}" % tag)
            else:
                pscope = str(placement.get("scope") or "")
                prid = str(placement.get("role_id") or "")
                prole = proles.get(prid)
                if prole is None:
                    err("%s is placed at role %r, which the pinned profile does not declare" % (tag, prid))
                elif prole.get("allows_visuals") is not True:
                    err("%s is placed at role %r, which the profile does not permit to carry a "
                        "visual" % (tag, prid))
                elif prole.get("scope") == "guide" and pscope != "guide":
                    err("%s places a guide-scope role at %r" % (tag, pscope))
                elif prole.get("scope") == "meeting" and scope_ids and pscope not in scope_ids:
                    err("%s places a meeting visual at %r, which the record's meetings do not "
                        "declare" % (tag, pscope))
                elif prole.get("scope") == tfmt.OBJECTIVE_SCOPE and pscope not in objective_ids:
                    err("%s places an objective visual at %r, which the record's learning objectives "
                        "do not declare" % (tag, pscope))
                elif (pscope, prid) not in role_instance_ids:
                    err("%s is placed at (%s, %s), where no role instance stands — a visual "
                        "renders at its point of use, never floating" % (tag, pscope, prid))
            if not str(v.get("description") or "").strip():
                err("%s carries no textual/semantic description" % tag)
            adaptation = v.get("adaptation")
            if adaptation is not None:
                if not isinstance(adaptation, dict):
                    err("%s.adaptation must be a mapping" % tag)
                else:
                    for k in adaptation:
                        if str(k) not in ADAPTATION_KEYS:
                            err("%s.adaptation carries unknown key %r" % (tag, k))
                    for f in ("source_concept", "preserved_information"):
                        if not str(adaptation.get(f) or "").strip():
                            err("%s adapts a source visual but states no %s — a source visual is "
                                "adapted under a stated record, never blindly shrunk in" % (tag, f))
            if primitive in permitted:
                _validate_visual_payload(v, err)

    # --- the extra-problem reserve ---------------------------------------------------------------
    if d.get("extra_problems") is not None:
        if teaching is None:
            for e in epc.validate_block(d.get("extra_problems"), profile, scope_ids,
                                        allowed_person_tokens=allowed_persons):
                err(e)
        else:
            # the teaching format's reserve: its own closed grammar, and the variety rules measured
            # against the worked examples, the shared example, and (where supplied) the bound page
            for e in epc.validate_block_teaching(
                    d.get("extra_problems"), profile, objective_ids,
                    allowed_person_tokens=allowed_persons,
                    worked_examples=[e for e in (d.get("worked_examples") or [])
                                     if isinstance(e, dict)],
                    shared_texts=_shared_example_texts(d), public_texts=public_texts):
                err(e)
    # --- the teaching format's structured blocks and record-wide rules ---------------------------
    if teaching is not None:
        for e in _worked_example_problems(d, profile, plan, objective_ids, allowed_persons):
            err(e)
        for e in _quick_check_problems(d, profile, objective_ids, allowed_persons):
            err(e)
        for e in _teaching_document_problems(d, profile, control_model, objective_ids):
            err(e)
        # (0.2.0) the wording caps refuse; the budgets only warn, in the run report. A first-edition
        # profile declares no wording, and this adds nothing there.
        for e in tfmt.wording_cap_problems(d, profile):
            err(e)
        if plan is not None:
            for e in _carried_decision_problems(d, profile, plan):
                err(e)

    # --- the displayed pacing block equals the plan's derivation, exactly --------------------
    doc_plans = d.get(plan_check.TIMING_DERIVED_KEY)
    if plan is not None:
        plan_plans = plan.get(plan_check.TIMING_DERIVED_KEY)
        if plan_plans is not None and doc_plans is None:
            err("the resolved plan derived meeting time plans and the guide record carries none — "
                "the planned graded-work minutes must reach the page, never silently vanish")
        elif plan_plans is None and doc_plans is not None:
            err("the guide record carries meeting time plans the resolved plan never derived — a "
                "time plan is derived from declared allocations, never asserted on the page")
        elif plan_plans is not None and doc_plans != plan_plans:
            err("TIMING DISAGREEMENT: the guide record's meeting time plans do not equal the "
                "resolved plan's derived block — the displayed pacing is the derivation exactly, "
                "and a differing figure on the page is refused, not reconciled")
    elif doc_plans is not None:
        # no plan supplied: the block still has to be internally sound
        probe = {"meeting_instances": None, plan_check.TIMING_DERIVED_KEY: doc_plans,
                 plan_check.TIMING_REQUEST_KEY: [
                     {"assessment_ref": a.get("assessment_ref"), "meeting_scope": tp.get("scope_id"),
                      "sitting_minutes": a.get("sitting_minutes")}
                     for tp in doc_plans if isinstance(tp, dict)
                     for a in (tp.get("allocations") or []) if isinstance(a, dict)]}
        found = []
        plan_check._timing_block_problems(probe, found)
        for e in found:
            err("meeting time plans: %s" % e)
    if doc_plans is not None:
        scope_ids_present = {str(s.get("scope_id")) for s in (d.get("meeting_scopes") or [])
                             if isinstance(s, dict)}
        for tp in doc_plans if isinstance(doc_plans, list) else []:
            if isinstance(tp, dict) and str(tp.get("scope_id")) not in scope_ids_present:
                err("meeting time plan names meeting %r, which the guide record does not carry"
                    % tp.get("scope_id"))

    # --- the workload block equals the plan's derivation, exactly (V01-002) ----------------------
    doc_work = d.get(plan_check.WORKLOAD_DERIVED_KEY)
    if plan is not None:
        plan_work = plan.get(plan_check.WORKLOAD_DERIVED_KEY)
        if plan_work is not None and doc_work is None:
            err("the resolved plan derived graded work outside class time and the guide record "
                "carries none — out-of-class and undeclared graded work reaches the page in words, "
                "never silently vanishes")
        elif plan_work is None and doc_work is not None:
            err("the guide record carries a graded-workload block the resolved plan never derived")
        elif plan_work is not None and doc_work != plan_work:
            err("WORKLOAD DISAGREEMENT: the guide record's graded-workload block does not equal "
                "the resolved plan's derived block")
    elif doc_work is not None:
        probe = {plan_check.WORKLOAD_DERIVED_KEY: doc_work,
                 plan_check.TIMING_DERIVED_KEY: doc_plans}
        found = []
        plan_check._workload_block_problems(probe, found)
        for e in found:
            err("graded workload: %s" % e)

    # --- the DISPLAYED pacing across every printed text agrees with the authoritative allocation
    # (V01-002; the whole printed surface since V01-003) ------------------------------------------
    for e in flow_timing_problems(d, profile):
        err(e)

    if d.get("assessment_refs") is not None:
        declared = set(str(x) for x in (d.get("assessment_refs") or []))
        if declared != cited_proj_refs:
            err("assessment_refs %r do not equal the projection references the claims actually "
                "cite %r — the declared inventory and the used inventory must agree"
                % (sorted(declared), sorted(cited_proj_refs)))
        if projection is not None and not declared <= proj_refs:
            err("assessment_refs name entries the bound projection does not carry")

    prov = str(d.get("provenance_and_limits") or "")
    footer = str((profile.get("presentation") or {}).get("footer_text") or "")
    if prov and footer and normalize_statement(prov) != normalize_statement(footer):
        err("provenance_and_limits does not equal the profile's governed footer_text — the footer "
            "is the profile's, never improvised")
    low = prov.lower()
    for needle in PROVENANCE_NEEDLES:
        if needle not in low:
            err("provenance_and_limits does not state %r" % needle)
    for phrase in ("reviewed and approved", "checked by the harness", "verified correct"):
        if phrase in low:
            err("provenance_and_limits claims review (%r) — no review event occurs before the "
                "document reaches its reader" % phrase)

    printed = _printed_texts(d, profile)
    claim_level = [(label, text) for label, text in printed
                   if not label.startswith("provenance footer")]
    for problem in screens.logistics_problems(claim_level, person_tokens=person_tokens,
                                              allowed_person_tokens=allowed_persons):
        err("OFFERING BOUNDARY: %s" % problem)
    for problem in screens.clean_output_problems(printed):
        err("CLEAN OUTPUT: %s" % problem)
    for label, text in printed:
        lowt = " ".join(str(text).lower().split())
        for tok in GOVERNANCE_NARRATION_TOKENS:
            if re.search(r"\b%s\b" % re.escape(tok), lowt):
                err("%s carries governance narration (%r) — the page teaches; the records govern"
                    % (label, tok))
                break
    for hit in _scan_private(d):
        err("BOUNDARY: %s" % hit)
    return errs


def validate_rendered(d, profile, markdown, plan=None):
    """The rendered half: what the composed page actually carries, under the profile's labels."""
    errs = []
    if not isinstance(markdown, str) or not markdown.strip():
        return ["composed markdown is empty"]
    if not isinstance(profile, dict):
        return ["no profile was supplied for the rendered half"]
    if tfmt.teaching_format_of(profile) is not None:
        return _validate_rendered_teaching(d, profile, markdown, plan=plan)
    proles = profile_check.roles_by_id(profile)
    low = markdown.lower()
    for tok in FORBIDDEN_RENDER_TOKENS:
        if tok in low:
            errs.append("the rendered guide prints the register mark or display label %r" % tok)
    for tok in FEEDBACK_PAGE_TOKENS:
        if tok in low:
            errs.append("the rendered guide carries a dedicated feedback surface (%r) — post-use "
                        "observations live in an internal record outside the teacher-facing "
                        "artifact" % tok)
    week = d.get("week") or {}
    course = d.get("course") or {}
    title = "# Week %s Instructor Guide" % week.get("number")
    if title not in markdown:
        errs.append("the rendered guide does not open with the profile's title rule for week %r"
                    % week.get("number"))
    if week.get("theme") and str(week.get("theme")) not in markdown:
        errs.append("the rendered guide does not carry the plan's theme %r" % week.get("theme"))
    offering_line = "%s-%s" % (course.get("label"), course.get("offering"))
    for needle in (str(course.get("title") or ""), str(course.get("term") or ""), offering_line):
        if needle and needle not in markdown:
            errs.append("the rendered guide does not carry the offering identity %r" % needle)
    banner = " ".join(str((profile.get("presentation") or {}).get("status_banner") or "").split())
    if banner and banner not in " ".join(markdown.split()):
        errs.append("the rendered guide does not carry the governed review-copy status banner")
    for s in (d.get("meeting_scopes") or []):
        if isinstance(s, dict) and ("# %s" % s.get("label")) not in markdown:
            errs.append("the rendered guide carries no page for meeting %r" % s.get("label"))
    if plan is not None:
        for m in (plan.get("meeting_instances") or []):
            t = str(m.get("time") or "")
            if t and t not in markdown:
                errs.append("the rendered guide does not carry meeting %r's scheduled time %r"
                            % (m.get("label"), t))
    # the displayed pacing: every derived time plan renders its heading and its exact lines
    for tp in (d.get(plan_check.TIMING_DERIVED_KEY) or []):
        if not isinstance(tp, dict):
            continue
        if ("## %s" % plan_check.TIME_PLAN_LABEL) not in markdown:
            errs.append("the rendered guide carries no %r heading for meeting %r"
                        % (plan_check.TIME_PLAN_LABEL, tp.get("scope_id")))
        for line in plan_check.time_plan_display_lines(tp):
            if ("- %s" % line) not in markdown:
                errs.append("the rendered guide does not display the planned pacing line %r for "
                            "meeting %r — the page shows the derivation exactly"
                            % (line, tp.get("scope_id")))
    if d.get(plan_check.TIMING_DERIVED_KEY) is None and \
            ("## %s" % plan_check.TIME_PLAN_LABEL) in markdown:
        errs.append("the rendered guide prints a %r block the record never derived"
                    % plan_check.TIME_PLAN_LABEL)
    # the graded work outside class time: rendered once, exactly, or not at all
    workload = d.get(plan_check.WORKLOAD_DERIVED_KEY)
    if workload is not None:
        if markdown.count("## %s" % plan_check.WORKLOAD_LABEL) != 1:
            errs.append("the rendered guide does not carry exactly one %r block"
                        % plan_check.WORKLOAD_LABEL)
        for line in plan_check.workload_display_lines(workload):
            if ("- %s" % line) not in markdown:
                errs.append("the rendered guide does not display the graded-workload line %r — "
                            "the page shows the derivation exactly" % line)
    elif ("## %s" % plan_check.WORKLOAD_LABEL) in markdown:
        errs.append("the rendered guide prints a %r block the record never derived"
                    % plan_check.WORKLOAD_LABEL)

    joined = " ".join(markdown.split())
    lines = markdown.split("\n")
    lead = str((profile.get("presentation") or {}).get("unresolved_question_lead") or "")
    for role in (d.get("roles") or []):
        if not isinstance(role, dict):
            continue
        prole = proles.get(role.get("role_id")) or {}
        label = str(prole.get("label") or "")
        has_body = any(isinstance(c, dict) and c.get("presentation") == "body"
                       for c in (role.get("claims") or []))
        renders_question = prole.get("unresolved_treatment") == "render_question_at_point_of_use" \
            and any(q.get("control_ref") in (prole.get("allowed_controls") or [])
                    for q in (d.get("open_questions") or []) if isinstance(q, dict))
        if (has_body or renders_question) and label \
                and role.get("role_id") != "provenance_and_limits" \
                and ("## %s" % label) not in markdown:
            # provenance_and_limits renders as the one restrained footer, never under a heading
            errs.append("the rendered guide carries no %r heading, which the profile's role %s "
                        "declares" % (label, role.get("role_id")))
        for claim in (role.get("claims") or []):
            if not isinstance(claim, dict):
                continue
            probe = " ".join(str(claim.get("text") or "").split())[:48]
            if not probe:
                continue
            if claim.get("presentation") == "record_only":
                if probe in joined:
                    errs.append("record_only claim %s appears in the rendered guide" % claim.get("claim_id"))
                continue
            if probe not in joined:
                errs.append("claim %s is marked for the body but does not appear in the rendered "
                            "guide" % claim.get("claim_id"))
                continue
            if claim.get("register") == "guide_suggestion" and claim.get("mathematical") is True:
                cue = str(claim.get("point_of_use_cue")
                          or (profile.get("presentation") or {}).get("drafted_point_of_use_cue") or "")
                host = None
                short = probe[:24]
                for idx, line in enumerate(lines):
                    if short and short in " ".join(line.split()):
                        host = idx
                        break
                window = "\n".join(lines[host:host + 5]) if host is not None else ""
                if cue and cue not in window:
                    errs.append("drafted mathematical claim %s renders without its point-of-use "
                                "cue within reach" % claim.get("claim_id"))

    # unresolved questions render at their actual point of use where the profile says so
    for q in (d.get("open_questions") or []):
        if not isinstance(q, dict):
            continue
        owner = None
        for rid, prole in proles.items():
            if prole.get("unresolved_treatment") == "render_question_at_point_of_use" and \
                    q.get("control_ref") in (prole.get("allowed_controls") or []):
                owner = (rid, prole)
                break
        if owner is None:
            continue  # record-only treatment: legitimate exactly because the profile declares it
        qtext = " ".join(str(q.get("question") or "").split())
        if qtext and qtext not in joined:
            errs.append("open question %s is owed at its point of use but does not render — a "
                        "question suppressed from the page hides an unresolved control"
                        % q.get("question_id"))
        elif lead and qtext:
            host = None
            for idx, line in enumerate(lines):
                if qtext[:24] in " ".join(line.split()):
                    host = idx
                    break
            window = "\n".join(lines[max(0, (host or 0) - 1):(host or 0) + 2])
            if lead not in window:
                errs.append("open question %s renders without the governed lead %r"
                            % (q.get("question_id"), lead))

    # the appendix: governed heading, one DERIVED chooser row per card, every card present
    appendix = (profile.get("appendix") or {})
    heading = str(appendix.get("heading") or "")
    if heading and ("# %s" % heading) not in markdown:
        errs.append("the rendered guide carries no extra-practice appendix heading")
    for p in (d.get("extra_problems") or []):
        if not isinstance(p, dict):
            continue
        display = str(p.get("problem_id") or "").upper()
        if ("| %s |" % display) not in markdown:
            errs.append("the derived chooser carries no row for problem %s — the chooser and the "
                        "cards may never disagree" % display)
        if ("### %s - %s" % (display, p.get("title"))) not in markdown:
            errs.append("the rendered appendix carries no card for problem %s" % display)
    for v in (d.get("visuals") or []):
        if isinstance(v, dict) and str(v.get("description") or ""):
            probe = " ".join(str(v.get("description")).split())[:48]
            if probe and probe not in joined:
                errs.append("visual %s does not render its textual/semantic description"
                            % v.get("visual_id"))
    return errs


FIRST_FORMAT_CUE_LITERAL = "Draft - check the numbers before class."
# the first format's and the first teaching layout's meeting-page section words, none of which the
# revised teaching format prints
MEETING_PAGE_LABELS = ("The move to land", "Possible opening", "At the board", "Prompts",
                       "Flexible flow", "If the room is quiet", "In scope / out of scope",
                       "Brief closing check", "Today in one line", "Plan for the class",
                       "Objectives (write on the board)", "Exit ticket or quiz",
                       "If you have extra time")


def _probe(text, n=40):
    first = str(text or "").strip().split("\n")[0]
    return " ".join(first.split())[:n]


def objective_heading(d, profile, scope_id):
    """The heading an objective's section opens with: "<label> <number>: <the objective>", the
    objective as its edition prints it (`tfmt.printed_objective`)."""
    numbers = tfmt.objective_numbers(d)
    return "%s %s: %s" % (tfmt.section_label(profile), numbers.get(str(scope_id), "?"),
                          tfmt.printed_objective(d, profile, scope_id))


def _shows_teaching(d, profile, role):
    """Whether a teaching-format section prints a heading: content or a visual, a satisfied
    structured host, or a notes area with lines to print."""
    rid = role.get("role_id")
    if rid == "provenance_and_limits":
        return False
    if rid == tfmt.NOTES_ROLE:
        return int(((profile.get("presentation") or {}).get("notes_lines")) or 0) > 0
    claims = [c for c in (role.get("claims") or [])
              if isinstance(c, dict) and c.get("presentation") != "record_only"]
    if claims or _visuals_at_role(d, role.get("scope"), rid):
        return True
    return rid in _STRUCTURED_HOSTS and role.get("status") == "satisfied"


def teaching_heading_sequence(d, profile):
    """The headings the teaching-format composer prints, in printed order, derived from the record
    and the profile alone: the overview's sections, the gathered choices, then each learning
    objective's section (opening "<label> <n>: <objective>") with its parts in the format's order,
    then the extra problems. The rendered check requires them in exactly this order, which is what
    "organized by the week's learning objectives" means on paper."""
    proles = profile_check.roles_by_id(profile)
    tf = tfmt.teaching_format_of(profile) or {}
    roles = [r for r in (d.get("roles") or []) if isinstance(r, dict)]
    seq = []
    guide = sorted([r for r in roles if r.get("scope") == "guide"],
                   key=lambda r: (proles.get(r.get("role_id")) or {}).get("order_index") or 0)
    # (corrective 002) the week map opens the overview, before its sections
    if tfmt.week_map(d, profile):
        seq.append("## %s" % " ".join(str(tfmt.week_map_decl(profile).get("label") or "").split()))
    for r in guide:
        if _shows_teaching(d, profile, r):
            seq.append("## %s" % (proles.get(r.get("role_id")) or {}).get("label"))
    if [q for q in (d.get("open_questions") or []) if isinstance(q, dict)]:
        seq.append("## %s" % tf.get("gathered_questions_label"))
    for s in (d.get("objective_scopes") or []):
        if not isinstance(s, dict):
            continue
        sid = s.get("scope_id")
        seq.append("# %s" % objective_heading(d, profile, sid))
        scoped = sorted([r for r in roles if r.get("scope") == sid],
                        key=lambda r: (proles.get(r.get("role_id")) or {}).get("order_index") or 0)
        for r in scoped:
            if _shows_teaching(d, profile, r):
                seq.append("## %s" % (proles.get(r.get("role_id")) or {}).get("label"))
    if [p for p in (d.get("extra_problems") or []) if isinstance(p, dict)]:
        seq.append("# %s" % (profile.get("appendix") or {}).get("heading"))
    return seq


def _visuals_at_role(d, scope, role_id):
    return [v for v in (d.get("visuals") or []) if isinstance(v, dict)
            and isinstance(v.get("placement"), dict)
            and str(v["placement"].get("scope")) == str(scope)
            and str(v["placement"].get("role_id")) == str(role_id)]


def _section_of(markdown, heading):
    """The Markdown from one '# ' heading to the next '# ' heading (or the end)."""
    at = markdown.find("\n%s\n" % heading)
    if at < 0:
        return ""
    rest = markdown[at + len(heading) + 2:]
    nxt = re.search(r"\n# ", rest)
    return rest[:nxt.start()] if nxt else rest


def _validate_rendered_teaching(d, profile, markdown, plan=None):
    """THE RENDERED HALF OF THE TEACHING FORMAT (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, corrective
    001): the sections in the format's order under the profile's labels; one identity line naming
    the course, the term, and the week's date range and no section; ONE review line carrying the
    caution and no per-claim cue; every open question printed once, in the one gathered list on the
    week overview; each learning objective's section under its own heading, with its worked
    examples and its quick check; the derived chooser and every extra-problem card; no meeting,
    weekday, clock time, or graded-work block anywhere on the page."""
    errs = []
    tf = tfmt.teaching_format_of(profile) or {}
    pres = profile.get("presentation") or {}
    low = markdown.lower()
    joined = " ".join(markdown.split())
    for tok in FORBIDDEN_RENDER_TOKENS:
        if tok in low:
            errs.append("the rendered guide prints the register mark or display label %r" % tok)
    for tok in FEEDBACK_PAGE_TOKENS:
        if tok in low:
            errs.append("the rendered guide carries a dedicated feedback surface (%r)" % tok)
    week = d.get("week") or {}
    course = d.get("course") or {}
    if ("# Week %s Instructor Guide" % week.get("number")) not in markdown:
        errs.append("the rendered guide does not open with the profile's title rule for week %r"
                    % week.get("number"))
    if week.get("theme") and str(week.get("theme")) not in markdown:
        errs.append("the rendered guide does not carry the plan's theme %r" % week.get("theme"))
    for needle in (str(course.get("label") or ""), str(course.get("title") or ""),
                   str(course.get("term") or "")):
        if needle and needle not in markdown:
            errs.append("the rendered guide does not carry the course identity %r" % needle)
    offering_line = "%s-%s" % (course.get("label"), course.get("offering"))
    if course.get("offering") and offering_line in markdown:
        errs.append("the rendered guide names the section (%r) — one guide serves every section, so "
                    "its identity line names the course, the term, and the week only" % offering_line)
    if plan is not None:
        span = tfmt.week_span(plan)
        if span not in markdown:
            errs.append("the rendered guide does not carry the week's date range %r" % span)
        for m in (plan.get("meeting_instances") or []):
            # (a meeting's date can be the week's first or last day, which the identity line prints
            # as the week's range; the weekday words themselves are refused below wherever they are)
            for what, value, printed in (
                    ("time", m.get("time"), str(m.get("time") or "") in markdown),
                    ("label", m.get("label"), ("\n# %s\n" % m.get("label")) in markdown)):
                if value and printed:
                    errs.append("the rendered guide prints meeting %r's %s %r — the teaching format "
                                "names no meeting" % (m.get("label"), what, value))
    for problem in tfmt.neutrality_problems((), [("the rendered guide", markdown)]):
        errs.append(problem)
    for label in (plan_check.TIME_PLAN_LABEL, plan_check.WORKLOAD_LABEL) + MEETING_PAGE_LABELS:
        if ("## %s\n" % label) in markdown:
            errs.append("the rendered guide prints a %r section, which the teaching format never "
                        "prints" % label)
    # ONE review line, carrying the caution once; no per-claim cue anywhere
    banner = " ".join(str(pres.get("status_banner") or "").split())
    if banner and joined.count(banner) != 1:
        errs.append("the rendered guide carries the review line %d time(s); the teaching format "
                    "prints it exactly once, at the top" % joined.count(banner))
    elif banner and joined.find(banner) > joined.find("## "):
        errs.append("the review line does not stand at the top, before the first section")
    if FIRST_FORMAT_CUE_LITERAL.lower() in low:
        errs.append("the rendered guide prints the first format's per-claim cue — the teaching format "
                    "prints no cue after a drafted claim")
    caution = "check the numbers before class"
    if low.count(caution) != 1:
        errs.append("the check-the-numbers caution appears %d time(s); the teaching format prints it "
                    "once, on the review line" % low.count(caution))
    # the sections, in order, under the profile's labels
    at = 0
    for heading in teaching_heading_sequence(d, profile):
        found = None
        for candidate in ("\n" + heading + "\n", "\n" + heading + " "):
            pos = markdown.find(candidate, at)
            if pos >= 0 and (found is None or pos < found):
                found = pos
        if found is None:
            errs.append("the rendered guide does not carry the heading %r where the format places "
                        "it (sections follow the format's order)" % heading)
            continue
        at = found + 1
    # body claims printed, record-only claims not printed
    for role in (d.get("roles") or []):
        if not isinstance(role, dict):
            continue
        for claim in (role.get("claims") or []):
            if not isinstance(claim, dict):
                continue
            probe = _probe(claim.get("text"), 48)
            if not probe:
                continue
            if claim.get("presentation") == "record_only":
                if probe in joined:
                    errs.append("record_only claim %s appears in the rendered guide" % claim.get("claim_id"))
                continue
            if probe not in joined:
                errs.append("claim %s is marked for the body but does not appear in the rendered "
                            "guide" % claim.get("claim_id"))
            for ext in ("board", "subheading", "student_says"):
                if claim.get(ext) and _probe(claim.get(ext)) not in joined:
                    errs.append("claim %s's %s does not appear in the rendered guide"
                                % (claim.get("claim_id"), ext))
    # every open question printed once, in the gathered list on the overview
    questions = [q for q in (d.get("open_questions") or []) if isinstance(q, dict)]
    first_objective = None
    for s in (d.get("objective_scopes") or []):
        if isinstance(s, dict):
            pos = markdown.find("\n# %s\n" % objective_heading(d, profile, s.get("scope_id")))
            if pos >= 0:
                first_objective = pos if first_objective is None else min(first_objective, pos)
    gathered = "## %s" % tf.get("gathered_questions_label")
    lead = " ".join(str(pres.get("unresolved_question_lead") or "").split())
    if questions:
        if markdown.count(gathered) != 1:
            errs.append("the rendered guide does not carry exactly one %r list" % gathered)
        if lead and joined.count(lead) != 1:
            errs.append("the gathered choices' lead does not appear exactly once")
        for q in questions:
            qtext = " ".join(str(q.get("question") or "").split())
            n = joined.count(qtext) if qtext else 0
            pos = markdown.find(str(q.get("question") or "").strip()[:30])
            if n != 1:
                errs.append("open question %s appears %d time(s); every open question prints once, "
                            "in the gathered list" % (q.get("question_id"), n))
            elif first_objective is not None and pos > first_objective:
                errs.append("open question %s prints inside an objective's section; the teaching "
                            "format gathers every open question on the week overview"
                            % q.get("question_id"))
    elif gathered in markdown:
        errs.append("the rendered guide prints a %r list with no open question behind it" % gathered)
    # each objective's section: its worked examples and its quick check, inside it
    for s in (d.get("objective_scopes") or []):
        if not isinstance(s, dict):
            continue
        sid = str(s.get("scope_id"))
        section = _section_of(markdown, "# %s" % objective_heading(d, profile, sid))
        if not section:
            errs.append("objective %s has no section under its own heading" % sid)
            continue
        flat = " ".join(section.split())
        k = 0
        for e in (d.get("worked_examples") or []):
            if not isinstance(e, dict) or str(e.get("objective_scope")) != sid:
                continue
            k += 1
            head = "### Example %d: %s" % (k, " ".join(str(e.get("title") or "").split()))
            if head not in section:
                errs.append("worked example %s does not render under %r in objective %s's section"
                            % (e.get("example_id"), head, sid))
            parts = [e.get("statement"), e.get("answer"), e.get("emphasize"), e.get("common_error")]
            parts += [st.get("text") for st in (e.get("steps") or []) if isinstance(st, dict)]
            for part in parts:
                if _probe(part) and _probe(part) not in flat:
                    errs.append("worked example %s does not render all of its parts (%r)"
                                % (e.get("example_id"), _probe(part)))
                    break
        for q in (d.get("quick_checks") or []):
            if not isinstance(q, dict) or str(q.get("objective_scope")) != sid:
                continue
            for part in (q.get("question"), q.get("expected_answer")):
                if _probe(part) and _probe(part) not in flat:
                    errs.append("objective %s's quick check does not render in its section (%r)"
                                % (sid, _probe(part)))
                    break
    # the extra problems: heading, derived chooser, one card per problem
    problems = [p for p in (d.get("extra_problems") or []) if isinstance(p, dict)]
    if problems:
        numbers = tfmt.objective_numbers(d)
        for row in tfmt.teaching_chooser_rows(problems, numbers):
            line = "| %s | %s | %s | %s | %s |" % (row["display_id"], row["setting"], row["task"],
                                                  row["level"], row["objective"])
            if line not in markdown:
                errs.append("the derived chooser carries no row for problem %s — the chooser and the "
                            "cards may never disagree" % row["display_id"])
        for p in problems:
            head = "### %s. %s" % (str(p.get("problem_id") or "").upper(),
                                   " ".join(str(p.get("title") or "").split()))
            if ("%s\n" % head) not in markdown:
                errs.append("the extra problems carry no card %r" % head)
            for part in (p.get("prompt"), p.get("walkthrough"), p.get("wrong_turn")):
                if _probe(part) and _probe(part) not in joined:
                    errs.append("extra problem %s does not render all of its parts"
                                % str(p.get("problem_id")).upper())
                    break
    for v in (d.get("visuals") or []):
        if isinstance(v, dict) and str(v.get("description") or ""):
            probe = " ".join(str(v.get("description")).split())[:48]
            if probe and probe not in joined:
                errs.append("visual %s does not render its textual/semantic description"
                            % v.get("visual_id"))
    errs.extend(_rendered_planning_problems(d, profile, markdown))
    return errs


def _between(text, start, ends):
    """The text after the first `start` up to the nearest of `ends` ('' when `start` is absent)."""
    at = text.find(start)
    if at < 0:
        return ""
    rest = text[at + len(start):]
    cut = [rest.find(e) for e in ends if rest.find(e) >= 0]
    return rest[:min(cut)] if cut else rest


def _rendered_planning_problems(d, profile, markdown):
    """THE RENDERED HALF OF CORRECTIVE 002: the week map once, on the overview, carrying every
    objective's lines in order and the one quick-check statement; each marked place to stop in place
    and no other; each objective opening with what students should leave with; a data table with its
    problem and a result table after the steps; every question for the class where it belongs; and a
    real-data problem's source under it."""
    errs = []
    proles = profile_check.roles_by_id(profile)
    decl = tfmt.week_map_decl(profile)
    label = " ".join(str(decl.get("label") or "").split())
    entries = tfmt.week_map(d, profile)
    # THE FIRST OBJECTIVE'S HEADING, found as it prints (CURR-HARNESS-V1-AUDIT-FIX-001): "# Objective 1: ...". This
    # used to search for "\n# Objective: ", which no heading carries, so `first_objective` was always -1 and the
    # week map's placement before the first objective was never checked.
    first_objective = -1
    for s in (d.get("objective_scopes") or []):
        if isinstance(s, dict):
            pos = markdown.find("\n# %s\n" % objective_heading(d, profile, s.get("scope_id")))
            if pos >= 0:
                first_objective = pos if first_objective < 0 else min(first_objective, pos)
    if entries:
        heading = "\n## %s\n" % label
        if markdown.count(heading) != 1:
            errs.append("the rendered guide does not carry exactly one %r section" % label)
        elif first_objective >= 0 and markdown.find(heading) > first_objective:
            errs.append("the week map does not stand in the overview, before the first objective")
        elif markdown.find("\n## ") != markdown.find(heading):
            errs.append("the week map does not open the overview, before its first section")
        section = _between(markdown, heading, ("\n## ", "\n# ", "\n---\n"))
        flat = " ".join(section.split())
        lead = " ".join(str(decl.get("lead_in") or "").split())
        if lead and lead not in flat:
            errs.append("the week map does not carry its lead-in")
        at = 0
        for entry in entries:
            for line in ["**%s**" % " ".join(entry["heading"].split())] + [
                    "- %s: %s" % (" ".join(lab.split()), " ".join(text.split()))
                    for lab, text in entry["lines"]]:
                pos = section.find(line, at)
                if pos < 0:
                    errs.append("the week map does not carry %r where the record puts it (the map is "
                                "composed from the record, never authored)" % line[:80])
                else:
                    at = pos + 1
    note = "not an exit ticket"
    if markdown.lower().count(note) != 1:
        errs.append("the statement that a quick check is %s prints %d time(s); it prints once, in the "
                    "week map" % (note, markdown.lower().count(note)))
    stop_label = tfmt.stop_labels(profile)[0]
    by_objective = tfmt.examples_by_objective(d)
    lecture_label = (proles.get(tfmt.LECTURE_ROLE) or {}).get("label")
    examples_label = (proles.get(tfmt.WORKED_EXAMPLES_ROLE) or {}).get("label")
    takeaways_label = (proles.get(tfmt.TAKEAWAYS_ROLE) or {}).get("label")
    for s in (d.get("objective_scopes") or []):
        if not isinstance(s, dict):
            continue
        sid = str(s.get("scope_id"))
        section = _section_of(markdown, "# %s" % objective_heading(d, profile, sid))
        if not section:
            continue
        first = re.search(r"^## (.+)$", section, re.M)
        if takeaways_label and (not first or first.group(1) != takeaways_label):
            errs.append("objective %s does not open with %r directly under its heading"
                        % (sid, takeaways_label))
        examples = by_objective.get(sid, [])
        stops = tfmt.stop_positions(s)
        printed = section.count("**%s:**" % stop_label)
        if printed != len(stops):
            errs.append("objective %s prints %d place(s) to stop and marks %d — a place to stop prints "
                        "where it is marked and nowhere else" % (sid, printed, len(stops)))
        for pos in stops:
            line = "**%s:** %s" % (stop_label, tfmt.stop_words(pos, examples))
            if pos == tfmt.STOP_AFTER_LECTURE:
                region = _between(section, "## %s\n" % lecture_label, ("\n## ",))
            else:
                k = next((i for i, e in enumerate(examples, 1) if str(e.get("example_id")) == pos), 0)
                region = _between(section, "### Example %d: " % k, ("\n### ", "\n## "))
            if line not in region:
                errs.append("objective %s does not print %r in place" % (sid, line))
        for k, e in enumerate(examples, 1):
            block = _between(section, "### Example %d: " % k, ("\n### ", "\n## "))
            steps = len([x for x in (e.get("steps") or []) if isinstance(x, dict)])
            answer = block.find("**Answer.**")
            table = e.get("table")
            if isinstance(table, dict):
                row = "| " + " | ".join(" ".join(str(h).split()) for h in table.get("header") or []) + " |"
                tpos = block.find(row)
                last_step = block.find("**Step %d." % steps)
                if tpos < 0:
                    errs.append("worked example %s does not print its table" % e.get("example_id"))
                elif tfmt.table_kind(e) == "result" and not (last_step < tpos < answer):
                    errs.append("worked example %s's result table does not print after the steps and "
                                "before the answer" % e.get("example_id"))
                elif tfmt.table_kind(e) != "result" and not (0 <= tpos < block.find("**Step 1.")):
                    errs.append("worked example %s's data table does not print with the problem, before "
                                "the steps" % e.get("example_id"))
            asks = tfmt.asks_of(e)

            def _step_of(q):
                at = q.get("at_step")
                return at if isinstance(at, int) and not isinstance(at, bool) else None
            places = sorted({_step_of(q) for q in asks}, key=lambda x: (x is None, x or 0))
            if block.count("**Ask the class**") != len(places):
                errs.append("worked example %s prints %d 'Ask the class' block(s) for %d place(s)"
                            % (e.get("example_id"), block.count("**Ask the class**"), len(places)))
            for q in asks:
                # (corrective 003) each question is looked for INSIDE its expected place — after the
                # named step, or after the steps — under the label, so a question that repeats the
                # board text or a step's sentence passes when it prints where it belongs
                question = " ".join(str(q.get("question") or "").split())
                at = _step_of(q)
                lo = block.find("**Step %d." % (at if at else steps))
                hi = block.find("**Step %d." % (at + 1)) if at and at < steps else answer
                region = block[lo:hi if hi >= 0 else len(block)] if lo >= 0 else ""
                label_at = region.find("**Ask the class**")
                if not question or label_at < 0 or question not in region[label_at:]:
                    errs.append("worked example %s does not print its question for the class %s"
                                % (e.get("example_id"), "after step %d" % at if at else
                                   "after the steps"))
    for p in (d.get("extra_problems") or []):
        if isinstance(p, dict) and tfmt.data_source_line(p):
            card = _between(markdown, "### %s. " % str(p.get("problem_id") or "").upper(),
                            ("\n### ", "\n---\n"))
            if ("**Data:** %s" % tfmt.data_source_line(p)) not in card:
                errs.append("extra problem %s does not print its data source under it"
                            % str(p.get("problem_id")).upper())
    return errs


def paired_print_profile_path(profile):
    """The print profile that pairs with a content profile (CURR-HARNESS-V1-AUDIT-FIX-001): the second edition's
    calm layout for the second edition's content profile (it declares wording limits), the first edition's
    flowing layout for the teaching format's first edition, and the first format's print profile otherwise —
    the same pairs `validate_record` holds a document to (MISMATCHED PAIR)."""
    if tfmt.teaching_format_of(profile) is None:
        return print_check.CANONICAL_PROFILE
    if tfmt.wording_of(profile) is not None:
        return print_check.TEACHING_PRINT_PROFILE_V2
    return print_check.TEACHING_PRINT_PROFILE


def _read_yaml_file(path, what):
    """(record, None) or (None, the problem) — a file that is unreadable, not UTF-8, or not YAML is reported,
    never raised."""
    try:
        with open(path, encoding="utf-8") as fh:
            return yaml.safe_load(fh), None
    except UnicodeDecodeError as e:
        return None, ("%s is not UTF-8 text (byte 0x%02x at offset %d cannot be decoded); save it as UTF-8"
                      % (what, e.object[e.start] if e.object else 0, e.start))
    except yaml.YAMLError as e:
        return None, "%s is malformed YAML (%s)" % (what, str(e).splitlines()[0])
    except OSError as e:
        return None, "%s is unreadable: %s" % (what, e)


def validate_path(path, profile_path=None, markdown_path=None, print_profile_path=None):
    """The standalone check of one document. The print profile is `print_profile_path` when given, else the one
    that pairs with the content profile (`paired_print_profile_path`). It used to be the first format's print
    profile always, so every teaching-format document refused as a MISMATCHED PAIR here
    (CURR-HARNESS-V1-AUDIT-FIX-001). A file that is not UTF-8 is reported, not raised."""
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except UnicodeDecodeError as e:
        return ["the document is not UTF-8 text (byte 0x%02x at offset %d cannot be decoded); save it as "
                "UTF-8" % (e.object[e.start] if e.object else 0, e.start)]
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable document: %s" % e]
    if profile_path:
        profile, problem = _read_yaml_file(profile_path, "the content profile")
        if problem:
            return [problem]
    else:
        profile = profile_check.load_canonical()
    if not isinstance(profile, dict):
        return ["the content profile is not a mapping"]
    print_profile, problem = _read_yaml_file(print_profile_path or paired_print_profile_path(profile),
                                             "the print profile")
    if problem:
        return [problem]
    errs = validate_record(d, profile, print_profile=print_profile)
    if markdown_path:
        try:
            with open(markdown_path, encoding="utf-8") as fh:
                md = fh.read()
        except UnicodeDecodeError as e:
            return errs + ["the markdown is not UTF-8 text (offset %d cannot be decoded)" % e.start]
        except OSError as e:
            return errs + ["unreadable markdown: %s" % e]
        errs += validate_rendered(d if isinstance(d, dict) else {}, profile, md)
    return errs


def self_test():
    import copy
    errs = []
    try:
        import _weekly_instructor_guide as wig  # lazy: the kernel imports this checker
    except Exception as e:
        return ["self-test could not import the kernel module for composition: %s" % e]
    profile = profile_check.load_canonical()
    print_profile = print_check.load_canonical()
    doc = wig.synthetic_clean_document()
    plan = wig.synthetic_clean_plan_for_document()
    plan["_expected_digest"] = wig.plan_digest(plan)
    projection = wig.synthetic_clean_projection_for_document()
    found = validate_record(doc, profile, print_profile=print_profile, plan=plan,
                            projection=projection, person_tokens=("Casey", "Quill"))
    if found:
        errs.append("clean in-memory document rejected: %s" % found[:4])
    md = wig.compose_markdown(doc, profile, plan=plan)
    found = validate_rendered(doc, profile, md, plan=plan)
    if found:
        errs.append("clean composed markdown rejected: %s" % found[:4])

    # zero notes stays valid: dropping every advisory notes instance refuses nothing
    no_notes = copy.deepcopy(doc)
    no_notes["roles"] = [r for r in no_notes["roles"] if r.get("role_id") != "meeting_notes_space"]
    found = validate_record(no_notes, profile, print_profile=print_profile, plan=copy.deepcopy(plan),
                            projection=copy.deepcopy(projection), person_tokens=("Casey", "Quill"))
    if found:
        errs.append("a guide with zero notes areas was rejected (%s) — zero is valid" % found[:2])

    # the displayed pacing (CURR-ASSESSMENT-GUIDE-METADATA-V01-001): a record over a grammar 0.2.0
    # export carries the plan's derived time plans exactly, renders them exactly, and a differing
    # figure, a dropped block, or an asserted block each refuse
    with open(os.path.join(FIXTURES, "projections", "projection.week05.export.clean.yml"),
              encoding="utf-8") as fh:
        export = yaml.safe_load(fh)
    timed_plan = copy.deepcopy(plan)
    allocations = [{"assessment_ref": "exit-tickets-w05-mon", "meeting_scope": "monday",
                    "sitting_minutes": 10, "transition_minutes": 2},
                   {"assessment_ref": "weekly-quizzes-w05-fri", "meeting_scope": "friday",
                    "sitting_minutes": 15, "transition_minutes": 3}]
    timed_plan[plan_check.TIMING_REQUEST_KEY] = allocations
    timed_plan[plan_check.TIMING_DERIVED_KEY] = plan_check.derive_meeting_time_plans(
        allocations, export, timed_plan.get("meeting_instances"))
    timed_doc = copy.deepcopy(doc)
    retarget = {"wk05-exit-ticket-1": "exit-tickets-w05-mon", "wk05-quiz-1": "weekly-quizzes-w05-fri"}
    for role in timed_doc["roles"]:
        for claim in role.get("claims") or []:
            sref = str(claim.get("source_ref") or "")
            if sref.startswith("projection:"):
                claim["source_ref"] = "projection:%s" % retarget[sref.split(":", 1)[1]]
    timed_doc["assessment_refs"] = list(retarget.values())
    timed_doc[plan_check.TIMING_DERIVED_KEY] = copy.deepcopy(timed_plan[plan_check.TIMING_DERIVED_KEY])
    found = validate_record(timed_doc, profile, print_profile=print_profile, plan=timed_plan,
                            projection=export, person_tokens=("Casey", "Quill"))
    if found:
        errs.append("a record carrying the plan's derived time plans was rejected: %s" % found[:3])
    timed_md = wig.compose_markdown(timed_doc, profile, plan=timed_plan)
    found = validate_rendered(timed_doc, profile, timed_md, plan=timed_plan)
    if found:
        errs.append("the composed timed page was rejected: %s" % found[:3])
    if timed_md.count("## %s" % plan_check.TIME_PLAN_LABEL) != 2:
        errs.append("the timed page must carry the time-plan heading on exactly the two allocated "
                    "meeting pages")
    timed_mutations = {
        "displayed 12 for a derived 15": lambda d: d[plan_check.TIMING_DERIVED_KEY][1][
            "allocations"][0].update({"sitting_minutes": 12}),
        "remaining minutes edited": lambda d: d[plan_check.TIMING_DERIVED_KEY][1].update(
            {"remaining_minutes": 40}),
        "block dropped": lambda d: d.pop(plan_check.TIMING_DERIVED_KEY),
        "block for a meeting the record lacks": lambda d: d[plan_check.TIMING_DERIVED_KEY].append(
            dict(d[plan_check.TIMING_DERIVED_KEY][0], scope_id="thursday")),
    }
    for name, mutate in timed_mutations.items():
        m = copy.deepcopy(timed_doc)
        mutate(m)
        if not validate_record(m, profile, print_profile=print_profile, plan=timed_plan,
                               projection=export, person_tokens=("Casey", "Quill")):
            errs.append("timed-document mutation not caught: %s" % name)
    asserted = copy.deepcopy(timed_doc)
    if not validate_record(asserted, profile, print_profile=print_profile, plan=plan,
                           projection=export, person_tokens=("Casey", "Quill")):
        errs.append("a record asserting time plans the plan never derived was admitted")
    stale_md = timed_md.replace("15 minutes set aside", "12 minutes set aside")
    if not validate_rendered(timed_doc, profile, stale_md, plan=timed_plan):
        errs.append("a page whose displayed pacing differs from the record was admitted")

    # --- the DISPLAYED pacing in prose (V01-002): the structured block stays correct and ONLY the
    # existing flow prose changes
    def _flow_text(doc_, scope, text):
        for role in doc_["roles"]:
            if role.get("role_id") == "meeting_flow" and role.get("scope") == scope:
                role["claims"][0]["text"] = text

    def _check_prose(name, text, needle, scope="friday"):
        m = copy.deepcopy(timed_doc)
        _flow_text(m, scope, text)
        found = validate_record(m, profile, print_profile=print_profile, plan=timed_plan,
                                projection=export, person_tokens=("Casey", "Quill"))
        if needle is None:
            if found:
                errs.append("agreeing prose (%s) was refused: %s" % (name, found[:2]))
        elif not any(needle in e for e in found):
            errs.append("prose-only regression not caught (%s): expected %r, got %s"
                        % (name, needle, found[:2]))
    _check_prose("quiz first, about 12 minutes",
                 "Quiz first, about 12 minutes, then the ladder one rung at a time.",
                 "TIMING CONTRADICTION")
    _check_prose("quiz 20 minutes", "Give the quiz twenty minutes, then the rewrite.",
                 "TIMING CONTRADICTION")
    _check_prose("quiz agrees (15)", "Quiz first, 15 minutes, then the ladder.", None)
    _check_prose("quiz agrees (15 + 3)",
                 "Quiz first, 15 minutes, plus 3 minutes to hand out and collect; then the ladder.",
                 None)
    _check_prose("quiz agrees (18 total)", "The quiz and its handling take 18 minutes.", None)
    _check_prose("range is unverifiable", "Quiz first, 10 to 15 minutes, then the ladder.",
                 "UNVERIFIABLE TIMING")
    _check_prose("dash range is unverifiable", "Quiz first, 10-15 minutes.", "UNVERIFIABLE TIMING")
    _check_prose("vague quantity is unverifiable", "Spend a few minutes on the caption first.",
                 "UNVERIFIABLE TIMING")
    _check_prose("bare unit is unverifiable", "Save a minute for the closing check.",
                 "UNVERIFIABLE TIMING")
    _check_prose("last-minute is not a claim", "Expect a last-minute question about the caption.",
                 None)
    # 18 + 10 in the flow, plus the fixture's four quiet-room minutes, plus 18 set aside = 50
    _check_prose("teaching time fits exactly",
                 "Mini-lecture, 18 minutes. Then the rewrite, 10 minutes.", None)
    _check_prose("teaching plus graded work overfills",
                 "Mini-lecture, 20 minutes. Group work, 15 minutes. Then the rewrite.",
                 "OVERFILLED FLOW")
    _check_prose("an hour overfills", "Spend an hour on the ladder.", "OVERFILLED FLOW")
    _check_prose("minute-by-minute is not a claim",
                 "This is not a minute-by-minute script; take the ladder one rung at a time.", None)
    _check_prose("two assessments in one timed sentence",
                 "Quiz and exit ticket together take 15 minutes.", "UNVERIFIABLE TIMING")
    # an unallocated meeting is NOT checked: the same range on Wednesday passes, and the verdict
    # says so rather than claiming a check
    _check_prose("unallocated meeting not checked", "Spend 10 to 15 minutes on the summaries.",
                 None, scope="wednesday")
    verdicts = {v["scope_id"]: v["status"] for v in flow_timing_verdicts(timed_doc, profile)}
    if verdicts != {"monday": "checked", "wednesday": "not_checked", "friday": "checked",
                    None: "guide_level"}:
        errs.append("the flow timing verdicts are wrong: %s" % verdicts)
    if flow_timing_verdicts(doc, profile) or flow_timing_problems(doc, profile):
        errs.append("a record without timing blocks produced verdicts or problems")
    # THE VERDICT NAMES WHAT WAS READ (V01-003): the fixture's Friday page binds eleven body
    # claims, no cue, one rendered question, nineteen visual strings (the comparison plot's six
    # and the ladder's thirteen), and its label; one timed sentence (the quiet-room four minutes)
    fri = [v for v in flow_timing_verdicts(timed_doc, profile) if v["scope_id"] == "friday"][0]
    if fri != {"scope_id": "friday", "label": "Friday", "status": "checked",
               "allocated_minutes": 18, "prose_minutes": 4, "meeting_minutes": 50,
               "read": {"claims": 11, "cues": 0, "open_questions": 1, "visual_strings": 19,
                        "meeting_label": 1}, "timed_sentences": 1}:
        errs.append("the Friday verdict does not name what was read (or the fixture's four "
                    "quiet-room minutes): %s" % fri)
    guide_v = flow_timing_verdicts(timed_doc, profile)[-1]
    if guide_v != {"scope_id": None, "label": GUIDE_LEVEL_LABEL, "status": "guide_level",
                   "read": {"claims": 15, "cues": 0, "open_questions": 1, "visual_strings": 14,
                            "week_theme": 1, "provenance_footer": 1, "lead": 1},
                   "checked_sentences": 0, "unattributed": []}:
        errs.append("the guide-level verdict does not name what was read: %s" % guide_v)
    surface = _printed_surface(timed_doc, profile)
    if [(t, x) for t, x, _s, _k in surface] != _printed_texts(timed_doc, profile):
        errs.append("_printed_texts is not the projection of _printed_surface")
    if any(k not in SURFACE_KINDS for _t, _x, _s, k in surface):
        errs.append("_printed_surface yields a kind outside SURFACE_KINDS")

    def _claim(m, cid):
        for role in m["roles"]:
            for c in role.get("claims") or []:
                if c.get("claim_id") == cid:
                    return c
        raise AssertionError("no claim %s" % cid)

    def _role_at(m, rid, scope):
        return next(r for r in m["roles"] if r["role_id"] == rid and r["scope"] == scope)

    def _visual(m, vid):
        return next(v for v in m["visuals"] if v["visual_id"] == vid)

    # --- EVERY printed surface is read (V01-003): the same contradiction, the same agreement, on
    # each surface the composed page prints beyond the flow prose. `_mutate` applies one edit to
    # a copy of the timed record and checks it under the timed plan.
    def _mutate(name, edit, needle, base=None, plan_=None, proj=None):
        m = copy.deepcopy(base if base is not None else timed_doc)
        edit(m)
        found = validate_record(m, profile, print_profile=print_profile,
                                plan=plan_ if plan_ is not None else timed_plan,
                                projection=proj if proj is not None else export,
                                person_tokens=("Casey", "Quill"))
        if needle is None:
            if found:
                errs.append("agreeing surface text (%s) was refused: %s" % (name, found[:2]))
        elif not any(needle in e for e in found):
            errs.append("surface regression not caught (%s): expected %r, got %s"
                        % (name, needle, found[:2]))
        return m

    def _set_cue(cid, text):
        def edit(m):
            _claim(m, cid)["point_of_use_cue"] = text
        return edit

    def _set_claim(cid, text):
        def edit(m):
            _claim(m, cid)["text"] = text
        return edit

    def _set_question(qid, text):
        def edit(m):
            next(q for q in m["open_questions"] if q["question_id"] == qid)["question"] = text
        return edit

    def _set_visual_description(vid, text):
        def edit(m):
            _visual(m, vid)["description"] = text
        return edit

    def _set_track_note(vid, idx, text):
        def edit(m):
            _visual(m, vid)["payload"]["tracks"][idx]["note"] = text
        return edit

    # a point-of-use cue (printed under the drafted mathematical Friday anchor example)
    _mutate("contradictory cue", _set_cue("ma-fri", "Quiz first, about 12 minutes."),
            "TIMING CONTRADICTION")
    _mutate("agreeing cue", _set_cue("ma-fri", "Quiz first, 15 minutes; check the numbers."), None)
    # the guide-scoped role's claim (the overview page's Graded work this week)
    _mutate("contradictory guide-scoped claim",
            _set_claim("ao-quiz", "Friday's quiz takes 12 minutes."), "TIMING CONTRADICTION")
    _mutate("agreeing guide-scoped claim",
            _set_claim("ao-quiz", "Friday's quiz takes 15 minutes, plus 3 to hand out and collect."),
            None)
    _mutate("unreadable guide-scoped claim naming the quiz",
            _set_claim("ao-quiz", "Friday's quiz takes 10 to 15 minutes."), "UNVERIFIABLE TIMING")
    _mutate("guide-scoped claim naming two allocated assessments",
            _set_claim("ao-quiz", "The exit ticket and the quiz take 15 minutes together."),
            "UNVERIFIABLE TIMING")
    # a rendered open question (meeting-scoped, printed on the Friday page; guide-scoped, on the
    # overview page)
    _mutate("contradictory rendered question",
            _set_question("q-focus-friday", "Should the quiz take 12 minutes, or go last?"),
            "TIMING CONTRADICTION")
    _mutate("agreeing rendered question",
            _set_question("q-focus-friday", "Should the quiz's 15 minutes come first, or last?"), None)
    _mutate("contradictory guide-level rendered question",
            _set_question("q-class-time", "Should the quiz get 20 minutes this week?"),
            "TIMING CONTRADICTION")
    # a visual string (the caption of the Friday comparison plot; a track note)
    _mutate("contradictory visual caption",
            _set_visual_description("v-spread", "two tracks on one axis, drawn while the quiz's 12 "
                                                "minutes run"), "TIMING CONTRADICTION")
    _mutate("agreeing visual caption",
            _set_visual_description("v-spread", "two tracks on one axis, drawn while the quiz's 15 "
                                                "minutes run"), None)
    _mutate("visual note overfills", _set_track_note("v-spread", 0, "read it aloud for 30 minutes"),
            "OVERFILLED FLOW")  # 30 + 4 + 18 > 50
    _mutate("visual note fits", _set_track_note("v-spread", 0, "read it aloud for 20 minutes"), None)
    _mutate("unreadable visual note", _set_track_note("v-spread", 0, "a few minutes each"),
            "UNVERIFIABLE TIMING")
    # a guide-level time claim that names no allocated assessment is neither refused nor reported
    # as checked: the verdict carries it as NOT checked against any meeting, with its location
    m = _mutate("unattributed guide-level claim",
                _set_claim("tp-doing", "Spend twenty minutes of every meeting on doing."), None)
    guide_v = flow_timing_verdicts(m, profile)[-1]
    if guide_v["checked_sentences"] != 0 or guide_v["unattributed"] != [
            {"where": "the guide-level teaching_principles (claim tp-doing)",
             "sentence": "Spend twenty minutes of every meeting on doing."}]:
        errs.append("an unattributed guide-level time claim is not carried explicitly: %s" % guide_v)
    m = _mutate("agreeing guide-scoped claim counted",
                _set_claim("ao-quiz", "Friday's quiz takes 15 minutes."), None)
    if flow_timing_verdicts(m, profile)[-1]["checked_sentences"] != 1:
        errs.append("a guide-level sentence checked against its allocation is not counted")
    # the not-checked meeting stays NOT checked: a Wednesday cue with a range that names NO
    # allocated assessment passes and Wednesday reports not_checked. (V01-003 wrote "whatever its
    # cues say"; since CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 a cue that NAMES an allocated
    # assessment is held to that allocation — the named cases below — while this claim, about an
    # unnamed timed sentence and the meeting's own verdict, is unchanged; the cue is now also
    # carried in the verdict with its location.)
    m = _mutate("unallocated meeting cue not checked",
                _set_cue("ma-wed", "Give this 10 to 15 minutes."), None)
    if [v["status"] for v in flow_timing_verdicts(m, profile) if v["scope_id"] == "wednesday"] \
            != ["not_checked"]:
        errs.append("a Wednesday cue changed the not-checked verdict")
    if [v["unattributed"] for v in flow_timing_verdicts(m, profile)
            if v["scope_id"] == "wednesday"] != [[
                {"where": "the Wednesday page's meeting_anchor_example (claim ma-wed cue)",
                 "sentence": "Give this 10 to 15 minutes."}]]:
        errs.append("an unnamed timed sentence on an unallocated meeting is not carried as NOT "
                    "checked with its location")

    # --- CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001: THE NAMED RULE ON A MEETING WITHOUT A TIME
    # PLAN. Before: a Wednesday cue timing the quiz was read for SETTING UNDECLARED only and passed
    # beside Friday's correct 15-minute allocation (the V01-003 review's reserved observation).
    # After: it is held to the quiz's own allocation exactly as a guide-level sentence is, and
    # Wednesday's own time is still NOT checked.
    _mutate("named contradiction on an unallocated meeting",
            _set_cue("ma-wed", "Quiz first, about 12 minutes."), "TIMING CONTRADICTION")
    m = _mutate("named agreement on an unallocated meeting",
                _set_cue("ma-wed", "Friday's quiz runs 15 minutes, plus 3 to hand out and collect."),
                None)
    wed = [v for v in flow_timing_verdicts(m, profile) if v["scope_id"] == "wednesday"][0]
    if wed != {"scope_id": "wednesday", "label": "Wednesday", "status": "not_checked",
               "read": {"claims": 11, "cues": 1, "open_questions": 2, "visual_strings": 17,
                        "meeting_label": 1},
               "timed_sentences": 1, "checked_sentences": 1, "unattributed": []}:
        errs.append("the Wednesday verdict does not count the named claim it checked while "
                    "keeping the meeting NOT checked: %s" % wed)
    _mutate("named range on an unallocated meeting",
            _set_cue("ma-wed", "Quiz first, 10 to 15 minutes."), "UNVERIFIABLE TIMING")
    _mutate("two named assessments on an unallocated meeting",
            _set_cue("ma-wed", "The exit ticket and the quiz take 15 minutes together."),
            "UNVERIFIABLE TIMING")
    _mutate("named quiz handling alone on an unallocated meeting",
            _set_cue("ma-wed", "Friday's quiz needs 3 minutes to hand out and collect."), None)

    def _named_and_unrelated(m):
        _set_cue("ma-wed", "Friday's quiz runs 15 minutes.")(m)
        _flow_text(m, "wednesday", "Spend 10 minutes on the summaries, then the pricing.")
    m = _mutate("unrelated timing beside a named claim on an unallocated meeting",
                _named_and_unrelated, None)
    wed = [v for v in flow_timing_verdicts(m, profile) if v["scope_id"] == "wednesday"][0]
    if wed["status"] != "not_checked" or wed["checked_sentences"] != 1 or \
            wed["unattributed"] != [{"where": "the Wednesday page's meeting_flow (claim fl-wed)",
                                     "sentence": "Spend 10 minutes on the summaries, then the "
                                                 "pricing."}]:
        errs.append("a named and an unrelated timed sentence on an unallocated meeting are not "
                    "told apart: %s" % wed)
    # a DURATION rule, never a budget: a page without a time plan gains no OVERFILLED FLOW check
    _mutate("no budget invented for an unallocated meeting",
            lambda m: _flow_text(m, "wednesday", "Mini-lecture, 45 minutes. Group work, 40 minutes."),
            None)
    # the verdict shape on the clean timed record: nothing timed on Wednesday, nothing carried
    wed = [v for v in flow_timing_verdicts(timed_doc, profile) if v["scope_id"] == "wednesday"][0]
    if wed != {"scope_id": "wednesday", "label": "Wednesday", "status": "not_checked",
               "read": {"claims": 11, "cues": 0, "open_questions": 2, "visual_strings": 17,
                        "meeting_label": 1},
               "timed_sentences": 0, "checked_sentences": 0, "unattributed": []}:
        errs.append("the clean timed record's Wednesday verdict is wrong: %s" % wed)
    m = _mutate("agreeing cue counted as read", _set_cue("ma-fri", "Quiz first, 15 minutes."), None)
    fri = [v for v in flow_timing_verdicts(m, profile) if v["scope_id"] == "friday"][0]
    if fri["read"]["cues"] != 1 or fri["timed_sentences"] != 2:
        errs.append("the Friday verdict does not count the cue it read: %s" % fri)

    # --- the workload block (V01-002): out-of-class and undeclared graded work reach the page ---
    work_export = copy.deepcopy(export)
    work_export["entries"].append({"assessment_ref": "homework-w05-fri", "public_label": "Homework set 5",
                                   "family": "homework", "week": 5, "meeting_hint": "friday",
                                   "sequence": 3, "planned_duration_minutes": 80,
                                   "setting": "out_of_class"})
    work_plan = copy.deepcopy(timed_plan)
    work_plan[plan_check.WORKLOAD_DERIVED_KEY] = plan_check.derive_assessment_workload(work_export)
    work_doc = copy.deepcopy(timed_doc)
    work_doc[plan_check.WORKLOAD_DERIVED_KEY] = copy.deepcopy(work_plan[plan_check.WORKLOAD_DERIVED_KEY])
    found = validate_record(work_doc, profile, print_profile=print_profile, plan=work_plan,
                            projection=work_export, person_tokens=("Casey", "Quill"))
    if found:
        errs.append("a record carrying the plan's derived workload block was rejected: %s" % found[:3])
    work_md = wig.compose_markdown(work_doc, profile, plan=work_plan)
    found = validate_rendered(work_doc, profile, work_md, plan=work_plan)
    if found:
        errs.append("the composed workload page was rejected: %s" % found[:3])
    if "## %s" % plan_check.WORKLOAD_LABEL not in work_md or \
            "planned for 80 minutes of work outside class, associated with Friday; it takes no " \
            "class time." not in work_md:
        errs.append("the composed page does not print the graded-workload block")
    dropped = copy.deepcopy(work_doc)
    dropped.pop(plan_check.WORKLOAD_DERIVED_KEY)
    if not validate_record(dropped, profile, print_profile=print_profile, plan=work_plan,
                           projection=work_export, person_tokens=("Casey", "Quill")):
        errs.append("a record that drops the derived workload block was admitted")
    if not validate_record(work_doc, profile, print_profile=print_profile, plan=timed_plan,
                           projection=export, person_tokens=("Casey", "Quill")):
        errs.append("a record asserting a workload block the plan never derived was admitted")
    # homework handed back for 5 minutes is class activity, not a workload contradiction
    m = copy.deepcopy(work_doc)
    _flow_text(m, "friday", "Hand the homework back, 5 minutes, then the ladder.")
    if validate_record(m, profile, print_profile=print_profile, plan=work_plan,
                       projection=work_export, person_tokens=("Casey", "Quill")):
        errs.append("handing homework back for 5 minutes was refused as a workload contradiction")
    # an undeclared entry timed by the prose refuses, even on an unallocated meeting
    und_export = copy.deepcopy(work_export)
    und_export["entries"][2].update({"setting": "undeclared"})
    und_plan = copy.deepcopy(work_plan)
    und_plan[plan_check.WORKLOAD_DERIVED_KEY] = plan_check.derive_assessment_workload(und_export)
    und_doc = copy.deepcopy(work_doc)
    und_doc[plan_check.WORKLOAD_DERIVED_KEY] = copy.deepcopy(und_plan[plan_check.WORKLOAD_DERIVED_KEY])
    if validate_record(und_doc, profile, print_profile=print_profile, plan=und_plan,
                       projection=und_export, person_tokens=("Casey", "Quill")):
        errs.append("an undeclared entry carried explicitly in the workload block was refused")
    _flow_text(und_doc, "wednesday", "Homework check first, 10 minutes.")
    if not any("SETTING UNDECLARED" in e for e in validate_record(
            und_doc, profile, print_profile=print_profile, plan=und_plan,
            projection=und_export, person_tokens=("Casey", "Quill"))):
        errs.append("timing an undeclared-setting assessment in the prose was admitted")
    # V01-003: the same undeclared entry timed on the OVERVIEW page (a guide-scoped claim) refuses
    # too — no printed text anywhere may assume class time the plan never established
    m = copy.deepcopy(und_doc)
    _flow_text(m, "wednesday", "Homework check first, then the summaries.")
    _claim(m, "ao-ticket")["text"] = "The homework check takes 10 minutes this week."
    found = validate_record(m, profile, print_profile=print_profile, plan=und_plan,
                            projection=und_export, person_tokens=("Casey", "Quill"))
    if not any("SETTING UNDECLARED" in e and "guide-level" in e for e in found):
        errs.append("timing an undeclared-setting assessment on the overview page was admitted: %s"
                    % found[:2])

    bad = sorted(glob.glob(os.path.join(FIXTURES, "guide_document.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad document fixtures under %s" % FIXTURES)
    for p in bad:
        b = os.path.basename(p)
        found = validate_path(p)
        if not found:
            errs.append("bad document fixture %s was NOT rejected" % b)
            continue
        with open(p, encoding="utf-8") as fh:
            dd = yaml.safe_load(fh) or {}
        want = str((dd or {}).get("expect_error_contains") or "").strip() if isinstance(dd, dict) else ""
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s was rejected for the wrong reason: wanted %r; got %r"
                        % (b, want, found[:3]))

    mutations = {
        "invented role": lambda m: m["roles"].append(
            {"role_id": "grading_summary", "scope": "guide", "status": "satisfied", "claims": []}),
        "missing required role": lambda m: m["roles"].remove(
            _role_at(m, "meeting_flow", "wednesday")),
        "misordered roles": lambda m: m["roles"].reverse(),
        "wrong multiplicity": lambda m: m["roles"].append(
            dict(_role_at(m, "meeting_focus", "monday"))),
        "document label field": lambda m: _role_at(m, "week_identity", "guide").update(
            {"label": "My own heading"}),
        "conditional role absent though condition holds": lambda m: m["roles"].remove(
            _role_at(m, "assessment_overview", "guide")),
        "status with claims": lambda m: _role_at(m, "meeting_opening", "monday").update(
            {"status": "unsatisfied_unselected", "reason": "left open"}),
        "register outside role": lambda m: _claim(m, "lg-display").update(
            {"register": "guide_suggestion", "drafted": True}),
        "source authority outside role": lambda m: _claim(m, "lg-display").update(
            {"source_ref": "schedule"}),
        "selected paraphrased": lambda m: _claim(m, "arc-open").update(
            {"text": "Plan around a quiet room and individual work."}),
        "selected wrong control role": lambda m: _claim(m, "qr-mon-sel").update(
            {"decision_ref": "term-access-prep",
             "text": "Bring large-print copies of any handout and read every display aloud when "
                     "it first appears."}),
        "selected invented decision": lambda m: _claim(m, "arc-open").update(
            {"decision_ref": "term-imaginary"}),
        "suggestion citing decision": lambda m: _claim(m, "arc-shape").update(
            {"decision_ref": "term-interaction"}),
        "question falsely closed": lambda m: m["open_questions"][0].update({"status": "answered"}),
        "question hidden": lambda m: m["open_questions"].remove(next(
            q for q in m["open_questions"] if q["question_id"] == "q-focus-wednesday")),
        # THE MEETING-SCOPE CHAIN, at the point of use
        "meeting decision reused on another meeting": lambda m: _claim(m, "mf-mon").update(
            {"decision_ref": "wk05-wed-confusion",
             "text": "Expect the middles-versus-individuals confusion; fix it by re-reading one "
                     "dot before any comparison."}),
        "guide role citing a meeting decision": lambda m: _claim(m, "arc-open").update(
            {"decision_ref": "wk05-mon-emphasis",
             "text": "A comparison starts with both groups on the same scale, or it is not yet a "
                     "comparison."}),
        "theme drift": lambda m: m["week"].update({"theme": "A different theme"}),
        "offering drift": lambda m: m["course"].update({"offering": "07"}),
        "instructor invented": lambda m: m["course"].update({"instructor": "Robin Vale"}),
        "meeting drift": lambda m: m["meeting_scopes"][1].update({"label": "Workshop C"}),
        "assessment refs drift": lambda m: m.update({"assessment_refs": ["wk05-quiz-1"]}),
        "projection ref unmatched meeting": lambda m: _claim(m, "mar-mon").update(
            {"source_ref": "projection:wk05-quiz-1"}),
        "footer improvised": lambda m: m.update(
            {"provenance_and_limits": "A draft; unreviewed; no review event happens here."}),
        "record_only where body_only": lambda m: _claim(m, "wk-meetings").update(
            {"presentation": "record_only"}),
        "body where record_only": lambda m: _claim(m, "nt-mon").update(
            {"presentation": "body"}),
        "prompt set over the profile bound": lambda m: _role_at(m, "meeting_prompts", "monday")
        ["claims"].extend([
            {"claim_id": "mp-x%d" % i, "register": "guide_suggestion", "drafted": True,
             "presentation": "body", "text": "One more prompt about the gardens."}
            for i in range(3)]),
        "raw date in claim": lambda m: _claim(m, "wk-meetings").update(
            {"text": "The quiz lands on 2099-09-25."}),
        "clock time in claim": lambda m: _claim(m, "wk-meetings").update(
            {"text": "Start promptly at 9:05 and hold the room."}),
        "lms shell printed": lambda m: _claim(m, "wk-meetings").update(
            {"text": "Post the table to Canvas before class."}),
        "person printed": lambda m: _claim(m, "wk-meetings").update(
            {"text": "Casey prefers to open with the table."}),
        "governance narration printed": lambda m: _claim(m, "wk-meetings").update(
            {"text": "This claim comes from the resolver."}),
        "internal language printed": lambda m: _claim(m, "wk-meetings").update(
            {"text": "The validator accepted this page."}),
        "internal agent phrase printed": lambda m: _claim(m, "wk-meetings").update(
            {"text": "The curriculum agent drafted this page."}),
        "internal digest phrase printed": lambda m: _claim(m, "wk-meetings").update(
            {"text": "The plan digest is printed below."}),
        "answer leak": lambda m: _claim(m, "wk-meetings").update(
            {"text": "The correct answer is stored beside the quiz."}),
        "student data printed": lambda m: _claim(m, "wk-meetings").update(
            {"text": "One roster note rides along this week."}),
        "date field on meeting scope": lambda m: m["meeting_scopes"][0].update(
            {"date": "2099-09-21"}),
        "visual primitive outside vocabulary": lambda m: _visual(m, "v-arc").update(
            {"primitive": "raw_svg_embed"}),
        "visual at a non-visual role": lambda m: _visual(m, "v-arc").update(
            {"placement": {"scope": "guide", "role_id": "learning_goals"}}),
        "visual at an undeclared meeting": lambda m: _visual(m, "v-gardens").update(
            {"placement": {"scope": "saturday", "role_id": "meeting_visual"}}),
        "adaptation without preserved information": lambda m: _visual(m, "v-displays")
        ["adaptation"].pop("preserved_information"),
        "plot value off the axis": lambda m: _visual(m, "v-spread")["payload"]["tracks"][0]
        ["values"].append(99),
        "marker without a word label": lambda m: _visual(m, "v-spread")["payload"].update(
            {"marker": {"label": "", "value": 12}}),
        "duplicate problem identity": lambda m: m["extra_problems"][1].update(
            {"problem_id": "m1"}),
        "problem coverage broken": lambda m: m["extra_problems"].remove(next(
            p for p in m["extra_problems"] if p["problem_id"] == "m2")),
        "assessment-derived problem": lambda m: m["extra_problems"][0].update(
            {"prompt": "Rework the second item from the quiz bank."}),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(doc)
        p2 = copy.deepcopy(plan)
        try:
            mutate(m)
        except Exception as e:
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m, profile, print_profile=print_profile, plan=p2,
                               projection=copy.deepcopy(projection),
                               person_tokens=("Casey", "Quill")):
            errs.append("mutation not caught: %s" % name)

    # words a course also teaches with refuse only in their internal phrases: the claim the two phrase
    # mutations rewrite is admitted when it uses the same words in their ordinary sense
    m = copy.deepcopy(doc)
    _claim(m, "wk-meetings").update(
        {"text": "Name the agent of each force, the heat generated by friction, and the starch digest."})
    found = validate_record(m, profile, print_profile=print_profile, plan=copy.deepcopy(plan),
                            projection=copy.deepcopy(projection), person_tokens=("Casey", "Quill"))
    if found:
        errs.append("subject-matter wording was refused: %s" % found[:3])

    # plan-side mutation: condition goes false while the conditional roles stand
    m = copy.deepcopy(doc)
    p2 = copy.deepcopy(plan)
    p2["sources"] = dict(p2["sources"])
    p2["sources"]["assessment_projection"] = {"status": "not_applicable",
                                              "reason": "no graded work this week"}
    p2["_expected_digest"] = wig.plan_digest({k: v for k, v in p2.items()
                                              if not str(k).startswith("_")})
    m["plan_digest"] = p2["_expected_digest"]
    if not validate_record(m, profile, print_profile=print_profile, plan=p2, projection=None,
                           person_tokens=("Casey", "Quill")):
        errs.append("mutation not caught: conditional roles present though condition fails")

    # rendered-half mutations
    md_lines = md.split("\n")
    if not validate_rendered(doc, profile,
                             "\n".join(md_lines + ["a recorded instructor choice"]), plan=plan):
        errs.append("rendered mutation not caught: register label printed")
    if not validate_rendered(doc, profile,
                             "\n".join(md_lines + ["## After the week - instructor feedback"]),
                             plan=plan):
        errs.append("rendered mutation not caught: dedicated feedback page appended")
    ro_text = None
    for role in doc["roles"]:
        for c in role.get("claims") or []:
            if c.get("presentation") == "record_only":
                ro_text = c["text"]
                break
        if ro_text:
            break
    if ro_text and not validate_rendered(doc, profile, md + "\n" + ro_text + "\n", plan=plan):
        errs.append("rendered mutation not caught: record_only printed")
    first_body = next(c for r in doc["roles"] for c in (r.get("claims") or [])
                      if c.get("presentation") == "body")
    dropped = "\n".join(ln for ln in md_lines
                        if first_body["text"][:24] not in " ".join(ln.split()))
    if not validate_rendered(doc, profile, dropped, plan=plan):
        errs.append("rendered mutation not caught: body claim dropped")
    q = doc["open_questions"][0]["question"]
    hidden = "\n".join(ln for ln in md_lines if q[:24] not in " ".join(ln.split()))
    if not validate_rendered(doc, profile, hidden, plan=plan):
        errs.append("rendered mutation not caught: point-of-use question suppressed")
    chooser_dropped = "\n".join(ln for ln in md_lines if not ln.startswith("| M1 |"))
    if not validate_rendered(doc, profile, chooser_dropped, plan=plan):
        errs.append("rendered mutation not caught: chooser row removed (chooser/card drift)")
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a weekly_instructor_guide_document YAML to validate")
    parser.add_argument("--profile", help="the pinned content profile record (defaults to the canonical)")
    parser.add_argument("--print-profile",
                        help="the pinned print profile record (defaults to the one that pairs with the "
                             "content profile)")
    parser.add_argument("--markdown", help="the composed markdown to validate beside the record")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_document self-test: %s" % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path, profile_path=args.profile, markdown_path=args.markdown,
                             print_profile_path=args.print_profile)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
