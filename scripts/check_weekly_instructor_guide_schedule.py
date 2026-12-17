#!/usr/bin/env python3
"""check:weekly_instructor_guide_schedule — the meeting authority's closed grammar.

CANDIDATE checker of the Weekly Instructor Guide kernel v0.1 (corrective mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-002). Validates one course_schedule record
(contract:weekly_instructor_guide_schedule): identity fields, week boundaries, date forms,
declared-weekday/date agreement, in-week dates, strict date order, unique meeting identities,
duplicate/collision refusal, and no-class conflicts. The kernel imports this module and derives a
plan's meeting instances only from a record this checker accepts. Evidence, not certification.
Exit 0 = clean. Writes nothing.
"""
import argparse
import datetime
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_schedule"
SCHEMA = "course_schedule"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
WEEKDAY_INDEX = {w: i for i, w in enumerate(WEEKDAYS)}
# The schedule is the OFFERING authority: it carries the structured offering identity and the
# course version alongside the course label and term, so nothing has to parse an offering out
# of a display label.
RECORD_FIELDS = ("schema_type", "course_label", "term", "course_version", "offering", "weeks")
WEEK_FIELDS = ("week", "start_date", "end_date", "meetings", "no_class")
MEETING_REQUIRED_FIELDS = ("label", "weekday", "date")
# slot and time are OPTIONAL offering facts: where the canonical schedule provides them, the guide
# may print them; where it does not, nothing invents one (product reconciliation V01-003).
MEETING_OPTIONAL_FIELDS = ("slot", "time")
MEETING_FIELDS = MEETING_REQUIRED_FIELDS + MEETING_OPTIONAL_FIELDS
NO_CLASS_FIELDS = ("weekday", "date", "reason")
TIME_RX = re.compile(r"^\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2}\s*(?:AM|PM)$")


def scope_slug(label):
    slug = re.sub(r"[^a-z0-9]+", "-", str(label).lower()).strip("-")
    return slug[:40] or "meeting"


def _date(value, where, errs):
    try:
        return datetime.date.fromisoformat(str(value))
    except (TypeError, ValueError):
        errs.append("%s carries a malformed date (%r)" % (where, value))
        return None


