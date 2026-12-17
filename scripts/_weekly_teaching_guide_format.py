#!/usr/bin/env python3
"""curriculum-agent-v3 — the TEACHING FORMAT of the Weekly Instructor Guide: one shared, pure module.

CANDIDATE module (mission CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, 2026-09-30; revised by its
corrective 001, 2026-10-01). It holds everything the second guide format needs that the first format
does not have: the format's closed section tables, its vocabularies, the grammar of its structured
blocks (the objective spine, the worked examples, the quick checks, the teaching-format extra
problems), the day- and section-neutral wording screen, the number-reuse and variety rules, and the
small table and text helpers the checkers and the composer share. Nothing here opens a file, writes
a file, or decides anything.

ONE GUIDE FOR THE WHOLE WEEK (corrective 001, on Matt Hester's direction of 2026-10-01). The format
is organized by the week's learning objectives, never by meeting: a week overview, then one section
per learning objective, then the extra problems. It names no day of the week, no meeting, no section,
no clock time, no meeting length, and no class minutes, and it places no graded work, so one guide
serves every section of a course whatever its meeting pattern. The plan still derives its meetings
from the schedule exactly as before; this format simply neither prints them nor organizes by them.

EASIER TO PLAN FROM AND TO TEACH FROM (corrective 002, on Matt Hester's direction of 2026-10-01, "draft
a prompt for all fixes"). The overview gains a week map the kernel composes from the record (each
objective's warm-up topic, worked examples, quick check, and places to stop) and carries the one
statement that a quick check is not an exit ticket. Each objective opens with what students should
leave with and may mark places to stop. A worked example's table is data or a result, and an example may
carry questions to ask the class. Board problems are screened for listed pointer phrases, and wording
about the week's data for listed overclaims unless the week's objectives cover inference; an extra
problem may cite a real data source; the shared example reaches at most two objectives. The format reads
none of the first format's teaching controls, and a plan that carries a decision the format does not use
is refused by name, so nothing is dropped silently.

THE SCREENS SAY WHAT THEY CHECK (corrective 003, on Matt Hester's "approved - proceed" of 2026-10-01 to
the corrective 002 review's findings). The honest-claims screen switches off when a learning objective
names statistical inference in its usual vocabulary (p-values, intervals, hypotheses, standard errors,
significance, and the rest of OBJECTIVE_INFERENCE_TERMS), and it reads only the text the guide's author
writes, never a source's or the instructor's own words. The board-problem screen refuses a longer list
of pointer phrases, narrowed so self-contained statements pass, and both screens read curly quotes as
straight ones. A worked example's result table needs a statement that carries numbers of its own; a
place to stop follows something the guide prints, and the week map prints no line for a part that does
not print; malformed questions for the class and data sources are refused by name; and a carried
decision the format uses must print.

HOW THE FORMAT IS SWITCHED ON. Only by a declaration: a content profile that carries a
`teaching_format` block whose `format_id` is FORMAT_ID, and a print profile that carries a `layout`
block whose `flow` is FLOW_ID. Every consumer asks `teaching_format_of(profile)` or
`flowing_layout_of(print_profile)` and keeps its existing constants when the answer is None, so the
standing content profile 0.6.0 and print profile 0.3.0 — which declare neither block — compose,
validate, and report exactly as before. No vocabulary word changes meaning here; every word is new.

WHAT THE MECHANICAL RULES ARE, AND WHAT THEY ARE NOT. The section table, the objective spine, the
worked-example, quick-check and extra-problem completeness rules, the recomputed arithmetic, the
neutral-wording screen, and the variety rules (distinct settings, a spread of task types, no reuse of
another example's distinctive numbers) are STRUCTURAL checks over the record. They are not a judgment
of teaching quality: a guide can pass every one of them and still be hard to teach from, and a guide
that teaches well can need a human to look again at why a rule refused it. The judged half lives in
the advisory authoring standard (controls/pedagogy/weekly_teaching_guide_authoring_standard.yml),
which a reviewer applies.
"""
import re
from fractions import Fraction

FORMAT_ID = "teaching_guide"
FLOW_ID = "flowing_one_column"
AUTHORING_STANDARD_ID = "control:weekly_teaching_guide_authoring_standard"

# --- the content-profile declaration -----------------------------------------------------------------
TEACHING_FORMAT_KEYS = ("format_id", "authoring_standard", "gathered_questions_label",
                        "objective_spine", "structured_blocks", "graded_work", "section_neutral",
                        "mechanical_checks_note",
                        # corrective 002
                        "week_map", "stopping_points", "takeaways", "shared_example_max_objectives",
                        "honest_claims", "self_contained_problems",
                        # the second edition (0.2.0), both or neither: see THE SECOND EDITION below
                        "record_features", "wording")
OBJECTIVE_SPINE_KEYS = ("objectives_role", "section_label")
GRADED_WORK_EXCLUDED = "excluded"
STRUCTURED_BLOCK_KEYS = ("worked_examples", "quick_check")
WORKED_EXAMPLES_BLOCK_KEYS = ("role_id", "min_per_objective", "max_per_objective")
QUICK_CHECK_BLOCK_KEYS = ("role_id", "per_objective")
# corrective 002: the week map (composed by the kernel, never authored), the places to stop, the required
# takeaways, the shared example's reach, and the two writing screens
WEEK_MAP_KEYS = ("label", "lead_in")
STOPPING_POINT_KEYS = ("label", "map_label")
TAKEAWAYS_KEYS = ("role_id", "required_at_every_objective")
HONEST_CLAIMS_POSTURE = "descriptive_unless_objectives_name_inference"
SHARED_EXAMPLE_MAX_OBJECTIVES = 2
MAX_WEEK_MAP_LEAD = 600
OBJECTIVES_ROLE = "week_learning_goals"
WORKED_EXAMPLES_ROLE = "objective_worked_examples"
QUICK_CHECK_ROLE = "objective_quick_check"
CONFUSIONS_ROLE = "objective_confusions"
HOMEWORK_ROLE = "homework_questions"
NOTES_ROLE = "objective_notes_space"
TAKEAWAYS_ROLE = "objective_takeaways"
WARM_UP_ROLE = "objective_warm_up"
LECTURE_ROLE = "objective_lecture"
ARC_ROLE = "week_arc"
MATERIALS_ROLE = "week_materials"
SHARED_EXAMPLE_ROLE = "shared_example"
# THE FIRST FORMAT'S TEACHING CONTROLS (corrective 002, item 5). The teaching format reads none of them:
# re-narrating the page (class_time_stance), spare work (fallback_depth), the quiet-room fallback
# (interaction_model), what the public site is for a term (site_role), and the three meeting-scoped
# controls. Its profile keeps DECLARING them, because the shared control reader refuses a profile that
# declares none and because an instructor-input record is then read through exactly the same grammar
# under both formats; no teaching-format section may ALLOW one, and a plan that carries a decision on one
# is refused by name.
FIRST_FORMAT_TEACHING_CONTROLS = ("interaction_model", "class_time_stance", "meeting_emphasis",
                                  "named_confusion", "scope_boundary", "fallback_depth", "site_role")
# The role scope this format adds to the closed role-scope vocabulary. A role of this scope is
# instantiated once per learning objective, exactly as a first-format meeting role is instantiated
# once per scheduled meeting.
OBJECTIVE_SCOPE = "objective"

# THE FORMAT'S SECTIONS, in order, with their applicability — the closed tables every teaching-format
# profile must declare exactly (its labels are its own). The week overview, then each learning
# objective's section. The format declares NO meeting-scope role at all. `objective_confusions` is
# advisory because a likely confusion is always drafted (a thing a student says, and the reply), and
# the register grammar never makes drafted text structurally obligatory; the authoring standard asks
# for at least one per objective and a reviewer checks it. `objective_takeaways` (corrective 002) is
# drafted too, so the shared grammar also reads it as advisory — but the FORMAT requires it: the
# profile's `teaching_format.takeaways` block makes two or three takeaways obligatory at every objective,
# and the document checker refuses an objective without them. It is the one place this format makes
# drafted text structurally obligatory, on Matt Hester's direction.
GUIDE_SECTIONS = (
    ("week_arc", "required"),
    ("week_learning_goals", "required"),
    ("shared_example", "advisory"),
    ("week_materials", "advisory"),
    ("accessibility_preparation", "advisory"),
    ("homework_questions", "advisory"),
    ("provenance_and_limits", "required"),
)
OBJECTIVE_SECTIONS = (
    ("objective_takeaways", "advisory"),
    ("objective_warm_up", "required"),
    ("objective_lecture", "required"),
    ("objective_worked_examples", "required"),
    ("objective_confusions", "advisory"),
    ("objective_quick_check", "required"),
    ("objective_notes_space", "advisory"),
)
# The first format's structural guide floor, as the teaching format reads it: the identity line the
# composer prints carries the week's identity, so the format declares no `week_identity` role, and it
# declares no course-outcomes role (the overview names the week's own learning objectives).
TEACHING_REQUIRED_GUIDE_ROLES = ("week_learning_goals", "week_arc", "provenance_and_limits")
TEACHING_LEARNING_AUTHORITY_ROLES = {"week_learning_goals": "public_course"}
# Role fields a teaching-format profile may add to the first format's closed role grammar.
EXTRA_ROLE_FIELDS = ("min_claims", "claim_extensions", "lead_in", "content_screen")
RENDER_AS = ("list", "prose", "numbered")
# What a drafted claim may carry beyond its text, on a role that admits it. `student_says` is
# REQUIRED on every drafted claim of a role that admits it (a likely confusion is a thing a student
# says, and the reply); `board` and `subheading` are optional. Only a guide_suggestion claim carries
# any of them: a selected claim is a human's exact words and a derived claim is a source's, and
# neither gains drafted text by riding beside it. `topic` (corrective 002) is the warm-up's short label
# in the week map: a role that admits it carries it on EXACTLY ONE claim of each instance.
CLAIM_EXTENSIONS = ("board", "subheading", "student_says", "topic")
REQUIRED_EXTENSIONS = ("student_says",)
ONCE_PER_ROLE_EXTENSIONS = ("topic",)
CONTENT_SCREENS = ("assessment_separation",)
MAX_EXTENSION_TEXT = 600
MAX_LEAD_IN = 200
MAX_OBJECTIVES = 8
# a week-map label (a warm-up's or a quick check's topic) is one short line
MAX_TOPIC = 80
# a takeaway is a full sentence: at least this many words, ending with a full stop, question mark, or
# exclamation mark (a structural check that it is written as a sentence, never a judgment of it)
TAKEAWAY_MIN_WORDS = 5

# --- the extra-problem grammar of this format ---------------------------------------------------------
PROBLEM_REQUIRED = ("problem_id", "order_index", "title", "setting", "task_type", "level",
                    "objectives", "prompt", "walkthrough", "wrong_turn", "origin")
PROBLEM_OPTIONAL = ("table", "arithmetic_evidence", "follow_up", "data_source")
PROBLEM_FIELDS = PROBLEM_REQUIRED + PROBLEM_OPTIONAL
# corrective 002: an extra problem built from real data names its source, printed under the problem as
# "Data: <citation> <note>"; a reviewer checks its figures against the source
DATA_SOURCE_KEYS = ("citation", "note")
MAX_DATA_SOURCE_TEXT = 320
ANY_OBJECTIVE = "any"
TASK_TYPES = ("compute", "interpret", "classify", "critique", "design", "construct", "explain")
LEVELS = ("quick", "standard", "harder", "stretch")
# The reserve keys of a teaching-format profile: the first format's, with its per-meeting floor
# replaced by a per-objective floor and a weekly floor ("at least one per objective, and at least six
# in all"), plus the format's closed vocabularies and variety rules.
TEACHING_RESERVE_KEYS = ("plan_declared", "min_per_objective", "min_total", "flexible_allowed",
                         "total_not_fixed", "problem_fields", "origin_literal", "task_types",
                         "levels", "variety")
MIN_TOTAL_FLOOR = 6
VARIETY_KEYS = ("rule_kind", "distinct_settings", "min_task_types", "max_task_type_share",
                "number_reuse")
VARIETY_RULE_KIND = "structural_not_pedagogical"
NUMBER_REUSE_KEYS = ("threshold", "compared_with", "ignores")
COMPARED_WITH = ("worked_examples", "shared_example", "public_page")
IGNORE_RULES = ("small_integers_up_to_ten", "one_significant_digit_figures")
MAX_PROBLEM_TEXT = 2400
MAX_SHORT = 160

# --- the document's structured blocks -----------------------------------------------------------------
DOC_BLOCK_KEYS = ("objective_scopes", "worked_examples", "quick_checks")
OBJECTIVE_SCOPE_KEYS = ("scope_id", "order_index", "objective_claim")
# corrective 002: an objective may mark places to stop — after its lecture ("lecture") or after one of
# its own worked examples (the example's id). The end of every objective is one without being marked.
OBJECTIVE_SCOPE_OPTIONAL = ("stopping_points",)
STOP_AFTER_LECTURE = "lecture"
OBJECTIVE_ID_RX = re.compile(r"^o[1-9][0-9]?$")
EXAMPLE_REQUIRED = ("example_id", "order_index", "objective_scope", "title", "setting", "statement",
                    "steps", "answer", "emphasize", "common_error")
EXAMPLE_OPTIONAL = ("table", "arithmetic_evidence", "source_ref", "ask_the_class")
EXAMPLE_FIELDS = EXAMPLE_REQUIRED + EXAMPLE_OPTIONAL
# corrective 002: one or two questions to pose while working an example, each with a short expected
# answer, printed under "Ask the class" after the steps or after the step the author names
ASK_REQUIRED = ("question", "expected_answer")
ASK_OPTIONAL = ("at_step",)
MAX_ASK = 2
MAX_ASK_TEXT = 400
QUICK_CHECK_REQUIRED = ("objective_scope", "topic", "question", "expected_answer")
QUICK_CHECK_OPTIONAL = ("arithmetic_evidence",)
QUICK_CHECK_FIELDS = QUICK_CHECK_REQUIRED + QUICK_CHECK_OPTIONAL
MAX_QUICK_CHECK_TEXT = 600
STEP_KEYS = ("title", "text")
TABLE_KEYS = ("header", "rows")
# corrective 002: a worked example's table says what it is — `data`, printed with the problem, or
# `result`, printed after the steps and before the answer
EXAMPLE_TABLE_KEYS = ("header", "rows", "kind")
TABLE_KINDS = ("data", "result")
EXAMPLE_ID_RX = re.compile(r"^e[0-9]{1,2}$")
MAX_EXAMPLE_TEXT = 1600
MAX_STEPS = 12
# The graded-work blocks the first format's plan can derive. A teaching-format plan derives none (the
# kernel refuses the allocations and the bound projection that would feed them), and a
# teaching-format document carries none.
GRADED_WORK_DOC_KEYS = ("meeting_time_plans", "assessment_workload", "assessment_refs")

# --- the print-profile declaration --------------------------------------------------------------------
# (corrective 002: the objectives follow the overview directly instead of beginning a new page; the
# week map is kept on one page; an extra problem's solution stays with its common wrong turn)
LAYOUT_KEYS = ("flow", "objectives_follow_overview", "objective_sections_flow",
               "extra_problems_follow_objectives", "extra_problems_start_new_page", "table_cells_wrap",
               "week_map_kept_on_one_page", "solution_kept_with_wrong_turn", "body_line_height")
LAYOUT_TRUE_KEYS = ("objectives_follow_overview", "objective_sections_flow",
                    "extra_problems_follow_objectives", "extra_problems_start_new_page",
                    "table_cells_wrap", "week_map_kept_on_one_page", "solution_kept_with_wrong_turn")
