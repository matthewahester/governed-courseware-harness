"""Student wording for the offering and reference presentations (CURR-COURSE-DRAFT-PRESENTATION-V01-001):
the declared wording and its checks, dates and facts in words, and the guards that keep term and meeting
details off the pages a presentation must not print them on.

Moved verbatim from scripts/_course_draft.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every name defined
here back, so callers keep reaching it there.
"""
from __future__ import annotations

import datetime
import re
import string
import yaml

import _authoring_runtime as art
import check_course_draft_plan_structure as plan_check
import check_course_draft_public_separation as sep_check
import _course_draft_labs as labs

from _gch.course_draft.common import _refuse
from _gch.course_draft.plan_inputs import _shell_field_problem


# =====================================================================================================
# STUDENT WORDING — the offering and reference presentations (CURR-COURSE-DRAFT-PRESENTATION-V01-001)
# =====================================================================================================
# A site presentation that declares `student_wording` words what the kernel composes from the plan the way people
# write it: the delivery mode in words, dates as "August 24 to December 15, 2026", a natural "How the course runs",
# and a source status that states access and licence separately. Its `reference` variant composes no term, date,
# meeting pattern, delivery mode, or calendar year at all, and says in its own fixed words that the site is a course
# reference. A presentation that declares no `student_wording` reaches none of this: every seam below is entered only
# through the declared block, so every earlier profile composes exactly the bytes it always did. Nothing here reads
# the clock; every word comes from the approved plan and the pinned profile.
#
# Corrective 001 of the same mission: one course site can serve several sections, each meeting on its own days and
# times, so the `offering` variant names no meeting days, clock times, or number or length of meetings on any page it
# composes. Its fixed `section_meetings` sentence tells students where their own section's are instead (their section's
# syllabus and the LMS), and the plan's own meeting and contact patterns stay in the plan, the private records and the
# one approval summary.
WORDING_PRESENTATIONS = ("offering", "reference")
WORDING_DATE_STYLES = ("month_day_year",)
_WORDING_KEYS = {
    "offering": ("presentation", "dates", "delivery_modes", "section_meetings", "course_runs", "schedule_lead",
                 "source_status"),
    "reference": ("presentation", "statement", "organization", "schedule_lead", "source_status"),
}
_MONTH_NAMES = ("January", "February", "March", "April", "May", "June", "July", "August", "September",
                "October", "November", "December")
# landing sources and fact-row keys that belong to one presentation only
_OFFERING_LANDING_SOURCES = ("offering_summary",)
_REFERENCE_LANDING_SOURCES = ("reference_statement", "reference_organization")
_TERM_BEARING_FACTS = ("delivery_mode", "term", "meeting_pattern")
_TERM_BEARING_SOURCES = ("syllabus_facts", "offering_summary")
_WEEKDAY_RX = re.compile(r"\b(?:mon|tues|wednes|thurs|fri|satur|sun)days?\b", re.I)
_WEEKDAY_ABBREVIATION_RX = re.compile(r"\b(?:Mon|Tue|Tues|Wed|Thu|Thur|Thurs|Fri)\b")
_CLOCK_RX = re.compile(r"\b\d{1,2}:\d{2}\b|\b\d{1,2}\s?(?:am|pm|a\.m\.|p\.m\.)(?!\w)", re.I)
# fact-row keys and landing sources that print one section's meeting days, times, or meetings (refused by the offering)
_MEETING_BEARING_FACTS = ("meeting_pattern",)
_MEETING_BEARING_SOURCES = ("syllabus_facts",)
# a length or a weekly count of meetings, sought in an offering's FIXED wording only (plan wording may state how long a
# lab takes, which is not a meeting's length)
_MEETING_LENGTH_RX = re.compile(r"\b\d+(?:\.\d+)?\s*-?\s*(?:minutes?|mins?|hours?|hrs?)\b|"
                                r"\b(?:one|two|three|four|five|six)[- ]hours?\b", re.I)
_MEETING_COUNT_RX = re.compile(r"\b(?:per|a|each|every)\s+week\b|\b(?:once|twice|thrice|times)\s+weekly\b", re.I)


