#!/usr/bin/env python3
"""curriculum-agent-v3 — Instructor Guide PREPARE: assemble ONE compact PRIVATE instructor meeting guide.

The adapter for entry_type `instructor_guide_prepare_operation`
(contract:polish_instructor_guide_operation, runbook:polish:polish_instructor_guide). Proof-neutral: it
carries no proof_id and adds NO operational proof — the ceiling stays frozen at three.

WHAT MAKES THIS PREPARE-ONLY, MECHANICALLY. Not a promise; four independent structural facts:
  1. it never calls the workbench's change-batch application or rollback, so the only byte-mutating primitives
     in the harness are never reached (and wb.driver_bypass_problems asserts that from the source text);
  2. it builds NO change batch, so there is nothing an apply could apply and no preview digest over a course
     path to match;
  3. its spec type carries no writable_scope / write_authorization_ref / private_content_grants FIELD AT ALL,
     and this module REFUSES a spec that names one rather than ignoring it;
  4. `approve` / `apply` / `rollback` are REFUSING STUBS, not missing methods, so the operator surface fails
     closed with a governed message instead of an AttributeError.
Its entire write set is its own run directory under _state/.

TWO ROOTS, AND THEY ARE NOT EQUALLY FORGIVING. The public course repository is version-controlled; the private
course workspace is NOT. There is no `git restore` there, so hashing every declared root BEFORE the first read
and re-verifying after inspection AND after render is the only safety net that tree has. "We intended not to
write" and "we did not write" are separate claims, and only the second is evidence.
"""
import argparse
import datetime
import fnmatch
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402
import polish_page_anatomy as pa  # noqa: E402
import polish_profile_eval as pev  # noqa: E402
import _ap_projection as apx  # noqa: E402
import _ig_render as igr  # noqa: E402
import _ig_week as igw  # noqa: E402
import check_instructor_guide_profile as igprof  # noqa: E402
import check_instructor_guide_control_selection as igsel  # noqa: E402

ENTRY_TYPE = "instructor_guide_prepare_operation"
TOOL_FAMILY = "instructor_guide"
SCHEMA_TYPE = "polish_instructor_guide_operation"
TEMPLATE_KIND = "instructor_guide_profile"

PROFILE_CHECK_ID = "check:instructor_guide_profile"
SELECTION_CHECK_ID = "check:instructor_guide_control_selection"
PROJECTION_CHECK_ID = "check:instructor_guide_projection"
OUTPUT_CHECK_ID = "check:instructor_guide_output"
PROFILE_APPLICATION_CHECK_ID = "check:template_profile_application"

GUIDE_RECORD = "instructor_meeting_guide.yml"
PROJECTION_RECORD = "assessment_projection.yml"
GUIDE_MARKDOWN = "instructor_meeting_guide.md"
RENDER_EVIDENCE = "render_evidence.yml"
PROFILE_APPLICATION_RECORD = "template_profile_application.yml"
PROFILE_APPLICATION_SCHEMA = "template_profile_application"

# A spec field that would hand this operation a course-write path, private-content access, or a proof identity.
# REFUSED, never ignored: a field silently dropped is a field a later reader believes was honoured.
FORBIDDEN_SPEC_FIELDS = ("writable_scope", "write_authorization_ref", "write_authorized", "repair_record",
                         "private_content_grants", "proof_id", "change_batch", "findings_seed", "adapter")

REQUIRED_EXCLUSION_PROBES = ("bank/items", "bank/scenarios", "bank/output", "keys", "answer_key", "secure",
                             "rubric", "roster", "gradebook", "lms")


class InstructorGuideError(Exception):
    """Any fail-closed Instructor Guide Prepare violation (spec, activation, scope, leak, zero-write)."""


# ============================ section neutrality, as a MECHANISM =================================
# A SECTION-NEUTRAL packet is written for whoever teaches a course version and must name no section's
# operational facts. "We wrote it carefully" is a DISCIPLINE; this is the boundary. Every claim the guide
# will PRINT is scanned before anything is rendered, and a hit FAILS THE RUN CLOSED rather than becoming an
# advisory finding — the failure this prevents is a plausible, specific, wrong logistic reaching an
# instructor it does not belong to, which is precisely the section-variable rule's own failure mode arriving
# from the opposite direction.
#
# The lexicon is deliberately about OPERATIONAL SECTION FACTS — the things that differ between two sections
# taught from the same material — and not about words that merely look administrative.
#
# A CALENDAR DATE IS NOT A SECTION FACT, and an earlier draft of this guard got that wrong. The term
# calendar's own "Mon Sep 7 holiday — no class" is a COURSE-VERSION fact every section shares, and refusing to
# print it would have suppressed the single most useful line on a compressed week's page in the name of
# neutrality it does not threaten. What the product correction actually removed is DERIVED dates — the
# arithmetic that turned a term-start anchor into "the meeting falls on 2026-09-16" — and that is enforced
# structurally below (`_assert_no_derived_date`) rather than by pattern-matching prose, because the weekly
# path never calls the derivation at all and a structural absence is a stronger claim than a scan.
# The lexicon and scanner were EXTRACTED VERBATIM to the pure module _ig_week.py (2026-08-21, mission
# CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001) so the additive Weekly Instructor Guide kernel scans the
# SAME lexicon without importing this module's Polish machinery. These aliases keep this module's public
# surface and behavior byte-for-byte identical: same probes, same messages, same function object.
SECTION_NEUTRAL_AUDIENCE = igw.SECTION_NEUTRAL_AUDIENCE
_NEUTRALITY_PROBES = igw.NEUTRALITY_PROBES
section_neutrality_problems = igw.section_neutrality_problems


# ============================ bounded derivation probes =========================================
# DECLARATIVE, WHITELISTED, AND SMALL ON PURPOSE. A sealed syllabus is prose, and "read the syllabus" would be
# absorption. Each probe names ONE fact, the section it must be found in (the LOCATOR a colleague can check),
# and a template that composes a short restatement from a CAPTURED value. A probe that does not match reports
# the fact ABSENT — it never guesses, and it never carries a sentence the syllabus did not license.
_SYLLABUS_SECTION_RE = re.compile(r"\\section\*\{([^}]*)\}")
_TEX_CLEAN = ((r"\\emph\{", ""), (r"\\textbf\{", ""), (r"\\%", "%"), (r"\\&", "&"), (r"\}", ""), (r"\\", ""))

_COMMON_PROBES = (
    {"id": "exit_ticket_weight", "section": "Grading Structure",
     "pattern": r"Exit tickets\s*&\s*(\d+)\\?%",
     "template": "Exit tickets are %s%% of the course grade."},
    {"id": "exit_ticket_drop", "section": "Assignments and Assessments",
     "pattern": r"Exit tickets\.\].*?Lowest\s+(\w+)\s+scores?\s+dropped",
     "template": "Exit tickets are lightly graded, and the lowest %s scores are dropped."},
    {"id": "missed_work", "section": "Late Work and Make-Ups",
     "pattern": r"missed exit tickets and quizzes\s+(ordinarily)\s+go into the drop pool",
     "template": "Missed exit tickets and quizzes %s go into the drop pool, with no separate make-up. "
                 "\u201cOrdinarily\u201d is the syllabus's own word, so this is not an absolute rule."},
    {"id": "lms_authoritative", "section": "Where Things Live",
     "pattern": r"(Blackboard) is the authoritative source for due dates",
     "template": "%s is authoritative for due dates, grades, submissions, and anything section-specific."},
    {"id": "calculator_phone", "section": "Calculator and Technology Policy",
     "pattern": r"(Phones may not be used as calculators) on quizzes or exams",
     "template": "%s on quizzes or exams; a non-graphing scientific calculator is the expectation."},
    {"id": "ai_use", "section": "AI Usage Policy",
     "pattern": r"may \\textbf\{(not)\} produce work you submit as your own",
     "template": "AI assistants may be used as study tools but may %s produce submitted work, and a graded "
                 "written assignment carries a three-line AI Use Note."},
)

# The site-role conflict is CONFIRMED here, never re-derived: the governed selection record already quotes the
# sealed syllabus's position, and this probe only asserts the source still carries a matching marker. If it
# does not, the recorded conflict may be stale and that is a FINDING — not a licence to resolve anything.
# The marker may sit inside a multi-line LaTeX comment, so a continuation `%` is allowed between words. A
# probe written with literal single spaces reports the marker ABSENT on a syllabus that plainly carries it,
# and an absent marker is a FINDING here — a false negative would wrongly suggest the recorded conflict had
# gone stale.
_SITE_ROLE_MARKER = re.compile(r"not\s+(?:%\s*)?promoted\s+(?:%\s*)?as\s+(?:%\s*)?a\s+(?:%\s*)?"
                               r"student-facing\s+(?:%\s*)?surface", re.IGNORECASE)

_CALENDAR_ROW_RE = re.compile(r"^\|\s*(\d+)\s*\|(.*)$")
_IRREGULARITY_MARKERS = ("no class", "labor day", "holiday", "compressed", "midterm", "final exam",
                         "no wed", "no fri", "no mon", "break", "one-meeting", "last class meeting")

# --- the harness's OWN drafting stock (the `guide_suggestion` register) --------------------------------
# THIS IS NOT COURSE MATERIAL AND IT IS NOT ANYBODY'S TEACHING DECISION. It is the stock the harness drafts
# FROM, kept as data so a reader can see exactly what the machine is capable of writing. Each template
# declares a `shape_signal`: substrings that must appear in the OBSERVED headings of the course's own public
# page before the template applies, so a draft is shaped by what the meeting actually contains rather than
# emitted blind. Every instantiated claim is marked `guide_suggestion`, marked `unverified` where it asserts
# anything mathematical, and bound to the open question it stands beside. A draft may only ever sketch an
# example THE GUIDE ITSELF WROTE — never a private assessment item, and never anything recognisably from one.
_DRAFT_STOCK = (
    {"id": "two_group_proportions",
     "shape_signal": ("two-way table", "conditional proportion", "comparing a categorical outcome"),
     "kind": "alternate_example",
     "mathematical": True,
     "text": "Alternate example the harness wrote, for a room that stalls: of 120 people in Group A, 30 had "
             "the outcome; of 80 in Group B, 12 did. Conditional proportions are 30/120 = 0.25 and "
             "12/80 = 0.15, a difference of 10 percentage points. Ask which denominator each figure used "
             "before anyone divides.",
     "sketch": "Sketch for the example above only: row totals 120 and 80 are the denominators, so the two "
               "rates are 0.25 and 0.15; the comparison is 0.25 - 0.15 = 0.10, stated as a difference in "
               "proportions rather than as a ratio."},
    {"id": "conditioning_direction",
     "shape_signal": ("conditional proportion", "two-way table"),
     "kind": "likely_misconception",
     "mathematical": False,
     "text": "Misconception the harness expects, offered for you to accept or discard: students invert the "
             "conditioning and report the fraction of those WITH the outcome who were in the group, when "
             "they meant the fraction OF THE GROUP that had the outcome."},
    {"id": "display_choice",
     "shape_signal": ("bar chart", "display", "box plot"),
     "kind": "alternate_explanation",
     "mathematical": False,
     "text": "Alternate explanation the harness wrote: counts answer \u201chow many\u201d and proportions "
             "answer \u201chow often\u201d, so a display that compares rates across groups of different "
             "sizes has to standardise before the comparison means anything."},
    {"id": "closing_allocation",
     "shape_signal": (),
     "kind": "suggested_allocation",
     "mathematical": False,
     "text": "Suggested allocation the harness drafted: leave roughly the last ten minutes for the graded "
             "artifact. This is a SUGGESTION and not a declared length \u2014 the recipe declares no "
             "structured timing, and nothing here measures a room."},
    # Added for the WEEK packet, which needs one fallback per meeting rather than one per guide. Same rules:
    # shape-signalled against the meeting's OWN observed headings, marked drafted, marked unverified where it
    # asserts anything mathematical, and never a sketch of anything but an example this stock itself wrote.
    {"id": "two_group_medians",
     "shape_signal": ("numerical outcome", "box plot", "side-by-side"),
     "kind": "alternate_example",
     "mathematical": True,
     "text": "Spare example, if the room stalls or finishes early: two groups' waiting times, in minutes. "
             "Group A has median 24 with an IQR of about 9; Group B has median 31 with an IQR of about 10. "
             "Ask what the headline difference is, and whether the groups are equally spread.",
     "sketch": "The headline is the difference in medians: 31 - 24 = 7 minutes longer, typically, in Group B. "
               "The IQRs are close (9 against 10), so the groups are about equally variable and the shift is "
               "in the centre rather than in the spread."},
    {"id": "difference_in_context",
     "shape_signal": ("worked example", "difference real", "boundary"),
     "kind": "alternate_example",
     "mathematical": True,
     "text": "Spare example, if the room stalls or finishes early: a screening programme reports 18 events per "
             "1000 people in one group and 12 per 1000 in the other. Ask for the difference, and then ask "
             "whether it is large in practice.",
     "sketch": "The difference is 6 events per 1000, which is 0.6 percentage points. It is a real gap in the "
               "numbers; whether it matters depends on what the event costs, which is the practical-importance "
               "half of the comparison rather than the arithmetic half."},
)

# --- ORDINARY-LANGUAGE RENDERINGS OF A RECORDED SELECTION -----------------------------------------------
# A `selected` claim is still a recorded human choice; what changes at body_marks `none` is that it is printed
# as a sentence rather than as a control id. Every governed option has a rendering, so a selection can never
# fall through to printing its own identifier at a colleague \u2014 and the mapping is DATA, so widening an option
# set without adding a rendering is visible rather than silent.
_STANCE_PROSE = {
    "do_not_re_narrate_the_page": "Class time is for doing, not for re-narrating the page: the written "
                                  "explanation is the reading, and the meeting works past it.",
    "narrate_the_page": "Class time walks through the page's own explanation with the class.",
    "mixed_by_section": "Class time mixes walking through the page with working past it.",
}
_INTERACTION_PROSE = {
    "quiet_class_fallback": "Assume the room may not talk. Every prompt is written to work as silent "
                            "individual work first: pose it, take 60-90 seconds of silent writing, optionally "
                            "compare with a neighbour, and if nobody answers, work it at the board and give a "
                            "parallel problem for another silent round.",
    "discussion_led": "The meeting is run as a led discussion.",
    "paired_work": "The meeting is run as paired work.",
    "instructor_worked": "The meeting is run as instructor-worked examples.",
}
_FALLBACK_PROSE = {
    "none": "No spare work is held for this meeting.",
    "parallel_problem": "Hold a parallel problem in reserve for a room that finishes early or stalls.",
    "extra_practice_by_reference": "Fuller practice lives in the course's instructor-use practice material "
                                   "and is reached by reference rather than carried here.",
    "embedded_example_plus_reference": "There is a spare example below for a room that stalls or finishes "
                                       "early. Fuller practice lives in the course's instructor-use practice "
                                       "material and is reached by reference rather than carried here.",
}

# --- the harness's own per-meeting drafting stock -------------------------------------------------------
# Keyed on the meeting scope so a concept day, an application day, and a quiz day do not receive the same
# three sentences. Every claim built from these is marked `guide_suggestion`. `default` exists so a course
# whose week has a scope this stock has never seen still gets support rather than a blank.
_WARMUP_STOCK = {
    "monday": "Warm-up, about five minutes: put one sentence from last week on the board and ask what changes "
              "when there are two groups instead of one. Purpose \u2014 surface the vocabulary the meeting reuses "
              "before any new word arrives.",
    "wednesday": "Warm-up, about five minutes: show this week's display or table with the numbers covered and "
                 "ask what question it answers. Purpose \u2014 get the class reading the structure before they "
                 "start computing.",
    "friday": "Warm-up, about five minutes: ask for one sentence describing the difference between two groups, "
              "in context, with a number in it. Purpose \u2014 rehearse the exact move the graded work asks for.",
    "default": "Warm-up, about five minutes: ask the class to state, in one sentence, what question this "
               "meeting's material is for. Purpose \u2014 start with the question rather than the technique.",
}
_ARC_MOVES = {
    "monday": "Moves: name the idea, work one example at the board, then hand the class a short one to try in "
              "silence before the meeting's graded artifact.",
    "wednesday": "Moves: put the display or table up, work the reading of it once out loud, then hand the "
                 "class a second one to read and write about before the meeting's graded artifact.",
    "friday": "Moves: warm up on the week's move, run the quiz, then debrief the one thing the quiz was "
              "checking while it is still fresh.",
    "default": "Moves: name the idea, work one example, hand the class one to try, then close on what the "
               "week's assessed work will ask for.",
}
_QUESTION_STOCK = {
    "monday": ["\u201cWhat are the two groups here, and what is the outcome?\u201d \u2014 checks that the comparison is "
               "framed before anything is computed.",
               "\u201cWhich number would change if one group were twice as large?\u201d \u2014 checks whether the class is "
               "thinking in counts or in rates.",
               "\u201cSay the difference in a sentence a patient would understand.\u201d \u2014 checks interpretation, not "
               "arithmetic."],
    "wednesday": ["\u201cWhat is the denominator for that number?\u201d \u2014 the single most useful question of the week.",
                  "\u201cWhich display answers the question we actually asked?\u201d \u2014 checks that the choice of "
                  "display is deliberate.",
                  "\u201cIs that difference big? Compared with what?\u201d \u2014 separates numerical from practical size."],
    "friday": ["\u201cWhat would you need to know to say whether that difference is real?\u201d \u2014 checks the boundary "
               "of what this week can claim.",
               "\u201cWhat is the size of the gap, in context?\u201d \u2014 the sentence the graded work wants.",
               "\u201cWhere could this comparison be misleading?\u201d \u2014 opens the design question without answering "
               "it."],
    "default": ["\u201cWhat question is this material for?\u201d", "\u201cWhich number here is the answer, and which is "
                "working?\u201d", "\u201cSay the result in one sentence, in context.\u201d"],
}


def _tokens(text):
    return {t for t in re.split(r"[^a-z]+", str(text or "").lower()) if len(t) > 3}


def _group_tokens(group):
    """A meeting's own vocabulary, in two weights: its HEADINGS and its opening PROSE.

    Headings alone are too thin a signal — a section called "Worked example: reading a group comparison"
    shares almost no words with the goal it is aimed at, while its opening sentences share several. Prose
    alone is too broad, because every section of a week's page talks about the same subject and a prose-only
    match hands the same goal to every meeting. So headings count double and prose counts once. The prose is
    bounded to the same excerpt the packet already quotes, so nothing is read that the guide does not name.
    """
    heads, prose = set(), set()
    for s in group:
        heads |= _tokens(s["label"]) | _tokens(" ".join(s["subheadings"]))
        # The section's BULLETS count as its prose. A page often puts its sharpest content in a list — the
        # "what we can and can't say" item is where a worked example says the word "causal" — and a matcher
        # blind to lists hands a meeting the goal of whichever section happens to write in paragraphs.
        prose |= _tokens(igw.section_prose(s, 3)) | _tokens(" ".join(igw.section_bullets(s, limit=8)))
    return heads, prose


def _best_match(candidates, group, already_used=(), floor=2):
    """The candidate sentence a meeting's own material points at most strongly, or None.

    A MATCH, NOT A DERIVATION. The page states its goals and its common mistakes for the WEEK and never says
    which meeting owns which, so every claim built on this is `guide_suggestion` or is quoted as the page's
    own with its locator. A candidate already used on an earlier meeting's page is skipped rather than
    repeated: three teaching pages carrying the same sentence have spent two of them saying nothing new.
    """
    if not candidates or not group:
        return None
    heads, prose = _group_tokens(group)
    pool = [c for c in candidates if c not in already_used]
    if not pool:
        return None
    scored = sorted(((2 * len(_tokens(c) & heads) + len(_tokens(c) & prose), -i, c)
                     for i, c in enumerate(pool)), reverse=True)
    top = scored[0]
    return top[2] if top[0] >= floor else None