# "Body type is larger than today's": the first format's body is 9.8 pt over a 9.5 pt floor. A
# flowing-layout print profile is held to a 10.5 pt body floor of its own.
FLOWING_BODY_MIN_FLOOR_PT = 10.5

# --- the run report's fixed sentences (shared by the composer and the package recomposition) --------
MECHANICAL_NOTE = ("structural checks over the record, not a judgment of teaching quality")


def teaching_format_of(profile):
    """The profile's `teaching_format` declaration when it switches this format on, else None."""
    block = (profile or {}).get("teaching_format") if isinstance(profile, dict) else None
    if isinstance(block, dict) and block.get("format_id") == FORMAT_ID:
        return block
    return None


def declares_teaching_format(profile):
    """True when the profile carries ANY `teaching_format` key, valid or not (for refusals)."""
    return isinstance(profile, dict) and "teaching_format" in profile


def flowing_layout_of(print_profile):
    """The print profile's `layout` declaration when it switches the flowing layout on, else None."""
    block = (print_profile or {}).get("layout") if isinstance(print_profile, dict) else None
    if isinstance(block, dict) and block.get("flow") == FLOW_ID:
        return block
    return None


def excludes_graded_work(profile):
    """True when the profile declares the teaching format and that graded work leaves it."""
    tf = teaching_format_of(profile)
    return tf is not None and tf.get("graded_work") == GRADED_WORK_EXCLUDED