def _template_slots(template):
    """The slot names of one wording template in order, or None when its braces are not plain named slots."""
    try:
        parsed = list(string.Formatter().parse(str(template)))
    except ValueError:
        return None
    slots = []
    for _literal, field, spec, conversion in parsed:
        if field is None:
            continue
        if not re.match(r"^[a-z_]+$", field) or spec or conversion:
            return None
        slots.append(field)
    return slots


def _wording_text_problems(value, what, slots=(), *, min_len=1, max_len=600):
    """Everything wrong with ONE fixed wording string: shape, its slots exactly as declared, and the shell grammar and
    public lexicons it will meet on a student page."""
    if not isinstance(value, str) or not value.strip():
        return ["%s is not a non-empty string" % what]
    text = " ".join(value.split())
    problems = []
    if not min_len <= len(text) <= max_len:
        problems.append("%s is %d characters; the admitted range is %d..%d" % (what, len(text), min_len, max_len))
    found = _template_slots(text)
    if found is None:
        problems.append("%s carries a brace that is not a plain named slot" % what)
    elif sorted(found) != sorted(slots):
        problems.append("%s carries the slots %s; it takes exactly %s" % (what, found, list(slots)))
    shell = _shell_field_problem(text, what)
    if shell:
        problems.append(shell)
    hit = art.PRIVATE_VALUE_RX.search(text)
    if hit:
        problems.append("%s carries private/graded wording %r" % (what, hit.group(0)))
    for kind, matched in sep_check.scan_text(text):
        problems.append("%s carries %s: %r" % (what, kind, matched))
    return problems


