#!/usr/bin/env python3
"""check:assessment_program_guide_planning_export — the producer-side check of a planning export.

Assessment Production-owned (mission CURR-ASSESSMENT-GUIDE-METADATA-V01-001, 2026-09-12;
corrected at V01-002). The export artifact is a grammar 0.3.0 Weekly Instructor Guide assessment
projection; its closed grammar is the Authoring-owned consumer contract's and is checked through
that checker, never through a second copy. What THIS check adds is the producer's obligations:

  * --path <export>: the record is a grammar 0.3.0 planning export (the consumer grammar plus
    the export authority, method, execution scope, settings, and anchors), and nothing else is
    admitted under this check;
  * --path <export> --input-root <program root> --plan <resolved plan> --schedule <calendar>:
    RE-DERIVATION, BYTE-EXACT — the export is recomposed from the named resolved program plan,
    its recorded approval, and the named calendar, and its raw bytes must equal the bytes the
    exporter would write. The verifier is chosen by the record's own execution scope: a
    synthetic evaluation export re-derives through the synthetic path (which requires the
    program's bound syllabus status to be the synthetic one); an ordinary export re-derives
    through the normal entry, which corroborates the seam's recorded owner activation first
    (active under the governed root since 2026-09-23) and refuses INACTIVE SEAM before it opens
    anything wherever the seam is not active. A drifted plan, a substituted approval, a changed
    calendar, an edited export, or a line-ending conversion is a finding;
  * --self-test: the mapping rules in isolation over in-memory records — teaching week from the
    calendar and the occurrence DATE (the fall-break shape), meeting hint from the meeting,
    `unscheduled` off-meeting, the no-class calendar conflict and its out-of-class exception,
    the in-class-sitting-on-a-non-meeting-day conflict, the declared and undeclared settings,
    the reported calendar gap, the family words, the missing-duration and unexportable-title
    refusals, chronological sequence, the honest not_applicable week, and byte-exact
    serialization — plus the committed export fixtures and the normal entry's gate: INACTIVE
    SEAM, export and verify alike, under an explicitly inactive authority copy, and under the
    governed root a passed gate that still refuses a synthetic evaluation export by its scope.

Evidence, not certification: a verified export proves the producer read what it says it read
and mapped it the way the records say; it says nothing about whether any assessment exists,
takes that long, or suits the course. Exit 0 = clean. Writes nothing, except that --self-test
builds its inactive authority copy in a temporary folder of its own and removes it.
"""
import argparse
import copy
import datetime
import glob
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _assessment_program as prog  # noqa: E402
import _assessment_program_cadence as cadence_model  # noqa: E402
import _assessment_program_guide_export as exporter  # noqa: E402
import check_assessment_program_plan_structure as prog_plan  # noqa: E402
import check_weekly_instructor_guide_assessment_projection as proj_check  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:assessment_program_guide_planning_export"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures", "projections")


def validate_record(record):
    """Producer-side record obligations: the consumer grammar, at grammar 0.2.0, and nothing else."""
    errs = list(proj_check.validate_record(record))
    if not isinstance(record, dict):
        return errs
    if proj_check.record_grammar(record) != proj_check.GRAMMAR_EXPORT:
        errs.append("this is not a grammar %s planning export (record_version %r) — a historical "
                    "0.1.0 projection is Authoring-owned synthetic metadata and is not this "
                    "producer's artifact" % (proj_check.GRAMMAR_EXPORT, record.get("record_version")))
    return errs


def validate_path(path, input_root=None, plan_rel=None, schedule=None):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
        record = yaml.safe_load(raw.decode("utf-8"))
    except UnicodeDecodeError as e:
        return ["the export is not strict UTF-8 (%s)" % e]
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable export: %s" % e]
    errs = validate_record(record)
    if errs:
        return errs
    if input_root or plan_rel or schedule:
        if not (input_root and plan_rel and schedule):
            return ["re-derivation needs all three of --input-root, --plan, and --schedule"]
        # the verifier follows the record's own execution scope; the ordinary verifier is the
        # normal entry, which refuses before it opens anything wherever the seam is not active
        verify = (exporter.verify_export_synthetic
                  if proj_check.execution_scope(record) == proj_check.SYNTHETIC_EVALUATION_SCOPE
                  else exporter.verify_export)
        try:
            verify(path, plan_rel, input_root, schedule)
        except prog.AssessmentProgramError as e:
            return ["re-derivation refused: %s" % e]
    return errs