def _num(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# =====================================================================================================
# day- and section-neutral wording
# =====================================================================================================
# The teaching format prints the same guide for every section of a course, so nothing it prints may
# depend on a section or its meeting pattern. The composer prints no meeting, date of a meeting,
# clock time, meeting length, or section label; this screen holds the record's own text, and the
# profile's printed strings, to the same rule:
#   * EVERYWHERE: no weekday name (Monday ... Sunday, with plural and possessive forms), no
#     meeting-pattern code (MWF, TTh, TuTh), and no clock time (9:05, 10 am, 2 p.m.);
#   * in TEACHING PROSE (every claim and the text it carries, the open questions, a visual's
#     description, the week theme, the footer, and the profile's labels and lead-ins): no minute or
#     hour word at all, so no class minutes, meeting length, or figure of speech about class time can
#     print.
# A PROBLEM TEXT (a worked example, a quick check, an extra problem) and EXAMPLE DATA (the shared
# example's claims and every visual's payload; CURR-HARNESS-V1-AUDIT-FIX-001, decision D5) may still use
# minutes and hours as units of their own data — a commute in minutes, hours of sleep, miles per hour,
# or kilowatt-hours are data, not class time — but never a weekday or a clock time. The lecture and the
# warm-up stay teaching prose. The document checker sorts the record's texts into the two kinds
# (`_teaching_document_problems`). These are structural screens over words, not a judgment of the
# wording.
DAY_NAME_RX = re.compile(r"\b(?:mon|tues|wednes|thurs|fri|satur|sun)days?\b", re.I)
SECTION_PATTERN_RX = re.compile(r"\b(?:MWF|TTh|TuTh)\b")
CLOCK_TIME_RX = re.compile(r"\b\d{1,2}:\d{2}\b|\b\d{1,2}\s*(?:a\.m\.|p\.m\.|am\b|pm\b)", re.I)
# (the abbreviations count only after a figure, so a "Min" or "Max" column header is not read as time)
TIME_UNIT_RX = re.compile(r"\b(?:minutes?|hours?)\b|\b\d+(?:\.\d+)?\s*(?:mins?|hrs?)\b", re.I)


def _neutral_hits(text, prose):
    blob = " ".join(str(text or "").split())
    hits = []
    for rx, what in ((DAY_NAME_RX, "a day of the week"), (SECTION_PATTERN_RX, "a meeting pattern"),
                     (CLOCK_TIME_RX, "a clock time")):
        m = rx.search(blob)
        if m:
            hits.append((what, m.group(0)))
    if prose:
        m = TIME_UNIT_RX.search(blob)
        if m:
            hits.append(("class time in minutes or hours", m.group(0)))
    return hits


def neutrality_problems(prose, problem_texts=()):
    """Every printed text that would make the guide depend on a section or its meeting pattern.
    `prose` and `problem_texts` are [(label, text)]; see the rule above. Returns a list of strings."""
    errs = []
    for texts, is_prose in ((prose, True), (problem_texts, False)):
        for label, text in texts:
            for what, token in _neutral_hits(text, is_prose):
                errs.append("SECTION-SPECIFIC WORDING: %s names %s (%r) — the teaching format is "
                            "one guide for every section of the course, so it names no day of the "
                            "week, meeting, meeting pattern, clock time, meeting length, or class "
                            "minutes%s" % (label, what, token,
                                           "" if not is_prose or what != "class time in minutes or "
                                           "hours" else "; minutes and hours may appear only as "
                                           "units of a problem's own data"))
    return errs


# A place to stop and the week map's own labels name no class count either: "the first class",
# "class 2", "two classes", "next session". Read only over the profile's stopping-point and week-map
# strings, never over the record's prose, where "class" is also a statistics word (a histogram's class).
CLASS_COUNT_RX = re.compile(
    r"\b(?:first|second|third|fourth|fifth|next|last|previous|final|one|two|three|four|five)\s+"
    r"(?:class|classes|session|sessions|meeting|meetings|period|periods|lesson|lessons)\b"
    r"|\b(?:class|session|meeting|period|lesson)\s+(?:\d+|one|two|three|four|five)\b", re.I)


def class_count_problems(texts):
    """Every label that counts classes, sessions, or meetings. `texts` is [(label, text)]."""
    errs = []
    for label, text in texts:
        m = CLASS_COUNT_RX.search(" ".join(str(text or "").split()))
        if m:
            errs.append("SECTION-SPECIFIC WORDING: %s counts classes (%r) — a place to stop and the "
                        "week map name no day, no class count, and no minutes, because sections split "
                        "the week differently" % (label, m.group(0)))
    return errs


# Both writing screens below, and the takeaway sentence rule, read typographic quotes and hyphens as their
# plain forms (corrective 003): a curly apostrophe ("the lecture’s numbers") or a non-breaking hyphen
# cannot carry a listed phrase past them, and a full stop inside a curly closing quote still ends a
# sentence.
_STRAIGHTEN = {0x2018: "'", 0x2019: "'", 0x201A: "'", 0x201B: "'",
               0x201C: '"', 0x201D: '"', 0x201E: '"', 0x201F: '"',
               0x2010: "-", 0x2011: "-"}


def straight(text):
    """One text with its curly quotes and apostrophes read as straight ones, its typographic hyphens as
    plain hyphens, and its white space collapsed: the form the writing screens read."""
    return " ".join(str(text if text is not None else "").translate(_STRAIGHTEN).split())


# =====================================================================================================
# self-contained board problems (corrective 002, item 8; the list widened and narrowed by corrective 003)
# =====================================================================================================
# A problem written on the board, or handed to a student, should carry every number it needs. This
# screen refuses the listed phrases by which a problem points elsewhere for its data. It reads a worked
# example's statement, a quick check's question, and an extra problem's prompt. It is a word screen: it
# refuses exactly the phrases below, a problem that points elsewhere in other words passes it, and a
# reviewer still reads every problem. Each entry is case-insensitive unless it says otherwise, and the
# text is read with curly quotes as straight ones. Its narrowings keep self-contained statements out:
#   * "above" counts unless a number follows it directly ("above 500 grams" is a comparison) or it
#     compares (CURR-HARNESS-V1-AUDIT-FIX-001, decision D5): "above average", "above-average", "above the
#     mean", "above the median", "above the line", "above the curve", "above the cutoff", "above the
#     threshold", "above zero", "above the expected value", "above the predicted value", and "above the
#     90th percentile" or "above the third quartile" state a comparison, not a place; "see above", "the
#     figure above", "the data above", and "as above" still point elsewhere and still count;
#   * "example 3" does not count after "for" ("For example 3 of the 12 cups leaked"), and a PLURAL
#     "examples" or "problems" counts only before a list of numbers ("Problems 1 and 2"), so "Of the 20
#     problems 15 were right" passes;
#   * an extra problem's id counts in uppercase only ("X1", "X2's table"), so "x1" notation passes;
#   * "the same values" (or data, numbers, a data set, a table, ...) does not count when the values
#     themselves follow in the same sentence, as a list ("the same values on three days, 61, 64, and
#     67");
#   * "the lecture" does not count as the place a lecture is given ("in the lecture hall").
POINTER_PHRASES = (
    ("the shared example",
     re.compile(r"\bshared(?:\s+[\w'-]+){0,3}?[\s-]+examples?\b", re.I)),
    ("the example the week shares", re.compile(r"\bexample\s+the\s+week\s+shares\b", re.I)),
    ("above", re.compile(r"\babove\b(?!\s*[-$]?\d)(?![\s-]+average\b)"
                         r"(?!\s+(?:the\s+)?(?:mean|median|line|curve|cutoff|cut-off|threshold|zero|"
                         r"(?:expected|predicted)\s+values?)\b)"
                         r"(?!\s+(?:the\s+)?(?:\d+(?:st|nd|rd|th)|first|second|third|upper|lower)\s+"
                         r"(?:percentile|quartile)s?\b)", re.I)),
    ("an objective by its number or place",
     re.compile(r"\bobjectives?\s+\d+\b|\b(?:first|second|third|fourth|previous|last|earlier|next|"
                r"other)\s+objective\b", re.I)),
    ("as before", re.compile(r"\b(?:as|like)\s+(?:before|earlier|last\s+time)\b", re.I)),
    ("another example or problem by its number",
     re.compile(r"(?<!\bfor\s)\bexample\s+\d+\b|\bproblem\s+x?\d+\b"
                r"|\b(?:examples|problems)\s+x?\d+\s*(?:,|and|or|to|-)\s*x?\d+\b", re.I)),
    ("an example by its place",
     re.compile(r"\b(?:first|second|third|fourth|opening|final)\s+(?:worked\s+)?examples?\b", re.I)),
    # (case-sensitive: an uppercase id is an extra problem's; "x1" is notation)
    ("an extra problem by its id", re.compile(r"\bX\d{1,2}\b")),
    ("an earlier or later part of the guide",
     re.compile(r"\b(?:previous|earlier|preceding|last|next|other)\s+(?:examples?|problems?|"
                r"sections?|warm-?ups?)\b", re.I)),
    ("the same data",
     re.compile(r"\bthe\s+same\s+(?:data(?:\s*sets?)?|datasets?|tables?|numbers|values|figures|"
                r"measurements|groups|samples?)\b(?![^.;:?!]{0,40}?\d[\d.]*\s*,\s*\d)", re.I)),
    ("the warm-up or the lecture",
     re.compile(r"\b(?:from|in|of)\s+the\s+(?:warm-?up|warm\s+up|lecture)\b"
                r"(?!\s+(?:halls?|rooms?|theat(?:er|re)s?|series)\b)"
                r"|\bthe\s+(?:warm-?up|lecture)'s\b", re.I)),
    ("the course page", re.compile(r"\b(?:course|week's|week)\s+page\b", re.I)),
    ("earlier work", re.compile(r"\bfrom\s+earlier\b|\bpreviously\b", re.I)),
)


def pointer_problems(texts):
    """Every problem text that uses a listed pointer phrase. `texts` is [(label, text)]."""
    errs = []
    for label, text in texts:
        blob = straight(text)
        for name, rx in POINTER_PHRASES:
            m = rx.search(blob)
            if m:
                errs.append("NOT SELF-CONTAINED: %s uses a listed pointer phrase (%r, listed as %r), "
                            "the kind of words by which a problem points elsewhere for its data — write "
                            "the numbers the problem needs into it, so it can be written on the board or "
                            "handed out as it stands (a word screen, not a judgment of the problem)"
                            % (label, m.group(0), name))
                break
    return errs


# =====================================================================================================
# honest claims about the week's data (corrective 002, item 9; its reach and its objective test set by
# corrective 003)
# =====================================================================================================
# Wording about the week's data stays descriptive. Unless one of the week's own learning objectives names
# statistical inference (the objective test below), no text the guide's AUTHOR writes uses a listed
# overclaiming phrase. The screen reads only drafted text that prints: claims of register
# guide_suggestion with their board, subheading, and topic; the worked examples' titles, statements,
# steps, tables, questions for the class, answers, and points to emphasize; the quick checks; the extra
# problems' titles, settings, tables, solutions, and follow-ups, and a data source's note; the open
# questions; and the author's own visuals (an adapted visual's payload carries a source's content, so
# only its description is read). It never reads a derived, common, or selected claim, a data source's
# citation, or an adapted visual's payload: those hold a source's or the instructor's own words, which no
# author may reword. And it still does not read a student's quoted words, a common error, an extra
# problem's wrong turn, or its prompt, each of which may quote the very overclaim the guide corrects.
# The document checker assembles that text (`_honest_claim_texts`). A word screen, not a judgment of
# the wording: an overclaim in other words passes it, and a reviewer still reads every claim.
HONEST_CLAIM_PHRASES = (
    ("significant", re.compile(r"\b(?:in|non-?)?significan(?:t|tly|ce)\b(?!\s+(?:figures?|digits?))",
                               re.I)),
    ("statistically", re.compile(r"\bstatistically\b", re.I)),
    ("strong evidence", re.compile(r"\b(?:strong|stronger|strongest|convincing|compelling|conclusive|"
                                   r"overwhelming|solid)\s+evidence\b", re.I)),
    ("a strong signal", re.compile(r"\b(?:strong|stronger|strongest|weak|weaker|weakest|clear|real)\s+"
                                   r"signals?\b", re.I)),
    # (CURR-HARNESS-V1-AUDIT-FIX-001, decision D5) a NEGATED proof is the honest sentence the screen asks
    # for, so these exact forms pass: "does not prove", "doesn't prove", "cannot prove", "never proves"
    # (any form of the verb after "never"), "is not proof", and "no proof". Any other proof wording still
    # refuses, "do not prove" and "can't prove" included. Fixed-width look-behinds over the screen's
    # straightened text (single spaces, straight apostrophes).
    ("proof", re.compile(r"(?<!\bis not )(?<!\bno )\bproofs?\b"
                         r"|(?<!\bdoes not )(?<!\bdoesn't )(?<!\bcannot )(?<!\bnever )"
                         r"\bprov(?:e|es|ed|en|ing)\b", re.I)),
)
# THE OBJECTIVE TEST (corrective 003). The screen is off when any learning objective names statistical
# inference in its usual vocabulary: one of the terms below, each case-insensitive and word-bounded,
# read with curly quotes as straight ones. "test" counts only inside an inferential phrase, so a test in
# the everyday or diagnostic sense ("an accurate test for a rare condition", a screening test) leaves
# the screen on; "significant figures" and "significant digits" never count; and an alternative counts
# only as an alternative claim, value, distribution, or hypothesis. A word test, not a judgment of the
# objectives: an objective that covers inference in other words leaves the screen on, and a reviewer
# reads the week.
OBJECTIVE_INFERENCE_TERMS = (
    ("infer", re.compile(r"\binfer(?:s|red|ring|ence|ences|ential|entially)?\b", re.I)),
    ("p-value", re.compile(r"\bp\s?-?\s?values?\b", re.I)),
    ("an interval estimate",
     re.compile(r"\b(?:confidence|credible|plausible)\s+intervals?\b|\binterval\s+estimates?\b"
                r"|\bintervals?\s+of\s+plausible\s+values?\b", re.I)),
    ("margin of error", re.compile(r"\bmargins?\s+of\s+error\b", re.I)),
    ("standard error", re.compile(r"\bstandard\s+errors?\b", re.I)),
    ("hypothesis", re.compile(r"\bhypothes[ie]s\b", re.I)),
    ("a null or alternative claim, value, or distribution",
     re.compile(r"\bnull\b|\balternative\s+(?:claims?|values?|distributions?)\b", re.I)),
    ("significance",
     re.compile(r"\b(?:in|non-?)?significan(?:ce|t|tly)\b(?!\s+(?:figures?|digits?)\b)", re.I)),
    ("bootstrap", re.compile(r"\bbootstrap(?:s|ped|ping)?\b", re.I)),
    ("meta-analysis", re.compile(r"\bmeta-?\s?analy(?:sis|ses|tic)\b", re.I)),
    ("forest plot", re.compile(r"\bforest\s+plots?\b", re.I)),
    ("a chi-square statistic or test",
     re.compile(r"\bchi-?\s?squared?\b(?:\s+[\w-]+){0,3}?\s+(?:statistics?|tests?|distributions?)\b"
                r"|χ\s?[2²]", re.I)),
    # (a letter after an apostrophe ends a contraction, so "don't test" is never read as a t test)
    ("a test in an inferential phrase",
     re.compile(r"\btest\s+statistics?\b|\b(?:randomi[sz]ation|permutation|simulation)(?:-based)?\s+"
                r"tests?\b|(?<!')\b[tz]\s?-?\s?tests?\b|\bstatistical\s+tests?\b|\btest(?:s|ed|ing)?\s+"
                r"(?:(?:a|an|the|this|that|each|their|its)\s+)?(?:claims?|hypothes[ie]s)\b", re.I)),
    ("analysis of variance",
     re.compile(r"\banova\b|\banalysis\s+of\s+variance\b|(?<!')\bF\s?-?\s?(?:tests?|statistics?)\b",
                re.I)),
    ("a type I or type II error", re.compile(r"\btype\s+(?:i{1,2}|1|2|one|two)\s+errors?\b", re.I)),
    ("a sampling distribution", re.compile(r"\bsampling\s+distributions?\b", re.I)),
    # (CURR-HARNESS-V1-AUDIT-FIX-001, decision D5) the Bayesian and estimation vocabulary. A bare "estimate",
    # "regression", or "interval" is NOT listed: each is everyday or descriptive as often as inferential.
    ("a posterior", re.compile(r"\bposteriors?\b", re.I)),
    ("a prior distribution", re.compile(r"\bprior\s+distributions?\b", re.I)),
    ("a Bayes factor", re.compile(r"\bbayes\s+factors?\b", re.I)),
    ("Bayesian inference, updating, or analysis",
     re.compile(r"\bbayesian\s+(?:inference|updating|analys[ie]s)\b", re.I)),
    ("a point estimate", re.compile(r"\bpoint\s+estimates?\b", re.I)),
    ("an estimator or estimation", re.compile(r"\bestimators?\b|\bestimation\b", re.I)),
)


def inference_terms_in(text):
    """[(the listed entry, the words matched)] for every inference term in one objective's text, in
    the order the words appear."""
    blob = straight(text)
    found = []
    for k, (name, rx) in enumerate(OBJECTIVE_INFERENCE_TERMS):
        for m in rx.finditer(blob):
            found.append((m.start(), k, name, m.group(0)))
    return [(name, words) for _pos, _k, name, words in sorted(found)]


def objectives_name_inference(doc):
    """The learning objectives that switch the honest-claims screen off: [(claim id, the first listed
    inference term its text names)], in objective order, or [] when none does."""
    hits = []
    for c in objective_claims(doc):
        terms = inference_terms_in(c.get("text"))
        if terms:
            hits.append((str(c.get("claim_id")), terms[0][1]))
    return hits


def honest_claim_problems(texts):
    """Every screened text that uses a listed overclaiming phrase. `texts` is [(label, text)]."""
    errs = []
    for label, text in texts:
        blob = straight(text)
        for name, rx in HONEST_CLAIM_PHRASES:
            m = rx.search(blob)
            if m:
                errs.append("CLAIM PAST THE DATA: %s says %r (listed as %r) — wording about this "
                            "week's data stays descriptive; say how big the difference is next to the "
                            "spread and how much the groups overlap, unless the week's own learning "
                            "objectives cover inference (a word screen, not a judgment of the wording)"
                            % (label, m.group(0), name))
                break
    return errs


# =====================================================================================================
# the content-profile declaration
# =====================================================================================================

def _profile_printed_strings(d):
    """The profile's own strings that reach the page: section labels and lead-ins, the review line,
    the gathered list's label and lead, the objective sections' label, the footer, and the extra
    problems' heading and introduction."""
    out = []
    for r in (d.get("roles") or []):
        if isinstance(r, dict):
            out.append(("role %s label" % r.get("role_id"), str(r.get("label") or "")))
            if r.get("lead_in") is not None:
                out.append(("role %s lead_in" % r.get("role_id"), str(r.get("lead_in") or "")))
    pres = d.get("presentation") or {}
    for k in ("status_banner", "unresolved_question_lead", "footer_text"):
        out.append(("presentation.%s" % k, str(pres.get(k) or "")))
    tf = d.get("teaching_format") or {}
    if isinstance(tf, dict):
        out.append(("teaching_format.gathered_questions_label",
                    str(tf.get("gathered_questions_label") or "")))
        spine = tf.get("objective_spine")
        if isinstance(spine, dict):
            out.append(("teaching_format.objective_spine.section_label",
                        str(spine.get("section_label") or "")))
        out.extend(_map_and_stop_strings(tf))
    appendix = d.get("appendix") or {}
    for k in ("heading", "intro_text"):
        out.append(("appendix.%s" % k, str(appendix.get(k) or "")))
    return out


def _map_and_stop_strings(tf):
    """The week map's and the places to stop's printed strings (corrective 002)."""
    out = []
    for block, keys in (("week_map", WEEK_MAP_KEYS), ("stopping_points", STOPPING_POINT_KEYS)):
        b = tf.get(block)
        if isinstance(b, dict):
            for k in keys:
                out.append(("teaching_format.%s.%s" % (block, k), str(b.get(k) or "")))
    return out


def read_controls(profile):
    """The teaching controls the format READS: those a teaching-format section allows (none for this
    profile). Derived from the profile's own roles, never declared a second time."""
    return sorted({str(c) for r in ((profile or {}).get("roles") or []) if isinstance(r, dict)
                   for c in (r.get("allowed_controls") or [])})


def read_decision_kinds(profile):
    """The non-control decision kinds the format reads: those a section allows."""
    return sorted({str(k) for r in ((profile or {}).get("roles") or []) if isinstance(r, dict)
                   for k in (r.get("allowed_decision_kinds") or [])})


def unused_decisions(decisions, profile):
    """THE DECISIONS THIS FORMAT DOES NOT USE (corrective 002, item 5): every carried instructor
    decision that no section of the format would print, as (decision, why) pairs — a decision bound to
    one meeting; a decision on a teaching control no section reads; a decision of a kind no section
    reads. A plan refuses them by name rather than carrying them silently."""
    read, kinds = set(read_controls(profile)), set(read_decision_kinds(profile))
    out = []
    for dec in decisions or []:
        if not isinstance(dec, dict):
            continue
        if dec.get("scope") == "meeting":
            out.append((dec, "meeting"))
        elif dec.get("control_ref") is not None:
            if str(dec.get("control_ref")) not in read:
                out.append((dec, "control"))
        elif str(dec.get("kind")) not in kinds:
            out.append((dec, "kind"))
    return out


def profile_problems(d):
    """Everything wrong with a teaching-format content profile's OWN declarations: the block, the
    closed section tables, the added role fields, the presentation posture, the reserve grammar, and
    the neutrality of the strings it prints. The caller (check_weekly_instructor_guide_profile) has
    already run the first format's common checks; this adds exactly what the format declares.
    Returns a list of strings."""
    errs = []
    tf = d.get("teaching_format")
    if not isinstance(tf, dict):
        return ["teaching_format must be a mapping"]
    for k in tf:
        if str(k) not in TEACHING_FORMAT_KEYS:
            errs.append("teaching_format carries unknown key %r; the declaration is closed" % k)
    if tf.get("format_id") != FORMAT_ID:
        errs.append("teaching_format.format_id must be the closed literal %r (found %r)"
                    % (FORMAT_ID, tf.get("format_id")))
    if tf.get("authoring_standard") != AUTHORING_STANDARD_ID:
        errs.append("teaching_format.authoring_standard must name %s — the advisory standard a "
                    "reviewer applies (found %r)" % (AUTHORING_STANDARD_ID, tf.get("authoring_standard")))
    if not str(tf.get("gathered_questions_label") or "").strip():
        errs.append("teaching_format.gathered_questions_label is unfilled — the week's open "
                    "questions are gathered under one heading")
    note = " ".join(str(tf.get("mechanical_checks_note") or "").lower().split())
    if "not a judgment of teaching quality" not in note:
        errs.append("teaching_format.mechanical_checks_note must say that the mechanical rules are "
                    "not a judgment of teaching quality")
    if tf.get("graded_work") != GRADED_WORK_EXCLUDED:
        errs.append("teaching_format.graded_work must be the closed literal %r — graded work leaves "
                    "the teaching format: its plan binds no assessment projection and no time "
                    "allocations, and the guide places no graded work (found %r)"
                    % (GRADED_WORK_EXCLUDED, tf.get("graded_work")))
    if tf.get("section_neutral") is not True:
        errs.append("teaching_format.section_neutral must be exactly true — one guide serves every "
                    "section of the course, whatever its meeting pattern")
    spine = tf.get("objective_spine")
    if not isinstance(spine, dict) or sorted(spine) != sorted(OBJECTIVE_SPINE_KEYS):
        errs.append("teaching_format.objective_spine must be exactly %s" % list(OBJECTIVE_SPINE_KEYS))
    else:
        if spine.get("objectives_role") != OBJECTIVES_ROLE:
            errs.append("teaching_format.objective_spine.objectives_role must be %s — the overview's "
                        "learning objectives are the spine every objective section follows"
                        % OBJECTIVES_ROLE)
        label = spine.get("section_label")
        if not isinstance(label, str) or not label.strip() or len(label) > 40 or "\n" in label:
            errs.append("teaching_format.objective_spine.section_label must be one short word or "
                        "phrase (the heading each objective section opens with)")
    roles = {r.get("role_id"): r for r in (d.get("roles") or []) if isinstance(r, dict)}

    # the closed section tables: exactly these roles, in this order, with this applicability; and no
    # meeting-scope role at all
    for scope, table in (("guide", GUIDE_SECTIONS), (OBJECTIVE_SCOPE, OBJECTIVE_SECTIONS)):
        declared = sorted([r for r in (d.get("roles") or [])
                           if isinstance(r, dict) and r.get("scope") == scope],
                          key=lambda r: (r.get("order_index") if _num(r.get("order_index")) else 0))
        ids = [r.get("role_id") for r in declared]
        want = [rid for rid, _app in table]
        if ids != want:
            errs.append("the teaching format's %s sections must be exactly %s in this order (found "
                        "%s) — the format's order is the format, not a preference" % (scope, want, ids))
        for rid, app in table:
            r = roles.get(rid)
            if r is None:
                continue
            if r.get("applicability") != app:
                errs.append("teaching-format section %s must be %s (found %r)"
                            % (rid, app, r.get("applicability")))
            if r.get("condition_id") is not None:
                errs.append("teaching-format section %s declares a condition; the format's sections "
                            "do not depend on the projection or the schedule" % rid)
    meeting = [r.get("role_id") for r in (d.get("roles") or [])
               if isinstance(r, dict) and r.get("scope") == "meeting"]
    if meeting:
        errs.append("the teaching format declares meeting-scope roles %s — it is one guide for the "
                    "whole week, organized by learning objective, and it has no meeting sections"
                    % meeting)

    # every role: the added fields, and no point-of-use questions (they are gathered instead)
    meeting_controls = {c.get("control_id") for c in (d.get("teaching_controls") or [])
                        if isinstance(c, dict) and c.get("selection_scope") == "meeting"}
    for r in roles.values():
        rid = r.get("role_id")
        if r.get("unresolved_treatment") is not None:
            errs.append("role %s declares unresolved_treatment — in the teaching format every open "
                        "question is gathered in one list on the week overview and none renders at "
                        "a point of use" % rid)
        if r.get("render_as") not in RENDER_AS:
            errs.append("role %s has render_as %r, outside %s" % (rid, r.get("render_as"), list(RENDER_AS)))
        for c in (r.get("allowed_controls") or []):
            if c in meeting_controls:
                errs.append("role %s allows the meeting-scoped control %r — a teaching-format section "
                            "serves every section of the course and can carry no one meeting's "
                            "decision" % (rid, c))
            elif c in FIRST_FORMAT_TEACHING_CONTROLS:
                errs.append("role %s allows the first format's teaching control %r — the teaching "
                            "format reads none of the first format's teaching controls (re-narrating "
                            "the page, spare work, the quiet-room fallback, the site's role, or a "
                            "meeting's decision)" % (rid, c))
        mn, mx = r.get("min_claims"), r.get("max_claims")
        if mn is not None and (not _int(mn) or not (1 <= mn <= 8)):
            errs.append("role %s declares min_claims %r; a floor is an integer between 1 and 8" % (rid, mn))
        if _int(mn) and _int(mx) and mn > mx:
            errs.append("role %s declares min_claims %d above max_claims %d" % (rid, mn, mx))
        ext = r.get("claim_extensions")
        if ext is not None:
            if not isinstance(ext, list) or not ext or len(set(map(str, ext))) != len(ext):
                errs.append("role %s declares claim_extensions that are not a non-empty list of "
                            "distinct names" % rid)
            else:
                for e in ext:
                    if e not in CLAIM_EXTENSIONS:
                        errs.append("role %s admits claim extension %r, outside %s"
                                    % (rid, e, list(CLAIM_EXTENSIONS)))
                effective = (list(r.get("contributing_registers") or [])
                             if r.get("register") == "mixed" else [r.get("register")])
                if "guide_suggestion" not in effective:
                    errs.append("role %s admits claim extensions but no drafted claim — only a "
                                "drafted claim carries one" % rid)
        lead = r.get("lead_in")
        if lead is not None and (not isinstance(lead, str) or not lead.strip()
                                 or len(lead) > MAX_LEAD_IN):
            errs.append("role %s declares a lead_in that is not one short line of text" % rid)
        screen = r.get("content_screen")
        if screen is not None and screen not in CONTENT_SCREENS:
            errs.append("role %s declares content_screen %r, outside %s"
                        % (rid, screen, list(CONTENT_SCREENS)))
    homework = roles.get(HOMEWORK_ROLE)
    if isinstance(homework, dict) and homework.get("content_screen") != "assessment_separation":
        errs.append("%s must declare content_screen assessment_separation — homework questions "
                    "carry no assessment content" % HOMEWORK_ROLE)
    objectives = roles.get(OBJECTIVES_ROLE)
    if isinstance(objectives, dict):
        if objectives.get("render_as") != "numbered":
            errs.append("%s must render_as numbered — the learning objectives are numbered, and each "
                        "has its section below under its number" % OBJECTIVES_ROLE)
        if objectives.get("register") != "derived" or \
                list(objectives.get("allowed_sources") or []) != ["public_course"]:
            errs.append("%s must be derived from the public course only — each objective is the "
                        "public page's own statement of what students will be able to do"
                        % OBJECTIVES_ROLE)
        if objectives.get("min_claims") != 1 or not _int(objectives.get("max_claims")) or \
                not (1 <= objectives.get("max_claims") <= MAX_OBJECTIVES):
            errs.append("%s must declare min_claims 1 and a max_claims from 1 to %d"
                        % (OBJECTIVES_ROLE, MAX_OBJECTIVES))
        if objectives.get("presentation_policy") != "body_only":
            errs.append("%s must be body_only — every objective prints, and every printed objective "
                        "has its section" % OBJECTIVES_ROLE)
    confusions = roles.get(CONFUSIONS_ROLE)
    if isinstance(confusions, dict):
        if confusions.get("register") != "guide_suggestion":
            errs.append("%s must admit drafted claims only — every likely confusion prints as a thing "
                        "a student says and the reply, and a page's or a human's words never print "
                        "there as a bare fragment" % CONFUSIONS_ROLE)
        if "student_says" not in (confusions.get("claim_extensions") or []):
            errs.append("%s must admit the student_says claim extension" % CONFUSIONS_ROLE)
    quick = roles.get(QUICK_CHECK_ROLE)
    if isinstance(quick, dict):
        if "not graded" not in " ".join(str(quick.get("label") or "").lower().split()):
            errs.append("%s's label must say the quick check is not graded" % QUICK_CHECK_ROLE)
        if quick.get("lead_in") is not None:
            errs.append("%s declares a lead_in — the statement that a quick check is not an exit "
                        "ticket and is neither handed in nor graded prints ONCE, in the week map, not "
                        "under every objective" % QUICK_CHECK_ROLE)
    # corrective 002: what students should leave with, the warm-up's week-map topic, and materials that
    # carry preparation items only
    take = roles.get(TAKEAWAYS_ROLE)
    if isinstance(take, dict):
        if take.get("register") != "guide_suggestion" or take.get("render_as") != "list":
            errs.append("%s must be a list of drafted claims — each takeaway is a drafted full "
                        "sentence under the drafted-claim rules" % TAKEAWAYS_ROLE)
        if take.get("min_claims") != 2 or take.get("max_claims") != 3:
            errs.append("%s must declare min_claims 2 and max_claims 3 — two or three takeaways for "
                        "each objective" % TAKEAWAYS_ROLE)
        if take.get("claim_extensions") is not None:
            errs.append("%s admits claim extensions; a takeaway is one sentence and nothing rides on "
                        "it" % TAKEAWAYS_ROLE)
    warm = roles.get(WARM_UP_ROLE)
    if isinstance(warm, dict) and "topic" not in (warm.get("claim_extensions") or []):
        errs.append("%s must admit the topic claim extension — the week map names each objective's "
                    "warm-up by its topic" % WARM_UP_ROLE)
    for rid, r in roles.items():
        if rid != WARM_UP_ROLE and "topic" in (r.get("claim_extensions") or []):
            errs.append("role %s admits the topic extension, which only the warm-up carries" % rid)
    materials = roles.get(MATERIALS_ROLE)
    if isinstance(materials, dict) and "syllabus" in (materials.get("allowed_sources") or []):
        errs.append("%s draws on the syllabus — materials and preparation carries preparation items "
                    "only, and a course-policy fact (such as what the course materials cost) does not "
                    "print there" % MATERIALS_ROLE)

    # the structured blocks
    blocks = tf.get("structured_blocks")
    if not isinstance(blocks, dict):
        errs.append("teaching_format.structured_blocks must be a mapping")
    else:
        for k in blocks:
            if str(k) not in STRUCTURED_BLOCK_KEYS:
                errs.append("teaching_format.structured_blocks carries unknown block %r" % k)
        we = blocks.get("worked_examples")
        if not isinstance(we, dict) or sorted(we) != sorted(WORKED_EXAMPLES_BLOCK_KEYS):
            errs.append("structured_blocks.worked_examples must be exactly %s"
                        % list(WORKED_EXAMPLES_BLOCK_KEYS))
        else:
            if we.get("role_id") != WORKED_EXAMPLES_ROLE:
                errs.append("structured_blocks.worked_examples.role_id must be %s" % WORKED_EXAMPLES_ROLE)
            lo, hi = we.get("min_per_objective"), we.get("max_per_objective")
            if not (_int(lo) and _int(hi) and 1 <= lo <= hi <= 4):
                errs.append("structured_blocks.worked_examples must declare 1 <= min_per_objective <= "
                            "max_per_objective <= 4 — at least one worked example per objective")
        qc = blocks.get("quick_check")
        if not isinstance(qc, dict) or sorted(qc) != sorted(QUICK_CHECK_BLOCK_KEYS):
            errs.append("structured_blocks.quick_check must be exactly %s" % list(QUICK_CHECK_BLOCK_KEYS))
        else:
            if qc.get("role_id") != QUICK_CHECK_ROLE:
                errs.append("structured_blocks.quick_check.role_id must be %s" % QUICK_CHECK_ROLE)
            if qc.get("per_objective") != 1:
                errs.append("structured_blocks.quick_check.per_objective must be 1 — one short question "
                            "with its expected answer for each objective")
    errs.extend(_planning_declaration_problems(tf))

    # the presentation posture: ONE review line carrying the caution; no per-claim cue
    pres = d.get("presentation") or {}
    if "drafted_point_of_use_cue" in pres:
        errs.append("presentation.drafted_point_of_use_cue is declared — the teaching format prints "
                    "no cue after each drafted claim; the caution rides once on the review line")
    banner = " ".join(str(pres.get("status_banner") or "").lower().split())
    for needle in ("review copy", "approved", "unreviewed", "check the numbers"):
        if needle not in banner:
            errs.append("presentation.status_banner does not say %r — the one review line at the top "
                        "carries the review posture, that drafted material is unreviewed, and the "
                        "check-the-numbers caution, once" % needle)

    # the reserve grammar of this format
    reserve = d.get("extra_problem_reserve") or {}
    if tuple(reserve.get("problem_fields") or ()) != problem_fields_for(d):
        errs.append("extra_problem_reserve.problem_fields must equal the teaching format's closed "
                    "problem grammar %s" % list(problem_fields_for(d)))
    # the second edition's record features and wording limits, both or neither
    errs.extend(second_edition_profile_problems(d))
    if tuple(reserve.get("task_types") or ()) != TASK_TYPES:
        errs.append("extra_problem_reserve.task_types must be exactly %s" % list(TASK_TYPES))
    if tuple(reserve.get("levels") or ()) != LEVELS:
        errs.append("extra_problem_reserve.levels must be exactly %s" % list(LEVELS))
    mpo = reserve.get("min_per_objective")
    if not _int(mpo) or mpo < 1:
        errs.append("extra_problem_reserve.min_per_objective must be a positive integer floor — at "
                    "least one extra problem practices each objective")
    total = reserve.get("min_total")
    if not _int(total) or total < MIN_TOTAL_FLOOR:
        errs.append("extra_problem_reserve.min_total must be an integer of at least %d — at least six "
                    "extra problems in all" % MIN_TOTAL_FLOOR)
    if "min_per_meeting" in reserve:
        errs.append("extra_problem_reserve declares min_per_meeting — the teaching format's floors are "
                    "per objective and per week, never per meeting")
    errs.extend(variety_declaration_problems(reserve.get("variety")))

    # the profile's own printed strings are as neutral as the record's
    errs.extend(neutrality_problems(_profile_printed_strings(d)))
    return errs


def _one_line(value, limit):
    return isinstance(value, str) and value.strip() and "\n" not in value.strip() and \
        len(value) <= limit


def _planning_declaration_problems(tf):
    """The declarations corrective 002 added to the `teaching_format` block: the week map (its label,
    and the lead-in that carries the one quick-check statement), the places to stop, the required
    takeaways, the shared example's reach, and the two writing screens."""
    errs = []
    wm = tf.get("week_map")
    if not isinstance(wm, dict) or sorted(wm) != sorted(WEEK_MAP_KEYS):
        errs.append("teaching_format.week_map must be exactly %s — the overview's week map is "
                    "composed by the kernel and labeled here" % list(WEEK_MAP_KEYS))
    else:
        if not _one_line(wm.get("label"), 40):
            errs.append("teaching_format.week_map.label must be one short line")
        lead = " ".join(str(wm.get("lead_in") or "").lower().split())
        if not lead or len(str(wm.get("lead_in"))) > MAX_WEEK_MAP_LEAD:
            errs.append("teaching_format.week_map.lead_in must be a short paragraph of at most %d "
                        "characters" % MAX_WEEK_MAP_LEAD)
        for needle in ("not an exit ticket", "handed in", "graded"):
            if needle not in lead:
                errs.append("teaching_format.week_map.lead_in does not say %r — the statement that a "
                            "quick check is not an exit ticket and is neither handed in nor graded "
                            "prints once, here" % needle)
    sp = tf.get("stopping_points")
    if not isinstance(sp, dict) or sorted(sp) != sorted(STOPPING_POINT_KEYS):
        errs.append("teaching_format.stopping_points must be exactly %s" % list(STOPPING_POINT_KEYS))
    else:
        for k in STOPPING_POINT_KEYS:
            if not _one_line(sp.get(k), 40):
                errs.append("teaching_format.stopping_points.%s must be one short line" % k)
    errs.extend(class_count_problems(_map_and_stop_strings(tf)))
    tk = tf.get("takeaways")
    if not isinstance(tk, dict) or sorted(tk) != sorted(TAKEAWAYS_KEYS):
        errs.append("teaching_format.takeaways must be exactly %s" % list(TAKEAWAYS_KEYS))
    else:
        if tk.get("role_id") != TAKEAWAYS_ROLE:
            errs.append("teaching_format.takeaways.role_id must be %s" % TAKEAWAYS_ROLE)
        if tk.get("required_at_every_objective") is not True:
            errs.append("teaching_format.takeaways.required_at_every_objective must be exactly true — "
                        "every objective opens with what students should leave with")
    reach = tf.get("shared_example_max_objectives")
    if not _int(reach) or not (1 <= reach <= SHARED_EXAMPLE_MAX_OBJECTIVES):
        errs.append("teaching_format.shared_example_max_objectives must be an integer from 1 to %d — "
                    "the shared example opens worked examples in at most two objectives"
                    % SHARED_EXAMPLE_MAX_OBJECTIVES)
    if tf.get("honest_claims") != HONEST_CLAIMS_POSTURE:
        errs.append("teaching_format.honest_claims must be the closed literal %r — wording about the "
                    "week's data stays descriptive unless the week's objectives cover inference"
                    % HONEST_CLAIMS_POSTURE)
    if tf.get("self_contained_problems") is not True:
        errs.append("teaching_format.self_contained_problems must be exactly true — every board "
                    "problem carries the numbers it needs")
    return errs


def variety_declaration_problems(v):
    """The declared variety rules may be STRICTER than the mission's, never weaker."""
    errs = []
    if not isinstance(v, dict):
        return ["extra_problem_reserve.variety must be a mapping"]
    for k in v:
        if str(k) not in VARIETY_KEYS:
            errs.append("extra_problem_reserve.variety carries unknown key %r" % k)
    if v.get("rule_kind") != VARIETY_RULE_KIND:
        errs.append("extra_problem_reserve.variety.rule_kind must be %r — the variety rules are "
                    "structural checks, not a judgment of teaching quality" % VARIETY_RULE_KIND)
    if v.get("distinct_settings") is not True:
        errs.append("extra_problem_reserve.variety.distinct_settings must be exactly true")
    mt = v.get("min_task_types")
    if not _int(mt) or not (3 <= mt <= len(TASK_TYPES)):
        errs.append("extra_problem_reserve.variety.min_task_types must be an integer from 3 to %d"
                    % len(TASK_TYPES))
    share = v.get("max_task_type_share")
    if not _num(share) or not (0 < float(share) <= 0.5):
        errs.append("extra_problem_reserve.variety.max_task_type_share must be above 0 and at most "
                    "0.5 — no single task type covers more than half of the problems")
    nr = v.get("number_reuse")
    if not isinstance(nr, dict):
        errs.append("extra_problem_reserve.variety.number_reuse must be a mapping")
        return errs
    for k in nr:
        if str(k) not in NUMBER_REUSE_KEYS:
            errs.append("extra_problem_reserve.variety.number_reuse carries unknown key %r" % k)
    th = nr.get("threshold")
    if not _int(th) or not (1 <= th <= 3):
        errs.append("extra_problem_reserve.variety.number_reuse.threshold must be an integer from 1 "
                    "to 3 — three shared distinctive numbers at most")
    cw = nr.get("compared_with")
    if not isinstance(cw, list) or sorted(map(str, cw)) != sorted(COMPARED_WITH):
        errs.append("extra_problem_reserve.variety.number_reuse.compared_with must be exactly %s"
                    % list(COMPARED_WITH))
    ig = nr.get("ignores")
    if not isinstance(ig, list) or any(str(x) not in IGNORE_RULES for x in ig) \
            or len(set(map(str, ig))) != len(ig):
        errs.append("extra_problem_reserve.variety.number_reuse.ignores must be distinct names from %s"
                    % list(IGNORE_RULES))
    return errs


def variety_config(profile):
    reserve = (profile or {}).get("extra_problem_reserve") or {}
    v = reserve.get("variety") or {}
    nr = v.get("number_reuse") or {}
    return {
        "min_task_types": v.get("min_task_types", 3),
        "max_task_type_share": float(v.get("max_task_type_share", 0.5)),
        "threshold": nr.get("threshold", 3),
        "ignores": tuple(nr.get("ignores") or ()),
        "task_types": tuple(reserve.get("task_types") or TASK_TYPES),
        "levels": tuple(reserve.get("levels") or LEVELS),
        "min_per_objective": reserve.get("min_per_objective", 1),
        "min_total": reserve.get("min_total", MIN_TOTAL_FLOOR),
    }


def structured_block(profile, name):
    tf = teaching_format_of(profile) or {}
    return ((tf.get("structured_blocks") or {}).get(name) or {})


def week_map_decl(profile):
    """The week map's label and lead-in (corrective 002)."""
    tf = teaching_format_of(profile) or {}
    return tf.get("week_map") or {}


def stop_labels(profile):
    """(the in-place label, the week map's label) for places to stop."""
    sp = (teaching_format_of(profile) or {}).get("stopping_points") or {}
    return str(sp.get("label") or "A good place to stop"), str(sp.get("map_label") or
                                                                "Good places to stop")


def shared_example_reach(profile):
    """How many objectives' worked examples may use the shared example's numbers."""
    reach = (teaching_format_of(profile) or {}).get("shared_example_max_objectives")
    return reach if _int(reach) else SHARED_EXAMPLE_MAX_OBJECTIVES


def section_label(profile):
    """The word each objective section's heading opens with ("Objective")."""
    tf = teaching_format_of(profile) or {}
    return str(((tf.get("objective_spine") or {}).get("section_label")) or "Objective")


# =====================================================================================================
# the objective spine: which learning objective each section teaches
# =====================================================================================================

def objective_numbers(doc):
    """{objective scope_id: its number}, from the record's objective scopes."""
    out = {}
    for s in ((doc or {}).get("objective_scopes") or []):
        if isinstance(s, dict) and _int(s.get("order_index")):
            out[str(s.get("scope_id"))] = s.get("order_index")
    return out


def objective_claims(doc):
    """The body claims of the overview's learning objectives, in order: the spine itself."""
    for role in ((doc or {}).get("roles") or []):
        if isinstance(role, dict) and role.get("role_id") == OBJECTIVES_ROLE and \
                role.get("scope") == "guide":
            return [c for c in (role.get("claims") or [])
                    if isinstance(c, dict) and c.get("presentation") != "record_only"]
    return []


def objective_statement(doc, scope_id):
    """The printed statement of the objective an objective scope teaches ('' when unbound)."""
    for s in ((doc or {}).get("objective_scopes") or []):
        if isinstance(s, dict) and str(s.get("scope_id")) == str(scope_id):
            for c in objective_claims(doc):
                if str(c.get("claim_id")) == str(s.get("objective_claim")):
                    return " ".join(str(c.get("text") or "").split())
    return ""


def display_objective(text):
    """An objective's statement as the second edition prints it in a heading or a week-map row: the
    trailing semicolon or comma it carries as one item of the syllabus's list is dropped (2026-12-09).
    The record's text is unchanged, and the first edition prints it as before."""
    t = " ".join(str(text or "").split())
    while t and t[-1] in ";,":
        t = t[:-1].rstrip()
    return t


def printed_objective(doc, profile, scope_id):
    """The objective's statement as the guide prints it under `profile`: as recorded under the first
    edition, through `display_objective` under the second (a profile with wording limits)."""
    statement = objective_statement(doc, scope_id)
    return display_objective(statement) if wording_of(profile) is not None else statement


def objective_tags(objectives, numbers):
    """The numbers an extra problem's `objectives` names, in objective order, or None for 'any'."""
    if objectives == ANY_OBJECTIVE:
        return None
    nums = sorted(numbers.get(str(s), 0) for s in (objectives or []))
    return [n for n in nums if n]


def _and_list(items):
    items = [str(i) for i in items]
    if len(items) <= 1:
        return "".join(items)
    return "%s and %s" % (", ".join(items[:-1]), items[-1])


def objective_column(objectives, numbers):
    """The chooser's objective cell: '1', '1 and 3', or 'Any'."""
    tags = objective_tags(objectives, numbers)
    return "Any" if tags is None else _and_list(tags)


def objective_phrase(objectives, numbers, label="Objective"):
    """A card's objective line: 'Objective 1', 'Objectives 1 and 3', or 'Any objective'."""
    tags = objective_tags(objectives, numbers)
    if tags is None:
        return "Any %s" % label.lower()
    return "%s %s" % (label if len(tags) == 1 else label + "s", _and_list(tags))


# =====================================================================================================
# places to stop, takeaways, and the week map (corrective 002, items 1-3)
# =====================================================================================================
END_OF_OBJECTIVE = "at the end of the objective"
TAKEAWAY_END_RX = re.compile(r"[.?!][\"')\]]*$")


def examples_by_objective(doc):
    """{objective scope_id: [its worked examples, in record order]}."""
    out = {}
    for e in ((doc or {}).get("worked_examples") or []):
        if isinstance(e, dict):
            out.setdefault(str(e.get("objective_scope")), []).append(e)
    return out


def stop_positions(scope):
    """An objective scope's marked places to stop, as the record lists them."""
    stops = (scope or {}).get("stopping_points") if isinstance(scope, dict) else None
    return [str(s) for s in stops] if isinstance(stops, list) else []


def stop_words(position, examples):
    """The words for one place to stop: 'after the lecture' or 'after Example k' (k is the example's
    number inside its objective, as its heading prints it)."""
    if position == STOP_AFTER_LECTURE:
        return "after the lecture"
    for k, e in enumerate(examples or [], 1):
        if str(e.get("example_id")) == position:
            return "after Example %d" % k
    return "after %s" % position


def stop_line(profile, position, examples):
    """The one line a place to stop prints in place: '<label>: after Example 1'."""
    return "%s: %s" % (stop_labels(profile)[0], stop_words(position, examples))


def stopping_point_problems(doc):
    """Every malformed place to stop: each is 'lecture' or the id of one of THIS objective's worked
    examples, listed once, in the order the section prints them (the lecture first, then the examples
    in their order). Places to stop carry no free text, so they cannot name a day, a class count, or
    minutes."""
    errs = []
    by_objective = examples_by_objective(doc)
    for i, s in enumerate((doc or {}).get("objective_scopes") or []):
        if not isinstance(s, dict) or "stopping_points" not in s:
            continue
        tag = "objective_scopes[%d].stopping_points" % i
        stops = s.get("stopping_points")
        if not isinstance(stops, list) or not stops or any(not isinstance(x, str) for x in stops):
            errs.append("%s must be a non-empty list of places to stop ('lecture', or one of this "
                        "objective's worked-example ids)" % tag)
            continue
        if len(set(stops)) != len(stops):
            errs.append("%s names a place to stop twice" % tag)
        sequence = [STOP_AFTER_LECTURE] + [str(e.get("example_id")) for e in
                                           by_objective.get(str(s.get("scope_id")), [])]
        known = [x for x in stops if x in sequence]
        for x in stops:
            if x not in sequence:
                errs.append("%s names %r, which is neither the lecture nor one of this objective's own "
                            "worked examples — a place to stop is after the objective's lecture or "
                            "after one of its worked examples" % (tag, x))
        if known != sorted(known, key=sequence.index):
            errs.append("%s is not in the order the section prints them (the lecture first, then the "
                        "worked examples in their order)" % tag)
    return errs


def takeaway_problems(text, where):
    """A takeaway is written as a full sentence: at least TAKEAWAY_MIN_WORDS words, ending with a full
    stop, a question mark, or an exclamation mark, which may sit inside a closing quote or bracket,
    straight or curly (corrective 003). A structural check, never a judgment of it."""
    blob = straight(text)
    if len(blob.split()) < TAKEAWAY_MIN_WORDS or not TAKEAWAY_END_RX.search(blob):
        return ["%s is not written as a full sentence (at least %d words, ending with a full stop, a "
                "question mark, or an exclamation mark) — a takeaway is something a student can say "
                "back in a sentence" % (where, TAKEAWAY_MIN_WORDS)]
    return []


def _role_label(profile, role_id, fallback):
    for r in ((profile or {}).get("roles") or []):
        if isinstance(r, dict) and r.get("role_id") == role_id:
            return str(r.get("label") or fallback)
    return fallback


def warm_up_topic(doc, scope_id):
    """The topic one objective's warm-up carries for the week map ('' when none)."""
    for role in ((doc or {}).get("roles") or []):
        if isinstance(role, dict) and role.get("role_id") == WARM_UP_ROLE and \
                str(role.get("scope")) == str(scope_id):
            for c in (role.get("claims") or []):
                if isinstance(c, dict) and c.get("topic"):
                    return " ".join(str(c.get("topic")).split())
    return ""


def week_map(doc, profile):
    """THE WEEK MAP, composed from the record and never authored: for each learning objective in
    order, its number and statement, then one line each for its warm-up topic, its worked examples by
    title, its quick check, and its places to stop (the end of the objective always counts). A part
    with nothing to name prints no line (corrective 003): a warm-up recorded not_applicable has no
    topic, so its objective's map carries no warm-up line rather than an empty one. Returns
    [{"scope_id", "heading", "lines": [(label, text)]}]; both composers and the rendered check read it,
    so the Markdown, the HTML, and the check can never disagree."""
    numbers = objective_numbers(doc)
    label = section_label(profile)
    by_objective = examples_by_objective(doc)
    checks = {}
    for q in ((doc or {}).get("quick_checks") or []):
        if isinstance(q, dict):
            checks.setdefault(str(q.get("objective_scope")), q)
    stop_label = stop_labels(profile)[1]
    out = []
    for s in ((doc or {}).get("objective_scopes") or []):
        if not isinstance(s, dict):
            continue
        sid = str(s.get("scope_id"))
        examples = by_objective.get(sid, [])
        lines = [(_role_label(profile, WARM_UP_ROLE, "Warm-up"), warm_up_topic(doc, sid)),
                 (_role_label(profile, WORKED_EXAMPLES_ROLE, "Worked examples"),
                  "; ".join("Example %d, %s" % (k, " ".join(str(e.get("title") or "").split()))
                            for k, e in enumerate(examples, 1))),
                 (_role_label(profile, QUICK_CHECK_ROLE, "Quick check"),
                  " ".join(str((checks.get(sid) or {}).get("topic") or "").split())),
                 (stop_label, "; ".join([stop_words(p, examples) for p in stop_positions(s)] +
                                        [END_OF_OBJECTIVE]))]
        lines = [(lab, text) for lab, text in lines if text]
        out.append({"scope_id": sid,
                    "heading": "%s %s: %s" % (label, numbers.get(sid, "?"), objective_statement(doc, sid)),
                    "lines": lines})
    return out


def week_map_texts(doc, profile):
    """The week map's printed strings, labeled, for the neutral-wording screen (read as prose: the map
    names no day, meeting pattern, clock time, or minute or hour figure)."""
    out = []
    for entry in week_map(doc, profile):
        for lab, text in entry["lines"]:
            out.append(("the week map (%s, %s)" % (entry["scope_id"], lab), text))
    return out


# =====================================================================================================
# the shared example's reach (corrective 002, item 12)
# =====================================================================================================

def example_data_texts(example):
    """The texts that state a worked example's data: its statement and its table — the same reading
    the number-reuse rule takes of an extra problem's prompt and table."""
    return [str(example.get("statement") or "")] + table_texts(example.get("table"))


def examples_using_shared(examples, shared_texts, threshold=3, ignores=IGNORE_RULES):
    """[(example, shared distinctive values)] for every worked example whose data share `threshold` or
    more distinctive numbers with the shared example: such an example uses the shared example."""
    theirs = distinctive_numbers(shared_texts, ignores)
    out = []
    for e in examples or []:
        if isinstance(e, dict):
            shared = distinctive_numbers(example_data_texts(e), ignores) & theirs
            if len(shared) >= threshold:
                out.append((e, shared))
    return out


def shared_reach_problems(examples, shared_texts, objective_ids, reach, threshold=3,
                          ignores=IGNORE_RULES):
    """The shared example opens worked examples in at most `reach` objectives; every objective past
    that limit, in objective order, is refused by name."""
    users = examples_using_shared(examples, shared_texts, threshold, ignores)
    objectives = []
    for sid in objective_ids:
        if any(str(e.get("objective_scope")) == sid for e, _v in users):
            objectives.append(sid)
    errs = []
    for sid in objectives[reach:]:
        mine = [e for e, _v in users if str(e.get("objective_scope")) == sid]
        errs.append("SHARED EXAMPLE OVERUSED: worked example(s) %s of objective %r share %d or more "
                    "distinctive numbers with the shared example (%s), so the shared example would "
                    "open worked examples in %d objectives (%s); it may appear in at most %d — give "
                    "this objective's examples data of their own (a structural check, not a judgment "
                    "of the examples)"
                    % (", ".join(str(e.get("example_id")) for e in mine), sid, threshold,
                       _show(set().union(*[v for e, v in users
                                           if str(e.get("objective_scope")) == sid])),
                       len(objectives), ", ".join(objectives), reach))
    return errs


# =====================================================================================================
# the print-profile declaration
# =====================================================================================================

def print_layout_problems(d):
    """Everything wrong with a print profile's `layout` declaration (the flowing layout)."""
    errs = []
    lay = d.get("layout")
    if not isinstance(lay, dict):
        return ["layout must be a mapping"]
    # (0.2.0) the calm layout is switched on by `presentation` alone; its keys mean nothing without it
    calm = "presentation" in lay
    for k in lay:
        if str(k) not in LAYOUT_KEYS + LAYOUT_V2_KEYS:
            errs.append("layout carries unknown key %r; the layout declaration is closed" % k)
        elif str(k) in LAYOUT_V2_KEYS and not calm:
            errs.append("layout.%s belongs to the calm layout and needs layout.presentation: %s"
                        % (k, CALM_PRESENTATION))
    if calm:
        errs.extend(_calm_layout_problems(d, lay))
    if lay.get("flow") != FLOW_ID:
        errs.append("layout.flow must be the closed literal %r (found %r)" % (FLOW_ID, lay.get("flow")))
    for k in LAYOUT_TRUE_KEYS:
        if lay.get(k) is not True:
            errs.append("layout.%s must be exactly true — one column; the objective sections follow "
                        "the overview directly and flow one after another; the extra problems follow "
                        "them on a new page; table cells wrap; the week map stays on one page; and an "
                        "extra problem's solution stays with its common wrong turn" % k)
    lh = lay.get("body_line_height")
    if not _num(lh) or not (1.2 <= float(lh) <= 1.8):
        errs.append("layout.body_line_height must be a number from 1.2 to 1.8")
    core = " ".join(str((d.get("extent") or {}).get("core_pages") or "").lower().split())
    if "overview" not in core or "learning objective" not in core:
        errs.append("extent.core_pages must state the flowing layout's preference: the week overview, "
                    "then the learning objectives' sections")
    strip = " ".join(str((d.get("clean_output") or {}).get("identification_strip") or "").lower()
                     .split())
    if "never a section label" not in strip:
        errs.append("clean_output.identification_strip must say the strip names no section — one "
                    "guide serves every section of the course")
    ty = d.get("typography") or {}
    if calm:
        # (0.2.0) the calm layout's floor is its own: it fits by fewer words and calmer blocks, and
        # its body is the first format's 9.8 pt over the 9.5 pt floor
        if not _num(ty.get("body_min_pt")) or float(ty.get("body_min_pt")) < CALM_BODY_MIN_FLOOR_PT:
            errs.append("a calm-layout print profile holds body type to at least %.1f pt "
                        "(typography.body_min_pt found %r)"
                        % (CALM_BODY_MIN_FLOOR_PT, ty.get("body_min_pt")))
    elif not _num(ty.get("body_min_pt")) or float(ty.get("body_min_pt")) < FLOWING_BODY_MIN_FLOOR_PT:
        errs.append("a flowing-layout print profile holds body type to at least %.1f pt "
                    "(typography.body_min_pt found %r) — body type larger than the first format's"
                    % (FLOWING_BODY_MIN_FLOOR_PT, ty.get("body_min_pt")))
    return errs


# =====================================================================================================
# numbers: extraction, the ignore rules, and the reuse comparison
# =====================================================================================================
# A number token is a run of digits — optionally with thousands commas and a decimal part, or a bare
# leading-dot decimal — that is not glued to a letter, digit, underscore, or dot on either side. So
# "X1", "e2", "3rd", and "v1.2" yield nothing; "1,250", "0.25", ".25", "85%", and "$40" yield one
# number each; a sign is ignored. The comparison is by exact value, so 0.25 and .25 are one number
# and 1,250 and 1250 are one number.
_NUMBER_TOKEN_RX = re.compile(r"(?<![\w.])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?![\w])"
                              r"|(?<![\w.])\.\d+(?![\w])")


def number_tokens(text):
    """[(token_text, Fraction)] for every number token in one string."""
    out = []
    for m in _NUMBER_TOKEN_RX.finditer(str(text or "")):
        tok = m.group(0)
        try:
            out.append((tok, Fraction(tok.replace(",", ""))))
        except (ValueError, ZeroDivisionError):
            continue
    return out


def _one_significant_digit(token):
    digits = token.replace(",", "").replace(".", "").lstrip("0").rstrip("0")
    return len(digits) == 1


def is_distinctive(token, value, ignores=IGNORE_RULES):
    """A number counts toward reuse unless an ignore rule the profile declares covers it:
      * small_integers_up_to_ten — a whole number from 0 to 10 (counts, scale points, "three
        conditions"), which every setting legitimately shares;
      * one_significant_digit_figures — a round figure with exactly one nonzero digit (20, 300,
        5,000, 0.5, 0.05): sample sizes and rates are routinely chosen round, so sharing one is not
        evidence of copying.
    Everything else — 18, 52, 68, 0.25, 1995, 44.95 — is distinctive."""
    if "small_integers_up_to_ten" in ignores and value.denominator == 1 and abs(value) <= 10:
        return False
    if "one_significant_digit_figures" in ignores and _one_significant_digit(token):
        return False
    return True


def distinctive_numbers(texts, ignores=IGNORE_RULES):
    """The set of distinctive values (Fractions) across an iterable of strings."""
    found = set()
    for text in texts:
        for tok, value in number_tokens(text):
            if is_distinctive(tok, value, ignores):
                found.add(value)
    return found


def _show(values):
    def one(v):
        if v.denominator == 1:
            return str(v.numerator)
        return format(float(v), "g")
    return ", ".join(one(v) for v in sorted(values))


def table_texts(table):
    out = []
    if isinstance(table, dict):
        for h in table.get("header") or []:
            out.append(str(h))
        for row in table.get("rows") or []:
            if isinstance(row, list):
                out.extend(str(c) for c in row)
    return out


def example_texts(example):
    """Every printed string of one worked example, in reading order."""
    out = [str(example.get(k) or "") for k in ("title", "setting", "statement")]
    out += table_texts(example.get("table"))
    for step in example.get("steps") or []:
        if isinstance(step, dict):
            out += [str(step.get("title") or ""), str(step.get("text") or "")]
            # (0.2.0) a step's own table; a first-edition record carries none, so nothing changes
            if "table" in step:
                out += table_texts(step.get("table"))
    out += ask_texts(example)
    out += [str(example.get(k) or "") for k in ("answer", "emphasize", "common_error")]
    return out


def asks_of(example):
    """A worked example's questions for the class that are mappings, in order; [] when it carries none
    or when `ask_the_class` is not a list at all (corrective 003: a malformed value is the document
    checker's to refuse by name, so nothing here raises on it)."""
    asks = example.get("ask_the_class") if isinstance(example, dict) else None
    return [q for q in asks if isinstance(q, dict)] if isinstance(asks, list) else []


def ask_texts(example):
    """The printed strings of a worked example's questions for the class (corrective 002)."""
    out = []
    for q in asks_of(example):
        out += [str(q.get("question") or ""), str(q.get("expected_answer") or "")]
    return out


def ask_at(example, position):
    """The questions for the class that print at one place: after step k (an integer), or after the
    steps (None)."""
    return [q for q in asks_of(example) if q.get("at_step") == position]


def table_kind(example):
    """A worked example's table kind: 'data' (printed with the problem) or 'result' (after the steps,
    before the answer); None when the example carries no table."""
    table = (example or {}).get("table")
    return str(table.get("kind")) if isinstance(table, dict) else None


def problem_texts(problem):
    """Every printed string of one extra problem."""
    out = [str(problem.get(k) or "") for k in ("title", "setting", "prompt")]
    out += table_texts(problem.get("table"))
    out += [str(problem.get(k) or "") for k in ("walkthrough", "wrong_turn", "follow_up")]
    out += data_source_texts(problem)
    # (0.2.0) a problem's lettered parts; a first-edition record carries none, so nothing changes
    out += part_texts(problem)
    return out


def data_source_texts(problem):
    """A real-data problem's source (corrective 002): its citation and its note."""
    ds = (problem or {}).get("data_source")
    return [str(ds.get(k) or "") for k in DATA_SOURCE_KEYS] if isinstance(ds, dict) else []


def data_source_line(problem):
    """The one line a real-data problem prints under itself: 'Data: <citation> <note>' (without the
    label), or '' when the problem names no source."""
    ds = (problem or {}).get("data_source")
    if not isinstance(ds, dict):
        return ""
    citation = " ".join(str(ds.get("citation") or "").split())
    note = " ".join(str(ds.get("note") or "").split())
    if citation and citation[-1:] not in ".?!":
        citation += "."
    return (citation + (" " + note if note else "")).strip()


def problem_data_texts(problem):
    """The texts that state a problem's GIVEN data: its prompt and its table."""
    return [str(problem.get("prompt") or "")] + table_texts(problem.get("table"))


def number_reuse_problems(problems, sources, threshold=3, ignores=IGNORE_RULES):
    """Every extra problem that shares `threshold` or more distinct distinctive numbers with one
    source. `sources` is [(label, [texts])]. Returns a list of strings."""
    errs = []
    prepared = [(label, distinctive_numbers(texts, ignores)) for label, texts in sources]
    for p in problems or []:
        if not isinstance(p, dict):
            continue
        mine = distinctive_numbers(problem_data_texts(p), ignores)
        for label, theirs in prepared:
            shared = mine & theirs
            if len(shared) >= threshold:
                errs.append("NUMBER REUSE: extra problem %s shares %d distinctive numbers (%s) with %s "
                            "— an extra problem uses data of its own, never the week's worked "
                            "examples, the shared example, or the page's examples (a structural "
                            "check, not a judgment of the problem)"
                            % (str(p.get("problem_id")).upper(), len(shared), _show(shared), label))
    return errs


def setting_key(text):
    """The comparison form of a setting label: case-folded, punctuation dropped, spaces collapsed."""
    return " ".join(re.sub(r"[^0-9a-z]+", " ", str(text or "").casefold()).split())


def setting_problems(problems, examples):
    """Every extra problem whose setting repeats another extra problem's or a worked example's."""
    errs = []
    seen = {}
    example_settings = {}
    for e in examples or []:
        if isinstance(e, dict) and setting_key(e.get("setting")):
            example_settings.setdefault(setting_key(e.get("setting")), str(e.get("example_id")))
    for p in problems or []:
        if not isinstance(p, dict):
            continue
        key = setting_key(p.get("setting"))
        pid = str(p.get("problem_id")).upper()
        if not key:
            continue
        if key in seen:
            errs.append("REPEATED SETTING: extra problems %s and %s share the setting %r — every "
                        "extra problem's setting differs from every other's (a structural check, not "
                        "a judgment of the problem)" % (seen[key], pid, p.get("setting")))
        else:
            seen[key] = pid
        if key in example_settings:
            errs.append("REPEATED SETTING: extra problem %s uses the setting %r of worked example %s — "
                        "an extra problem's setting differs from every worked example's"
                        % (pid, p.get("setting"), example_settings[key]))
    return errs


def task_type_problems(problems, min_types=3, max_share=0.5):
    """At least `min_types` task types, and no one type covering more than `max_share`."""
    errs = []
    types = [str(p.get("task_type")) for p in (problems or []) if isinstance(p, dict)]
    if not types:
        return errs
    distinct = sorted(set(types))
    if len(distinct) < min_types:
        errs.append("TOO FEW TASK TYPES: the week's extra problems use %d task type(s) (%s); the rule "
                    "is at least %d (a structural check, not a judgment of the problems)"
                    % (len(distinct), ", ".join(distinct), min_types))
    for t in distinct:
        n = types.count(t)
        if Fraction(n, len(types)) > Fraction(str(max_share)):
            errs.append("ONE TASK TYPE DOMINATES: %d of the week's %d extra problems are %r; no single "
                        "type may cover more than %s of them (a structural check, not a judgment of the "
                        "problems)" % (n, len(types), t, _share_words(max_share)))
    return errs


def _share_words(share):
    return "half" if Fraction(str(share)) == Fraction(1, 2) else "%s" % share


# =====================================================================================================
# small shared structures: tables, steps, and stated results
# =====================================================================================================

def table_problems(table, where, max_cols=6, max_rows=10, keys=TABLE_KEYS):
    errs = []
    # (corrective 003: compared as a set of text keys, so a malformed key of another type is refused by
    # name instead of raising while the keys are sorted)
    if not isinstance(table, dict) or len(table) != len(keys) or \
            any(not isinstance(k, str) or k not in keys for k in table):
        return ["%s.table must be exactly {%s}%s" % (
            where, ", ".join(keys), "" if "kind" not in keys else
            " — a worked example's table says whether it is data, printed with the problem, or a "
            "result, printed after the steps and before the answer")]
    if "kind" in keys and table.get("kind") not in TABLE_KINDS:
        errs.append("%s.table.kind %r is outside %s" % (where, table.get("kind"), list(TABLE_KINDS)))
    header = table.get("header")
    rows = table.get("rows")
    if not isinstance(header, list) or not (2 <= len(header) <= max_cols):
        errs.append("%s.table.header must hold 2 to %d cells" % (where, max_cols))
        header = []
    if not isinstance(rows, list) or not (1 <= len(rows) <= max_rows):
        errs.append("%s.table.rows must hold 1 to %d rows" % (where, max_rows))
        rows = []
    for i, cell in enumerate(header):
        if not isinstance(cell, (str, int, float)) or isinstance(cell, bool):
            errs.append("%s.table.header[%d] is not text or a number" % (where, i))
    for r, row in enumerate(rows):
        if not isinstance(row, list) or (header and len(row) != len(header)):
            errs.append("%s.table.rows[%d] does not match the header width" % (where, r))
            continue
        for c, cell in enumerate(row):
            if not isinstance(cell, (str, int, float)) or isinstance(cell, bool):
                errs.append("%s.table.rows[%d][%d] is not text or a number" % (where, r, c))
    return errs


def carries_numbers(texts):
    return any(re.search(r"\d", str(t or "")) for t in texts)


def stated_result_problems(entries, texts, where):
    """Every declared arithmetic result that the printed text never states. An evidence entry whose
    result appears nowhere in the steps or the solution proves arithmetic about nothing the reader
    sees, so each declared value (`equals`, or the rounded `approx`) must equal a number the text
    states. Values compare exactly, so .253 and 0.253 agree and 1,250 and 1250 agree."""
    errs = []
    stated = set()
    for text in texts:
        for _tok, value in number_tokens(text):
            stated.add(value)
    for i, entry in enumerate(entries or []):
        if not isinstance(entry, dict):
            continue
        declared = entry.get("equals", entry.get("approx"))
        if not _num(declared):
            continue
        value = Fraction(str(declared))
        if value not in stated and -value not in stated:
            errs.append("%s arithmetic_evidence[%d] declares the result %s, which the printed text "
                        "never states — evidence is checked against the numbers the reader sees"
                        % (where, i, declared))
    return errs


_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September",
           "October", "November", "December")


