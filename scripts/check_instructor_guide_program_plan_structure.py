#!/usr/bin/env python3
"""check:instructor_guide_program_plan_structure — one complete program plan, or nothing.

Checker for the active Instructor Guide Program, originated under mission
CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001. Validates one Instructor Guide Program
plan, request or resolved, against contract:instructor_guide_program_plan: the closed grammar at
every level, the quote-evidence shape of the term calendar with the week-count support rule in
its TWO EXCLUSIVE evidence modes — the V01-002 contextual phrase and, from V01-007, an explicit
first-column Wk/Week table enumerating rows 1..N in two bounded row forms, where a carrier that
presents a table is judged only as a table and its first column is a closed vocabulary — the
per-week input topology (one instructor-input record and one projection status per covered
week — the instructor-input record is MATERIALLY PER-WEEK), the delivery templates, the
all-true six-key ceiling, and — in the resolved form — the complete contiguous inventory with
every week in exactly one disposition, the per-produce child bindings with re-derived path
uniqueness, the bound weekly-profile epoch shape, and the closed honest resolution literal.
Evidence, not certification. Exit 0 = clean. Writes nothing.

ASSESSMENT TIME ALLOCATIONS (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001, 2026-09-22). A request
week input, and the resolved produce entry it becomes, MAY carry `assessment_time_allocations` —
the weekly plan's own list, validated here by the weekly plan checker's ONE allocation grammar
(never a copy) and legal only beside an available projection, because planned durations exist
only on a planning export. The list is opaque references and whole minutes: structure the parent
may carry. Whether it agrees with the export, the meetings, and the schedule spans is the weekly
kernel's derivation for the child the Program derives, never this check.
"""
import argparse
import copy
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _weekly_instructor_guide_screens as screens  # noqa: E402  (the shared screen cores)
import check_instructor_guide_program_runtime_records as prr  # noqa: E402  (version authority)
import check_weekly_instructor_guide_plan_structure as wplan  # noqa: E402  (the allocation grammar)

CHECK_ID = "check:instructor_guide_program_plan_structure"
SCHEMA = "instructor_guide_program_plan"

PROGRAM_ID_RX = re.compile(r"^igpp-[a-z0-9][a-z0-9.-]{2,80}$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CHILD_PLAN_ID_RX = re.compile(r"^wigp-[a-z0-9][a-z0-9.-]{2,80}$")
CHILD_PLAN_REF_RX = re.compile(r"^[A-Za-z0-9._-]+\.resolved\.([0-9a-f]{12})\.yml$")
TEMPLATE_RX = re.compile(r"^[a-z0-9.{}-]+$")

PLAN_KEYS = ("schema_type", "program_id", "program_kernel_version", "course", "sources",
             "term_calendar", "extra_problem_reserve", "target_root", "delivery", "ceiling",
             "unresolved_blockers")
REQUEST_KEYS = ("week_directives", "week_inputs", "declared_known_conflicts")
DERIVED_KEYS = ("week_inventory", "program_profile_epoch", "conflicts", "omissions",
                "resolution")
OPTIONAL_KEYS = ("notes_for_reviewer",)
COURSE_KEYS = ("label", "title", "term", "version", "offering", "instructor")
COURSE_REQUIRED = ("label", "title", "term", "version", "offering")
CEILING_KEYS = ("private_only", "draft_only", "no_publication", "no_lms", "no_release",
                "no_binder")
CALENDAR_FACT_KINDS = ("week_count", "term_boundary")
DIRECTIVES = ("hold", "defer")
DISPOSITIONS = ("produce", "no_instruction", "hold", "defer")
PROJECTION_STATUSES = ("available", "not_applicable", "absent")
# the weekly plan's own request key, imported rather than restated
TIMING_KEY = wplan.TIMING_REQUEST_KEY
WEEK_INPUT_KEYS = ("week", "theme", "instructor_input", "assessment_projection",
                   "public_course_members", TIMING_KEY)
ENTRY_KEYS_PRODUCE = ("week", "start_date", "end_date", "disposition", "meeting_count",
                      "theme", "instructor_input", "assessment_projection",
                      "public_course_members", "child", TIMING_KEY)
ENTRY_KEYS_OTHER = ("week", "start_date", "end_date", "disposition", "meeting_count", "reason")
CHILD_KEYS = ("plan_id", "plan_ref", "plan_digest", "target_rel", "delivery_dir_rel",
              "delivery_pdf_rel")
EPOCH_SELECTOR_KEYS = ("record", "schema_type", "selector_version")
EPOCH_EPOCH_KEYS = ("decision_id", "epoch_version", "record", "sha256")

# The resolved plan's CLOSED honest posture. Activation makes the Program reachable as an explicit
# private authoring path; it does not relabel the synthetic evidence or authorize a real-course run.
RESOLUTION = {"resolved": True, "program_lifecycle": "active",
              "activation": "owner_recorded", "kernel": "normal_private_program_path",
              "child_kernel": "normal_private_authoring_path",
              "evidence": "synthetic_fixture_only",
              "authority_order": ["official_syllabus", "schedule_calendar", "public_course",
                                  "assessment_projection", "instructor_input"],
              "conflict_detection": "enumerated_mechanical_refusals_plus_declared_known"}

# Completeness is QUOTE-EVIDENCED, never inferred from a partial schedule: the week-count fact's
# own evidence must state the declared count, as a numeral or as the English word.
NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven",
                8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen",
                14: "fourteen", 15: "fifteen", 16: "sixteen", 17: "seventeen", 18: "eighteen",
                19: "nineteen", 20: "twenty"}

# --- the EXPLICIT ENUMERATED WEEK TABLE, admitted at V01-007 -----------------------------------
# A first-column week heading, and first-column row labels only. Two bounded table forms and no
# more: the LaTeX row form "1 & ... \\" and the Markdown row form "| 1 | ... |". This is
# deliberately NOT a general table parser — it reads first cells and nothing else.
WEEK_TABLE_HEADINGS = ("wk", "week")
# THE CLOSED FIRST-COLUMN VOCABULARY (V01-007A). After a recognized week heading a first cell is
# EXACTLY one of two things: an unsigned decimal week number, or a dash-only non-week marker (a
# break row, an exam row, a Markdown alignment separator). Everything else — "TBD", "16a", "+1",
# "-1", "1.5", a repeated heading, a blank — is an UNKNOWN identity, and an unknown identity
# invalidates the whole table candidate rather than being silently skipped.
DASH_LABEL_RX = re.compile(r"^:?[-‒–—]+:?$")
INT_LABEL_RX = re.compile(r"^[0-9]{1,4}$")
# The bounded fallback row split for a Markdown table whose newlines did not survive its carrier
# (a folded YAML scalar): a row boundary is one row's closing pipe beside the next row's opening
# pipe. It can only ever split a row into more pieces, so it fails toward refusal, never toward
# acceptance.
MD_ROW_JOIN_RX = re.compile(r"\|\s*\|")


def _table_cell(raw):
    """ONE bounded cell normalization: LaTeX control words (\\textbf, \\hline) dropped, braces
    and inline emphasis dropped, whitespace collapsed. Never a TeX or Markdown interpreter."""
    s = re.sub(r"\\[a-zA-Z]+", " ", str(raw or ""))
    s = re.sub(r"[{}$*_`]", " ", s)
    return " ".join(s.split())


def _latex_first_cells(evidence):
    """First column of each LaTeX row: the text before the row's first '&'. Rows are separated
    by '\\\\', so this form does not depend on the evidence carrying its own newlines."""
    return [_table_cell(row.split("&", 1)[0])
            for row in str(evidence or "").split("\\\\") if "&" in row]