# --- the self-test world: in-memory records only -------------------------------------------------
def _stamped_resolved_plan(declarations=None):
    """The AP plan checker's own clean fixture, stamped with derived occurrences the way
    resolution stamps them (the export reads the stamped resolved form)."""
    plan = prog_plan._valid_plan_fixture()
    if declarations is not None:
        plan["syllabus_declarations"] = declarations
    universe, _ex = cadence_model.expand_universe(plan["syllabus_declarations"])
    derived = {o["occurrence_id"]: o for o in universe}
    stamped = []
    for artifact in plan["artifacts"]:
        occurrence = derived[artifact["occurrence_id"]]
        entry = dict(artifact)
        entry["occurrence"] = {"week": occurrence.get("week"), "date": occurrence.get("date"),
                               "unresolved": bool(occurrence.get("unresolved"))}
        stamped.append(entry)
    plan["artifacts"] = stamped
    return plan


def _schedule(weeks, meet=("monday", "wednesday", "friday"), no_class=None):
    """A guide schedule over the fixture course: weeks is [(teaching_week, start_iso)]."""
    rows = []
    for number, start_iso in weeks:
        start = datetime.date.fromisoformat(start_iso)
        row = {"week": number, "start_date": start.isoformat(),
               "end_date": (start + datetime.timedelta(days=4)).isoformat(), "meetings": []}
        for offset in range(5):
            day = start + datetime.timedelta(days=offset)
            name = cadence_model.WEEKDAYS[day.weekday()]
            if (no_class or {}).get(day.isoformat()):
                row.setdefault("no_class", []).append(
                    {"weekday": name, "date": day.isoformat(), "reason": no_class[day.isoformat()]})
            elif name in meet:
                row["meetings"].append({"label": name.capitalize(), "weekday": name,
                                        "date": day.isoformat(), "time": "9:05-9:55 AM"})
        rows.append(row)
    return {"schema_type": "course_schedule", "course_label": "SYN 101", "term": "Fall 2099",
            "course_version": "cv-2099", "offering": "01", "weeks": rows}


def _compose(plan, schedule, week):
    return exporter.compose_export(plan, "f" * 64, {"approval_id": "apa-selftest-00000000"},
                                   schedule, "e" * 64, week, "Robin Fixture Owner", "2099-09-01",
                                   proj_check.SYNTHETIC_EVALUATION_SCOPE)


def _declare_setting(plan, family_key, value):
    for f in plan["syllabus_declarations"]["families"]:
        if f["family_key"] == family_key:
            f["setting"] = {"value": value, "evidence": "Where this happens, in the syllabus."}
    return plan