def long_date(iso):
    """A schedule date in words ("September 21, 2099"); the raw value where it is not an ISO date.
    The month names are fixed, so the words never depend on a machine's locale."""
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", str(iso or ""))
    if not m or not (1 <= int(m.group(2)) <= 12):
        return str(iso)
    return "%s %d, %s" % (_MONTHS[int(m.group(2)) - 1], int(m.group(3)), m.group(1))


def week_span(plan):
    """The week's date range from the plan's own week boundaries (the schedule's week row), in words.
    It is the same for every section that shares the course calendar; it never names a meeting."""
    pweek = (plan or {}).get("week") or {}
    return "%s to %s" % (long_date(pweek.get("start_date")), long_date(pweek.get("end_date")))


def teaching_chooser_rows(problems_block, numbers_by_scope):
    """The DERIVED chooser of the teaching format: id, setting, task, level, and the objective it
    practices, one row per problem in card order, from the cards alone."""
    rows = []
    for p in problems_block or []:
        if not isinstance(p, dict):
            continue
        rows.append({
            "display_id": str(p.get("problem_id") or "").upper(),
            "title": str(p.get("title") or ""),
            "setting": str(p.get("setting") or ""),
            "task": str(p.get("task_type") or "").capitalize(),
            "level": str(p.get("level") or "").capitalize(),
            "objective": objective_column(p.get("objectives"), numbers_by_scope),
        })
    return rows