def _artifact_belongs(projected, scope, rhythm):
    """Does a projected graded artifact belong to THIS meeting?

    TWO DERIVED ROUTES, BOTH FROM DECLARED TEXT, and no third. (1) The manifest's own declared `slot` names the
    day. (2) The manifest declares NO slot, and the term calendar's own weekly-rhythm sentence for this day
    names the artifact's declared type. Anything else stays at week scope rather than being attached to a
    meeting by resemblance: attaching a graded artifact to the wrong meeting is a specific, plausible, wrong
    statement of exactly the kind this family exists to refuse.
    """
    word = str(scope.get("day_word") or "").lower()
    slot = str(projected.get("slot") or "")
    if slot and slot != apx.ABSENT and word and word in slot.lower():
        return True
    if slot == apx.ABSENT:
        sentence = str(rhythm.get(scope.get("scope_id")) or "").lower()
        atype = str(projected.get("assessment_type") or "").replace("_", " ").lower()
        return bool(atype and sentence and atype in sentence)
    return False


# ============================ spec validation ===================================================
def _rel(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def validate_spec(spec_path, root=ROOT):
    """Structural + authority validation of one Prepare operation spec. Returns the spec or raises."""
    try:
        with open(spec_path, encoding="utf-8") as f:
            spec = yaml.safe_load(f)
    except (OSError, yaml.YAMLError) as e:
        raise InstructorGuideError("operation spec unreadable/malformed: %s (%s)" % (spec_path, str(e).splitlines()[0]))
    if not isinstance(spec, dict):
        raise InstructorGuideError("operation spec is not a mapping: %s" % spec_path)
    if spec.get("schema_type") != SCHEMA_TYPE:
        raise InstructorGuideError("operation spec schema_type must be %r (got %r)" % (SCHEMA_TYPE, spec.get("schema_type")))
    if spec.get("entry_type") != ENTRY_TYPE:
        raise InstructorGuideError("operation spec entry_type must be %r (got %r)" % (ENTRY_TYPE, spec.get("entry_type")))

    present = [f for f in FORBIDDEN_SPEC_FIELDS if f in spec]
    if present:
        raise InstructorGuideError(
            "operation spec carries forbidden field(s) %s — this entry type has NO course-write path, holds no "
            "private-content grant, and is proof-neutral; the field is REFUSED rather than ignored so a spec "
            "edit can never quietly convert a Prepare into an applier" % sorted(present))

    for key in ("operation_id", "human_authorization", "public_artifact_root", "private_artifact_root",
                "meeting", "derivation_sources", "excluded_paths", "operation", "instructor_guide_profile",
                "control_selection_ref", "assessment_projection", "resolver_selection_request", "permitted_checks"):
        if not spec.get(key):
            raise InstructorGuideError("operation spec missing required field: %s" % key)

    # The resolver request is the canonical selector.  This retained field is deliberately only an assertion
    # against the resolver's pinned id: it may not carry an @version pin or become a second selector whose
    # version could drift from the resolved run plan.
    profile_assertion = spec["instructor_guide_profile"]
    if not isinstance(profile_assertion, str) or not profile_assertion.startswith("template_profile:") \
            or "@" in profile_assertion:
        raise InstructorGuideError("instructor_guide_profile must be an unversioned template_profile: id that "
                                   "ASSERTS the resolver-selected profile; the resolver_selection_request is "
                                   "the sole selector")
    selector_ref = str(spec["resolver_selection_request"]).replace("\\", "/")
    if os.path.isabs(selector_ref) or ".." in selector_ref.split("/") or selector_ref.startswith("_state/"):
        raise InstructorGuideError("resolver_selection_request must be a tracked repo-relative path with no "
                                   "traversal and no _state target (got %r)" % spec["resolver_selection_request"])

    ha = spec["human_authorization"]
    if not str(ha.get("authorized_by") or "").strip():
        raise InstructorGuideError("human_authorization.authorized_by must name a human")
    if ha.get("authorization_kind") != "prepare_private_guide":
        raise InstructorGuideError("human_authorization.authorization_kind must be prepare_private_guide "
                                   "(got %r)" % ha.get("authorization_kind"))
    if not str(ha.get("scope_statement") or "").strip():
        raise InstructorGuideError("human_authorization.scope_statement is required")

    op = spec["operation"]
    if op.get("purpose") != "polish":
        raise InstructorGuideError("operation.purpose must be polish (got %r)" % op.get("purpose"))
    if op.get("owner_lane") != "authoring":
        raise InstructorGuideError("operation.owner_lane must be authoring (got %r)" % op.get("owner_lane"))
    if op.get("target_surface") != "private":
        raise InstructorGuideError("operation.target_surface must be private (got %r)" % op.get("target_surface"))
    if op.get("authorization_ceiling") != "produce_private":
        raise InstructorGuideError("operation.authorization_ceiling must be produce_private (got %r) — this "
                                   "operation may produce a private artifact and nothing above it"
                                   % op.get("authorization_ceiling"))

    excl = [str(p).lower() for p in (spec.get("excluded_paths") or [])]
    missing = [p for p in REQUIRED_EXCLUSION_PROBES if not any(p in e for e in excl)]
    if missing:
        raise InstructorGuideError("excluded_paths omits required private marker(s): %s" % missing)

    kinds = {"public_course_page", "sealed_syllabus", "term_calendar", "assessment_manifest"}
    for src in spec["derivation_sources"]:
        if src.get("kind") not in kinds:
            raise InstructorGuideError("derivation source of unknown kind %r (permitted: %s)"
                                       % (src.get("kind"), sorted(kinds)))
        if not src.get("path") or not src.get("root"):
            raise InstructorGuideError("derivation source missing path/root: %r" % src)
        if src["root"] not in ("public", "private"):
            raise InstructorGuideError("derivation source root must be public|private (got %r)" % src["root"])
    return spec


def _resolve_inside(root_abspath, rel, label):
    """Resolve `rel` inside `root_abspath`, refusing any escape (lexical, absolute, or via a link)."""
    full = os.path.realpath(os.path.join(root_abspath, rel))
    base = os.path.realpath(root_abspath)
    if not (full == base or full.startswith(base + os.sep)):
        raise InstructorGuideError("%s path escapes its declared artifact root: %s" % (label, rel))
    return full


# ============================ bounded extractors ================================================
def _tex_clean(text):
    out = text
    for pat, repl in _TEX_CLEAN:
        out = re.sub(pat, repl, out)
    return " ".join(out.split())


def _syllabus_sections(text):
    """Split a LaTeX syllabus into {section_title: body} — the LOCATORS a colleague can check."""
    sections, marks = {}, list(_SYLLABUS_SECTION_RE.finditer(text))
    for i, mk in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        sections[mk.group(1).strip()] = text[mk.end():end]
    return sections


def derive_common_expectations(syllabus_text, syllabus_ref):
    """Run the whitelisted probes over the sealed syllabus. Returns (found, absent).

    Each found expectation carries the SECTION LOCATOR so a colleague can check it, which is what "carried by
    reference" means operationally: the guide points at the syllabus and never re-decides it.
    """
    # Whitespace is COLLAPSED before probing. A sealed syllabus is line-wrapped prose, and a probe written
    # with literal spaces silently fails on a phrase that happens to break across lines — reporting an
    # expectation ABSENT that the syllabus plainly carries, which is a false negative wearing the costume of
    # caution.
    sections = {k: " ".join(v.split()) for k, v in _syllabus_sections(syllabus_text).items()}
    found, absent = [], []
    for probe in _COMMON_PROBES:
        body = sections.get(probe["section"])
        if body is None:
            absent.append({"id": probe["id"], "reason": "the sealed syllabus carries no section %r"
                                                        % probe["section"]})
            continue
        hit = re.search(probe["pattern"], body, re.IGNORECASE | re.DOTALL)
        if not hit:
            absent.append({"id": probe["id"], "reason": "section %r does not declare this expectation in the "
                                                        "form the probe recognises" % probe["section"]})
            continue
        found.append({"id": probe["id"], "text": probe["template"] % _tex_clean(hit.group(1)),
                      "locator": probe["section"], "source_ref": syllabus_ref})
    return found, absent


def derive_calendar_week(calendar_text, week, calendar_ref):
    """Extract ONE week's row from the content calendar's markdown table. Returns a dict or None.

    Slot coverage is OBSERVED PER MEETING, never a template filled in from the modal week: a derivation that
    emitted the usual three slots for a compressed week would have invented a class meeting.
    """
    for line in calendar_text.splitlines():
        mk = _CALENDAR_ROW_RE.match(line.strip())
        if not mk or int(mk.group(1)) != int(week):
            continue
        cells = [c.strip() for c in mk.group(2).split("|")]
        row = {"week": int(week), "source_ref": calendar_ref, "raw_cells": len(cells),
               "dates": cells[0] if len(cells) > 0 else "",
               "theme": cells[1] if len(cells) > 1 else "",
               "driving_question": cells[2] if len(cells) > 2 else "",
               "assessments": cells[3] if len(cells) > 3 else "",
               "lms_action": cells[4] if len(cells) > 4 else "",
               "instructor_notes": cells[5] if len(cells) > 5 else ""}
        blob = (row["assessments"] + " " + row["instructor_notes"]).lower()
        row["irregularity_markers"] = sorted({m for m in _IRREGULARITY_MARKERS if m in blob})
        return row
    return None


def derive_meeting_date(syllabus_text, week, weekday):
    """Derive the meeting's calendar date from the term-start anchor plus the week number.

    RECORDED AS DERIVED, WITH ITS ARITHMETIC. No artifact in the corpus states this date; it follows from two
    stated facts. A guide that presented it as read-off-the-calendar would be over-claiming its source.
    """
    mk = re.search(r"Classes begin:?\}?\s*([A-Z][a-z]+day),\s*([A-Z][a-z]+)\s+(\d{1,2}),\s*(\d{4})", syllabus_text)
    if not mk:
        return None
    months = {m: i + 1 for i, m in enumerate(
        ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
         "November", "December"])}
    try:
        start = datetime.date(int(mk.group(4)), months[mk.group(2)], int(mk.group(3)))
    except (KeyError, ValueError):
        return None
    weekdays = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4}
    if str(weekday).lower() not in weekdays:
        return None
    # the term-start anchor is the Monday of week 1; week N's Monday is (N-1) weeks later
    day = start + datetime.timedelta(weeks=int(week) - 1, days=weekdays[str(weekday).lower()])
    return {"date": day.isoformat(), "derivation": (
        "DERIVED, not read: the sealed syllabus states the term-start anchor (%s %s %d, %d) and places week %s "
        "in the schedule; this date is that anchor plus %d week(s) plus the weekday offset. No artifact in the "
        "corpus states it verbatim." % (mk.group(1), mk.group(2), int(mk.group(3)), int(mk.group(4)), week,
                                        int(week) - 1))}