def _wording_problems(block, pres):
    """Everything wrong with ONE presentation's declared student wording, against the presentation it sits in."""
    if not isinstance(block, dict):
        return ["student_wording is not a mapping"]
    kind = str(block.get("presentation") or "")
    if kind not in WORDING_PRESENTATIONS:
        return ["student_wording.presentation %r is not one of %s" % (kind, list(WORDING_PRESENTATIONS))]
    problems = []
    expected = _WORDING_KEYS[kind]
    for key in sorted(set(block) - set(expected)):
        problems.append("student_wording carries the key %r, which the %s grammar does not admit" % (key, kind))
    for key in expected:
        if key not in block:
            problems.append("student_wording declares no %s" % key)
    if problems:
        return problems
    if kind == "offering":
        if block.get("dates") not in WORDING_DATE_STYLES:
            problems.append("student_wording.dates %r is not one of %s" % (block.get("dates"),
                                                                           list(WORDING_DATE_STYLES)))
        modes = block.get("delivery_modes")
        if not isinstance(modes, dict) or not modes:
            problems.append("student_wording.delivery_modes is not a non-empty mapping")
        else:
            for mode, entry in sorted(modes.items(), key=lambda item: str(item[0])):
                what = "student_wording.delivery_modes.%s" % mode
                if not re.match(r"^[a-z][a-z0-9_]{1,40}$", str(mode)):
                    problems.append("%s is not a delivery-mode value" % what)
                if not isinstance(entry, dict) or set(entry) != {"label", "sentence"}:
                    problems.append("%s is not exactly {label, sentence}" % what)
                    continue
                problems += _wording_text_problems(entry.get("label"), what + ".label", max_len=60)
                # the delivery mode in words only: a sentence takes no slot, so no section's meeting pattern
                problems += _wording_text_problems(entry.get("sentence"), what + ".sentence", max_len=200)
                problems += _meeting_word_problems(entry.get("label"), what + ".label")
                problems += _meeting_word_problems(entry.get("sentence"), what + ".sentence")
        problems += _wording_text_problems(block.get("section_meetings"), "student_wording.section_meetings",
                                           min_len=20, max_len=200)
        problems += _wording_text_problems(block.get("course_runs"), "student_wording.course_runs",
                                           ("course", "term", "dates", "delivery", "section_meetings", "units"),
                                           max_len=300)
        problems += _wording_text_problems(block.get("schedule_lead"), "student_wording.schedule_lead",
                                           ("term", "dates", "section_meetings"), max_len=300)
        for key in ("section_meetings", "course_runs", "schedule_lead"):
            problems += _meeting_word_problems(block.get(key), "student_wording.%s" % key)
    else:
        problems += _wording_text_problems(block.get("statement"), "student_wording.statement", min_len=40)
        problems += _wording_text_problems(block.get("organization"), "student_wording.organization",
                                           ("course", "units"), max_len=300)
        problems += _wording_text_problems(block.get("schedule_lead"), "student_wording.schedule_lead",
                                           max_len=300)
    status = block.get("source_status")
    if not isinstance(status, dict) or set(status) != {"access", "licence"}:
        problems.append("student_wording.source_status is not exactly {access, licence}")
    else:
        access, licence = status.get("access"), status.get("licence")
        if not isinstance(access, dict) or set(access) != set(plan_check.ACCESS_STATUSES):
            problems.append("student_wording.source_status.access does not word exactly %s"
                            % list(plan_check.ACCESS_STATUSES))
        else:
            for key in plan_check.ACCESS_STATUSES:
                problems += _wording_text_problems(access.get(key), "student_wording.source_status.access.%s" % key,
                                                   max_len=120)
        if not isinstance(licence, dict) or set(licence) != set(plan_check.LICENSE_STATUSES):
            problems.append("student_wording.source_status.licence does not word exactly %s"
                            % list(plan_check.LICENSE_STATUSES))
        else:
            for key in plan_check.LICENSE_STATUSES:
                # a confirmed or stated licence names its label; an unconfirmed one never has to
                slots = ("label",) if key in ("verified", "declared") else ()
                problems += _wording_text_problems(licence.get(key), "student_wording.source_status.licence.%s" % key,
                                                   slots, max_len=120)
            if "confirmed" in str(licence.get("declared") or "") and "not yet confirmed" \
                    not in str(licence.get("declared") or ""):
                problems.append("student_wording.source_status.licence.declared would call a stated licence "
                                "confirmed")
    # THE PRESENTATION AROUND THE WORDING must agree with it: a reference names no term-bearing fact, landing source,
    # or footer year anywhere a composed page could print one, and each presentation-specific landing source belongs
    # to its own presentation.
    landing = (pres or {}).get("landing") or {}
    fact_row = [str(k) for k in ((landing.get("hero") or {}).get("fact_row") or [])]
    sources = [str((s or {}).get("source") or "") for s in (landing.get("sections") or [])]
    footer = (pres or {}).get("footer") or {}
    if kind == "reference":
        for key in fact_row:
            if key in _TERM_BEARING_FACTS:
                problems.append("a course reference names the landing fact %r, which carries the offering's term"
                                % key)
        for source in sources:
            if source in _TERM_BEARING_SOURCES + _OFFERING_LANDING_SOURCES:
                problems.append("a course reference names the landing source %r, which carries the offering's term"
                                % source)
        for key in ("left_template", "left_template_no_identity", "right_template", "text"):
            if "{year}" in str(footer.get(key) or ""):
                problems.append("a course reference's footer %s prints the calendar year" % key)
    else:
        for source in sources:
            if source in _REFERENCE_LANDING_SOURCES:
                problems.append("an offering presentation names the reference-only landing source %r" % source)
        # one course site can serve several sections: no fact or landing source prints one section's meetings
        for key in fact_row:
            if key in _MEETING_BEARING_FACTS:
                problems.append("an offering presentation names the landing fact %r, which carries one section's "
                                "meeting days and times" % key)
        for source in sources:
            if source in _MEETING_BEARING_SOURCES:
                problems.append("an offering presentation names the landing source %r, which carries one section's "
                                "meeting days and times" % source)
    return problems


def _meeting_word_problems(value, what):
    """An offering's FIXED wording names no weekday, clock time, or meeting count or length: one course site can serve
    several sections, each meeting on its own days and times."""
    text = " ".join(str(value or "").split())
    found = []
    if _WEEKDAY_RX.search(text) or _WEEKDAY_ABBREVIATION_RX.search(text):
        found.append("a weekday")
    if _CLOCK_RX.search(text):
        found.append("a clock time")
    if _MEETING_LENGTH_RX.search(text) or _MEETING_COUNT_RX.search(text):
        found.append("a meeting count or length")
    return ["%s names %s, which an offering presentation keeps off every student page" % (what, hit) for hit in found]