# =====================================================================================================
# THE SECOND EDITION (0.2.0): the calm layout, and the record features and wording limits it adds
# =====================================================================================================
# A print profile switches the calm layout on with `layout.presentation: calm_v2`. A content profile
# admits the record features below, and holds the record's drafted wording to its declared limits,
# with `teaching_format.record_features` and `teaching_format.wording`, both or neither. A
# first-edition profile declares none of them, and nothing here changes what it composes, checks, or
# reports.
CALM_PRESENTATION = "calm_v2"
LAYOUT_V2_KEYS = ("presentation", "week_map_table", "running_header", "page_x_of_y",
                  "cards_kept_whole", "examples_break_between_steps", "trailing_notes_sheet")
LAYOUT_V2_TRUE_KEYS = ("week_map_table", "running_header", "page_x_of_y", "cards_kept_whole")
CALM_BODY_MIN_FLOOR_PT = 9.5
CAUSAL_DIAGRAM = "causal_diagram"
# the record features, in this order, exactly
RECORD_FEATURES = ("example_setting_printed", "step_tables", "problem_parts", "causal_diagrams")
PROBLEM_PARTS_FIELD = "parts"
PART_KEYS = ("label", "prompt", "walkthrough")
PART_LABELS = ("a", "b", "c", "d", "e", "f")
MIN_PARTS = 2
STEP_KEYS_V2 = STEP_KEYS + ("table",)
# the wording limits, in words: (field, budget ceiling, cap ceiling). A profile may declare any limit
# lower (stricter) and none higher. A budget warns in the run report; a cap refuses at production.
WORDING_LIMITS = (
    ("takeaway_words", 18, 26),
    ("warm_up_board_words", 30, 45),
    ("listen_for_words", 30, 45),
    ("lecture_beat_words", 40, 60),
    ("lecture_board_words", 30, 50),
    ("example_statement_words", 60, 90),
    ("example_step_words", 30, 45),
    ("ask_question_words", 30, 45),
    ("ask_answer_words", 30, 45),
    ("example_answer_words", 35, 55),
    ("emphasize_words", 22, 35),
    ("common_error_words", 22, 35),
    ("whole_example_words", 300, 420),
    ("confusion_reply_words", 25, 35),
    ("quick_check_question_words", 40, 60),
    ("quick_check_answer_words", 35, 50),
    ("extra_prompt_words", 80, 110),
    ("solution_words", 130, 190),
    ("solution_part_words", 45, 65),
    ("wrong_turn_words", 20, 30),
)
# the whole guide has a budget and no cap
WHOLE_GUIDE_BUDGET = ("whole_guide_words", 8000)
# the counted limits, each a cap: (key, ceiling)
WORDING_COUNTS = (("lecture_beats", 5), ("example_steps", 6), ("step_table_rows", 8),
                  ("step_table_columns", 5), ("problem_parts", 6))