def _markdown_first_cells(evidence):
    """First column of each Markdown row: the cell between the row's first and second '|'."""
    lines = [ln.strip() for ln in str(evidence or "").splitlines()]
    rows = [ln for ln in lines if ln.startswith("|")]
    if len(rows) < 2 and "|" in str(evidence or ""):
        rows = ["|%s|" % part.strip().strip("|")
                for part in MD_ROW_JOIN_RX.split(str(evidence))]
    cells = []
    for row in rows:
        parts = row.split("|")
        if len(parts) >= 3:
            cells.append(_table_cell(parts[1]))
    return cells


def _enumerated_week_labels(cells):
    """Read one bounded table representation's first column as (recognized, labels).

    recognized is False when these cells carry no first-column week heading at all — this form
    simply does not see a table here. When a heading IS recognized, labels is the list of week
    identities after it, or None when any post-heading first cell falls outside the CLOSED
    vocabulary. Only cells AFTER the heading are read, so a numbered list with no week heading,
    and any preamble above one, can never count.

    CLOSED AT V01-007A. The earlier reading passed over an unrecognized first cell in silence,
    so a table carrying "TBD", "16a", or a blank row could still present itself as a complete
    1..N inventory. An unknown identity now invalidates the candidate: the contract admits
    numbered week rows and dash-marked non-week rows, and nothing else is a row label."""
    head = None
    for i, cell in enumerate(cells):
        # The heading cell may carry a QUOTED PREAMBLE, because an evidence passage that begins
        # above the table has no row boundary separating that prose from the heading cell. Match
        # on the cell's LAST word, so "The term runs fourteen weeks. \textbf{Wk}" is still the
        # heading it plainly is — otherwise prose prepended to a table would hide the table and
        # hand the carrier back to the phrase rule, which is the very rescue V01-007A closes.
        words = cell.strip().lower().rstrip(".:").split()
        if words and words[-1] in WEEK_TABLE_HEADINGS:
            head = i
            break
    # A heading with NO row beneath it is not a table: prose that merely ends in the word "week"
    # beside a stray separator must still reach the phrase rule on its own terms.
    if head is None or not cells[head + 1:]:
        return False, None
    labels = []
    for cell in cells[head + 1:]:
        text = cell.strip()
        if DASH_LABEL_RX.match(text):
            continue          # a declared non-week row, ignored BY NAME
        if INT_LABEL_RX.match(text):
            labels.append(int(text))
            continue
        return True, None     # an unknown first-column identity invalidates the table
    return True, labels


def _table_candidates(evidence):
    """Every bounded representation that RECOGNIZES a first-column week heading in this carrier,
    as (form, labels). Two forms and no more: the LaTeX row form and the Markdown row form."""
    seen = []
    for form, cells in (("latex", _latex_first_cells(evidence)),
                        ("markdown", _markdown_first_cells(evidence))):
        recognized, labels = _enumerated_week_labels(cells)
        if recognized:
            seen.append((form, labels))
    return seen


def week_table_present(evidence):
    """True when ANY bounded form recognizes a first-column Wk/Week heading in this carrier.

    This is the DISPATCH question, deliberately separate from whether the table is valid: a
    carrier holding a malformed table is still table evidence, and must be judged as a table
    rather than falling through to a rule that reads it as running prose."""
    return bool(_table_candidates(evidence))


def week_table_supported(weeks_declared, evidence):
    """True only when the evidence IS an explicit, complete, first-column week table 1..N.

    ADMITTED AT V01-007. A real syllabus often states its term length as a table rather than a
    sentence: a 'Wk' column enumerating rows 1 through N is a COMPLETE inventory stated in the
    syllabus's own words, and refusing it forced a syllabus edit made only to satisfy a parser.
    The reading stays narrow on purpose. Only the FIRST COLUMN is read, so a numeral in a date,
    theme, note, or percentage column can never count; a week heading is required, so an
    arbitrary numbered list cannot count; and the labels must be exactly 1..N in order, each
    once, so a gap, a duplicate, a reordering, a zero, a negative label, a row above N, or a
    partial table all refuse. Establishing WHICH weeks exist is all this does: the evidence is
    still verified verbatim against the bound syllabus by the kernel, and the schedule must
    still independently resolve to the same contiguous 1..N inventory.

    EVERY recognized representation must agree (V01-007A). If both bounded forms see a table in
    one carrier, both must read the exact 1..N inventory; a disagreement, or a candidate whose
    first column carries an unknown identity, refuses the carrier rather than letting the more
    permissive reading win."""
    try:
        n = int(weeks_declared)
    except (TypeError, ValueError):
        return False
    if n < 1:
        return False
    candidates = _table_candidates(evidence)
    if not candidates:
        return False
    want = list(range(1, n + 1))
    return all(labels == want for _form, labels in candidates)


def week_count_phrase_supported(weeks_declared, evidence):
    """True only when the evidence states the declared count IN A WEEK CONTEXT.

    STRENGTHENED AT V01-002: the earlier rule accepted any occurrence of the numeral or its
    English word anywhere in the passage, so an unrelated number ("worth 5 points", "five
    assessments") could masquerade as a week count. The count must now stand within two words
    of "week"/"weeks", the way a syllabus actually states a term's length.

    UNCHANGED AT V01-007. This rule keeps its exact behaviour; V01-007 only names it and adds
    the explicit-week-table form beside it."""
    try:
        n = int(weeks_declared)
    except (TypeError, ValueError):
        return False
    low = " ".join(str(evidence or "").lower().split())
    word = NUMBER_WORDS.get(n)
    forms = [r"(?<![0-9])%d(?![0-9])" % n] + ([r"\b%s\b" % word] if word else [])
    for form in forms:
        if re.search(r"%s(?:\W+\w+){0,2}?\W+weeks?\b" % form, low):
            return True
        if re.search(r"\bweeks?\b(?:\W+\w+){0,3}?\W+%s(?![0-9])" % form, low):
            # {0,3} on the REVERSE direction only: the tabular syllabus shape
            # "weeks in the term: five" is honest and real; the forward direction stays
            # {0,2} so "five assessments ... weeks" cannot slip through
            return True
    return False


def week_count_supported(weeks_declared, evidence):
    """The week-count gate over ONE string-valued week_count fact: TWO admissible evidence
    modes, EXCLUSIVE, and no third. Contextual phrase evidence ("the term runs fifteen weeks")
    is the V01-002 rule, unchanged; an explicit enumerated first-column week table is admitted
    at V01-007. The carrier, the fact grammar, and the plan shape do not change — only which
    honest evidence a syllabus is allowed to state its own completeness in.

    THE MODES ARE EXCLUSIVE AT DISPATCH (V01-007A), and this is a correctness property, not a
    tidiness one. V01-007 combined them with OR, and independent review found that a table
    carrier could be RESCUED by the phrase rule: the real Fall 2026 table contains
    "...compressed W/F week. \\\\ 4 & Sep. 14--18...", where the phrase rule's proximity window
    crosses a row boundary and reads a date numeral in a LATER ROW's second column as a week
    count, so a 1..15 table falsely supported a declared 14. Proximity in running prose is not
    proximity in a table, so a carrier that presents a table is judged ONLY as a table: the
    phrase rule never inspects, and never rescues, table evidence. Genuine phrase evidence
    remains available — as its own week_count fact, with its own quoted passage."""
    if week_table_present(evidence):
        return week_table_supported(weeks_declared, evidence)
    return week_count_phrase_supported(weeks_declared, evidence)


def expand_template(template, week):
    """The ONE derivation of a per-week delivery name: {NN} becomes the zero-padded week."""
    return str(template).replace("{NN}", "%02d" % int(week))