def _student_wording(pres, what="the site presentation"):
    """ONE presentation's declared student wording, validated, or None when it declares none (every earlier profile).
    A malformed block refuses by name rather than composing a student page from it."""
    block = (pres or {}).get("student_wording")
    if block is None:
        return None
    problems = _wording_problems(block, pres)
    if problems:
        _refuse("%s declares student wording outside its grammar:\n  - %s" % (what, "\n  - ".join(problems)))
    return block


def _plan_wording(resolved_plan):
    """The student wording a RESOLVED plan lifted from its presentation (presentation, and for a reference its
    statement), or {} for every plan resolved against a presentation that declares none."""
    block = ((resolved_plan or {}).get("site_presentation") or {}).get("student_wording")
    return block if isinstance(block, dict) else {}


def _lifted_wording(wording):
    """What the resolved plan carries of a presentation's wording: enough for the approval summary to say which
    presentation is selected and what students read in place of the calendar (a reference's statement) or of their
    section's meetings (an offering's pointer). Changing it changes the plan digest."""
    lifted = {"presentation": str(wording["presentation"])}
    if wording["presentation"] == "reference":
        lifted["statement"] = " ".join(str(wording["statement"]).split())
    else:
        lifted["section_meetings"] = " ".join(str(wording["section_meetings"]).split())
    return lifted


def _plan_date(value):
    """ONE plain YYYY-MM-DD calendar value as a date, or None when it is absent or not a real date."""
    text = str(value or "")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", text):
        return None
    try:
        return datetime.date(int(text[:4]), int(text[5:7]), int(text[8:10]))
    except ValueError:
        return None


def _human_date(day, with_year=True):
    text = "%s %d" % (_MONTH_NAMES[day.month - 1], day.day)
    return ("%s, %d" % (text, day.year)) if with_year else text


def _human_date_range(start, end):
    """ "August 24 to December 15, 2026"; a range that crosses a year gives both years."""
    if start.year == end.year:
        return "%s to %s" % (_human_date(start, with_year=False), _human_date(end))
    return "%s to %s" % (_human_date(start), _human_date(end))


def _plan_dates(resolved_plan):
    calendar = ((resolved_plan.get("syllabus_facts") or {}).get("calendar") or {})
    start, end = _plan_date(calendar.get("start_date")), _plan_date(calendar.get("end_date"))
    if start is None or end is None:
        _refuse("the plan's calendar dates are not real YYYY-MM-DD dates, so they cannot be worded")
    return start, end


def _count_phrase(count, noun):
    text = str(count)
    try:
        single = float(text) == 1
    except ValueError:
        single = False
    return "%s %s%s" % (text, noun, "" if single else "s")


def _delivery_entry(resolved_plan, wording):
    mode = str(((resolved_plan.get("course") or {}).get("delivery_mode")) or "")
    entry = (wording.get("delivery_modes") or {}).get(mode)
    if not isinstance(entry, dict):
        _refuse("the plan's delivery mode %r has no student wording in the selected presentation" % mode)
    return entry


def _worded_facts(resolved_plan, wording):
    """The landing fact row's values in words. A reference offers no term-bearing fact at all, and an offering no
    meeting pattern (one site can serve several sections)."""
    course = resolved_plan.get("course") or {}
    facts = resolved_plan.get("syllabus_facts") or {}
    values = {"credits": _count_phrase(course.get("credits"), "credit"),
              "unit_count": _count_phrase(len(resolved_plan.get("units") or []), "unit")}
    if wording["presentation"] == "offering":
        values.update(delivery_mode=str(_delivery_entry(resolved_plan, wording)["label"]),
                      term=str(facts.get("term")))
    return values


def _with_constraints(text, resolved_plan):
    constraints = " ".join(str(resolved_plan.get("constraints") or "").split())
    return ("%s %s" % (text, constraints)).strip()