WORDING_KEYS = ("counting", "budgets", "caps", "counts")
# how a word is counted: a whitespace-separated token of a drafted text; a table's cells are never
# counted (a table is bounded by its rows and columns instead)
WORD_COUNTING = "whitespace_separated_tokens_outside_tables"
# the causal diagram's closed grammar
CAUSAL_PAYLOAD_KEYS = ("nodes", "edges")
CAUSAL_NODE_KEYS = ("node_id", "label")
CAUSAL_EDGE_KEYS = ("from", "to", "label", "in_question")
CAUSAL_NODES = (2, 6)
CAUSAL_EDGES = (1, 8)
CAUSAL_NODE_ID_RX = re.compile(r"^[a-z][a-z0-9_]{0,15}$")
MAX_CAUSAL_LABEL = 48
MAX_CAUSAL_EDGE_LABEL = 28
CAUSAL_IN_QUESTION_WORDS = "in question"


def calm_layout_of(print_profile):
    """The print profile's `layout` declaration when it switches the CALM layout on, else None."""
    lay = flowing_layout_of(print_profile)
    if isinstance(lay, dict) and lay.get("presentation") == CALM_PRESENTATION:
        return lay
    return None


def _calm_layout_problems(d, lay):
    errs = []
    if lay.get("presentation") != CALM_PRESENTATION:
        errs.append("layout.presentation must be the closed literal %r (found %r)"
                    % (CALM_PRESENTATION, lay.get("presentation")))
    for k in LAYOUT_V2_TRUE_KEYS:
        if lay.get(k) is not True:
            errs.append("layout.%s must be exactly true under the calm layout — the week map prints as "
                        "one table on the first page, every page after the first carries a running "
                        "header, every page carries its page number of the total, and an extra "
                        "problem and an objective's heading are kept whole" % k)
    if not isinstance(lay.get("examples_break_between_steps"), bool):
        errs.append("layout.examples_break_between_steps must be true or false — true lets a worked "
                    "example continue on the next page between two of its steps, its opening kept "
                    "with its first step and each step kept whole; false keeps every example whole")
    if not isinstance(lay.get("trailing_notes_sheet"), bool):
        errs.append("layout.trailing_notes_sheet must be true or false — one optional sheet of ruled "
                    "lines after the extra problems, in place of the notes boxes")
    return errs