def validate_record(d, course_label=None, term=None, course_version=None, offering=None):
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(d, dict):
        return ["schedule is not a mapping"]
    for k in d:
        if str(k) not in RECORD_FIELDS and str(k) != "expect_error_contains":
            err("schedule carries unknown key %r; the grammar is closed" % k)
    if d.get("schema_type") != SCHEMA:
        err("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    for f in ("course_label", "term", "course_version", "offering"):
        if not str(d.get(f) or "").strip():
            err("missing %s — the schedule binds ONE course, term, course version, and offering "
                "exactly, and the offering identity is structured rather than parsed out of a "
                "display label" % f)
    for field, bound, what in (("course_label", course_label, "course"),
                               ("term", term, "term"),
                               ("course_version", course_version, "course version"),
                               ("offering", offering, "offering")):
        if bound is not None and str(d.get(field)) != str(bound):
            err("the schedule names %s %r and the plan binds %r — exact %s binding, never a "
                "resemblance; a sibling offering's calendar is a different calendar"
                % (what, d.get(field), bound, what))

    weeks = d.get("weeks")
    if not isinstance(weeks, list) or not weeks:
        err("schedule declares no weeks")
        weeks = []
    seen_weeks = set()
    for row in weeks:
        if not isinstance(row, dict):
            err("a week row is not a mapping")
            continue
        n = row.get("week")
        tag = "week %r" % (n,)
        for k in row:
            if str(k) not in WEEK_FIELDS:
                err("%s carries unknown key %r" % (tag, k))
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            err("%s is not a positive integer week number" % tag)
            continue
        if n in seen_weeks:
            err("%s repeats — week numbering is a set of distinct integers" % tag)
        seen_weeks.add(n)
        start = _date(row.get("start_date"), tag + " start_date", errs)
        end = _date(row.get("end_date"), tag + " end_date", errs)
        if start and end and end < start:
            err("%s ends before it starts" % tag)
        slugs = set()
        dates = set()
        last = None
        for m in (row.get("meetings") or []):
            if not isinstance(m, dict) or any(f not in m for f in MEETING_REQUIRED_FIELDS) or \
                    any(str(k) not in MEETING_FIELDS for k in m):
                err("%s meeting must be {label, weekday, date} plus optionally {slot, time}" % tag)
                continue
            if "time" in m and not TIME_RX.match(str(m.get("time") or "")):
                err("%s meeting time %r is not an H:MM-H:MM AM/PM span — the schedule is the only "
                    "time authority and an unparseable time binds nothing" % (tag, m.get("time")))
            if "slot" in m and not (isinstance(m.get("slot"), str) and m.get("slot").strip()
                                    and len(m.get("slot")) <= 40):
                err("%s meeting slot must be a short non-empty label" % tag)
            if m.get("weekday") not in WEEKDAY_INDEX:
                err("%s meeting weekday %r is outside the weekday vocabulary" % (tag, m.get("weekday")))
                continue
            md = _date(m.get("date"), "%s meeting" % tag, errs)
            if md is None:
                continue
            if start and end and not (start <= md <= end):
                err("%s meeting %s falls outside the week's own boundaries" % (tag, md))
            if md.weekday() != WEEKDAY_INDEX[m["weekday"]]:
                err("%s declares %s as a %s, but it is not — the schedule is the date authority "
                    "and an internally inconsistent schedule binds nothing"
                    % (tag, m.get("date"), m.get("weekday")))
            if last is not None and md <= last:
                err("%s meetings are not in strictly increasing date order" % tag)
            last = md
            if md in dates:
                err("%s carries two meetings on %s — one meeting per day in this grammar" % (tag, md))
            dates.add(md)
            label = str(m.get("label") or "").strip()
            if not label:
                err("%s meeting has no label" % tag)
                continue
            slug = scope_slug(label)
            if slug in slugs:
                err("%s repeats the meeting identity %r" % (tag, label))
            slugs.add(slug)
        nc_dates = set()
        for m in (row.get("no_class") or []):
            if not isinstance(m, dict) or sorted(m) != sorted(NO_CLASS_FIELDS):
                err("%s no_class entry must be exactly {weekday, date, reason}" % tag)
                continue
            if m.get("weekday") not in WEEKDAY_INDEX:
                err("%s no_class weekday %r is outside the weekday vocabulary" % (tag, m.get("weekday")))
                continue
            md = _date(m.get("date"), "%s no_class" % tag, errs)
            if md is None:
                continue
            if start and end and not (start <= md <= end):
                err("%s no_class %s falls outside the week's own boundaries" % (tag, md))
            if md.weekday() != WEEKDAY_INDEX[m["weekday"]]:
                err("%s declares no-class %s as a %s, but it is not" % (tag, m.get("date"), m.get("weekday")))
            if md in dates:
                err("%s declares %s as both a meeting and a no-class day — a collision binds "
                    "nothing" % (tag, md))
            if md in nc_dates:
                err("%s repeats the no-class date %s" % (tag, md))
            nc_dates.add(md)
            if not str(m.get("reason") or "").strip():
                err("%s no_class entry states no reason — a dropped day names why" % tag)
    return errs


def validate_path(path, course_label=None, term=None):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable schedule: %s" % e]
    return validate_record(d, course_label=course_label, term=term)


def self_test():
    import copy
    errs = []
    clean_path = os.path.join(FIXTURES, "course_sources", "schedule.yml")
    with open(clean_path, encoding="utf-8") as fh:
        clean = yaml.safe_load(fh)
    base_identity = {"course_label": "STAT 20100", "term": "Fall 2099",
                     "course_version": "course-version-2099", "offering": "02"}
    found = validate_record(clean, **base_identity)
    if found:
        errs.append("clean fixture schedule rejected: %s" % found[:3])

    bad = sorted(glob.glob(os.path.join(FIXTURES, "course_sources", "schedule.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad schedule fixtures")
    for p in bad:
        b = os.path.basename(p)
        found = validate_path(p)
        if not found:
            errs.append("bad schedule fixture %s was NOT rejected" % b)
            continue
        with open(p, encoding="utf-8") as fh:
            dd = yaml.safe_load(fh) or {}
        want = str(dd.get("expect_error_contains") or "").strip() if isinstance(dd, dict) else ""
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s refused for the wrong reason: wanted %r, got %r"
                        % (b, want, found[:3]))

    def wk(m, n):
        return next(r for r in m["weeks"] if r["week"] == n)

    mutations = {
        "wrong course binding": (lambda m: None, {"course_label": "STAT 99999"}),
        "wrong term binding": (lambda m: None, {"term": "Spring 2099"}),
        "sibling offering's calendar": (lambda m: None, {"offering": "01"}),
        "sibling course version": (lambda m: None, {"course_version": "course-version-2098"}),
        "offering missing": (lambda m: m.pop("offering"), {}),
        "course version missing": (lambda m: m.pop("course_version"), {}),
        "malformed date": (lambda m: wk(m, 5)["meetings"][0].update({"date": "2099-13-40"}), {}),
        "weekday disagreement": (lambda m: wk(m, 5)["meetings"][0].update({"weekday": "tuesday"}), {}),
        "date outside week": (lambda m: wk(m, 5)["meetings"][0].update(
            {"date": "2099-09-15", "weekday": "tuesday"}), {}),
        "order violation": (lambda m: wk(m, 5).update({"meetings": list(reversed(wk(m, 5)["meetings"]))}), {}),
        "duplicate meeting identity": (lambda m: wk(m, 5)["meetings"].append(
            {"label": "Monday", "weekday": "saturday", "date": "2099-09-26"}), {}),
        "two meetings one day": (lambda m: wk(m, 5)["meetings"].append(
            {"label": "Studio", "weekday": "friday", "date": "2099-09-25"}), {}),
        "no-class collision": (lambda m: wk(m, 6)["no_class"].append(
            {"weekday": "wednesday", "date": "2099-09-30", "reason": "conflict"}), {}),
        "no-class without reason": (lambda m: wk(m, 6)["no_class"][0].update({"reason": ""}), {}),
        "duplicate week number": (lambda m: m["weeks"].append(dict(wk(m, 5))), {}),
        "unknown key": (lambda m: m.update({"obligations": []}), {}),
        "bool week": (lambda m: wk(m, 4).update({"week": True}), {}),
        "malformed meeting time": (lambda m: wk(m, 5)["meetings"][0].update({"time": "eleven"}), {}),
        "overlong slot": (lambda m: wk(m, 5)["meetings"][0].update({"slot": "x" * 60}), {}),
        "unknown meeting key": (lambda m: wk(m, 5)["meetings"][0].update({"lms_room": "y"}), {}),
    }
    for name, (mutate, kwargs) in mutations.items():
        m = copy.deepcopy(clean)
        try:
            mutate(m)
        except Exception as e:
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        base = dict(base_identity)
        base.update(kwargs)
        if not validate_record(m, **base):
            errs.append("mutation not caught: %s" % name)
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a course_schedule YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_schedule self-test: %s" % ("FAIL" if errs else "OK"))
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