# ============================ the operation =====================================================
class InstructorGuidePrepareOperation:
    """One bounded Instructor Guide PREPARE operation. Owner-scoped; writes only its own run directory."""

    proof_id = None            # PROOF-NEUTRAL, as a class attribute: no fourth proof, no proof_pilot
    entry_type = ENTRY_TYPE
    write_authorized = False
    writable_scope = []

    def __init__(self, run, root, spec, spec_path):
        self.run, self.root, self.spec = run, root, spec
        self.spec_path = _rel(root, spec_path)
        self.op_id = spec["operation_id"]
        self.workspace_id = "polish_workspace:%s" % self.op_id
        self.ledger_id = "polish_findings_ledger:%s" % self.op_id
        self.date = str(spec.get("human_authorization", {}).get("date") or datetime.date.today().isoformat())
        self.public_root = os.path.realpath(os.path.join(root, spec["public_artifact_root"])
                                            if not os.path.isabs(spec["public_artifact_root"])
                                            else spec["public_artifact_root"])
        self.private_root = os.path.realpath(os.path.join(root, spec["private_artifact_root"])
                                             if not os.path.isabs(spec["private_artifact_root"])
                                             else spec["private_artifact_root"])
        for label, r in (("public_artifact_root", self.public_root), ("private_artifact_root", self.private_root)):
            if not os.path.isdir(r):
                raise InstructorGuideError("%s does not resolve to a directory: %s" % (label, r))
        self.meeting = spec["meeting"]
        self.artifact_ref = "meeting/%s" % self.op_id
        # The adapter attribute the operator surface reads to re-resolve a run from disk. Named `selection`
        # because that is the shared contract every entry type honours (it is the RESOLVER selection request);
        # the SIGNED human control selection is deliberately a different attribute, `control_selection`, so
        # the two can never be confused for one another.
        self.selection = spec["resolver_selection_request"]

    # ---- construction -------------------------------------------------------------------------
    @classmethod
    def open(cls, run, root, spec_path):
        spec = validate_spec(spec_path, root)
        op = cls(run, root, spec, spec_path)
        if not os.path.exists(wb.sp(run, wb.WORKSPACE)):
            op._init(run)
        else:
            op._bind_existing(run)
        return op

    @classmethod
    def from_workspace(cls, run, root):
        ws = wb.load_workspace(run)
        sp = ws.get("operation_spec_ref")
        if not sp:
            raise InstructorGuideError("workspace at %s records no operation_spec_ref" % run)
        return cls.open(run, root, os.path.join(root, sp))

    def _init(self, run):
        os.makedirs(run, exist_ok=True)
        ws, led, _ = wb.init_workspace(run, {
            "workspace_id": self.workspace_id, "ledger_id": self.ledger_id,
            "course_ref": self.meeting.get("course_ref"),
            # `owner: authoring` on a PRIVATE surface. The workspace checker keys the named-private-content-grant
            # requirement on `owner: assessment_production`, and that is correct here rather than an evasion:
            # the grant is keyed to the AP LANE, not to the private surface (docs/run-model.md §3a). Authoring
            # support is not assessment content, and what makes that true is the path guard — an Authoring
            # batch may never write a private assessment path — plus the fact that the only private assessment
            # artifact this operation touches is read key-selectively by the trusted selective reader.
            "target_artifacts": [{"artifact_ref": self.artifact_ref,
                                  "baseline_ref": "meeting:%s" % self.op_id,
                                  "owner": "authoring", "surface": "private",
                                  "role": "instructor_meeting_guide"}],
            "selected_tools": [TOOL_FAMILY],
            "ledger_mode": "inspection",
            "allowed_scope": ("assemble ONE private compact instructor meeting guide into this run directory "
                              "and render a private review PDF of it; read-only toward both course roots"),
            "no_change_boundaries": ("no course repository path, no public surface, no LMS; no change batch, "
                                     "no write-authorization grant, no apply, commit, publish, or deploy"),
            "non_goals": ("certifying pedagogy, correctness, pacing, completeness, accessibility, or release; "
                          "deciding whether the guide is handed to anyone"),
            "authorization": {"value": "produce_private",
                              "granted_by": self.spec["human_authorization"]["authorized_by"],
                              "scope": self.spec["human_authorization"]["scope_statement"]},
            "current_focus": "workspace initialized; derivation pending",
        }, self.date)
        ws["entry_type"] = ENTRY_TYPE
        ws["operation_spec_ref"] = self.spec_path
        ws["operation_id"] = self.op_id
        wb.save_workspace(run, ws)
        wb.append_session(run, "open", "instructor guide Prepare workspace initialized from %s" % self.spec_path,
                          self.date)
        self.ws, self.led = ws, led

    def _bind_existing(self, run):
        self.ws, self.led = wb.load_workspace(run), wb.load_ledger(run)

    # ---- what the PINNED profile makes this run ------------------------------------------------
    # Read from the profile the resolver pinned, never from the spec and never defaulted: a granularity that
    # fell back to a default would let a spec edit change the SHAPE of the produced document without any
    # profile or signature moving.
    @property
    def granularity(self):
        profile = getattr(self, "profile", None)
        if not profile:
            raise InstructorGuideError("the profile is not bound yet — granularity is read from the pinned "
                                       "profile and is never defaulted")
        return profile.get("granularity")

    @property
    def section_neutral(self):
        return (getattr(self, "profile", None) or {}).get("audience") == SECTION_NEUTRAL_AUDIENCE

    def forbidden_person_tokens(self):
        """Every person-name token a section-neutral packet must not print.

        DECLARED DATA PLUS DERIVED IDENTITY. The spec names the people it knows about; the run adds the
        authorizing human and the selection's decision_maker from its OWN records, so a spec that forgot
        somebody cannot quietly widen what may be printed.
        """
        out = set()
        for name in (self.spec.get("section_neutrality") or {}).get("forbidden_person_tokens") or []:
            out.update(t for t in str(name).split() if len(t) > 1)
        out.update(t for t in str(self.spec["human_authorization"].get("authorized_by") or "").split()
                   if len(t) > 1)
        out.update(t for t in str((getattr(self, "control_selection", None) or {}).get("decision_maker") or "").split()
                   if len(t) > 1)
        return sorted(out)

    # ---- resolution + activation --------------------------------------------------------------
    @staticmethod
    def _application_field(profile_field, value, output_paths):
        """One concrete, artifact-shape-only profile field consumed by this executor."""
        return {"profile_field": profile_field, "value": value,
                "output_paths": list(output_paths)}

    @staticmethod
    def _materialized_registers(profile):
        """The profile register data copied into a guide record and, where applicable, its render."""
        return [{"register_id": r["register_id"], "display_label": r["display_label"],
                 "compact_label": r["compact_label"], "gloss": " ".join(str(r.get("gloss", "")).split())}
                for r in (profile.get("registers") or []) if r.get("register_id") != "mixed"]

    @staticmethod
    def _materialized_role_shape(profile):
        """The safe role-shape subset the guide assembler actually reads from a profile.

        In particular, this evidence deliberately omits `control_ref`, authority basis, inherited controls,
        and every projection declaration.  Those are governed by the signed selection, the resolver's control
        set, and the closed selective reader, not by a user-switchable document-shape profile.
        """
        fields = ("role_id", "preferred_label", "scope", "render_as", "register",
                  "contributing_registers", "child_claim_attribution", "applicability", "order_index")
        out = []
        for role in (profile.get("roles") or []):
            if isinstance(role, dict):
                out.append({key: role[key] for key in fields if key in role})
        return out

    def _resolved_guide_profile_pin(self, plan=None):
        """Return the one canonical Guide profile selected by the resolver, never by the operation spec."""
        plan = plan if plan is not None else getattr(self, "plan", None)
        if not isinstance(plan, dict):
            raise InstructorGuideError("no resolved run plan is available to bind the instructor-guide profile")
        pins = [p for p in (plan.get("template_profiles") or [])
                if isinstance(p, dict) and p.get("template_kind") == TEMPLATE_KIND]
        if len(pins) != 1:
            raise InstructorGuideError("the resolved run plan must pin exactly one %s profile (got %s)"
                                       % (TEMPLATE_KIND, [p.get("ref") for p in pins]))
        pin = pins[0]
        for key in ("ref", "resolved_version", "canonical_path", "template_kind", "surface"):
            if not pin.get(key):
                raise InstructorGuideError("the resolved instructor-guide profile pin is missing %s" % key)
        if pin["template_kind"] != TEMPLATE_KIND or pin["surface"] != "private":
            raise InstructorGuideError("the resolver pinned an unsafe instructor-guide profile kind/surface: %s/%s"
                                       % (pin.get("template_kind"), pin.get("surface")))
        return pin

    def _profile_application_output_paths(self, run):
        """The completed private outputs whose shape is attributable to the selected profile."""
        rendered = (getattr(self, "guide", {}) or {}).get("rendered") or {}
        pdf_ref = rendered.get("pdf_ref")
        paths = [GUIDE_RECORD, GUIDE_MARKDOWN, RENDER_EVIDENCE]
        if not isinstance(pdf_ref, str) or not pdf_ref.strip():
            raise InstructorGuideError("cannot persist profile-application evidence before the private review PDF "
                                       "has a bounded pdf_ref")
        paths.append(pdf_ref.replace("\\", "/"))
        unique = sorted(set(paths))
        for rel in unique:
            full = _resolve_inside(run, rel, "profile-application output")
            if not os.path.isfile(full):
                raise InstructorGuideError("profile-application evidence names a missing generated output: %s" % rel)
        return unique

    def _profile_application_record(self, run):
        """Build the shared private evidence envelope for the Guide profile actually materialized this run."""
        pin = self._resolved_guide_profile_pin()
        if not hasattr(self, "profile") or not hasattr(self, "tp_path"):
            raise InstructorGuideError("the resolver-selected instructor-guide profile is not bound")
        if pev.profile_id(self.profile) != pin["ref"] or str(self.profile.get("version")) != str(pin["resolved_version"]):
            raise InstructorGuideError("the loaded instructor-guide profile does not match the resolver pin")
        if self.tp_path.replace("\\", "/") != pin["canonical_path"]:
            raise InstructorGuideError("the loaded instructor-guide profile path does not match the resolver pin")

        outputs = self._profile_application_output_paths(run)
        guide_outputs = [GUIDE_RECORD, GUIDE_MARKDOWN, ((self.guide.get("rendered") or {}).get("pdf_ref"))]
        guide_outputs = [p for p in guide_outputs if p]
        extent_outputs = [GUIDE_RECORD, RENDER_EVIDENCE]
        register_legend = next((c for c in (self.profile.get("presentation_controls") or [])
                                if isinstance(c, dict) and c.get("control_id") == "register_legend"), {})
        fields = [
            self._application_field("granularity", self.profile.get("granularity"), guide_outputs),
            self._application_field("audience", self.profile.get("audience"), guide_outputs),
            self._application_field("presentation_controls.register_legend", register_legend, guide_outputs),
            self._application_field("registers", self._materialized_registers(self.profile), guide_outputs),
            self._application_field("roles.presentation_shape", self._materialized_role_shape(self.profile),
                                    guide_outputs),
            # The preferred extent does not reshape the document or PDF. It is consumed only to annotate the
            # guide record and its review-render evidence, where it remains an advisory target rather than a
            # validity gate.
            self._application_field("output_extent", self.profile.get("output_extent"), extent_outputs),
            self._application_field("non_claims", list(self.profile.get("non_claims") or []), [GUIDE_RECORD]),
        ]
        if "meeting_scopes" in self.profile:
            fields.append(self._application_field("meeting_scopes", self.profile.get("meeting_scopes"),
                                                  guide_outputs))
        if "section_variable_slots" in self.profile:
            fields.append(self._application_field("section_variable_slots",
                                                  self.profile.get("section_variable_slots"), guide_outputs))
        return {
            "schema_type": PROFILE_APPLICATION_SCHEMA,
            "operation": self.op_id,
            "runbook_ref": self.plan["runbook"]["ref"],
            "resolved_plan_ref": wb.RESOLVED_RUN_PLAN,
            "template_profiles": [{
                "ref": pin["ref"],
                "resolved_version": pin["resolved_version"],
                "canonical_path": pin["canonical_path"],
                "profile_sha256": pe.sha256_file(os.path.join(self.root, pin["canonical_path"])),
                "template_kind": pin["template_kind"],
                "surface": pin["surface"],
                "consumed_fields": fields,
                "output_paths": outputs,
            }],
        }

    def _profile_application_errors(self, run, application):
        """Reconcile Guide evidence to the persisted resolver plan, profile, and materialized outputs."""
        errors = []
        try:
            import check_template_profile_application as tpapp
            errors.extend(tpapp.validate(application))
        except ImportError as exc:
            errors.append("shared profile-application checker is unavailable: %s" % exc)

        try:
            expected = self._profile_application_record(run)
        except (InstructorGuideError, OSError, wb.WorkbenchError) as exc:
            return errors + ["cannot reconstruct expected profile-application evidence: %s" % exc]
        if application != expected:
            errors.append("profile-application record does not exactly match the resolved Guide profile and "
                          "its generated outputs")
            return errors

        try:
            persisted_plan = wb.load_yaml(wb.sp(run, wb.RESOLVED_RUN_PLAN))
            pin = self._resolved_guide_profile_pin(persisted_plan)
            profile_path = os.path.join(self.root, pin["canonical_path"])
            if pe.sha256_file(profile_path) != application["template_profiles"][0]["profile_sha256"]:
                errors.append("profile-application digest does not match the canonical resolver-pinned profile")
            if pin["ref"] != application["template_profiles"][0]["ref"] \
                    or str(pin["resolved_version"]) != str(application["template_profiles"][0]["resolved_version"]):
                errors.append("profile-application pin does not match the persisted resolved run plan")
        except (OSError, wb.WorkbenchError, InstructorGuideError) as exc:
            errors.append("cannot reconcile profile-application evidence to the persisted resolved plan: %s" % exc)
            return errors

        try:
            guide = wb.load_yaml(wb.sp(run, GUIDE_RECORD))
        except wb.WorkbenchError as exc:
            return errors + ["cannot validate profile materialization without the guide record: %s" % exc]
        if guide.get("profile_ref") != pin["ref"] or str(guide.get("profile_version")) != str(pin["resolved_version"]):
            errors.append("guide profile_ref/profile_version do not match the resolver-selected profile")
        if guide.get("granularity") != self.profile.get("granularity"):
            errors.append("guide granularity was not materialized from the selected profile")
        if (guide.get("presentation") or {}) != self._presentation():
            errors.append("guide presentation was not materialized from the selected profile")
        if guide.get("register_legend") != self._materialized_registers(self.profile):
            errors.append("guide register legend was not materialized from the selected profile")

        profile_roles = {r.get("role_id"): r for r in (self.profile.get("roles") or []) if isinstance(r, dict)}
        guide_role_ids = {r.get("role_id") for r in (guide.get("roles") or []) if isinstance(r, dict)}
        missing = sorted(set(profile_roles) - guide_role_ids)
        unexpected = sorted(guide_role_ids - set(profile_roles))
        if missing:
            errors.append("selected profile role(s) were not materialized: %s" % missing)
        if unexpected:
            errors.append("guide carries role(s) not declared by the selected profile: %s" % unexpected)
        declared_scope_ids = {s.get("scope_id") for s in (guide.get("meeting_scopes") or [])
                              if isinstance(s, dict)}
        for role in (guide.get("roles") or []):
            if not isinstance(role, dict):
                continue
            source = profile_roles.get(role.get("role_id"))
            if not source:
                continue
            for field in ("preferred_label", "register", "applicability", "order_index"):
                if role.get(field) != source.get(field):
                    errors.append("guide role %s does not materialize profile %s" % (role.get("role_id"), field))
            # SCOPE KIND vs SCOPE INSTANCE. The profile declares a role's scope KIND (`guide` | `meeting`);
            # the materialized record's `scope` is the scope INSTANCE the role was emitted for (`guide`, or
            # a meeting scope_id such as `wednesday`). They are different axes and comparing them directly
            # made every meeting-scope role in a one_week packet unmaterializable — `wednesday` can never
            # equal `meeting`. The record therefore carries BOTH, and each is checked against what it means.
            kind = role.get("scope_kind", "guide")
            inst = role.get("scope", "guide")
            if kind != source.get("scope", "guide"):
                errors.append("guide role %s does not materialize profile scope kind (record %r, profile %r)"
                              % (role.get("role_id"), kind, source.get("scope", "guide")))
            elif kind == "guide" and inst != "guide":
                errors.append("guide-kind role %s carries meeting scope instance %r — a guide-scope role "
                              "belongs to the guide, not to one meeting" % (role.get("role_id"), inst))
            elif kind == "meeting" and inst not in declared_scope_ids:
                errors.append("meeting-kind role %s names scope instance %r, which the record's own "
                              "meeting_scopes does not declare" % (role.get("role_id"), inst))
            if source.get("render_as") and role.get("render_as") != source.get("render_as"):
                errors.append("guide role %s does not materialize profile render_as" % role.get("role_id"))
            if source.get("register") == "mixed":
                for field in ("contributing_registers", "child_claim_attribution"):
                    if role.get(field) != source.get(field):
                        errors.append("guide mixed role %s does not materialize profile %s"
                                      % (role.get("role_id"), field))

        profile_scopes = {s.get("scope_id"): s for s in (self.profile.get("meeting_scopes") or [])
                          if isinstance(s, dict)}
        for scope in (guide.get("meeting_scopes") or []):
            source = profile_scopes.get(scope.get("scope_id"))
            if not source:
                errors.append("guide meeting scope %r is not declared by the selected profile" % scope.get("scope_id"))
            elif any(scope.get(f) != source.get(f) for f in ("preferred_label", "order_index")):
                errors.append("guide meeting scope %r does not materialize selected profile labels/order"
                              % scope.get("scope_id"))

        slots = self.profile.get("section_variable_slots") or {}
        if slots:
            role = next((r for r in (guide.get("roles") or []) if r.get("role_id") == "section_variables"), None)
            expected_slots = list(slots.get("slot_ids") or [])
            actual_slots = [s.get("slot_id") for s in ((role or {}).get("slots") or [])]
            if actual_slots != expected_slots or any(s.get("value") not in (None, "")
                                                     for s in ((role or {}).get("slots") or [])):
                errors.append("guide section-variable slots do not exactly materialize the selected profile")

        extent = guide.get("rendered") or {}
        output_extent = self.profile.get("output_extent") or {}
        if extent.get("preferred_rendered_target") != output_extent.get("preferred_rendered_target") \
                or extent.get("counting_basis") != " ".join(str(output_extent.get("counting_basis", "")).split()):
            errors.append("review-render extent evidence does not materialize the selected profile target")
        for output_path in application["template_profiles"][0]["output_paths"]:
            try:
                full = _resolve_inside(run, output_path, "profile-application output")
            except InstructorGuideError as exc:
                errors.append(str(exc))
                continue
            if not os.path.isfile(full):
                errors.append("profile-application output is missing: %s" % output_path)
        return errors

    def _save_profile_application(self, run):
        application = self._profile_application_record(run)
        errors = self._profile_application_errors(run, application)
        if errors:
            raise InstructorGuideError("profile-application evidence is invalid: %s" % "; ".join(errors))
        wb.dump_yaml(application, wb.sp(run, PROFILE_APPLICATION_RECORD))
        return application

    def verify(self, run=None):
        run = run or self.run
        scs, plan, profile, tp_path = wb.resolve_plan(run, self.root, self.spec["resolver_selection_request"],
                                                      persist=True, template_kind=TEMPLATE_KIND)
        if plan.get("lane") != "authoring" or plan.get("target_surface") != "private":
            raise InstructorGuideError("the resolved plan is not authoring/private: lane=%r surface=%r"
                                       % (plan.get("lane"), plan.get("target_surface")))
        if plan.get("authorization") != "produce_private":
            raise InstructorGuideError("the resolved plan's authorization is %r, not produce_private"
                                       % plan.get("authorization"))
        profile_pin = self._resolved_guide_profile_pin(plan)
        if profile_pin["ref"] != self.spec["instructor_guide_profile"]:
            raise InstructorGuideError("the resolver-selected profile %r is not the operation spec's assertion "
                                       "(%r)" % (profile_pin["ref"], self.spec["instructor_guide_profile"]))
        if pev.profile_id(profile) != profile_pin["ref"] \
                or str(profile.get("version")) != str(profile_pin["resolved_version"]):
            raise InstructorGuideError("the profile loaded from the resolver pin does not match its id/version")
        if tp_path.replace("\\", "/") != profile_pin["canonical_path"]:
            raise InstructorGuideError("the profile loaded from the resolver pin does not match its canonical path")
        self.scs, self.plan, self.profile, self.tp_path, self.profile_pin = scs, plan, profile, tp_path, profile_pin
        self.activation = self._verify_activation(profile, tp_path)
        return {"resolved_run_plan": plan, "activation": self.activation,
                "git": self.git_report(), "roots": {"public": self.public_root, "private": self.private_root}}

    def _verify_activation(self, profile, tp_path):
        """Verify the TWO-WAY profile/selection binding FROM BOTH ENDS before anything is derived.

        A profile that could be treated as active on its own `lifecycle` field alone would let an unselected
        teaching control be carried as though somebody had chosen it. The binding is: the profile is
        lifecycle:active AND points at a selection; the selection names this profile id AND its EXACT version
        AND points back; the selection is genuinely signed by a named human. A stale-version signature binds
        nothing.
        """
        if profile.get("lifecycle") != "active":
            raise InstructorGuideError("the pinned instructor_guide_profile is %r, not active — a proposed "
                                       "profile grounds nothing and no selected control may be carried"
                                       % profile.get("lifecycle"))
        ref = str(profile.get("selection_decision_ref") or "").replace("\\", "/")
        if not ref:
            raise InstructorGuideError("the pinned profile names no selection_decision_ref")
        if ref != str(self.spec["control_selection_ref"]).replace("\\", "/"):
            raise InstructorGuideError("the spec's control_selection_ref (%s) is not the record the profile "
                                       "points at (%s)" % (self.spec["control_selection_ref"], ref))
        sel_path = os.path.join(self.root, ref)
        if not os.path.exists(sel_path):
            raise InstructorGuideError("the profile's selection_decision_ref does not resolve: %s" % ref)

        errs = igsel.validate(sel_path)
        if errs:
            raise InstructorGuideError("the human control selection is structurally invalid: %s" % "; ".join(errs))
        prof_errs = igprof.validate(os.path.join(self.root, tp_path))
        if prof_errs:
            raise InstructorGuideError("the pinned profile is structurally invalid: %s" % "; ".join(prof_errs))

        sel = wb.load_yaml(sel_path)
        dec = (sel.get("decisions") or [{}])[0]
        if dec.get("profile_ref") != pev.profile_id(profile):
            raise InstructorGuideError("the selection binds profile %r, not the pinned %r"
                                       % (dec.get("profile_ref"), pev.profile_id(profile)))
        if str(dec.get("profile_version")) != str(profile.get("version")):
            raise InstructorGuideError("STALE-VERSION SIGNATURE: the selection binds version %r and the pinned "
                                       "profile is %r — a stale-version signature binds nothing"
                                       % (dec.get("profile_version"), profile.get("version")))
        if dec.get("status") != "passed_by_human" or not (dec.get("selection") or {}).get("selected"):
            raise InstructorGuideError("the control selection is not SIGNED (status %r, selected %r) — while a "
                                       "selection is staged it activates nothing and grounds nothing"
                                       % (dec.get("status"), (dec.get("selection") or {}).get("selected")))
        self.control_selection = dec
        return {"decision_id": dec.get("decision_id"), "decision_maker": dec.get("decision_maker"),
                "date": dec.get("date"), "profile_ref": dec.get("profile_ref"),
                "profile_version": dec.get("profile_version"),
                "binding": "two-way (profile -> selection and selection -> profile@version), verified from both ends"}

    # ---- zero-write evidence ------------------------------------------------------------------
    def _tree_hashes(self, root_abspath):
        out = {}
        for dirpath, dirnames, filenames in os.walk(root_abspath):
            dirnames[:] = [d for d in dirnames if d not in (".git", "_site", ".quarto", "__pycache__")]
            for fn in filenames:
                full = os.path.join(dirpath, fn)
                try:
                    out[_rel(root_abspath, full)] = pe.sha256_file(full)
                except OSError:
                    out[_rel(root_abspath, full)] = "UNREADABLE"
        return out

    def source_hashes(self):
        """Hash BOTH declared roots. Captured BEFORE the first read: the private course workspace is NOT
        version-controlled, so this map is the only safety net that tree has."""
        return {"public": self._tree_hashes(self.public_root), "private": self._tree_hashes(self.private_root)}

    def _assert_sources_untouched(self, before, phase):
        problems = []
        for label, root_abspath in (("public", self.public_root), ("private", self.private_root)):
            after = self._tree_hashes(root_abspath)
            b = before.get(label) or {}
            changed = sorted(r for r in b if r in after and b[r] != after[r])
            vanished = sorted(r for r in b if r not in after)
            appeared = sorted(r for r in after if r not in b)
            if changed or vanished or appeared:
                problems.append("%s root: changed=%s vanished=%s appeared=%s"
                                % (label, changed[:8], vanished[:8], appeared[:8]))
        if problems:
            raise InstructorGuideError("SOURCE ARTIFACT(S) CHANGED during a Prepare-only run at phase %r: %s"
                                       % (phase, " | ".join(problems)))
        head = self._git_head()
        recorded = getattr(self, "_head_at_open", None)
        if recorded and head and head != recorded:
            raise InstructorGuideError("the public course repository's git HEAD moved during the run "
                                       "(%s -> %s)" % (recorded[:12], head[:12]))
        return True

    def _git_head(self):
        import subprocess
        # stdout is a hexadecimal object id, but git's own messages on stderr (captured with it) may name a path in
        # the UTF-8 bytes git stores; the platform's codec raised on a byte it does not define, which the except
        # below does not catch, so both streams decode UTF-8 with replacement (CURR-HARNESS-V1-AUDIT-FIX-001).
        try:
            r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.public_root, capture_output=True,
                               encoding="utf-8", errors="replace", timeout=30)
            return r.stdout.strip() if r.returncode == 0 else None
        except (OSError, subprocess.SubprocessError):
            return None

    def git_report(self):
        """READ-ONLY git observation of the public root. The private root is not a repository at all, and
        saying so is part of the evidence rather than an omission."""
        head = self._git_head()
        self._head_at_open = head
        return {"public_root": self.public_root, "head": head, "available": bool(head),
                "private_root_is_version_controlled": os.path.isdir(os.path.join(self.private_root, ".git")),
                "note": ("the private course workspace is NOT a git repository, so no restore exists there; "
                         "the hash map is its only safety net")}

    # ---- derivation ---------------------------------------------------------------------------
    def _source(self, kind):
        for src in self.spec["derivation_sources"]:
            if src.get("kind") == kind:
                return src
        return None

    def _read_source(self, src):
        root_abspath = self.public_root if src["root"] == "public" else self.private_root
        for pattern in (self.spec.get("excluded_paths") or []):
            if fnmatch.fnmatch(src["path"].lower(), str(pattern).lower()) or str(pattern).lower() in src["path"].lower():
                raise InstructorGuideError("derivation source %s matches an excluded/private path %r"
                                           % (src["path"], pattern))
        full = _resolve_inside(root_abspath, src["path"], src["kind"])
        if not os.path.exists(full):
            return None, full
        with open(full, encoding="utf-8") as f:
            return f.read(), full

    def derive(self):
        """Read-only observation of the course that already exists. Judges nothing; names every source."""
        d = {"absent": []}

        page_src = self._source("public_course_page")
        text, full = self._read_source(page_src)
        if text is None:
            raise InstructorGuideError("the week's public page does not resolve: %s" % page_src["path"])
        d["page_ref"] = page_src["path"]
        d["page_observation"] = pa.observe(page_src["path"], text)
        # Kept in DOCUMENT ORDER rather than grouped by level: "the sections in play" is what a colleague
        # scrolls past, and listing every H2 before any H3 describes a page nobody is reading.
        d["page_headings"] = [h for h in (d["page_observation"].get("headings") or []) if h.get("level") == 2]
        d["page_subheadings"] = [h for h in (d["page_observation"].get("headings") or []) if h.get("level") == 3]
        d["page_sections_in_order"] = [h for h in (d["page_observation"].get("headings") or [])
                                       if h.get("level") in (2, 3)]

        syl_src = self._source("sealed_syllabus")
        syl_text, _ = self._read_source(syl_src)
        if syl_text is None:
            raise InstructorGuideError("the sealed syllabus does not resolve: %s" % syl_src["path"])
        d["syllabus_ref"] = syl_src["path"]
        d["common"], absent_common = derive_common_expectations(syl_text, syl_src["path"])
        d["absent"].extend(absent_common)
        # DERIVED PER GRANULARITY. A one-meeting guide needs a meeting date and shows its arithmetic; a WEEK
        # packet is section-neutral and prints no weekday-anchored date at all, so deriving one would compute
        # a value the product decision forbids printing — and a value computed but suppressed is still a value
        # the next edit can print by accident.
        d["meeting_date"] = (derive_meeting_date(syl_text, self.meeting["week"], self.meeting["weekday"])
                             if self.granularity == "one_meeting" else None)
        d["site_role_conflict_still_present"] = bool(_SITE_ROLE_MARKER.search(syl_text))

        cal_src = self._source("term_calendar")
        cal_text, _ = self._read_source(cal_src)
        if cal_text is None:
            raise InstructorGuideError("the term calendar does not resolve: %s" % cal_src["path"])
        d["calendar_ref"] = cal_src["path"]
        d["week_row"] = derive_calendar_week(cal_text, self.meeting["week"], cal_src["path"])
        if not d["week_row"]:
            raise InstructorGuideError("the term calendar carries no row for week %s — the meeting named in "
                                       "the spec is not confirmed by the derived basis" % self.meeting["week"])
        nxt = derive_calendar_week(cal_text, int(self.meeting["week"]) + 1, cal_src["path"])
        d["next_week_row"] = nxt

        # identity confirmation: the spec's meeting must agree with what the course actually says
        theme = (self.meeting.get("week_theme") or "").strip().lower()
        if theme and theme not in (d["week_row"]["theme"] or "").lower():
            raise InstructorGuideError("the spec's week_theme %r is not confirmed by the term calendar (%r)"
                                       % (self.meeting.get("week_theme"), d["week_row"]["theme"]))
        if self.granularity == "one_week":
            self._derive_week(d, text, cal_text)
        return d

    # ---- the WEEK-SCOPE derivation (bounded extractors only; nothing here judges) ---------------
    def _derive_week(self, d, page_text, cal_text):
        """Observe the week itself: the page's own goals, mistakes, sections and figures; the calendar's own
        declared rhythm, tooling, and which meetings THIS week actually has."""
        sections = igw.page_sections(page_text)
        d["page_section_records"] = sections
        d["figure_captions"] = igw.figure_captions(page_text)

        goals = igw.find_section(sections, "should be able to", "by the end of")
        d["learning_goals"] = igw.section_bullets(goals) if goals else []
        d["learning_goals_locator"] = goals["label"] if goals else None
        if not d["learning_goals"]:
            d["absent"].append({"id": "learning_goals",
                                "reason": "the week's public page states no end-of-week capability list in a "
                                          "form the extractor recognises, so goals are reported ABSENT rather "
                                          "than invented"})

        mistakes = igw.find_section(sections, "common mistake", "pitfall")
        d["page_mistakes"] = igw.section_bullets(mistakes) if mistakes else []
        d["page_mistakes_locator"] = mistakes["label"] if mistakes else None
        if not d["page_mistakes"]:
            d["absent"].append({"id": "page_mistakes",
                                "reason": "the week's public page names no common mistakes in a form the "
                                          "extractor recognises; drafted misconceptions still apply and are "
                                          "marked as drafts"})

        d["further_reading"] = []
        further = igw.find_section(sections, "read more", "further reading")
        if further:
            # Cited BY TITLE, never by author. A section-neutral packet names no people, and a bibliography is
            # not the exception a name-free document gets to make for itself.
            d["further_reading"] = [b for b in igw.section_bullets(further, limit=4)]
            d["further_reading_locator"] = further["label"]

        d["rhythm"] = igw.calendar_rhythm(cal_text)
        # ONE declared field, not the whole meta table: the table also records the LMS and the course texts by
        # author, and a section-neutral packet carries neither.
        d["tooling"] = igw.calendar_meta(cal_text, "simulation tool")

        prev_week = int(self.meeting["week"]) - 1
        d["prev_week_row"] = derive_calendar_week(cal_text, prev_week, d["calendar_ref"]) if prev_week >= 1 else None

        scopes = list(self.profile.get("meeting_scopes") or [])
        if not scopes:
            raise InstructorGuideError("the pinned one_week profile declares no meeting_scopes — a week packet "
                                       "that does not say which meetings it covers cannot report a missing one")
        row = d["week_row"]
        blob = " ".join([row.get("assessments") or "", row.get("instructor_notes") or ""])
        present, dropped = igw.meeting_presence(blob, scopes)
        if not present:
            raise InstructorGuideError("the term calendar's row for week %s excludes every candidate meeting "
                                       "(%s) — a week with no meeting is not a week this packet can describe"
                                       % (self.meeting["week"], dropped))
        d["meeting_scopes"] = sorted(present, key=lambda s: s.get("order_index", 0))
        d["dropped_meeting_scopes"] = dropped
        d["section_groups"] = igw.split_sections_across_meetings(sections, len(d["meeting_scopes"]))
        return d

    def project_assessments(self):
        """Assessment metadata for THIS meeting, through the trusted selective reader and nothing else."""
        entries = []
        for m in (self.spec["assessment_projection"].get("manifests") or []):
            full = _resolve_inside(self.private_root, m["path"], "assessment_manifest")
            if not os.path.exists(full):
                continue
            entries.append((full, m["path"]))
        if not entries:
            return {"schema_type": "instructor_guide_assessment_projection", "projected": [],
                    "source_manifest_paths": [], "absent_fields": [],
                    "reader": {"module": "scripts/_ap_projection.py"},
                    "non_claim": "no graded artifact is declared for this meeting"}
        rec = apx.project_many(entries)
        rec["projection_id"] = "projection:%s" % self.op_id
        slot = self.spec["assessment_projection"].get("slot")
        if slot:
            rec["projected"] = [p for p in rec["projected"] if p.get("slot") == slot]
        # ABSENCE IS RECOMPUTED FROM WHAT THE GUIDE ACTUALLY CARRIES, in EVERY case rather than only after a
        # slot filter. `project_many` aggregates absences across every manifest it opened, and a sibling
        # artifact legitimately lacks a field another one declares — a quiz manifest carries no exit-ticket
        # slot. Reporting that aggregate would say `slot` was ABSENT for an artifact whose slot is printed two
        # lines above, which is a false absence and worse than saying nothing. Recomputing unconditionally
        # also removes the shape where the honest path was the one behind an `if`.
        absent = {}
        for p in rec["projected"]:
            for a in apx.absent_fields(p):
                absent[a["field"]] = a["reason"]
        rec["absent_fields"] = [{"field": f, "reason": r} for f, r in sorted(absent.items())]
        return rec

    # ---- assembly + attribution ---------------------------------------------------------------
    def _selected(self, control_id):
        tc = (self.control_selection.get("selection") or {}).get("teaching_controls") or {}
        pc = (self.control_selection.get("selection") or {}).get("presentation_controls") or {}
        entry = tc.get(control_id) or pc.get(control_id)
        return entry.get("proposed_value") if entry else None

    def _unselected_ids(self):
        return {u.get("control_id") for u in (self.control_selection.get("unselected_controls") or [])}

    def _unselected_reason(self, control_id):
        for u in (self.control_selection.get("unselected_controls") or []):
            if u.get("control_id") == control_id:
                return " ".join(str(u.get("reason", "")).split())
        return "the signed selection does not cover this control"

    def _drafts_for(self, derived):
        """Instantiate the harness's own drafting stock against the OBSERVED shape of the meeting's page."""
        labels = " ".join(pa.normalize_label(h.get("observed_label", ""))
                          for h in derived["page_sections_in_order"]).lower()
        out = []
        for tpl in _DRAFT_STOCK:
            if tpl["shape_signal"] and not any(sig in labels for sig in tpl["shape_signal"]):
                continue
            out.append(tpl)
        return out

    def assemble(self, derived, projection):
        """Build the contract:instructor_meeting_guide record — attribution FIRST, rendering later.

        DISPATCHED ON THE PINNED PROFILE'S GRANULARITY, never on the spec. The two assemblers produce the same
        KIND of record — scoped roles whose atomic claims each carry exactly one register — and are checked by
        the same checker; what differs is the document they shape.
        """
        if self.granularity == "one_week":
            return self._assemble_week(derived, projection)
        if self.granularity == "one_meeting":
            return self._assemble_meeting(derived, projection)
        raise InstructorGuideError("the pinned profile declares granularity %r, which this operation has no "
                                   "assembler for" % self.granularity)

    def _presentation(self):
        """The rendering mode, READ FROM THE PROFILE's presentation controls and never chosen here."""
        pcs = {c.get("control_id"): c for c in (self.profile.get("presentation_controls") or [])}
        legend = pcs.get("register_legend") or {}
        return {
            "register_legend": legend.get("fixed_by_this_profile") or "shown",
            "body_marks": legend.get("body_marks") or "compact_label",
            "audience": self.profile.get("audience"),
            "drafted_point_of_use_cue": legend.get("drafted_point_of_use_cue"),
        }

    def _assemble_meeting(self, derived, projection):
        """The ONE-MEETING guide (profile: instructor_guide_compact_meeting_notes). Unchanged."""
        profile = self.profile
        registers = [{"register_id": r["register_id"], "display_label": r["display_label"],
                      "compact_label": r["compact_label"], "gloss": " ".join(str(r.get("gloss", "")).split())}
                     for r in (profile.get("registers") or []) if r["register_id"] != "mixed"]
        unselected = self._unselected_ids()
        questions, disclosures, roles = [], [], []
        wk, row = self.meeting["week"], derived["week_row"]
        date_info = derived.get("meeting_date") or {}
        weekday_label = "Week %s, %s" % (wk, str(self.meeting["weekday"]).capitalize())

        def claim(cid, register, text, **extra):
            c = {"claim_id": cid, "register": register, "text": " ".join(str(text).split())}
            c.update({k: v for k, v in extra.items() if v is not None})
            return c

        def role_of(role_id):
            return next((r for r in (profile.get("roles") or []) if r.get("role_id") == role_id), None)

        def emit(role_id, status, claims=None, slots=None, reason=None):
            pr = role_of(role_id)
            if pr is None:
                return
            # A one_meeting guide has exactly one scope instance — the guide itself — so the instance is
            # always "guide". `scope_kind` still carries the profile's declared kind rather than assuming
            # it, so the materialization check compares like with like on both assemblers.
            entry = {"role_id": role_id, "scope": "guide", "scope_kind": pr.get("scope", "guide"),
                     "preferred_label": pr.get("preferred_label"),
                     "register": pr.get("register"), "order_index": pr.get("order_index"),
                     "applicability": pr.get("applicability"), "status": status}
            if pr.get("register") == "mixed":
                entry["contributing_registers"] = pr.get("contributing_registers")
                entry["child_claim_attribution"] = pr.get("child_claim_attribution")
            if pr.get("control_ref"):
                entry["control_ref"] = pr["control_ref"]
            # A role's presentation grammar is profile-owned.  Retaining it on the guide record lets the
            # renderer honor a user-selected list/prose shape instead of silently falling back to a hard-coded
            # meeting layout.
            if pr.get("render_as"):
                entry["render_as"] = pr["render_as"]
            if reason:
                entry["status_reason"] = " ".join(str(reason).split())
            if claims is not None:
                entry["claims"] = claims
            if slots is not None:
                entry["slots"] = slots
            roles.append(entry)

        # 1 meeting_identity ---------------------------------------------------------------------
        ident = [claim("identity.course", "derived",
                       "%s, section %s. %s. Week %s runs %s; this is the %s slot."
                       % (self.meeting.get("course_title"), self.meeting.get("section"), self.meeting.get("term"),
                          wk, row["dates"], str(self.meeting.get("slot") or "").replace("_", " ")),
                       source_ref="%s + %s" % (derived["syllabus_ref"], derived["calendar_ref"]))]
        if date_info:
            ident.append(claim("identity.date", "derived",
                               "The meeting falls on %s. %s" % (date_info["date"], date_info["derivation"]),
                               source_ref=derived["syllabus_ref"]))
        else:
            derived["absent"].append({"id": "meeting_date",
                                      "reason": "no term-start anchor was found, so the date is reported ABSENT "
                                                "rather than estimated"})
        ident.append(claim("identity.theme", "derived",
                           "Week theme: %s. The week's driving question: %s" % (row["theme"], row["driving_question"]),
                           source_ref=derived["calendar_ref"]))
        emit("meeting_identity", "satisfied", claims=ident)

        # 2 section_variables --------------------------------------------------------------------
        slot_defs = (profile.get("section_variable_slots") or {})
        emit("section_variables", "satisfied",
             slots=[{"slot_id": s, "label": s.replace("_", " ").capitalize(), "value": ""}
                    for s in (slot_defs.get("slot_ids") or [])])

        # 3 meeting_objective (meeting-scope control) --------------------------------------------
        if "meeting_emphasis" in unselected:
            qid = "q.meeting_emphasis"
            questions.append({"question_id": qid, "control_ref": "meeting_emphasis",
                              "question": "What is the ONE move this meeting must land? It is meeting-scope, so "
                                          "it cannot be carried forward from another meeting or week, and the "
                                          "harness may not choose it.",
                              "status": "open"})
            emit("meeting_objective", "unsatisfied_unselected", claims=[],
                 reason="The teaching control `meeting_emphasis` is UNSELECTED. %s The slot is shown empty "
                        "rather than filled: a value carried from a sibling meeting would be the harness "
                        "inventing a teaching decision." % self._unselected_reason("meeting_emphasis"))
        else:
            emit("meeting_objective", "satisfied",
                 claims=[claim("objective.1", "selected", self._selected("meeting_emphasis"),
                               control_ref="meeting_emphasis")])

        # 4 assigned_reading ---------------------------------------------------------------------
        sections = ", ".join(h.get("observed_label", "") for h in derived["page_sections_in_order"][:12])
        reading = [claim("reading.page", "derived",
                         "The week's public page is `%s`. This guide links it and does not restate it."
                         % derived["page_ref"], source_ref=derived["page_ref"]),
                   claim("reading.sections", "derived",
                         "Sections on that page: %s." % (sections or "none observed"),
                         source_ref=derived["page_ref"])]
        figures = (derived["page_observation"].get("features") or {}).get("figure_count")
        if figures:
            reading.append(claim("reading.figures", "derived",
                                 "The page carries %d figure(s) already; project them rather than redrawing."
                                 % figures, source_ref=derived["page_ref"]))
        # The site's ROLE for the term is deliberately NOT stated here. `assigned_reading` is a `derived` role,
        # and the profile's own non_claim for it says it "does not assert ... that the page is student-facing
        # this term — the last is a fact about the term, recorded in unresolved_decisions". A `selected` claim
        # in a `derived` role would also break attribution exclusivity outright. The recorded direction and the
        # sealed syllabus's opposing position are carried together in the DISCLOSURE block instead, which is
        # the only place both can be stated without either being presented as the settled answer.
        reading.append(claim("reading.not_a_student_facing_claim", "derived",
                             "This names what the course publishes for the week. It does not assert that "
                             "students have read it, that the page is correct, or that the site is "
                             "student-facing this term; that last question is unresolved and is stated in "
                             "full below.", source_ref=self.tp_path))
        emit("assigned_reading", "satisfied", claims=reading)

        # 5 class_flow (mixed: derived + selected) -----------------------------------------------
        flow = [claim("flow.slot", "derived",
                      "The calendar records this week's assessed work as: %s." % (row["assessments"] or "not stated"),
                      source_ref=derived["calendar_ref"])]
        stance = self._selected("class_time_stance")
        if stance:
            flow.append(claim("flow.stance", "selected",
                              "Class-time stance selected for the term: `%s`." % stance,
                              control_ref="class_time_stance"))
        emit("class_flow", "satisfied", claims=flow)

        # 6 interaction_model --------------------------------------------------------------------
        im = self._selected("interaction_model")
        if im:
            emit("interaction_model", "satisfied",
                 claims=[claim("interaction.1", "selected",
                               "Interaction model selected for the term: `%s`. That is the recorded fallback "
                               "for a room that does not respond." % im, control_ref="interaction_model")])
        else:
            emit("interaction_model", "unsatisfied_unselected", claims=[],
                 reason="The teaching control `interaction_model` is UNSELECTED and is never defaulted.")

        # 7 named_confusion ----------------------------------------------------------------------
        if "named_confusion" in unselected:
            qid = "q.named_confusion"
            questions.append({"question_id": qid, "control_ref": "named_confusion",
                              "question": "Which error are students likely to make in THIS meeting, and what is "
                                          "the one-line correction? Which error is likely is experience, not "
                                          "structure, so the harness may not infer it.",
                              "status": "open"})
            emit("named_confusion", "unsatisfied_unselected", claims=[],
                 reason="The teaching control `named_confusion` is UNSELECTED. %s"
                        % self._unselected_reason("named_confusion"))
        else:
            emit("named_confusion", "satisfied",
                 claims=[claim("confusion.1", "selected", self._selected("named_confusion"),
                               control_ref="named_confusion")])

        # 8 assessment_reference (the closed projection) -----------------------------------------
        aclaims = []
        for p in (projection.get("projected") or []):
            aclaims.append(claim("assessment.%s" % p["assessment_ref"], "derived",
                                 "`%s` — %s, %s slot, week %s. Recipe: `%s`. Instructor-only companion material "
                                 "%s. Declared length: %s. Workflow status: %s."
                                 % (p["assessment_ref"], str(p["assessment_type"]).replace("_", " "),
                                    str(p["slot"]).replace("_", " "), p["week"], p["manifest_path"],
                                    "exists" if p["companion_exists"] is True else "is not declared",
                                    p["declared_minutes"], p["workflow_status"]),
                                 source_ref=p["manifest_path"]))
        for a in (projection.get("absent_fields") or []):
            aclaims.append(claim("assessment.absent.%s" % a["field"], "derived",
                                 "`%s` is reported ABSENT: %s" % (a["field"], a["reason"]),
                                 source_ref="closed assessment metadata projection"))
        aclaims.append(claim("assessment.bind_not_absorb", "derived",
                             "This guide names graded work by path, role, and status only. It carries no item "
                             "content, no key or marking material, no marks, and no dated deadline; the LMS "
                             "remains authoritative for graded specifics.",
                             source_ref="policy:instructor_guide (closed projection)"))
        emit("assessment_reference", "satisfied" if aclaims else "not_applicable", claims=aclaims,
             reason=None if aclaims else "no graded artifact is declared for this meeting")

        # 9 scope_boundary -----------------------------------------------------------------------
        if "scope_boundary" in unselected:
            questions.append({"question_id": "q.scope_boundary", "control_ref": "scope_boundary",
                              "question": "What is in scope for this meeting, and which adjacent topic should a "
                                          "colleague explicitly NOT wander into? Sequence says what has not been "
                                          "taught; it does not say which detour tempts.",
                              "status": "open"})
            emit("scope_boundary", "unsatisfied_unselected", claims=[],
                 reason="The teaching control `scope_boundary` is UNSELECTED. %s"
                        % self._unselected_reason("scope_boundary"))
        else:
            emit("scope_boundary", "satisfied",
                 claims=[claim("scope.1", "selected", self._selected("scope_boundary"),
                               control_ref="scope_boundary")])

        # 10 calendar_irregularity (conditional) -------------------------------------------------
        if row["irregularity_markers"]:
            emit("calendar_irregularity", "satisfied",
                 claims=[claim("irregularity.1", "derived",
                               "The calendar flags this week: %s (%s)."
                               % (", ".join(row["irregularity_markers"]),
                                  row["instructor_notes"] or row["assessments"]),
                               source_ref=derived["calendar_ref"])])
        else:
            emit("calendar_irregularity", "not_applicable", claims=[],
                 reason="The term calendar records no holiday, compression, exam day, one-meeting week, or break "
                        "affecting this meeting, so the conditional role is absent. Slot coverage is observed "
                        "per meeting, never filled in from the modal week.")

        # 11 carry_forward (advisory) ------------------------------------------------------------
        # The role's label is "What the NEXT MEETING needs", and the calendar is WEEK-granular. Both facts
        # are stated rather than one being made to stand for the other: the week's own remaining assessed
        # work (which is where the next meeting in THIS week appears, verbatim from the cell already read)
        # and the next week in the sequence. Describing the next WEEK under a label that promises the next
        # MEETING would be a mismatch a colleague notices, and inferring the next meeting's slot by parsing
        # that cell's prose would be the absorption this family refuses elsewhere.
        carry = []
        if row["assessments"]:
            carry.append(claim("carry.week_slots", "derived",
                               "Still assessed this week, as the calendar records it: %s. The calendar is "
                               "week-granular, so this is the week's own record and not a per-meeting "
                               "schedule." % row["assessments"], source_ref=derived["calendar_ref"]))
        if derived.get("next_week_row"):
            n = derived["next_week_row"]
            carry.append(claim("carry.next_week", "derived",
                               "Next in the term sequence is week %s, %s — %s. Structural adjacency only; "
                               "this makes no pedagogical claim about prerequisites."
                               % (n["week"], n["theme"], n["driving_question"]),
                               source_ref=derived["calendar_ref"]))
        if carry:
            emit("carry_forward", "satisfied", claims=carry)
        else:
            emit("carry_forward", "omitted_advisory", claims=[],
                 reason="the calendar records neither remaining assessed work for this week nor a following "
                        "week; the role is advisory and is dropped without a finding")

        # 12 fallback_example (mixed: selected + guide_suggestion; REQUIRED as PRESENCE) ----------
        fd = self._selected("fallback_depth")
        fallback_claims = []
        drafts = self._drafts_for(derived)
        alt = next((t for t in drafts if t["kind"] == "alternate_example"), None)
        if fd:
            fallback_claims.append(claim("fallback.depth", "selected",
                                         "Fallback depth for the term is `%s`." % fd, control_ref="fallback_depth"))
        if alt:
            fallback_claims.append(claim("fallback.example", "guide_suggestion", alt["text"],
                                         unverified=True, stands_beside_question="q.meeting_emphasis"))
            fallback_claims.append(claim("fallback.sketch", "guide_suggestion", alt["sketch"],
                                         unverified=True, stands_beside_question="q.meeting_emphasis"))
        fallback_claims.append(claim("fallback.reference", "selected" if fd else "derived",
                                     "Deeper practice stays BY REFERENCE: the guide names where fuller practice "
                                     "lives and never carries its contents, so the closed projection is not "
                                     "widened and an instructor-use practice bank stays on the far side of the "
                                     "boundary.",
                                     control_ref="fallback_depth" if fd else None,
                                     source_ref=None if fd else "policy:instructor_guide"))
        emit("fallback_example", "satisfied" if fallback_claims else "unsatisfied_unselected",
             claims=fallback_claims,
             reason=None if fallback_claims else "no fallback depth is selected and nothing could be drafted")

        # 13 guide_suggestion_support (advisory; last among the content roles) -------------------
        support = []
        for tpl in drafts:
            if tpl["kind"] == "alternate_example":
                continue                      # already carried by the fallback slot; never duplicated
            beside = ("q.named_confusion" if tpl["kind"] == "likely_misconception" else
                      "q.meeting_emphasis" if tpl["kind"] == "alternate_explanation" else None)
            support.append(claim("draft.%s" % tpl["id"], "guide_suggestion", tpl["text"],
                                 unverified=True if tpl["mathematical"] else None,
                                 stands_beside_question=beside))
        if support:
            emit("guide_suggestion_support", "satisfied", claims=support)
        else:
            emit("guide_suggestion_support", "omitted_advisory", claims=[],
                 reason="nothing in the drafting stock matched the observed shape of this meeting; the role is "
                        "advisory and a guide with no drafted support is complete")

        # 14 common_expectations (BY REFERENCE from the sealed syllabus) -------------------------
        common = [claim("common.%s" % c["id"], "common", "%s (*%s*)" % (c["text"], c["locator"]),
                        source_ref=c["source_ref"]) for c in derived["common"]]
        common.append(claim("common.precedence", "common",
                            "Where this guide and the sealed syllabus disagree, the syllabus is right and this "
                            "guide is stale.", source_ref=derived["syllabus_ref"]))
        emit("common_expectations", "satisfied", claims=common)

        # 15 register_legend / 16 provenance_and_limits ------------------------------------------
        # These two roles ARE the legend block and the limits block; the renderer emits their content AT
        # THEIR PROFILE POSITION rather than appending duplicate trailing blocks. They carry no atomic claims
        # of their own: neither says anything about the course, so there is nothing to attribute.
        emit("register_legend", "satisfied", claims=[])
        emit("provenance_and_limits", "satisfied", claims=[])

        # --- disclosures: represent BOTH positions, resolve NEITHER ---------------------------
        cw = ((self.control_selection.get("selection") or {}).get("teaching_controls") or {}).get("site_role", {}).get("conflicts_with")
        if cw:
            disclosures.append({
                "disclosure_id": "site_role_conflict",
                "control_ref": "site_role",
                "direction": "Recorded direction, carried as `selected` and therefore declinable: `site_role` "
                             "= `%s` for this term." % self._selected("site_role"),
                "source_position": "The sealed syllabus records the opposite: %s"
                                   % " ".join(str(cw.get("what_the_source_records", "")).split()),
                "resolution_note": ("Both positions are stated and NEITHER is resolved here. The direction is "
                                    "never filed as a course commitment, because a `common` claim is a "
                                    "sealed-syllabus commitment and filing a contradicting direction there "
                                    "would assert an amendment nobody made. Reconciling the two is a human act "
                                    "with exactly two honest outcomes."),
                "source_marker_still_present": derived.get("site_role_conflict_still_present"),
                "conflict_status": cw.get("status"),
            })

        provenance = [
            "This is a compact PRIVATE instructor guide for ONE meeting, assembled by a harness from a course "
            "that already exists. It certifies nothing: not that the meeting fits its time, not that this is a "
            "good way to teach it, not that anything on the linked page is statistically correct, and not that "
            "it is complete.",
            "It CONTAINS MACHINE-DRAFTED, UNREVIEWED CONTENT marked `draft`. Those claims were written by the "
            "harness, reviewed by nobody, and are endorsed by no one; where they assert anything mathematical "
            "they are additionally marked `unverified`.",
            "NO REVIEW EVENT WILL OCCUR INSIDE THE HARNESS. If nobody checks a drafted sketch, nobody has "
            "checked it.",
            "Unselected teaching controls are shown as empty slots with their open questions. They are not "
            "defaulted and are never filled from another meeting or week.",
            "If you received this: private teaching material naming a private-workspace path. Please keep it "
            "off the public site, out of the LMS, and away from students. Handing it on is a human decision, "
            "not something this run performed.",
        ]

        guide = {
            "schema_type": "instructor_meeting_guide",
            "guide_id": "instructor_meeting_guide:%s" % self.op_id,
            "granularity": "one_meeting",
            "presentation": self._presentation(),
            "profile_ref": pev.profile_id(profile),
            "profile_version": profile.get("version"),
            "control_selection_ref": self.spec["control_selection_ref"],
            "operation_ref": self.op_id,
            "meeting": {
                "course_ref": self.meeting.get("course_ref"),
                "course_title": self.meeting.get("course_title"),
                "section": self.meeting.get("section"),
                "term": self.meeting.get("term"),
                "week": wk,
                "week_dates": row["dates"],
                "weekday": self.meeting.get("weekday"),
                "weekday_label": weekday_label,
                "date": (date_info or {}).get("date", apx.ABSENT),
                "slot": self.meeting.get("slot"),
                "week_theme": row["theme"],
                "driving_question": row["driving_question"],
            },
            # The manifest paths this guide is permitted to NAME, declared from the projection rather than
            # asserted by the assembler. check:instructor_guide_output permits a private path inside a claim's
            # text ONLY when it is one of these, so the sanctioned by-path-role-and-status reference stays
            # legal while every other private path in the document remains a leak.
            "assessment_manifest_refs": list(projection.get("source_manifest_paths") or []),
            "register_legend": registers,
            "roles": roles,
            "open_questions": questions,
            "disclosures": disclosures,
            "provenance_and_limits": provenance,
            "non_claims": list(profile.get("non_claims") or []),
            "absent_derivations": derived["absent"],
        }
        return guide

    # ---- the WEEK packet ----------------------------------------------------------------------
    def _assemble_week(self, derived, projection):
        """Build the WEEKLY PACKET record: one week-overview role set plus one role set per scheduled meeting.

        The record is assembled to be READ BY A CHECKER FIRST and rendered second, exactly as the one-meeting
        record is. What differs is the DOCUMENT: attribution is not printed, unresolved control detail is not
        narrated, and the ordinary output carries teaching support instead. Everything suppressed from the page
        is carried here as `presentation: record_only` and reported — relocated, never deleted.
        """
        profile = self.profile
        pres = self._presentation()
        cue = pres.get("drafted_point_of_use_cue") or "Draft — check before teaching."
        registers = [{"register_id": r["register_id"], "display_label": r["display_label"],
                      "compact_label": r["compact_label"], "gloss": " ".join(str(r.get("gloss", "")).split())}
                     for r in (profile.get("registers") or []) if r["register_id"] != "mixed"]
        wk = int(self.meeting["week"])
        row = derived["week_row"]
        scopes = derived["meeting_scopes"]
        groups = derived["section_groups"]
        rhythm = derived["rhythm"]
        questions, disclosures, roles = [], [], []

        def claim(cid, register, text, **extra):
            c = {"claim_id": cid, "register": register, "text": " ".join(str(text).split())}
            c.update({k: v for k, v in extra.items() if v is not None})
            return c

        def draft(cid, text, mathematical=False, beside=None, **extra):
            """One drafted claim. A drafted claim asserting anything mathematical carries BOTH the record's
            `unverified` flag and the POINT-OF-USE cue that renders with it, because at body_marks `none` the
            flag alone would never reach the page."""
            extra = dict(extra)
            if mathematical:
                extra["unverified"] = True
                extra["point_of_use_cue"] = cue
            if beside:
                extra["stands_beside_question"] = beside
            return claim(cid, "guide_suggestion", text, **extra)

        def role_of(role_id):
            return next((r for r in (profile.get("roles") or []) if r.get("role_id") == role_id), None)

        def emit(role_id, scope, status, claims=None, reason=None, notes_space=None):
            pr = role_of(role_id)
            if pr is None:
                return
            # `scope` here is the scope INSTANCE this role was emitted for ("guide", or a meeting
            # scope_id like "wednesday"); `scope_kind` is the profile's declared KIND ("guide"|"meeting").
            # Both are recorded because the two axes are checked separately: the renderer and
            # check:instructor_guide_output group by instance, the materialization check compares kind.
            entry = {"role_id": role_id, "scope": scope, "scope_kind": pr.get("scope", "guide"),
                     "preferred_label": pr.get("preferred_label"),
                     "register": pr.get("register"), "order_index": pr.get("order_index"),
                     "applicability": pr.get("applicability"), "status": status}
            if pr.get("register") == "mixed":
                entry["contributing_registers"] = pr.get("contributing_registers")
                entry["child_claim_attribution"] = pr.get("child_claim_attribution")
            if pr.get("control_ref"):
                entry["control_ref"] = pr["control_ref"]
            # DECLARED ON THE PROFILE, never inferred from claim length. A heuristic that turned one role into
            # a list on Monday and a paragraph on Wednesday — because one calendar sentence happened to be
            # longer — produces three teaching pages a reader has to re-learn the shape of.
            if pr.get("render_as"):
                entry["render_as"] = pr["render_as"]
            if reason:
                entry["status_reason"] = " ".join(str(reason).split())
            if claims is not None:
                entry["claims"] = claims
            if notes_space is not None:
                entry["notes_space"] = notes_space
            roles.append(entry)

        def ask(control_id, scope_id, text):
            qid = "q.%s.%s" % (control_id, scope_id)
            questions.append({"question_id": qid, "control_ref": control_id, "meeting_scope": scope_id,
                              "question": " ".join(text.split()), "status": "open"})
            return qid

        # ============ page 1: the week overview ============================================
        ident = [claim("identity.course", "derived",
                       "%s — %s course version. Week %s of the term (%s)."
                       % (self.meeting.get("course_title"), self.meeting.get("term"), wk, row["dates"]),
                       source_ref="%s + %s" % (derived["syllabus_ref"], derived["calendar_ref"])),
                 claim("identity.theme", "derived",
                       "Theme: %s. The question the week is built around: %s"
                       % (row["theme"], row["driving_question"]), source_ref=derived["calendar_ref"]),
                 claim("identity.meetings", "derived",
                       "Meetings this week: %s." % ", ".join(s["preferred_label"] for s in scopes),
                       source_ref=derived["calendar_ref"])]
        emit("week_identity", "guide", "satisfied", claims=ident)

        goals = [claim("goal.%d" % (i + 1), "derived", g,
                       source_ref="%s (%s)" % (derived["page_ref"], derived.get("learning_goals_locator")))
                 for i, g in enumerate(derived["learning_goals"])]
        if goals:
            emit("learning_goals", "guide", "satisfied", claims=goals)
        else:
            emit("learning_goals", "guide", "not_applicable", claims=[],
                 reason="the week's public page states no end-of-week capability list in a form the bounded "
                        "extractor recognises; goals are reported absent rather than invented")

        mats = [claim("materials.page", "derived",
                      "Week page: `%s` — the written explanation this week is built on." % derived["page_ref"],
                      source_ref=derived["page_ref"]),
                claim("materials.sections", "derived",
                      "Sections on that page, in order: %s."
                      % "; ".join(h.get("observed_label", "") for h in derived["page_sections_in_order"][:12]),
                      source_ref=derived["page_ref"])]
        for i, cap in enumerate(derived.get("figure_captions") or []):
            mats.append(claim("materials.figure.%d" % (i + 1), "derived",
                              "Figure already on the page, ready to project: %s."
                              % cap.split(".")[0].strip(), source_ref=derived["page_ref"]))
        for i, ref in enumerate(derived.get("further_reading") or []):
            mats.append(claim("materials.reading.%d" % (i + 1), "derived",
                              "Second voice the page offers: %s" % ref,
                              source_ref="%s (%s)" % (derived["page_ref"], derived.get("further_reading_locator"))))
        # STATED ONCE, AT WEEK SCOPE. The course version's declared tooling does not change between Monday and
        # Friday, and repeating it on every teaching page spends three blocks saying one thing.
        for field, value in (derived.get("tooling") or {}).items():
            mats.append(claim("materials.tooling", "derived",
                              "Tooling the course version declares — %s: %s." % (field, value),
                              source_ref=derived["calendar_ref"]))
        emit("required_materials", "guide", "satisfied", claims=mats)

        # --- the closed projection, week scope ---------------------------------------------
        week_items = [p for p in (projection.get("projected") or []) if str(p.get("week")) == str(wk)]
        aclaims = []
        for p in week_items:
            owner = next((s for s in scopes if _artifact_belongs(p, s, rhythm)), None)
            aclaims.append(claim("assessment.%s" % p["assessment_ref"], "derived",
                                 "`%s` — %s%s. Recipe: `%s`.%s"
                                 % (p["assessment_ref"], str(p["assessment_type"]).replace("_", " "),
                                    " for the %s meeting" % owner["preferred_label"] if owner else "",
                                    p["manifest_path"],
                                    " Instructor-only companion material exists for it."
                                    if p["companion_exists"] is True else ""),
                                 source_ref=p["manifest_path"]))
        aclaims.append(claim("assessment.bind_not_absorb", "derived",
                             "Graded work is named by artifact, role, and where its recipe lives — no item "
                             "content, no marking material, no marks, and no dates. The packet states the "
                             "boundary nowhere on the page because the page carries nothing that crosses it.",
                             source_ref="policy:instructor_guide (closed projection)",
                             presentation="record_only"))
        # RELOCATED, NOT DELETED. An unavailable projected field is OMITTED from the page rather than
        # explained on it, and is carried here plus reported. Omitting is not estimating.
        for a in (projection.get("absent_fields") or []):
            aclaims.append(claim("assessment.absent.%s" % a["field"], "derived",
                                 "`%s` is ABSENT from the projection: %s" % (a["field"], a["reason"]),
                                 source_ref="closed assessment metadata projection",
                                 presentation="record_only"))
        emit("assessment_overview", "guide", "satisfied" if week_items else "not_applicable", claims=aclaims,
             reason=None if week_items else "the closed projection declares no graded artifact placed in this week")

        arc = []
        for s in scopes:
            sentence = rhythm.get(s["scope_id"])
            if sentence:
                arc.append(claim("arc.%s" % s["scope_id"], "derived", sentence,
                                 source_ref="%s (weekly rhythm)" % derived["calendar_ref"]))
        arc.append(claim("arc.week_assessment", "derived",
                         "The calendar records this week's assessed work as: %s."
                         % (row["assessments"] or "not stated"), source_ref=derived["calendar_ref"]))
        for cid, prose in (("class_time_stance", _STANCE_PROSE), ("interaction_model", _INTERACTION_PROSE)):
            value = self._selected(cid)
            if value and prose.get(value):
                arc.append(claim("arc.%s" % cid, "selected", prose[value], control_ref=cid))
        emit("instructional_arc", "guide", "satisfied", claims=arc)

        carry = []
        prev = derived.get("prev_week_row")
        if prev:
            carry.append(claim("carry.prev_week", "derived",
                               "Last week (week %s) was %s — %s"
                               % (prev["week"], prev["theme"], prev["driving_question"]),
                               source_ref=derived["calendar_ref"]))
            carry.append(draft("carry.continuity",
                               "Name out loud, early, which of last week's words this week reuses and which "
                               "are new. It costs a minute and heads off the “is this the same thing?” "
                               "question."))
        else:
            carry.append(draft("carry.continuity",
                               "This is the term's first substantive week in the calendar, so nothing is "
                               "carried in; state the vocabulary the week introduces explicitly."))
        emit("carried_forward", "guide", "satisfied", claims=carry)

        mis = [claim("misconception.%d" % (i + 1), "derived", m,
                     source_ref="%s (%s)" % (derived["page_ref"], derived.get("page_mistakes_locator")))
               for i, m in enumerate(derived.get("page_mistakes") or [])]
        mis.append(draft("misconception.draft",
                         "One more the page does not list: students often answer the comparison question with "
                         "a single group's number rather than with the gap between the groups. Ask for the "
                         "difference, in context, in one sentence.", mathematical=False))
        emit("week_misconceptions", "guide", "satisfied", claims=mis)

        prep = [draft("prep.page", "Have the week's page open, and the figures it already carries ready to "
                                   "project rather than redrawn on the board.")]
        if week_items:
            # The ids are backticked like every other literal the packet NAMES, which is also what gives the
            # renderer break opportunities inside them: an unbackticked id is one unbreakable box and pushed
            # the line past the measure.
            prep.append(draft("prep.assessments",
                              "Bring the week's graded artifacts in printed form: %s."
                              % ", ".join("`%s` (%s)" % (p["assessment_ref"],
                                                         str(p["assessment_type"]).replace("_", " "))
                                          for p in week_items)))
        prep.append(draft("prep.board", "Decide before class which numbers go on the board and in what order; "
                                        "the arithmetic is small and the ordering is what students copy."))
        prep.append(draft("prep.examples", "Work the anchor and fallback examples on this packet yourself "
                                           "first. They were generated, not checked."))
        emit("preparation_checklist", "guide", "satisfied", claims=prep)

        irr = []
        scope_labels = {s["scope_id"]: s.get("preferred_label") or s["scope_id"]
                        for s in (profile.get("meeting_scopes") or [])}
        for dsc in (derived.get("dropped_meeting_scopes") or []):
            irr.append(claim("irregularity.%s" % dsc["scope_id"], "derived",
                             "There is no %s meeting this week: %s"
                             % (scope_labels.get(dsc["scope_id"], dsc["scope_id"]), dsc["reason"]),
                             source_ref=derived["calendar_ref"]))
        if row["irregularity_markers"]:
            irr.append(claim("irregularity.markers", "derived",
                             "The calendar flags this week: %s (%s)."
                             % (", ".join(row["irregularity_markers"]),
                                row["instructor_notes"] or row["assessments"]),
                             source_ref=derived["calendar_ref"]))
        if irr:
            emit("calendar_irregularity", "guide", "satisfied", claims=irr)
        else:
            emit("calendar_irregularity", "guide", "not_applicable", claims=[],
                 reason="the term calendar records no holiday, compression, exam day, or break affecting this "
                        "week, and excludes none of its meetings; meeting coverage is observed per week and "
                        "never filled in from the modal week")

        # ============ pages 2+: one teaching page per scheduled meeting ====================
        no_fallback, used_mistakes, used_goals = [], [], []
        for idx, sc in enumerate(scopes):
            sid, label = sc["scope_id"], sc["preferred_label"]
            group = groups[idx] if idx < len(groups) else []
            group_labels = " ".join([s["label"] for s in group] +
                                    [x for s in group for x in s["subheadings"]]).lower()
            anchor = igw.anchor_section(group)
            stock = [t for t in _DRAFT_STOCK
                     if not t["shape_signal"] or any(sig in group_labels for sig in t["shape_signal"])]

            # --- warm-up ---------------------------------------------------------------
            warm = _WARMUP_STOCK.get(sid) or _WARMUP_STOCK.get("default")
            emit("meeting_warm_up", sid, "satisfied", claims=[
                draft("warmup.%s" % sid, "%s%s" % (warm, (" Point it at the page's “%s” section."
                                                          % anchor["label"]) if anchor else ""))])

            # --- what this meeting has to land -----------------------------------------
            goal_text = _best_match(derived["learning_goals"], group, used_goals)
            if goal_text:
                used_goals.append(goal_text)
            if self._selected("meeting_emphasis"):
                land = [claim("goal.%s" % sid, "selected", self._selected("meeting_emphasis"),
                              control_ref="meeting_emphasis")]
            else:
                qid = ask("meeting_emphasis", sid,
                          "What is the ONE move the %s meeting of week %s must land? It is meeting-scope, so "
                          "it cannot be carried forward from another meeting or week, and the harness may not "
                          "choose it. The packet offers a draft in its place and the draft selects nothing."
                          % (label, wk))
                land_text = ("If one thing lands, make it this: %s" % goal_text if goal_text else
                             "If one thing lands, make it that students can work with this meeting's "
                             "material rather than only recognise it.")
                land = [draft("goal.%s" % sid, land_text, beside=qid)]
            emit("meeting_teaching_goal", sid, "satisfied", claims=land)

            # --- the arc ----------------------------------------------------------------
            arc_claims = []
            if group:
                arc_claims.append(draft("arc.%s.sections" % sid,
                                        "Work the page front to back through %s (split proposed by this "
                                        "packet, not stated by the page)."
                                        % "; ".join("“%s”" % s["label"] for s in group)))
            arc_claims.append(draft("arc.%s.moves" % sid, _ARC_MOVES.get(sid) or _ARC_MOVES["default"]))
            emit("meeting_lesson_arc", sid, "satisfied", claims=arc_claims)

            # --- the anchor example -----------------------------------------------------
            anchor_claims = []
            if anchor:
                anchor_claims.append(draft("anchor.%s.choice" % sid,
                                           "Anchor: the page's “%s” section (this packet's choice; the "
                                           "material below is the page's own)." % anchor["label"]))
                prose = igw.section_prose(anchor, 2)
                if prose:
                    anchor_claims.append(claim("anchor.%s.prose" % sid, "derived", prose,
                                               source_ref="%s (%s)" % (derived["page_ref"], anchor["label"])))
                tables = igw.section_tables(anchor)
                if tables:
                    anchor_claims.append(claim("anchor.%s.table" % sid, "derived",
                                               "The page's own table for this example, to put on the board:",
                                               source_ref="%s (%s)" % (derived["page_ref"], anchor["label"]),
                                               display_table=tables[0]))
                bullets = igw.section_bullets(anchor, limit=3)
                for j, b in enumerate(bullets):
                    anchor_claims.append(claim("anchor.%s.point.%d" % (sid, j + 1), "derived", b,
                                               source_ref="%s (%s)" % (derived["page_ref"], anchor["label"])))
                emit("meeting_anchor_example", sid, "satisfied", claims=anchor_claims)
            else:
                emit("meeting_anchor_example", sid, "not_applicable", claims=[],
                     reason="the week's page carries no teaching section this packet's proposed split assigns "
                            "to this meeting, so no anchor is named rather than one being invented")

            # --- in scope today ---------------------------------------------------------
            scope_claims = []
            if self._selected("scope_boundary"):
                scope_claims.append(claim("scope.%s" % sid, "selected", self._selected("scope_boundary"),
                                          control_ref="scope_boundary"))
            else:
                qid = ask("scope_boundary", sid,
                          "What is in scope for the %s meeting of week %s, and which adjacent topic should be "
                          "left alone? Sequence says what has not been taught; it does not say which detour "
                          "tempts. The packet drafts one and selects nothing." % (label, wk))
                # The page's own boundary statement belongs to the MEETING whose material contains it. Printing
                # it on every page would put the same paragraph on three teaching pages and tell an instructor
                # nothing about the two it does not describe.
                bnd = igw.find_section(group, "boundary", "is the difference real")
                if bnd:
                    scope_claims.append(claim("scope.%s.page" % sid, "derived", igw.section_prose(bnd, 2),
                                              source_ref="%s (%s)" % (derived["page_ref"], bnd["label"])))
                    for j, item in enumerate(igw.section_bullets(bnd, limit=3)):
                        scope_claims.append(claim("scope.%s.page.%d" % (sid, j + 1), "derived", item,
                                                  source_ref="%s (%s)" % (derived["page_ref"], bnd["label"])))
                in_play = "; ".join("“%s”" % s["label"] for s in group) or "this meeting's material"
                scope_claims.append(draft("scope.%s.draft" % sid,
                                          "In play today: %s. Leave alone anything the page defers to a later "
                                          "week — say the week number out loud, so the class hears it is "
                                          "scheduled rather than skipped." % in_play,
                                          beside=qid))
            emit("meeting_scope_line", sid, "satisfied", claims=scope_claims)

            # --- questions to ask -------------------------------------------------------
            qs = _QUESTION_STOCK.get(sid) or _QUESTION_STOCK["default"]
            emit("meeting_questions_to_ask", sid, "satisfied",
                 claims=[draft("ask.%s.%d" % (sid, j + 1), q) for j, q in enumerate(qs)])

            # --- likely misconception ---------------------------------------------------
            mis_claims = []
            if self._selected("named_confusion"):
                mis_claims.append(claim("confusion.%s" % sid, "selected", self._selected("named_confusion"),
                                        control_ref="named_confusion"))
            else:
                qid = ask("named_confusion", sid,
                          "Which error are students likely to make in the %s meeting of week %s, and what is "
                          "the one-line correction? Which error is LIKELY is experience, not structure, so the "
                          "harness may not infer it. The packet drafts one and selects nothing." % (label, wk))
                page_mis = _best_match(derived.get("page_mistakes") or [], group, used_mistakes)
                if page_mis:
                    used_mistakes.append(page_mis)
                    mis_claims.append(claim("confusion.%s.page" % sid, "derived", page_mis,
                                            source_ref="%s (%s)" % (derived["page_ref"],
                                                                    derived.get("page_mistakes_locator"))))
                tpl = next((t for t in stock if t["kind"] == "likely_misconception"), None)
                if tpl:
                    mis_claims.append(draft("confusion.%s.draft" % sid, tpl["text"], beside=qid))
                elif not page_mis:
                    mis_claims.append(draft("confusion.%s.draft" % sid,
                                            "Watch for students answering with one group's number instead of "
                                            "the gap between the groups; ask for the difference, in context.",
                                            beside=qid))
            emit("meeting_misconception", sid, "satisfied", claims=mis_claims)

            # --- the meeting's own graded artifact --------------------------------------
            mine = [p for p in week_items if _artifact_belongs(p, sc, rhythm)]
            if mine:
                emit("meeting_assessment_reference", sid, "satisfied", claims=[
                    claim("meeting_assessment.%s" % p["assessment_ref"], "derived",
                          "`%s` (%s) belongs to this meeting. Recipe: `%s`.%s"
                          % (p["assessment_ref"], str(p["assessment_type"]).replace("_", " "),
                             p["manifest_path"],
                             " Instructor-only companion material exists for it."
                             if p["companion_exists"] is True else ""),
                          source_ref=p["manifest_path"]) for p in mine])
            else:
                emit("meeting_assessment_reference", sid, "not_applicable", claims=[],
                     reason="the closed projection declares no graded artifact for this meeting; none is "
                            "invented and none is borrowed from a sibling meeting")

            # --- the embedded fallback ---------------------------------------------------
            fb = []
            fd = self._selected("fallback_depth")
            if fd and _FALLBACK_PROSE.get(fd):
                fb.append(claim("fallback.%s.depth" % sid, "selected", _FALLBACK_PROSE[fd],
                                control_ref="fallback_depth"))
            alt = next((t for t in stock if t["kind"] == "alternate_example"), None)
            if alt:
                fb.append(draft("fallback.%s.example" % sid, alt["text"], mathematical=alt["mathematical"]))
                if alt.get("sketch"):
                    fb.append(draft("fallback.%s.sketch" % sid, alt["sketch"],
                                    mathematical=alt["mathematical"], heading="How it works out"))
            else:
                no_fallback.append(sid)
            emit("meeting_fallback_example", sid, "satisfied", claims=fb)

            # --- compression and extension ------------------------------------------------
            anchor_label = anchor["label"] if anchor else "this meeting's material"
            emit("meeting_compression_and_extension", sid, "satisfied", claims=[
                draft("flex.%s.short" % sid,
                      "Short on time: cut the second pass through “%s” rather than the sentence that states "
                      "the result in context — the sentence is what the week's graded work asks for, and an "
                      "example without it teaches arithmetic." % anchor_label),
                draft("flex.%s.long" % sid,
                      "Room is ahead: hand them the spare example below, or ask them to rewrite the “%s” "
                      "result as a sentence a non-statistician would accept." % anchor_label)])

            # --- optional software or data route -------------------------------------------
            # ADVISORY, AND OMITTED WHERE IT WOULD SAY NOTHING. The role earns a block only where the meeting's
            # own material carries a table or a figure there is actually a route to; on a meeting with neither,
            # a generic "no software needed" paragraph is a line an instructor reads three times and uses none.
            has_table = bool(anchor and igw.section_tables(anchor))
            has_figure = bool(anchor and any(ln.strip().startswith("![") for ln in anchor["lines"]))
            if has_table or has_figure:
                emit("meeting_software_or_data_route", sid, "satisfied", claims=[
                    draft("route.%s.draft" % sid,
                          "No software is needed. If a projector is available, put the page's own %s from “%s” "
                          "up rather than redrawing it; if it is not, the numbers are small enough to write "
                          "out by hand." % ("table" if has_table else "figure", anchor_label))])
            else:
                emit("meeting_software_or_data_route", sid, "omitted_advisory", claims=[],
                     reason="this meeting's own material carries neither a table nor a figure, so there is no "
                            "data or display route to offer; the role is advisory and is dropped rather than "
                            "filled with a generic line")

            # --- writable space ------------------------------------------------------------
            emit("instructor_notes_space", sid, "satisfied", claims=[], notes_space=6)

        # ============ the footer ============================================================
        emit("provenance_and_limits", "guide", "satisfied", claims=[])
        provenance = [
            "Instructor-use draft, generated from this course version's own materials. It carries unreviewed, "
            "machine-drafted teaching support: the examples, questions, misconceptions, and suggested arcs "
            "here were written by a generator and have been checked by nobody.",
            "No review event happens inside the generator. Work the worked examples yourself before teaching "
            "from them.",
        ]

        # --- disclosures: RECORDED and REPORTED, not narrated on the page --------------------
        cw = ((self.control_selection.get("selection") or {}).get("teaching_controls") or {}) \
            .get("site_role", {}).get("conflicts_with")
        if cw:
            disclosures.append({
                "disclosure_id": "site_role_conflict",
                "control_ref": "site_role",
                "presentation": "record_only",
                "direction": "Recorded direction, carried as `selected` and therefore declinable: `site_role` "
                             "= `%s` for this term." % self._selected("site_role"),
                "source_position": "The sealed syllabus records the opposite: %s"
                                   % " ".join(str(cw.get("what_the_source_records", "")).split()),
                "resolution_note": ("Both positions are recorded and NEITHER is resolved. This packet carries "
                                    "no body claim whose control_ref is `site_role` — it names the week's page "
                                    "as material the course version publishes and asserts nothing about what "
                                    "role the site plays for a term — so it is not AFFECTED by the direction "
                                    "and owes no on-page disclosure. Both positions are stated in the run "
                                    "report instead."),
                "source_marker_still_present": derived.get("site_role_conflict_still_present"),
                "conflict_status": cw.get("status"),
            })

        # THE RECORD'S ROLE ORDER IS SORTED, NOT ASSUMED FROM EMISSION ORDER. The footer is a guide-scope role
        # with the highest order_index and is naturally written last, after three meetings' worth of
        # meeting-scope roles — which reads correctly and sorts wrong. Sorting once here means the record's
        # order and the rendered order are the same fact rather than two independent ones that must agree.
        scope_rank = {"guide": 0}
        for i, s in enumerate(scopes):
            scope_rank[s["scope_id"]] = i + 1
        roles.sort(key=lambda r: (scope_rank.get(r.get("scope", "guide"), 99), r.get("order_index", 0),
                                  r.get("role_id", "")))

        guide = {
            "schema_type": "instructor_meeting_guide",
            "guide_id": "instructor_meeting_guide:%s" % self.op_id,
            "granularity": "one_week",
            "presentation": pres,
            "profile_ref": pev.profile_id(profile),
            "profile_version": profile.get("version"),
            "control_selection_ref": self.spec["control_selection_ref"],
            "operation_ref": self.op_id,
            "meeting": {
                "course_ref": self.meeting.get("course_ref"),
                "course_title": self.meeting.get("course_title"),
                "term": self.meeting.get("term"),
                "week": wk,
                "week_dates": row["dates"],
                "week_theme": row["theme"],
                "driving_question": row["driving_question"],
            },
            "meeting_scopes": [{"scope_id": s["scope_id"], "preferred_label": s["preferred_label"],
                                "order_index": s.get("order_index")} for s in scopes],
            "dropped_meeting_scopes": derived.get("dropped_meeting_scopes") or [],
            "assessment_manifest_refs": list(projection.get("source_manifest_paths") or []),
            "register_legend": registers,
            "roles": roles,
            "open_questions": questions,
            "disclosures": disclosures,
            "provenance_and_limits": provenance,
            "non_claims": list(profile.get("non_claims") or []),
            "absent_derivations": derived["absent"],
            "meetings_without_an_embedded_fallback": no_fallback,
        }
        return guide

    # ---- the two guards over what a guide PRINTS -----------------------------------------------
    @staticmethod
    def printed_texts(guide):
        """Everything the renderer will put on the page, labelled by where it comes from.

        Derived from the RECORD rather than from the rendered file, so the guard runs BEFORE anything is
        written. A claim marked `record_only` is excluded here for the same reason it is excluded from the
        page: it is kept, checked, and reported, and never printed.
        """
        out = []
        m = guide.get("meeting") or {}
        for key in ("course_title", "term", "week_dates", "week_theme", "driving_question"):
            if m.get(key):
                out.append(("the guide's %s" % key, m[key]))
        for s in (guide.get("meeting_scopes") or []):
            out.append(("a meeting label", s.get("preferred_label")))
        for role in (guide.get("roles") or []):
            out.append(("role %s label" % role.get("role_id"), role.get("preferred_label")))
            for c in (role.get("claims") or []):
                if c.get("presentation") == "record_only":
                    continue
                where = "claim %s" % c.get("claim_id")
                out.append((where, c.get("text")))
                if c.get("heading"):
                    out.append((where + " heading", c["heading"]))
                if c.get("point_of_use_cue"):
                    out.append((where + " cue", c["point_of_use_cue"]))
                for row in (c.get("display_table") or []):
                    for cell in row:
                        out.append((where + " table cell", cell))
        for i, line in enumerate(guide.get("provenance_and_limits") or []):
            out.append(("provenance line %d" % (i + 1), line))
        return out

    def _assert_section_neutral(self, guide):
        """A SECTION-NEUTRAL packet may name no section's operational facts. FAILS CLOSED.

        This is the mechanism, not the intention: a plausible, specific, wrong logistic reaching an instructor
        it does not belong to is this family's most concrete failure mode, and a stop-and-flag is the only
        honest response to it.
        """
        if not self.section_neutral:
            return True
        if (guide.get("meeting") or {}).get("section"):
            raise InstructorGuideError("SECTION LEAK: the guide record carries a `section` for a packet whose "
                                       "audience is %s" % SECTION_NEUTRAL_AUDIENCE)
        self._assert_no_derived_date(guide)
        problems = section_neutrality_problems(self.printed_texts(guide), self.forbidden_person_tokens())
        if problems:
            raise InstructorGuideError(
                "SECTION-NEUTRALITY VIOLATION in what the packet would PRINT — stop and flag, never an advisory "
                "finding, because a section fact in a document written for every section is specific, "
                "plausible, and wrong for most of its readers: %s" % "; ".join(sorted(set(problems))[:8]))
        return True

    @staticmethod
    def _assert_no_derived_date(guide):
        """A WEEK packet carries no DERIVED meeting date, and the absence is structural rather than scanned.

        The product correction removed date-derivation arithmetic from the ordinary output. The strong version
        of that is not "we do not print the number" but "we never computed one": the weekly derivation does not
        call `derive_meeting_date` at all, so there is no value to suppress and no later edit that can print
        one by accident. This asserts the structural fact — the record carries no meeting-level `date`,
        `weekday`, or `slot` — rather than pattern-matching prose, which would also have caught the term
        calendar's own holiday date and refused a course-version fact the packet should carry.
        """
        m = guide.get("meeting") or {}
        present = [k for k in ("date", "weekday", "slot") if m.get(k)]
        if guide.get("granularity") == "one_week" and present:
            raise InstructorGuideError(
                "a one_week record carries meeting-level %s — a week packet derives no meeting date and has no "
                "single weekday or slot; a value here is a one-meeting record's field arriving where the "
                "product correction removed it" % present)
        return True

    @staticmethod
    def _assert_disclosure_owed_is_disclosed(guide):
        """A disclosure may be kept off the page ONLY when the page carries nothing it disclosed about.

        SUPPRESSING A DISCLOSURE THE GUIDE OWES AND NOT OWING ONE ARE DIFFERENT ACTS, and only the second is
        permitted. So: a `record_only` disclosure naming a control must be matched by NO printed claim carrying
        that control, and a printed claim carrying a conflicted control must be matched by a disclosure that
        prints. Checked against the record before anything is rendered.
        """
        printed_controls = {c.get("control_ref") for role in (guide.get("roles") or [])
                            for c in (role.get("claims") or [])
                            if c.get("presentation") != "record_only" and c.get("control_ref")}
        for d in (guide.get("disclosures") or []):
            ref = d.get("control_ref")
            if not ref:
                continue
            if d.get("presentation") == "record_only" and ref in printed_controls:
                raise InstructorGuideError(
                    "DISCLOSURE SUPPRESSED: the guide prints a claim carrying the control %r while holding its "
                    "conflict disclosure off the page. A guide affected by a recorded direction must state BOTH "
                    "positions; keeping the disclosure in the record is legitimate only when the page carries "
                    "nothing the disclosure is about." % ref)
        return True

    # ---- inspection ---------------------------------------------------------------------------
    def inspect(self, run=None):
        run = run or self.run
        before = self.source_hashes()
        self.verify(run)
        derived = self.derive()
        projection = self.project_assessments()
        guide = self.assemble(derived, projection)

        leaks = pa.observation_private_leaks({k: v for k, v in guide.items() if k != "roles"})
        role_leaks = [h for r in guide["roles"] for h in pa.observation_private_leaks(
            {k: v for k, v in r.items() if k != "claims"})]
        claim_field_leaks = [h for r in guide["roles"] for c in (r.get("claims") or [])
                             for h in pa.observation_private_leaks({"text": c.get("text")})
                             if "private field name" in h]
        if leaks or role_leaks or claim_field_leaks:
            raise InstructorGuideError("BOUNDARY LEAK in the assembled guide — stop and flag, never an advisory "
                                       "finding: %s" % "; ".join(sorted(set(leaks + role_leaks + claim_field_leaks))))
        self._assert_section_neutral(guide)
        self._assert_disclosure_owed_is_disclosed(guide)

        wb.stage_artifact(run, os.path.join(self.root, self.spec_path), self.artifact_ref)
        base_hash = wb.artifact_hash(run, self.artifact_ref)

        led, ws = wb.load_ledger(run), wb.load_workspace(run)
        for q in guide["open_questions"]:
            # The finding id carries the QUESTION id, not the bare control id: a week packet raises the same
            # meeting-scope control once per meeting, and collapsing three open teaching decisions into one
            # finding would report two of them as answered.
            fid = "finding:%s:%s" % (TOOL_FAMILY, q["question_id"].replace("q.", "", 1))
            wb.create_finding(led, fid, self.artifact_ref, base_hash, TOOL_FAMILY, "interpretive",
                              "A meeting-scope teaching control (`%s`%s) is UNSELECTED. It is not defaulted, "
                              "not carried forward from a sibling meeting or week, and not satisfied, closed, "
                              "or suppressed by any drafted content the guide offers beside it."
                              % (q["control_ref"],
                                 " for the %s meeting" % q["meeting_scope"] if q.get("meeting_scope") else ""),
                              "reviewer", "high", "open")
            wb.ask_question(ws, led, fid, q["question_id"], q["question"], self.date)

        for sid in (guide.get("meetings_without_an_embedded_fallback") or []):
            # The selected fallback depth obliges an EMBEDDED example per meeting page. When the drafting stock
            # matches nothing the meeting's material is shaped like, the honest outcome is a recorded gap — not
            # a generic example pasted in to make the slot look full.
            fid = "finding:%s:no_embedded_fallback:%s" % (TOOL_FAMILY, sid)
            wb.create_finding(led, fid, self.artifact_ref, base_hash, TOOL_FAMILY, "mechanical",
                              "The selected fallback depth asks for an EMBEDDED spare example on every meeting "
                              "page, and nothing in the drafting stock matched the observed shape of the %s "
                              "meeting's material. The slot carries the reference but no embedded example, and "
                              "no unrelated example was substituted to fill it." % sid,
                              "reviewer", "medium", "open")

        if guide["disclosures"]:
            fid = "finding:%s:site_role_conflict" % TOOL_FAMILY
            d = guide["disclosures"][0]
            wb.create_finding(led, fid, self.artifact_ref, base_hash, TOOL_FAMILY, "human_reserved",
                              "A recorded direction contradicts the sealed syllabus and the guide discloses "
                              "BOTH positions without resolving either. Source marker still present in the "
                              "sealed syllabus: %s. Recorded conflict status: %s."
                              % (d.get("source_marker_still_present"), d.get("conflict_status")),
                              "human_reserved", "high", "open")
            if not d.get("source_marker_still_present"):
                wb.transition_finding(led, fid, "deferred",
                                      reason="the sealed syllabus no longer carries the recorded marker; the "
                                             "conflict record may be stale and a human must re-read it")

        for a in guide["absent_derivations"]:
            fid = "finding:%s:absent:%s" % (TOOL_FAMILY, a["id"])
            wb.create_finding(led, fid, self.artifact_ref, base_hash, TOOL_FAMILY, "mechanical",
                              "A derived element is reported ABSENT rather than estimated: %s" % a["reason"],
                              "reviewer", "medium", "open")
            wb.transition_finding(led, fid, "routed",
                                  reason="absence is data; making the source declare it is an upstream change, "
                                         "never something a guide may work around by parsing prose")

        fid = "finding:%s:handover_human_reserved" % TOOL_FAMILY
        wb.create_finding(led, fid, self.artifact_ref, base_hash, TOOL_FAMILY, "human_reserved",
                          "The guide is PREPARED. Whether it is handed to a colleague, and to whom, is an "
                          "outward-facing human act under control:release_human_authority that no clean check, "
                          "complete profile, or recorded selection advances. The guide additionally contains "
                          "machine-drafted, unreviewed content, which raises the stakes of that decision rather "
                          "than being covered by it.",
                          "human_reserved", "high", "open")
        wb.transition_finding(led, fid, "routed", reason="routed to the human who decides on sharing")

        wb.dump_yaml(projection, wb.sp(run, PROJECTION_RECORD))
        wb.dump_yaml(guide, wb.sp(run, GUIDE_RECORD))
        ws["current_focus"] = "guide assembled and attributed; review render pending"
        wb.finalize_corpus_inspection(run, {self.artifact_ref: base_hash}, led, ws, self.date)
        self._assert_sources_untouched(before, "inspect")
        wb.append_session(run, "inspect", "derived, projected, attributed, assembled; both source roots "
                                          "re-verified byte-unchanged", self.date)
        self.guide, self.projection, self.derived = guide, projection, derived
        return guide

    # ---- prepare (render) ---------------------------------------------------------------------
    def preview(self, run=None, fids=None):
        """PREPARE: render the checked guide record. Writes ONLY into the run directory.

        Returns (guide_descriptor, rendered_markdown) — a 2-tuple, matching the operator surface's unpacking.
        """
        run = run or self.run
        before = self.source_hashes()
        if not hasattr(self, "guide"):
            self.verify(run)
            self.guide = wb.load_yaml(wb.sp(run, GUIDE_RECORD))
        markdown = igr.render_markdown(self.guide)
        wb.write_text(wb.sp(run, GUIDE_MARKDOWN), markdown)

        pdf, evidence = igr.render_review_pdf(self.guide, wb.sp(run, "render"))
        extent = igr.extent_evidence(self.guide, evidence, self.profile)
        extent["pdf_ref"] = _rel(run, pdf)
        extent["markdown_ref"] = GUIDE_MARKDOWN
        wb.dump_yaml(extent, wb.sp(run, RENDER_EVIDENCE))

        self.guide["rendered"] = extent
        wb.dump_yaml(self.guide, wb.sp(run, GUIDE_RECORD))
        self._save_profile_application(run)
        self._assert_sources_untouched(before, "preview")
        wb.append_session(run, "preview", "private review render (Markdown + PDF, %s page(s)) plus resolver-pinned "
                                          "profile-application evidence into the run directory; both source roots "
                                          "re-verified byte-unchanged"
                          % evidence.get("n_pages"), self.date)
        return {"guide_ref": self.guide["guide_id"], "pages": evidence.get("n_pages"),
                "markdown": GUIDE_MARKDOWN, "pdf": extent["pdf_ref"],
                "profile_application": PROFILE_APPLICATION_RECORD}, markdown

    # ---- the verbs this operation does NOT have -----------------------------------------------
    def _refuse_write(self, verb):
        raise InstructorGuideError(
            "%s is REFUSED: an Instructor Guide Prepare operation has no course-write path at all. It builds no "
            "change batch, computes no preview digest over a course path, and holds no write-authorization "
            "grant, so there is nothing to %s. Repairing anything this run finds, or placing this guide "
            "anywhere outside the run directory, is a SEPARATE and separately-authorized act; committing, "
            "publishing, deploying, and any LMS action are human-reserved (control:release_human_authority)."
            % (verb, verb))

    def approve(self, run=None, decision_maker=None, response=None, answer_text=None):
        self._refuse_write("approve")

    def apply(self, run=None):
        self._refuse_write("apply")

    def rollback(self, run=None):
        self._refuse_write("rollback")

    def run_recheck(self, run=None):
        self._refuse_write("recheck-with-write")

    # ---- traces + report ----------------------------------------------------------------------
    def _check_entry(self, check_id, fn, artifacts, ran_note, clean_note):
        """INVOKE a check and trace its REAL verdict. Path existence is not checker execution, so
        `passed_automated` is returned on exactly one path: the checker ran and returned no error."""
        try:
            errs = fn()
        except Exception as e:                                       # noqa: BLE001 — report, never claim a pass
            return {"check_id": check_id, "input_artifacts": artifacts, "gate_status": "evidence_missing",
                    "note": "%s could NOT be run (%s); this run establishes nothing through it"
                            % (check_id, str(e).splitlines()[0])}
        if errs:
            return {"check_id": check_id, "input_artifacts": artifacts, "gate_status": "warning",
                    "note": "%s WAS RUN and reported %d problem(s): %s" % (check_id, len(errs), "; ".join(errs[:6]))}
        return {"check_id": check_id, "input_artifacts": artifacts, "gate_status": "passed_automated",
                "note": clean_note or ran_note}

    def _trace_entries(self, run):
        import check_instructor_guide_projection as igproj
        import check_instructor_guide_output as igout
        return [
            self._check_entry(PROFILE_CHECK_ID,
                              lambda: igprof.validate(os.path.join(self.root, self.tp_path)),
                              [self.tp_path], "", "the pinned profile is structurally valid, authority-safe, "
                                                  "and ACTIVE under a signed human selection"),
            self._check_entry(SELECTION_CHECK_ID,
                              lambda: igsel.validate(os.path.join(self.root, self.spec["control_selection_ref"])),
                              [self.spec["control_selection_ref"]], "",
                              "the signed control selection binds this profile id AND its exact version, "
                              "two-way, and is signed by a named human"),
            self._check_entry(PROJECTION_CHECK_ID,
                              lambda: igproj.validate(wb.sp(run, PROJECTION_RECORD)),
                              [PROJECTION_RECORD], "",
                              "the assessment projection carries EXACTLY the closed nine-field set, scalars "
                              "only, with no private field name and no unprojected content"),
            # The clean note states what was ACTUALLY asserted, which differs by presentation mode. A note
            # describing a legend that is not printed, on a run that printed none, is a green check reporting
            # a check it did not run.
            self._check_entry(OUTPUT_CHECK_ID,
                              lambda: igout.validate(wb.sp(run, GUIDE_RECORD),
                                                     markdown_path=wb.sp(run, GUIDE_MARKDOWN)),
                              [GUIDE_RECORD, GUIDE_MARKDOWN], "",
                              ("every atomic claim in the produced packet carries exactly one register IN THE "
                               "RECORD and mixed roles mark their child claims; the rendered packet prints no "
                               "register mark, no display label and no legend, every body claim appears, no "
                               "record_only claim does, and every drafted mathematical claim carries its "
                               "point-of-use cue")
                              if self._presentation().get("body_marks") == "none" else
                              ("every atomic claim in the produced guide carries exactly one register; mixed "
                               "roles mark their child claims; the legend prints once; every section-variable "
                               "slot is present and empty")),
            self._check_entry(PROFILE_APPLICATION_CHECK_ID,
                              lambda: self._profile_application_errors(
                                  run, wb.load_yaml(wb.sp(run, PROFILE_APPLICATION_RECORD))),
                              [wb.RESOLVED_RUN_PLAN, GUIDE_RECORD, GUIDE_MARKDOWN, RENDER_EVIDENCE,
                               PROFILE_APPLICATION_RECORD], "",
                              "the resolver-selected Instructor Guide profile is pinned by id, version, canonical "
                              "path, and digest; its artifact-shape fields are recorded with the private outputs "
                              "they materially shaped, while controls, authority, boundaries, and the closed "
                              "assessment projection remain outside layout customization"),
        ]

    def _save_traces(self, run):
        entries = self._trace_entries(run)
        wb.save_check_result_trace(run, wb.build_check_result_trace(
            entries, "Instructor Guide PREPARE: one private guide assembled and review-rendered into the run "
                     "directory; no course file written, no change batch, nothing applied"))
        decisions = [
            {"decision_id": "instructor_guide_handover_%s" % self.op_id,
             "decision_type": "release_human_authority",
             "prepared_evidence": ("one prepared private meeting guide, carrying machine-drafted unreviewed "
                                   "content; whether it is shared, and with whom, is outward-facing"),
             "status": "ready_for_human_review", "verdict_authority": "human_reserved"},
            {"decision_id": self.activation.get("decision_id"),
             "decision_type": "instructor_guide_control_selection",
             "prepared_evidence": "the signed human teaching/presentation selection that grounded the profile",
             "status": "passed_by_human", "decision_maker": self.activation.get("decision_maker")},
        ]
        if self.guide.get("disclosures"):
            decisions.append({
                "decision_id": "site_role_vs_sealed_syllabus_%s" % self.op_id,
                "decision_type": "boundary_or_authority_conflict",
                "prepared_evidence": ("a recorded direction and the sealed syllabus disagree; BOTH positions "
                                      "are disclosed in the guide and NEITHER is resolved by this run"),
                "status": "ready_for_human_review", "verdict_authority": "human_reserved"})
        wb.save_human_decision_trace(run, wb.build_human_decision_trace(
            decisions, "automation PREPARES a guide; teaching, correctness, the syllabus conflict, and the "
                       "decision to hand it over are human-reserved"))
        return entries

    # ---- the evidence a report is built from ---------------------------------------------------
    def attribution_counts(self):
        """How many atomic claims each register carries, and how many are held back from the page.

        REPORTED BECAUSE THE PAGE NO LONGER SHOWS IT. At `body_marks: none` a reader cannot see attribution in
        the document, so the run report is where the totals are checkable — and a count is the cheapest way to
        notice a run in which, say, every drafted claim quietly became derived.
        """
        counts, body, record_only, unverified, beside = {}, 0, [], 0, 0
        for role in (self.guide.get("roles") or []):
            for c in (role.get("claims") or []):
                counts[c.get("register")] = counts.get(c.get("register"), 0) + 1
                if c.get("presentation") == "record_only":
                    record_only.append(c.get("claim_id"))
                else:
                    body += 1
                if c.get("unverified"):
                    unverified += 1
                if c.get("stands_beside_question"):
                    beside += 1
        return {"by_register": counts, "total": sum(counts.values()), "printed": body,
                "record_only": record_only, "unverified": unverified, "standing_beside_a_question": beside}

    def _kept_out_of_the_instructor_copy(self):
        """Every detail this run RELOCATED rather than deleted, named so a reader can find it.

        The product correction moved governance detail off the page. That is only honest if the detail is
        somewhere: this list is the somewhere, and the report is where a reader is told it exists.
        """
        out = []
        for role in (self.guide.get("roles") or []):
            for c in (role.get("claims") or []):
                if c.get("presentation") == "record_only":
                    out.append("`%s` — %s" % (c.get("claim_id"), " ".join(str(c.get("text"))[:150].split())))
        for d in (self.guide.get("disclosures") or []):
            if d.get("presentation") == "record_only":
                out.append("`%s` — %s %s" % (d.get("disclosure_id"), d.get("direction"), d.get("source_position")))
        return out

    def report(self, run=None):
        run = run or self.run
        # A report is assembled from DURABLE STATE, so a separate process must be able to produce it without
        # having run the inspection in memory. Everything it needs is reconstructed from disk.
        if not hasattr(self, "guide"):
            self.verify(run)
            self.guide = wb.load_yaml(wb.sp(run, GUIDE_RECORD))
        if not hasattr(self, "projection"):
            self.projection = wb.load_yaml(wb.sp(run, PROJECTION_RECORD))
        if self.guide.get("granularity") == "one_week":
            return self._report_week(run)
        entries = self._save_traces(run)
        led, ws = wb.load_ledger(run), wb.load_workspace(run)
        extent = self.guide.get("rendered") or {}
        unsat = [r for r in self.guide["roles"] if r["status"] == "unsatisfied_unselected"]

        gates = "\n".join("- `%s`: **%s** — %s" % (e["check_id"], e["gate_status"], e["note"]) for e in entries)
        gates += ("\n- `control:release_human_authority`: **ready_for_human_review** — the guide is prepared; "
                  "handing it over is human-reserved and this run did not do it.")

        sections = {
            "Run identity": (
                "- operation: `%s` (entry_type `%s`, PROOF-NEUTRAL — no proof_pilot, no fourth proof)\n"
                "- runbook: `%s` — purpose polish, lane **authoring**, authorization **produce_private**, "
                "target_surface **private**\n- profile: `%s` @ %s, ACTIVE under the signed selection `%s` "
                "(%s, %s)\n- meeting: %s, %s, week %s (%s), %s\n- public root: `%s` (git HEAD `%s`)\n"
                "- private root: `%s` (NOT version-controlled)"
                % (self.op_id, ENTRY_TYPE, self.plan["runbook"]["ref"], self.guide["profile_ref"],
                   self.guide["profile_version"], self.spec["control_selection_ref"],
                   self.activation.get("decision_maker"), self.activation.get("date"),
                   self.meeting.get("course_title"), self.meeting.get("term"), self.meeting.get("week"),
                   self.guide["meeting"]["week_dates"], self.guide["meeting"]["weekday_label"],
                   self.public_root, (self._head_at_open or "unavailable")[:12], self.private_root)),
            "Changed files": (
                "**No course file was changed, in either repository.** Both declared artifact roots were hashed "
                "before the first read and re-verified after inspection AND after the render; the public "
                "repository's git HEAD was re-checked and had not moved.\n\n"
                "Written, all inside this run directory under `_state/` and nowhere else:\n"
                "- `%s` — the assembled guide record (contract:instructor_meeting_guide)\n"
                "- `%s` — the closed assessment metadata projection\n- `%s` — the rendered guide\n"
                "- `%s` — the private review PDF (%s page(s))\n- the ordinary workspace, ledger, baseline, "
                "traces, and this report\n\n"
                "**Nothing was applied, committed, published, deployed, or sent to an LMS.** No change batch "
                "was assembled and no write-authorization grant exists, so there was nothing an apply could "
                "have applied."
                % (GUIDE_RECORD, PROJECTION_RECORD, GUIDE_MARKDOWN, extent.get("pdf_ref"),
                   extent.get("measured_pages"))),
            "Unresolved issues": (
                "- **%d required role(s) UNSATISFIED because their teaching control is unselected**: %s. Each "
                "is shown as an empty slot with an open targeted question. None was defaulted, carried forward "
                "from a sibling meeting or week, or satisfied by drafted content.\n"
                "- **%d open targeted question(s)**, all still open: %s\n"
                "- Machine-drafted `guide_suggestion` content is present, marked `draft` and (where it asserts "
                "anything mathematical) `unverified`. It is endorsed by nobody and satisfies nothing.\n"
                "- Projected fields reported ABSENT rather than estimated: %s"
                % (len(unsat), ", ".join("`%s`" % r["role_id"] for r in unsat) or "none",
                   len(self.guide["open_questions"]),
                   "; ".join(q["question_id"] for q in self.guide["open_questions"]) or "none",
                   ", ".join("`%s`" % a["field"] for a in (self.projection.get("absent_fields") or [])) or "none")),
            "Warnings": (
                "- The rendered extent is **%s page(s)** against the profile's preferred target (%s). This is "
                "REPORTED AS EVIDENCE and gates nothing: the target is a preference, no guide is rejected for "
                "exceeding it, and no finding is raised for extent or for a source line count.\n"
                "- The active profile's background prose still says \"nothing in this repository renders "
                "anything\". That sentence is now STALE. It is disclosed rather than silently corrected, "
                "because bumping the profile's version would invalidate the signed selection bound to it and "
                "deactivate the profile; re-signing is a human act. Every substantive rule the profile states "
                "is unaffected and was honoured.\n"
                "- The review PDF is not byte-reproducible (the compile embeds a timestamp). The measured page "
                "count is the evidence; the file is not treated as a committed fixture."
                % (extent.get("measured_pages"), extent.get("preferred_rendered_target"))),
            "Gates": gates,
            "Human-reserved decisions": (
                "- **Whether to hand this guide to anyone, and to whom** — outward-facing, under "
                "`control:release_human_authority`. Not advanced by this run. The presence of unreviewed "
                "drafted content raises the stakes of that decision rather than being covered by it.\n"
                "- **Whether to teach this way** — every selected control is a colleague's professional "
                "judgment; no check scores it.\n"
                "- **The site-role conflict** — a recorded direction and the sealed syllabus disagree. The "
                "guide discloses BOTH and this run resolves NEITHER; the two honest outcomes (amend and "
                "re-seal, or change the direction) are both human.\n"
                "- **The correctness** of anything on the linked page, of any assessment named, and of every "
                "machine-drafted claim. Nothing here verifies them, and no review event occurs inside the "
                "harness.\n"
                "- **A structured home for assessment pacing** — `declared_minutes` and `declared_band` stay "
                "ABSENT because the manifest declares neither; lifting a number out of prose is refused.\n"
                "- **Amending the profile's stale rendering prose, and re-signing the selection** — staged for "
                "a human; not performed here."),
        }
        text = wb.assemble_run_report("Instructor Guide PREPARE — %s" % self.op_id, sections)
        wb.save_run_report(run, text)
        ws["run_report_refs"] = sorted(set((ws.get("run_report_refs") or []) + [wb.RUN_REPORT]))
        wb.save_workspace(run, ws)
        wb.append_session(run, "report", "six-section run report assembled from durable state", self.date)
        _ = led
        return text

    # ---- the WEEK packet's run report ----------------------------------------------------------
    # WHAT WAS TAKEN OFF THE PAGE, LISTED ONCE. The product correction removed a specific set of things from
    # the ordinary output; a report that did not say which would leave a reader unable to tell a deliberate
    # removal from a generator that stopped emitting something.
    REMOVED_FROM_THE_ORDINARY_OUTPUT = (
        ("per-statement register labels",
         "every claim still carries exactly one register in `instructor_meeting_guide.yml`, and "
         "check:instructor_guide_output enforces totality and exclusivity there"),
        ("the register legend and its five entries",
         "the full legend is in the guide record's `register_legend`"),
        ("unselected-control explanations and empty slots",
         "each unselected meeting-scope control raises an OPEN targeted question in the findings ledger and is "
         "listed under Unresolved issues below; the packet drafts teaching support in its place and the draft "
         "closes nothing"),
        ("date-derivation arithmetic and per-meeting dates",
         "no meeting date is derived at all at this granularity, so there is no suppressed value; the week's "
         "own date span is a term fact every section shares and is kept"),
        ("AP schema and absent-field commentary",
         "the absent projected fields are carried as `record_only` claims and named under Unresolved issues"),
        ("syllabus-conflict analysis",
         "the site_role conflict is carried in the guide record's `disclosures` and both positions are stated "
         "under Unresolved issues; the packet carries no claim the conflict is about, so it owes none on the "
         "page, and the assembler fails closed if it ever does"),
        ("section-specific fill-in fields",
         "there are none to relocate: the section-neutral audience forbids the block outright, and unnamed "
         "writable notes space is on every teaching page instead"),
        ("general calculator, AI, grading, and make-up policy",
         "no `common` claim is carried at this profile; the sealed syllabus remains authoritative and is "
         "unchanged"),
        ("multi-paragraph machine-draft and handling disclaimers",
         "one restrained two-sentence footer carries the machine-drafted disclosure and the no-review-event "
         "statement, plus a point-of-use cue on every drafted claim that asserts anything mathematical"),
    )

    HANDBOOK_ENTRIES_NEEDING_REVIEW = (
        ("handbook/behaviors/instructor-guide-prepare.md",
         "describes a ONE-MEETING compact guide with printed register marks and a legend. Still true of the "
         "meeting profile; incomplete for the weekly packet, which is now the ordinary output profile."),
        ("handbook/reference/handbook.entries.yml (BEH-instructor-guide-prepare)",
         "its one_line, source list, and locators predate the weekly profile, the weekly assembler "
         "(`scripts/_ig_week.py`), and the two presentation modes."),
        ("docs/instructor-guide-model.md",
         "sections on granularity, audience, and the rendered legend describe the one-meeting instance as the "
         "only instance."),
    )

    def _report_week(self, run):
        entries = self._save_traces(run)
        guide, extent = self.guide, (self.guide.get("rendered") or {})
        counts = self.attribution_counts()
        scopes = [s["preferred_label"] for s in (guide.get("meeting_scopes") or [])]
        dropped = guide.get("dropped_meeting_scopes") or []
        refs = [p for p in (self.projection.get("projected") or [])]
        pres = guide.get("presentation") or {}

        gates = "\n".join("- `%s`: **%s** — %s" % (e["check_id"], e["gate_status"], e["note"]) for e in entries)
        gates += (
            "\n- `guard:section_neutrality`: **passed_automated** — every claim the packet PRINTS was scanned "
            "before anything was rendered against the section-logistics lexicon (section number, office hours, "
            "LMS shell, room, clock time, ISO date, due date) and against the declared person tokens %s; a hit "
            "fails the run closed rather than raising a finding. A term-calendar date such as a holiday is NOT "
            "a section fact and is permitted; what the correction removed is DERIVED dates, and that is "
            "enforced structurally instead — the record carries no meeting-level date, weekday, or slot.\n"
            "- `guard:disclosure_owed`: **passed_automated** — a `record_only` disclosure is legitimate only "
            "while the page carries no claim naming its control; the assembler refuses to render one that does."
            "\n- **Attribution retained internally** (not printed, and therefore reported here): %d atomic "
            "claims — %s. %d printed, %d held as `record_only`, %d marked `unverified` and carrying a "
            "point-of-use cue, %d standing beside an open question.\n"
            "- `control:release_human_authority`: **ready_for_human_review** — the packet is prepared; handing "
            "it to anyone is human-reserved and this run did not do it."
            % (self.forbidden_person_tokens(), counts["total"],
               ", ".join("%s %d" % (k, v) for k, v in sorted(counts["by_register"].items())),
               counts["printed"], len(counts["record_only"]), counts["unverified"],
               counts["standing_beside_a_question"]))

        removed = "\n".join("- **%s** — REMOVED from the packet; %s." % (what, where)
                            for what, where in self.REMOVED_FROM_THE_ORDINARY_OUTPUT)
        handbook = "\n".join("- `%s` — %s" % (path, why) for path, why in self.HANDBOOK_ENTRIES_NEEDING_REVIEW)
        kept_out = "\n".join("  - %s" % x for x in self._kept_out_of_the_instructor_copy())

        sections = {
            "Run identity": (
                "- operation: `%s` (entry_type `%s`, PROOF-NEUTRAL — no proof_pilot, no fourth proof)\n"
                "- runbook: `%s` — purpose polish, lane **authoring**, authorization **produce_private**, "
                "target_surface **private**\n"
                "- profile: `%s` @ **%s** (NEW), ACTIVE under the signed selection `%s` @ decision date "
                "**%s** (%s)\n"
                "- superseded as the ordinary output profile: `%s` @ 0.3.0 — RETAINED, still active under its "
                "own signed selection, and its first real run is retained unmodified as historical evidence\n"
                "- granularity **one_week**, audience **%s**, register legend **%s**, body marks **%s**\n"
                "- subject: %s, %s, week %s (%s) — %s\n"
                "- meetings covered: %s%s\n"
                "- public root: `%s` (git HEAD `%s`)\n- private root: `%s` (NOT version-controlled)"
                % (self.op_id, ENTRY_TYPE, self.plan["runbook"]["ref"], guide["profile_ref"],
                   guide["profile_version"], self.spec["control_selection_ref"],
                   self.activation.get("date"), self.activation.get("decision_maker"),
                   "template_profile:instructor_guide_compact_meeting_notes",
                   pres.get("audience"), pres.get("register_legend"), pres.get("body_marks"),
                   self.meeting.get("course_title"), self.meeting.get("term"), self.meeting.get("week"),
                   guide["meeting"]["week_dates"], guide["meeting"]["week_theme"], ", ".join(scopes),
                   "" if not dropped else "; DROPPED by the week's own calendar row: %s"
                   % "; ".join("%s (%s)" % (d["scope_id"], d["reason"]) for d in dropped),
                   self.public_root, (self._head_at_open or "unavailable")[:12], self.private_root)),
            "Changed files": (
                "**No course file was changed, in either repository.** Both declared artifact roots were hashed "
                "before the first read and re-verified after inspection AND after the render; the public "
                "repository's git HEAD was re-checked and had not moved. The private workspace is not a git "
                "repository, so that hash map is the only safety net it has, and an APPEARED file fails the run "
                "exactly like a changed one.\n\n"
                "Written, all inside this run directory under `_state/` and nowhere else:\n"
                "- `%s` — the assembled guide record (contract:instructor_meeting_guide v0.2.0)\n"
                "- `%s` — the closed assessment metadata projection\n"
                "- `%s` — the rendered packet (Markdown)\n"
                "- `%s` — the private review PDF, **%s page(s)**\n"
                "- the ordinary workspace, ledger, baseline, traces, and this report\n\n"
                "**Nothing was applied, committed, published, deployed, sent to a colleague, or sent to an "
                "LMS.** No change batch was assembled and no write-authorization grant exists, so there was "
                "nothing an apply could have applied."
                % (GUIDE_RECORD, PROJECTION_RECORD, GUIDE_MARKDOWN, extent.get("pdf_ref"),
                   extent.get("measured_pages"))),
            "Unresolved issues": (
                "- **%d open targeted question(s), all still OPEN and none narrated in the packet**: %s. Each "
                "is a meeting-scope teaching control (`meeting_emphasis`, `named_confusion`, `scope_boundary`) "
                "that no human has selected for these meetings. The packet DRAFTS teaching support in their "
                "place; a draft closes nothing, answers nothing, and becomes nobody's selection by being used.\n"
                "- **The `site_role` conflict is unresolved in both directions.** Recorded direction: "
                "`site_role` = `%s` for this term. The sealed syllabus records the opposite, and the run "
                "re-confirmed the syllabus still carries the marker the conflict record quotes: **%s**. Two "
                "honest outcomes, both human: amend and re-seal the syllabus, or change the direction.\n"
                "- **Projected fields ABSENT and therefore OMITTED from the packet rather than explained on "
                "it**: %s. Omitting is not estimating: no number is lifted out of manifest prose, and making "
                "these obtainable is an upstream change to the manifest schema.\n"
                "- **Meetings with no embedded fallback example**: %s. The selected fallback depth asks for one "
                "per teaching page; where the drafting stock matched nothing the meeting's material is shaped "
                "like, the slot carries the reference and no unrelated example was substituted.\n"
                "- **Kept out of the instructor copy and retained here** (relocated, never deleted):\n%s\n"
                "- The packet carries machine-drafted content throughout. It is endorsed by nobody, satisfies "
                "nothing, and no review event occurs inside the harness."
                % (len(guide["open_questions"]),
                   ", ".join("`%s`" % q["question_id"] for q in guide["open_questions"]) or "none",
                   self._selected("site_role"),
                   "still present" if (guide.get("disclosures") or [{}])[0].get("source_marker_still_present")
                   else "NO LONGER PRESENT — the conflict record may be stale and a human must re-read it",
                   ", ".join("`%s`" % a["field"] for a in (self.projection.get("absent_fields") or [])) or "none",
                   ", ".join(guide.get("meetings_without_an_embedded_fallback") or []) or "none",
                   kept_out or "  - none")),
            "Warnings": (
                # BOLD LABELS, NOT `###`. A run report has exactly six sections, and a structural check that
                # counts heading prefixes reads a third-level heading inside one as a seventh section.
                "**What was REMOVED from the ordinary output, and where it went**\n\n%s\n\n"
                "**Rendered extent**\n\n"
                "- The packet measures **%s page(s)** against the profile's preferred target (%s). This is "
                "REPORTED AS EVIDENCE and gates nothing: the target is a preference, nothing is rejected for "
                "exceeding it, and no finding is raised for extent or for a source line count. The measured "
                "count is above the preference because the week has three scheduled meetings, each carrying a "
                "full teaching page with an anchor example, a spare example with its working, and writable "
                "notes space — which is the substance the correction asked for. Trading it back for the page "
                "count is a human's call, not this run's.\n"
                "- The review PDF is not byte-reproducible (the compile embeds a timestamp). The measured page "
                "count is the evidence; the file is not treated as a committed fixture.\n\n"
                "**Handbook entries that need a later human read**\n\n"
                "Not cleared mechanically, and deliberately not rewritten to look current:\n%s\n\n"
                "**AP references used**\n\n"
                "Reached ONLY through the trusted closed nine-field projection (`scripts/_ap_projection.py`); "
                "no grant was held and none was needed, and no item content, scenario, key, rubric, secure "
                "variant, or LMS/student material was opened:\n%s"
                % (removed, extent.get("measured_pages"),
                   " ".join(str(extent.get("preferred_rendered_target") or "").split()), handbook,
                   "\n".join("- `%s` (%s) — recipe `%s`; instructor companion material exists: %s"
                             % (p["assessment_ref"], p["assessment_type"], p["manifest_path"],
                                p["companion_exists"]) for p in refs) or "- none")),
            "Gates": gates,
            "Human-reserved decisions": (
                "- **Whether to hand this packet to anyone, and to whom** — outward-facing, under "
                "`control:release_human_authority`. Not advanced by this run. The presence of unreviewed "
                "drafted content raises the stakes of that decision rather than being covered by it.\n"
                "- **The correctness of every drafted example, question, misconception, and suggested arc.** "
                "Nothing here verifies them and no review event occurs inside the harness. The spare examples "
                "and their working in particular are generated arithmetic.\n"
                "- **Whether the term-scope teaching values carried forward are still current.** The new "
                "selection re-transcribes `interaction_model`, `class_time_stance`, `fallback_depth`, and "
                "`site_role` unchanged from the 2026-07-27 signed record for the same course version and term. "
                "That is a same-human, same-term carry-forward and is stated rather than blended in, so it can "
                "be confirmed or changed.\n"
                "- **Whether to select the meeting-scope controls per meeting**, or to leave drafted support as "
                "the steady state. This run changed only how their absence is PRESENTED.\n"
                "- **The site-role conflict** — amend and re-seal the syllabus, or change the direction. Both "
                "human; this run resolves neither.\n"
                "- **A structured home for assessment pacing** — `declared_minutes` and `declared_band` stay "
                "ABSENT because the manifests declare neither; lifting a number out of prose is refused.\n"
                "- **The Handbook entries listed under Warnings** — owed a human read, not cleared here.\n"
                "- **Whether the earlier one-meeting profile is retired.** This run supersedes it as the "
                "ORDINARY output profile and retires nothing: it stays registered, stays active under its own "
                "signature, and its first real run is retained unmodified."),
        }
        text = wb.assemble_run_report("Instructor Guide PREPARE (weekly packet) — %s" % self.op_id, sections)
        wb.save_run_report(run, text)
        ws = wb.load_workspace(run)
        ws["run_report_refs"] = sorted(set((ws.get("run_report_refs") or []) + [wb.RUN_REPORT]))
        wb.save_workspace(run, ws)
        wb.append_session(run, "report", "six-section weekly-packet run report assembled from durable state",
                          self.date)
        return text

    def decision_views(self, run=None):
        run = run or self.run
        guide = getattr(self, "guide", None) or wb.load_yaml(wb.sp(run, GUIDE_RECORD))
        extent = guide.get("rendered") or {}
        unsat = [r["role_id"] for r in guide["roles"] if r["status"] == "unsatisfied_unselected"]
        m = guide.get("meeting") or {}
        subject = m.get("weekday_label") or "Week %s — %s" % (m.get("week"), m.get("week_theme"))
        normal = {"guide_ref": guide["guide_id"], "granularity": guide.get("granularity"), "subject": subject,
                  "surface": "private", "course_files_changed": 0,
                  "private_access_used": "closed nine-field projection only (no grant held or needed)",
                  "commit_or_publication_included": False, "rendered_pages": extent.get("measured_pages"),
                  "unsatisfied_required_roles": unsat,
                  "open_questions": [q["question_id"] for q in guide["open_questions"]],
                  "the_one_question": "Is this the right artifact to hand a colleague before this meeting?"}
        return {"normal": normal,
                "detailed": {**normal, "roles": [{"role_id": r["role_id"], "status": r["status"],
                                                  "register": r["register"],
                                                  "claims": len(r.get("claims") or [])} for r in guide["roles"]],
                             "disclosures": guide.get("disclosures"),
                             "absent_derivations": guide.get("absent_derivations")},
                "audit": {**normal, "guide": guide, "projection": getattr(self, "projection", None),
                          "activation": getattr(self, "activation", None),
                          "resolved_run_plan": getattr(self, "plan", None)}}


