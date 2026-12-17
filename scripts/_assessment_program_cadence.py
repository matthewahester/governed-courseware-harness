"""The structured cadence / occurrence model of the Assessment Program kernel.

WHY THIS EXISTS. The first Assessment Program draft let a caller write a free-text cadence note
and then hand-author whatever artifact list it liked. That is not a syllabus-derived inventory: a
caller could silently drop the third exit ticket, invent a fourth quiz, or rewrite the rhythm
while keeping the old quotes, and nothing would notice. This module replaces the free-text-only
model with a CLOSED structured declaration, and derives the occurrence universe DETERMINISTICALLY
from those declarations and the governed calendar.

The division of labour it enforces: the SYLLABUS (through its structured declarations) and the
CALENDAR determine WHICH assessments exist and WHEN. The caller determines only what each one
CONTAINS and whether it is produced, held, or deferred. The caller can neither invent nor omit an
occurrence.

WHAT THE EVIDENCE BINDING PROVES — AND WHAT IT DOES NOT. Each declared FACT (a weight, a date, a
cadence) carries its own quote. The kernel proves two mechanical things: that the quote appears in
the deterministic extraction of the bound syllabus, and that the fact's own tokens appear inside
that quote (the numeral for a weight, the date for a date, the weekday or interval words for a
cadence). It does NOT prove that the quote MEANS what the declaration says — no semantic claim is
made anywhere. A cadence whose tokens cannot be found mechanically must be declared
`human_interpreted` and carry the exact supporting passage, and the approval summary shows every
such interpretation to the human as an interpretation.
"""
from __future__ import annotations

import datetime
import re

# --- the closed cadence vocabulary ------------------------------------------------------------
KIND_RECURRING_WEEKDAYS = "recurring_weekdays"
KIND_WEEKLY = "weekly"
KIND_APPROX_BIWEEKLY = "approximately_biweekly"
KIND_EXPLICIT_DATES = "explicit_dates"
KIND_CHECKPOINTS = "checkpoints"
KIND_AMBIGUOUS = "ambiguous"
CADENCE_KINDS = (KIND_RECURRING_WEEKDAYS, KIND_WEEKLY, KIND_APPROX_BIWEEKLY, KIND_EXPLICIT_DATES,
                 KIND_CHECKPOINTS, KIND_AMBIGUOUS)

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
WEEKDAY_INDEX = {name: n for n, name in enumerate(WEEKDAYS)}
WEEKDAY_ABBREV = {name: name[:3] for name in WEEKDAYS}

# Exactly the fields each cadence kind may carry, beyond the shared evidence fields.
CADENCE_FIELDS = {
    KIND_RECURRING_WEEKDAYS: (("weekdays",), ("weeks",)),
    KIND_WEEKLY: (("weekday",), ("weeks",)),
    KIND_APPROX_BIWEEKLY: (("weekday", "interval_weeks"), ("start_week", "weeks")),
    KIND_EXPLICIT_DATES: (("dates",), ()),
    KIND_CHECKPOINTS: ((), ("dates", "checkpoint_count")),
    KIND_AMBIGUOUS: (("unresolved_reason",), ()),
}
SHARED_CADENCE_FIELDS = ("kind", "evidence", "corroboration")
OPTIONAL_SHARED_CADENCE_FIELDS = ("interpretation_note",)

CORROBORATION_MECHANICAL = "mechanical"
CORROBORATION_HUMAN = "human_interpreted"
CORROBORATIONS = (CORROBORATION_MECHANICAL, CORROBORATION_HUMAN)

# A family whose cadence resolves to no dated occurrence still occupies exactly one inventory
# slot, so it can never be silently dropped: it expands to ONE unresolved occurrence that must be
# held or deferred with a reason.
UNRESOLVED_SUFFIX = "unresolved"

MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september",
          "october", "november", "december")