def record_features_of(profile):
    """The second edition's record features a content profile admits (empty for the first edition)."""
    tf = teaching_format_of(profile) or {}
    feats = tf.get("record_features")
    return tuple(str(f) for f in feats) if isinstance(feats, list) else ()


def has_feature(profile, feature):
    return feature in record_features_of(profile)


def wording_of(profile):
    """The content profile's `teaching_format.wording` declaration, or None (the first edition)."""
    tf = teaching_format_of(profile) or {}
    w = tf.get("wording")
    return w if isinstance(w, dict) else None


def problem_fields_for(profile):
    """The closed extra-problem grammar the profile admits: the first edition's, plus `parts` when the
    profile admits lettered parts."""
    return PROBLEM_FIELDS + ((PROBLEM_PARTS_FIELD,) if has_feature(profile, "problem_parts") else ())


def step_keys_for(profile):
    return STEP_KEYS_V2 if has_feature(profile, "step_tables") else STEP_KEYS


def wording_counts(profile):
    counts = (wording_of(profile) or {}).get("counts") or {}
    return {k: (counts.get(k) if _int(counts.get(k)) else ceiling) for k, ceiling in WORDING_COUNTS}


def second_edition_profile_problems(d):
    """Everything wrong with a content profile's second-edition declarations (none when it declares
    neither)."""
    tf = (d or {}).get("teaching_format")
    if not isinstance(tf, dict):
        return []
    has_f, has_w = "record_features" in tf, "wording" in tf
    if not has_f and not has_w:
        return []
    errs = []
    if has_f != has_w:
        errs.append("teaching_format declares %s without %s — the second edition's record features "
                    "and its wording limits arrive together"
                    % (("record_features", "wording") if has_f else ("wording", "record_features")))
    if has_f:
        feats = tf.get("record_features")
        if not isinstance(feats, list) or tuple(feats) != RECORD_FEATURES:
            errs.append("teaching_format.record_features must be exactly %s (found %r)"
                        % (list(RECORD_FEATURES), feats))
    if has_w:
        errs.extend(wording_declaration_problems(tf.get("wording")))
    return errs


def wording_declaration_problems(w):
    """Everything wrong with a `teaching_format.wording` declaration."""
    if not isinstance(w, dict):
        return ["teaching_format.wording must be a mapping"]
    errs = []
    for k in w:
        if str(k) not in WORDING_KEYS:
            errs.append("teaching_format.wording carries unknown key %r; the declaration is closed" % k)
    if w.get("counting") != WORD_COUNTING:
        errs.append("teaching_format.wording.counting must be the closed literal %r — a word is a "
                    "whitespace-separated token of a drafted text, and a table's cells are never "
                    "counted" % WORD_COUNTING)
    budgets, caps, counts = w.get("budgets"), w.get("caps"), w.get("counts")
    want_b = sorted([f for f, _b, _c in WORDING_LIMITS] + [WHOLE_GUIDE_BUDGET[0]])
    want_c = sorted(f for f, _b, _c in WORDING_LIMITS)
    want_n = sorted(k for k, _n in WORDING_COUNTS)
    if not isinstance(budgets, dict) or sorted(str(k) for k in budgets) != want_b:
        errs.append("teaching_format.wording.budgets must declare exactly %s" % want_b)
    if not isinstance(caps, dict) or sorted(str(k) for k in caps) != want_c:
        errs.append("teaching_format.wording.caps must declare exactly %s — the whole guide has a "
                    "budget and no cap" % want_c)
    if not isinstance(counts, dict) or sorted(str(k) for k in counts) != want_n:
        errs.append("teaching_format.wording.counts must declare exactly %s" % want_n)
    if errs:
        return errs
    for f, b_ceiling, c_ceiling in WORDING_LIMITS:
        b, c = budgets.get(f), caps.get(f)
        if not _int(b) or not (1 <= b <= b_ceiling):
            errs.append("teaching_format.wording.budgets.%s must be a whole number from 1 to %d — a "
                        "profile may hold its wording tighter than the format, never looser (found %r)"
                        % (f, b_ceiling, b))
        if not _int(c) or not (1 <= c <= c_ceiling):
            errs.append("teaching_format.wording.caps.%s must be a whole number from 1 to %d — a "
                        "profile may hold its wording tighter than the format, never looser (found %r)"
                        % (f, c_ceiling, c))
        if _int(b) and _int(c) and b > c:
            errs.append("teaching_format.wording.budgets.%s (%d) is above its cap (%d)" % (f, b, c))
    gb = budgets.get(WHOLE_GUIDE_BUDGET[0])
    if not _int(gb) or not (1 <= gb <= WHOLE_GUIDE_BUDGET[1]):
        errs.append("teaching_format.wording.budgets.%s must be a whole number from 1 to %d (found %r)"
                    % (WHOLE_GUIDE_BUDGET[0], WHOLE_GUIDE_BUDGET[1], gb))
    for k, ceiling in WORDING_COUNTS:
        v = counts.get(k)
        if not _int(v) or not (1 <= v <= ceiling):
            errs.append("teaching_format.wording.counts.%s must be a whole number from 1 to %d (found "
                        "%r)" % (k, ceiling, v))
    if _int(counts.get("problem_parts")) and counts.get("problem_parts") < MIN_PARTS:
        errs.append("teaching_format.wording.counts.problem_parts must admit at least %d parts"
                    % MIN_PARTS)
    return errs


# --- the record features: a step's table, a problem's parts --------------------------------------------

def part_texts(problem):
    """The printed strings of a problem's lettered parts (corrective-free: [] when it carries none)."""
    parts = (problem or {}).get(PROBLEM_PARTS_FIELD) if isinstance(problem, dict) else None
    out = []
    for p in (parts if isinstance(parts, list) else []):
        if isinstance(p, dict):
            out += [str(p.get("prompt") or ""), str(p.get("walkthrough") or "")]
    return out


def parts_of(problem):
    parts = (problem or {}).get(PROBLEM_PARTS_FIELD) if isinstance(problem, dict) else None
    return [p for p in parts if isinstance(p, dict)] if isinstance(parts, list) else []


def step_table_problems(step, where, profile):
    """Everything wrong with one step's optional table: the bare {header, rows} grammar, bounded by
    the profile's counted limits, with no cell that breaks a line or carries a '|'."""
    counts = wording_counts(profile)
    errs = table_problems(step.get("table"), where, max_cols=counts["step_table_columns"],
                          max_rows=counts["step_table_rows"], keys=TABLE_KEYS)
    for k, cell in enumerate(table_texts(step.get("table"))):
        if "|" in cell or "\n" in cell.strip():
            errs.append("%s.table cell %d carries a line break or a '|'" % (where, k))
    return errs


def problem_parts_problems(problem, where, profile):
    """Everything wrong with an extra problem's lettered parts: 2 to the profile's count, lettered
    a, b, c, ... in order, each a prompt and its solution."""
    parts = problem.get(PROBLEM_PARTS_FIELD)
    limit = wording_counts(profile)["problem_parts"]
    if not isinstance(parts, list) or not (MIN_PARTS <= len(parts) <= limit):
        return ["%s.parts must hold %d to %d lettered parts" % (where, MIN_PARTS, limit)]
    errs = []
    for i, p in enumerate(parts):
        ptag = "%s.parts[%d]" % (where, i)
        if not isinstance(p, dict) or sorted(str(k) for k in p) != sorted(PART_KEYS):
            errs.append("%s must be exactly {%s}" % (ptag, ", ".join(PART_KEYS)))
            continue
        if p.get("label") != PART_LABELS[i]:
            errs.append("%s.label must be %r — the parts are lettered a, b, c, ... in order"
                        % (ptag, PART_LABELS[i]))
        for f in ("prompt", "walkthrough"):
            v = p.get(f)
            if not isinstance(v, str) or not v.strip():
                errs.append("%s.%s must be non-empty text" % (ptag, f))
            elif len(v) > MAX_PROBLEM_TEXT:
                errs.append("%s.%s is longer than %d characters" % (ptag, f, MAX_PROBLEM_TEXT))
    return errs


# --- the causal diagram ------------------------------------------------------------------------------

def causal_diagram_problems(payload, tag):
    """Everything wrong with a causal diagram's payload: 2-6 named nodes, 1-8 arrows between them, no
    arrow from a node to itself, no arrow twice, and no cycle; an arrow may carry a short label and may
    be marked as the link in question."""
    errs = []
    if not isinstance(payload, dict):
        return ["%s carries no payload mapping" % tag]
    for k in payload:
        if str(k) not in CAUSAL_PAYLOAD_KEYS:
            errs.append("%s payload carries unknown key %r; the primitive grammar is closed" % (tag, k))
    nodes, edges = payload.get("nodes"), payload.get("edges")
    if not isinstance(nodes, list) or not (CAUSAL_NODES[0] <= len(nodes) <= CAUSAL_NODES[1]):
        return errs + ["%s causal_diagram needs %d-%d nodes" % (tag, CAUSAL_NODES[0], CAUSAL_NODES[1])]
    if not isinstance(edges, list) or not (CAUSAL_EDGES[0] <= len(edges) <= CAUSAL_EDGES[1]):
        return errs + ["%s causal_diagram needs %d-%d arrows" % (tag, CAUSAL_EDGES[0], CAUSAL_EDGES[1])]
    ids = []
    for i, n in enumerate(nodes):
        if not isinstance(n, dict) or sorted(str(k) for k in n) != sorted(CAUSAL_NODE_KEYS):
            errs.append("%s nodes[%d] must be exactly {node_id, label}" % (tag, i))
            continue
        nid = n.get("node_id")
        if not isinstance(nid, str) or not CAUSAL_NODE_ID_RX.match(nid):
            errs.append("%s nodes[%d].node_id %r is not a short lowercase name" % (tag, i, nid))
        elif nid in ids:
            errs.append("%s repeats node_id %r" % (tag, nid))
        ids.append(nid)
        lab = n.get("label")
        if not isinstance(lab, str) or not lab.strip() or "\n" in lab.strip() or \
                len(lab) > MAX_CAUSAL_LABEL:
            errs.append("%s nodes[%d].label must be one line of at most %d characters"
                        % (tag, i, MAX_CAUSAL_LABEL))
    seen = set()
    for i, e in enumerate(edges):
        if not isinstance(e, dict) or any(str(k) not in CAUSAL_EDGE_KEYS for k in e) or \
                "from" not in e or "to" not in e:
            errs.append("%s edges[%d] must be {from, to} with an optional label and in_question"
                        % (tag, i))
            continue
        a, b = e.get("from"), e.get("to")
        if a not in ids or b not in ids:
            errs.append("%s edges[%d] joins a node the diagram does not name" % (tag, i))
        elif a == b:
            errs.append("%s edges[%d] runs from a node to itself" % (tag, i))
        elif (a, b) in seen:
            errs.append("%s edges[%d] repeats the arrow %s to %s" % (tag, i, a, b))
        seen.add((a, b))
        if "label" in e:
            lab = e.get("label")
            if not isinstance(lab, str) or not lab.strip() or "\n" in lab.strip() or \
                    len(lab) > MAX_CAUSAL_EDGE_LABEL:
                errs.append("%s edges[%d].label must be one line of at most %d characters"
                            % (tag, i, MAX_CAUSAL_EDGE_LABEL))
        if "in_question" in e and e.get("in_question") is not True:
            errs.append("%s edges[%d].in_question must be exactly true when present" % (tag, i))
    if not errs and causal_layers(payload) is None:
        errs.append("%s causal_diagram has a cycle — its arrows must run one way" % tag)
    used = {e.get("from") for e in edges if isinstance(e, dict)} | \
        {e.get("to") for e in edges if isinstance(e, dict)}
    if not errs and any(nid not in used for nid in ids):
        errs.append("%s causal_diagram names a node no arrow touches" % tag)
    return errs


def causal_layers(payload):
    """{node_id: layer} by the longest path from a node no arrow enters (layer 0), or None when the
    arrows hold a cycle. Deterministic: it reads the nodes and arrows in their recorded order."""
    ids = [n.get("node_id") for n in (payload.get("nodes") or []) if isinstance(n, dict)]
    edges = [(e.get("from"), e.get("to")) for e in (payload.get("edges") or []) if isinstance(e, dict)]
    layer = {nid: 0 for nid in ids}
    for _round in range(len(ids) + 1):
        changed = False
        for a, b in edges:
            if a in layer and b in layer and layer[b] < layer[a] + 1:
                layer[b] = layer[a] + 1
                changed = True
        if not changed:
            return layer
    return None


def causal_arrow_lines(payload):
    """The diagram's arrows as lines of words, in their recorded order: the text alternative the
    composer prints beneath the drawing, and the Markdown's whole rendering of it."""
    labels = {n.get("node_id"): " ".join(str(n.get("label") or "").split())
              for n in (payload.get("nodes") or []) if isinstance(n, dict)}
    out = []
    for e in (payload.get("edges") or []):
        if not isinstance(e, dict):
            continue
        line = "%s → %s" % (labels.get(e.get("from"), "?"), labels.get(e.get("to"), "?"))
        if e.get("label"):
            line += " (%s)" % " ".join(str(e.get("label")).split())
        if e.get("in_question") is True:
            line += " - %s" % CAUSAL_IN_QUESTION_WORDS
        out.append(line)
    return out


# --- the wording limits: measured over the drafted texts only ------------------------------------------

def word_count(text):
    return len(str(text if text is not None else "").split())


def _drafted_claims(doc, role_id):
    """[(scope, index within the role from 1, claim)] for every DRAFTED body claim of one role: a
    selected claim is the instructor's own words and a derived claim a source's, and neither is held
    to the drafted wording's limits, since no author may reword them."""
    out = []
    for r in ((doc or {}).get("roles") or []):
        if not isinstance(r, dict) or r.get("role_id") != role_id:
            continue
        k = 0
        for c in (r.get("claims") or []):
            if not isinstance(c, dict) or c.get("presentation") == "record_only":
                continue
            k += 1
            if c.get("register") == "guide_suggestion":
                out.append((str(r.get("scope")), k, c))
    return out