# ============================ operator entry point ==============================================
def main(argv):
    ap = argparse.ArgumentParser(description="Instructor Guide PREPARE (assemble + private review render)")
    ap.add_argument("command", choices=["open", "inspect", "prepare", "report", "views"])
    ap.add_argument("--spec", required=True)
    ap.add_argument("--state", required=True)
    a = ap.parse_args(argv)
    spec_path = a.spec if os.path.isabs(a.spec) else os.path.join(ROOT, a.spec)
    op = InstructorGuidePrepareOperation.open(a.state, ROOT, spec_path)
    if a.command == "open":
        v = op.verify(a.state)
        print("Opened Instructor Guide PREPARE %s at %s" % (op.op_id, a.state))
        print("  resolved: runbook %s ; lane %s ; authorization %s ; surface %s"
              % (v["resolved_run_plan"]["runbook"]["ref"], v["resolved_run_plan"]["lane"],
                 v["resolved_run_plan"]["authorization"], v["resolved_run_plan"]["target_surface"]))
        print("  profile ACTIVE under %s (%s)" % (v["activation"]["decision_maker"], v["activation"]["date"]))
        return 0
    if a.command == "inspect":
        g = op.inspect(a.state)
        print("Assembled %s — %d role(s), %d open question(s)"
              % (g["guide_id"], len(g["roles"]), len(g["open_questions"])))
        return 0
    if a.command == "prepare":
        op.inspect(a.state)
        desc, _ = op.preview(a.state)
        print("PREPARED %s — %s page(s); markdown %s; pdf %s"
              % (desc["guide_ref"], desc["pages"], desc["markdown"], desc["pdf"]))
        print("  artifact roots re-verified byte-unchanged; nothing applied, committed, or published")
        return 0
    if a.command == "report":
        print(op.report(a.state))
        return 0
    print(yaml.safe_dump(op.decision_views(a.state)["normal"], sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (InstructorGuideError, wb.WorkbenchError, igr.GuideRenderError, apx.ProjectionError) as exc:
        print("FAIL-CLOSED:", exc)
        sys.exit(3)