def _offering_summary(resolved_plan, wording):
    """The offering's "How the course runs": when it runs, how it meets, where a student's own section's meeting days
    and times are, its units, then the constraints. No section's meeting pattern is printed."""
    course = resolved_plan.get("course") or {}
    facts = resolved_plan.get("syllabus_facts") or {}
    start, end = _plan_dates(resolved_plan)
    text = " ".join(str(wording["course_runs"]).split()).format(
        course=" ".join(str(course.get("title") or "").split()), term=str(facts.get("term")),
        dates=_human_date_range(start, end),
        delivery=" ".join(str(_delivery_entry(resolved_plan, wording)["sentence"]).split()),
        section_meetings=" ".join(str(wording["section_meetings"]).split()),
        units=_count_phrase(len(resolved_plan.get("units") or []), "unit"))
    return _with_constraints(text, resolved_plan)


def _reference_organization(resolved_plan, wording):
    course = resolved_plan.get("course") or {}
    text = " ".join(str(wording["organization"]).split()).format(
        course=" ".join(str(course.get("title") or "").split()),
        units=_count_phrase(len(resolved_plan.get("units") or []), "unit"))
    return _with_constraints(text, resolved_plan)


def _worded_source_status(source, wording):
    """What one source line says about access and licence, stated separately and never stronger than the record: a
    licence is called confirmed only when its status is verified, and a stated licence says it is not yet confirmed."""
    status = wording["source_status"]
    access = str(source.get("access_status") or "")
    licence = source.get("license") or {}
    label = " ".join(str(licence.get("label") or "").split())
    template = status["licence"].get(str(licence.get("status") or "")) or status["licence"]["unverified"]
    if "{label}" in str(template) and not label:
        template = status["licence"]["unverified"]
    access_text = status["access"].get(access) or status["access"]["open_unverified"]
    return "%s; %s" % (" ".join(str(access_text).split()), " ".join(str(template).split()).format(label=label))


def _reference_needles(resolved_plan):
    """What a course reference keeps off every student page: (exact needles as (what, normalized text), years)."""
    facts = resolved_plan.get("syllabus_facts") or {}
    calendar = facts.get("calendar") or {}
    needles = []
    term = " ".join(str(facts.get("term") or "").split())
    if term:
        needles.append(("the term %r" % term, term.casefold()))
    years = set(re.findall(r"(?<!\d)\d{4}(?!\d)", term))
    for key in ("start_date", "end_date"):
        day = _plan_date(calendar.get(key))
        if day is None:
            continue
        what = "the term date %s" % day.isoformat()
        needles += [(what, day.isoformat()), (what, _human_date(day).casefold()),
                    (what, _human_date(day, with_year=False).casefold())]
        years.add(str(day.year))
    meeting = " ".join(str(facts.get("meeting_pattern") or "").split())
    if len(meeting) >= 4:
        needles.append(("the meeting pattern %r" % meeting, meeting.casefold()))
    return needles, sorted(years)


def _needle_hits(text, needles):
    normalized = " ".join(str(text or "").split()).casefold()
    hits = []
    for what, needle in needles:
        if re.search(r"(?<!\w)%s(?!\w)" % re.escape(needle), normalized) and what not in hits:
            hits.append(what)
    return hits


def _year_hits(text, years):
    return ["the calendar year %s" % year for year in years
            if re.search(r"(?<!\d)%s(?!\d)" % re.escape(year), str(text or ""))]