def wording_measures(doc, profile):
    """[(field, where, words)] for every drafted text the wording limits read, in reading order, and
    [(count_key, where, n)] for every counted limit. A table's cells are never counted."""
    numbers = objective_numbers(doc)
    label = section_label(profile)

    def obj(sid):
        return "%s %s" % (label, numbers.get(str(sid), "?"))

    words, counts = [], []
    for sid, k, c in _drafted_claims(doc, TAKEAWAYS_ROLE):
        words.append(("takeaway_words", "%s, takeaway %d" % (obj(sid), k), word_count(c.get("text"))))
    for sid, k, c in _drafted_claims(doc, WARM_UP_ROLE):
        words.append(("listen_for_words", "%s, warm-up paragraph %d" % (obj(sid), k),
                      word_count(c.get("text"))))
        if c.get("board"):
            words.append(("warm_up_board_words", "%s, warm-up board" % obj(sid),
                          word_count(c.get("board"))))
    beats = {}
    for sid, k, c in _drafted_claims(doc, LECTURE_ROLE):
        beats[sid] = beats.get(sid, 0) + 1
        words.append(("lecture_beat_words", "%s, lecture paragraph %d" % (obj(sid), k),
                      word_count(c.get("text"))))
        if c.get("board"):
            words.append(("lecture_board_words", "%s, lecture board %d" % (obj(sid), k),
                          word_count(c.get("board"))))
    for sid, n in beats.items():
        counts.append(("lecture_beats", "%s's lecture" % obj(sid), n))
    for sid, k, c in _drafted_claims(doc, CONFUSIONS_ROLE):
        words.append(("confusion_reply_words", "%s, confusion %d" % (obj(sid), k),
                      word_count(c.get("text"))))
    by_objective = examples_by_objective(doc)
    for sid, examples in by_objective.items():
        for k, e in enumerate(examples, 1):
            where = "%s, Example %d (%s)" % (obj(sid), k, e.get("example_id"))
            whole = word_count(e.get("statement"))
            words.append(("example_statement_words", "%s statement" % where,
                          word_count(e.get("statement"))))
            steps = [s for s in (e.get("steps") or []) if isinstance(s, dict)]
            counts.append(("example_steps", "%s steps" % where, len(steps)))
            for j, s in enumerate(steps, 1):
                n = word_count(s.get("text"))
                whole += n + word_count(s.get("title"))
                words.append(("example_step_words", "%s step %d" % (where, j), n))
                if isinstance(s.get("table"), dict):
                    t = s.get("table")
                    counts.append(("step_table_rows", "%s step %d table rows" % (where, j),
                                   len(t.get("rows") or []) if isinstance(t.get("rows"), list) else 0))
                    counts.append(("step_table_columns", "%s step %d table columns" % (where, j),
                                   len(t.get("header") or []) if isinstance(t.get("header"), list)
                                   else 0))
            for j, q in enumerate(asks_of(e), 1):
                qn, an = word_count(q.get("question")), word_count(q.get("expected_answer"))
                whole += qn + an
                words.append(("ask_question_words", "%s question for the class %d" % (where, j), qn))
                words.append(("ask_answer_words", "%s expected answer %d" % (where, j), an))
            for f, key in (("example_answer_words", "answer"), ("emphasize_words", "emphasize"),
                           ("common_error_words", "common_error")):
                n = word_count(e.get(key))
                whole += n
                words.append((f, "%s %s" % (where, key.replace("_", " ")), n))
            words.append(("whole_example_words", "%s as a whole" % where, whole))
    for q in ((doc or {}).get("quick_checks") or []):
        if isinstance(q, dict):
            sid = q.get("objective_scope")
            words.append(("quick_check_question_words", "%s, quick check question" % obj(sid),
                          word_count(q.get("question"))))
            words.append(("quick_check_answer_words", "%s, quick check expected answer" % obj(sid),
                          word_count(q.get("expected_answer"))))
    for p in ((doc or {}).get("extra_problems") or []):
        if not isinstance(p, dict):
            continue
        where = "extra problem %s" % str(p.get("problem_id") or "?").upper()
        parts = parts_of(p)
        words.append(("extra_prompt_words", "%s prompt%s" % (where, " with its parts" if parts else ""),
                      word_count(p.get("prompt")) + sum(word_count(x.get("prompt")) for x in parts)))
        if parts:
            counts.append(("problem_parts", "%s parts" % where, len(parts)))
            for x in parts:
                words.append(("solution_part_words", "%s part (%s) solution" % (where, x.get("label")),
                              word_count(x.get("walkthrough"))))
            words.append(("solution_part_words", "%s closing solution note" % where,
                          word_count(p.get("walkthrough"))))
        else:
            words.append(("solution_words", "%s solution" % where, word_count(p.get("walkthrough"))))
        words.append(("wrong_turn_words", "%s common wrong turn" % where, word_count(p.get("wrong_turn"))))
    return words, counts


def whole_guide_words(doc):
    """The whole guide's prose in words, counted over the record: every body claim's text, board, and
    student's words; the worked examples, quick checks, and extra problems; never a table's cells."""
    n = 0
    for r in ((doc or {}).get("roles") or []):
        if isinstance(r, dict):
            for c in (r.get("claims") or []):
                if isinstance(c, dict) and c.get("presentation") != "record_only":
                    n += sum(word_count(c.get(k)) for k in ("text", "board", "student_says",
                                                             "subheading"))
    for e in ((doc or {}).get("worked_examples") or []):
        if isinstance(e, dict):
            n += sum(word_count(e.get(k)) for k in ("title", "setting", "statement", "answer",
                                                     "emphasize", "common_error"))
            n += sum(word_count(s.get("title")) + word_count(s.get("text"))
                     for s in (e.get("steps") or []) if isinstance(s, dict))
            n += sum(word_count(t) for t in ask_texts(e))
    for q in ((doc or {}).get("quick_checks") or []):
        if isinstance(q, dict):
            n += word_count(q.get("question")) + word_count(q.get("expected_answer"))
    for p in ((doc or {}).get("extra_problems") or []):
        if isinstance(p, dict):
            n += sum(word_count(p.get(k)) for k in ("title", "setting", "prompt", "walkthrough",
                                                     "wrong_turn", "follow_up"))
            n += sum(word_count(t) for t in part_texts(p))
    return n


def wording_cap_problems(doc, profile):
    """The caps: every drafted text over its cap and every counted limit exceeded, as refusals. None
    under a first-edition profile."""
    w = wording_of(profile)
    if w is None:
        return []
    caps = w.get("caps") or {}
    limits = wording_counts(profile)
    words, counts = wording_measures(doc, profile)
    errs = []
    for f, where, n in words:
        cap = caps.get(f)
        if _int(cap) and n > cap:
            errs.append("WORDING CAP: %s runs %d words; the cap is %d (%s)" % (where, n, cap, f))
    for k, where, n in counts:
        if n > limits[k]:
            errs.append("WORDING CAP: %s number %d; the limit is %d (%s)" % (where, n, limits[k], k))
    return errs


def wording_budget_warnings(doc, profile):
    """The budgets: every drafted text over its budget and within its cap, and the whole guide over
    its budget, as warnings. None under a first-edition profile."""
    w = wording_of(profile)
    if w is None:
        return []
    budgets, caps = w.get("budgets") or {}, w.get("caps") or {}
    words, _counts = wording_measures(doc, profile)
    out = []
    for f, where, n in words:
        b, c = budgets.get(f), caps.get(f)
        if _int(b) and n > b and not (_int(c) and n > c):
            out.append("%s runs %d words, over its budget of %d" % (where, n, b))
    total, gb = whole_guide_words(doc), budgets.get(WHOLE_GUIDE_BUDGET[0])
    if _int(gb) and total > gb:
        out.append("the whole guide runs %d words, over its budget of %d" % (total, gb))
    return out


# --- the calm layout's week-map table and its render checks ------------------------------------------

def week_map_rows(doc, profile):
    """THE WEEK MAP AS A TABLE (the calm layout): the same record reading as `week_map`, one row per
    learning objective, in order. Returns [{"scope_id", "number", "statement", "warm_up", "examples":
    [(k, title)], "quick_check", "stops": [words]}]; the composer prints it, and the render check reads
    the first page for every row it names."""
    numbers = objective_numbers(doc)
    by_objective = examples_by_objective(doc)
    checks = {}
    for q in ((doc or {}).get("quick_checks") or []):
        if isinstance(q, dict):
            checks.setdefault(str(q.get("objective_scope")), q)
    out = []
    for s in ((doc or {}).get("objective_scopes") or []):
        if not isinstance(s, dict):
            continue
        sid = str(s.get("scope_id"))
        examples = by_objective.get(sid, [])
        out.append({
            "scope_id": sid,
            "number": numbers.get(sid, "?"),
            "statement": display_objective(objective_statement(doc, sid)),
            "warm_up": warm_up_topic(doc, sid),
            "examples": [(k, " ".join(str(e.get("title") or "").split()))
                         for k, e in enumerate(examples, 1)],
            "quick_check": " ".join(str((checks.get(sid) or {}).get("topic") or "").split()),
            "stops": [stop_words(p, examples) for p in stop_positions(s)] + [END_OF_OBJECTIVE],
        })
    return out


def calm_render_expectations(doc, profile):
    """What the calm layout's first page must carry: the week map's label and every learning
    objective's row, named by the opening of its statement."""
    decl = week_map_decl(profile)
    return {"map_label": " ".join(str(decl.get("label") or "").split()),
            "objectives": [(row["number"], row["statement"]) for row in week_map_rows(doc, profile)]}


def _squash(text):
    return "".join(str(text or "").split())


PAGE_X_OF_Y_RX = re.compile(r"Page\s+(\d+)\s+of\s+(\d+)")
# how much of an objective's statement the first-page check reads, in characters with spaces removed
MAP_ROW_PROBE_CHARS = 24


def first_page_problems(page_texts, expect):
    """The calm layout's first page carries the week map's label and the opening of every learning
    objective's statement (the map's rows): a map pushed off the first page, or a row spilled onto the
    second, is refused."""
    first = _squash(page_texts[0] if page_texts else "")
    errs = []
    if not expect.get("map_label") or _squash(expect["map_label"]) not in first:
        errs.append("FIRST PAGE: the rendered first page does not carry the week map's label %r — the "
                    "week map belongs on the first page" % expect.get("map_label"))
    for number, statement in expect.get("objectives") or []:
        probe = _squash(statement)[:MAP_ROW_PROBE_CHARS]
        if probe and probe not in first:
            errs.append("FIRST PAGE: the week map's row for objective %s (%r) is not on the rendered "
                        "first page" % (number, " ".join(str(statement).split())[:60]))
    return errs


def page_number_problems(page_texts):
    """Every page of the calm layout carries 'Page X of Y', with its own number and the total."""
    total = len(page_texts)
    errs = []
    for i, text in enumerate(page_texts, 1):
        found = [(int(a), int(b)) for a, b in PAGE_X_OF_Y_RX.findall(" ".join(str(text).split()))]
        if (i, total) not in found:
            errs.append("PAGE NUMBER: rendered page %d does not carry 'Page %d of %d'%s"
                        % (i, i, total, " (it carries %s)" % found if found else ""))
    return errs


_BBOX_PAGE_RX = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', re.S)
# A word box may carry a NEGATIVE coordinate (CURR-HARNESS-V1-AUDIT-FIX-001): a glyph that starts left of the
# page edge is reported as xMin="-2.400000". The coordinates used to read `[\d.]+` only, so such a word was
# not read at all and could never be found past the left margin — the one escape the margin check exists for.
_BBOX_WORD_RX = re.compile(r'<word xMin="(-?[\d.]+)" yMin="(-?[\d.]+)" xMax="(-?[\d.]+)" '
                           r'yMax="(-?[\d.]+)">(.*?)</word>', re.S)
# a word may stand this far past a margin before the check calls it an escape (points): the
# renderer's glyph boxes carry side bearings, and a 1 pt allowance keeps the check about real escapes
MARGIN_TOLERANCE_PT = 1.0


def parse_bbox_html(text):
    """[(width, height, [(xMin, yMin, xMax, yMax, word)])] per page, from `pdftotext -bbox` output."""
    pages = []
    for m in _BBOX_PAGE_RX.finditer(text or ""):
        words = [(float(a), float(b), float(c), float(d), html_unescape(w))
                 for a, b, c, d, w in _BBOX_WORD_RX.findall(m.group(3))]
        pages.append((float(m.group(1)), float(m.group(2)), words))
    return pages


def html_unescape(text):
    import html as _html
    return _html.unescape(text)


# how far below the profile's body size the printed body type may measure before the printer is found
# to have shrunk the page (a fraction of the body size; the measurement rounds to a hundredth of a point)
SHRINK_TOLERANCE = 0.02


def shrink_problems(pages, body_pt, chrome_pt, tolerance=SHRINK_TOLERANCE):
    """The printer's shrink-to-fit, measured. When anything on a page is wider than the text column, Edge
    lays the document out wider and scales every page's body down to fit, so the body type prints
    smaller than the profile's body size and an overflow reaches the margin only as a sliver. The
    'Page X of Y' footer, printed in the page margin, keeps its size, so its word boxes give the
    family's box height per point; the body's most common word box, divided by that, is the body type
    as printed. (A page whose footer is missing is refused by the page-number check.)

    NO SILENT PASS (CURR-HARNESS-V1-AUDIT-FIX-001): a footer that prints but not on a page's bottom line, a
    footer whose word boxes have no height, and a zero or negative footer size each leave the measurement
    without its scale, and each is now reported as a problem rather than passed as "nothing shrank"; the
    divisions no longer raise ZeroDivisionError."""
    try:
        chrome = float(chrome_pt)
    except (TypeError, ValueError):
        chrome = 0.0
    if chrome <= 0:
        return ["SHRINK UNMEASURED: the print profile's footer size is %r, so the footer's word boxes give "
                "no box height per point and the printed body type cannot be measured" % (chrome_pt,)]
    ratios, heights, displaced = [], {}, []
    for i, (_width, _height, words) in enumerate(pages, 1):
        if not words:
            continue
        bottom = max(y0 for _x0, y0, _x1, _y1, _t in words)
        line = [w for w in words if abs(w[1] - bottom) < 0.5]
        if PAGE_X_OF_Y_RX.search(" ".join(w[4] for w in line)):
            ratios += [(y1 - y0) / chrome for _x0, y0, _x1, y1, _t in line if y1 - y0 > 0]
        elif PAGE_X_OF_Y_RX.search(" ".join(" ".join(w[4] for w in words).split())):
            displaced.append(i)
        for _x0, y0, _x1, y1, _t in words:
            if abs(y0 - bottom) >= 0.5:
                key = round(y1 - y0, 2)
                heights[key] = heights.get(key, 0) + 1
    errs = []
    if displaced:
        errs.append("SHRINK UNMEASURED: on rendered page(s) %s the 'Page X of Y' footer prints, but not on "
                    "the page's bottom line — something prints below it, so the footer cannot scale the "
                    "body type and the page was not measured" % ", ".join(str(i) for i in displaced))
    if not heights:
        return errs
    if not ratios:
        if any(words for _w, _h, words in pages) and not displaced:
            errs.append("SHRINK UNMEASURED: no page's bottom-line footer has a word box with any height, so "
                        "the printed body type cannot be measured")
        return errs
    ratios.sort()
    per_pt = ratios[len(ratios) // 2]
    common = max(sorted(heights), key=lambda k: heights[k])
    printed = common / per_pt
    if printed < float(body_pt) * (1.0 - tolerance):
        errs.append("SHRUNK: the body type prints at %.2f pt against the profile's %.2f pt (%.0f%%) — "
                    "something on a page is wider than the text column, and the printer shrank every page "
                    "to fit it" % (printed, float(body_pt), 100.0 * printed / float(body_pt)))
    return errs


def margin_escape_problems(pages, margin_horizontal_in, tolerance_pt=MARGIN_TOLERANCE_PT):
    """Every word whose box reaches past the left or the right page margin, page by page. `pages` is
    `parse_bbox_html`'s reading of the rendered PDF."""
    errs = []
    margin = float(margin_horizontal_in) * 72.0
    if not pages:
        return ["MARGIN: the rendered PDF's word boxes could not be read, so no word was checked "
                "against the margins"]
    for i, (width, _height, words) in enumerate(pages, 1):
        right = width - margin + tolerance_pt
        left = margin - tolerance_pt
        for x0, _y0, x1, _y1, word in words:
            if x1 > right:
                errs.append("MARGIN: on rendered page %d the word %r reaches %.1f pt past the right "
                            "margin" % (i, word[:40], x1 - (width - margin)))
            elif x0 < left:
                errs.append("MARGIN: on rendered page %d the word %r starts %.1f pt inside the left "
                            "margin" % (i, word[:40], margin - x0))
    return errs