def self_test():
    errs = []
    plan = _stamped_resolved_plan()
    # the fixture calendar: weeks 1..4 from 2099-08-24, exit tickets Mon+Wed, quizzes Fri,
    # no class 2099-09-07 (the week 3 Monday)
    ordinary = _schedule([(1, "2099-08-24"), (2, "2099-08-31"), (3, "2099-09-07"),
                          (4, "2099-09-14")], no_class={"2099-09-07": "holiday"})

    # 1. an ordinary week: identity, family, placement, planned duration, chronological sequence
    try:
        record, excluded = _compose(plan, ordinary, 2)
    except prog.AssessmentProgramError as e:
        errs.append("ordinary week refused: %s" % e)
        record = {"entries": []}
    refs = [(e["assessment_ref"], e["meeting_hint"], e["family"], e["planned_duration_minutes"],
             e["sequence"], e["setting"]) for e in record["entries"]]
    # the fixture declares no setting anywhere, so every entry is EXPLICITLY undeclared — a
    # meeting-day date never makes an in-class sitting
    want = [("exit-tickets-w02-mon", "monday", "exit_ticket", 10, 1, "undeclared"),
            ("exit-tickets-w02-wed", "wednesday", "exit_ticket", 10, 2, "undeclared"),
            ("homework-w02-thu", "unscheduled", "homework", 10, 3, "undeclared"),
            ("weekly-quizzes-w02-fri", "friday", "quiz", 10, 4, "undeclared")]
    if refs != want:
        errs.append("ordinary week mapped wrongly: %s" % refs)
    if record.get("status") != "available" or record.get("week") != 2:
        errs.append("ordinary week record is not an available week-2 export")
    if record.get(proj_check.EXECUTION_SCOPE_KEY) != proj_check.SYNTHETIC_EVALUATION_SCOPE:
        errs.append("the composed record does not carry the execution scope it was composed under")
    # a declared setting is carried verbatim from the family declaration
    declared = _declare_setting(_declare_setting(copy.deepcopy(plan), "weekly_quizzes", "in_class"),
                                "homework", "out_of_class")
    try:
        record, _ = _compose(declared, ordinary, 2)
        settings = {e["assessment_ref"]: e["setting"] for e in record["entries"]}
        if settings != {"exit-tickets-w02-mon": "undeclared", "exit-tickets-w02-wed": "undeclared",
                        "homework-w02-thu": "out_of_class", "weekly-quizzes-w02-fri": "in_class"}:
            errs.append("declared settings mapped wrongly: %s" % settings)
    except prog.AssessmentProgramError as e:
        errs.append("declared-settings case refused: %s" % e)
    # byte-exact serialization: the ONE byte form, UTF-8, LF, deterministic
    data = exporter.serialize_export_bytes(record)
    if b"\r" in data or data != exporter.serialize_export_bytes(copy.deepcopy(record)):
        errs.append("export serialization is not deterministic LF UTF-8")
    for e in record["entries"]:
        for forbidden in ("date", "occurrence") + proj_check.ENTRY_FORBIDDEN_V2:
            if forbidden in e:
                errs.append("export entry carries %r" % forbidden)

    # 2. the fall-break case: the program's arithmetic calendar keeps week 3 (2099-09-07..) as a
    # calendar week, while a teaching calendar that skips it numbers 2099-09-14 as teaching
    # week 3; the occurrences stamped calendar week 4 must export as teaching week 3, and the
    # sittings in the skipped week are reported as a calendar gap, never moved
    breaking = _schedule([(1, "2099-08-24"), (2, "2099-08-31"), (3, "2099-09-14")])
    try:
        record, excluded = _compose(plan, breaking, 3)
        stamped = {a["artifact_id"]: a["occurrence"]["week"] for a in plan["artifacts"]}
        got = {e["assessment_ref"]: e["week"] for e in record["entries"]}
        if not got or any(stamped[r] != 4 for r in got) or any(w != 3 for w in got.values()):
            errs.append("fall-break mapping: expected calendar-week-4 occurrences exported as "
                        "teaching week 3; got %s over stamped %s" % (got, stamped))
        gaps = [x for x in excluded if x["reason"].startswith("calendar gap")]
        if not gaps or any(stamped[x["artifact_id"]] != 3 for x in gaps):
            errs.append("the skipped calendar week's sittings must be reported as a calendar "
                        "gap: %s" % excluded)
    except prog.AssessmentProgramError as e:
        errs.append("fall-break case refused: %s" % e)

    # 3. an off-meeting date is unscheduled; a no-class date is a calendar conflict; a date in
    # no declared week is a reported gap, never a placement; nothing is moved
    two_day = _schedule([(1, "2099-08-24"), (2, "2099-08-31")], meet=("monday", "wednesday"))
    try:
        record, _ = _compose(plan, two_day, 2)
        hints = {e["assessment_ref"]: e["meeting_hint"] for e in record["entries"]}
        if hints.get("weekly-quizzes-w02-fri") != "unscheduled":
            errs.append("a Friday sitting in a Monday/Wednesday week must be unscheduled: %s" % hints)
    except prog.AssessmentProgramError as e:
        errs.append("unscheduled case refused: %s" % e)
    reading_day = _schedule([(1, "2099-08-24"), (2, "2099-08-31")],
                            no_class={"2099-09-04": "reading day"})
    try:
        _compose(plan, reading_day, 2)
        errs.append("an undeclared-setting sitting on a declared no-class day was NOT refused")
    except prog.AssessmentProgramError as e:
        if "CALENDAR CONFLICT" not in str(e) or "does not declare" not in str(e):
            errs.append("no-class conflict (undeclared) refused for the wrong reason: %s" % e)
    try:
        _compose(_declare_setting(copy.deepcopy(plan), "weekly_quizzes", "in_class"),
                 reading_day, 2)
        errs.append("an in-class sitting on a declared no-class day was NOT refused")
    except prog.AssessmentProgramError as e:
        if "CALENDAR CONFLICT" not in str(e) or "in-class sitting" not in str(e):
            errs.append("no-class conflict (in-class) refused for the wrong reason: %s" % e)
    # out-of-class work on a no-class day contradicts nothing: it is unscheduled, not refused
    try:
        record, _ = _compose(_declare_setting(copy.deepcopy(plan), "weekly_quizzes",
                                              "out_of_class"), reading_day, 2)
        hints = {e["assessment_ref"]: (e["meeting_hint"], e["setting"]) for e in record["entries"]}
        if hints.get("weekly-quizzes-w02-fri") != ("unscheduled", "out_of_class"):
            errs.append("out-of-class work on a no-class day must be unscheduled: %s" % hints)
    except prog.AssessmentProgramError as e:
        errs.append("out-of-class no-class-day case refused: %s" % e)
    # an in-class sitting on a day with no class meeting is a calendar conflict; the same date
    # is merely unscheduled for out-of-class work and for an undeclared setting
    try:
        _compose(_declare_setting(copy.deepcopy(plan), "weekly_quizzes", "in_class"), two_day, 2)
        errs.append("an in-class sitting on a non-meeting day was NOT refused")
    except prog.AssessmentProgramError as e:
        if "CALENDAR CONFLICT" not in str(e) or "no class meeting" not in str(e):
            errs.append("non-meeting-day conflict refused for the wrong reason: %s" % e)
    partial = _schedule([(1, "2099-08-24")])
    try:
        record, excluded = _compose(plan, partial, 1)
        if any(e["week"] != 1 for e in record["entries"]) or                 not any(x["reason"].startswith("calendar gap") for x in excluded):
            errs.append("sittings outside every declared schedule week must be reported as a "
                        "calendar gap and never placed: %s / %s" % (record["entries"], excluded))
    except prog.AssessmentProgramError as e:
        errs.append("partial-schedule case refused: %s" % e)

    # 4. a week the program plans nothing for is an honest not_applicable export
    quiet = _schedule([(1, "2099-08-24"), (2, "2099-08-31"), (3, "2099-09-07"),
                       (4, "2099-09-14"), (9, "2099-10-19")])
    try:
        record, _ = _compose(plan, quiet, 9)
        if record.get("status") != "not_applicable" or record.get("entries"):
            errs.append("a week with no planned sitting must export not_applicable")
    except prog.AssessmentProgramError as e:
        errs.append("quiet week refused: %s" % e)
    try:
        _compose(plan, ordinary, 12)
        errs.append("a teaching week the schedule does not declare was NOT refused")
    except prog.AssessmentProgramError:
        pass

    # 5. held and deferred artifacts are reported, never exported
    held = copy.deepcopy(plan)
    for a in held["artifacts"]:
        if a["artifact_id"] == "weekly-quizzes-w02-fri":
            a.clear()
            a.update({"artifact_id": "weekly-quizzes-w02-fri", "family_key": "weekly_quizzes",
                      "occurrence_id": "weekly_quizzes-w02-fri", "title": "held quiz",
                      "disposition": "hold", "hold_reason": "held by the self-test",
                      "occurrence": {"week": 2, "date": "2099-09-04", "unresolved": False}})
    try:
        record, excluded = _compose(held, ordinary, 2)
        if any(e["assessment_ref"] == "weekly-quizzes-w02-fri" for e in record["entries"]):
            errs.append("a held artifact was exported")
        if not any(x["artifact_id"] == "weekly-quizzes-w02-fri" and "hold" in x["reason"]
                   for x in excluded):
            errs.append("a held artifact was not reported as not exported")
    except prog.AssessmentProgramError as e:
        errs.append("held case refused: %s" % e)

    # 6. the refusals that keep an export honest: no planned duration, an unexportable title, a
    # family word the export cannot name, and a composed record the grammar refuses
    for label, mutate, needle in (
            ("missing planned duration",
             lambda a: a["expectations"].pop("student_time_minutes"), "no planned student time"),
            ("date in title", lambda a: a.update({"title": "Quiz 2099-09-04"}),
             "cannot be exported under its current title"),
            ("point value in title", lambda a: a.update({"title": "Quiz worth 10 points"}),
             "cannot be exported under its current title"),
            ("path in title", lambda a: a.update({"title": "bank/quiz-2"}),
             "cannot be exported under its current title")):
        mutated = copy.deepcopy(plan)
        for a in mutated["artifacts"]:
            if a["artifact_id"] == "weekly-quizzes-w02-fri":
                mutate(a)
        try:
            _compose(mutated, ordinary, 2)
            errs.append("%s was NOT refused" % label)
        except prog.AssessmentProgramError as e:
            if needle not in str(e):
                errs.append("%s refused for the wrong reason: %s" % (label, e))

    # 7. the family words: quiz_exam splits on the declared depth role, the rest map directly
    exam_plan = copy.deepcopy(plan)
    exam_plan["doctrine"]["depth_roles"]["weekly_quizzes"]["assessment_role"] = "exam"
    try:
        record, _ = _compose(exam_plan, ordinary, 2)
        fam = {e["assessment_ref"]: e["family"] for e in record["entries"]}
        if fam.get("weekly-quizzes-w02-fri") != "exam":
            errs.append("a quiz_exam family under an exam role must export as exam: %s" % fam)
    except prog.AssessmentProgramError as e:
        errs.append("exam-role case refused: %s" % e)
    for document_family, word in (("problem_set", "homework"), ("guided_worksheet", "worksheet"),
                                  ("analytic_project_brief", "project")):
        fam_plan = copy.deepcopy(plan)
        for f in fam_plan["syllabus_declarations"]["families"]:
            if f["family_key"] == "weekly_quizzes":
                f["document_family"] = document_family
        try:
            record, _ = _compose(fam_plan, ordinary, 2)
            fam = {e["assessment_ref"]: e["family"] for e in record["entries"]}
            if fam.get("weekly-quizzes-w02-fri") != word:
                errs.append("%s must export as %s: %s" % (document_family, word, fam))
        except prog.AssessmentProgramError as e:
            errs.append("%s family case refused: %s" % (document_family, e))

    # 8. the committed export fixtures
    clean = sorted(glob.glob(os.path.join(FIXTURES, "projection.*.export.clean.yml")))
    if not clean:
        errs.append("no committed clean export fixture under %s" % FIXTURES)
    for p in clean:
        found = validate_path(p)
        if found:
            errs.append("clean export fixture %s rejected: %s" % (os.path.basename(p), found))
    v1 = os.path.join(FIXTURES, "projection.week05.clean.yml")
    if not validate_path(v1):
        errs.append("a historical 0.1.0 projection was admitted as a producer export")
    for p in sorted(glob.glob(os.path.join(FIXTURES, "projection.export_*.bad.yml"))):
        if not validate_path(p):
            errs.append("bad export fixture %s was NOT rejected" % os.path.basename(p))
    # 9. the normal entry's gate (CURR-ASSESSMENT-GUIDE-TIMING-INTEGRATION-ACTIVATION-V01-001).
    # Until 2026-09-23 the governed root itself was inactive and this case proved the refusal
    # there. The inactive refusal is now proved under an EXPLICITLY INACTIVE authority copy (the
    # projection checker's self-test fixture: the governed contract and check with the contract's
    # lifecycle and record returned to their pre-activation values) in a temporary folder this
    # self-test owns and removes: export and verify alike refuse INACTIVE SEAM before any input.
    import shutil
    import tempfile
    fixture = os.path.join(FIXTURES, "projection.week05.export.clean.yml")
    missing_plan = "no-such.resolved.000000000000.yml"
    missing_root = os.path.join(ROOT, "no-such-root")
    missing_schedule = os.path.join(ROOT, "no-such-schedule.yml")
    scratch = tempfile.mkdtemp(prefix="apgpe-inactive-authority-")
    try:
        inactive = proj_check._inactive_authority_copy(scratch)
        for label, call in (
                ("verify", lambda: exporter.verify_export(
                    fixture, missing_plan, missing_root, missing_schedule,
                    activation_authority_root=inactive)),
                ("export", lambda: exporter.export_guide_planning(
                    missing_plan, missing_root, missing_schedule, 5,
                    os.path.join(ROOT, "no-such-out"), produced_by="Robin Fixture Owner",
                    activation_authority_root=inactive))):
            try:
                call()
                errs.append("the normal %s ran under an inactive authority" % label)
            except prog.AssessmentProgramError as e:
                if "INACTIVE SEAM" not in str(e):
                    errs.append("the normal %s refused for a reason other than the inactive seam: "
                                "%s" % (label, e))
    except ValueError as e:
        errs.append(str(e))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    # Under the governed root the seam is ACTIVE (Matt Hester's owner activation of 2026-09-23): the
    # normal verify passes its gate and reaches its own verification, which still refuses a
    # synthetic evaluation export by its scope before opening the program, so the two entry points
    # stay disjoint after activation.
    try:
        exporter.verify_export(fixture, missing_plan, missing_root, missing_schedule)
        errs.append("the active normal entry verified a synthetic evaluation export")
    except prog.AssessmentProgramError as e:
        if "INACTIVE SEAM" in str(e):
            errs.append("the normal entry reads the governed seam as inactive: %s" % e)
        elif "this is the ordinary verification" not in str(e):
            errs.append("the active normal entry refused a synthetic evaluation export for "
                        "another reason: %s" % e)
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a planning export YAML to validate")
    parser.add_argument("--input-root", default=None,
                        help="the program root, to re-derive the export from its sources")
    parser.add_argument("--plan", default=None,
                        help="the resolved program plan, relative to --input-root")
    parser.add_argument("--schedule", default=None, help="the guide's canonical schedule calendar")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_assessment_program_guide_planning_export self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path, input_root=args.input_root, plan_rel=args.plan,
                             schedule=args.schedule)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