def _printed_wording(resolved_plan):
    """The plan wording a student-wording presentation's pages interpolate, as (course-level and logistics wording,
    content wording), each a list of (value, what): the title, course number, purpose, audience, constraints,
    public-site description and lab workloads; then the outcomes, unit titles and topics, source records, supplements
    note, and lab titles, purposes and downloads."""
    course = resolved_plan.get("course") or {}
    logistics = [(course.get("title"), "course.title"), (course.get("course_id"), "course.course_id"),
                 (resolved_plan.get("course_intent"), "course_intent"), (resolved_plan.get("audience"), "audience"),
                 (resolved_plan.get("constraints"), "constraints"),
                 ((resolved_plan.get("public_site") or {}).get("description"), "public_site.description")]
    content = []
    for outcome in resolved_plan.get("outcomes") or []:
        content.append(((outcome or {}).get("outcome"), "outcome %s" % (outcome or {}).get("id")))
    for unit in resolved_plan.get("units") or []:
        content.append(((unit or {}).get("title"), "unit %s title" % (unit or {}).get("unit_id")))
        for topic in (unit or {}).get("topics") or []:
            content.append((topic, "unit %s topic" % (unit or {}).get("unit_id")))
    posture = resolved_plan.get("source_posture") or {}
    for source in posture.get("open_sources") or []:
        for key in ("title", "author_or_org", "role"):
            content.append(((source or {}).get(key), "open source %s %s" % ((source or {}).get("source_id"), key)))
        content.append((((source or {}).get("license") or {}).get("label"),
                        "open source %s licence label" % (source or {}).get("source_id")))
    content.append((posture.get("supplements_note"), "source_posture.supplements_note"))
    for lab in ((resolved_plan.get(labs.FAMILY_ID) or {}).get("labs") or []):
        uid = (lab or {}).get("unit_id")
        logistics.append(((lab or {}).get("workload"), "lab %s workload" % uid))
        content += [((lab or {}).get("title"), "lab %s title" % uid), ((lab or {}).get("purpose"), "lab %s purpose" % uid)]
        for download in (lab or {}).get("downloads") or []:
            content += [((download or {}).get("name"), "lab %s download name" % uid),
                        ((download or {}).get("purpose"), "lab %s download purpose" % uid)]
    return logistics, content


def _reference_field_problems(resolved_plan):
    """A course reference prints no term, term date, meeting pattern, weekday, clock time, or calendar year. The plan
    still carries them; a field the reference's pages interpolate must not. Course-level and logistics wording (title,
    course number, purpose, audience, constraints, public-site description, lab workloads) carries none of them;
    content wording (outcomes, units, sources, lab titles and files) carries no term, term date, or meeting pattern,
    and may cite a year, a day, or a time as content."""
    needles, years = _reference_needles(resolved_plan)
    logistics, content = _printed_wording(resolved_plan)
    problems = []
    for value, what, is_logistics in [(v, w, True) for v, w in logistics] + [(v, w, False) for v, w in content]:
        text = " ".join(str(value or "").split())
        if not text:
            continue
        found = _needle_hits(text, needles)
        if is_logistics:
            found += _year_hits(text, years)
            if _WEEKDAY_RX.search(text) or _WEEKDAY_ABBREVIATION_RX.search(text):
                found.append("a weekday")
            if _CLOCK_RX.search(text):
                found.append("a clock time")
        for hit in found:
            problems.append("%s names %s, which the course reference presentation keeps off every student page: "
                            "reword it, or choose the offering presentation" % (what, hit))
    return problems


def _names_meeting_detail(text):
    """Whether one text names a day, a clock time, or a count or length: a meeting or contact pattern that names none
    (for example "online") carries no section's meeting detail."""
    return bool(_WEEKDAY_RX.search(text) or _WEEKDAY_ABBREVIATION_RX.search(text) or _CLOCK_RX.search(text)
                or _MEETING_LENGTH_RX.search(text) or _MEETING_COUNT_RX.search(text) or re.search(r"\d", text))


def _meeting_needles(resolved_plan):
    """What an offering keeps off every student page, exactly: the plan's own meeting pattern and contact pattern, each
    as (what, normalized text), when it names a meeting detail."""
    facts = resolved_plan.get("syllabus_facts") or {}
    course = resolved_plan.get("course") or {}
    needles = []
    for what, value in (("the meeting pattern", facts.get("meeting_pattern")),
                        ("the contact pattern", course.get("contact_pattern"))):
        text = " ".join(str(value or "").split()).rstrip(" .")
        if len(text) >= 4 and _names_meeting_detail(text):
            needles.append(("%s %r" % (what, text), text.casefold()))
    return needles