def derived_target_rel(week):
    return "weeks/week-%02d" % int(week)


def _rel_path_problem(rel, what):
    raw = str(rel or "")
    if not raw.strip():
        return "%s names no path" % what
    if "\\" in raw:
        return "%s %r carries a backslash; declared paths are forward-slash relative" % (what, raw)
    if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        return "%s %r is absolute; declared paths are relative to the session input root" % (what, raw)
    if any(seg in ("", ".", "..") for seg in raw.split("/")):
        return "%s %r traverses or carries an empty segment" % (what, raw)
    return None


def _absolute_root_problem(value, what):
    raw = str(value or "")
    if not raw.strip():
        return "%s names no path" % what
    norm = raw.replace("\\", "/")
    if not (norm.startswith("/") or re.match(r"^[A-Za-z]:/", norm)):
        return "%s %r is not absolute" % (what, raw)
    if any(seg == ".." for seg in norm.split("/")):
        return "%s %r traverses" % (what, raw)
    return None


def _nonempty_str(v):
    return isinstance(v, str) and bool(v.strip())


def _pos_int(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 1


def _closed(mapping, allowed, where, errs, extra_ok=()):
    for k in mapping:
        if str(k).startswith("_"):
            continue  # runtime-private annotations (the kernel's _source_path), never grammar
        if str(k) not in allowed and str(k) not in extra_ok:
            errs.append("%s carries unknown field %r; the grammar is closed" % (where, k))


def _binding_problem(node, where, errs):
    if not isinstance(node, dict):
        errs.append("%s must be a mapping of {path, sha256}" % where)
        return
    _closed(node, ("path", "sha256"), where, errs)
    p = _rel_path_problem(node.get("path"), "%s.path" % where)
    if p:
        errs.append(p)
    if not SHA256_RX.match(str(node.get("sha256") or "")):
        errs.append("%s.sha256 must be 64 lowercase hex (found %r)" % (where, node.get("sha256")))


def _projection_problem(node, where, errs):
    if not isinstance(node, dict):
        errs.append("%s must be a mapping" % where)
        return
    status = node.get("status")
    if status not in PROJECTION_STATUSES:
        errs.append("%s.status must be one of %s (found %r)"
                    % (where, list(PROJECTION_STATUSES), status))
        return
    if status == "available":
        _closed(node, ("status", "path", "sha256"), where, errs)
        p = _rel_path_problem(node.get("path"), "%s.path" % where)
        if p:
            errs.append(p)
        if not SHA256_RX.match(str(node.get("sha256") or "")):
            errs.append("%s.sha256 must be 64 lowercase hex" % where)
    elif status == "not_applicable":
        _closed(node, ("status", "reason"), where, errs)
        if not _nonempty_str(node.get("reason")):
            errs.append("%s declares not_applicable with no reason" % where)
    else:
        _closed(node, ("status", "reason", "essential"), where, errs)
        if not _nonempty_str(node.get("reason")):
            errs.append("%s declares absent with no reason" % where)
        if not isinstance(node.get("essential"), bool):
            errs.append("%s.essential must be a boolean" % where)


def _allocation_problem(node, where, errs):
    """A week's OPTIONAL assessment time allocations: the weekly plan's own list, shaped by the
    weekly plan checker's one grammar, and legal only beside an AVAILABLE projection — planned
    durations exist only on a planning export, so an allocation beside a not_applicable or absent
    projection has nothing to agree with (and a held week's list would otherwise vanish)."""
    if TIMING_KEY not in node:
        return
    wplan.allocation_list_problems(node.get(TIMING_KEY), errs,
                                   where="%s.%s" % (where, TIMING_KEY))
    status = (node.get("assessment_projection") or {}).get("status") \
        if isinstance(node.get("assessment_projection"), dict) else None
    if status != "available":
        errs.append("%s declares %s but its assessment projection is %r — planned durations exist "
                    "only on an available planning export, so an allocation has nothing to agree "
                    "with; drop the allocations or bind the export" % (where, TIMING_KEY, status))


def _delivery_problem(delivery, errs):
    if not isinstance(delivery, dict):
        errs.append("delivery must be a mapping")
        return
    _closed(delivery, ("clean_pdf_root", "week_directory_template", "pdf_filename_template"),
            "delivery", errs)
    p = _absolute_root_problem(delivery.get("clean_pdf_root"), "delivery.clean_pdf_root")
    if p:
        errs.append(p)
    for key, must_pdf in (("week_directory_template", False), ("pdf_filename_template", True)):
        t = str(delivery.get(key) or "")
        if not t:
            errs.append("delivery.%s is missing" % key)
            continue
        if t.count("{NN}") != 1:
            errs.append("delivery.%s must carry exactly one {NN} token (found %r) — the week "
                        "number is what makes every week's delivery place distinct by "
                        "construction" % (key, t))
        stripped = t.replace("{NN}", "")
        if not re.match(r"^[a-z0-9.-]*$", stripped):
            errs.append("delivery.%s %r is outside the closed template alphabet" % (key, t))
        if "{" in stripped or "}" in stripped:
            errs.append("delivery.%s %r carries a brace outside the {NN} token" % (key, t))
        if "/" in t:
            errs.append("delivery.%s %r must be a single path segment" % (key, t))
        if must_pdf and not t.endswith(".pdf"):
            errs.append("delivery.%s %r must end .pdf" % (key, t))


def _screen_free_text(pairs, errs):
    for problem in screens.logistics_problems(pairs):
        errs.append(problem)


def validate_record(d, resolved=False):
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(d, dict):
        return ["the program plan is not a mapping"]
    allowed = PLAN_KEYS + OPTIONAL_KEYS + (DERIVED_KEYS if resolved else REQUEST_KEYS)
    _closed(d, allowed, "the program plan", errs, extra_ok=("expect_error_contains",))
    if d.get("schema_type") != SCHEMA:
        err("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    required = list(PLAN_KEYS) + (list(DERIVED_KEYS) if resolved else [])
    for f in required:
        if d.get(f) is None:
            err("missing required field %s" % f)
    pid = str(d.get("program_id") or "")
    if pid and not PROGRAM_ID_RX.match(pid):
        err("program_id %r is outside the igpp- vocabulary" % pid)
    if d.get("program_kernel_version") is not None and \
            str(d.get("program_kernel_version")) != prr.PROGRAM_KERNEL_VERSION:
        err("program_kernel_version %r does not equal the program runtime authority's %r — the "
            "value is imported, never restated"
            % (d.get("program_kernel_version"), prr.PROGRAM_KERNEL_VERSION))

    course = d.get("course")
    if course is not None:
        if not isinstance(course, dict):
            err("course must be a mapping")
        else:
            _closed(course, COURSE_KEYS, "course", errs)
            for k in COURSE_REQUIRED:
                if not _nonempty_str(course.get(k)):
                    err("course.%s is missing or empty" % k)

    sources = d.get("sources")
    if sources is not None:
        if not isinstance(sources, dict):
            err("sources must be a mapping")
        else:
            _closed(sources, ("official_syllabus", "schedule_calendar", "public_course"),
                    "sources", errs)
            syl = sources.get("official_syllabus")
            if not isinstance(syl, dict):
                err("sources.official_syllabus must be a mapping")
            else:
                _closed(syl, ("path", "sha256", "identity", "facts"),
                        "sources.official_syllabus", errs)
                _binding_problem({"path": syl.get("path"), "sha256": syl.get("sha256")},
                                 "sources.official_syllabus", errs)
                ident = syl.get("identity")
                if not isinstance(ident, dict):
                    err("sources.official_syllabus.identity must be a mapping")
                else:
                    _closed(ident, ("course_label", "title", "term", "evidence"),
                            "syllabus identity", errs)
                    for k in ("course_label", "title", "term", "evidence"):
                        if not _nonempty_str(ident.get(k)):
                            err("syllabus identity is missing %s" % k)
                facts = syl.get("facts")
                if not isinstance(facts, list):
                    err("sources.official_syllabus.facts must be a list")
                else:
                    for i, f in enumerate(facts):
                        where = "syllabus fact %d" % (i + 1)
                        if not isinstance(f, dict):
                            err("%s is not a mapping" % where)
                            continue
                        _closed(f, ("fact_id", "kind", "statement", "evidence", "family"),
                                where, errs)
                        for k in ("fact_id", "kind", "statement", "evidence"):
                            if not _nonempty_str(f.get(k)):
                                err("%s is missing %s" % (where, k))
            sched = sources.get("schedule_calendar")
            _binding_problem(sched if isinstance(sched, dict) else None,
                             "sources.schedule_calendar", errs)
            pub = sources.get("public_course")
            if not isinstance(pub, dict) or not isinstance(pub.get("members"), list) \
                    or not pub.get("members"):
                err("sources.public_course.members must be a non-empty list")
            else:
                _closed(pub, ("members",), "sources.public_course", errs)
                for i, m in enumerate(pub["members"]):
                    where = "public course member %d" % (i + 1)
                    if not isinstance(m, dict):
                        err("%s is not a mapping" % where)
                        continue
                    _closed(m, ("path", "sha256", "role"), where, errs)
                    _binding_problem({"path": m.get("path"), "sha256": m.get("sha256")},
                                     where, errs)
                    if m.get("role") not in ("week_page", "index", "support"):
                        err("%s role %r is outside the vocabulary" % (where, m.get("role")))

    cal = d.get("term_calendar")
    weeks_declared = None
    if cal is not None:
        if not isinstance(cal, dict):
            err("term_calendar must be a mapping")
        else:
            _closed(cal, ("weeks_declared", "facts"), "term_calendar", errs)
            weeks_declared = cal.get("weeks_declared")
            if not _pos_int(weeks_declared):
                err("term_calendar.weeks_declared must be a positive integer")
                weeks_declared = None
            facts = cal.get("facts")
            if not isinstance(facts, list) or not facts:
                err("term_calendar.facts must be a non-empty list — completeness is "
                    "quote-evidenced, never inferred from a partial schedule")
            else:
                count_facts = []
                for i, f in enumerate(facts):
                    where = "term-calendar fact %d" % (i + 1)
                    if not isinstance(f, dict):
                        err("%s is not a mapping" % where)
                        continue
                    _closed(f, ("fact_id", "kind", "statement", "evidence"), where, errs)
                    for k in ("fact_id", "kind", "statement", "evidence"):
                        if not _nonempty_str(f.get(k)):
                            err("%s is missing %s" % (where, k))
                    if f.get("kind") not in CALENDAR_FACT_KINDS:
                        err("%s kind %r is outside the vocabulary %s"
                            % (where, f.get("kind"), list(CALENDAR_FACT_KINDS)))
                    if f.get("kind") == "week_count":
                        count_facts.append(f)
                if not count_facts:
                    err("term_calendar carries no week_count fact — the complete inventory "
                        "rests on words the syllabus actually says")
                elif weeks_declared is not None and not any(
                        week_count_supported(weeks_declared, f.get("evidence"))
                        for f in count_facts):
                    err("no week_count evidence states the declared count of %d weeks — the "
                        "evidence must expressly support the expected contiguous 1..N "
                        "inventory" % weeks_declared)

    reserve = d.get("extra_problem_reserve")
    if reserve is not None:
        if not isinstance(reserve, dict) or not _pos_int(reserve.get("min_per_meeting")):
            err("extra_problem_reserve.min_per_meeting must be a positive integer")
        else:
            _closed(reserve, ("min_per_meeting",), "extra_problem_reserve", errs)

    if d.get("target_root") is not None:
        p = _absolute_root_problem(d.get("target_root"), "target_root")
        if p:
            err(p)
    if d.get("delivery") is not None:
        _delivery_problem(d.get("delivery"), errs)

    ceiling = d.get("ceiling")
    if ceiling is not None:
        if not isinstance(ceiling, dict):
            err("ceiling must be a mapping")
        else:
            _closed(ceiling, CEILING_KEYS, "ceiling", errs)
            for k in CEILING_KEYS:
                if ceiling.get(k) is not True:
                    err("ceiling.%s must be exactly true (found %r) — the program is private "
                        "draft material with no binder, and the ceiling says so as data"
                        % (k, ceiling.get(k)))

    if d.get("unresolved_blockers") is not None and \
            not isinstance(d.get("unresolved_blockers"), list):
        err("unresolved_blockers must be a list")

    free_text = []
    if _nonempty_str(d.get("notes_for_reviewer")):
        free_text.append(("notes_for_reviewer", d.get("notes_for_reviewer")))

    if not resolved:
        directives = d.get("week_directives")
        if directives is not None:
            if not isinstance(directives, list):
                err("week_directives must be a list")
            else:
                seen = set()
                for i, w in enumerate(directives):
                    where = "week directive %d" % (i + 1)
                    if not isinstance(w, dict):
                        err("%s is not a mapping" % where)
                        continue
                    _closed(w, ("week", "directive", "reason"), where, errs)
                    if not _pos_int(w.get("week")):
                        err("%s week must be a positive integer" % where)
                    elif w.get("week") in seen:
                        err("%s repeats week %s" % (where, w.get("week")))
                    else:
                        seen.add(w.get("week"))
                    if w.get("directive") not in DIRECTIVES:
                        err("%s directive %r is outside the vocabulary %s — no_instruction is "
                            "DERIVED from the schedule and produce is the default; a human "
                            "directs only hold and defer"
                            % (where, w.get("directive"), list(DIRECTIVES)))
                    if not _nonempty_str(w.get("reason")):
                        err("%s states no reason — a held or deferred week names why" % where)
                    else:
                        free_text.append(("%s reason" % where, w.get("reason")))
        inputs = d.get("week_inputs")
        if inputs is not None:
            if not isinstance(inputs, list):
                err("week_inputs must be a list")
            else:
                seen = set()
                for i, w in enumerate(inputs):
                    where = "week inputs %d" % (i + 1)
                    if not isinstance(w, dict):
                        err("%s is not a mapping" % where)
                        continue
                    _closed(w, WEEK_INPUT_KEYS, where, errs)
                    if not _pos_int(w.get("week")):
                        err("%s week must be a positive integer" % where)
                    elif w.get("week") in seen:
                        err("%s repeats week %s — one instructor-input record and one "
                            "projection status per week, exactly" % (where, w.get("week")))
                    else:
                        seen.add(w.get("week"))
                    _binding_problem(w.get("instructor_input"),
                                     "%s.instructor_input" % where, errs)
                    _projection_problem(w.get("assessment_projection"),
                                        "%s.assessment_projection" % where, errs)
                    _allocation_problem(w, where, errs)
                    members = w.get("public_course_members")
                    if not isinstance(members, list) or not members:
                        err("%s.public_course_members must be a non-empty list" % where)
                    else:
                        for rel in members:
                            p = _rel_path_problem(rel, "%s public course member" % where)
                            if p:
                                err(p)
        if d.get("declared_known_conflicts") is not None and \
                not isinstance(d.get("declared_known_conflicts"), list):
            err("declared_known_conflicts must be a list")

    if resolved:
        inv = d.get("week_inventory")
        delivery = d.get("delivery") if isinstance(d.get("delivery"), dict) else {}
        if not isinstance(inv, list) or not inv:
            err("week_inventory must be a non-empty list")
        else:
            weeks_seen = []
            produce_entries = []
            target_rels = set()
            pdf_rels = set()
            for i, e in enumerate(inv):
                where = "inventory week %r" % (e.get("week") if isinstance(e, dict) else i + 1)
                if not isinstance(e, dict):
                    err("inventory entry %d is not a mapping" % (i + 1))
                    continue
                disp = e.get("disposition")
                if disp not in DISPOSITIONS:
                    err("%s disposition %r is outside the vocabulary %s — failed is an attempt "
                        "outcome, never a plan-time disposition"
                        % (where, disp, list(DISPOSITIONS)))
                    continue
                allowed_entry = ENTRY_KEYS_PRODUCE if disp == "produce" else ENTRY_KEYS_OTHER
                _closed(e, allowed_entry, where, errs)
                if not _pos_int(e.get("week")):
                    err("%s week must be a positive integer" % where)
                else:
                    weeks_seen.append(e.get("week"))
                for k in ("start_date", "end_date"):
                    if not DATE_RX.match(str(e.get(k) or "")):
                        err("%s %s must be YYYY-MM-DD" % (where, k))
                mc = e.get("meeting_count")
                if not isinstance(mc, int) or isinstance(mc, bool) or mc < 0:
                    err("%s meeting_count must be a non-negative integer" % where)
                if disp == "produce":
                    if not (isinstance(mc, int) and mc >= 1):
                        err("%s is a produce week with no meetings — a week with no meeting is "
                            "never produced" % where)
                    produce_entries.append(e)
                    _binding_problem(e.get("instructor_input"),
                                     "%s.instructor_input" % where, errs)
                    _projection_problem(e.get("assessment_projection"),
                                        "%s.assessment_projection" % where, errs)
                    _allocation_problem(e, where, errs)
                    members = e.get("public_course_members")
                    if not isinstance(members, list) or not members:
                        err("%s.public_course_members must be a non-empty list" % where)
                    child = e.get("child")
                    if not isinstance(child, dict):
                        err("%s binds no child plan — one child per produce week, exactly" % where)
                    else:
                        _closed(child, CHILD_KEYS, "%s.child" % where, errs)
                        for k in CHILD_KEYS:
                            if not _nonempty_str(child.get(k)):
                                err("%s.child is missing %s" % (where, k))
                        cpid = str(child.get("plan_id") or "")
                        if cpid and not CHILD_PLAN_ID_RX.match(cpid):
                            err("%s.child.plan_id %r is outside the wigp- vocabulary"
                                % (where, cpid))
                        cref = str(child.get("plan_ref") or "")
                        cdig = str(child.get("plan_digest") or "")
                        if cref:
                            m = CHILD_PLAN_REF_RX.match(cref)
                            if not m:
                                err("%s.child.plan_ref %r is not a bare digest-scoped "
                                    "resolved-plan filename" % (where, cref))
                            elif cdig and not cdig.startswith(m.group(1)):
                                err("%s.child plan_ref scope and plan_digest disagree" % where)
                        if cdig and not SHA256_RX.match(cdig):
                            err("%s.child.plan_digest must be 64 lowercase hex" % where)
                        wk = e.get("week")
                        if _pos_int(wk):
                            want_target = derived_target_rel(wk)
                            if child.get("target_rel") != want_target:
                                err("%s.child.target_rel %r does not equal the derived %r — "
                                    "silent weakening refuses"
                                    % (where, child.get("target_rel"), want_target))
                            dirt = delivery.get("week_directory_template")
                            filet = delivery.get("pdf_filename_template")
                            if dirt and filet:
                                want_dir = expand_template(dirt, wk)
                                want_pdf = "%s/%s" % (want_dir, expand_template(filet, wk))
                                if child.get("delivery_dir_rel") != want_dir:
                                    err("%s.child.delivery_dir_rel %r does not equal the "
                                        "derived %r"
                                        % (where, child.get("delivery_dir_rel"), want_dir))
                                if child.get("delivery_pdf_rel") != want_pdf:
                                    err("%s.child.delivery_pdf_rel %r does not equal the "
                                        "derived %r"
                                        % (where, child.get("delivery_pdf_rel"), want_pdf))
                        tr = child.get("target_rel")
                        if tr in target_rels:
                            err("%s.child.target_rel %r collides with another week's" % (where, tr))
                        target_rels.add(tr)
                        pr = child.get("delivery_pdf_rel")
                        if pr in pdf_rels:
                            err("%s.child.delivery_pdf_rel %r collides with another week's"
                                % (where, pr))
                        pdf_rels.add(pr)
                else:
                    if disp == "no_instruction" and mc not in (0,):
                        err("%s declares no_instruction with %r meetings — no_instruction is "
                            "derived from a schedule row that declares an explicit empty "
                            "meeting list" % (where, mc))
                    if disp in ("hold", "defer") and not (isinstance(mc, int) and mc >= 1):
                        err("%s declares %s for a week with no meetings — a no-meeting week is "
                            "no_instruction, never held or deferred" % (where, disp))
                    if not _nonempty_str(e.get("reason")):
                        err("%s states no reason — every non-produce week names why" % where)
                    else:
                        free_text.append(("%s reason" % where, e.get("reason")))
            if weeks_seen:
                want = list(range(1, (weeks_declared or max(weeks_seen)) + 1))
                if sorted(weeks_seen) != want:
                    err("the inventory's week set %s does not equal the complete contiguous "
                        "1..%d inventory — a gap, extra, or renumbered week refuses"
                        % (sorted(weeks_seen), (weeks_declared or 0)))
            if not produce_entries:
                err("the inventory carries no produce week — a program that produces nothing "
                    "is not a program")

        epoch = d.get("program_profile_epoch")
        if epoch is not None:
            if not isinstance(epoch, dict):
                err("program_profile_epoch must be a mapping")
            else:
                _closed(epoch, ("selector", "epoch"), "program_profile_epoch", errs)
                sel = epoch.get("selector")
                if not isinstance(sel, dict):
                    err("program_profile_epoch.selector must be a mapping")
                else:
                    _closed(sel, EPOCH_SELECTOR_KEYS, "program_profile_epoch.selector", errs)
                    for k in EPOCH_SELECTOR_KEYS:
                        if not _nonempty_str(str(sel.get(k) or "")):
                            err("program_profile_epoch.selector is missing %s" % k)
                ep = epoch.get("epoch")
                if not isinstance(ep, dict):
                    err("program_profile_epoch.epoch must be a mapping")
                else:
                    _closed(ep, EPOCH_EPOCH_KEYS, "program_profile_epoch.epoch", errs)
                    for k in EPOCH_EPOCH_KEYS:
                        if not _nonempty_str(str(ep.get(k) or "")):
                            err("program_profile_epoch.epoch is missing %s" % k)
                    if ep.get("sha256") is not None and \
                            not SHA256_RX.match(str(ep.get("sha256") or "")):
                        err("program_profile_epoch.epoch.sha256 must be 64 lowercase hex")

        for i, c in enumerate(d.get("conflicts") or []):
            where = "conflict %d" % (i + 1)
            if not isinstance(c, dict) or \
                    sorted(c) != sorted(("between", "statement", "disposition")):
                err("%s must be exactly {between, statement, disposition}" % where)
                continue
            if c.get("disposition") != "disclosed_unresolved":
                err("%s disposition must be disclosed_unresolved — the harness resolves a "
                    "conflict in neither direction" % where)
        for i, o in enumerate(d.get("omissions") or []):
            where = "omission %d" % (i + 1)
            if not isinstance(o, dict) or sorted(o) != sorted(("what", "reason")):
                err("%s must be exactly {what, reason}" % where)

        if d.get("resolution") is not None and d.get("resolution") != RESOLUTION:
            err("resolution is not the closed honest posture literal — the program is an active "
                "private parent over the active child kernel, its evidence remains synthetic-only, "
                "and a resolved plan says so as part of its identity")

    _screen_free_text(free_text, errs)
    return errs


def validate_path(path):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable plan: %s" % e]
    resolved = bool(isinstance(d, dict) and d.get("resolution") is not None)
    return validate_record(d, resolved=resolved)


def _clean_request():
    return {
        "schema_type": SCHEMA,
        "program_id": "igpp-stat20100-f2099",
        "program_kernel_version": prr.PROGRAM_KERNEL_VERSION,
        "course": {"label": "STAT 20100", "title": "Foundations of Statistical Reasoning",
                   "term": "Fall 2099", "version": "course-version-2099", "offering": "02"},
        "sources": {
            "official_syllabus": {
                "path": "course_sources/syllabus.md", "sha256": "a" * 64,
                "identity": {"course_label": "STAT 20100",
                             "title": "Foundations of Statistical Reasoning",
                             "term": "Fall 2099",
                             "evidence": "Course: STAT 20100 - Foundations of Statistical "
                                         "Reasoning"},
                "facts": [{"fact_id": "grading-quizzes", "kind": "assessment_inventory",
                           "family": "quiz",
                           "statement": "Short quizzes are part of the graded work.",
                           "evidence": "Graded work includes short quizzes in most weeks."}]},
            "schedule_calendar": {"path": "course_sources/schedule.yml", "sha256": "b" * 64},
            "public_course": {"members": [
                {"path": "public_course/index.md", "sha256": "c" * 64, "role": "index"},
                {"path": "public_course/week02-comparing-groups.md", "sha256": "d" * 64,
                 "role": "week_page"}]}},
        "term_calendar": {"weeks_declared": 5, "facts": [
            {"fact_id": "term-week-count", "kind": "week_count",
             "statement": "The term runs five instructional weeks.",
             "evidence": "The term runs five instructional weeks"}]},
        "extra_problem_reserve": {"min_per_meeting": 2},
        "target_root": "D:/synthetic-igp-home/program",
        "delivery": {"clean_pdf_root": "D:/synthetic-igp-home/delivered",
                     "week_directory_template": "week-{NN}",
                     "pdf_filename_template": "stat20100-week-{NN}-instructor-guide.pdf"},
        "ceiling": {k: True for k in CEILING_KEYS},
        "unresolved_blockers": [],
        "week_directives": [{"week": 4, "directive": "defer",
                             "reason": "the instructor deliberately excludes this week for now"}],
        "week_inputs": [
            {"week": 2, "theme": "Comparing two groups",
             "instructor_input": {"path": "instructor_input/week02.yml", "sha256": "e" * 64},
             "assessment_projection": {"status": "not_applicable",
                                       "reason": "no graded work is planned this week"},
             "public_course_members": ["public_course/index.md",
                                       "public_course/week02-comparing-groups.md"]}],
        "declared_known_conflicts": [],
    }


def _clean_resolved():
    d = _clean_request()
    for k in REQUEST_KEYS:
        d.pop(k, None)
    dig = "f" * 64
    d["week_inventory"] = [
        {"week": 1, "start_date": "2099-08-24", "end_date": "2099-08-28",
         "disposition": "no_instruction", "meeting_count": 0,
         "reason": "the schedule declares no meetings: opening recess"},
        {"week": 2, "start_date": "2099-08-31", "end_date": "2099-09-04",
         "disposition": "produce", "meeting_count": 3, "theme": "Comparing two groups",
         "instructor_input": {"path": "instructor_input/week02.yml", "sha256": "e" * 64},
         "assessment_projection": {"status": "not_applicable",
                                   "reason": "no graded work is planned this week"},
         "public_course_members": ["public_course/index.md",
                                   "public_course/week02-comparing-groups.md"],
         "child": {"plan_id": "wigp-stat20100-f2099-week-02",
                   "plan_ref": "program.week-02.resolved.%s.yml" % dig[:12],
                   "plan_digest": dig, "target_rel": "weeks/week-02",
                   "delivery_dir_rel": "week-02",
                   "delivery_pdf_rel": "week-02/stat20100-week-02-instructor-guide.pdf"}},
        {"week": 3, "start_date": "2099-09-07", "end_date": "2099-09-11",
         "disposition": "hold", "meeting_count": 3,
         "reason": "the plan declares the graded-work planning summary essential and it is "
                   "not provided"},
        {"week": 4, "start_date": "2099-09-14", "end_date": "2099-09-18",
         "disposition": "defer", "meeting_count": 3,
         "reason": "the instructor deliberately excludes this week for now"},
        {"week": 5, "start_date": "2099-09-21", "end_date": "2099-09-25",
         "disposition": "produce", "meeting_count": 3, "theme": "Comparing two groups",
         "instructor_input": {"path": "instructor_input/week05.yml", "sha256": "e" * 64},
         "assessment_projection": {"status": "not_applicable",
                                   "reason": "no graded work is planned this week"},
         "public_course_members": ["public_course/index.md",
                                   "public_course/week02-comparing-groups.md"],
         "child": {"plan_id": "wigp-stat20100-f2099-week-05",
                   "plan_ref": "program.week-05.resolved.%s.yml" % ("e" * 12),
                   "plan_digest": "e" * 64, "target_rel": "weeks/week-05",
                   "delivery_dir_rel": "week-05",
                   "delivery_pdf_rel": "week-05/stat20100-week-05-instructor-guide.pdf"}},
    ]
    d["program_profile_epoch"] = {
        "selector": {"record": "decisions/instructor_guide/"
                               "weekly_instructor_guide_current_default.yml",
                     "schema_type": "weekly_instructor_guide_default_selector",
                     "selector_version": "0.1.0"},
        "epoch": {"decision_id": "weekly_instructor_guide_default_epoch_2026_08_28",
                  "epoch_version": "0.2.0",
                  "record": "decisions/instructor_guide/"
                            "weekly_instructor_guide_default_epoch.2026-08-28.yml",
                  "sha256": "0" * 64}}
    d["conflicts"] = []
    d["omissions"] = [{"what": "assessment planning metadata for week 2",
                       "reason": "no graded work is planned this week"}]
    d["resolution"] = dict(RESOLUTION)
    return d


def self_test():
    errs = []
    clean_req = _clean_request()
    found = validate_record(clean_req, resolved=False)
    if found:
        errs.append("clean in-memory request rejected: %s" % found)
    clean_res = _clean_resolved()
    found = validate_record(clean_res, resolved=True)
    if found:
        errs.append("clean in-memory resolved plan rejected: %s" % found)

    def bad_req(name, mutate):
        m = copy.deepcopy(clean_req)
        mutate(m)
        if not validate_record(m, resolved=False):
            errs.append("request mutation not caught: %s" % name)

    def bad_res(name, mutate):
        m = copy.deepcopy(clean_res)
        mutate(m)
        if not validate_record(m, resolved=True):
            errs.append("resolved mutation not caught: %s" % name)

    bad_req("unknown top-level key", lambda m: m.update({"binder": True}))
    bad_req("program id outside vocabulary", lambda m: m.update({"program_id": "wigp-x"}))
    bad_req("restated stale kernel version",
            lambda m: m.update({"program_kernel_version": "9.9.9"}))
    bad_req("week-count evidence does not state the count",
            lambda m: m["term_calendar"]["facts"][0].update(
                {"evidence": "The term runs many weeks"}))
    bad_req("an unrelated numeral cannot masquerade as a week count",
            lambda m: m["term_calendar"]["facts"][0].update(
                {"evidence": "Each quiz is worth 5 points across the term"}))
    bad_req("a count outside the week context does not support the inventory",
            lambda m: m["term_calendar"]["facts"][0].update(
                {"evidence": "five assessments are spread across the closing weeks"}))
    # and the positive forms this rule must keep accepting (V01-002)
    for good in ("The term runs five instructional weeks",
                 "a compact term of 5 weeks",
                 "weeks in the term: five"):
        if week_count_supported(5, good) is not True:
            errs.append("week-count support wrongly refused the honest form %r" % good)

    # --- V01-007: the EXPLICIT ENUMERATED WEEK TABLE, beside the unchanged phrase rule --------
    def _tex(labels, heading=r"\textbf{Wk}"):
        rows = [heading + r" & \textbf{Dates} & \textbf{Theme} \\ \hline"]
        rows += ["%s & Sep. %s & A theme \\\\" % (x, x) for x in labels]
        return " ".join(rows)

    def _md(labels, heading="Week"):
        rows = ["| %s | Dates | Theme |" % heading, "|---|---|---|"]
        rows += ["| %s | Sep. %s | A theme |" % (x, x) for x in labels]
        return "\n".join(rows)

    five = [str(i) for i in range(1, 6)]
    for good in (_tex(five), _md(five), _tex(five[:3] + ["--"] + five[3:])):
        if week_table_supported(5, good) is not True:
            errs.append("the explicit week table was wrongly refused: %r" % good[:80])
    for bad, why in (
            (_tex([x for x in five if x != "3"]), "a gap"),
            (_tex(five + ["3"]), "a duplicate"),
            (_tex(["1", "2", "4", "3", "5"]), "a reordering"),
            (_tex(five + ["6"]), "a row above N"),
            (_tex(["0"] + five), "a zero label"),
            (_tex(["-1"] + five), "a negative label"),
            (_tex(five[:2]), "a partial table"),
            (_tex(five, heading=r"\textbf{Item}"), "no week heading"),
            (r"\textbf{Wk} & \textbf{Dates} \\ \hline Fall & Sep. 1--5 \\", "dates only")):
        if week_table_supported(5, bad) is not False:
            errs.append("the explicit week table wrongly accepted %s" % why)
    # the two modes stay separable, and the table never satisfies a different declared count
    if week_count_phrase_supported(5, _tex(five)) is not False:
        errs.append("the phrase rule wrongly claimed a bare table")
    if week_table_supported(4, _tex(five)) is not False:
        errs.append("a 1..5 table wrongly supported a declared count of 4")
    if week_table_supported(5, "The term runs five instructional weeks") is not False:
        errs.append("the table rule wrongly claimed a bare phrase")
    # and the whole gate accepts a table-evidenced request while refusing a partial one
    good_table_req = copy.deepcopy(clean_req)
    good_table_req["term_calendar"]["facts"][0]["evidence"] = _tex(five)
    found = validate_record(good_table_req, resolved=False)
    if found:
        errs.append("a table-evidenced request was rejected: %s" % found)
    # --- V01-007A: the modes are EXCLUSIVE, and the first column is a CLOSED vocabulary -------
    # a carrier presenting a table is judged only as a table; the phrase rule cannot rescue it
    mixed = "The term runs fourteen weeks. " + _tex(five)
    if week_table_present(mixed) is not True:
        errs.append("a mixed carrier holding a table was not dispatched as table evidence")
    if week_count_supported(4, mixed) is not False:
        errs.append("a phrase beside a 1..5 table wrongly rescued a declared count of 4")
    if week_count_supported(5, mixed) is not True:
        errs.append("a table beside unrelated prose wrongly refused its own true count")
    # the row-crossing shape the real syllabus has: prose ending in "week." then a later row
    crossing = r"\textbf{Wk} & \textbf{Dates} \\ \hline " \
               r"1 & Aug. 24--28, compressed W/F week. \\ 2 & Sep. 14--18 \\"
    if week_table_present(crossing) is not True:
        errs.append("the row-crossing carrier was not dispatched as table evidence")
    if week_count_supported(14, crossing) is not False:
        errs.append("a table wrongly borrowed a later row's date numeral as a week count")
    if week_count_supported(2, crossing) is not True:
        errs.append("the row-crossing carrier refused its own true count")
    # and phrase evidence with no table heading still reaches the unchanged phrase rule
    if week_table_present("The term runs five instructional weeks") is not False:
        errs.append("bare prose was wrongly treated as table evidence")
    # one unknown first-column identity invalidates the candidate — never silently skipped
    for bad, why in ((_tex(five + ["16a"]), "a suffixed label"),
                     (_tex(five[:2] + ["TBD"] + five[2:]), "an arbitrary text label"),
                     (_tex(five[:2] + [""] + five[2:]), "a blank first column"),
                     (_tex(["+1"] + five[1:]), "a signed positive label"),
                     (_tex(["-1"] + five[1:]), "a signed negative label"),
                     (_tex(five[:2] + ["1.5"] + five[2:]), "a decimal label"),
                     (_tex(five[:2] + [r"\textbf{Wk}"] + five[2:]), "a repeated heading")):
        if week_table_supported(5, bad) is not False:
            errs.append("an unknown first-column identity was skipped: %s" % why)
        if week_count_supported(5, bad) is not False:
            errs.append("an invalid table fell through to the phrase rule: %s" % why)
    # every recognized representation must agree; two disagreeing tables refuse the carrier
    two_tables = _tex(five) + "\n" + _md(["1", "2", "3", "4"])
    if len(_table_candidates(two_tables)) != 2:
        errs.append("the disagreeing-carrier fixture did not present two recognized tables")
    if week_count_supported(5, two_tables) is not False:
        errs.append("two disagreeing tables did not refuse")
    if week_count_supported(4, two_tables) is not False:
        errs.append("two disagreeing tables did not refuse for the other count either")
    # a Markdown alignment separator is a dash marker, not an unknown identity
    if week_table_supported(5, _md(five)) is not True:
        errs.append("a Markdown alignment separator was read as an unknown identity")

    bad_req("a partial week table cannot evidence a complete term",
            lambda m: m["term_calendar"]["facts"][0].update({"evidence": _tex(five[:2])}))
    bad_req("an unknown first-column identity cannot be skipped into a complete term",
            lambda m: m["term_calendar"]["facts"][0].update(
                {"evidence": _tex(five[:2] + ["TBD"] + five[2:])}))
    bad_req("a phrase cannot rescue a table that does not state the declared count",
            lambda m: (m["term_calendar"].update({"weeks_declared": 4}),
                       m["term_calendar"]["facts"][0].update(
                           {"evidence": "The term runs four weeks. " + _tex(five)})))
    bad_req("numbered rows with no week heading cannot evidence a term",
            lambda m: m["term_calendar"]["facts"][0].update(
                {"evidence": _tex(five, heading=r"\textbf{Item}")}))
    # a table does NOT relax inventory completeness: the resolved inventory must still be 1..N
    table_res = copy.deepcopy(clean_res)
    table_res["term_calendar"]["facts"][0]["evidence"] = _tex(five)
    if validate_record(table_res, resolved=True):
        errs.append("a table-evidenced resolved plan was rejected")
    table_res["week_inventory"].pop(2)
    if not validate_record(table_res, resolved=True):
        errs.append("a table-evidenced plan wrongly tolerated an inventory gap")

    bad_req("no week_count fact",
            lambda m: m["term_calendar"]["facts"][0].update({"kind": "term_boundary"}))
    bad_req("template without {NN}",
            lambda m: m["delivery"].update({"week_directory_template": "weekly"}))
    bad_req("two {NN} tokens",
            lambda m: m["delivery"].update({"pdf_filename_template": "{NN}-{NN}.pdf"}))
    bad_req("filename template without .pdf",
            lambda m: m["delivery"].update({"pdf_filename_template": "week-{NN}"}))
    bad_req("multi-segment directory template",
            lambda m: m["delivery"].update({"week_directory_template": "weeks/{NN}"}))
    bad_req("ceiling key not exactly true",
            lambda m: m["ceiling"].update({"no_binder": False}))
    bad_req("directive outside vocabulary",
            lambda m: m["week_directives"][0].update({"directive": "skip"}))
    bad_req("directive without reason",
            lambda m: m["week_directives"][0].update({"reason": ""}))
    bad_req("duplicate week inputs",
            lambda m: m["week_inputs"].append(dict(m["week_inputs"][0])))
    bad_req("traversal in input path",
            lambda m: m["week_inputs"][0]["instructor_input"].update(
                {"path": "../instructor_input/week02.yml"}))
    bad_req("absolute member path",
            lambda m: m["sources"]["public_course"]["members"][0].update(
                {"path": "D:/public_course/index.md"}))
    bad_req("projection status outside vocabulary",
            lambda m: m["week_inputs"][0].update(
                {"assessment_projection": {"status": "pending"}}))
    bad_req("logistics carrier in a reason",
            lambda m: m["week_directives"][0].update(
                {"reason": "deferred until the Blackboard shell opens"}))

    bad_res("inventory gap", lambda m: m["week_inventory"].pop(2))
    bad_res("extra week", lambda m: m["week_inventory"].append(
        dict(m["week_inventory"][0], week=6)))
    bad_res("no produce week", lambda m: [
        e.update({"disposition": "defer", "meeting_count": 3,
                  "reason": "deferred for the self-test"}) or
        [e.pop(k, None) for k in ("child", "instructor_input", "assessment_projection",
                                  "public_course_members", "theme")]
        for e in m["week_inventory"] if e["disposition"] == "produce"])
    bad_res("produce week with zero meetings",
            lambda m: m["week_inventory"][1].update({"meeting_count": 0}))
    bad_res("no_instruction with meetings",
            lambda m: m["week_inventory"][0].update({"meeting_count": 2}))
    bad_res("hold without reason", lambda m: m["week_inventory"][2].update({"reason": ""}))
    bad_res("produce week without child",
            lambda m: m["week_inventory"][1].pop("child"))
    bad_res("child target_rel not derived",
            lambda m: m["week_inventory"][1]["child"].update({"target_rel": "weeks/other"}))
    bad_res("child delivery collides",
            lambda m: m["week_inventory"][4]["child"].update(
                {"delivery_pdf_rel": m["week_inventory"][1]["child"]["delivery_pdf_rel"],
                 "delivery_dir_rel": m["week_inventory"][1]["child"]["delivery_dir_rel"]}))
    bad_res("child digest scope disagreement",
            lambda m: m["week_inventory"][1]["child"].update({"plan_digest": "9" * 64}))
    bad_res("epoch missing digest",
            lambda m: m["program_profile_epoch"]["epoch"].update({"sha256": ""}))
    bad_res("resolution literal drifted",
            lambda m: m["resolution"].update({"program_lifecycle": "proposed"}))
    bad_res("conflict resolved by the harness",
            lambda m: m.update({"conflicts": [{"between": ["a", "b"], "statement": "x",
                                               "disposition": "resolved"}]}))
    bad_res("failed as a disposition",
            lambda m: m["week_inventory"][3].update({"disposition": "failed"}))

    # --- CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001: per-week assessment time allocations ------
    # The list is the weekly plan's own (one grammar, imported), and the parent adds exactly one
    # rule of its own: the list stands beside an AVAILABLE projection or not at all.
    alloc = [{"assessment_ref": "weekly-quizzes-w02-fri", "meeting_scope": "friday",
              "sitting_minutes": 15, "transition_minutes": 3}]
    export_binding = {"status": "available", "path": "projections/week02-export.yml",
                      "sha256": "a" * 64}
    timed_req = copy.deepcopy(clean_req)
    timed_req["week_inputs"][0].update({"assessment_projection": dict(export_binding),
                                        TIMING_KEY: copy.deepcopy(alloc)})
    found = validate_record(timed_req, resolved=False)
    if found:
        errs.append("a request carrying one week's allocations beside its export was rejected: %s"
                    % found[:2])
    timed_res = copy.deepcopy(clean_res)
    timed_res["week_inventory"][1].update({"assessment_projection": dict(export_binding),
                                           TIMING_KEY: copy.deepcopy(alloc)})
    found = validate_record(timed_res, resolved=True)
    if found:
        errs.append("a resolved produce entry carrying allocations was rejected: %s" % found[:2])

    def bad_timed_req(name, mutate, needle):
        m = copy.deepcopy(timed_req)
        mutate(m)
        found = validate_record(m, resolved=False)
        if not any(needle in e for e in found):
            errs.append("request allocation mutation not caught (%s): expected %r, got %s"
                        % (name, needle, found[:2]))

    week0 = lambda m: m["week_inputs"][0]  # noqa: E731
    bad_timed_req("allocations beside a not_applicable projection",
                  lambda m: week0(m).update({"assessment_projection": {
                      "status": "not_applicable", "reason": "no graded work is planned"}}),
                  "planned durations exist only")
    bad_timed_req("allocations beside an absent essential projection",
                  lambda m: week0(m).update({"assessment_projection": {
                      "status": "absent", "reason": "not produced", "essential": True}}),
                  "planned durations exist only")
    bad_timed_req("an empty allocation list", lambda m: week0(m).update({TIMING_KEY: []}),
                  "must be a non-empty list")
    bad_timed_req("an unknown allocation key",
                  lambda m: week0(m)[TIMING_KEY][0].update({"label": "Week 2 quiz"}),
                  "unknown field 'label'")
    bad_timed_req("a repeated allocation",
                  lambda m: week0(m)[TIMING_KEY].append(dict(alloc[0])), "repeats")
    bad_timed_req("handling beyond its bound",
                  lambda m: week0(m)[TIMING_KEY][0].update({"transition_minutes": 16}),
                  "transition_minutes must be a whole number")
    bad_timed_req("a zero-minute sitting",
                  lambda m: week0(m)[TIMING_KEY][0].update({"sitting_minutes": 0}),
                  "sitting_minutes must be a positive whole number")
    bad_timed_req("an allocation naming no meeting",
                  lambda m: week0(m)[TIMING_KEY][0].pop("meeting_scope"),
                  "missing required field meeting_scope")
    bad_timed_req("a reference that is not an opaque identity",
                  lambda m: week0(m)[TIMING_KEY][0].update({"assessment_ref": "Week 2 Quiz"}),
                  "opaque lowercase identity")
    # resolved: a non-produce entry can never carry the list (closed grammar), and the
    # available-projection rule holds on a produce entry too
    m = copy.deepcopy(timed_res)
    m["week_inventory"][3][TIMING_KEY] = copy.deepcopy(alloc)
    if not any("unknown field" in e and TIMING_KEY in e
               for e in validate_record(m, resolved=True)):
        errs.append("a deferred inventory entry carrying allocations was admitted")
    m = copy.deepcopy(timed_res)
    m["week_inventory"][1]["assessment_projection"] = {"status": "not_applicable",
                                                       "reason": "no graded work is planned"}
    if not any("planned durations exist only" in e for e in validate_record(m, resolved=True)):
        errs.append("a resolved produce entry carrying allocations beside a not_applicable "
                    "projection was admitted")
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="an instructor_guide_program_plan YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_instructor_guide_program_plan_structure self-test: %s"
              % ("FAIL" if errs else "OK"))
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