def _normalize(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def _date(value):
    try:
        return datetime.datetime.strptime(str(value or ""), "%Y-%m-%d").date()
    except ValueError:
        return None


def date_tokens_present(date_obj, quote):
    """True when a quote mechanically names this date: the ISO spelling, or the month name with
    the day number. Nothing here interprets prose — it looks for the date's own tokens."""
    flat = _normalize(quote).lower()
    if date_obj.isoformat() in flat:
        return True
    month = MONTHS[date_obj.month - 1]
    if month in flat and re.search(r"\b%d\b" % date_obj.day, flat):
        return True
    return False


def weight_tokens_present(percent, quote):
    """True when a quote mechanically names this weight: the numeral, and a percent word."""
    flat = _normalize(quote).lower()
    number = ("%g" % float(percent))
    if not re.search(r"(?<![0-9.])%s(?![0-9])" % re.escape(number), flat):
        return False
    return "percent" in flat or "%" in flat


def cadence_tokens_present(cadence):
    """True when the cadence's OWN structured values appear in its quote. Kind by kind:
    weekday names for weekday-driven kinds, an interval phrase for a biweekly claim, the dates
    for explicit dates, a checkpoint word for checkpoints. Ambiguous kinds claim nothing
    mechanical and always require the human-interpreted label."""
    kind = cadence.get("kind")
    flat = _normalize(cadence.get("evidence")).lower()
    if not flat:
        return False
    if kind == KIND_RECURRING_WEEKDAYS:
        days = [str(d).lower() for d in cadence.get("weekdays") or []]
        return bool(days) and all(day in flat for day in days)
    if kind == KIND_WEEKLY:
        # when the declaration names a DAY, that day is the claim to corroborate ("each Friday"
        # corroborates a Friday rhythm); with no day, the weekly rhythm itself must be stated
        day = str(cadence.get("weekday") or "").lower()
        return day in flat if day else "week" in flat
    if kind == KIND_APPROX_BIWEEKLY:
        return bool(re.search(r"\b(two weeks|biweekly|bi-weekly|every other week|fortnight)\b",
                              flat))
    if kind == KIND_EXPLICIT_DATES:
        dates = [_date(d) for d in cadence.get("dates") or []]
        return bool(dates) and all(d is not None and date_tokens_present(d, flat) for d in dates)
    if kind == KIND_CHECKPOINTS:
        return bool(re.search(r"\bcheck[- ]?points?\b", flat))
    return False


def cadence_problems(cadence, what):
    """Everything structurally wrong with one cadence block. Empty list = a usable declaration."""
    problems = []
    if not isinstance(cadence, dict):
        return ["%s cadence is not a mapping" % what]
    kind = cadence.get("kind")
    if kind not in CADENCE_KINDS:
        return ["%s cadence kind %r is not one of %s" % (what, kind, list(CADENCE_KINDS))]
    required, optional = CADENCE_FIELDS[kind]
    allowed = set(SHARED_CADENCE_FIELDS) | set(OPTIONAL_SHARED_CADENCE_FIELDS) | set(required) \
        | set(optional)
    have = set(str(k) for k in cadence)
    missing = sorted((set(SHARED_CADENCE_FIELDS) | set(required)) - have)
    unknown = sorted(have - allowed)
    if missing or unknown:
        problems.append("%s cadence (%s) key set mismatch (missing %s, unknown %s); the cadence "
                        "grammar is closed per kind" % (what, kind, missing, unknown))
        return problems
    if not str(cadence.get("evidence") or "").strip():
        problems.append("%s cadence carries no evidence quote" % what)
    if cadence.get("corroboration") not in CORROBORATIONS:
        problems.append("%s cadence corroboration %r is not one of %s"
                        % (what, cadence.get("corroboration"), list(CORROBORATIONS)))

    if kind == KIND_RECURRING_WEEKDAYS:
        days = cadence.get("weekdays")
        if not isinstance(days, list) or not (1 <= len(days) <= 7) or \
                any(str(d).lower() not in WEEKDAY_INDEX for d in days):
            problems.append("%s cadence weekdays must be 1..7 names drawn from %s"
                            % (what, list(WEEKDAYS)))
        elif len({str(d).lower() for d in days}) != len(days):
            problems.append("%s cadence repeats a weekday" % what)
    if kind in (KIND_WEEKLY, KIND_APPROX_BIWEEKLY):
        if str(cadence.get("weekday") or "").lower() not in WEEKDAY_INDEX:
            problems.append("%s cadence weekday %r is not a weekday name"
                            % (what, cadence.get("weekday")))
    if kind == KIND_APPROX_BIWEEKLY:
        interval = cadence.get("interval_weeks")
        if not isinstance(interval, int) or isinstance(interval, bool) or not (2 <= interval <= 8):
            problems.append("%s cadence interval_weeks %r is not a whole number of weeks in 2..8"
                            % (what, interval))
        start = cadence.get("start_week", 1)
        if not isinstance(start, int) or isinstance(start, bool) or start < 1:
            problems.append("%s cadence start_week %r is not a positive week number"
                            % (what, start))
    if kind == KIND_EXPLICIT_DATES:
        dates = cadence.get("dates")
        if not isinstance(dates, list) or not (1 <= len(dates) <= 30):
            problems.append("%s cadence must declare 1..30 explicit dates" % what)
        else:
            seen = set()
            for value in dates:
                if _date(value) is None:
                    problems.append("%s cadence date %r is not a YYYY-MM-DD date" % (what, value))
                elif str(value) in seen:
                    problems.append("%s cadence repeats the date %r" % (what, value))
                seen.add(str(value))
    if kind == KIND_CHECKPOINTS:
        dates = cadence.get("dates")
        count = cadence.get("checkpoint_count")
        if dates is not None:
            if not isinstance(dates, list) or not (1 <= len(dates) <= 12) or \
                    any(_date(v) is None for v in dates):
                problems.append("%s cadence checkpoint dates must be 1..12 YYYY-MM-DD dates"
                                % what)
        if count is not None:
            if not isinstance(count, int) or isinstance(count, bool) or not (1 <= count <= 12):
                problems.append("%s cadence checkpoint_count %r is not a whole number in 1..12"
                                % (what, count))
        if dates is None and count is None:
            problems.append("%s cadence declares checkpoints but neither their dates nor how "
                            "many; a checkpoint the syllabus does not pin down is an ambiguity, "
                            "declared as one" % what)
    if kind == KIND_AMBIGUOUS:
        if not str(cadence.get("unresolved_reason") or "").strip():
            problems.append("%s cadence is declared ambiguous but names no unresolved reason"
                            % what)
    weeks = cadence.get("weeks")
    if weeks is not None and weeks != "all":
        if not isinstance(weeks, list) or not weeks or \
                any(not isinstance(w, int) or isinstance(w, bool) or w < 1 for w in weeks):
            problems.append("%s cadence weeks must be 'all' or a list of week numbers" % what)
        elif sorted(weeks) != list(weeks) or len(set(weeks)) != len(weeks):
            problems.append("%s cadence weeks must be ascending and distinct" % what)

    # --- the honesty rule: a mechanical claim must actually be mechanically corroborable -------
    if cadence.get("corroboration") == CORROBORATION_MECHANICAL and not problems:
        if kind == KIND_AMBIGUOUS:
            problems.append("%s cadence is ambiguous and cannot claim mechanical corroboration; "
                            "an ambiguity is declared, not proven" % what)
        elif not cadence_tokens_present(cadence):
            problems.append("%s cadence claims mechanical corroboration but its own values do "
                            "not appear in its evidence quote; declare it human_interpreted with "
                            "the exact supporting passage, or cite the passage that names them"
                            % what)
    if cadence.get("corroboration") == CORROBORATION_HUMAN:
        if not str(cadence.get("interpretation_note") or "").strip():
            problems.append("%s cadence is human_interpreted but carries no interpretation note; "
                            "a reading a human must check is shown to the human with the passage "
                            "it rests on" % what)
    return problems


# =====================================================================================================
# DETERMINISTIC EXPANSION — the occurrence universe, derived from declarations and the calendar
# =====================================================================================================
def _weeks_in_scope(cadence, calendar_weeks):
    scope = cadence.get("weeks", "all")
    if scope == "all" or scope is None:
        return list(calendar_weeks)
    wanted = set(scope)
    return [w for w in calendar_weeks if w["week"] in wanted]


def _date_for(week, weekday_name):
    start = _date(week["start_date"])
    if start is None:
        return None
    offset = (WEEKDAY_INDEX[str(weekday_name).lower()] - start.weekday()) % 7
    return start + datetime.timedelta(days=offset)


def _occurrence(family_key, occurrence_id, week, date_obj, label):
    return {"occurrence_id": occurrence_id, "family_key": family_key, "week": week,
            "date": date_obj.isoformat() if date_obj else None, "label": label}


def expand_family(family, calendar):
    """The occurrence universe of ONE declared family, derived from its structured cadence and the
    governed calendar. Deterministic and side-effect free: same declaration, same calendar, same
    list, in the same order, always.

    Dates outside the term and dates the calendar declares as no-class are EXCLUDED, and the
    exclusion is reported so the summary can say why an expected occurrence is absent. A cadence
    that pins nothing down expands to exactly one UNRESOLVED slot, so an ambiguity occupies an
    inventory row instead of vanishing."""
    key = str(family.get("family_key") or "")
    cadence = family.get("cadence") or {}
    kind = cadence.get("kind")
    weeks = calendar.get("weeks") or []
    term_start = _date(calendar.get("term_start"))
    term_end = _date(calendar.get("term_end"))
    excluded_dates = {str(entry.get("date")) for entry in calendar.get("no_class_dates") or []}
    by_date = {}
    for week in weeks:
        start = _date(week.get("start_date"))
        if start is not None:
            for offset in range(7):
                by_date[(start + datetime.timedelta(days=offset)).isoformat()] = week["week"]

    occurrences, excluded = [], []

    def admit(week_number, date_obj, label):
        if date_obj is None:
            return
        iso = date_obj.isoformat()
        if term_start and date_obj < term_start:
            excluded.append({"date": iso, "reason": "before the term begins"})
            return
        if term_end and date_obj > term_end:
            excluded.append({"date": iso, "reason": "after the term ends"})
            return
        if iso in excluded_dates:
            excluded.append({"date": iso, "reason": "the calendar declares no class that day"})
            return
        suffix = WEEKDAY_ABBREV[WEEKDAYS[date_obj.weekday()]]
        occurrences.append(_occurrence(key, "%s-w%02d-%s" % (key, week_number, suffix),
                                       week_number, date_obj, label))

    if kind == KIND_RECURRING_WEEKDAYS:
        for week in _weeks_in_scope(cadence, weeks):
            for weekday in cadence.get("weekdays") or []:
                admit(week["week"], _date_for(week, weekday), week.get("label"))
    elif kind == KIND_WEEKLY:
        for week in _weeks_in_scope(cadence, weeks):
            admit(week["week"], _date_for(week, cadence.get("weekday")), week.get("label"))
    elif kind == KIND_APPROX_BIWEEKLY:
        interval = int(cadence.get("interval_weeks") or 2)
        start_week = int(cadence.get("start_week", 1) or 1)
        for week in _weeks_in_scope(cadence, weeks):
            if week["week"] < start_week:
                continue
            if (week["week"] - start_week) % interval:
                continue
            admit(week["week"], _date_for(week, cadence.get("weekday")), week.get("label"))
    elif kind in (KIND_EXPLICIT_DATES, KIND_CHECKPOINTS):
        for n, value in enumerate(cadence.get("dates") or [], 1):
            date_obj = _date(value)
            iso = date_obj.isoformat() if date_obj else str(value)
            week_number = by_date.get(iso)
            if week_number is None:
                excluded.append({"date": iso,
                                 "reason": "the date falls outside every declared week"})
                continue
            if kind == KIND_CHECKPOINTS:
                if date_obj is not None and iso not in excluded_dates:
                    occurrences.append(_occurrence(key, "%s-checkpoint-%d" % (key, n),
                                                   week_number, date_obj, "checkpoint %d" % n))
                else:
                    excluded.append({"date": iso,
                                     "reason": "the calendar declares no class that day"})
            else:
                admit(week_number, date_obj, None)

    if not occurrences:
        # an unresolved slot: the family is declared, nothing datable was derived, and the
        # inventory must still account for it explicitly
        occurrences.append({"occurrence_id": "%s-%s" % (key, UNRESOLVED_SUFFIX),
                            "family_key": key, "week": None, "date": None,
                            "label": None, "unresolved": True})
    return occurrences, excluded


def expand_universe(declarations):
    """The complete occurrence universe of a program, in declaration order then chronological
    order. This is the set an inventory must account for EXACTLY — no invention, no omission."""
    calendar = declarations.get("calendar") or {}
    universe, exclusions = [], {}
    for family in declarations.get("families") or []:
        occurrences, excluded = expand_family(family, calendar)
        universe.extend(occurrences)
        if excluded:
            exclusions[str(family.get("family_key") or "")] = excluded
    return universe, exclusions


def universe_ids(declarations):
    universe, _exclusions = expand_universe(declarations)
    return [o["occurrence_id"] for o in universe]