def _offering_field_problems(resolved_plan):
    """An offering prints no section's meeting days, clock times, or number or length of meetings: one course site can
    serve several sections, each meeting on its own days and times. The plan still carries its meeting and contact
    patterns; a field the offering's pages interpolate must not. No field names either pattern, and course-level and
    logistics wording (the fields a course reference holds to the same rule) names no weekday or clock time. Content
    wording may cite a day or a time as content, and a lab's workload may say how long the lab takes."""
    needles = _meeting_needles(resolved_plan)
    logistics, content = _printed_wording(resolved_plan)
    problems = []
    for value, what, is_logistics in [(v, w, True) for v, w in logistics] + [(v, w, False) for v, w in content]:
        text = " ".join(str(value or "").split())
        if not text:
            continue
        found = _needle_hits(text, needles)
        if is_logistics:
            if _WEEKDAY_RX.search(text) or _WEEKDAY_ABBREVIATION_RX.search(text):
                found.append("a weekday")
            if _CLOCK_RX.search(text):
                found.append("a clock time")
        for hit in found:
            problems.append("%s names %s, which the offering presentation keeps off every student page because one "
                            "course site can serve several sections that meet at different times: reword it"
                            % (what, hit))
    return problems


def _wording_plan_problems(resolved_plan, wording):
    """Everything in the plan the selected presentation's student wording cannot word honestly. Read-only."""
    problems = []
    calendar = ((resolved_plan.get("syllabus_facts") or {}).get("calendar") or {})
    start, end = _plan_date(calendar.get("start_date")), _plan_date(calendar.get("end_date"))
    for key, day in (("start_date", start), ("end_date", end)):
        if day is None:
            problems.append("syllabus_facts.calendar.%s %r is not a real calendar date" % (key, calendar.get(key)))
    if wording["presentation"] == "offering":
        if start is not None and end is not None and end < start:
            problems.append("the calendar ends (%s) before it starts (%s)" % (end.isoformat(), start.isoformat()))
        mode = str(((resolved_plan.get("course") or {}).get("delivery_mode")) or "")
        if mode not in (wording.get("delivery_modes") or {}):
            problems.append("course.delivery_mode %r has no student wording in this presentation, which words %s: no "
                            "stored value reaches a student page as it is stored" % (mode, sorted(wording["delivery_modes"])))
    for source in ((resolved_plan.get("source_posture") or {}).get("open_sources") or []):
        label = " ".join(str(((source or {}).get("license") or {}).get("label") or "").split())
        problem = _shell_field_problem(label, "open source %s licence label" % (source or {}).get("source_id"),
                                       table_or_link=True) if label else None
        if problem:
            problems.append(problem)
    if wording["presentation"] == "reference":
        problems += _reference_field_problems(resolved_plan)
    else:
        problems += _offering_field_problems(resolved_plan)
    return problems


def _offering_surface_problems(text, rel, needles):
    return ["%s names %s, which the offering presentation keeps off every student page" % (rel, hit)
            for hit in _needle_hits(text, needles)]


def _offering_config_problems(config, needles):
    """The emitted configuration of an offering: neither the meeting pattern nor the contact pattern anywhere in it."""
    return _offering_surface_problems(yaml.safe_dump(config, allow_unicode=True, width=10 ** 6), "_quarto.yml",
                                      needles)


def _reference_surface_problems(text, rel, guard):
    needles, _years = guard
    return ["%s names %s, which the course reference presentation keeps off every student page" % (rel, hit)
            for hit in _needle_hits(text, needles)]


def _reference_config_problems(config, guard):
    """The emitted configuration of a course reference: no term, term date, or meeting pattern anywhere in it, and no
    calendar year in its footer (the one place a site configuration prints a year)."""
    _needles, years = guard
    problems = _reference_surface_problems(yaml.safe_dump(config, allow_unicode=True, width=10 ** 6),
                                           "_quarto.yml", guard)
    footer = ((config.get("website") or {}).get("page-footer"))
    parts = footer.values() if isinstance(footer, dict) else [footer]
    for part in parts:
        for hit in _year_hits(part, years):
            problems.append("_quarto.yml page-footer names %s, which the course reference presentation keeps off "
                            "every student page" % hit)
    return problems


def _plan_reference_guard(resolved_plan):
    """The reference guard read from a RESOLVED plan's lifted wording (the bundle seam has no presentation record)."""
    if _plan_wording(resolved_plan).get("presentation") != "reference":
        return None
    return _reference_needles(resolved_plan)
