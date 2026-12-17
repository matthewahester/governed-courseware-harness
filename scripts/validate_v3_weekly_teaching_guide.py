#!/usr/bin/env python3
"""validate_v3_weekly_teaching_guide — the dedicated synthetic validator of the Weekly Instructor
Guide's SECOND format, the teaching guide (mission CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, revised
by its corrective 001: one guide for the whole week, organized by the week's learning objectives).

WHAT IT PROVES, over synthetic material only:
  * the FIRST format is untouched: the first format's Markdown, HTML, approval summary, and run
    report, composed from the standard synthetic fixtures, hash to the SHA-256 values pinned at
    canonical 639caf7 (WT01-WT04), and its profiles, the three earlier epochs, the Program runbook and
    policy, and the version constants are the bytes and values they were; the live default is the
    2026-12-09 owner epoch at the bytes its selection recorded, and the 2026-10-02 activation's
    records are the bytes it pinned, its selector recovered byte for byte (WT05);
  * the teaching format's records — the content profile, the print profile, and the advisory
    authoring standard — validate, are active under the 2026-10-02 owner epoch that pins them by
    digest, and refuse their grammar's negatives (WT06-WT09);
  * the teaching format's document grammar, composition, and rendered half: the overview, then one
    section per learning objective in the objectives' order; every likely confusion a student's words
    and a reply; one quick check per objective that is not graded work; no graded work anywhere; no
    day name, meeting pattern, clock time, meeting length, or class minutes in the composed guide; the
    gathered open questions and the single review line; the flowing layout; the worked examples and
    extra problems with recomputed arithmetic and the per-objective and weekly floors; and every
    variety rule with a passing and a failing case (WT10-WT83);
  * the SELECTION GATE both ways (WT84): in the 2026-10-02 authority world a plan naming the teaching
    pair, or neither pin, resolves the teaching pair, and one naming the first format's pair refuses;
    in an authority world where the 2026-08-29-r1 epoch is current (the selector as it stood at
    639caf7) the activated teaching pair refuses and the first pair resolves. Under the 2026-10-02
    activation (its authority world since the 2026-12-09 selection: byte copies of the records the
    kernel reads, with the selector as the activation left it, byte for byte) the
    complete lifecycle runs, a teaching-format request with time allocations or a bound projection is
    refused with a plain message, and THE TWO-PATTERN IDENTITY TEST holds: the same guide under a
    Monday/Wednesday/Friday plan at 50 minutes and a Tuesday/Thursday plan at 75 minutes, which
    differ only in section label and meeting pattern, prints byte-identical Markdown and HTML and
    renders PDFs with the same page count and the same extracted text (WT85-WT92);
  * corrective 002's planning and writing rules, each with passing and failing cases (WT93-WT149):
    the composed week map and its order, places to stop, the required takeaways, data and result
    tables, questions to ask the class, the single quick-check statement, self-contained board
    problems, the honest-claims screen applying and not applying by objective, the real-data source
    line, the shared example's two-objective limit, the materials and choices leftovers, the
    plan-time refusal of every instructor decision the format does not use with its plain message,
    the approval summary without the unused glosses, the printed layout (no forced page before the
    objectives, the week map on one page, each solution with its wrong turn), and the profile
    refusals named one by one;
  * corrective 003's fixes, each both ways (WT150-WT179): the honest-claims screen's objective test,
    term by term, and its reach (only the text the guide's author writes); the board-problem list,
    widened and narrowed, with curly quotes read as straight ones; a result table that cannot take a
    statement's data off the board; the records' text; questions for the class found in their place;
    a warm-up or lecture recorded not_applicable; malformed input refused by name; a takeaway ending
    inside a curly quote; a carried decision the format uses that prints nowhere; the demonstration
    week as the format's model; and the run report's lines saying what each screen checks;
  * the 2026-10-02 activation (WT180-WT182), in its authority world: one standalone teaching-format
    week, from resolution through its one approval question, approval, production, and the
    package check, bound to the epoch's exact pins; a NEW plan naming the first format's pair refused
    as an UNSELECTED PROFILE; and a plan resolved, approved, and produced under the r1 epoch whose
    plan and package still verify under the 2026-10-02 activation, because the epoch it bound is
    re-measured;
  * the second edition, 0.2.0, SELECTED by the 2026-12-09 owner epoch (WT195-WT223): the first
    edition's compositions byte-identical; the second edition's profiles valid, active, and named
    back by that epoch alone; the fixture week
    held to its caps and composed with every record feature; caps refusing and budgets warning; the
    step-table, lettered-part, and causal-diagram grammars and the pairing rule refusing their
    negatives; and the calm layout's render checks, on synthetic word boxes and on real Edge prints
    with negative controls (a line wider than the column, a page before the week map, no page
    footer). The real prints need Poppler's pdftotext (-bbox): CURRICULUM_AGENT_V3_PDFTOTEXT names
    it where the first pdftotext on PATH is Xpdf's; without it WT213-WT216 are governed skips
    (registries/expected_skips.v3.yml) and WT212 still checks every rule over synthetic word boxes.
    Under the repository's own live default (WT222-WT223) a plan naming neither pin resolves the
    second edition's pair from the 2026-12-09 epoch and a new plan naming either earlier pair is
    refused; the fixture week, held to the caps, runs the complete lifecycle with a real print when
    Poppler's pdftotext is named, and without it production refuses by name and promotes nothing.

CASE IDS are plain numbers (WT01-WT223), in the order the cases run, so the validator runner reads
every result line as a manifest row.

ISOLATION, as in the weekly validator: one temporary world under the system temp directory holds
every input root, every package home, every delivery place, the r1-current authority worlds, and the
kernel's attempt history (EXECUTION_ROOT is re-pointed there and restored afterward). The kernel's
and the package checker's ROOT are re-pointed at an r1-current world only for the duration of a
first-format step (WT84, WT182) and restored in `finally`; every teaching-format lifecycle case runs
under the repository's own authority, the actual activation. Nothing in the repository is written;
`git status --porcelain` is proven unchanged. Evidence, not certification: the mechanical rules
checked here are structural checks over the record, not a judgment of teaching quality.

Exit 0 = clean; prints RESULT: N ERROR.
"""
import copy
import datetime
import hashlib
import json  # noqa: F401  (kept for parity with the weekly validator's helpers)
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _validator_runtime as rt  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
import _weekly_instructor_guide as wig  # noqa: E402
import check_weekly_instructor_guide_default_authority as da_check  # noqa: E402
import check_weekly_instructor_guide_document as doc_check  # noqa: E402
import check_weekly_instructor_guide_extra_problems as epc  # noqa: E402, F401
import check_weekly_instructor_guide_package as pkg_check  # noqa: E402
import check_weekly_instructor_guide_plan_structure as plan_check  # noqa: E402
import check_weekly_instructor_guide_print_profile as print_check  # noqa: E402
import check_weekly_instructor_guide_profile as profile_check  # noqa: E402
try:  # the second format's module; absent from a checkout that predates the format
    import _weekly_teaching_guide_format as tfmt  # noqa: E402
except ImportError:  # pragma: no cover - reached only in a negative-control checkout
    tfmt = None

ROOT = os.path.dirname(HERE)
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")
TEACHING_DOC = os.path.join(FIXTURES, "teaching_format", "guide_document.week05.teaching.yml")
# (corrective 002) the instructor-input record the teaching worlds bind: the standard record's identity
# with only the decision the teaching format uses; the standard record shows the plan-time refusal
TEACHING_INPUT = os.path.join(FIXTURES, "teaching_format", "teaching_decisions.teaching.yml")
FIRST_FORMAT_GLOSSES = ("what to do when the room does not respond",
                        "whether class time repeats the reading or works past it",
                        "the one thing this meeting exists to do",
                        "the likely error and what to say to it",
                        "what is in scope today and what to leave for later",
                        "whether to hold spare work, and how much",
                        "what the public course site IS for a term")
TEACHING_PROFILE_REL = "template_profiles/instructor_guide.weekly_teaching_guide.yml"
TEACHING_PRINT_REL = "template_profiles/instructor_guide.weekly_teaching_guide_print.yml"
STANDARD_REL = "controls/pedagogy/weekly_teaching_guide_authoring_standard.yml"
# THE ACTIVATION (2026-10-02): Matt Hester's owner epoch that makes the teaching format the default, and
# the raw SHA-256 of the records it moved, as committed (every one is LF-pinned)
ACTIVATION_EPOCH_ID = "weekly_instructor_guide_default_epoch_2026_10_02"
ACTIVATION_EPOCH_REL = "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-10-02.yml"
ACTIVATION_PINS = {
    "decisions/instructor_guide/weekly_instructor_guide_current_default.yml":
        "647e65dbdc0fd2e0e25c761759ff70524aea154669c927b0fed9c085572c9f76",
    ACTIVATION_EPOCH_REL:
        "e974476dfd135c26a2f556be25ab2f811e44ade67c95e564bc8e045f106c818d",
    "template_profiles/instructor_guide.weekly_teaching_guide.yml":
        "e6ff150688cf4e98beff8ed57d40b68848a1527bea28667639fd30736b9c2914",
    "template_profiles/instructor_guide.weekly_teaching_guide_print.yml":
        "2da375566e01ce758086e67273ebcdea007c2595f5392b903b0b2be5b9c1020a",
}
# THE SECOND EDITION'S SELECTION (2026-12-09, CURR-GUIDE-V02-ASSESSMENT-HARDEN-001): Matt Hester's owner
# epoch that makes the teaching format's second edition (0.2.0, the calm layout) the default, and the
# raw SHA-256 of the records it moved, as recorded (every one is LF-pinned). Since then the cases written
# for the 2026-10-02 activation run in its authority world (`october_authority_world`).
LIVE_EPOCH_ID = "weekly_instructor_guide_default_epoch_2026_12_09"
LIVE_EPOCH_REL = "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml"
TEACHING_PROFILE_V2_REL = "template_profiles/instructor_guide.weekly_teaching_guide_v2.yml"
TEACHING_PRINT_V2_REL = "template_profiles/instructor_guide.weekly_teaching_guide_print_v2.yml"
LIVE_PINS = {
    "decisions/instructor_guide/weekly_instructor_guide_current_default.yml":
        "f7bfc9e21a0083fe42100c295578d0311fecf48cc6e4529a1ca5b3f2ba1c3d69",
    LIVE_EPOCH_REL:
        "eae8b77ae6ebeda7e7db9846ac3a297094fde25b96f3382d33e47558d15f1348",
    TEACHING_PROFILE_V2_REL:
        "200889fab47c1c588518231cfe6994ac16389324eea75fe15b4ed45344649fc3",
    TEACHING_PRINT_V2_REL:
        "e03d653c35e72eac6c5f611cbd0e00e59d5d8cdeeda10e3e95cea83306a3dc97",
}
# the first format's exact pair, as the 2026-08-28 epoch selected it and as every earlier epoch pins it
FIRST_FORMAT_PINS = {
    "profile": {"ref": "template_profile:instructor_guide_weekly_guide",
                "template_kind": "weekly_instructor_guide_profile", "version": "0.6.0",
                "record_path": "template_profiles/instructor_guide.weekly_guide.yml",
                "record_sha256": "4e0d5b41614c8be2bb15aaa497fb7f6004a42bef164604590066e43811e971c1"},
    "print_profile": {"ref": "template_profile:instructor_guide_weekly_guide_print",
                      "template_kind": "weekly_instructor_guide_print_profile", "version": "0.3.0",
                      "record_path": "template_profiles/instructor_guide.weekly_guide_print.yml",
                      "record_sha256": "0b6897edfd7d83cf3ddfe47a9f01cd42f884ee8afb0ee07a84f5f172b459334e"},
}
EXPORT_REL = "projections/projection.week05.export.clean.yml"
ALLOCATIONS = [{"assessment_ref": "exit-tickets-w05-mon", "meeting_scope": "monday",
                "sitting_minutes": 10, "transition_minutes": 2},
               {"assessment_ref": "weekly-quizzes-w05-fri", "meeting_scope": "friday",
                "sitting_minutes": 15, "transition_minutes": 3}]
PERSONS = ("Casey", "Quill")
# THE TWO MEETING PATTERNS of the identity test: the standard fixture section (offering 02, Monday,
# Wednesday, and Friday at 50 minutes) and a Tuesday/Thursday section (offering 01, 75 minutes). The
# Tuesday/Thursday world re-binds the instructor's meeting-scoped decisions to its own meetings.
NOT_APPLICABLE_REASON = "the teaching format leaves graded work out of the guide"
TTH_OFFERING = "01"
TTH_TIME = "9:30-10:45 AM"
TTH_REBIND = {"monday": "tuesday", "wednesday": "thursday", "friday": "thursday"}
WEEKDAY_WORDS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")

# THE FIRST FORMAT'S COMPOSITIONS, pinned at canonical 639caf7 (WT01-WT04). Composed from the
# standard synthetic fixtures by `_golden_compositions` below — the clean week-5 record, the same
# record with time plans derived over the grammar 0.3.0 export, and the same with an out-of-class
# workload entry — through functions that exist unchanged at 639caf7, so these cases pass there too.
GOLDEN_639CAF7 = {
    "plain.html": "1220de95229e9a7d4363a2c5ce554bebc2bd5f75d1c7e04430db03afe3591cd8",
    "plain.md": "5f4d141a95426baaeddc2397b05473362a45c929ae9aec96884cba31bcd15004",
    "plain.report-legacy.md": "5f9277264c2e56a10d3c52d96af0ef6cbb33ac0e87902449e894c3501cbe4149",
    "plain.report-nr.md": "3e436c42ab12e18a2b31af5e6ff72b4fd4ee878bbf6945fe17fc55d5c6b613d7",
    "plain.report.md": "5f9277264c2e56a10d3c52d96af0ef6cbb33ac0e87902449e894c3501cbe4149",
    "plain.summary.md": "7ad6cf34fb3d91e6063145a4754117aa10b137d8e344704a519561f4ad1985ed",
    "timed.html": "0c66afd71a500688dbc9915a5fbee7ec85ca6cfa220b4a1a5aa5ec33d39b22c8",
    "timed.md": "0535246a739e23842934f289e3f3f440ebd3a7be22a501856565895ac9d5eb95",
    "timed.report-legacy.md": "83cedbdb4b3a679778c8c7cd2e567320804d84e9eb28a03f29b28696b2c8013c",
    "timed.report-nr.md": "e3c63f5b331cacba0a51dd790898a6592b753c7d29b51a25a5cdc92c540c0a03",
    "timed.report.md": "fda1fba8a1bcb80188cd3511b96b73607fe6a5a96f7c4252854d6e9aa99bd57b",
    "timed.summary.md": "e5770cee36c43f9b68f5259004d763fcc0c0b430a2753aec89fd1abf77e51f34",
    "workload.html": "0b093a2bea887a7af37d1decd5026f4f503838aa2c7ecf8d5a9609751ac211dd",
    "workload.md": "b2a3179c063698f9708bfe03133bf16146f89f65c3dd1fa5331fa3540fd14ecd",
    "workload.report-legacy.md": "83cedbdb4b3a679778c8c7cd2e567320804d84e9eb28a03f29b28696b2c8013c",
    "workload.report-nr.md": "e3c63f5b331cacba0a51dd790898a6592b753c7d29b51a25a5cdc92c540c0a03",
    "workload.report.md": "fda1fba8a1bcb80188cd3511b96b73607fe6a5a96f7c4252854d6e9aa99bd57b",
    "workload.summary.md": "d514d28d458c8c4af3b85c91b4269aebc8326f7f1a795bd4618432a9459781d1",
}
# THE STANDING RECORDS, raw SHA-256 at canonical 639caf7 (every one is LF-pinned, so a checkout's
# working-tree bytes are these bytes). (2026-10-02 activation) The selector, c828585d.. at 639caf7, left
# this table when the activation repointed it; its pin is in ACTIVATION_PINS. Every record still here is
# unchanged by the activation.
STANDING_639CAF7 = {
    "template_profiles/instructor_guide.weekly_guide.yml":
        "4e0d5b41614c8be2bb15aaa497fb7f6004a42bef164604590066e43811e971c1",
    "template_profiles/instructor_guide.weekly_guide_print.yml":
        "0b6897edfd7d83cf3ddfe47a9f01cd42f884ee8afb0ee07a84f5f172b459334e",
    "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-28.yml":
        "861c948916f54ca5ae962a7d120ecc2c77848273ec15c442cb2a770ac698d4d2",
    "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-29.yml":
        "8a48e450660b1b185af2538fe66d3bb06a5aafc3c0d2df5104b96aa1ecf2d168",
    "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-29-r1.yml":
        "45dff9789bb19940c27e0d3a6eeae8e793f8bd5dfed425732c816570353a4c65",
    "runbooks/authoring/instructor_guide_program.yml":
        "0f41e4cf7269d7d1e93eeb04535b2e6227b438a52d2d3ccd9009e58bd7fc9d7e",
    "controls/policy/instructor_guide_program.yml":
        "04d849d1d321ec80582af69d4671dea4650d5ba0400ca6869dbe8be99bb367f4",
}
# The first format's meeting-page words and the first teaching layout's, none of which the revised
# teaching format prints.
MEETING_PAGE_LABELS = ("The move to land", "Possible opening", "At the board", "Prompts",
                       "Flexible flow", "If the room is quiet", "In scope / out of scope",
                       "Brief closing check", "Today in one line", "Plan for the class",
                       "Objectives (write on the board)", "Exit ticket or quiz",
                       "If you have extra time", "Time set aside for graded work",
                       "Graded work not scheduled into class time", "Graded work this week",
                       "The week at a glance", "Schedule notes")

ERRORS = []
CASES = [0]
_cases = rt.PrintingCases(CASES, ERRORS, detail_excerpt=None, needle_excerpt=300)
ok, fail, positive, negative = _cases.ok, _cases.fail, _cases.positive, _cases.negative
_sha, _read, _write = rt.sha256_file, rt.read_text, rt.write_text
_rmtree = rt.rmtree_reporting


def _need_format():
    if tfmt is None:
        raise AssertionError("the teaching-format module scripts/_weekly_teaching_guide_format.py is "
                             "absent from this checkout")


def _yaml(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _sha_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------------------------------
# the first format's compositions (the byte-identity cases)
# ---------------------------------------------------------------------------------------------------

def _golden_compositions():
    profile = profile_check.load_canonical()
    print_profile = print_check.load_canonical()
    doc = wig.synthetic_clean_document()
    plan = wig.synthetic_clean_plan_for_document()
    export = _yaml(os.path.join(FIXTURES, *EXPORT_REL.split("/")))
    timed_plan = copy.deepcopy(plan)
    timed_plan[plan_check.TIMING_REQUEST_KEY] = copy.deepcopy(ALLOCATIONS)
    timed_plan[plan_check.TIMING_DERIVED_KEY] = plan_check.derive_meeting_time_plans(
        ALLOCATIONS, export, timed_plan.get("meeting_instances"))
    timed_doc = copy.deepcopy(doc)
    retarget = {"wk05-exit-ticket-1": "exit-tickets-w05-mon",
                "wk05-quiz-1": "weekly-quizzes-w05-fri"}
    for role in timed_doc["roles"]:
        for claim in role.get("claims") or []:
            sref = str(claim.get("source_ref") or "")
            if sref.startswith("projection:"):
                claim["source_ref"] = "projection:%s" % retarget[sref.split(":", 1)[1]]
    timed_doc["assessment_refs"] = list(retarget.values())
    timed_doc[plan_check.TIMING_DERIVED_KEY] = copy.deepcopy(
        timed_plan[plan_check.TIMING_DERIVED_KEY])
    work_export = copy.deepcopy(export)
    work_export["entries"].append({"assessment_ref": "homework-w05-fri",
                                   "public_label": "Homework set 5", "family": "homework",
                                   "week": 5, "meeting_hint": "friday", "sequence": 3,
                                   "planned_duration_minutes": 80, "setting": "out_of_class"})
    work_plan = copy.deepcopy(timed_plan)
    work_plan[plan_check.WORKLOAD_DERIVED_KEY] = plan_check.derive_assessment_workload(work_export)
    work_doc = copy.deepcopy(timed_doc)
    work_doc[plan_check.WORKLOAD_DERIVED_KEY] = copy.deepcopy(
        work_plan[plan_check.WORKLOAD_DERIVED_KEY])
    receipt = {"mode": "initial", "produced_on": "2099-09-02T09:00:00", "pdf_reproducible": True}
    receipt_nr = {"mode": "revision", "produced_on": "2099-09-03T10:30:00",
                  "pdf_reproducible": False}
    out = {}
    for name, (d, p) in (("plain", (doc, plan)), ("timed", (timed_doc, timed_plan)),
                         ("workload", (work_doc, work_plan))):
        out["%s.md" % name] = wig.compose_markdown(d, profile, plan=p)
        out["%s.html" % name] = wig.compose_html(d, profile, print_profile, plan=p)
        out["%s.summary.md" % name] = wig.approval_summary_text(
            p, profile_record=profile, print_profile_record=print_profile)
        out["%s.report.md" % name] = wig.compose_run_report(d, p, receipt, profile)
        out["%s.report-nr.md" % name] = wig.compose_run_report(d, p, receipt_nr, profile)
        out["%s.report-legacy.md" % name] = wig.compose_legacy_run_report(d, p, receipt, profile)
    return out


def _golden_case(keys):
    def run():
        composed = _golden_compositions()
        bad = []
        for key in keys:
            got = _sha_text(composed[key])
            if got != GOLDEN_639CAF7[key]:
                bad.append("%s: %s.. (pinned %s..)" % (key, got[:12], GOLDEN_639CAF7[key][:12]))
        assert not bad, "the first format's composition changed: %s" % "; ".join(bad)
    return run


# ---------------------------------------------------------------------------------------------------
# the teaching format's records, the two meeting patterns, and the in-memory world
# ---------------------------------------------------------------------------------------------------

def _teaching_profiles(root=ROOT):
    return (_yaml(os.path.join(root, *TEACHING_PROFILE_REL.split("/"))),
            _yaml(os.path.join(root, *TEACHING_PRINT_REL.split("/"))))


def _public_texts():
    out = {}
    for rel in ("public_course/week05-comparing-groups.md", "public_course/index.md"):
        out[rel] = _read(os.path.join(FIXTURES, *rel.split("/")))
    return out


def _tth_instances():
    return [{"scope_id": "tuesday", "weekday": "tuesday", "date": "2099-09-22", "order_index": 1,
             "label": "Tuesday", "slot": "morning block", "time": TTH_TIME},
            {"scope_id": "thursday", "weekday": "thursday", "date": "2099-09-24", "order_index": 2,
             "label": "Thursday", "slot": "morning block", "time": TTH_TIME}]


def resolved_shape_plan(pattern="mwf"):
    """A resolved-shape plan for in-memory validation and composition. `mwf` is the standard fixture
    section; `tth` differs from it ONLY in its section label (offering 01) and its meeting pattern
    (Tuesday and Thursday at 75 minutes, with the instructor's meeting decisions re-bound to them).
    Neither declares allocations, and each declares the assessment projection not applicable. Each
    carries only the instructor decisions the teaching format uses (the teaching input record's), as
    a teaching-format plan must since corrective 002."""
    plan = plan_check._clean_fixture()
    plan["sources"]["assessment_projection"] = {"status": "not_applicable",
                                                "reason": NOT_APPLICABLE_REASON}
    keep = {d["decision_id"] for d in _yaml(TEACHING_INPUT)["decisions"]}
    plan["instructor_decisions"] = [d for d in plan["instructor_decisions"] if d["decision_id"] in keep]
    if pattern == "tth":
        plan["course"]["offering"] = TTH_OFFERING
        plan["meeting_instances"] = _tth_instances()
        for dec in plan["instructor_decisions"]:
            if dec.get("meeting_scope") in TTH_REBIND:
                dec["meeting_scope"] = TTH_REBIND[dec["meeting_scope"]]
    return plan


def bind(doc, plan, plan_ref=None, digest=None):
    """The record bound to one plan: its plan identity and the plan-mirroring fields the shared
    document grammar requires (the offering, the meeting scopes, the dropped meetings). None of these
    is printed by the teaching format."""
    d = copy.deepcopy(doc)
    digest = digest or wig.plan_digest(plan)
    d["plan_ref"] = plan_ref or "plan.weekly_guide.resolved.%s.yml" % digest[:12]
    d["plan_digest"] = digest
    d["course"]["offering"] = plan["course"]["offering"]
    d["meeting_scopes"] = [{"scope_id": m["scope_id"], "label": m["label"],
                            "order_index": m["order_index"]} for m in plan["meeting_instances"]]
    d["dropped_meetings"] = [{"weekday": m["weekday"], "reason": m["reason"]}
                             for m in (plan.get("dropped_meetings") or [])]
    return d


def _teaching_world():
    """The in-memory world every grammar case measures against: the teaching profiles, the export
    (for the negative cases only), a resolved-shape plan for the standard section, the clean teaching
    document bound to that plan, and the bound page texts."""
    profile, print_profile = _teaching_profiles()
    export = _yaml(os.path.join(FIXTURES, *EXPORT_REL.split("/")))
    plan = resolved_shape_plan("mwf")
    doc = bind(_yaml(TEACHING_DOC), plan)
    return {"profile": profile, "print_profile": print_profile, "export": export, "plan": plan,
            "doc": doc, "public": _public_texts(), "digest": wig.plan_digest(plan)}


def _validate(world, doc=None, plan=None, profile=None, print_profile=None, projection=None,
              public=True):
    plan = plan if plan is not None else world["plan"]
    view = dict(plan)
    view["_expected_digest"] = wig.plan_digest(plan)
    return doc_check.validate_record(
        doc if doc is not None else world["doc"],
        profile if profile is not None else world["profile"],
        print_profile=print_profile if print_profile is not None else world["print_profile"],
        plan=view, projection=projection,
        person_tokens=PERSONS, public_texts=(world["public"] if public else None))


def _refuses(world, mutate, needle, **kw):
    """A mutation of the clean teaching document refuses, and refuses for the named reason.

    A missing or wrong refusal is raised as an AssertionError, which the shared recorder always
    counts as a failure. (Corrective 001 found that the earlier form raised a RuntimeError whose
    message quoted the expected needle, and the recorder passes any refusal whose message contains
    the needle, so a negative case built on it could never fail.)"""
    def run():
        doc = copy.deepcopy(world["doc"])
        mutate(doc)
        problems = _validate(world, doc=doc, **kw)
        hits = [p for p in problems if needle in p]
        if not hits:
            raise AssertionError("the mutation was %s; the refusals were %s"
                                 % ("admitted" if not problems else "refused for other reasons",
                                    problems[:3]))
        raise RuntimeError("REFUSED: %s" % hits[0])
    return run


def _profile_refuses(world, mutate, needle):
    """A mutation of the teaching content profile refuses, for the named reason (corrective 002). Built
    like `_refuses`: a missing or wrong refusal raises an AssertionError, which always fails."""
    def run():
        _need_format()
        m = copy.deepcopy(world["profile"])
        mutate(m)
        problems = profile_check.validate_record(m)
        hits = [p for p in problems if needle in p]
        if not hits:
            raise AssertionError("the profile mutation was %s; the refusals were %s"
                                 % ("admitted" if not problems else "refused for other reasons",
                                    problems[:3]))
        raise RuntimeError("REFUSED: %s" % hits[0])
    return run


def _rendered_refuses(world, transform, needle):
    """A changed composition is refused by the rendered check, for the named reason (corrective 002).
    `transform` takes the clean composed Markdown and returns the changed one; it must change it."""
    def run():
        _need_format()
        md = _md(world)
        changed = transform(md)
        if changed == md:
            raise AssertionError("the transform did not change the composed guide")
        problems = doc_check.validate_rendered(world["doc"], world["profile"], changed,
                                               plan=world["plan"])
        hits = [p for p in problems if needle in p]
        if not hits:
            raise AssertionError("the changed composition was %s; the refusals were %s"
                                 % ("admitted" if not problems else "refused for other reasons",
                                    problems[:3]))
        raise RuntimeError("REFUSED: %s" % hits[0])
    return run


def _role(doc, rid, scope):
    return next(r for r in doc["roles"] if r["role_id"] == rid and r["scope"] == scope)


def _claim(doc, cid):
    for role in doc["roles"]:
        for c in role.get("claims") or []:
            if c.get("claim_id") == cid:
                return c
    raise AssertionError("no claim %s" % cid)


def _problem(doc, pid):
    return next(p for p in doc["extra_problems"] if p["problem_id"] == pid)


def _example(doc, eid):
    return next(e for e in doc["worked_examples"] if e["example_id"] == eid)


def _check(doc, sid):
    return next(q for q in doc["quick_checks"] if q["objective_scope"] == sid)


def _md(world, doc=None, plan=None):
    return wig.compose_markdown(doc or world["doc"], world["profile"], plan=plan or world["plan"])


def _html(world, doc=None, plan=None):
    return wig.compose_html(doc or world["doc"], world["profile"], world["print_profile"],
                            plan=plan or world["plan"])


# ---------------------------------------------------------------------------------------------------
# the r1-current authority world (2026-10-02 activation): the selector as it stood at canonical 639caf7
# ---------------------------------------------------------------------------------------------------
# Until 2026-10-02 the teaching format was proposed, and its lifecycle cases ran inside a TEST world with
# a test epoch and selector written there. Matt Hester's owner epoch of that day activated it, so those
# cases now run under the repository's own authority, the ACTUAL activation, with no substituted owner
# record. The one world left is the other side of the gate: an authority world in which the
# 2026-08-29-r1 epoch is current, the selector as it stood at 639caf7 (its pointer and its listing put
# back; the 2026-10-02 entry absent), with byte copies of every record the kernel reads through ROOT
# (the template profiles, the instructor-guide decision records as at 639caf7, the Program runbook and
# policy). WT84 shows the
# actual activated teaching pair refused there, and WT182 resolves and produces a first-format guide
# there. It is built only inside this run's temporary world.
R1_CURRENT_EPOCHS = (
    ("weekly_instructor_guide_default_epoch_2026_08_29_r1", "0.3.0",
     "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-29-r1.yml",
     "45dff9789bb19940c27e0d3a6eeae8e793f8bd5dfed425732c816570353a4c65", "current"),
    ("weekly_instructor_guide_default_epoch_2026_08_29", "0.3.0",
     "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-29.yml",
     "8a48e450660b1b185af2538fe66d3bb06a5aafc3c0d2df5104b96aa1ecf2d168", "superseded"),
    ("weekly_instructor_guide_default_epoch_2026_08_28", "0.2.0",
     "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-28.yml",
     "861c948916f54ca5ae962a7d120ecc2c77848273ec15c442cb2a770ac698d4d2", "superseded"),
)
R1_WORLD_PINNED = ("template_profiles/instructor_guide.weekly_guide.yml",
                   "template_profiles/instructor_guide.weekly_guide_print.yml",
                   "runbooks/authoring/instructor_guide_program.yml",
                   "controls/policy/instructor_guide_program.yml")


def r1_current_authority_world(root):
    """Write the r1-current authority world under `root` and return `root`. It holds byte copies of
    every record the kernel and the package checker read through their ROOT: the whole template_profiles
    tree (the activated teaching pair included, so the 639caf7 default can be seen refusing it), every
    decisions/instructor_guide record as it stood at 639caf7 (the 2026-10-02 epoch is not copied), and
    the Program runbook and policy. The selector is the live one with its pointer and its listing put
    back as they stood at 639caf7: each listed epoch keeps its 639caf7 identity, version, path, and
    digest, checked against the live listing and the bytes on disk before anything is copied. The world
    must validate live, or this raises."""
    live = _yaml(os.path.join(ROOT, *da_check.SELECTOR_RECORD.split("/"))) or {}
    listed = {e.get("decision_id"): e for e in live.get("known_epochs") or []}
    known = []
    for did, ver, rel, sha, status in R1_CURRENT_EPOCHS:
        entry = listed.get(did)
        assert entry is not None, "the live selector no longer lists %s" % did
        assert (str(entry.get("epoch_version")), entry.get("record"), entry.get("sha256")) == \
            (ver, rel, sha), "the live listing of %s differs from 639caf7's" % did
        assert _sha(os.path.join(ROOT, *rel.split("/"))) == sha, "%s is not its 639caf7 bytes" % rel
        known.append(dict(entry, status=status))
    known[0]["note"] = ("current in this validation world, as at canonical 639caf7: the 2026-08-29-r1 "
                        "correction epoch, before the 2026-10-02 teaching-format epoch")
    selector = dict(live, recorded_by="validation world: the selector as it stood at canonical 639caf7",
                    recorded_on="2026-08-29",
                    current_epoch={k: known[0][k] for k in ("decision_id", "epoch_version", "record",
                                                            "sha256")},
                    known_epochs=known)
    shutil.copytree(os.path.join(ROOT, "template_profiles"), os.path.join(root, "template_profiles"))
    source = os.path.join(ROOT, "decisions", "instructor_guide")
    for name in sorted(os.listdir(source)):
        rel = "decisions/instructor_guide/" + name
        if rel not in (ACTIVATION_EPOCH_REL, LIVE_EPOCH_REL, da_check.SELECTOR_RECORD) and \
                os.path.isfile(os.path.join(source, name)):
            dst = os.path.join(root, *rel.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(source, name), dst)
    for rel in R1_WORLD_PINNED:
        dst = os.path.join(root, *rel.split("/"))
        if not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, *rel.split("/")), dst)
    for later in (ACTIVATION_EPOCH_REL, LIVE_EPOCH_REL):
        assert not os.path.exists(os.path.join(root, *later.split("/"))), \
            "a later epoch (%s) reached the r1-current world" % later
    path = os.path.join(root, *da_check.SELECTOR_RECORD.split("/"))
    with open(path, "wb") as fh:
        fh.write(yaml.safe_dump(selector, sort_keys=False, allow_unicode=True,
                                width=100000).encode("utf-8"))
    problems = da_check.validate_live(root)
    assert not problems, "the r1-current authority world does not validate: %s" % problems[:3]
    return root


def selector_as_activated(live_bytes):
    """The weekly selector as the 2026-10-02 activation left it (and as it stood at 6f1c3d0), put back
    from the live selector's bytes by undoing exactly the 2026-12-09 repoint: the recorded_by and
    recorded_on lines, the current_epoch pointer, the 2026-12-09 listing, and the 2026-10-02 listing's
    status. Every undone text must stand exactly once. The caller holds the result to the
    activation's own pin of the selector."""
    text = live_bytes.decode("utf-8")
    pinned = ACTIVATION_PINS[ACTIVATION_EPOCH_REL]

    def once(old, new):
        assert text.count(old) == 1, "the live selector does not carry, exactly once: %r" % old[:80]
        return text.replace(old, new)
    text = once("integration and activation;\n  repointed at the 2026-12-09 epoch by "
                "CURR-GUIDE-V02-ASSESSMENT-HARDEN-001)\nrecorded_on: \"2026-12-09\"\n",
                "integration and activation)\nrecorded_on: \"2026-10-02\"\n")
    pointer = "current_epoch:\n  decision_id: %s\n  epoch_version: \"0.3.0\"\n  record: %s\n  sha256: %s\n"
    text = once(pointer % (LIVE_EPOCH_ID, LIVE_EPOCH_REL, LIVE_PINS[LIVE_EPOCH_REL]),
                pointer % (ACTIVATION_EPOCH_ID, ACTIVATION_EPOCH_REL, pinned))
    start = "  - decision_id: %s\n" % LIVE_EPOCH_ID
    stop = "  - decision_id: %s\n" % ACTIVATION_EPOCH_ID
    assert text.count(start) == 1 and text.count(stop) == 1 and text.index(start) < text.index(stop), \
        "the live selector does not list the 2026-12-09 epoch just before the 2026-10-02 one"
    text = text[:text.index(start)] + text[text.index(stop):]
    text = once("    sha256: %s\n    status: superseded\n" % pinned,
                "    sha256: %s\n    status: current\n" % pinned)
    return text.encode("utf-8")


def october_authority_world(root):
    """Write the 2026-10-02 authority world under `root` and return `root`: byte copies of every record
    the kernel and the package checker read through their ROOT (the whole template_profiles tree,
    every decisions/instructor_guide record but the 2026-12-09 epoch, and the Program runbook and
    policy), with the weekly selector put back as the 2026-10-02 activation left it, byte for byte:
    its digest is the activation's own pin. The cases written for that activation run here since the
    2026-12-09 selection. The world must validate live, or this raises."""
    rel_sel = da_check.SELECTOR_RECORD
    with open(os.path.join(ROOT, *rel_sel.split("/")), "rb") as fh:
        selector = selector_as_activated(fh.read())
    assert hashlib.sha256(selector).hexdigest() == ACTIVATION_PINS[rel_sel], \
        "the selector cannot be put back as the 2026-10-02 activation pinned it"
    shutil.copytree(os.path.join(ROOT, "template_profiles"), os.path.join(root, "template_profiles"))
    source = os.path.join(ROOT, "decisions", "instructor_guide")
    for name in sorted(os.listdir(source)):
        rel = "decisions/instructor_guide/" + name
        if rel not in (LIVE_EPOCH_REL, rel_sel) and os.path.isfile(os.path.join(source, name)):
            dst = os.path.join(root, *rel.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(source, name), dst)
    for rel in R1_WORLD_PINNED:
        dst = os.path.join(root, *rel.split("/"))
        if not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, *rel.split("/")), dst)
    with open(os.path.join(root, *rel_sel.split("/")), "wb") as fh:
        fh.write(selector)
    assert not os.path.exists(os.path.join(root, *LIVE_EPOCH_REL.split("/"))), \
        "the 2026-12-09 epoch reached the 2026-10-02 world"
    problems = da_check.validate_live(root)
    assert not problems, "the 2026-10-02 authority world does not validate: %s" % problems[:3]
    return root


_OCTOBER = {}


def _october(base):
    """The one 2026-10-02 authority world of this run, built on first use."""
    if "root" not in _OCTOBER or not os.path.isdir(_OCTOBER["root"]):
        _OCTOBER["root"] = october_authority_world(os.path.join(base, "authority-1002"))
    return _OCTOBER["root"]


class _Under:
    """Re-point the kernel's and the package checker's repository ROOT at an authority world (the
    r1-current world) for the duration of a block; restored on exit, whatever happens."""

    def __init__(self, root):
        self.root = root

    def __enter__(self):
        self.saved = (wig.ROOT, pkg_check.ROOT)
        wig.ROOT = self.root
        pkg_check.ROOT = self.root
        return self

    def __exit__(self, *exc):
        wig.ROOT, pkg_check.ROOT = self.saved
        return False


def copy_input_world(base, name, pattern="mwf", first_format_input=False):
    """One isolated session input root: the synthetic corpus, with the grammar 0.3.0 export's
    calendar anchor patched to the exact schedule bytes this world binds. The instructor-input record
    is the teaching input record (corrective 002: only the decision the format uses), unless
    `first_format_input` keeps the standard fixture's, which a teaching-format plan refuses. Under the
    `tth` pattern the schedule and the instructor-input record are the standard fixture's with exactly
    the section's differences: offering 01, and every week's meetings on Tuesday and Thursday at 75
    minutes (the fixture's one Friday reading day does not fall on this section), with any
    meeting-scoped decision re-bound to those meetings."""
    input_root = os.path.join(base, name)
    for sub in ("course_sources", "public_course", "projections", "instructor_input"):
        shutil.copytree(os.path.join(FIXTURES, sub), os.path.join(input_root, sub))
    for dirpath, dirnames, filenames in os.walk(input_root):
        for n in dirnames + filenames:
            try:
                os.chmod(os.path.join(dirpath, n), stat.S_IWRITE | stat.S_IREAD)
            except OSError:
                pass
    if not first_format_input:
        with open(os.path.join(input_root, "instructor_input", "teaching_decisions.yml"), "wb") as fh:
            fh.write(rt.read_bytes(TEACHING_INPUT))
    if pattern == "tth":
        sched_path = os.path.join(input_root, "course_sources", "schedule.yml")
        sched = _yaml(sched_path)
        sched["offering"] = TTH_OFFERING
        for w in sched["weeks"]:
            start = datetime.date.fromisoformat(str(w["start_date"]))
            w["meetings"] = [
                {"label": "Tuesday", "weekday": "tuesday",
                 "date": (start + datetime.timedelta(days=1)).isoformat(),
                 "slot": "morning block", "time": TTH_TIME},
                {"label": "Thursday", "weekday": "thursday",
                 "date": (start + datetime.timedelta(days=3)).isoformat(),
                 "slot": "morning block", "time": TTH_TIME}]
            w.pop("no_class", None)
        _write(sched_path, yaml.safe_dump(sched, sort_keys=False))
        input_path = os.path.join(input_root, "instructor_input", "teaching_decisions.yml")
        record = _yaml(input_path)
        record["offering"] = TTH_OFFERING
        record["record_id"] = "teaching-decisions-f2099-%s" % TTH_OFFERING
        for dec in record["decisions"]:
            if dec.get("meeting_scope") in TTH_REBIND:
                dec["meeting_scope"] = TTH_REBIND[dec["meeting_scope"]]
        _write(input_path, yaml.safe_dump(record, sort_keys=False, allow_unicode=True))
    export_path = os.path.join(input_root, *EXPORT_REL.split("/"))
    export = _yaml(export_path)
    export["provenance"]["schedule_sha256"] = _sha(
        os.path.join(input_root, "course_sources", "schedule.yml"))
    _write(export_path, yaml.safe_dump(export, sort_keys=False))
    return input_root


def teaching_request(input_root, target_root, delivery_path, inherit=True, offering="02",
                     plan_id="wigp-stat20100-f2099-week05-teaching"):
    """The week-5 request plan for the teaching format: pins omitted (inherited from the current
    epoch) or naming the teaching pair, the assessment projection declared not applicable, and no
    class-time allocation."""
    plan = _yaml(os.path.join(FIXTURES, "plan.weekly_guide.request.yml"))
    plan["course"]["offering"] = offering
    s = plan["sources"]
    s["official_syllabus"]["sha256"] = _sha(os.path.join(input_root, "course_sources", "syllabus.md"))
    s["schedule_calendar"]["sha256"] = _sha(os.path.join(input_root, "course_sources", "schedule.yml"))
    for m in s["public_course"]["members"]:
        m["sha256"] = _sha(os.path.join(input_root, *m["path"].split("/")))
    s["assessment_projection"] = {"status": "not_applicable", "reason": NOT_APPLICABLE_REASON}
    s["instructor_input"]["sha256"] = _sha(
        os.path.join(input_root, "instructor_input", "teaching_decisions.yml"))
    if inherit:
        plan.pop("profile")
        plan.pop("print_profile")
    else:
        plan["profile"] = {"ref": "template_profile:instructor_guide_weekly_teaching_guide",
                           "template_kind": "weekly_instructor_guide_profile", "version": "0.1.0",
                           "record_path": TEACHING_PROFILE_REL,
                           "record_sha256": _sha(os.path.join(wig.ROOT,
                                                              *TEACHING_PROFILE_REL.split("/")))}
        plan["print_profile"] = {"ref": "template_profile:instructor_guide_weekly_teaching_guide_print",
                                 "template_kind": "weekly_instructor_guide_print_profile",
                                 "version": "0.1.0", "record_path": TEACHING_PRINT_REL,
                                 "record_sha256": _sha(os.path.join(wig.ROOT,
                                                                    *TEACHING_PRINT_REL.split("/")))}
    plan["plan_id"] = plan_id
    plan["target_root"] = target_root
    plan["delivery"] = {"clean_pdf_path": delivery_path}
    return plan


def produce_teaching_week(base, tag, document=None, pattern="mwf"):
    """The complete synthetic lifecycle of one teaching-format week under whatever authority the
    kernel's ROOT names (since 2026-10-02 the repository's own, the actual activation): plan, recorded
    approval, and production with a real local print. Returns the facts a caller checks."""
    input_root = copy_input_world(base, "input-%s" % tag, pattern)
    target = os.path.join(base, "homes", "%s-guide" % tag)
    delivery = os.path.join(base, "delivered", "%s.pdf" % tag)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    os.makedirs(os.path.dirname(delivery), exist_ok=True)
    request = teaching_request(input_root, target, delivery,
                               offering=TTH_OFFERING if pattern == "tth" else "02",
                               plan_id="wigp-stat20100-f2099-week05-teaching-%s" % tag)
    request_path = os.path.join(input_root, "plan.weekly_teaching_guide.yml")
    _write(request_path, yaml.safe_dump(request, sort_keys=False))
    out = wig.prepare_plan(request_path, input_root)
    approval_path = wig.record_approval(out["resolved"], input_root, "Casey Quill", "approved")
    doc = bind(document if document is not None else _yaml(TEACHING_DOC), _yaml(out["resolved"]),
               plan_ref=os.path.basename(out["resolved"]), digest=out["digest"])
    doc_path = os.path.join(input_root, "guide_document.teaching.yml")
    _write(doc_path, yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))
    result = wig.produce(out["resolved"], approval_path, doc_path, input_root)
    return {"input_root": input_root, "target": target, "delivery": delivery, "plan": out,
            "approval": approval_path, "doc_path": doc_path, "result": result}


def _pdf_facts(pdf):
    """(page count from the PDF's own header, extracted text) — the local inspection tools."""
    info = subprocess.run([pdf_programs.require("pdfinfo"), pdf], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=120).stdout
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    text = subprocess.run([pdf_programs.require("pdftotext"), "-enc", "UTF-8", pdf, "-"], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=120).stdout
    return pages, text


# ---------------------------------------------------------------------------------------------------
# the battery
# ---------------------------------------------------------------------------------------------------

def _git_status():
    out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True,
                         timeout=300)
    return out.stdout


def _occurrence_page(sheets, needle, k):
    """The index of the page holding the k-th occurrence (from 1) of `needle` in the extracted text,
    or None."""
    seen = 0
    for i, page in enumerate(sheets):
        flat = " ".join(page.split())
        n = flat.count(needle)
        if seen + n >= k:
            return i
        seen += n
    return None


def main():
    try:
        wig._edge_binary()
    except Exception as e:  # noqa: BLE001
        print("ERROR: %s" % e)
        print("RESULT: 1 ERROR")
        return 1
    if not pdf_programs.available("pdftotext", "pdfinfo"):
        print("ERROR: the PDF inspection tools (pdftotext + pdfinfo) are unavailable; this validator "
              "FAILS rather than skip-passing")
        print("RESULT: 1 ERROR")
        return 1
    status_before = _git_status()
    system_temp = os.path.realpath(tempfile.gettempdir())
    base = os.path.realpath(tempfile.mkdtemp(prefix="v3-wtg-validation-"))
    if os.path.dirname(base) != system_temp:
        print("ERROR: the temporary world %r is not a direct child of %r" % (base, system_temp))
        print("RESULT: 1 ERROR")
        return 1
    real_execution_root = wig.EXECUTION_ROOT
    wig.EXECUTION_ROOT = os.path.join(base, "harness-mirror")
    os.makedirs(wig.EXECUTION_ROOT, exist_ok=True)
    print("=== validate_v3_weekly_teaching_guide (isolated world: %s) ===" % base)
    try:
        _run_battery(base)
    finally:
        wig.EXECUTION_ROOT = real_execution_root
        again = os.path.realpath(base)
        if os.path.dirname(again) == os.path.realpath(tempfile.gettempdir()) and \
                os.path.basename(again).startswith("v3-wtg-validation-"):
            refused = _rmtree(again)
            if refused or os.path.isdir(again):
                time.sleep(2.0)
                refused = _rmtree(again)
            if refused or os.path.isdir(again):
                ERRORS.append("CLEANUP INCOMPLETE: the temporary world %r survived two removal "
                              "passes" % again)
        else:
            ERRORS.append("CLEANUP REFUSED: %r no longer resolves to a direct child of the system "
                          "temp directory; nothing was removed" % again)
    status_after = _git_status()
    if status_after != status_before:
        ERRORS.append("ZERO-WRITE VIOLATION: git status changed across the run:\nBEFORE:\n%s\nAFTER:\n%s"
                      % (status_before, status_after))
    print("cases run: %d" % CASES[0])
    for e in ERRORS:
        print("ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(ERRORS))
    print("VERDICT: %s" % ("FAIL" if ERRORS else
                           "OK (the teaching format's records, grammar, composition, and synthetic "
                           "lifecycle are coherent, one guide serves both meeting patterns, and the "
                           "first format is byte-identical — EVIDENCE, not certification; the "
                           "mechanical rules are structural checks, not a judgment of teaching "
                           "quality; the format is selected by the 2026-10-02 owner epoch, its second "
                           "edition by the 2026-12-09 owner epoch, and its evidence stays synthetic)"))
    return 1 if ERRORS else 0


def _run_battery(base):
    # ================= the FIRST format is untouched ==================================================
    positive("WT01", "the first format's Markdown (plain, timed, workload) is byte-identical to its "
                     "composition at canonical 639caf7",
             _golden_case(("plain.md", "timed.md", "workload.md")))
    positive("WT02", "the first format's self-contained HTML (plain, timed, workload) is "
                     "byte-identical to 639caf7", _golden_case(("plain.html", "timed.html",
                                                                 "workload.html")))
    positive("WT03", "the first format's approval summary (plain, timed, workload) is byte-identical "
                     "to 639caf7", _golden_case(("plain.summary.md", "timed.summary.md",
                                                  "workload.summary.md")))
    positive("WT04", "the first format's run report — current, not reproducible, and the legacy "
                     "composition the package check admits — is byte-identical to 639caf7",
             _golden_case(tuple("%s.%s" % (n, k) for n in ("plain", "timed", "workload")
                                for k in ("report.md", "report-nr.md", "report-legacy.md"))))

    def _standing_unchanged():
        bad = [rel for rel, want in STANDING_639CAF7.items()
               if _sha(os.path.join(ROOT, *rel.split("/"))) != want]
        assert not bad, "standing records changed: %s" % bad
        assert wig.KERNEL_VERSION == "0.14.0", wig.KERNEL_VERSION
        assert wig.LEDGER_VERSION == "0.5.0", wig.LEDGER_VERSION
        import _instructor_guide_program as igp
        assert igp.PROGRAM_KERNEL_VERSION == "0.3.0", igp.PROGRAM_KERNEL_VERSION
        # (2026-12-09 selection) THE 2026-10-02 ACTIVATION'S RECORDS: its epoch and the teaching pair
        # are the bytes it pinned, and its selector, repointed since, is put back byte for byte by
        # undoing exactly the 2026-12-09 repoint
        sel = da_check.SELECTOR_RECORD
        bad = [rel for rel, want in ACTIVATION_PINS.items()
               if rel != sel and _sha(os.path.join(ROOT, *rel.split("/"))) != want]
        assert not bad, "the 2026-10-02 activation's records are not the bytes it pinned: %s" % bad
        with open(os.path.join(ROOT, *sel.split("/")), "rb") as fh:
            put_back = selector_as_activated(fh.read())
        assert hashlib.sha256(put_back).hexdigest() == ACTIVATION_PINS[sel], \
            "the selector is not the activation's with exactly the 2026-12-09 repoint"
        epoch = _yaml(os.path.join(ROOT, *ACTIVATION_EPOCH_REL.split("/")))
        sd = epoch["standing_defaults"]
        assert sd["content_profile"] == {
            "profile": "template_profile:instructor_guide_weekly_teaching_guide", "version": "0.1.0",
            "record": TEACHING_PROFILE_REL, "sha256": ACTIVATION_PINS[TEACHING_PROFILE_REL]}, sd
        assert sd["print_profile"] == {
            "profile": "template_profile:instructor_guide_weekly_teaching_guide_print", "version": "0.1.0",
            "record": TEACHING_PRINT_REL, "sha256": ACTIVATION_PINS[TEACHING_PRINT_REL]}, sd
        # THE LIVE DEFAULT, re-aimed on 2026-12-09 at the second edition's selection with the same
        # strength: the selector, the epoch, and the two profiles it selects are the bytes the selection
        # recorded; the current epoch selects the second edition's pair by its four exact facts; and the
        # 2026-10-02 epoch stays listed, superseded, at its pinned digest
        bad = [rel for rel, want in LIVE_PINS.items()
               if _sha(os.path.join(ROOT, *rel.split("/"))) != want]
        assert not bad, "the 2026-12-09 selection's records are not the bytes it recorded: %s" % bad
        selector = _yaml(os.path.join(ROOT, *sel.split("/")))
        assert selector["current_epoch"] == {
            "decision_id": LIVE_EPOCH_ID, "epoch_version": "0.3.0", "record": LIVE_EPOCH_REL,
            "sha256": LIVE_PINS[LIVE_EPOCH_REL]}, selector["current_epoch"]
        listed = {e["decision_id"]: e for e in selector["known_epochs"]}
        assert (listed[ACTIVATION_EPOCH_ID]["status"], listed[ACTIVATION_EPOCH_ID]["sha256"]) == \
            ("superseded", ACTIVATION_PINS[ACTIVATION_EPOCH_REL]), listed[ACTIVATION_EPOCH_ID]
        sd = _yaml(os.path.join(ROOT, *LIVE_EPOCH_REL.split("/")))["standing_defaults"]
        assert sd["content_profile"] == {
            "profile": SECOND_EDITION_IDS[0], "version": "0.2.0", "record": TEACHING_PROFILE_V2_REL,
            "sha256": LIVE_PINS[TEACHING_PROFILE_V2_REL]}, sd
        assert sd["print_profile"] == {
            "profile": SECOND_EDITION_IDS[1], "version": "0.2.0", "record": TEACHING_PRINT_V2_REL,
            "sha256": LIVE_PINS[TEACHING_PRINT_V2_REL]}, sd
        assert not da_check.validate_live(ROOT), da_check.validate_live(ROOT)[:2]
    positive("WT05", "the first format's profiles 0.6.0 and 0.3.0, the three earlier epochs, and the "
                     "Program runbook and policy are the bytes pinned at 639caf7; the kernel, ledger, "
                     "and Program kernel versions are unchanged; the live default authority validates "
                     "and, since the 2026-12-09 selection, selects the second edition's pair, with the "
                     "selector, the epoch, and both profiles at the bytes the selection recorded; the "
                     "2026-10-02 activation's epoch and teaching pair are the bytes it pinned, and its "
                     "selector is put back byte for byte by undoing exactly the 2026-12-09 repoint",
             _standing_unchanged)

    # ================= the teaching format's records ==================================================
    def _teaching_profile_record():
        _need_format()
        profile, _p = _teaching_profiles()
        assert not profile_check.validate_record(profile), profile_check.validate_record(profile)[:3]
        tf = tfmt.teaching_format_of(profile)
        assert tf and tf["authoring_standard"] == "control:weekly_teaching_guide_authoring_standard"
        assert tf["graded_work"] == "excluded" and tf["section_neutral"] is True
        assert tf["objective_spine"] == {"objectives_role": "week_learning_goals",
                                         "section_label": "Objective"}
        assert not [r for r in profile["roles"] if r["scope"] == "meeting"], "a meeting role is declared"
        assert [r["role_id"] for r in sorted((r for r in profile["roles"] if r["scope"] == "objective"),
                                             key=lambda r: r["order_index"])] == \
            ["objective_takeaways", "objective_warm_up", "objective_lecture",
             "objective_worked_examples", "objective_confusions", "objective_quick_check",
             "objective_notes_space"]
        reserve = profile["extra_problem_reserve"]
        assert reserve["min_per_objective"] == 1 and reserve["min_total"] == 6
        assert "min_per_meeting" not in reserve
        # (corrective 002) the planning declarations, and no first-format control read anywhere
        assert tf["week_map"]["label"] == "Week map" and tf["takeaways"] == {
            "role_id": "objective_takeaways", "required_at_every_objective": True}
        assert tf["stopping_points"] == {"label": "A good place to stop",
                                         "map_label": "Good places to stop"}
        assert tf["shared_example_max_objectives"] == 2 and tf["self_contained_problems"] is True
        assert tf["honest_claims"] == "descriptive_unless_objectives_name_inference"
        assert tfmt.read_controls(profile) == [], tfmt.read_controls(profile)
        assert tfmt.read_decision_kinds(profile) == ["accessibility_planning"]
        assert "lead_in" not in next(r for r in profile["roles"]
                                     if r["role_id"] == "objective_quick_check")
        assert "data_source" in reserve["problem_fields"]
        # (2026-10-02 activation) re-aimed from "proposed, unselected" at the actual activation: active,
        # naming the owner epoch back, and pinned by that epoch by id, version, path, and raw digest
        assert profile["lifecycle"] == "active", profile["lifecycle"]
        assert profile["selection_decision_ref"] == ACTIVATION_EPOCH_REL, \
            profile.get("selection_decision_ref")
        pin = _yaml(os.path.join(ROOT, *ACTIVATION_EPOCH_REL.split("/")))["standing_defaults"][
            "content_profile"]
        assert pin == {"profile": profile["id"], "version": str(profile["version"]),
                       "record": TEACHING_PROFILE_REL,
                       "sha256": _sha(os.path.join(ROOT, *TEACHING_PROFILE_REL.split("/")))}, pin
        assert profile["validation_scope"] == "synthetic_fixture_only"
        assert profile["version"] == "0.1.0"
        reg = _yaml(os.path.join(ROOT, "registries", "available_foundation.v3.yml"))
        ids = {e.get("id"): e.get("canonical_path") for e in reg.get("template_profiles") or []}
        assert ids.get(profile["id"]) == TEACHING_PROFILE_REL, "the content profile is not registered"
        attrs = subprocess.run(["git", "check-attr", "eol", "--", TEACHING_PROFILE_REL,
                                TEACHING_PRINT_REL], cwd=ROOT, capture_output=True, text=True,
                               timeout=60).stdout
        assert attrs.count("eol: lf") == 2, "the two teaching profiles are not pinned LF: %r" % attrs
    positive("WT06", "the teaching-format content profile validates, declares the format (the "
                     "objective spine, graded work excluded, section-neutral, and since corrective 002 "
                     "the week map, places to stop, required takeaways, the shared example's reach, "
                     "and the two writing screens) and names the authoring standard, declares the "
                     "overview and the seven objective sections and no meeting section, reads no "
                     "teaching control, floors of one problem per objective and six in all, is active "
                     "under the 2026-10-02 owner epoch, which pins it by id, version, path, and raw "
                     "digest, stays synthetic-only at 0.1.0, is registered, and both teaching "
                     "profiles are pinned LF", _teaching_profile_record)

    def _teaching_print_record():
        _need_format()
        _c, print_profile = _teaching_profiles()
        assert not print_check.validate_record(print_profile), \
            print_check.validate_record(print_profile)[:3]
        lay = tfmt.flowing_layout_of(print_profile)
        assert lay and lay["objectives_follow_overview"] is True and lay["objective_sections_flow"] is True
        assert lay["extra_problems_start_new_page"] is True and lay["table_cells_wrap"] is True
        assert lay["week_map_kept_on_one_page"] is True and lay["solution_kept_with_wrong_turn"] is True
        assert "meeting_starts_new_page" not in lay and "objectives_begin_new_page" not in lay
        assert print_profile["typography"]["body_pt"] == 11.0
        assert print_profile["typography"]["body_pt"] > print_check.load_canonical()[
            "typography"]["body_pt"], "body type is not larger than the first format's"
        # (2026-10-02 activation) re-aimed from "proposed, unselected" at the actual activation
        assert print_profile["lifecycle"] == "active", print_profile["lifecycle"]
        assert print_profile["selection_decision_ref"] == ACTIVATION_EPOCH_REL, \
            print_profile.get("selection_decision_ref")
        pin = _yaml(os.path.join(ROOT, *ACTIVATION_EPOCH_REL.split("/")))["standing_defaults"][
            "print_profile"]
        assert pin == {"profile": print_profile["id"], "version": str(print_profile["version"]),
                       "record": TEACHING_PRINT_REL,
                       "sha256": _sha(os.path.join(ROOT, *TEACHING_PRINT_REL.split("/")))}, pin
        reg = _yaml(os.path.join(ROOT, "registries", "available_foundation.v3.yml"))
        ids = {e.get("id"): e.get("canonical_path") for e in reg.get("template_profiles") or []}
        assert ids.get(print_profile["id"]) == TEACHING_PRINT_REL, "the print profile is not registered"
    positive("WT07", "the teaching-format print profile validates and declares the flowing one-column "
                     "layout — since corrective 002 the objectives' sections follow the overview "
                     "directly and flow one after another, the week map stays on one page, the extra "
                     "problems begin a new page with each solution kept with its wrong turn — with an "
                     "11 pt body (larger than the first format's 9.8 pt), is active under the "
                     "2026-10-02 owner epoch, which pins it by id, version, path, and raw digest, and "
                     "is registered", _teaching_print_record)

    def _standard():
        _need_format()
        import _control_model
        d = _yaml(os.path.join(ROOT, *STANDARD_REL.split("/")))
        assert not _control_model.validate_control_record(d), _control_model.validate_control_record(d)
        assert d["id"] == "control:weekly_teaching_guide_authoring_standard"
        assert d["kind"] == "pedagogy_pattern" and d["default_control_level"] == "advisory"
        assert d["decision_authority"] == "reviewer"
        rules = " ".join(" ".join(d["writing_rules"]).split()).lower()
        for needle in ("full sentences", "definitions", "learning objectives", "one guide for every "
                       "section", "never name a day of the week", "no class minutes", "every step",
                       "a thing a student says and the reply", "quick check", "not graded work",
                       "new settings", "full solution", "no assessment content",
                       "place no graded work",
                       # corrective 002
                       "what students should leave with", "places to stop", "stands on its own",
                       "keep wording about the week's data descriptive", "real data",
                       "at most two objectives", "preparation items", "results after the work",
                       "ask the class", "reads none of the first format's teaching controls"):
            assert needle in rules, "the writing rules do not say %r" % needle
        checklist = " ".join(" ".join(d["reviewer_checklist"]).split()).lower()
        for needle in ("arithmetic", "fidelity to the public page", "usable as written",
                       "one guide for every section", "every objective covered", "variety",
                       "planning", "board problems stand on their own", "honest claims",
                       "real data"):
            assert needle in checklist, "the reviewer checklist does not name %r" % needle
        assert "not a judgment of teaching quality" in " ".join(
            d["mechanical_checks_are_not_this_standard"].split()).lower()
        assert "mwf and t th" in " ".join(d["provenance"]["doctrine_source"].split()).lower()
        assert "draft a prompt for all fixes" in " ".join(d["provenance"]["doctrine_source"].split())
        reg = _yaml(os.path.join(ROOT, "registries", "available_foundation.v3.yml"))
        ids = {e.get("id"): e.get("canonical_path") for e in reg.get("controls") or []}
        assert ids.get(d["id"]) == STANDARD_REL, "the authoring standard is not registered"
        profile, _p = _teaching_profiles()
        assert profile["teaching_format"]["authoring_standard"] == d["id"]
    positive("WT08", "the advisory authoring standard conforms to the control model, is "
                     "reviewer-judged, carries Matt's revision directions, the writing rules (by "
                     "learning objective, one guide for every section, no day names or class "
                     "minutes, confusions as a student's words and a reply, an ungraded quick check, "
                     "no graded work, and since corrective 002 the takeaways, places to stop, results "
                     "after the work, questions for the class, self-contained board problems, "
                     "descriptive wording, real data, the shared example's reach, preparation-only "
                     "materials, and none of the first format's controls) and the ten-point reviewer "
                     "checklist, says the mechanical checks are not a judgment of teaching quality, "
                     "is registered, and is the standard the content profile names", _standard)

    def _grammar_negatives():
        _need_format()
        profile, print_profile = _teaching_profiles()
        bad = []
        for name, mutate in (
                ("format id", lambda m: m["teaching_format"].update({"format_id": "x"})),
                ("graded work let back in", lambda m: m["teaching_format"].update(
                    {"graded_work": "placed"})),
                ("missing lecture", lambda m: m["roles"].remove(
                    next(r for r in m["roles"] if r["role_id"] == "objective_lecture"))),
                ("objective order broken", lambda m: next(
                    r for r in m["roles"] if r["role_id"] == "objective_confusions").update(
                    {"order_index": 115})),
                ("a meeting section", lambda m: m["roles"].append(dict(
                    next(r for r in m["roles"] if r["role_id"] == "objective_warm_up"),
                    role_id="meeting_warm_up", scope="meeting"))),
                ("per-claim cue", lambda m: m["presentation"].update(
                    {"drafted_point_of_use_cue": "Draft - check the numbers before class."})),
                ("variety weakened", lambda m: m["extra_problem_reserve"]["variety"].update(
                    {"min_task_types": 2})),
                ("a day name in a label", lambda m: next(
                    r for r in m["roles"] if r["role_id"] == "objective_lecture").update(
                    {"label": "Friday lecture"}))):
            m = copy.deepcopy(profile)
            mutate(m)
            if not profile_check.validate_record(m):
                bad.append(name)
        for name, mutate in (("columns", lambda m: m["layout"].update({"flow": "two_columns"})),
                             ("objectives no longer flow", lambda m: m["layout"].update(
                                 {"objective_sections_flow": False})),
                             ("nowrap", lambda m: m["layout"].update({"table_cells_wrap": False})),
                             ("small body", lambda m: m["typography"].update(
                                 {"body_min_pt": 9.5, "body_pt": 9.8}))):
            m = copy.deepcopy(print_profile)
            mutate(m)
            if not print_check.validate_record(m):
                bad.append(name)
        assert not bad, "profile grammar negatives admitted: %s" % bad
        assert not profile_check.self_test(), profile_check.self_test()[:3]
        assert not print_check.self_test(), print_check.self_test()[:3]
    positive("WT09", "the teaching profiles' grammar refuses a drifted format id, graded work let "
                     "back in, a missing or misordered objective section, a meeting section, a "
                     "per-claim cue, weakened variety rules, a day name in a label, a two-column, "
                     "non-flowing, or unwrapped layout, and first-format body type; both profile "
                     "checkers' self-tests, which carry the full mutation matrices, pass",
             _grammar_negatives)

    # ================= the teaching format's document grammar and composition =========================
    try:
        world = _teaching_world()
    except Exception as e:  # noqa: BLE001
        fail("WT10", "the teaching-format world can be built", str(e))
        world = None
    if world is not None:
        _document_cases(world)
    state = _lifecycle_cases(base)
    # ================= corrective 002: planning and writing rules (WT93-WT149) =========================
    if world is not None:
        _planning_cases(world)
    _planning_lifecycle_cases(base, state)
    # ================= corrective 003: the screens say what they check (WT150-WT179) ==================
    if world is not None:
        _corrective_003_cases(world)
    _corrective_003_lifecycle_cases(state)
    # ================= the 2026-10-02 activation (WT180-WT182) =========================================
    _activation_cases(base)
    # ================= the obligation probe reads grading, not quantities (WT183-WT194) ================
    if world is not None:
        _obligation_screen_cases(world)
    # ================= the second edition, 0.2.0, SELECTED 2026-12-09 (WT195-WT221) ====================
    if world is not None:
        _second_edition_cases(base, world)
    # ================= the live default since 2026-12-09 (WT222-WT223) =================================
    _live_default_cases(base)
    # ================= CURR-HARNESS-V1-AUDIT-FIX-001: one case per repaired defect (WT224-WT251) =======
    if world is not None:
        _audit_fix_cases(base, world)
    # ================= CURR-HARNESS-V1-UX-POLISH-001 (WT255-WT257) =====================================
    if world is not None:
        _ux_polish_cases(base, world)


def _live_default_cases(base):
    """WT222-WT223 (2026-12-09 selection), under the repository's own authority: the live default is
    the 2026-12-09 epoch, which selects the second edition."""
    def _live():
        assert wig.ROOT == ROOT and pkg_check.ROOT == ROOT, "not under the repository's own authority"
        current = _yaml(os.path.join(ROOT, *da_check.SELECTOR_RECORD.split("/")))["current_epoch"]
        assert current == {"decision_id": LIVE_EPOCH_ID, "epoch_version": "0.3.0", "record": LIVE_EPOCH_REL,
                           "sha256": LIVE_PINS[LIVE_EPOCH_REL]}, current
        return current, _yaml(os.path.join(ROOT, *LIVE_EPOCH_REL.split("/")))

    def _live_gate():
        _need_format()
        current, epoch = _live()
        input_root = copy_input_world(base, "input-live-gate")
        target = os.path.join(base, "homes", "live-gate-guide")
        inherited = teaching_request(input_root, target, os.path.join(base, "delivered", "lg.pdf"))
        r = wig.resolve_plan(copy.deepcopy(inherited), input_root)
        da = r["default_authority"]
        assert da["epoch"] == current and da["pins_supplied"] == "neither", da
        for slot, key, kind in (("content_profile", "profile", "weekly_instructor_guide_profile"),
                                ("print_profile", "print_profile",
                                 "weekly_instructor_guide_print_profile")):
            pin = epoch["standing_defaults"][slot]
            assert da[slot] == pin, (slot, da[slot])
            assert r[key] == {"ref": pin["profile"], "template_kind": kind, "version": pin["version"],
                              "record_path": pin["record"], "record_sha256": pin["sha256"]}, (key, r[key])
        assert (r["profile"]["ref"], r["print_profile"]["ref"]) == SECOND_EDITION_IDS
        named = copy.deepcopy(inherited)
        named.update({"profile": copy.deepcopy(r["profile"]),
                      "print_profile": copy.deepcopy(r["print_profile"])})
        assert wig.resolve_plan(named, input_root)["profile"]["ref"] == SECOND_EDITION_IDS[0]
        first_edition = teaching_request(input_root, target, os.path.join(base, "delivered", "lg.pdf"),
                                         inherit=False)
        earlier = (("the first edition's teaching pair",
                    {k: first_edition[k] for k in ("profile", "print_profile")}),
                   ("the first format's pair", FIRST_FORMAT_PINS))
        for what, pins in earlier:
            plan = copy.deepcopy(inherited)
            plan.update(copy.deepcopy(pins))
            try:
                wig.resolve_plan(plan, input_root)
            except wig.WeeklyInstructorGuideError as e:
                assert "UNSELECTED PROFILE" in str(e), (what, str(e)[:300])
            else:
                raise AssertionError("a new plan naming %s resolved under the live default" % what)
    positive("WT222", "under the repository's own live default, the 2026-12-09 owner epoch: a request "
                      "naming neither pin resolves the second edition's pair from that epoch (the "
                      "selector bound by identity, the epoch by path and digest, both profiles by its "
                      "exact four facts), a request naming that pair resolves, and a NEW request naming "
                      "the first edition's teaching pair or the first format's pair is refused as an "
                      "UNSELECTED PROFILE", _live_gate)

    def _live_lifecycle():
        _need_format()
        _live()
        try:
            ident = pdf_programs.identity("pdftotext")
        except pdf_programs.PdfProgramError:
            ident = None
        doc2 = _second_edition_document(_yaml(TEACHING_DOC))
        target = os.path.join(base, "homes", "live2-guide")
        delivery = os.path.join(base, "delivered", "live2.pdf")
        if not ident or ident.get("kind") != "Poppler":
            try:
                produce_teaching_week(base, "live2", document=doc2)
            except wig.WeeklyInstructorGuideError as e:
                assert "Poppler" in str(e) and pdf_programs.ENV_NAMES["pdftotext"] in str(e), str(e)[:300]
            else:
                raise AssertionError("a calm-layout guide was produced without Poppler's pdftotext")
            assert not os.path.exists(os.path.join(target, wig.PDF_NAME)) and \
                not os.path.exists(delivery), "a refused production left a package or a delivery"
            return
        out = produce_teaching_week(base, "live2", document=doc2)
        assert (out["target"], out["delivery"]) == (target, delivery)
        resolved = _yaml(out["plan"]["resolved"])
        assert resolved["default_authority"]["epoch"]["decision_id"] == LIVE_EPOCH_ID
        assert resolved["default_authority"]["pins_supplied"] == "neither"
        assert (resolved["profile"]["ref"], resolved["print_profile"]["ref"]) == SECOND_EDITION_IDS
        summary = _read(out["plan"]["summary"])
        questions = [ln for ln in summary.split("\n")
                     if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
        assert questions == [wig.APPROVAL_QUESTION], questions
        assert out["result"].get("idempotent") is False, out["result"]
        problems = pkg_check.validate_path(target, expected_target=target)
        assert not problems, problems[:3]
        assert _sha(delivery) == _sha(os.path.join(target, wig.PDF_NAME))
        md = _read(os.path.join(target, wig.MD_NAME))
        assert "\n## Week map\n" in md and "\n# Objective 1: " in md
        html = _read(os.path.join(target, wig.HTML_NAME))
        assert '<svg class="cd"' in html and 'class="cd-head"' in html
        for needle in ("http://", "https://", "<script", "@import", "src=", "url("):
            assert needle not in html.lower(), needle
    positive("WT223", "under the live default, the fixture week held to the second edition's caps runs "
                      "the complete lifecycle: it inherits the second edition's pair, its summary asks "
                      "the one question, the approval is recorded, production prints through Edge and "
                      "passes the calm render checks, the clean PDF is delivered, and the package "
                      "checks, its HTML (a causal diagram included) carrying no external or active "
                      "reference; where the pdftotext in use is not Poppler's, production refuses by "
                      "name and promotes no package and no delivery", _live_lifecycle)



# ---------------------------------------------------------------------------------------------------
# CURR-HARNESS-V1-AUDIT-FIX-001 (Phase 2, cluster A): one regression case per repaired defect (WT224-WT251)
# ---------------------------------------------------------------------------------------------------

def _planned_teaching_week(base, tag, document=None):
    """`produce_teaching_week` short of producing: plan, recorded approval, and the bound document on disk,
    under whatever authority the kernel's ROOT names. Returns the paths production would take."""
    input_root = copy_input_world(base, "input-%s" % tag)
    target = os.path.join(base, "homes", "%s-guide" % tag)
    delivery = os.path.join(base, "delivered", "%s.pdf" % tag)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    os.makedirs(os.path.dirname(delivery), exist_ok=True)
    request = teaching_request(input_root, target, delivery,
                               plan_id="wigp-stat20100-f2099-week05-teaching-%s" % tag)
    request_path = os.path.join(input_root, "plan.weekly_teaching_guide.yml")
    _write(request_path, yaml.safe_dump(request, sort_keys=False))
    out = wig.prepare_plan(request_path, input_root)
    approval_path = wig.record_approval(out["resolved"], input_root, "Casey Quill", "approved")
    doc = bind(document if document is not None else _yaml(TEACHING_DOC), _yaml(out["resolved"]),
               plan_ref=os.path.basename(out["resolved"]), digest=out["digest"])
    doc_path = os.path.join(input_root, "guide_document.teaching.yml")
    _write(doc_path, yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))
    return {"input_root": input_root, "target": target, "delivery": delivery, "plan": out,
            "resolved": out["resolved"], "approval": approval_path, "doc_path": doc_path,
            "aid": wig.load_approval(approval_path)["approval_id"], "doc": doc}


def _tree_facts(root):
    """{relative path: sha256} of every file under `root` (an absent root is empty)."""
    facts = {}
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            p = os.path.join(dirpath, name)
            facts[os.path.relpath(p, root).replace("\\", "/")] = _sha(p)
    return facts


def _cli(argv):
    """authoring_cli.main(argv) with stdout and stderr captured: (exit code, stdout, stderr)."""
    import contextlib
    import io
    import authoring_cli
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = authoring_cli.main(argv)
        except SystemExit as e:  # argparse refusing an unknown command or option
            code = "SystemExit(%s)" % e.code
    return code, out.getvalue(), err.getvalue()


class _Patched:
    """Set module attributes for the duration of a block; every one restored on exit, whatever happens."""

    def __init__(self, *triples):
        self.triples = triples

    def __enter__(self):
        self.saved = [(obj, name, getattr(obj, name)) for obj, name, _v in self.triples]
        for obj, name, value in self.triples:
            setattr(obj, name, value)
        return self

    def __exit__(self, *exc):
        for obj, name, value in reversed(self.saved):
            setattr(obj, name, value)
        return False


def _synthetic_misnamed(program):
    raise pdf_programs.PdfProgramError("%s names a synthetic file that is not %s"
                                       % (pdf_programs.ENV_NAMES.get(program, program), program))


def _synthetic_xpdf(program):
    return {"program": program, "path": "C:/synthetic/pdftotext.exe", "source": "PATH",
            "version_line": "pdftotext version 4.00", "kind": "Xpdf"}


def _audit_fix_cases(base, world):
    """WT224-WT251. The W1 items first (toolchain, lifecycle, command line, composer, render checks), then the
    W2 word screens."""
    _need_format()
    p2, pp2 = _second_edition_profiles()
    w2 = _second_edition_world(world)
    scratch = os.path.join(base, "audit-fix")
    os.makedirs(scratch, exist_ok=True)

    # --- W1-2: a record that is not UTF-8, and a misnamed PDF program, are controlled refusals ------------
    def _not_utf8():
        bad = os.path.join(scratch, "not-utf8.yml")
        with open(bad, "wb") as fh:
            fh.write(b"schema_type: weekly_instructor_guide_document\ntitle: caf\xe9 \xff\n")
        try:
            wig._load_yaml(bad, "the guide document")
        except wig.WeeklyInstructorGuideError as e:
            assert "is not UTF-8 text" in str(e) and "the guide document" in str(e), str(e)
        else:
            raise AssertionError("a record that is not UTF-8 was read")
    positive("WT224", "a kernel record that is not UTF-8 is a controlled refusal naming the record and the "
                      "undecodable byte, never an uncaught UnicodeDecodeError", _not_utf8)

    def _misnamed_program():
        # each lookup is a direct call into _pdf_programs (the PDF02 rule's one stated way), patched per seam
        lookups = (("require", lambda: pdf_programs.require("pdftotext")),
                   ("find", lambda: pdf_programs.find("pdftotext")),
                   ("identity", lambda: pdf_programs.identity("pdftotext")))
        for how, lookup in lookups:
            with _Patched((pdf_programs, how, _synthetic_misnamed)):
                try:
                    with wig._pdf_program_refusals():
                        lookup()
                except wig.WeeklyInstructorGuideError as e:
                    assert "names a synthetic file" in str(e), str(e)
                else:
                    raise AssertionError("a misnamed pdftotext was not refused (%s)" % how)
    positive("WT225", "a misnamed PDF program (PdfProgramError) reaches the kernel's seams as its own "
                      "controlled refusal, word for word, through find, require, and identity alike",
             _misnamed_program)

    def _mid_attempt():
        with _Under(_october(base)):
            wk = _planned_teaching_week(base, "pdfprog")
            staging = wig._staging_path(wk["target"])
            with _Patched((pdf_programs, "require", _synthetic_misnamed)):
                try:
                    wig.produce(wk["resolved"], wk["approval"], wk["doc_path"], wk["input_root"])
                except wig.WeeklyInstructorGuideError as e:
                    assert "names a synthetic file" in str(e), str(e)[:300]
                else:
                    raise AssertionError("production ran with a misnamed pdftotext")
            events = [e["event"] for e in wig.load_ledger(wk["aid"])["events"]]
            assert events == ["attempt_started", "attempt_failed"], events
            assert not os.path.lexists(staging) and not os.path.exists(wk["target"]) and \
                not os.path.exists(wk["delivery"]), "a failed attempt left staging, a package, or a delivery"
    positive("WT226", "a PdfProgramError raised INSIDE a production attempt (after attempt_started and the "
                      "first print) closes the attempt: staging is removed and attempt_failed is appended, so "
                      "the history is never left dangling", _mid_attempt)

    # --- W1-3: the calm layout's toolchain is checked before the run begins ------------------------------
    def _preflight():
        launches = []

        def no_print(*a, **k):
            launches.append(a)
            raise AssertionError("Edge was launched before the toolchain was checked")
        assert wig._preflight_toolchain(world["print_profile"]) is None, \
            "the first edition's flowing layout was preflighted"
        wk = _planned_teaching_week(base, "preflight", document=_second_edition_document(_yaml(TEACHING_DOC)))
        with _Patched((pdf_programs, "identity", _synthetic_xpdf), (wig, "_print_once", no_print)):
            try:
                wig._preflight_toolchain(pp2)
            except wig.WeeklyInstructorGuideError as e:
                assert "is not Poppler's" in str(e), str(e)
            else:
                raise AssertionError("the calm layout was preflighted past an Xpdf pdftotext")
            try:
                wig.produce(wk["resolved"], wk["approval"], wk["doc_path"], wk["input_root"])
            except wig.WeeklyInstructorGuideError as e:
                assert "is not Poppler's" in str(e) and pdf_programs.ENV_NAMES["pdftotext"] in str(e), \
                    str(e)[:300]
            else:
                raise AssertionError("a calm-layout production began without Poppler's pdftotext")
        assert not launches, "Edge was launched"
        assert wig.load_ledger(wk["aid"])["events"] == [], "the refused production appended a ledger event"
        assert not os.path.lexists(wig._staging_path(wk["target"])) and not os.path.exists(wk["target"])
    positive("WT227", "under the calm layout a wrong pdftotext (Xpdf, no word boxes) refuses BEFORE the run "
                      "begins: no attempt_started, no staging tree, and no Edge launch; the first edition's "
                      "layout is not preflighted", _preflight)

    # --- W1-4: pdffonts beside the identified pdftotext, run by its absolute path ------------------------
    def _pdffonts():
        folder = os.path.join(scratch, "poppler-bin")
        for name in ("pdftotext.exe", "pdffonts.exe"):
            _write(os.path.join(folder, name), "synthetic\n")
        beside = wig._pdffonts_beside(os.path.join(folder, "pdftotext.exe"))
        assert beside == os.path.abspath(os.path.join(folder, "pdffonts.exe")), beside
        lone = os.path.join(scratch, "xpdf-bin")
        _write(os.path.join(lone, "pdftotext.exe"), "synthetic\n")
        on_path = os.path.join(scratch, "on-path", "pdffonts.exe")
        with _Patched((wig.shutil, "which", lambda name: on_path if name == "pdffonts" else None)):
            assert wig._pdffonts_beside(os.path.join(lone, "pdftotext.exe")) == os.path.abspath(on_path)
        ran = []

        def fake_run(argv, **kw):
            ran.append((list(argv), kw))
            return subprocess.CompletedProcess(argv, 0, stdout=(
                "name                                 type              encoding         emb sub uni object ID\n"
                "------------------------------------ ----------------- ---------------- --- --- --- ---------\n"
                "ABCDEF+Synthetic                     CID TrueType      Identity-H       yes yes yes      7  0\n"),
                stderr="")
        with _Patched((wig.subprocess, "run", fake_run)):
            wig._verify_embedded_fonts(os.path.join(scratch, "x.pdf"), beside)
        assert ran and ran[0][0][0] == beside, ran
        assert ran[0][1].get("encoding") == "utf-8" and ran[0][1].get("errors") == "replace", ran[0][1]
    positive("WT228", "pdffonts is the one beside the identified pdftotext (else PATH's), recorded and run by "
                      "its absolute path, and its output is decoded as UTF-8 with replacement", _pdffonts)

    # --- W1-5: CURRICULUM_AGENT_V3_EDGE names the print engine, or refuses plainly -----------------------
    def _edge_override():
        name = wig.EDGE_ENV_NAME
        assert name == "CURRICULUM_AGENT_V3_EDGE", name
        saved = os.environ.get(name)
        good = os.path.join(scratch, "edge-bin", "msedge.exe")
        wrong = os.path.join(scratch, "edge-bin", "chrome.exe")
        _write(good, "synthetic\n")
        _write(wrong, "synthetic\n")
        try:
            for value, why in (("msedge.exe", "not absolute"),
                               (os.path.join(scratch, "edge-bin", "absent", "msedge.exe"), "no file"),
                               (wrong, "not msedge"), (os.path.join(scratch, "edge-bin"), "a folder")):
                os.environ[name] = value
                try:
                    wig._edge_binary()
                except wig.WeeklyInstructorGuideError as e:
                    assert name in str(e) and "msedge.exe" in str(e), (why, str(e))
                else:
                    raise AssertionError("%s=%r (%s) was not refused" % (name, value, why))
            os.environ[name] = good
            assert wig._edge_binary() == os.path.abspath(good), wig._edge_binary()
        finally:
            if saved is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = saved
    positive("WT229", "CURRICULUM_AGENT_V3_EDGE is read first: an absolute existing msedge.exe is used "
                      "exactly; a relative path, a missing file, a folder, or another program is refused "
                      "by name rather than silently replaced by the installed Edge", _edge_override)

    # --- W1-8: recorder labels name the real interface ---------------------------------------------------
    def _recorders():
        import _instructor_guide_program as igp
        for label in (wig.DEFAULT_RECORDER, igp.DEFAULT_RECORDER, igp.PROJECTION_RECORDER):
            assert "synthetic" not in label.lower() and "authoring_cli" in label, label
        assert "weekly-guide-approve" in wig.DEFAULT_RECORDER
        assert "weekly-guide-program-approve" in igp.DEFAULT_RECORDER
        assert igp.PROJECTION_RECORDER != igp.DEFAULT_RECORDER and "projecting" in igp.PROJECTION_RECORDER
    positive("WT230", "the default recorder labels name the real recording interface (the authoring_cli "
                      "command), never a 'synthetic validation seam', and the Program's projected child "
                      "approvals carry their own honest label", _recorders)

    # --- W1-9: the six human-authorship refusals read as sentences ---------------------------------------
    def _human_gate_words():
        import check_instructor_guide_program_approval_structure as pappr
        import check_weekly_instructor_guide_approval_structure as appr
        import check_weekly_instructor_guide_instructor_input as inp
        found = []
        a = appr._clean_fixture()
        a["approved_by"] = "Claude"
        found.append(("weekly approval", appr.validate_approval(a)))
        pa = pappr._clean_fixture()
        pa["approved_by"] = "Claude"
        found.append(("program approval", pappr.validate_approval(pa)))
        pl = plan_check._clean_fixture()
        pl["course"]["instructor"] = "Claude"
        decided = bool(pl.get("instructor_decisions"))
        if decided:
            pl["instructor_decisions"][0]["decided_by"] = "Claude"
        found.append(("plan", plan_check.validate_record(pl)))
        rec = _yaml(os.path.join(FIXTURES, "instructor_input", "teaching_decisions.yml"))
        rec["privacy_attestation"]["attested_by"] = "Claude"
        rec["decisions"][0]["decided_by"] = "Claude"
        found.append(("instructor input", inp.validate_record(
            rec, inp.canonical_controls(), inp.canonical_decision_kinds(), course_label="STAT 20100",
            term="Fall 2099", course_version="course-version-2099", offering="02",
            meeting_scopes=("monday", "wednesday", "friday"), week=5)))
        lines = [(what, e) for what, errs in found for e in errs if "'Claude'" in e]
        assert len([1 for w, _e in lines if w == "plan"]) >= (2 if decided else 1), lines
        assert len([1 for w, _e in lines if w == "instructor input"]) >= 2, lines
        for what in ("weekly approval", "program approval"):
            assert [e for w, e in lines if w == what and "human-authorship gate" in e], (what, lines)
        for what, e in lines:
            assert "(True)" not in e and "not a named human" in e, (what, e)
    positive("WT231", "the six refusals of a machine named as a human (two approvals, the plan's instructor "
                      "and decider, the instructor input's attester and decider) say 'not a named human' "
                      "in words, never '(True)', and the approvals keep 'human-authorship gate'",
             _human_gate_words)

    # --- W1-13: min_per_meeting is optional for a teaching-format plan -----------------------------------
    def _floor_optional():
        input_root = copy_input_world(base, "input-floor")
        plan = teaching_request(input_root, os.path.join(base, "homes", "floor-guide"),
                                os.path.join(base, "delivered", "floor.pdf"))
        assert "min_per_meeting" in plan["extra_problem_reserve"], plan["extra_problem_reserve"]
        carried = wig.resolve_plan(copy.deepcopy(plan), input_root)
        assert carried["extra_problem_reserve"]["min_per_meeting"] == plan["extra_problem_reserve"][
            "min_per_meeting"]
        plan["extra_problem_reserve"].pop("min_per_meeting")
        r = wig.resolve_plan(copy.deepcopy(plan), input_root)
        assert "min_per_meeting" not in r["extra_problem_reserve"], r["extra_problem_reserve"]
        for floor in (0, -1, True, "2"):
            first = plan_check._clean_fixture()
            first["extra_problem_reserve"]["min_per_meeting"] = floor
            assert [e for e in plan_check.validate_record(first) if "min_per_meeting" in e], \
                "a carried floor of %r was admitted" % (floor,)
    positive("WT232", "a teaching-format plan that omits extra_problem_reserve.min_per_meeting resolves "
                      "(its profile declares no floor), a plan that carries one resolves as before, and a "
                      "carried floor must still be a positive whole number", _floor_optional)

    # --- W1-14: one writable-making helper that keeps the mode bits --------------------------------------
    def _writable():
        p = os.path.join(scratch, "read-only.txt")
        _write(p, "x\n")
        os.chmod(p, stat.S_IREAD)
        before = os.stat(p).st_mode
        seen = []
        real = os.chmod
        with _Patched((wig.os, "chmod", lambda path, mode: (seen.append(mode), real(path, mode)))):
            wig._make_writable(p)
        assert seen == [before | stat.S_IWRITE], (oct(before), [oct(m) for m in seen])
        assert os.access(p, os.W_OK)
        with open(wig.__file__, encoding="utf-8") as fh:
            source = fh.read()
        bare = re.findall(r"^[ \t]*os\.chmod\([\w.]+,\s*stat\.S_IWRITE\)", source, re.M)
        assert not bare, "a chmod that sets the write bit alone remains in the kernel: %s" % bare
    positive("WT233", "every chmod before a delete goes through one helper that ADDS the write bit to the "
                      "file's own mode (st_mode | S_IWRITE) instead of setting mode 0o200", _writable)

    # --- W1-15: the PDF programs' output is decoded as UTF-8 with replacement ----------------------------
    def _decoding():
        import _pdf_render
        ran = []

        def fake_run(argv, **kw):
            ran.append(kw)
            return subprocess.CompletedProcess(argv, 0, stdout="Pages:          3\n", stderr="")
        with _Patched((wig.subprocess, "run", fake_run)):
            assert wig._pdf_sheet_count(os.path.join(scratch, "x.pdf")) == 3
        assert ran and ran[0].get("encoding") == "utf-8" and ran[0].get("errors") == "replace", ran
        for module in (wig, _pdf_render):
            with open(module.__file__, encoding="utf-8") as fh:
                source = fh.read()
            for m in re.finditer(r"subprocess\.run\(", source):
                call = source[m.start():source.find(")\n", m.start()) + 1]
                if "text=True" in call:
                    assert 'encoding="utf-8"' in call and 'errors="replace"' in call, call[:240]
    positive("WT234", "every text-mode child the kernel and the LaTeX renderer start (pdffonts, pdfinfo, "
                      "Edge, pdftotext, pdflatex) is decoded as UTF-8 with replacement, never with the "
                      "locale's code page", _decoding)

    # --- W1-11: the composer revision ----------------------------------------------------------------------
    def _causal_of(doc):
        return next(v for v in doc["visuals"] if v["visual_id"] == _SECOND_EDITION_CAUSAL["visual_id"])["payload"]

    def _composer_revision():
        html1 = wig.compose_html(w2["doc"], p2, pp2, plan=w2["plan"])
        assert wig.compose_html(w2["doc"], p2, pp2, plan=w2["plan"], composer_revision=1) == html1
        assert 'class="cd-lab"' not in html1
        html2 = wig.compose_html(w2["doc"], p2, pp2, plan=w2["plan"], composer_revision=2)
        texts = [" ".join(re.findall(r"<tspan[^>]*>([^<]*)</tspan>", t))
                 for t in re.findall(r'<text class="cd-lab"[^>]*>(.*?)</text>', html2, re.S)]
        labels = [e["label"] for e in _SECOND_EDITION_CAUSAL["payload"]["edges"] if e.get("label")]
        assert sorted(texts) == sorted(labels), (texts, labels)
        d = copy.deepcopy(w2["doc"])
        _causal_of(d)["edges"][1]["label"] = "dough <dry> & firm"
        esc = wig.compose_html(d, p2, pp2, plan=w2["plan"], composer_revision=2)
        assert "dough &lt;dry&gt; &amp; firm" in esc and "<dry>" not in esc
        goal = copy.deepcopy(p2)
        goal["teaching_format"]["objective_spine"]["section_label"] = "Goal"
        assert ">Goa<" in wig.compose_html(w2["doc"], goal, pp2, plan=w2["plan"])
        assert ">Goal<" in wig.compose_html(w2["doc"], goal, pp2, plan=w2["plan"], composer_revision=2)
        assert ">Obj<" in html1 and ">Obj<" in html2, "the default label's column head moved"
        for bad in (4, 0, True):
            try:
                wig.compose_html(w2["doc"], p2, pp2, plan=w2["plan"], composer_revision=bad)
            except wig.WeeklyInstructorGuideError as e:
                assert "composer revision" in str(e), str(e)
            else:
                raise AssertionError("composer revision %r composed" % (bad,))
        assert wig.COMPOSER_REVISION == 3 and wig.COMPOSER_REVISIONS == (1, 2, 3)
    positive("WT235", "composer revision 2 draws every causal arrow's label as visible SVG text (escaped) and "
                      "prints a week-map column label whole ('Goal', not 'Goa'; the default 'Obj' unchanged); "
                      "revision 1 is today's composition byte for byte and the default; revision 3 is current; "
                      "any other revision refuses", _composer_revision)

    live2 = os.path.join(base, "homes", "live2-guide")

    def _copy_live2(name):
        dst = os.path.join(scratch, name)
        shutil.copytree(live2, dst)
        return dst

    if not os.path.isfile(os.path.join(live2, wig.RECEIPT_REL)):
        for cid in ("WT236", "WT237"):
            print("SKIPPED[%s]: WT223 produced no second-edition package in this run (it needs Edge and "
                  "Poppler's pdftotext), so there is no produced receipt to read" % cid)
    else:
        def _revision_one_verifies():
            receipt = _yaml(os.path.join(live2, wig.RECEIPT_REL))
            assert receipt.get("composer_revision") == 3, receipt.get("composer_revision")
            assert 'class="cd-lab"' in _read(os.path.join(live2, wig.HTML_NAME))
            root = _copy_live2("rev1")
            target = receipt["target_root"]
            assert not pkg_check.validate_path(root, expected_target=target)
            doc = _yaml(os.path.join(root, wig.GUIDE_RECORD_REL))
            plan = _yaml(os.path.join(root, wig.FROZEN_PLAN_REL))
            receipt.pop("composer_revision")
            _write(os.path.join(root, wig.RECEIPT_REL), wig._dump_yaml(receipt))
            stale = pkg_check.validate_path(root, expected_target=target)
            assert [p for p in stale if "composed HTML does not equal" in p], stale[:3]
            html = wig.compose_html(doc, p2, pp2, plan=plan, composer_revision=1)
            _write(os.path.join(root, wig.HTML_NAME), html)
            receipt["html_sha256"] = wig._sha256_bytes(html.encode("utf-8"))
            receipt["governed_digest"] = wig._governed_digest(root)
            _write(os.path.join(root, wig.RECEIPT_REL), wig._dump_yaml(receipt))
            problems = pkg_check.validate_path(root, expected_target=target)
            assert not problems, problems[:3]
        positive("WT236", "a produced second-edition package records composer_revision 3 and draws its arrow "
                          "labels; the same package at revision 1 with NO composer_revision in its receipt (a "
                          "package produced before this change) still verifies byte for byte, while dropping "
                          "the key without recomposing refuses", _revision_one_verifies)

        def _revision_four_refuses():
            root = _copy_live2("rev4")
            receipt = _yaml(os.path.join(root, wig.RECEIPT_REL))
            receipt["composer_revision"] = 4
            _write(os.path.join(root, wig.RECEIPT_REL), wig._dump_yaml(receipt))
            problems = pkg_check.validate_path(root, expected_target=receipt["target_root"])
            hits = [p for p in problems if "composer_revision 4 is not one of [1, 2, 3]" in p]
            if not hits:
                raise AssertionError("a receipt naming composer revision 4 was %s: %s"
                                     % ("admitted" if not problems else "refused otherwise", problems[:3]))
            raise RuntimeError("REFUSED: %s" % hits[0])
        negative("WT237", "a receipt naming composer revision 4 refuses", "composer_revision 4 is not one of",
                 _revision_four_refuses)

    # --- P3-2 (CURR-HARNESS-V1-FINAL-POLISH-001): composer revision 3 holds the label in question clear of '?' ----
    def _badge_cases():
        """(payload name, payload) for the geometry cases: a flat two-box arrow in question, a sloped one, and
        the environmental-modeling exemplar's six-node Week 10 diagram (its arrow in question joins adjacent
        columns)."""
        flat = {"nodes": [{"node_id": "a", "label": "Algal biomass"},
                          {"node_id": "b", "label": "Low bottom-water oxygen"}],
                "edges": [{"from": "a", "to": "b", "label": "decay uses up oxygen", "in_question": True}]}
        sloped = {"nodes": [{"node_id": "a", "label": "Rain"}, {"node_id": "b", "label": "Runoff"},
                            {"node_id": "c", "label": "Nitrogen load to the lake"},
                            {"node_id": "d", "label": "Lake level"}],
                  "edges": [{"from": "a", "to": "b", "label": "washes off", "in_question": True},
                            {"from": "a", "to": "c", "label": "carries fertilizer"},
                            {"from": "a", "to": "d", "label": "raises"}]}
        week10 = _yaml(os.path.join(ROOT, "examples", "exemplars", "environmental-modeling", "weekly-guide",
                                    "guide_document.week10.yml"))
        envs = next(v for v in week10["visuals"] if v.get("primitive") == "causal_diagram")["payload"]
        return [("flat", flat), ("sloped", sloped), ("week10", envs)]

    def _sizes():
        font = float((pp2.get("typography") or {}).get("visual_label_pt")) * 4.0 / 3.0
        return font, font * 1.22, font * wig._CD_LABEL_SCALE

    def _placed(payload, revision):
        font, line_h, label_font = _sizes()
        gap, lane_step = wig._causal_label_room(payload, label_font)
        geo = wig._causal_layout(payload, font, line_h, gap=gap, lane_step=lane_step)
        return wig._place_causal_labels(geo, label_font, font, revision)

    def _meets(a, b):
        return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]

    def _badge_overlaps(geo):
        """For every arrow in question, whether the badge's box (radius + half its stroke) meets its label's clear
        area or any of its lines' boxes [baseline - 0.95 em, baseline + 0.25 em]: [(edge label, True/False)]."""
        font, _line_h, label_font = _sizes()
        r = font * 0.75 + 0.5
        mids = {(e.get("from"), e.get("to")): mid for e, _pts, mid in geo["routes"]}
        found = []
        for e, lines, area, (cx, cy) in geo["labels"]:
            if e.get("in_question") is not True:
                continue
            mx, my = mids[(e.get("from"), e.get("to"))]
            badge = (mx - r, my - r, mx + r, my + r)
            first = cy - len(lines) * label_font * 1.2 / 2.0 + label_font * 0.95
            boxes = [(area[0], first + i * label_font * 1.2 - 0.95 * label_font, area[2],
                      first + i * label_font * 1.2 + 0.25 * label_font) for i in range(len(lines))]
            found.append((e.get("label"), _meets(badge, area) or any(_meets(badge, b) for b in boxes)))
        return found

    def _badge_geometry():
        for name, payload in _badge_cases():
            three = _badge_overlaps(_placed(payload, 3))
            assert three and not any(hit for _l, hit in three), (name, three)
        # negative control: the revision 2 placement covers the badge on the flat arrow and on the exemplar's
        flat_two = _badge_overlaps(_placed(_badge_cases()[0][1], 2))
        envs_two = _badge_overlaps(_placed(_badge_cases()[2][1], 2))
        assert flat_two and all(hit for _l, hit in flat_two), flat_two
        assert envs_two and all(hit for _l, hit in envs_two), envs_two
    positive("WT252", "at composer revision 3 the badge of the arrow in question (radius + half its stroke) "
                      "meets neither its label's clear area nor any of its lines, for a flat two-box arrow, a "
                      "sloped one and the environmental-modeling Week 10 diagram; at revision 2 (negative "
                      "control) the flat arrow's and the exemplar's labels cover the badge", _badge_geometry)

    def _svg_badge_hits(svg, label):
        """Parsed from the composed figure: whether a line of the label `label` as drawn ('cd-lab' <text> whose
        <tspan>s read `label`) meets the '?' badge's box (<circle> radius + half its stroke). Only the arrow in
        question carries a badge; a payload here has one."""
        _font, _line_h, label_font = _sizes()
        char_w = wig._label_char_w(label_font)
        circles = [tuple(float(v) for v in m) for m in
                   re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', svg)]
        assert len(circles) == 1, circles
        cx, cy, r = circles[0]
        badge = (cx - r - 0.5, cy - r - 0.5, cx + r + 0.5, cy + r + 0.5)
        lines = []
        for block in re.findall(r'<text class="cd-lab"[^>]*>(.*?)</text>', svg, re.S):
            spans = re.findall(r'<tspan x="([\d.]+)" y="([\d.]+)">([^<]*)</tspan>', block)
            if " ".join(t for _x, _y, t in spans) != label:
                continue
            for x, y, text in spans:
                x, y, half = float(x), float(y), len(text) * char_w / 2.0
                lines.append((x - half, y - 0.95 * label_font, x + half, y + 0.25 * label_font))
        assert lines, "the label %r was not drawn" % label
        return any(_meets(badge, b) for b in lines)

    def _badge_in_the_figure():
        for name, payload in _badge_cases():
            visual = {"visual_id": "v-%s" % name, "primitive": "causal_diagram", "description": "A diagram.",
                      "payload": payload}
            label = next(e["label"] for e in payload["edges"] if e.get("in_question") is True)
            three = "".join(wig._causal_figure_html(visual, pp2, 3))
            assert not _svg_badge_hits(three, label), (name, "revision 3 overlaps")
            if name in ("flat", "week10"):
                two = "".join(wig._causal_figure_html(visual, pp2, 2))
                assert _svg_badge_hits(two, label), (name, "revision 2 shows no overlap")
    positive("WT253", "the same holds on the composed figure: in revision 3's SVG no line of the label of the "
                      "arrow in question meets its '?' badge's circle, while revision 2's SVG of the flat arrow and "
                      "of the exemplar's diagram still shows the overlap", _badge_in_the_figure)

    def _revision_two_unmoved():
        font, _line_h, label_font = _sizes()
        for name, payload in _badge_cases():
            two, three = _placed(payload, 2), _placed(payload, 3)
            # a label raised past the drawing's top moves the whole drawing down by one amount
            some = next(iter(two["boxes"]))
            dy = three["boxes"][some][1] - two["boxes"][some][1]
            assert all(abs(three["boxes"][n][0] - b[0]) < 1e-9 and abs(three["boxes"][n][1] - b[1] - dy) < 1e-9
                       for n, b in two["boxes"].items()), name
            for (e2, l2, a2, c2), (e3, l3, a3, c3) in zip(two["labels"], three["labels"]):
                assert e2 is e3 and l2 == l3
                if e2.get("in_question") is not True:
                    assert abs(a3[0] - a2[0]) < 1e-9 and abs(a3[1] - a2[1] - dy) < 1e-9 \
                        and abs(c3[1] - c2[1] - dy) < 1e-9, (name, e2.get("label"), a2, a3)
            for e, pts, (mx, my) in two["routes"]:
                for e2, lines, area, (cx, cy) in two["labels"]:
                    if e2 is not e or len(pts) != 2:
                        continue
                    (x1, y1), (x2, y2) = pts
                    slope = abs((y2 - y1) / (x2 - x1)) if x2 != x1 else 0.0
                    w, h = area[2] - area[0], area[3] - area[1]
                    want = my - slope * w / 2.0 - wig._CD_LABEL_LIFT - h / 2.0
                    assert abs(cy - want) < 1e-6, (name, e.get("label"), cy, want)
        fixture = {"visual_id": "v-oven", "primitive": "causal_diagram", "description": "A diagram.",
                   "payload": copy.deepcopy(_SECOND_EDITION_CAUSAL["payload"])}
        assert wig._causal_figure_html(fixture, pp2, 2) == wig._causal_figure_html(fixture, pp2, 3)
        assert wig.compose_html(w2["doc"], p2, pp2, plan=w2["plan"], composer_revision=2) == \
            wig.compose_html(w2["doc"], p2, pp2, plan=w2["plan"], composer_revision=3)
    positive("WT254", "revision 2 places every label by its old rule (above the midpoint by the slope and the "
                      "fixed lift), so a revision-2 package recomposes as before; revision 3 moves only the label "
                      "in question between adjacent columns, so the second-edition guide (whose arrow in question "
                      "skips a column) composes the same HTML at revisions 2 and 3", _revision_two_unmoved)

    # --- W1-12: dead and fragile render checks -------------------------------------------------------------
    def _map_after_objective(md):
        label = " ".join(str(tfmt.week_map_decl(world["profile"]).get("label") or "").split())
        head = "\n## %s\n" % label
        start = md.index(head)
        ends = [i for i in (md.find("\n## ", start + 1), md.find("\n# ", start + 1)) if i > 0]
        section = md[start:min(ends)]
        rest = md[:start] + md[min(ends):]
        first = rest.index("\n# Objective 1: ")
        line_end = rest.index("\n", first + 1)
        return rest[:line_end] + section + rest[line_end:]
    negative("WT238", "a week map moved after the first objective's heading refuses as standing outside the "
                      "overview (the check used to search for a heading no guide prints)",
             "does not stand in the overview, before the first objective",
             _rendered_refuses(world, _map_after_objective,
                               "does not stand in the overview, before the first objective"))

    def _negative_coordinates():
        text = _bbox([(612.0, 792.0, [(50.0, 100.0, 90.0, 113.0, "Inside")])]).replace(
            "</page>", '<word xMin="-2.400000" yMin="120.000000" xMax="30.000000" yMax="133.000000">Off'
                       "</word>\n</page>")
        pages = tfmt.parse_bbox_html(text)
        words = [w[4] for w in pages[0][2]]
        assert words == ["Inside", "Off"], words
        hits = tfmt.margin_escape_problems(pages, 0.62)
        assert hits and "'Off' starts" in hits[0], hits
    positive("WT239", "a word box with a negative coordinate (a glyph left of the page edge) is read and named "
                      "inside the left margin, not dropped", _negative_coordinates)

    def _shrink_guards():
        foot = [(500.0, 756.6, 520.0, 766.97, "Page"), (522.0, 756.6, 528.0, 766.97, "1"),
                (530.0, 756.6, 540.0, 766.97, "of"), (542.0, 756.6, 548.0, 766.97, "1")]
        body = [(50.0, 100.0, 90.0, 113.03, "Body"), (100.0, 100.0, 140.0, 113.03, "text")]
        pages = tfmt.parse_bbox_html(_bbox([(612.0, 792.0, body + foot)]))
        assert not tfmt.shrink_problems(pages, 9.8, 7.8)
        for chrome in (0, 0.0, None):
            got = tfmt.shrink_problems(pages, 9.8, chrome)
            assert got and got[0].startswith("SHRINK UNMEASURED:"), (chrome, got)
        flat = tfmt.parse_bbox_html(_bbox([(612.0, 792.0, body + [(x0, y0, x1, y0, t)
                                                                 for x0, y0, x1, _y1, t in foot])]))
        got = tfmt.shrink_problems(flat, 9.8, 7.8)
        assert got and got[0].startswith("SHRINK UNMEASURED:") and "height" in got[0], got
        below = tfmt.parse_bbox_html(_bbox([(612.0, 792.0, body + foot +
                                            [(50.0, 770.0, 90.0, 780.0, "stray")])]))
        got = tfmt.shrink_problems(below, 9.8, 7.8)
        assert got and "not on the page's bottom line" in got[0], got
    positive("WT240", "the shrink measurement never divides by zero (a zero footer size or a footer box with no "
                      "height is reported as unmeasured) and a footer printed above the bottom line is "
                      "reported instead of passing silently", _shrink_guards)

    # --- W1-10: every problem, and the dry-run checker ------------------------------------------------------
    def _two_defects(doc):
        _claim(doc, "lc-2-shape")["text"] = "Spend ten minutes on which summary to report for each shape."
        _problem(doc, "x3")["title"] = "Rainfall on Saturdays in two towns"
        return doc

    def _all_problems():
        doc = copy.deepcopy(world["doc"])
        assert wig.validate_document(doc, world["plan"], world["profile"],
                                     print_profile=world["print_profile"]) is doc
        _two_defects(doc)
        try:
            wig.validate_document(doc, world["plan"], world["profile"], print_profile=world["print_profile"])
        except wig.WeeklyInstructorGuideError as e:
            msg = str(e)
            assert "problems):" in msg and "\n  1. " in msg and "\n  2. " in msg, msg[:400]
            assert "class time in minutes or hours" in msg and "a day of the week" in msg, msg[:600]
        else:
            raise AssertionError("a document with two problems validated")
        one = copy.deepcopy(world["doc"])
        _problem(one, "x3")["title"] = "Rainfall on Saturdays in two towns"
        found = wig.document_problems(one, world["plan"], world["profile"],
                                      print_profile=world["print_profile"])
        assert found, "the one-problem document validated"
        if len(found) == 1:
            try:
                wig.validate_document(one, world["plan"], world["profile"],
                                      print_profile=world["print_profile"])
            except wig.WeeklyInstructorGuideError as e:
                assert str(e) == "the guide document does not validate: %s" % found[0], str(e)
    positive("WT241", "a document with several problems is refused with every one of them, numbered (it used "
                      "to name only the first); a document with one problem refuses in the same words as "
                      "before", _all_problems)

    def _document_check_verb():
        wk_root = copy_input_world(base, "input-doccheck")
        target = os.path.join(base, "homes", "doccheck-guide")
        request = teaching_request(wk_root, target, os.path.join(base, "delivered", "doccheck.pdf"),
                                   plan_id="wigp-stat20100-f2099-week05-teaching-doccheck")
        _write(os.path.join(wk_root, "plan.weekly_teaching_guide.yml"), yaml.safe_dump(request, sort_keys=False))
        out = wig.prepare_plan(os.path.join(wk_root, "plan.weekly_teaching_guide.yml"), wk_root)
        resolved_name = os.path.basename(out["resolved"])
        good = bind(_second_edition_document(_yaml(TEACHING_DOC)), _yaml(out["resolved"]),
                    plan_ref=resolved_name, digest=out["digest"])
        bad = _two_defects(copy.deepcopy(good))
        _write(os.path.join(wk_root, "good.yml"), yaml.safe_dump(good, sort_keys=False, allow_unicode=True))
        _write(os.path.join(wk_root, "bad.yml"), yaml.safe_dump(bad, sort_keys=False, allow_unicode=True))
        assert not os.path.exists(os.path.join(os.getcwd(), resolved_name)), "the probe needs another cwd"
        before = (_tree_facts(wk_root), _tree_facts(wig.EXECUTION_ROOT), os.path.exists(target))
        code, so, se = _cli(["weekly-guide-document-check", "--plan", resolved_name, "--document", "good.yml",
                             "--input-root", wk_root])
        assert code == 0 and "GUIDE DOCUMENT CHECKS CLEAN" in so, (code, so[-400:], se[-400:])
        # the texts over a word budget are listed, as the run report would list them, and refuse nothing
        warnings = tfmt.wording_budget_warnings(good, p2)
        assert warnings and "Word-budget warnings: %d." % len(warnings) in so, so[-800:]
        assert [ln[4:] for ln in so.splitlines() if ln.startswith("  - ")] == warnings, so[-800:]
        code, so, se = _cli(["weekly-guide-document-check", "--plan", resolved_name, "--document", "bad.yml",
                             "--input-root", wk_root])
        assert code == 2 and "DOES NOT CHECK" in so and "  1. " in so and "  2. " in so, (code, so[-600:])
        assert "class time in minutes or hours" in so and "a day of the week" in so, so[-800:]
        code, so, se = _cli(["weekly-guide-document-check", "--plan", out["resolved"], "--document",
                             os.path.join(wk_root, "bad.yml"), "--input-root", wk_root, "--json"])
        report = json.loads(so)
        assert code == 2 and report["valid"] is False and report["written"] is False and \
            len(report["problems"]) >= 2 and report["warnings"] == tfmt.wording_budget_warnings(bad, p2), \
            (code, so[:400])
        after = (_tree_facts(wk_root), _tree_facts(wig.EXECUTION_ROOT), os.path.exists(target))
        assert after == before, "the document check wrote something"
    positive("WT242", "authoring_cli weekly-guide-document-check checks a document against its resolved plan as "
                      "production would: a good second-edition document exits 0, a bad one exits 2 with every "
                      "problem numbered (and in --json), each text over its word budget is listed as a warning "
                      "that refuses nothing, and nothing is written anywhere", _document_check_verb)

    def _standalone_checker():
        # the standalone checker used to pair every document with the first format's print profile, so a
        # second-edition document refused as a MISMATCHED PAIR whatever it said; it now pairs the print profile
        # with the content profile it is given, --print-profile overrides, and a file that is not UTF-8 is a
        # reported problem, never an uncaught UnicodeDecodeError
        path = os.path.join(scratch, "standalone.week05.second-edition.yml")
        _write(path, yaml.safe_dump(w2["doc"], sort_keys=False, allow_unicode=True))
        assert doc_check.paired_print_profile_path(p2) == print_check.TEACHING_PRINT_PROFILE_V2
        assert doc_check.paired_print_profile_path(world["profile"]) == print_check.TEACHING_PRINT_PROFILE
        assert doc_check.paired_print_profile_path(profile_check.load_canonical()) == print_check.CANONICAL_PROFILE
        problems = doc_check.validate_path(path, profile_path=profile_check.TEACHING_PROFILE_V2)
        assert problems == [], problems[:3]
        forced = doc_check.validate_path(path, profile_path=profile_check.TEACHING_PROFILE_V2,
                                         print_profile_path=print_check.CANONICAL_PROFILE)
        assert any("MISMATCHED PAIR" in p for p in forced), forced[:3]
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            assert doc_check.main(["--path", path, "--profile", profile_check.TEACHING_PROFILE_V2]) == 0
            assert doc_check.main(["--path", path, "--profile", profile_check.TEACHING_PROFILE_V2,
                                   "--print-profile", print_check.CANONICAL_PROFILE]) != 0
        bad = os.path.join(scratch, "standalone.not-utf8.yml")
        with open(bad, "wb") as fh:
            fh.write(b"schema_type: weekly_instructor_guide_document\ntitle: caf\xe9 \xff\n")
        found = doc_check.validate_path(bad, profile_path=profile_check.TEACHING_PROFILE_V2)
        assert len(found) == 1 and "is not UTF-8 text" in found[0], found
    positive("WT251", "the standalone document checker validates a second-edition document: by default it pairs "
                      "the print profile with the content profile it is given (it used to force the first "
                      "format's, so every teaching document refused as a MISMATCHED PAIR), --print-profile "
                      "overrides, and a file that is not UTF-8 is reported, not raised", _standalone_checker)

    # --- W1-6: every weekly-guide and Program path is read under --input-root -----------------------------
    def _paths_under_input_root():
        wk_root = copy_input_world(base, "input-clipaths")
        request = teaching_request(wk_root, os.path.join(base, "homes", "clipaths-guide"),
                                   os.path.join(base, "delivered", "clipaths.pdf"),
                                   plan_id="wigp-stat20100-f2099-week05-teaching-clipaths")
        _write(os.path.join(wk_root, "plan.request.yml"), yaml.safe_dump(request, sort_keys=False))
        assert os.path.abspath(os.getcwd()) != os.path.abspath(wk_root)
        assert not os.path.exists(os.path.join(os.getcwd(), "plan.request.yml"))
        code, so, se = _cli(["weekly-guide-plan", "--plan", "plan.request.yml", "--input-root", wk_root])
        assert code == 0 and "PLAN READY" in so, (code, so[-300:], se[-300:])
        resolved = so.split("PLAN READY: ", 1)[1].splitlines()[0].strip()
        assert os.path.dirname(os.path.abspath(resolved)) == os.path.abspath(wk_root), resolved
        code, so, se = _cli(["weekly-guide-plan", "--plan", os.path.join(wk_root, "plan.request.yml"),
                             "--input-root", wk_root])
        assert code == 0, (code, se[-300:])
        for argv in (["weekly-guide-plan", "--plan", "../plan.request.yml", "--input-root", wk_root],
                     ["weekly-guide-program-plan", "--plan", "../program.yml", "--input-root", wk_root]):
            code, so, se = _cli(argv)
            assert code == 2 and "REFUSED:" in se and "traverses outside" in se, (argv, code, se[-300:])
    positive("WT243", "a relative --plan is read under --input-root, not the current directory (an absolute one "
                      "as given), and a path that climbs out of the input root refuses for weekly and Program "
                      "commands alike", _paths_under_input_root)

    # --- W1-7: the command line says what happened ----------------------------------------------------------
    def _printer():
        import _instructor_guide_program as igp
        here = os.path.join(scratch, "abs")
        args = ["--plan", os.path.join(here, "p.yml"), "--approval", os.path.join(here, "a.yml"),
                "--input-root", here]
        doc_arg = ["--document", os.path.join(here, "d.yml")]
        fresh = {"idempotent": False, "target": "D:/homes/g", "mode": "initial", "settled": None,
                 "delivered": {"path": "D:/delivered/g.pdf", "pdf_sha256": "0" * 64}}
        with _Patched((wig, "produce", lambda *a, **k: fresh)):
            code, so, _se = _cli(["weekly-guide-produce"] + args + doc_arg)
        assert code == 0 and "Clean teacher PDF delivered to: D:/delivered/g.pdf" in so and "{" not in so, so
        assert "the statistics" not in so and "the subject matter" in so, so
        again = {"idempotent": True, "target": "D:/homes/g", "settled": None}
        with _Patched((wig, "produce", lambda *a, **k: again)):
            code, so, _se = _cli(["weekly-guide-produce"] + args + doc_arg)
        assert code == 0 and "ALREADY PRODUCED" in so and "nothing changed" in so and "None" not in so, so
        with _Patched((wig, "revise_guide", lambda *a, **k: {"target": "D:/homes/g", "revision_seq": 1}),
                      (wig, "render_again", lambda *a, **k: {"target": "D:/homes/g", "pdf_sha256": "0" * 64}),
                      (wig, "load_approval", lambda path: {"delivery_pdf_target": "D:/delivered/g.pdf"})):
            code, so, _se = _cli(["weekly-guide-revise"] + args + doc_arg)
            assert code == 0 and "replaced at: D:/delivered/g.pdf" in so and "None" not in so, so
            code, so, _se = _cli(["weekly-guide-render"] + args)
            assert code == 0 and "replaced at: D:/delivered/g.pdf" in so and "None" not in so, so
        pargs = ["--plan", os.path.join(here, "p.yml"), "--approval", os.path.join(here, "a.yml"),
                 "--documents", os.path.join(here, "m.yml"), "--input-root", here]
        with _Patched((igp, "produce", lambda *a, **k: {"idempotent": True, "target": "D:/homes/p",
                                                        "manifest_sha256": "0" * 64})):
            code, so, _se = _cli(["weekly-guide-program-produce"] + pargs)
        assert code == 0 and "ALREADY PRODUCED" in so and "None" not in so, so
        with _Patched((igp, "produce", lambda *a, **k: {"idempotent": False, "settled": False,
                                                        "target": "D:/homes/p", "manifest_sha256": "0" * 64,
                                                        "produced_weeks": [4, 5]})):
            code, so, _se = _cli(["weekly-guide-program-produce"] + pargs)
        assert code == 0 and "Produced weeks: 4, 5" in so, so
    positive("WT244", "the command line prints the delivered PDF's path on a first production, says 'already "
                      "produced; nothing changed' on an idempotent rerun, prints the approval's delivery place "
                      "after a revision or rerender, names a Program's produced weeks or says it was already "
                      "produced, and never says 'the statistics'", _printer)

    # --- W2-1: the shared example and visual payloads are problem data -------------------------------------
    def _data_durations():
        d = copy.deepcopy(world["doc"])
        _claim(d, "sx-bakeries")["text"] += (" Each baker's commute takes 25 minutes, the starter rests 12 "
                                             "hours, the van drives 30 miles per hour, and the oven uses 4 "
                                             "kilowatt-hours a day.")
        ladder = next(v for v in d["visuals"] if v["visual_id"] == "v-ladder")
        ladder["payload"]["rungs"][0]["text"] += " (hours of sleep)"
        timed = [p for p in _validate(world, doc=d) if "class time in minutes or hours" in p]
        assert not timed, timed[:3]
        d2 = copy.deepcopy(world["doc"])
        _claim(d2, "sx-bakeries")["text"] += " Both bakeries weigh their loaves on Mondays."
        assert [p for p in _validate(world, doc=d2) if "a day of the week" in p and "sx-bakeries" in p]
        d3 = copy.deepcopy(world["doc"])
        ladder3 = next(v for v in d3["visuals"] if v["visual_id"] == "v-ladder")
        ladder3["description"] = str(ladder3.get("description") or "") + " Spend five minutes on it."
        assert [p for p in _validate(world, doc=d3) if "class time in minutes or hours" in p]
    positive("WT245", "minutes and hours as units of the shared example's data and of a visual's payload pass "
                      "(commute minutes, hours of sleep, miles per hour, kilowatt-hours), while a day of the "
                      "week there, and a minute word in a visual's description, still refuse", _data_durations)

    # --- W2-2: comparative 'above' -------------------------------------------------------------------------
    def _above():
        for text in ("How many loaves weigh above average?", "Name the above-average studios.",
                     "Which values sit above the mean?", "Count the points above the line.",
                     "Which trays are above the median, and why?", "How many fall above the cutoff?",
                     "Is any value above the threshold?", "Which differences are above zero?",
                     "Which plants grew above the expected value?",
                     "Which scores are above the predicted value?",
                     "Which loaves are above the 90th percentile?",
                     "Which loaves are above the third quartile?", "Which points lie above the curve?"):
            assert not tfmt.pointer_problems([("s", text)]), text
        for text in ("Use the data above.", "See above for the counts.", "Use the figure above.",
                     "Find the median as above.", "Find each median of the values above."):
            hits = tfmt.pointer_problems([("s", text)])
            assert hits and "listed as 'above'" in hits[0], (text, hits)
    positive("WT246", "'above' as a comparison (above average, above-average, above the mean, median, line, "
                      "curve, cutoff, threshold, zero, expected or predicted value, or a percentile or "
                      "quartile) passes, while 'above' as a pointer (the data above, see above, the figure "
                      "above, as above) still refuses", _above)

    # --- W2-3: honest claims: negated proof, and the Bayesian and estimation vocabulary ---------------------
    def _negated_proof():
        for text in ("One sample does not prove a difference between the bakeries.",
                     "A gap in ten loaves doesn't prove the ovens differ.",
                     "These counts cannot prove the claim.", "A single class never proves a rule.",
                     "A 3-gram gap is not proof of a difference.",
                     "There is no proof here, only a description."):
            assert not tfmt.honest_claim_problems([("t", text)]), text
        for text in ("This proves the machines differ.", "The gap is proof that the ovens differ.",
                     "These data prove the claim."):
            assert tfmt.honest_claim_problems([("t", text)]), text
    positive("WT247", "the honest-claims screen admits the listed negations of proof (does not prove, doesn't "
                      "prove, cannot prove, never proves, is not proof, no proof) and still refuses a proof "
                      "claim", _negated_proof)

    def _bayes_terms():
        for text, name in (("Describe the posterior for a proportion.", "a posterior"),
                           ("Choose a prior distribution for a rate.", "a prior distribution"),
                           ("Read a Bayes factor in context.", "a Bayes factor"),
                           ("Explain Bayesian updating with a coin.",
                            "Bayesian inference, updating, or analysis"),
                           ("Report a point estimate with its spread.", "a point estimate"),
                           ("Compare two estimators of the center.", "an estimator or estimation"),
                           ("Use estimation to describe a mean.", "an estimator or estimation")):
            names = [n for n, _w in tfmt.inference_terms_in(text)]
            assert name in names, (text, names)
        for text in ("Estimate the median from a dot plot.", "Fit a regression line to two variables.",
                     "Read the interval between two quartiles."):
            assert not tfmt.inference_terms_in(text), (text, tfmt.inference_terms_in(text))
    positive("WT248", "an objective naming a posterior, a prior distribution, a Bayes factor, Bayesian "
                      "updating, a point estimate, an estimator, or estimation switches the honest-claims "
                      "screen off; a bare estimate, regression, or interval does not", _bayes_terms)

    # --- W2-4: a lettered part's prompt is the problem's prompt ---------------------------------------------
    def _part_prompts():
        d = copy.deepcopy(w2["doc"])
        x8 = _problem(d, "x8")
        x8["parts"][2]["prompt"] = ("A friend says the ten differences are proof that Drug 2 works. Find each "
                                    "patient's Drug 2 value minus Drug 1 value, and describe what the ten "
                                    "differences show.")
        screened = doc_check._honest_claim_texts(d)
        assert "extra problem X8 part c" in [label for label, _t in screened]
        assert not [t for _label, t in screened if "A friend says" in t]
        assert not [p for p in _validate(w2, doc=d) if "CLAIM PAST THE DATA" in p and "X8 part" in p]
        x8["parts"][2]["walkthrough"] += " This is proof that Drug 2 works."
        assert [p for p in _validate(w2, doc=d) if "CLAIM PAST THE DATA: extra problem X8 part c" in p]
    positive("WT249", "a lettered part's prompt, like the problem's own prompt, may quote the overclaim the "
                      "walkthrough corrects and is not screened; the part's walkthrough still is",
             _part_prompts)

    # --- W2-5: the second edition's summary is domain-general ------------------------------------------------
    def _summary_subject():
        input_root = copy_input_world(base, "input-subject")
        plan = teaching_request(input_root, os.path.join(base, "homes", "subject-guide"),
                                os.path.join(base, "delivered", "subject.pdf"))
        r = wig.resolve_plan(copy.deepcopy(plan), input_root)
        assert (r["profile"]["ref"], r["print_profile"]["ref"]) == SECOND_EDITION_IDS
        emit = {k: v for k, v in r.items() if not str(k).startswith("_")}
        text = wig.approval_summary_text(emit, profile_record=r["_profile_record"],
                                         print_profile_record=r["_print_profile_record"])
        assert "the subject matter, the pacing" in text and "the statistics" not in text, text[-900:]
        with _Under(_october(base)):
            r1 = wig.resolve_plan(copy.deepcopy(plan), input_root)
            emit1 = {k: v for k, v in r1.items() if not str(k).startswith("_")}
            text1 = wig.approval_summary_text(emit1, profile_record=r1["_profile_record"],
                                              print_profile_record=r1["_print_profile_record"])
        assert "the statistics, the pacing" in text1 and "the subject matter" not in text1
    positive("WT250", "the second edition's approval summary leaves 'the subject matter' to the instructor, not "
                      "'the statistics'; the first edition's summary keeps its words (its golden bytes stay "
                      "pinned)", _summary_subject)

# ---------------------------------------------------------------------------------------------------
# CURR-HARNESS-V1-UX-POLISH-001: words a course also teaches with (WT255-WT256)
# ---------------------------------------------------------------------------------------------------
# Subject matter: each of these was refused while the screen read its word alone.
TAUGHT_WORDING = (
    "the agent of a force", "an oxidizing agent", "a reducing agent", "a chelating agent", "an agent-based model",
    "a causal agent", "the agentic state", "heat generated by friction", "the F1 generation", "a seed repository",
    "a gas pipeline", "a starch digest", "a corn kernel", "cancer staging", "an accounting ledger",
    "the lifecycle of a moth", "the provenance of a sediment", "a clinical workflow",
    # CURR-HARNESS-V1-FINAL-TIDY-001
    "schema theory", "a relational schema", "a record schema", "a manifest variable", "manifest functions",
    "a package manifest", "data governance", "corporate governance", "the canonical ensemble", "a canonical form",
    "the canonical authority of a text", "a shift register", "a cash register", "a source register",
    "an informal register")
# Internal language that uses the same words: the wording, and the phrase its refusal quotes.
INTERNAL_WORDING = (
    ("the curriculum agent", "curriculum agent"), ("an AI agent", "ai agent"), ("two AI agents", "ai agents"),
    ("a coding agent", "coding agent"), ("the worker agent", "worker agent"), ("the agent session", "agent session"),
    ("an agent handoff", "agent handoff"), ("a subagent", "subagent"), ("agentic AI", "agentic ai"),
    ("an agentic workflow", "agentic workflow"), ("an AI-generated page", "ai-generated"),
    ("a machine-generated page", "machine-generated"), ("a page generated by ChatGPT", "generated by chatgpt"),
    ("the generated draft", "generated draft"), ("a draft generation", "draft generation"),
    ("the repository root", "repository root"), ("the production pipeline", "production pipeline"),
    ("the plan digest", "plan digest"), ("the field plan_digest", "plan_digest"),
    ("the draft kernel", "draft kernel"), ("the staging folder", "staging folder"),
    ("the run ledger", "run ledger"), ("a lifecycle status", "lifecycle status"),
    ("the provenance record", "provenance record"), ("a workflow run", "workflow run"),
    # CURR-HARNESS-V1-FINAL-TIDY-001
    ("the field schema_type", "schema_type"), ("the manifest schema", "manifest schema"),
    ("the program manifest", "program manifest"), ("a manifest entry", "manifest entry"),
    ("a governance record", "governance record"), ("governance narration", "governance narration"),
    ("the canonical record", "canonical record"), ("the canonical profile", "canonical profile"),
    ("a register mark", "register mark"), ("the findings register", "findings register"))


def _ux_polish_cases(base, world):
    """WT255-WT256: the wording screen read where a guide is read (a claim and an extra problem of the checked
    record, and the printed page's text). WT257: the approval summary's meeting lines. WT258
    (CURR-HARNESS-V1-FINAL-TIDY-001): the words that refuse even alone are the ones section 8 of the model names."""
    _need_format()

    def _read_in_three_places(wording):
        in_claim = copy.deepcopy(world["doc"])
        _claim(in_claim, "sx-bakeries")["text"] += " The class also names %s." % wording
        in_problem = copy.deepcopy(world["doc"])
        in_problem["extra_problems"][0]["wrong_turn"] += " It also skips %s." % wording
        return (("a claim", _validate(world, doc=in_claim)), ("an extra problem", _validate(world, doc=in_problem)),
                ("the printed text", wig.screens.clean_output_problems([("the extracted PDF text",
                                                                        "The class names %s." % wording)])))

    def _taught():
        refused = [(wording, where, problems[:1]) for wording in TAUGHT_WORDING
                   for where, problems in _read_in_three_places(wording) if problems]
        assert not refused, refused[:4]
        # in a printed page's text a table's cells stand apart by blank lines: neighbours make no phrase
        cells = "Chelating agent\n\nRun 1\n\nRun 2\n"
        assert not wig.screens.clean_output_problems([("the extracted PDF text", cells)])
    positive("WT255", "words a course also teaches with pass in their ordinary sense, in a claim, an extra problem, "
                      "and the printed text: %s; and a table's neighbouring cells (\"Chelating agent\", \"Run 1\") "
                      "are not read as one phrase" % ", ".join(TAUGHT_WORDING), _taught)

    def _internal():
        admitted = []
        for wording, phrase in INTERNAL_WORDING:
            for where, problems in _read_in_three_places(wording):
                if not any("carries internal language (%r)" % phrase in p for p in problems):
                    admitted.append((wording, where, problems[:1]))
        assert not admitted, admitted[:4]
        # a phrase that a printed line breaks is still read
        assert wig.screens.clean_output_problems([("the extracted PDF text", "drafted by the curriculum\nagent")])
    positive("WT256", "the same words refuse in their internal phrases, in all three places and quoting the phrase: %s; "
                      "a phrase broken across two printed lines refuses too"
             % ", ".join(wording for wording, _phrase in INTERNAL_WORDING), _internal)

    def _always_refused():
        alone = wig.screens.CLEAN_OUTPUT_WORDS + wig.screens.CLEAN_OUTPUT_PHRASES
        assert set(doc_check.GOVERNANCE_NARRATION_TOKENS) <= set(alone), "a word refuses in the main text only"
        model = " ".join(_read(os.path.join(ROOT, "docs", "weekly-instructor-guide-model.md")).split())
        listed = model.split("**Refused even alone.**", 1)[1].split("**End of the list.**", 1)[0]
        assert sorted(re.findall(r"`([^`]+)`", listed)) == sorted(alone), (
            "section 8 and the screen list different words: %s" % sorted(
                set(re.findall(r"`([^`]+)`", listed)) ^ set(alone)))
        admitted = [(word, where) for word in alone
                    for where, problems in _read_in_three_places("the %s here" % word) if not problems]
        assert not admitted, admitted[:4]
    positive("WT258", "the words refused even alone are the ones section 8 of the model document lists, and each refuses "
                      "in a claim, an extra problem and the printed text", _always_refused)

    def _meeting_lines():
        input_root = copy_input_world(base, "input-meeting-lines")
        request_path = os.path.join(input_root, "plan.weekly_teaching_guide.yml")
        _write(request_path, yaml.safe_dump(teaching_request(
            input_root, os.path.join(base, "homes", "meeting-lines-guide"),
            os.path.join(base, "delivered", "meeting-lines.pdf")), sort_keys=False))
        out = wig.prepare_plan(request_path, input_root)
        resolved = wig.resolve_plan(wig.load_plan(out["resolved"]), input_root)
        emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
        records = {"profile_record": resolved["_profile_record"],
                   "print_profile_record": resolved["_print_profile_record"]}

        def meetings(text):
            return [line for line in text.splitlines() if line.startswith("- Meeting ")]
        now = _read(out["summary"])
        assert meetings(now)[0].startswith("- Meeting 1: Monday, 2099-"), meetings(now)
        assert len(meetings(now)) == 3 and "Monday: Monday" not in now, meetings(now)
        # a label that says more than its weekday stays, and the first edition keeps the lines it had
        named = copy.deepcopy(emit)
        named["meeting_instances"][0]["label"] = "Workshop A"
        assert meetings(wig.approval_summary_text(named, **records))[0].startswith(
            "- Meeting 1 - Workshop A: Monday, 2099-")
        first = wig.approval_summary_text(emit, profile_record=world["profile"],
                                          print_profile_record=world["print_profile"])
        assert meetings(first)[0].startswith("- Meeting 1 - Monday: Monday, 2099-"), meetings(first)
        # the same plan's summary as it was written before: an approval may already bind those bytes
        before = wig.approval_summary_text(emit, repeat_weekday=True, **records)
        assert meetings(before) == meetings(first), meetings(before)
        _write(out["summary"], before)
        assert wig.prepare_plan(request_path, input_root) == out and _read(out["summary"]) == before
        approval = _yaml(wig.record_approval(out["resolved"], input_root, "Casey Quill", "approved"))
        assert approval["summary_sha256"] == _sha(out["summary"])
        _write(out["summary"], before + "One more line.\n")
        try:
            wig.prepare_plan(request_path, input_root)
        except wig.WeeklyInstructorGuideError as e:
            assert "never overwritten" in str(e), str(e)
        else:
            raise AssertionError("a summary that differs in any other way was accepted")
    positive("WT257", "the second edition's approval summary gives a meeting's weekday once (\"Meeting 1: Monday, ...\") "
                      "and keeps a label that says more; the first edition's lines stay; and a summary written before "
                      "for the same plan is recognized, never rewritten, and can be approved as it stands",
             _meeting_lines)


# ---------------------------------------------------------------------------------------------------
# the second edition, 0.2.0 (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001): PROPOSED, selected by no epoch
# ---------------------------------------------------------------------------------------------------

# The first edition's compositions of the synthetic week under both meeting patterns, measured at
# 6f1c3d0 before the second edition's code was added: the first edition prints exactly as it did.
GOLDEN_TEACHING_010 = {
    "teaching.mwf.md": "7029adafd1062a0f71da2d23b5ed1aaf201fc12ec46e9e048af2305df4a9008c",
    "teaching.mwf.html": "6aec0a55a2d012e16d28b8de4b75eca1225c332ea7c2b57e13995255c89f1b7f",
    "teaching.mwf.summary.md": "2a9a6f1cc4b852d4bcc2a382e16426d3a784e09bfe3be98499e8b3e9b408721a",
    "teaching.tth.md": "7029adafd1062a0f71da2d23b5ed1aaf201fc12ec46e9e048af2305df4a9008c",
    "teaching.tth.html": "6aec0a55a2d012e16d28b8de4b75eca1225c332ea7c2b57e13995255c89f1b7f",
    "teaching.tth.summary.md": "7b5c3ae9774ca44b550547ecf55260682e29dabc6625dc70a925a515b5d09631",
}
SECOND_EDITION_IDS = ("template_profile:instructor_guide_weekly_teaching_guide_v2",
                      "template_profile:instructor_guide_weekly_teaching_guide_print_v2")
# the first edition's week held to the second edition: the 12 texts over a cap, by field
FIRST_EDITION_OVER_CAP = {"listen_for_words": 2, "lecture_beat_words": 4, "example_step_words": 3,
                          "wrong_turn_words": 1, "extra_prompt_words": 1, "solution_words": 1}
SECOND_EDITION_RECEIPT = {"mode": "initial", "produced_on": "2099-09-02T09:00:00",
                          "pdf_reproducible": False}

_SECOND_EDITION_TEXTS = {
    "wu-1-listen": "Give the class a quiet moment to write, then take two or three answers. Most will "
                   "ask how many people were in each group, which is exactly this objective's idea. "
                   "Do not settle it yet: three rules are coming that make any comparison fair.",
    "wu-2-listen": "Take two or three answers. Listen for spread: two groups can share a middle value "
                   "while one varies far more than the other. If someone says the shapes could differ, "
                   "agree: choosing a summary is about what it shows and what it hides.",
    "lc-1-rules": "Explain each rule with a quick example. Plots on different scales make a tight group "
                  "look spread out, so draw one scale for both. Reporting the mean for one group and the "
                  "median for the other compares summaries, not groups. And say what one dot is: a "
                  "person, a household, a day, or a loaf.",
    "lc-2-two": "A comparison needs two summaries: one for the middle and one for the spread. The median "
                "is the middle value in order, or the average of the two middle ones. The mean is the "
                "total divided by the count. The range is the largest minus the smallest. Write the "
                "three definitions on the board:",
    "lc-2-shape": "Which summary to report depends on shape. In a roughly symmetric group the mean and "
                  "median sit close together. A few far values pull the mean toward them, and the median "
                  "then describes a typical value better. A boxplot compares middles and spreads quickly "
                  "but hides gaps and clusters, so look at a dot plot first.",
    "lc-3-spread": "Ask how large the difference is next to the spread inside each group. A small gap "
                   "between wide, overlapping groups says little; the same gap between narrow groups "
                   "says much more. This section's two examples share a 3-gram gap in the means, and "
                   "only the second is large next to its spread. Then climb the ladder rung by rung.",
}
_SECOND_EDITION_CAUSAL = {
    "visual_id": "v-oven",
    "primitive": "causal_diagram",
    "placement": {"scope": "o3", "role_id": "objective_lecture"},
    "description": "Why a gap between two bakeries' loaves does not by itself say the bakery caused it.",
    "payload": {
        "nodes": [{"node_id": "bakery", "label": "Which bakery baked the loaf"},
                  {"node_id": "oven", "label": "Oven temperature that morning"},
                  {"node_id": "weight", "label": "Loaf weight in grams"}],
        "edges": [{"from": "bakery", "to": "oven"},
                  {"from": "oven", "to": "weight", "label": "drier dough"},
                  {"from": "bakery", "to": "weight", "label": "the claim", "in_question": True}]},
}


def _second_edition_document(first):
    """The first edition's Week 5 record, held to the 0.2.0 caps and carrying each record feature
    once: its 12 over-cap texts trimmed, a step table, one problem in lettered parts, and a causal
    diagram (the examples' settings already stand and are now printed)."""
    doc = copy.deepcopy(first)
    for role in doc["roles"]:
        for claim in role.get("claims") or []:
            if claim.get("claim_id") in _SECOND_EDITION_TEXTS:
                claim["text"] = _SECOND_EDITION_TEXTS[claim["claim_id"]]
    ex = {e["example_id"]: e for e in doc["worked_examples"]}
    ex["e1"]["steps"][3]["text"] = (
        "The middle loaves are the fifth and sixth of ten. At North Street they are 510 and 510, so "
        "the median is (510 + 510) / 2 = 510 grams. At River Road the median is (505 + 515) / 2 = "
        "510 grams.")
    ex["e3"]["steps"][1] = {
        "title": "Find the means", "text": "Add each studio's eight volumes and divide by 8.",
        "table": {"header": ["Studio", "Sum of the eight volumes", "Mean"],
                  "rows": [["Studio A", "296 + 298 + 299 + 300 + 300 + 301 + 302 + 304 = 2400",
                            "2400 / 8 = 300 mL"],
                           ["Studio B", "270 + 282 + 291 + 300 + 300 + 309 + 318 + 330 = 2400",
                            "2400 / 8 = 300 mL"]]}}
    ex["e4"]["steps"][1]["text"] = (
        "The lower quartile is the median of the lower five values and the upper quartile the median "
        "of the upper five. Tray A: 5 and 15. Tray B: 9 and 12. These, with each tray's smallest and "
        "largest values, fill the table after the steps.")
    xp = {p["problem_id"]: p for p in doc["extra_problems"]}
    xp["x2"]["wrong_turn"] = (
        "Judging the difference by bar length. The nursery's bar looks over four times as tall, but "
        "bar length means something only when both bars share one zero-based scale.")
    x8 = xp["x8"]
    x8["prompt"] = (
        "In a study published in 1905, ten patients each took two different sleep drugs, and the "
        "researchers recorded each patient's increase in hours of sleep compared with a control. Both "
        "lists give the ten patients in the same order.\n"
        "Drug 1: 0.7, -1.6, -0.2, -1.2, -0.1, 3.4, 3.7, 0.8, 0.0, 2.0.\n"
        "Drug 2: 1.9, 0.8, 1.1, 0.1, -0.1, 4.4, 5.5, 1.6, 4.6, 3.4.")
    x8["parts"] = [
        {"label": "a", "prompt": "Find each drug's median and range.",
         "walkthrough": "Drug 1 in order: -1.6, -1.2, -0.2, -0.1, 0.0, 0.7, 0.8, 2.0, 3.4, 3.7; median "
                     "(0.0 + 0.7) / 2 = 0.35 hours, range 3.7 - (-1.6) = 5.3 hours. Drug 2 in order: "
                     "-0.1, 0.1, 0.8, 1.1, 1.6, 1.9, 3.4, 4.4, 4.6, 5.5; median (1.6 + 1.9) / 2 = 1.75 "
                     "hours, range 5.5 - (-0.1) = 5.6 hours."},
        {"label": "b", "prompt": "What does one value stand for, and why does it matter that the same "
                                 "ten patients appear in both lists?",
         "walkthrough": "One value is one patient's increase in sleep on one drug. Each patient appears "
                     "once in each list, so the lists are not two separate groups, and side-by-side "
                     "dot plots would hide which values belong to the same person."},
        {"label": "c", "prompt": "Find each patient's Drug 2 value minus Drug 1 value, and describe "
                                 "what the ten differences show.",
         "walkthrough": "The differences are 1.9 - 0.7 = 1.2, 0.8 - (-1.6) = 2.4, 1.3, 1.3, 0.0, 1.0, "
                     "1.8, 0.8, 4.6, and 1.4. None is negative, so every patient gained at least as "
                     "much sleep on Drug 2. The median difference is 1.3 hours, not the 1.75 - 0.35 = "
                     "1.4 hours between the two medians."}]
    x8["walkthrough"] = (
        "An honest sentence: in these ten patients, every patient's increase in sleep was at least as "
        "large on Drug 2 as on Drug 1, with a median difference of 1.3 hours.")
    x8["arithmetic_evidence"] = [e for e in x8["arithmetic_evidence"]
                                 if e["expression"] not in ("1.8-1.0", "1.5*0.8", "1.8+1.2")]
    doc["visuals"].append(copy.deepcopy(_SECOND_EDITION_CAUSAL))
    return doc


def _second_edition_profiles():
    return (_yaml(profile_check.TEACHING_PROFILE_V2), _yaml(print_check.TEACHING_PRINT_PROFILE_V2))


def _second_edition_world(world):
    """The teaching world under the second edition's pair, with the fixture week held to its caps."""
    p2, pp2 = _second_edition_profiles()
    out = dict(world)
    out.update({"profile": p2, "print_profile": pp2,
                "doc": _second_edition_document(world["doc"])})
    return out


def _bbox(pages):
    """`pdftotext -bbox` output for synthetic pages: [(width, height, [(x0, y0, x1, y1, word)])]."""
    out = ["<doc>"]
    for width, height, words in pages:
        out.append('<page width="%f" height="%f">' % (width, height))
        out += ['<word xMin="%f" yMin="%f" xMax="%f" yMax="%f">%s</word>' % w for w in words]
        out.append("</page>")
    out.append("</doc>")
    return "\n".join(out)


def _second_edition_cases(base, world):
    _need_format()
    p1, pp1 = world["profile"], world["print_profile"]
    w2 = _second_edition_world(world)
    p2, pp2 = w2["profile"], w2["print_profile"]

    def _first_edition_unchanged():
        bad = []
        for pattern in ("mwf", "tth"):
            plan = resolved_shape_plan(pattern)
            doc = bind(_yaml(TEACHING_DOC), plan)
            got = {"md": wig.compose_markdown(doc, p1, plan=plan),
                   "html": wig.compose_html(doc, p1, pp1, plan=plan),
                   "summary.md": wig.approval_summary_text(plan, profile_record=p1,
                                                           print_profile_record=pp1)}
            for k, text in got.items():
                key = "teaching.%s.%s" % (pattern, k)
                if _sha_text(text) != GOLDEN_TEACHING_010[key]:
                    bad.append("%s: %s.." % (key, _sha_text(text)[:12]))
        assert not bad, "the first edition's composition changed: %s" % "; ".join(bad)
        assert tfmt.wording_of(p1) is None and tfmt.calm_layout_of(pp1) is None
    positive("WT195", "THE FIRST EDITION IS UNTOUCHED: the teaching format 0.1.0's Markdown, HTML, and "
                      "approval summary of the synthetic week, under both meeting patterns, are "
                      "byte-identical to their composition at 6f1c3d0, and its profiles declare no "
                      "wording limits and no calm layout", _first_edition_unchanged)

    def _second_edition_records():
        assert not profile_check.validate_record(p2), profile_check.validate_record(p2)[:3]
        assert not print_check.validate_record(pp2), print_check.validate_record(pp2)[:3]
        assert (p2.get("id"), pp2.get("id")) == SECOND_EDITION_IDS, (p2.get("id"), pp2.get("id"))
        # (2026-12-09 selection) re-aimed from "proposed, and no decision record names them": active,
        # each naming back the epoch that selects it, which is the only decision record naming them
        assert p2.get("lifecycle") == "active" and pp2.get("lifecycle") == "active"
        assert str(p2.get("version")) == "0.2.0" and str(pp2.get("version")) == "0.2.0"
        assert p2.get("selection_decision_ref") == pp2.get("selection_decision_ref") == LIVE_EPOCH_REL, \
            (p2.get("selection_decision_ref"), pp2.get("selection_decision_ref"))
        selecting = []
        for folder, _dirs, files in os.walk(os.path.join(ROOT, "decisions")):
            for name in files:
                with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
                if any(pid in text for pid in SECOND_EDITION_IDS):
                    selecting.append(os.path.relpath(os.path.join(folder, name), ROOT).replace("\\", "/"))
        assert selecting == [LIVE_EPOCH_REL], "the decision records naming the second edition: %s" \
            % selecting
    positive("WT196", "the second edition's two profiles validate, are version 0.2.0 and ACTIVE, each "
                      "names back the 2026-12-09 owner epoch, and that epoch is the only decision record "
                      "that names them", _second_edition_records)

    def _second_edition_composes():
        problems = _validate(w2)
        assert not problems, problems[:5]
        md = wig.compose_markdown(w2["doc"], p2, plan=w2["plan"])
        html = wig.compose_html(w2["doc"], p2, pp2, plan=w2["plan"])
        assert not doc_check.validate_rendered(w2["doc"], p2, md, plan=w2["plan"])
        for needle in ("Setting: Two bakeries", "Sum of the eight volumes", "**(a)**",
                       "Oven temperature that morning", "in question"):
            assert needle in md, "the Markdown does not print %r" % needle
        for needle in ('class="wmt"', 'counter(page) " of " counter(pages)', "<svg", 'class="parts"',
                       "Setting:", "@page :first"):
            assert needle in html, "the HTML does not carry %r" % needle
        plan_t = resolved_shape_plan("tth")
        doc_t = _second_edition_document(bind(_yaml(TEACHING_DOC), plan_t))
        assert wig.compose_markdown(doc_t, p2, plan=plan_t) == md
        assert wig.compose_html(doc_t, p2, pp2, plan=plan_t) == html
    positive("WT197", "the fixture week held to the second edition validates clean under its pair and "
                      "prints every record feature (a worked example's setting, a step's table, an "
                      "extra problem's lettered parts, a causal diagram) with the week-map table and "
                      "'Page X of Y'; the rendered check passes, and both meeting patterns print the "
                      "same guide byte for byte", _second_edition_composes)

    def _caps_and_budgets():
        problems = _validate(world, profile=p2, print_profile=pp2)
        caps = [p for p in problems if p.startswith("WORDING CAP")]
        assert len(caps) == 12 and len(problems) == 12, problems[:14]
        for field, n in FIRST_EDITION_OVER_CAP.items():
            got = len([p for p in caps if p.endswith("(%s)" % field)])
            assert got == n, "%s: %d over-cap texts named, expected %d" % (field, got, n)
        warnings = tfmt.wording_budget_warnings(w2["doc"], p2)
        assert warnings and not _validate(w2), "a budget must warn and never refuse"
        step = next(e for e in w2["doc"]["worked_examples"] if e["example_id"] == "e3")["steps"][1]
        with_cells = tfmt.word_count(step["text"]) + sum(tfmt.word_count(c) for c in
                                                        tfmt.table_texts(step["table"]))
        assert with_cells > p2["teaching_format"]["wording"]["caps"]["example_step_words"]
        report = wig.compose_run_report(w2["doc"], w2["plan"], SECOND_EDITION_RECEIPT, p2)
        assert "Wording limits" in report and "Over budget and within the cap: %d" % len(warnings) \
            in report, "the run report does not state the wording limits"
        first = wig.compose_run_report(world["doc"], world["plan"], SECOND_EDITION_RECEIPT, p1)
        assert "Wording limits" not in first
    positive("WT198", "caps refuse and budgets warn: the first edition's week under the second edition "
                      "refuses exactly its 12 over-cap texts, each named with its field; the held week "
                      "is over budget in places and refuses nothing; a step table's cells are not "
                      "counted (counted, the e3 step would pass its cap); the run report states the "
                      "wording limits under the second edition only", _caps_and_budgets)

    def _step(doc):
        return _example(doc, "e3")["steps"][1]

    def _x8(doc):
        return _problem(doc, "x8")

    def _causal(doc):
        return next(v for v in doc["visuals"] if v["visual_id"] == "v-oven")["payload"]

    negative("WT199", "one text two words over its cap refuses at the document check, named with its "
                      "count and the cap", "runs 61 words; the cap is 60 (lecture_beat_words)",
             _refuses(w2, lambda d: _claim(d, "lc-3-spread").update(
                 {"text": _claim(d, "lc-3-spread")["text"] + " Go on."}), "runs 61 words"))
    negative("WT200", "a step table of 9 rows refuses (the limit is 8)",
             "table.rows must hold 1 to 8 rows",
             _refuses(w2, lambda d: _step(d)["table"]["rows"].extend([["Studio C", "1", "2"]] * 7),
                      "table.rows must hold 1 to 8 rows"))
    negative("WT201", "a step-table cell carrying a '|' refuses", "carries a line break or a '|'",
             _refuses(w2, lambda d: _step(d)["table"]["rows"][0].__setitem__(0, "Studio A | B"),
                      "carries a line break or a '|'"))
    negative("WT202", "an extra problem with one lettered part refuses (parts come 2 to 6)",
             "parts must hold 2 to 6 lettered parts",
             _refuses(w2, lambda d: _x8(d)["parts"].__delitem__(slice(1, 3)),
                      "parts must hold 2 to 6 lettered parts"))
    negative("WT203", "parts lettered out of order refuse", "the parts are lettered a, b, c",
             _refuses(w2, lambda d: _x8(d)["parts"][1].update({"label": "c"}),
                      "the parts are lettered a, b, c"))
    negative("WT204", "a part whose worked answer is keyed `solution` refuses at the closed grammar and "
                      "at the private-field boundary", "BOUNDARY: extra_problems.parts.solution",
             _refuses(w2, lambda d: _x8(d)["parts"][0].update(
                 {"solution": _x8(d)["parts"][0].pop("walkthrough")}),
                 "BOUNDARY: extra_problems.parts.solution"))
    negative("WT205", "a causal diagram whose arrows form a cycle refuses", "has a cycle",
             _refuses(w2, lambda d: _causal(d)["edges"].append({"from": "weight", "to": "bakery"}),
                      "has a cycle"))
    negative("WT206", "a causal arrow from a node to itself refuses", "runs from a node to itself",
             _refuses(w2, lambda d: _causal(d)["edges"].append({"from": "oven", "to": "oven"}),
                      "runs from a node to itself"))
    negative("WT207", "a causal node no arrow touches refuses", "names a node no arrow touches",
             _refuses(w2, lambda d: _causal(d)["nodes"].append({"node_id": "flour",
                                                                "label": "Flour batch"}),
                      "names a node no arrow touches"))
    negative("WT208", "an arrow marked in_question with anything but true refuses",
             "in_question must be exactly true",
             _refuses(w2, lambda d: _causal(d)["edges"][2].update({"in_question": False}),
                      "in_question must be exactly true"))
    negative("WT209", "the second edition's record features under the first edition's pair refuse "
                      "(its grammar stays closed)", "carries unknown field 'parts'",
             _refuses(w2, lambda d: None, "carries unknown field 'parts'", profile=p1,
                      print_profile=pp1))
    negative("WT210", "the second edition's content profile with the first edition's print profile "
                      "refuses as a mismatched pair",
             "MISMATCHED PAIR: the content profile declares the second edition's wording limits",
             _refuses(w2, lambda d: None, "MISMATCHED PAIR", print_profile=pp1))
    negative("WT211", "the first edition's content profile with the second edition's print profile "
                      "refuses as a mismatched pair",
             "MISMATCHED PAIR: the content profile does not declare",
             _refuses(world, lambda d: None, "MISMATCHED PAIR", print_profile=pp2))

    def _render_check_functions():
        pages = tfmt.parse_bbox_html(_bbox([
            (612.0, 792.0, [(50.0, 100.0, 90.0, 113.03, "Inside"), (560.0, 100.0, 590.0, 113.03, "Past"),
                            (20.0, 120.0, 60.0, 133.03, "Early"),
                            (500.0, 756.6, 520.0, 766.97, "Page"), (522.0, 756.6, 528.0, 766.97, "1"),
                            (530.0, 756.6, 540.0, 766.97, "of"), (542.0, 756.6, 548.0, 766.97, "1")])]))
        margin = tfmt.margin_escape_problems(pages, 0.62)
        assert len(margin) == 2 and "'Past' reaches" in margin[0] and "'Early' starts" in margin[1], margin
        assert not tfmt.shrink_problems(pages, 9.8, 7.8)
        shrunk = tfmt.parse_bbox_html(_bbox([
            (612.0, 792.0, [(50.0, 100.0, 90.0, 111.73, "Small"), (100.0, 100.0, 140.0, 111.73, "type"),
                            (500.0, 756.6, 520.0, 766.97, "Page"), (522.0, 756.6, 528.0, 766.97, "1"),
                            (530.0, 756.6, 540.0, 766.97, "of"), (542.0, 756.6, 548.0, 766.97, "1")])]))
        problems = tfmt.shrink_problems(shrunk, 9.8, 7.8)
        assert problems and problems[0].startswith("SHRUNK:") and "(90%)" in problems[0], problems
        expect = {"map_label": "Week map", "objectives": [(1, "Compare two groups"), (2, "Choose one")]}
        assert not tfmt.first_page_problems(["Week map 1 Compare two groups 2 Choose one Page 1 of 2",
                                             "Page 2 of 2"], expect)
        off = tfmt.first_page_problems(["Before the map Page 1 of 2", "Week map ... Page 2 of 2"], expect)
        assert len(off) == 3 and all(p.startswith("FIRST PAGE:") for p in off), off
        assert not tfmt.page_number_problems(["a Page 1 of 2", "b Page 2 of 2"])
        assert tfmt.page_number_problems(["a Page 1 of 3", "b"]) == [
            "PAGE NUMBER: rendered page 1 does not carry 'Page 1 of 2' (it carries [(1, 3)])",
            "PAGE NUMBER: rendered page 2 does not carry 'Page 2 of 2'"]
        real = pdf_programs.identity
        pdf_programs.identity = lambda program: {
            "program": program, "path": "C:/synthetic/pdftotext.exe", "source": "PATH",
            "version_line": "pdftotext version 4.00", "kind": "Xpdf"}
        try:
            wig._bbox_pages(os.path.join(base, "never-read.pdf"))
            raise AssertionError("a pdftotext that is not Poppler's was used for word boxes")
        except wig.WeeklyInstructorGuideError as e:
            assert "is not Poppler's" in str(e), e
        finally:
            pdf_programs.identity = real
    positive("WT212", "the calm render checks over synthetic word boxes: a word past the right margin "
                      "and one inside the left margin are named; body type printed at 90% of the "
                      "profile's size is SHRUNK; a week map off the first page and a missing or wrong "
                      "'Page X of Y' are named; and a pdftotext that is not Poppler's is refused by name "
                      "rather than the margin check skipped", _render_check_functions)

    # ---- the calm render checks on real Edge prints (Poppler's pdftotext reads the word boxes) ----
    try:
        ident = pdf_programs.identity("pdftotext")
    except pdf_programs.PdfProgramError:
        ident = None
    html = wig.compose_html(w2["doc"], p2, pp2, plan=w2["plan"])
    expect = tfmt.calm_render_expectations(w2["doc"], p2)
    renders = [0]

    def _render(text):
        if not ident or ident.get("kind") != "Poppler":
            raise AssertionError("the calm render checks read word boxes with Poppler's pdftotext "
                                 "(-bbox) and the pdftotext in use is not Poppler's (%s); name one in "
                                 "%s" % ((ident or {}).get("path"), pdf_programs.ENV_NAMES["pdftotext"]))
        renders[0] += 1
        return wig.render_document(text, pp2, calm_expect=expect, scratch_root=os.path.join(
            base, "second-edition-renders", "r%02d" % renders[0]))

    poppler = bool(ident) and ident.get("kind") == "Poppler"
    if not poppler:
        why = ("the pdftotext in use is not Poppler's (%s), so the calm render checks cannot read word boxes "
               "from a real Edge print; WT212 asserts the same rules over synthetic word boxes"
               % ((ident or {}).get("path") or "none found"))
        for cid in ("WT213", "WT214", "WT215", "WT216"):
            print("SKIPPED[%s]: %s" % (cid, why))

    def _renders_clean():
        r = _render(html)
        sheets = [s for s in r["extracted_text"].split("\x0c") if s.strip()]
        assert len(sheets) == r["n_pages"], (len(sheets), r["n_pages"])
        first = "".join(sheets[0].split())
        assert "Weekmap" in first and ("Page1of%d" % r["n_pages"]) in first, sheets[0][:300]
    if poppler:
        positive("WT213", "the fixture week prints through Edge under the calm layout and passes its "
                          "render checks: the week map and every objective's row on the first page, 'Page "
                          "X of Y' on every page, the body type at the profile's size, and no word past a "
                          "margin", _renders_clean)

    def _overflow_refused():
        line = '<p style="white-space:nowrap">%s</p></body>' % " ".join(["overflowing"] * 40)
        try:
            _render(html.replace("</body>", line))
            raise AssertionError("a line wider than the text column printed")
        except wig.WeeklyInstructorGuideError as e:
            assert "SHRUNK:" in str(e) and "MARGIN:" in str(e), str(e)[:400]
    if poppler:
        positive("WT214", "NEGATIVE CONTROL: a line wider than the text column is refused twice over — "
                          "Edge shrinks every page to fit it (SHRUNK) and the line still reaches past the "
                          "right margin (MARGIN)", _overflow_refused)

    def _controlled(transform):
        def run():
            changed = transform(html)
            if changed == html:
                raise AssertionError("the control did not change the page")
            _render(changed)
        return run
    if poppler:
        negative("WT215", "NEGATIVE CONTROL: a page pushed in front of the week map is refused",
                 "FIRST PAGE: the rendered first page does not carry the week map's label",
                 _controlled(lambda h: h.replace("<body>", '<body><p>This page comes before the week '
                                                 'map.</p><div style="break-after:page"></div>', 1)))
        negative("WT216", "NEGATIVE CONTROL: a print without the page-number footer is refused",
                 "PAGE NUMBER: rendered page 1 does not carry",
                 _controlled(lambda h: h.replace('@bottom-right{content:"Page " counter(page) " of " '
                                                 'counter(pages);', "@bottom-right{content:none;", 1)))
    negative("WT217", "a calm-layout render requested without the first page's expectations refuses "
                      "before anything prints", "without the first page's expectations",
             lambda: wig.render_document(html, pp2, scratch_root=os.path.join(base, "never-printed")))

    # --- the 2026-12-09 polish (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001, before activation) ---
    font = float(pp2["typography"]["visual_label_pt"]) * 4.0 / 3.0
    # Week 6 proof B, page 15: two first-column boxes stacked, the lower one skipping to the response
    randomized = {"nodes": [{"node_id": "coin", "label": "coin flip"},
                            {"node_id": "conf", "label": "confounder"},
                            {"node_id": "treat", "label": "treatment"},
                            {"node_id": "resp", "label": "response"}],
                  "edges": [{"from": "coin", "to": "treat"}, {"from": "conf", "to": "resp"},
                            {"from": "treat", "to": "resp", "in_question": True}]}
    stress = {"nodes": [{"node_id": n, "label": "box " + n} for n in "abcdef"],
              "edges": [{"from": "a", "to": "d"}, {"from": "b", "to": "d"}, {"from": "c", "to": "d"},
                        {"from": "d", "to": "e"}, {"from": "b", "to": "f"}, {"from": "e", "to": "f"},
                        {"from": "a", "to": "f", "in_question": True}]}

    def _old_arc(geo, src, dst):
        # the routing before 2026-12-09: a cubic arc up from the source's top to the target's top
        (sx, sy), (tx, ty) = geo["boxes"][src][:2], geo["boxes"][dst][:2]
        x1, y1, x2, y2, lift = sx + geo["box_w"] / 2.0, sy, tx + geo["box_w"] / 2.0, ty, 2.0
        return [((1 - t) ** 3 * x1 + 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t ** 2 * x2 + t ** 3 * x2,
                 (1 - t) ** 3 * y1 + 3 * (1 - t) ** 2 * t * lift + 3 * (1 - t) * t ** 2 * lift
                 + t ** 3 * y2) for t in [i / 40.0 for i in range(41)]]

    def _routing():
        geo = wig._causal_layout(randomized, font, font * 1.22)
        assert not wig._causal_collisions(geo), wig._causal_collisions(geo)
        route = next(p for e, p, _m in geo["routes"] if e["from"] == "conf")
        cx, cy, cw, ch = geo["boxes"]["conf"]
        lowest = max(b[1] + b[3] for b in geo["boxes"].values())
        rx, ry, rw, rh = geo["boxes"]["resp"]
        assert route[0] == (cx + cw / 2.0, cy + ch) and route[-1] == (rx + rw / 2.0, ry + rh) \
            and max(y for _x, y in route) > lowest, "the lower root's arrow is not routed under the boxes"
        edge = next(e for e in randomized["edges"] if e["from"] == "conf")
        old = dict(geo, routes=[(edge, _old_arc(geo, "conf", "resp"), (0.0, 0.0))])
        assert wig._causal_collisions(old) == ["the arrow conf → resp is drawn through the box 'coin'"], \
            wig._causal_collisions(old)
        hard = wig._causal_layout(stress, font, font * 1.22)
        assert len(hard["routes"]) == 7 and not wig._causal_collisions(hard), wig._causal_collisions(hard)
        fig = "".join(wig._causal_figure_html({"visual_id": "v-rand", "description": "A randomized "
                                               "experiment.", "payload": randomized}, pp2))
        paths = re.findall(r'<path d="(M[^"]*)" fill="none"', fig)
        assert len(paths) == 3 and not any(c in d for d in paths for c in "CQA"), paths
    positive("WT218", "MULTI-ROOT CAUSAL DIAGRAMS ROUTE CLEAR: on proof B's page-15 shape (coin flip "
                      "stacked above the confounder), the confounder's arrow to the response runs "
                      "under the boxes; the routing check names the old arc through the coin flip's "
                      "box; a three-stack shape with a blocked middle box and a stacked target routes "
                      "all seven arrows clear; the drawing is exactly the routed straight segments",
             _routing)

    def _colliding_layout():
        real = wig._causal_layout

        def arc_layout(payload, f, lh):
            geo = real(payload, f, lh)
            edge = next(e for e in payload["edges"] if e["from"] == "conf")
            return dict(geo, routes=[(e, _old_arc(geo, "conf", "resp") if e is edge else p, m)
                                     for e, p, m in geo["routes"]])
        wig._causal_layout = arc_layout
        try:
            wig._causal_figure_html({"visual_id": "v-rand", "description": "d", "payload": randomized},
                                    pp2)
        finally:
            wig._causal_layout = real
    negative("WT219", "NEGATIVE CONTROL: a diagram whose arrow is drawn through a box is refused by the "
                      "composer, naming the arrow and the box",
             "cannot be drawn clear of its boxes: the arrow conf → resp is drawn through the box "
             "'coin'", _colliding_layout)

    def _calm_cleanups():
        doc = copy.deepcopy(w2["doc"])
        goals = next(r for r in doc["roles"] if r["role_id"] == tfmt.OBJECTIVES_ROLE)
        first_claim = goals["claims"][0]
        first_claim["text"] = first_claim["text"].rstrip(".") + ";"
        statement = " ".join(first_claim["text"].split())
        shown = statement[:-1]
        md = wig.compose_markdown(doc, p2, plan=w2["plan"])
        html = wig.compose_html(doc, p2, pp2, plan=w2["plan"])
        assert not doc_check.validate_rendered(doc, p2, md, plan=w2["plan"])
        # (a) the objectives print once on the overview: in the week map, not again as a list
        overview = html.split('<section class="ov">', 1)[1].split("</section>", 1)[0]
        assert "<h2>Learning objectives</h2>" not in overview and 'class="wmt"' in overview
        extra = copy.deepcopy(doc)
        goals_x = next(r for r in extra["roles"] if r["role_id"] == tfmt.OBJECTIVES_ROLE)
        goals_x["claims"].append(dict(goals_x["claims"][-1], claim_id="lg-extra",
                                      text="Bring the printed ruler to class."))
        kept = wig.compose_html(extra, p2, pp2, plan=w2["plan"]).split('<section class="ov">', 1)[1]
        assert "<h2>Learning objectives</h2>" in kept.split("</section>", 1)[0] and \
            "Bring the printed ruler to class." in kept, "a learning-objectives part with more than " \
            "the objectives must still print"
        # (b) the extra problems open on the kicker alone: the running header names the course
        xp = html.split('<section class="xp" id="extra-problems">', 1)[1]
        assert xp.startswith('\n<div class="pgid kick"><span class="r">Extra problems</span></div>'), \
            xp[:120]
        assert "&#183; Week" not in xp.split("<h1>", 1)[0]
        # (c) an objective's heading and its map row drop the list item's semicolon; the record keeps
        # it, and the first edition prints it as recorded
        assert "<h1>Objective 1: %s</h1>" % wig._esc(shown) in html, "the heading keeps the semicolon"
        assert "# Objective 1: %s\n" % shown in md and "# Objective 1: %s\n" % statement not in md
        assert tfmt.week_map_rows(doc, p2)[0]["statement"] == shown and first_claim["text"].endswith(";")
        assert "# Objective 1: %s\n" % statement in wig.compose_markdown(doc, p1, plan=w2["plan"])
        # (d) the causal diagram's caption is one compact line; the arrows are in its accessible text
        fig = html.split('<figure class="cd-fig">', 1)[1].split("</figure>", 1)[0]
        lines = tfmt.causal_arrow_lines(_SECOND_EDITION_CAUSAL["payload"])
        assert "cd-lines" not in html and "<ul" not in fig and fig.count("<figcaption>") == 1
        desc = re.search(r"<desc>(.*?)</desc>", fig).group(1)
        label = re.search(r'aria-label="([^"]*)"', fig).group(1)
        for line in lines:
            assert wig._esc(line) in desc and wig._esc(line) in label, line
            assert line in md, "the Markdown no longer prints %r" % line
        caption = re.search(r"<figcaption>(.*?)</figcaption>", fig).group(1)
        assert "the link in question" in caption and "→" not in caption, caption
    positive("WT220", "THE CALM CLEANUPS: the overview does not list the objectives the week map "
                      "already prints (and still prints a learning-objectives part that carries more); "
                      "the extra problems open on their kicker alone under the running header; an "
                      "objective's heading and map row drop a trailing semicolon while the record and "
                      "the first edition keep it; a causal diagram prints one compact caption, its "
                      "arrows in the drawing's accessible text and in the Markdown", _calm_cleanups)

    def _examples_break():
        html = wig.compose_html(w2["doc"], p2, pp2, plan=w2["plan"])
        rule = re.search(r"\n\.ex\{[^}]*\}", html).group(0)
        assert pp2["layout"]["examples_break_between_steps"] is True
        assert "box-decoration-break:clone" in rule and "break-inside:avoid" not in rule, rule
        n_ex = html.count('<div class="ex">')
        assert n_ex and html.count('<div class="ex-open">') == n_ex
        assert ".ex .step{break-inside:avoid" in html and ".ex-open,.ex .end{break-inside:avoid" in html
        whole = copy.deepcopy(pp2)
        whole["layout"]["examples_break_between_steps"] = False
        kept = wig.compose_html(w2["doc"], p2, whole, plan=w2["plan"])
        assert "break-inside:avoid" in re.search(r"\n\.ex\{[^}]*\}", kept).group(0)
        assert '<div class="keep">' in kept.split('<section class="objs">', 1)[1]
        undeclared = copy.deepcopy(pp2)
        undeclared["layout"].pop("examples_break_between_steps")
        assert any("examples_break_between_steps" in m for m in print_check.validate_record(undeclared))
    positive("WT221", "EXAMPLES BREAK BETWEEN STEPS (owner's option 1, 2026-12-09): under the 0.2.0 "
                      "print profile a worked example may continue on the next page, its opening held "
                      "with its first step and each step, its closing, and each table row kept whole; "
                      "declared false, every example is kept whole as before; undeclared, the print "
                      "profile is refused", _examples_break)


def _document_cases(world):
    def _clean():
        _need_format()
        problems = _validate(world)
        assert not problems, problems[:5]
        md = _md(world)
        rendered = doc_check.validate_rendered(world["doc"], world["profile"], md, plan=world["plan"])
        assert not rendered, rendered[:5]
    positive("WT10", "the clean teaching-format week validates against the teaching pair (a plan with "
                     "no projection and no allocation, and the bound page) and its composition passes "
                     "the rendered check", _clean)

    def _order_and_labels():
        _need_format()
        md = _md(world)
        seq = doc_check.teaching_heading_sequence(world["doc"], world["profile"])
        printed = [ln for ln in md.split("\n") if re.match(r"^#{1,2} ", ln) and
                   not ln.startswith("# Week ")]
        assert printed == seq, "the printed headings %r are not the format's order %r" % (
            printed[:8], seq[:8])
        overview = md.split("\n---\n", 1)[0]
        got = [ln[3:] for ln in overview.split("\n") if ln.startswith("## ")]
        assert got == ["Week map", "This week", "Learning objectives", "The example the week shares",
                       "Materials and preparation", "Access preparation", "Homework questions"], got
        objectives = [c["text"] for c in tfmt.objective_claims(world["doc"])]
        heads = [ln[2:] for ln in md.split("\n") if ln.startswith("# Objective ")]
        assert heads == ["Objective %d: %s" % (i, t) for i, t in enumerate(objectives, 1)], heads
        listed = re.findall(r"^\d\. (.+)$", overview, re.M)
        assert listed == objectives, "the numbered list %r is not the objectives %r" % (listed, objectives)
        for i in range(1, len(objectives) + 1):
            section = md.split("\n# Objective %d: " % i, 1)[1].split("\n# ", 1)[0]
            parts = [ln[3:] for ln in section.split("\n") if ln.startswith("## ")]
            assert parts == ["What students should leave with", "Warm-up", "Lecture",
                             "Worked examples", "Likely confusions and what to say",
                             "Quick check (not graded)", "Notes"], "objective %d's parts are %r" % (
                                 i, parts)
        for old in MEETING_PAGE_LABELS:
            assert ("## %s\n" % old) not in md, "a meeting-page or graded-work section %r prints" % old
        for label in ("Monday", "Wednesday", "Friday"):
            assert ("\n# %s\n" % label) not in md, "a meeting section %r prints" % label
    positive("WT11", "section order and labels: the overview prints the week map, This week, the "
                     "numbered learning objectives, the shared example, materials, access, and homework "
                     "questions (no choices list, since the week has no open question the format "
                     "uses); then one section per objective, headed with its number and its exact "
                     "words, in the list's order, each with what students should leave with, warm-up, "
                     "lecture, worked examples, confusions, quick check, and notes; and no meeting "
                     "section, meeting-page section, or graded-work section prints", _order_and_labels)
    _document_negatives(world)
    _graded_work_cases(world)
    _neutrality_cases(world)
    _gathered_and_caution(world)
    _layout_css(world)
    _worked_example_cases(world)
    _quick_check_cases(world)
    _extra_problem_cases(world)
    _variety_cases(world)


def _document_negatives(world):
    def meeting_role(d):
        d["roles"].append({"role_id": "meeting_today", "scope": "monday", "status": "satisfied",
                           "claims": [{"claim_id": "td-x", "register": "guide_suggestion",
                                       "drafted": True, "presentation": "body",
                                       "text": "Students leave able to compare two groups."}]})

    def extra_section(d):
        d["objective_scopes"].append({"scope_id": "o4", "order_index": 4, "objective_claim": "lg-9"})

    def dropped_section(d):
        d["objective_scopes"] = d["objective_scopes"][:2]
        d["roles"] = [r for r in d["roles"] if r["scope"] != "o3"]
        d["worked_examples"] = [e for e in d["worked_examples"] if e["objective_scope"] != "o3"]
        d["quick_checks"] = [q for q in d["quick_checks"] if q["objective_scope"] != "o3"]
        for p in d["extra_problems"]:
            if isinstance(p["objectives"], list):
                p["objectives"] = [s for s in p["objectives"] if s != "o3"] or ["o1"]
        d["visuals"] = [v for v in d["visuals"] if v["placement"]["scope"] != "o3"]

    def swapped(d):
        d["objective_scopes"][0]["objective_claim"] = "lg-2"
        d["objective_scopes"][1]["objective_claim"] = "lg-1"

    def bare_misreading(d):
        _role(d, "objective_confusions", "o3")["claims"].append(
            {"claim_id": "cf-3-page", "register": "derived", "presentation": "body",
             "source_ref": "public_course:public_course/week05-comparing-groups.md",
             "text": "Treating overlap as proof of no difference."})

    cases = [
        ("WT12", "a meeting section in a teaching-format record", meeting_role,
         "which the pinned profile does not declare"),
        ("WT13", "a required objective section missing at one objective",
         lambda d: d["roles"].remove(_role(d, "objective_lecture", "o2")),
         "required role objective_lecture is missing at scope o2"),
        ("WT14", "a section with no learning objective behind it", extra_section,
         "SECTION WITHOUT AN OBJECTIVE"),
        ("WT15", "a learning objective with no section", dropped_section,
         "OBJECTIVE WITHOUT A SECTION"),
        ("WT16", "objective sections out of the list's order", swapped,
         "not in the order the learning objectives are listed"),
        ("WT17", "a likely confusion with no student statement",
         lambda d: _claim(d, "cf-1-count").pop("student_says"), "carries no student_says"),
        ("WT18", "a page's misreading printed as a bare fragment among the confusions",
         bare_misreading, "which role objective_confusions does not admit"),
        ("WT19", "a board text on a role that does not admit one",
         lambda d: _claim(d, "hw-week").update({"board": "Questions first."}),
         "which role homework_questions does not admit"),
        ("WT20", "a per-claim cue on a drafted claim",
         lambda d: _claim(d, "wu-1-listen").update(
             {"point_of_use_cue": "Draft - check the numbers before class."}),
         "prints no cue after a drafted claim"),
        ("WT21", "assessment content in the homework questions",
         lambda d: _claim(d, "hw-week").update(
             {"text": "Go over the answer key for last week's homework before taking questions."}),
         "ASSESSMENT CONTENT"),
        ("WT22", "an open question bound to one meeting",
         lambda d: d["open_questions"].append(
             {"question_id": "q-class-time", "control_ref": "class_time_stance",
              "question": "Should class time re-narrate the week's page, or work past it?",
              "status": "open", "meeting_scope": "monday"}),
         "a question about one meeting has no place in it"),
        ("WT23", "an open question on a meeting-scoped control",
         lambda d: d["open_questions"].append(
             {"question_id": "q-focus", "control_ref": "meeting_emphasis",
              "question": "What is the one thing this week must leave students able to do?",
              "status": "open"}), "raises the meeting-scoped control"),
        ("WT24", "a standing section with no content",
         lambda d: _role(d, "objective_warm_up", "o2").update({"claims": []}),
         "is satisfied with no claim"),
        ("WT25", "an objective with no worked example",
         lambda d: d.update({"worked_examples": [
             dict(e, order_index=i + 1) for i, e in enumerate(
                 [e for e in d["worked_examples"] if e["objective_scope"] != "o3"])]}),
         "WORKED EXAMPLE MISSING"),
        ("WT26", "an objective with three worked examples",
         lambda d: d["worked_examples"].insert(2, dict(copy.deepcopy(_example(d, "e2")),
                                                       example_id="e9"))
         or [e.update({"order_index": i + 1}) for i, e in enumerate(d["worked_examples"])],
         "bounds an objective at 2"),
    ]
    for case_id, name, mutate, needle in cases:
        negative(case_id, "the teaching-format document refuses %s" % name, needle,
                 _refuses(world, mutate, needle))

    def _first_format_unchanged():
        profile = profile_check.load_canonical()
        print_profile = print_check.load_canonical()
        doc = wig.synthetic_clean_document()
        doc["objective_scopes"] = copy.deepcopy(world["doc"]["objective_scopes"])
        doc["quick_checks"] = copy.deepcopy(world["doc"]["quick_checks"])
        plan = wig.synthetic_clean_plan_for_document()
        view = dict(plan)
        view["_expected_digest"] = wig.plan_digest(plan)
        problems = doc_check.validate_record(
            doc, profile, print_profile=print_profile, plan=view,
            projection=wig.synthetic_clean_projection_for_document(), person_tokens=PERSONS)
        for key in ("objective_scopes", "quick_checks"):
            assert any("carries unknown field %r" % key in p for p in problems), (key, problems[:3])
    positive("WT27", "a first-format record under the first-format pair still refuses the teaching "
                     "format's blocks as unknown fields — the second format enters only through the "
                     "pinned profile's declaration", _first_format_unchanged)

    def _mismatched(profile_kind):
        def run():
            _need_format()
            if profile_kind == "content":
                problems = _validate(world, print_profile=print_check.load_canonical())
            else:
                problems = _validate(world, profile=profile_check.load_canonical())
            assert any("MISMATCHED PAIR" in p for p in problems), problems[:3]
        return run
    positive("WT28", "the teaching content profile under the first print profile refuses as a "
                      "mismatched pair", _mismatched("content"))
    positive("WT29", "the first content profile under the flowing print profile refuses as a "
                      "mismatched pair", _mismatched("print"))


def _graded_work_cases(world):
    def _none():
        _need_format()
        doc = world["doc"]
        for key in ("meeting_time_plans", "assessment_workload", "assessment_refs"):
            assert key not in doc, key
        assert world["plan"]["sources"]["assessment_projection"]["status"] == "not_applicable"
        assert plan_check.TIMING_REQUEST_KEY not in world["plan"]
        md, html = _md(world), _html(world)
        for label in ("Time set aside for graded work", "Graded work not scheduled into class time",
                      "Graded work this week", "Exit ticket or quiz", "Plan for the class"):
            assert label not in md and label not in html, label
        assert not doc_check.flow_timing_verdicts(doc, world["profile"]), \
            "a displayed-pacing verdict was derived for a guide with no time plan"
        quick = md.split("## Quick check (not graded)\n", 1)[1].split("\n## ", 1)[0]
        assert "exit ticket" not in quick.lower(), "a quick check repeats the statement"
        week_map = md.split("\n## Week map\n", 1)[1].split("\n## ", 1)[0]
        assert "a quick check is not an exit ticket, and nothing is handed in or graded" in \
            " ".join(week_map.split())
    positive("WT30", "graded work leaves the format: the plan binds no projection and no allocation, "
                     "the record carries no time-plan, workload, or assessment-reference block, the "
                     "composed guide prints no graded-work, time-set-aside, workload, exit-ticket, or "
                     "plan section and derives no pacing verdict, and each quick check is labeled as "
                     "not graded, with the week map saying once that a quick check is not an exit "
                     "ticket", _none)
    time_plans = [{"scope_id": "monday", "meeting_minutes": 50,
                   "allocations": [{"assessment_ref": "exit-tickets-w05-mon",
                                    "public_label": "Exit ticket", "family": "exit_ticket",
                                    "planned_duration_minutes": 10, "sitting_minutes": 10,
                                    "transition_minutes": 2}],
                   "allocated_minutes": 12, "remaining_minutes": 38}]
    workload = [{"assessment_ref": "homework-w05-fri", "public_label": "Homework set 5",
                 "family": "homework", "setting": "out_of_class", "planned_duration_minutes": 80,
                 "meeting_hint": "friday"}]
    for case_id, name, key, value in (
            ("WT31", "a time-plan block", plan_check.TIMING_DERIVED_KEY, time_plans),
            ("WT32", "a graded-workload block", plan_check.WORKLOAD_DERIVED_KEY, workload),
            ("WT33", "assessment references", "assessment_refs", ["exit-tickets-w05-mon"])):
        negative(case_id, "a teaching-format record carrying %s refuses as graded work" % name,
                 "GRADED WORK", _refuses(world, lambda d, k=key, v=value: d.update(
                     {k: copy.deepcopy(v)}), "GRADED WORK"))


def _neutrality_cases(world):
    def _neutral():
        _need_format()
        md, html = _md(world), _html(world)
        for text, what, cut in ((md, "Markdown", "\n# Extra problems"),
                                (re.sub(r"<style>.*?</style>", "", html, flags=re.S), "HTML",
                                 '<section class="xp"')):
            assert not tfmt.DAY_NAME_RX.search(text), "%s names a day: %r" % (
                what, tfmt.DAY_NAME_RX.search(text).group(0))
            assert not tfmt.SECTION_PATTERN_RX.search(text), what
            assert not tfmt.CLOCK_TIME_RX.search(text), "%s carries a clock time" % what
            head, tail = text.split(cut, 1)
            assert not tfmt.TIME_UNIT_RX.search(head), "%s carries a minute or hour figure: %r" % (
                what, tfmt.TIME_UNIT_RX.search(head).group(0))
            # (corrective 002) in the extra problems, a minute or hour word is only ever a problem's
            # own data: the real-data problem measures sleep in hours
            data_words = " ".join(" ".join(tfmt.problem_texts(p)) for p in world["doc"]["extra_problems"]
                                  ).lower()
            for m in tfmt.TIME_UNIT_RX.finditer(tail):
                assert m.group(0).lower() in data_words, (what, m.group(0))
            for m in world["plan"]["meeting_instances"]:
                assert m["time"] not in text, (what, m["time"])
            assert "%s-%s" % (world["doc"]["course"]["label"], world["doc"]["course"]["offering"]) \
                not in text, "%s names the section" % what
        identity = md.split("\n")[2]
        assert identity == ("*STAT 20100 · Foundations of Statistical Reasoning · Fall 2099 · "
                            "September 21, 2099 to September 25, 2099*"), identity
        assert md.startswith("# Week 5 Instructor Guide - Comparing two groups\n")
        assert '<p class="sub">Foundations of Statistical Reasoning &#183; Fall 2099 &#183; ' \
               'September 21, 2099 to September 25, 2099</p>' in html
        assert "STAT 20100 &#183; Fall 2099 &#183; Week 5" in html
        assert "<title>Week 5 Instructor Guide - Comparing two groups - STAT 20100</title>" in html
    positive("WT34", "one guide for every section: the composed Markdown and HTML carry no day name, "
                     "meeting-pattern code, clock time, or meeting length, no minute or hour figure "
                     "outside an extra problem's own data, and no meeting time or section label from "
                     "the plan; the one identity line names the course, its title, the term, the "
                     "week, its theme, and the week's date range", _neutral)
    cases = [
        ("WT35", "a day of the week in the lecture",
         lambda d: _claim(d, "lc-1-rules").update(
             {"text": "On Monday, explain each rule with a quick example."}), "a day of the week"),
        ("WT36", "a clock time in a warm-up",
         lambda d: _claim(d, "wu-2-listen").update(
             {"text": "Take two or three answers before 9:30, and listen for spread."}),
         "clock time"),
        ("WT37", "class minutes in the lecture",
         lambda d: _claim(d, "lc-2-shape").update(
             {"text": "Spend ten minutes on which summary to report for each shape of data."}),
         "class time in minutes or hours"),
        ("WT38", "an hour phrase in a confusion's reply",
         lambda d: _claim(d, "cf-3-overlap").update(
             {"text": "Overlap is not proof of no difference; settle it by the end of the hour."}),
         "class time in minutes or hours"),
        ("WT39", "a day of the week in an extra problem",
         lambda d: _problem(d, "x3").update(
             {"title": "Rainfall on Saturdays in two towns"}), "a day of the week"),
        ("WT40", "a meeting-pattern code in the week's overview",
         lambda d: _claim(d, "arc-build").update(
             {"text": "In the MWF section this builds on last week's summaries of a single group."}),
         "a meeting pattern"),
    ]
    for case_id, name, mutate, needle in cases:
        negative(case_id, "the teaching-format document refuses %s" % name, needle,
                 _refuses(world, mutate, needle))

    def _data_minutes():
        _need_format()
        doc = copy.deepcopy(world["doc"])
        doc["extra_problems"].append({
            "problem_id": "x9", "order_index": 9, "title": "Two bus routes",
            "setting": "Commute times on two bus routes", "task_type": "compute", "level": "quick",
            "objectives": "any",
            "prompt": "Route J's riders report commutes of 22, 26, 31, 35, and 41 minutes; Route K's "
                      "report 18, 24, 29, 47, and 52 minutes. Find each route's median and range.",
            "walkthrough": "Route J: the median is 31 minutes and the range is 41 - 22 = 19 minutes. "
                           "Route K: the median is 29 minutes and the range is 52 - 18 = 34 minutes.",
            "wrong_turn": "Comparing the longest commutes instead of the middles and the spreads.",
            "origin": "Authored for this guide. Not an assessment item, and not derived from one.",
            "arithmetic_evidence": [{"expression": "41-22", "equals": 19},
                                    {"expression": "52-18", "equals": 34}]})
        problems = _validate(world, doc=doc)
        assert not problems, problems[:3]
        lecture = copy.deepcopy(doc)
        _claim(lecture, "lc-2-shape")["text"] = "Commutes of 22 and 41 minutes make a range of 19 minutes."
        assert any("class time in minutes or hours" in p for p in _validate(world, doc=lecture))
    positive("WT41", "minutes as the unit of a problem's own data pass in an extra problem, and the "
                     "same words refuse in the lecture's teaching prose", _data_minutes)


def _gathered_and_caution(world):
    def _gathered():
        _need_format()
        md = _md(world)
        label = world["profile"]["teaching_format"]["gathered_questions_label"]
        lead = " ".join(world["profile"]["presentation"]["unresolved_question_lead"].split())
        # (corrective 002) the demonstration week raises no open question the format uses, so the
        # choices list does not print, and a list printed with no question behind it refuses
        assert world["doc"]["open_questions"] == []
        assert "## %s" % label not in md and lead not in " ".join(md.split()), \
            "a choices list printed with no open question the format uses"
        assert not doc_check.validate_rendered(world["doc"], world["profile"], md, plan=world["plan"])
        listed = md.replace("\n---\n", "\n## %s\n\n%s\n\n- Which display should the week lean on?\n\n"
                                       "---\n" % (label, lead), 1)
        assert any("with no open question behind it" in p for p in doc_check.validate_rendered(
            world["doc"], world["profile"], listed, plan=world["plan"])), "an empty list was admitted"
        # a profile whose overview READS a week-level control prints its open question once, in the
        # one gathered list on the overview, under the profile's lead and with no meeting label
        profile = copy.deepcopy(world["profile"])
        profile["teaching_controls"].append({"control_id": "week_focus", "selection_scope": "term",
                                             "option_set": ["displays_first", "summaries_first"],
                                             "gloss": "which part of the week to lean on"})
        arc = next(r for r in profile["roles"] if r["role_id"] == "week_arc")
        arc.update({"contributing_registers": ["derived", "selected", "guide_suggestion"],
                    "allowed_controls": ["week_focus"]})
        assert not profile_check.validate_record(profile), profile_check.validate_record(profile)[:2]
        doc = copy.deepcopy(world["doc"])
        doc["open_questions"] = [{"question_id": "q-focus", "control_ref": "week_focus",
                                  "question": "Which part of the week should get the most room?",
                                  "status": "open"}]
        view = dict(world["plan"])
        view["_expected_digest"] = wig.plan_digest(world["plan"])
        assert not doc_check.validate_record(doc, profile, print_profile=world["print_profile"],
                                             plan=view, person_tokens=PERSONS,
                                             public_texts=world["public"])
        md2 = wig.compose_markdown(doc, profile, plan=world["plan"])
        question = doc["open_questions"][0]["question"]
        assert md2.count("## %s\n" % label) == 1 and md2.count(question) == 1
        assert md2.index(question) < md2.index("\n# Objective 1: ") and ("- %s\n" % question) in md2
        assert md2.count(lead) == 1
        assert not doc_check.validate_rendered(doc, profile, md2, plan=world["plan"])
        moved = md2.replace("- %s\n" % question, "").replace(
            "\n# Objective 2: ", "\n%s\n\n# Objective 2: " % question, 1)
        assert any("inside an objective's section" in p for p in doc_check.validate_rendered(
            doc, profile, moved, plan=world["plan"])), "a moved question was admitted"
        dropped = md2.replace("- %s\n" % question, "")
        assert any("appears 0 time" in p for p in doc_check.validate_rendered(
            doc, profile, dropped, plan=world["plan"])), "a dropped question passed"
    positive("WT42", "the choices list prints only when the week has open questions the format uses: "
                     "the demonstration week has none, so no list prints and a list printed with "
                     "nothing behind it refuses; under a profile whose overview reads a week-level "
                     "control, its open question prints once in the one gathered list on the "
                     "overview, under the profile's lead, and a question moved into an objective's "
                     "section or dropped refuses", _gathered)

    def _caution():
        _need_format()
        md = _md(world)
        banner = " ".join(world["profile"]["presentation"]["status_banner"].split())
        joined = " ".join(md.split())
        assert joined.count(banner) == 1 and joined.index(banner) < joined.index("## ")
        assert md.lower().count("check the numbers before class") == 1
        assert doc_check.FIRST_FORMAT_CUE_LITERAL not in md
        with_cue = md.replace("## Lecture\n", "## Lecture\n\n*Draft - check the numbers before "
                                              "class.*\n", 1)
        assert doc_check.validate_rendered(world["doc"], world["profile"], with_cue,
                                           plan=world["plan"]), "a per-claim cue line was admitted"
        no_line = md.replace("**%s**" % banner, "")
        assert any("review line" in p for p in doc_check.validate_rendered(
            world["doc"], world["profile"], no_line, plan=world["plan"])), "a missing review line passed"
        assert "unreviewed" in banner.lower() and "check the numbers" in banner.lower()
    positive("WT43", "one review line at the top says drafted material is unreviewed and carries the "
                     "check-the-numbers caution once; no per-claim cue prints, and a cue line or a "
                     "missing review line refuses", _caution)


def _layout_css(world):
    def _css():
        _need_format()
        html = _html(world)
        css = html.split("<style>", 1)[1].split("</style>", 1)[0]
        assert "column-count" not in css, "the teaching layout carries columns"
        # (corrective 002) the objectives follow the overview directly: only the extra problems
        # begin a page; the week map and each solution with its wrong turn stay together
        assert ".xp{break-before:page;page-break-before:always}" in css
        assert ".objs" not in css, "the objectives' block carries a rule of its own (a forced page)"
        assert ".obj{margin-top:" in css and ".obj{break-before" not in css, \
            "an objective's section is forced onto a new page"
        assert css.count("break-before:page") == 1, "a page is forced somewhere besides the problems"
        assert ".wmap{break-inside:avoid;page-break-inside:avoid}" in css
        assert ".sol{break-inside:avoid;page-break-inside:avoid}" in css
        assert ".notes,.ex table,.prob table{break-inside:avoid;page-break-inside:avoid}" in css
        assert ".ex-head + table,.prob-head + table{break-before:avoid;page-break-before:avoid}" in css
        assert "break-before:avoid;page-break-before:avoid}" in css.split(".foot{", 1)[1].split("}")[0] + "}"
        assert "break-after:page" not in css, "a break is declared after a section"
        assert "white-space:normal;overflow-wrap:break-word" in css
        for rule in re.findall(r"[^}]*\{[^}]*white-space:nowrap[^}]*\}", css):
            assert "td" not in rule.split("{")[0] and "th" not in rule.split("{")[0], \
                "a table cell is held to one line: %s" % rule.strip()
        body = re.search(r"\nbody\{[^}]*\}", css).group(0)
        assert "font-size:11.00pt" in body and "line-height:1.38" in body, body
        assert "@page{size:letter; margin:0.60in 0.75in;}" in css
        n = len(world["doc"]["objective_scopes"])
        assert html.count('<section class="obj">') == n and html.count('<section class="objs">') == 1
        assert html.count('<section class="ov">') == 1 and html.count('<section class="xp"') == 1
        assert html.count('<section class="mtg">') == 0
        assert html.index('<section class="ov">') < html.index('<section class="objs">') < \
            html.index('<section class="xp"')
        for needle in ("http://", "https://", "<script", "@import", "url("):
            assert needle not in html.lower(), needle
        assert ".ex-head,.prob-head,.keep,.part,.qc{break-inside:avoid;page-break-inside:avoid}" in css
        assert ".intro{break-after:avoid;page-break-after:avoid}" in css
        examples = world["doc"].get("worked_examples") or []
        boards = [c for r in world["doc"]["roles"] for c in r.get("claims") or [] if c.get("board")]
        assert html.count('<div class="ex-head">\n<h3>Example ') == len(examples) > 0
        assert html.count('<div class="prob-head">\n<h3>') == len(world["doc"].get("extra_problems") or [])
        assert html.count('<div class="keep">') == len(boards) > 0
        assert html.count('<div class="part"><p><b>') == 3 * len(examples)
        assert html.count('<div class="blk qc">') == n
        assert html.count('<div class="blk wmap">') == 1 and html.count('<div class="blk take">') == n
        assert html.count('<div class="sol">') == len(world["doc"].get("extra_problems") or [])
        assert html.count('<div class="pgid">') == 2, "only the overview and the extra problems open a page"
        assert ("table.anat:not(:has(tr.casemark)) thead th:last-child,\n"
                "table.anat:not(:has(tr.casemark)) td.tagcol{display:none}") in css
        first = wig.compose_html(wig.synthetic_clean_document(), profile_check.load_canonical(),
                                 print_check.load_canonical(),
                                 plan=wig.synthetic_clean_plan_for_document())
        assert ".pg + .pg{break-before:page" in first and ".cols{column-count:2;" in first
        assert ".objs" not in first and ":has(" not in first
    positive("WT44", "the flowing-layout CSS: one column; since corrective 002 the objectives' sections "
                     "follow the overview with no forced page, so the one page break is BEFORE the "
                     "extra problems and none is declared after a block; the week map, each takeaways "
                     "box, and each solution with its wrong turn kept on one page and the footer kept "
                     "with what precedes it; table cells that wrap; an 11 pt body at the declared line "
                     "height and margins; one section per objective and none per meeting; strips only "
                     "on the overview and the extra problems; no external dependency; example, "
                     "problem, board, part, and quick-check blocks kept on one page; an empty tag "
                     "column not printed; the first format's stylesheet keeps its page-per-section and "
                     "two-column rules and gains none of these", _css)


def _worked_example_cases(world):
    def _renders():
        _need_format()
        md = _md(world)
        o2 = md.split("\n# Objective 2: ", 1)[1].split("\n# Objective 3: ", 1)[0]
        assert "### Example 2: Which display hides the gap?" in o2
        assert "| Tray | Minimum | Lower quartile | Median | Upper quartile | Maximum |" in o2
        assert "**Step 3. Picture the boxplot of Tray A.**" in o2
        for label in ("**Answer.**", "**Point to emphasize.**", "**Common error.**",
                      "Write the problem on the board:"):
            assert label in o2, label
        assert "> A gardener measured ten seedlings" in o2
        o1 = md.split("\n# Objective 1: ", 1)[1].split("\n# Objective 2: ", 1)[0]
        assert "### Example 1: Two bakeries on one scale" in o1 and "### Example 2: Count or proportion?" in o1
    positive("WT45", "a worked example renders structured inside its objective's section: title, "
                     "the statement as written on the board, its small table, numbered steps with "
                     "every number, the answer, the point to emphasize, and the common error", _renders)
    cases = [
        ("WT46", "arithmetic evidence that does not recompute",
         lambda d: _example(d, "e3")["arithmetic_evidence"].append(
             {"expression": "5130/10", "equals": 512}), "it does not"),
        ("WT47", "numbers with no arithmetic evidence",
         lambda d: _example(d, "e5").pop("arithmetic_evidence"), "carries numbers and no arithmetic"),
        ("WT48", "a declared result the printed text never states",
         lambda d: _example(d, "e1")["arithmetic_evidence"].append(
             {"expression": "540-450", "equals": 90}), "never states"),
        ("WT49", "a worked example with no steps",
         lambda d: _example(d, "e2").update({"steps": []}), "steps must hold"),
        ("WT50", "a worked example missing its common error",
         lambda d: _example(d, "e2").pop("common_error"), "missing required field common_error"),
        ("WT51", "an unknown worked-example field",
         lambda d: _example(d, "e2").update({"hint": "Use the table."}), "carries unknown field"),
        ("WT52", "a table row wider than its header",
         lambda d: _example(d, "e4")["table"]["rows"][0].append("17"),
         "does not match the header width"),
        ("WT53", "a worked example bound to a meeting instead of an objective",
         lambda d: _example(d, "e6").update({"objective_scope": "friday"}),
         "which the record's learning objectives do not declare"),
    ]
    for case_id, name, mutate, needle in cases:
        negative(case_id, "a worked example refuses %s" % name, needle, _refuses(world, mutate, needle))


def _quick_check_cases(world):
    def _renders():
        _need_format()
        md = _md(world)
        for i, q in enumerate(world["doc"]["quick_checks"], 1):
            section = md.split("\n# Objective %d: " % i, 1)[1].split("\n# ", 1)[0]
            check = section.split("## Quick check (not graded)\n", 1)[1].split("\n## ", 1)[0]
            assert "exit ticket" not in check.lower(), "a quick check carries its own lead-in again"
            assert "> %s" % " ".join(q["question"].split()) in check
            assert "**Expected answer.** %s" % " ".join(q["expected_answer"].split()) in check
        assert md.count("## Quick check (not graded)") == len(world["doc"]["objective_scopes"])
    positive("WT54", "one quick check renders in each objective's section, under a label that says it "
                     "is not graded and (since corrective 002) no lead-in of its own, with its question "
                     "and its expected answer", _renders)
    cases = [
        ("WT55", "an objective with no quick check",
         lambda d: d["quick_checks"].remove(_check(d, "o2")), "QUICK CHECK MISSING"),
        ("WT56", "two quick checks at one objective",
         lambda d: d["quick_checks"].insert(1, copy.deepcopy(_check(d, "o1"))),
         "carries 2 quick checks"),
        ("WT57", "a quick check with no expected answer",
         lambda d: _check(d, "o1").pop("expected_answer"), "missing required field expected_answer"),
        ("WT58", "a quick check worded as graded work",
         lambda d: _check(d, "o1").update(
             {"question": "Collect this as an exit ticket: what would you change before comparing "
                          "the gardens?"}), "GRADED WORK"),
        ("WT59", "a quick check whose arithmetic does not recompute",
         lambda d: _check(d, "o3")["arithmetic_evidence"].append(
             {"expression": "502-498", "equals": 5}), "it does not"),
        ("WT60", "a quick check carrying numbers and no arithmetic evidence",
         lambda d: _check(d, "o3").pop("arithmetic_evidence"), "carries numbers and no arithmetic"),
        ("WT61", "an unknown quick-check field",
         lambda d: _check(d, "o2").update({"points": 2}), "carries unknown field"),
    ]
    for case_id, name, mutate, needle in cases:
        negative(case_id, "a quick check refuses %s" % name, needle, _refuses(world, mutate, needle))


def _extra_problem_cases(world):
    def _renders():
        _need_format()
        md = _md(world)
        xp = md.split("\n# Extra problems - not assigned or graded\n", 1)[1]
        assert "| # | Setting | Task | Level | Objective |" in xp
        assert "| X4 | Used bike prices at two shops | Construct | Harder | 2 |" in xp
        assert "| X6 | Comparing two running-shoe brands | Design | Stretch | 1 and 3 |" in xp
        assert "| X7 | Heights of two basketball teams | Explain | Quick | Any |" in xp
        assert "### X4. Boxplots for two bike shops\n\n*Objective 2 · Construct · Harder*" in xp
        assert "*Objectives 1 and 3 · Design · Stretch*" in xp and "*Any objective · Explain · Quick*" in xp
        assert "| Shop R | 120, 135, 150, 150, 165, 180, 190, 210, 260 |" in xp
        assert "**Solution.**" in xp and "**Common wrong turn.**" in xp
        assert md.index("\n# Objective 3: ") < md.index("\n# Extra problems")
    positive("WT62", "the extra problems follow the objectives' sections: the derived chooser shows "
                     "id, setting, task, level, and the objective each practices (or any); each card "
                     "names its objective, task, and level and prints its problem, its small table, a "
                     "full solution, and the common wrong turn", _renders)
    cases = [
        ("WT63", "the first format's per-meeting field", lambda d: _problem(d, "x1").update(
            {"applicability": {"status": "meeting", "scope_ids": ["monday"]}}),
         "carries unknown field 'applicability'"),
        ("WT64", "a problem with no setting", lambda d: _problem(d, "x2").pop("setting"),
         "missing required field setting"),
        ("WT65", "a task type outside the closed set", lambda d: _problem(d, "x3").update(
            {"task_type": "memorize"}), "task_type 'memorize' is outside"),
        ("WT66", "a level outside the closed set", lambda d: _problem(d, "x3").update(
            {"level": "easy"}), "level 'easy' is outside"),
        ("WT67", "an objective tag naming an objective the guide does not declare",
         lambda d: _problem(d, "x5").update({"objectives": ["o3", "o7"]}),
         "which this guide's learning objectives do not declare"),
        ("WT68", "an empty objective tag", lambda d: _problem(d, "x5").update({"objectives": []}),
         "must name the learning objectives it practices"),
        ("WT69", "a solution with numbers and no arithmetic evidence",
         lambda d: _problem(d, "x5").pop("arithmetic_evidence"), "arithmetic evidence is required"),
        ("WT70", "a declared result the solution never states",
         lambda d: _problem(d, "x7")["arithmetic_evidence"].append(
             {"expression": "196+191", "equals": 387}), "never states"),
        ("WT71", "a learning objective no extra problem practices",
         lambda d: [p.update({"objectives": "any"}) for p in d["extra_problems"]
                    if isinstance(p["objectives"], list) and "o3" in p["objectives"]],
         "PROBLEM FLOOR: learning objective 'o3'"),
        ("WT72", "fewer than six extra problems in all",
         lambda d: d.update({"extra_problems": [dict(p, order_index=i + 1) for i, p in enumerate(
             [p for p in d["extra_problems"] if p["problem_id"] not in ("x2", "x4", "x8")])]}),
         "PROBLEM FLOOR: the week carries 5"),
        ("WT73", "an origin other than the exact literal", lambda d: _problem(d, "x1").update(
            {"origin": "Adapted for this guide."}), "origin is not the exact origin literal"),
    ]
    for case_id, name, mutate, needle in cases:
        negative(case_id, "an extra problem refuses %s" % name, needle, _refuses(world, mutate, needle))


def _variety_cases(world):
    def _settings_pass():
        _need_format()
        assert not tfmt.setting_problems(world["doc"]["extra_problems"], world["doc"]["worked_examples"])
    positive("WT74", "variety, settings: every extra problem's setting differs from every other's and "
                     "from every worked example's (a structural check)", _settings_pass)
    negative("WT75", "variety, settings: two extra problems in one setting refuse (case and "
                      "punctuation ignored)", "REPEATED SETTING",
             _refuses(world, lambda d: _problem(d, "x5").update(
                 {"setting": "MONTHLY rainfall, in two towns!"}) or _problem(d, "x3").update(
                 {"setting": "Monthly rainfall in two towns"}) or _problem(d, "x5").update(
                 {"setting": "monthly rainfall in two towns"}), "REPEATED SETTING"))
    negative("WT76", "variety, settings: an extra problem in a worked example's setting refuses",
             "REPEATED SETTING", _refuses(world, lambda d: _problem(d, "x2").update(
                 {"setting": "Two after-school clubs"}), "REPEATED SETTING"))

    def _types_pass():
        _need_format()
        assert not tfmt.task_type_problems(world["doc"]["extra_problems"], 3, 0.5)
        assert not tfmt.task_type_problems(
            [{"task_type": t} for t in ("compute", "compute", "classify", "explain")], 3, 0.5), \
            "exactly half of one type must pass"
    positive("WT77", "variety, task types: the week uses at least three types with none over half, "
                     "and exactly half passes (a structural check)", _types_pass)

    def _two_types(d):
        for p in d["extra_problems"]:
            p["task_type"] = "compute" if p["problem_id"] in ("x1", "x2", "x3", "x4") else "explain"
    negative("WT78", "variety, task types: two types for the week refuse", "TOO FEW TASK TYPES",
             _refuses(world, _two_types, "TOO FEW TASK TYPES"))

    def _dominant(d):
        for p in d["extra_problems"]:
            if p["problem_id"] in ("x1", "x2", "x3", "x4"):
                p["task_type"] = "interpret"
    negative("WT79", "variety, task types: one type covering five of eight refuses",
             "ONE TASK TYPE DOMINATES", _refuses(world, _dominant, "ONE TASK TYPE DOMINATES"))

    def _reuse_pass():
        _need_format()
        assert not tfmt.number_reuse_problems(
            world["doc"]["extra_problems"],
            [("worked example %s" % e["example_id"], tfmt.example_texts(e))
             for e in world["doc"]["worked_examples"]] + [("page", list(world["public"].values()))])
        tok = dict((t, v) for t, v in tfmt.number_tokens("2, 5, 10, 20, 100, 300, 5,000, 0.5, 0.05"))
        assert not any(tfmt.is_distinctive(t, v) for t, v in tok.items()), \
            "a small integer or a round figure counted toward reuse"
        assert all(tfmt.is_distinctive(t, v) for t, v in
                   tfmt.number_tokens("18, 52, 68, 0.25, 1995, 44.95, 12, 130")), \
            "a distinctive number was ignored"
        same = tfmt.distinctive_numbers(["0.25 and 1,250"]) == tfmt.distinctive_numbers([".25 and 1250"])
        assert same, "0.25/.25 or 1,250/1250 were not read as the same numbers"
        assert not tfmt.number_tokens("X1, e2, 3rd, v1.2"), "a number glued to letters was read"
        two = [{"problem_id": "x9", "prompt": "Loaves of 510 and 540 grams, and a third of 600."}]
        assert not tfmt.number_reuse_problems(two, [("e1", tfmt.example_texts(
            world["doc"]["worked_examples"][0]))]), "two shared distinctive numbers refused"
        rounded = [{"problem_id": "x9", "prompt": "A sample of 100 with 20 in one group, 300 in "
                                                   "another, 5 and 10 left over, and 525 measured."}]
        assert not tfmt.number_reuse_problems(rounded, [("e1", tfmt.example_texts(
            world["doc"]["worked_examples"][0]) + ["100, 20, 300, 5, 10"])]), \
            "round figures and small integers counted toward reuse"
    positive("WT80", "variety, number reuse: the week's problems use data of their own; the rule "
                     "ignores whole numbers up to 10 and one-significant-digit figures, reads 0.25 "
                     "as .25 and 1,250 as 1250, never reads digits glued to letters, and admits two "
                     "shared distinctive numbers (a structural check)", _reuse_pass)
    negative("WT81", "variety, number reuse: three shared distinctive numbers with a worked "
                      "example refuse", "NUMBER REUSE",
             _refuses(world, lambda d: _problem(d, "x5").update(
                 {"prompt": "Seedlings of 14, 15, and 16 cm in one tray; compare them with another "
                            "tray."}), "with worked example e4"))
    # (corrective 003: the numbers are Town Q's three wet months in X3's re-authored rainfall, so the
    # case still measures an extra problem against the shared example)
    negative("WT82", "variety, number reuse: three shared distinctive numbers with the shared "
                      "example refuse", "NUMBER REUSE",
             _refuses(world, lambda d: d["roles"].__setitem__(
                 next(i for i, r in enumerate(d["roles"]) if r["role_id"] == "shared_example"),
                 dict(_role(d, "shared_example", "guide"), claims=[dict(
                     _claim(d, "sx-bakeries"), text="An invented pair of clubs with 96, 118, and "
                                                    "141 members.")])), "with the shared example"))

    def _page(d):
        _problem(d, "x2")["prompt"] = ("A table lists 41, 87, and 63 for three groups. Critique a "
                                       "flyer that compares them.")
        _problem(d, "x2")["walkthrough"] = ("The three groups total 41 + 87 + 63 = 191, and the "
                                            "flyer compares them on different scales.")
        _problem(d, "x2")["arithmetic_evidence"] = [{"expression": "41+87+63", "equals": 191}]
    world_page = dict(world)
    world_page["public"] = dict(world["public"])
    world_page["public"]["public_course/week05-comparing-groups.md"] += (
        "\n\nAn invented comparison on the page: groups of 41, 87, and 63 students.\n")
    negative("WT83", "variety, number reuse: three shared distinctive numbers with the bound "
                      "course page refuse when the bound sources are read; a standing package's "
                      "re-check, which does not re-read the page, admits it", "NUMBER REUSE",
             _page_reuse(world, world_page, _page))


def _page_reuse(world, world_page, mutate):
    def run():
        _need_format()
        doc = copy.deepcopy(world["doc"])
        mutate(doc)
        assert not _validate(world_page, doc=doc, public=False), \
            "the page comparison ran where the bound page was not supplied"
        problems = _validate(world_page, doc=doc)
        hits = [p for p in problems if "with the bound course page" in p]
        if not hits:
            raise AssertionError("no refusal names the bound course page; the refusals were %s"
                                 % problems[:3])
        raise RuntimeError("REFUSED: %s" % hits[0])
    return run


def _lifecycle_cases(base):
    def _gate_both_ways():
        _need_format()
        input_root = copy_input_world(base, "input-gate")
        target = os.path.join(base, "homes", "gate-guide")
        plan = teaching_request(input_root, target, os.path.join(base, "delivered", "gate.pdf"),
                                inherit=False)
        # (2026-10-02 activation) re-aimed at the actual activation with the same strength, and since
        # the 2026-12-09 selection run in its authority world: a plan naming the teaching pair
        # resolves, one naming neither inherits that same pair from the 2026-10-02 epoch, and one naming
        # the FIRST format's pair is refused as unselected
        with _Under(_october(base)):
            named = wig.resolve_plan(copy.deepcopy(plan), input_root)
            assert named["profile"]["ref"] == "template_profile:instructor_guide_weekly_teaching_guide"
            inherited = copy.deepcopy(plan)
            inherited.pop("profile")
            inherited.pop("print_profile")
            r = wig.resolve_plan(copy.deepcopy(inherited), input_root)
            assert r["profile"]["ref"] == "template_profile:instructor_guide_weekly_teaching_guide"
            assert r["profile"]["version"] == "0.1.0" and r["print_profile"]["version"] == "0.1.0"
            assert r["default_authority"]["epoch"]["decision_id"] == ACTIVATION_EPOCH_ID
            first = copy.deepcopy(plan)
            first.update(copy.deepcopy(FIRST_FORMAT_PINS))
            try:
                wig.resolve_plan(first, input_root)
            except wig.WeeklyInstructorGuideError as e:
                assert "UNSELECTED PROFILE" in str(e), str(e)[:300]
            else:
                raise AssertionError("a new plan naming the first format's pair resolved in the "
                                     "2026-10-02 world")
        # AN R1-CURRENT WORLD, the selector as it stood at 639caf7: the ACTUAL activated pair, copied
        # byte for byte, binds nothing there (the gate is exact on all four facts), and a plan naming
        # neither resolves the first format's 0.6.0/0.3.0 pair
        root = r1_current_authority_world(os.path.join(base, "gate-world"))
        with _Under(root):
            named = teaching_request(input_root, target, os.path.join(base, "delivered", "g2.pdf"),
                                     inherit=False)
            try:
                wig.resolve_plan(named, input_root)
            except wig.WeeklyInstructorGuideError as e:
                assert "UNSELECTED PROFILE" in str(e), str(e)[:300]
            else:
                raise AssertionError("the activated teaching pair resolved where the r1 epoch is current")
            r = wig.resolve_plan(copy.deepcopy(inherited), input_root)
            assert r["profile"]["ref"] == "template_profile:instructor_guide_weekly_guide"
            assert r["profile"]["version"] == "0.6.0" and r["print_profile"]["version"] == "0.3.0"
    positive("WT84", "the selection gate both ways: in the 2026-10-02 authority world (the selector as "
                     "that activation left it, byte for byte), a "
                     "plan naming the teaching pair resolves, a plan naming neither inherits that pair "
                     "from the 2026-10-02 epoch, and a new plan naming the first format's pair refuses "
                     "as UNSELECTED PROFILE; in an r1-current world (the selector as it stood at "
                     "639caf7) the actual activated pair refuses as UNSELECTED PROFILE and a plan naming "
                     "neither resolves the first format's 0.6.0/0.3.0 pair", _gate_both_ways)

    state = {}

    # (corrective 002) the objectives' sections follow the overview without a page or a strip of
    # their own, so only the overview and the extra problems open with one
    block_words = ("WEEKLY OVERVIEW", "EXTRA PROBLEMS")

    def _strip_word(page):
        """The block word of a page's identification strip, or None for a continuation page (only
        the first page of the overview and of the extra problems carries a strip). The text
        extractor may place the strip's right-hand word after the heading that follows the strip,
        so the word is looked for among the page's first lines. The word is printed letter-spaced,
        and a converter may put a space between two of its letters (Poppler's pdftotext 24.04 gives
        "WEEKLY OVERVIE W" and "E X TRA PROBLEMS" where Xpdf's 4.00 gives the words), so it is read
        with those spaces closed up: the same word, as the whole line or after a space at the line's
        end, as before (CURR-PDF-TOOLS-AND-SCRATCH-V01-001)."""
        lines = [ln.strip().upper() for ln in page.split("\n") if ln.strip()][:4]
        if not any("WEEK 5" in ln for ln in lines[:2]):
            return None
        for word in block_words:
            spaced = re.compile(r"(?:.* )?" + " ".join(" ?".join(re.escape(ch) for ch in part)
                                                     for part in word.split(" ")))
            if any(spaced.fullmatch(ln) for ln in lines):
                return word
        return "?"

    def _lifecycle():
        _need_format()
        # (2026-10-02 activation) under the ACTUAL activation: the 2026-10-02 epoch and selector, with no
        # substituted owner record; since the 2026-12-09 selection, in that activation's authority
        # world (`october_authority_world`). The later lifecycle cases read the same authority root
        # from state["world_root"].
        root = _october(base)
        state["world_root"] = root
        with _Under(root):
            assert not da_check.validate_live(root), da_check.validate_live(root)[:3]
            current = _yaml(os.path.join(root, *da_check.SELECTOR_RECORD.split("/")))["current_epoch"]
            assert current["decision_id"] == ACTIVATION_EPOCH_ID, current
            out = produce_teaching_week(base, "mwf")
            state["mwf"] = out
            assert out["result"].get("idempotent") is False
            target = out["target"]
            problems = pkg_check.validate_path(target, expected_target=target)
            assert not problems, problems[:3]
            resolved = _yaml(out["plan"]["resolved"])
            assert resolved["profile"]["ref"] == "template_profile:instructor_guide_weekly_teaching_guide"
            assert resolved["default_authority"]["epoch"]["decision_id"] == ACTIVATION_EPOCH_ID
            assert resolved["default_authority"]["pins_supplied"] == "neither"
            assert plan_check.TIMING_DERIVED_KEY not in resolved
            assert plan_check.WORKLOAD_DERIVED_KEY not in resolved
        md = _read(os.path.join(target, wig.MD_NAME))
        assert "## Choices for you this week" not in md and "\n# Objective 1: " in md
        assert "\n## Week map\n" in md
        assert os.path.isfile(out["delivery"]) and _sha(out["delivery"]) == _sha(
            os.path.join(target, wig.PDF_NAME))
        pages, text = _pdf_facts(os.path.join(target, wig.PDF_NAME))
        state["mwf_pdf"] = (pages, text)
        sheets = text.split("\x0c")
        words = [_strip_word(p) for p in sheets]
        starts = []
        for word in block_words:
            assert word in words, "no page opens with the %s strip (strips: %r)" % (word, words)
            starts.append(words.index(word))
        assert starts[0] == 0 and starts == sorted(starts) and len(set(starts)) == 2, starts
        assert len([w for w in words if w]) == 2, "a strip other than the two blocks: %r" % words
        for word in ("MONDAY", "WEDNESDAY", "FRIDAY", "LEARNING OBJECTIVES"):
            assert word not in [w for w in words if w], word
        for k in (1, 2):
            page = _occurrence_page(sheets, "What students should leave with", k)
            assert page is not None and words[page] is None, \
                "objective %d opens a block of its own instead of flowing" % k
        flat = " ".join(text.split())
        assert flat.count("Check the numbers before class.") == 1
        assert "Draft - check the numbers before class." not in flat
        assert "Choices for you this week" not in flat
        assert not tfmt.DAY_NAME_RX.search(flat), tfmt.DAY_NAME_RX.search(flat).group(0)
        assert "9:05" not in flat and "STAT 20100-02" not in flat
    positive("WT85", "under the 2026-10-02 activation, in its authority world — the 2026-10-02 epoch "
                     "and the selector as it left them, byte for byte, no substituted owner record — "
                     "the complete lifecycle runs: the plan "
                     "inherits the teaching pair and derives no time plan or workload, one recorded "
                     "approval, production with a real local print, delivery of the clean PDF, and the "
                     "package validates; the PDF opens with the overview, lets the objectives' "
                     "sections follow it and flow on with no strip of their own, starts the extra "
                     "problems on a new page, and prints one caution line, no choices list (the week "
                     "raises no open question the format uses), and no weekday, time, or section",
             _lifecycle)

    def _refusals(kind):
        def run():
            _need_format()
            input_root = copy_input_world(base, "input-refuse-%s" % kind)
            target = os.path.join(base, "homes", "refuse-%s-guide" % kind)
            plan = teaching_request(input_root, target,
                                    os.path.join(base, "delivered", "refuse-%s.pdf" % kind))
            if kind == "allocations":
                allocated = copy.deepcopy(plan)
                allocated[plan_check.TIMING_REQUEST_KEY] = copy.deepcopy(ALLOCATIONS)
                needles = ("cannot set class time aside for graded work",
                           "Remove assessment_time_allocations")
                variants = [allocated]
            else:
                bound = copy.deepcopy(plan)
                bound["sources"]["assessment_projection"] = {
                    "status": "available", "path": EXPORT_REL,
                    "sha256": _sha(os.path.join(input_root, *EXPORT_REL.split("/")))}
                absent = copy.deepcopy(plan)
                absent["sources"]["assessment_projection"] = {
                    "status": "absent", "reason": "not produced", "essential": False}
                needles = ("binds no assessment projection or planning export",
                           "Declare sources.assessment_projection as not_applicable")
                variants = [bound, absent]
            with _Under(state["world_root"]):
                for v in variants:
                    try:
                        wig.resolve_plan(v, input_root, synthetic_export_evaluation=True)
                    except wig.WeeklyInstructorGuideError as e:
                        for needle in needles:
                            assert needle in str(e), str(e)[:300]
                    else:
                        raise AssertionError("a teaching-format request with %s resolved" % kind)
                # the same request without them resolves
                assert wig.resolve_plan(copy.deepcopy(plan), input_root)["profile"]["ref"] == \
                    "template_profile:instructor_guide_weekly_teaching_guide"
        return run
    positive("WT86", "a teaching-format request that declares class-time allocations for graded work "
                     "is refused at resolution with a plain message naming what to remove, and the "
                     "same request without them resolves", _refusals("allocations"))
    positive("WT87", "a teaching-format request that binds an assessment planning export, or declares "
                     "the projection absent rather than not applicable, is refused at resolution with "
                     "a plain message, before any source is read", _refusals("projection"))

    def _identity_in_memory():
        _need_format()
        profile, print_profile = _teaching_profiles()
        public = _public_texts()
        plan_a, plan_b = resolved_shape_plan("mwf"), resolved_shape_plan("tth")
        a_course, b_course = dict(plan_a["course"]), dict(plan_b["course"])
        assert a_course.pop("offering") == "02" and b_course.pop("offering") == TTH_OFFERING
        assert a_course == b_course and plan_a["week"] == plan_b["week"]
        spans = lambda p: [plan_check.parse_meeting_span_minutes(m["time"])  # noqa: E731
                           for m in p["meeting_instances"]]
        assert spans(plan_a) == [50, 50, 50] and spans(plan_b) == [75, 75]
        assert [m["weekday"] for m in plan_a["meeting_instances"]] == ["monday", "wednesday", "friday"]
        assert [m["weekday"] for m in plan_b["meeting_instances"]] == ["tuesday", "thursday"]
        record = _yaml(TEACHING_DOC)
        da, db = bind(record, plan_a), bind(record, plan_b)
        differ = sorted(k for k in set(da) | set(db) if da.get(k) != db.get(k))
        assert differ == ["course", "meeting_scopes", "plan_digest", "plan_ref"], differ
        for d, p in ((da, plan_a), (db, plan_b)):
            view = dict(p)
            view["_expected_digest"] = wig.plan_digest(p)
            problems = doc_check.validate_record(d, profile, print_profile=print_profile, plan=view,
                                                 person_tokens=PERSONS, public_texts=public)
            assert not problems, problems[:3]
        md_a, md_b = (wig.compose_markdown(da, profile, plan=plan_a),
                      wig.compose_markdown(db, profile, plan=plan_b))
        html_a, html_b = (wig.compose_html(da, profile, print_profile, plan=plan_a),
                          wig.compose_html(db, profile, print_profile, plan=plan_b))
        assert md_a == md_b, "the Markdown differs between the two meeting patterns"
        assert html_a == html_b, "the HTML differs between the two meeting patterns"
        assert wig.compose_markdown(record, profile, plan=plan_a) == \
            wig.compose_markdown(record, profile, plan=plan_b) == md_a
        assert doc_check.validate_rendered(db, profile, md_b, plan=plan_b) == []
    positive("WT88", "THE TWO-PATTERN IDENTITY TEST, in memory: one guide record bound in turn to a "
                     "Monday/Wednesday/Friday plan at 50 minutes (offering 02) and a Tuesday/Thursday "
                     "plan at 75 minutes (offering 01), which differ only in section label and meeting "
                     "pattern, validates under both and composes to byte-identical Markdown and HTML; "
                     "the bound records differ only in the plan binding and its mirrors, none printed",
             _identity_in_memory)

    def _identity_lifecycle():
        _need_format()
        a = state["mwf"]
        with _Under(state["world_root"]):
            b = produce_teaching_week(base, "tth", pattern="tth")
            state["tth"] = b
            problems = pkg_check.validate_path(b["target"], expected_target=b["target"])
            assert not problems, problems[:3]
        plan_a, plan_b = _yaml(a["plan"]["resolved"]), _yaml(b["plan"]["resolved"])
        assert plan_a["course"]["offering"] == "02" and plan_b["course"]["offering"] == TTH_OFFERING
        assert [m["weekday"] for m in plan_b["meeting_instances"]] == ["tuesday", "thursday"]
        assert {plan_check.parse_meeting_span_minutes(m["time"]) for m in plan_a["meeting_instances"]} == {50}
        assert {plan_check.parse_meeting_span_minutes(m["time"]) for m in plan_b["meeting_instances"]} == {75}
        assert plan_a["week"] == plan_b["week"]
        for name in (wig.MD_NAME, wig.HTML_NAME):
            ba = rt.read_bytes(os.path.join(a["target"], name))
            bb = rt.read_bytes(os.path.join(b["target"], name))
            assert ba == bb, "%s differs between the two sections' packages" % name
        pages_a, text_a = state["mwf_pdf"]
        pages_b, text_b = _pdf_facts(os.path.join(b["target"], wig.PDF_NAME))
        assert pages_a == pages_b, "page counts differ: %d against %d" % (pages_a, pages_b)
        assert text_a == text_b, "the extracted PDF text differs between the two sections"
        state["identity"] = {"pages": pages_a, "md_sha256": _sha(os.path.join(a["target"], wig.MD_NAME)),
                             "html_sha256": _sha(os.path.join(a["target"], wig.HTML_NAME))}
        print("    identity: %d pages each; Markdown %s..; HTML %s.."
              % (pages_a, state["identity"]["md_sha256"][:12], state["identity"]["html_sha256"][:12]))
    positive("WT89", "THE TWO-PATTERN IDENTITY TEST, end to end: the same guide produced through the "
                     "real lifecycle for the Monday/Wednesday/Friday section at 50 minutes and the "
                     "Tuesday/Thursday section at 75 minutes yields packages whose Markdown and HTML "
                     "are byte-identical and whose rendered PDFs have the same page count and the same "
                     "extracted text", _identity_lifecycle)

    def _summary():
        _need_format()
        summary = _read(state["mwf"]["plan"]["summary"])
        assert "organized by the week's learning objectives" in summary
        assert "the same guide serves every section of the course whatever its meeting pattern" in summary
        assert "at least 1 for each learning objective and at least 6 in all" in summary
        assert "those rules check the structure, not whether the problems are good" in summary
        assert "Class time set aside for graded work" not in summary
        assert "28 August 2026" not in summary
        assert "a one-page week map" in summary and "what students should leave with" in summary
        assert "Still yours to choose" not in summary
        questions = [ln for ln in summary.split("\n")
                     if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
        assert questions == [wig.APPROVAL_QUESTION], questions
    positive("WT90", "the teaching format's approval summary describes its own shape (one guide for "
                     "the week, by learning objective, the same for every section, no graded work, "
                     "the per-objective and weekly floors, the structural variety rules), no longer "
                     "names the first format's selection date, and still asks exactly one question",
             _summary)

    def _report():
        _need_format()
        target = state["mwf"]["target"]
        report = _read(os.path.join(target, wig.REPORT_REL))
        assert "- Learning objectives: 3, each with its own section" in report
        assert "- Quick checks: 3, one for each learning objective" in report
        assert "- One guide for every section:" in report
        assert "not a judgment of teaching quality" in report
        assert "comparison with the bound course page runs where the bound sources are read" in report
        assert "Displayed pacing" not in report and "Plan for the class" not in report
        # (corrective 002) the planning and writing rules' lines; (corrective 003) the board-problem
        # and claims lines name what their screens check (WT179 reads them whole)
        for needle in ("- What students should leave with: two or three takeaways open each learning "
                       "objective (Objective 1: 3; Objective 2: 3; Objective 3: 2)",
                       "- Week map: composed from the record for 3 learning objective(s)",
                       "- Places to stop: 3 marked (Objective 1: after Example 1; Objective 2: after "
                       "the lecture, after Example 1), and the end of every objective",
                       "- Board problems: no worked example's statement, quick check's question, or "
                       "extra problem's prompt uses a listed pointer phrase",
                       "- Claims about the week's data: no learning objective names a listed inference "
                       "term",
                       "- The shared example: its numbers open worked examples in 2 of the 3 learning "
                       "objectives (Objective 1, Objective 3); the limit is 2.",
                       "- Real data: 1 extra problem(s) name a data source (X8)"):
            assert needle in report, needle
        with _Under(state["world_root"]):
            doc = _yaml(os.path.join(target, wig.GUIDE_RECORD_REL))
            plan = _yaml(os.path.join(target, wig.FROZEN_PLAN_REL))
            receipt = _yaml(os.path.join(target, wig.RECEIPT_REL))
            profile = _yaml(os.path.join(state["world_root"], *TEACHING_PROFILE_REL.split("/")))
            assert wig.compose_run_report(doc, plan, receipt, profile) == report
            assert wig.compose_legacy_run_report(doc, plan, receipt, profile) == report, \
                "the teaching format must carry no second, legacy composition"
    positive("WT91", "the teaching format's run report states the objective spine, the worked "
                     "examples, the quick checks, the confusions, the extra problems' floors and "
                     "variety, the one-guide-for-every-section rules, and since corrective 002 the "
                     "takeaways, the week map, the places to stop, the board problems, the "
                     "descriptive-wording screen, the shared example's reach, and the real-data "
                     "sources, all as structural checks; prints no pacing line, recomposes byte for "
                     "byte, and has no legacy composition", _report)

    def _vocabulary():
        _need_format()
        assert "one_week_overview_then_one_section_per_learning_objective" in da_check.LAYERS_VOCAB
        assert "teachable_as_written_over_condensation" in da_check.EXTENT_VOCAB
        assert da_check.LAYERS_VOCAB[0] == "one_week_overview_then_one_page_per_scheduled_meeting"
        assert da_check.EXTENT_VOCAB[0] == "condensation_over_exhaustiveness"
        assert len(da_check.LAYERS_VOCAB) == 2 and len(da_check.EXTENT_VOCAB) == 2
        assert not da_check.self_test(), da_check.self_test()[:3]
    positive("WT92", "the epoch vocabulary gains the two teaching-format direction words additively "
                     "(one section per learning objective; teachable as written); the first words "
                     "keep their place and meaning, an ungoverned word still refuses, and the "
                     "default-authority self-test passes", _vocabulary)
    return state


# ---------------------------------------------------------------------------------------------------
# corrective 002: the planning and writing rules (the in-memory world)
# ---------------------------------------------------------------------------------------------------
# R's built-in `sleep` data set, transcribed from R 4.6.0 (`print(sleep)`; the corrective's WORK log
# keeps the run): the increase in hours of sleep for patients 1 to 10 under each drug.
SLEEP_DRUG_1 = ("0.7", "-1.6", "-0.2", "-1.2", "-0.1", "3.4", "3.7", "0.8", "0.0", "2.0")
SLEEP_DRUG_2 = ("1.9", "0.8", "1.1", "0.1", "-0.1", "4.4", "5.5", "1.6", "4.6", "3.4")


def _section(md, k):
    """Objective k's section of the composed Markdown."""
    return md.split("\n# Objective %d: " % k, 1)[1].split("\n# ", 1)[0]


def _example_block(section, k):
    return section.split("### Example %d: " % k, 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]


def _planning_cases(world):
    doc = world["doc"]

    # --- 1. the week map ---------------------------------------------------------------------------
    def _map():
        _need_format()
        md, html = _md(world), _html(world)
        overview = md.split("\n---\n", 1)[0]
        assert overview.index("\n## ") == overview.index("\n## Week map\n") < \
            overview.index("\n## This week\n"), "the week map does not open the overview"
        assert overview.index("**Instructor review copy.") < overview.index("\n## Week map\n")
        section = overview.split("\n## Week map\n", 1)[1].split("\n## ", 1)[0]
        want = []
        for entry in tfmt.week_map(doc, world["profile"]):
            want.append("**%s**" % entry["heading"])
            want.extend("- %s: %s" % (lab, text) for lab, text in entry["lines"])
        got = [ln for ln in section.split("\n") if ln.startswith(("**", "- "))]
        assert got == want, "the week map's lines %r are not the record's %r" % (got[:6], want[:6])
        assert want[:5] == ["**Objective 1: Compare two groups with side-by-side displays.**",
                            "- Warm-up: Late bus riders against late bike riders",
                            "- Worked examples: Example 1, Two bakeries on one scale; Example 2, "
                            "Count or proportion?",
                            "- Quick check (not graded): Tomato plants from two gardens on two number "
                            "lines",
                            "- Good places to stop: after Example 1; at the end of the objective"], want[:5]
        assert "- Good places to stop: at the end of the objective" in want
        assert len(want) == 15, "five lines for each of the three objectives"
        for text in (md, html):
            assert not tfmt.TIME_UNIT_RX.search(section) and not tfmt.DAY_NAME_RX.search(section)
        assert html.count('<p class="wm-h">') == 3 and html.count('<div class="blk wmap">') == 1
        assert html.index('<div class="review">') < html.index('<div class="blk wmap">') < \
            html.index("<h2>This week</h2>")
        assert doc_check.teaching_heading_sequence(doc, world["profile"])[0] == "## Week map"
    positive("WT93", "the week map: composed from the record and printed once, opening the overview "
                     "under the review line where a one-page map always fits, with each objective's "
                     "number and statement and "
                     "one line each for its warm-up topic, its worked examples by title, its quick "
                     "check, and its places to stop (the end of the objective always counts), in "
                     "objective order, in the Markdown and the HTML, naming no day or minutes", _map)
    negative("WT94", "the week map is never authored: a record that carries one refuses as an unknown "
                     "field", "carries unknown field 'week_map'",
             _refuses(world, lambda d: d.update({"week_map": "Objective 1: the bakeries"}),
                      "carries unknown field 'week_map'"))
    negative("WT95", "the rendered check refuses a week map whose lines are out of the record's order",
             "the week map does not carry",
             _rendered_refuses(world, lambda md: md.replace(
                 "- Warm-up: Late bus riders against late bike riders\n- Worked examples: Example 1, "
                 "Two bakeries on one scale; Example 2, Count or proportion?\n",
                 "- Worked examples: Example 1, Two bakeries on one scale; Example 2, Count or "
                 "proportion?\n- Warm-up: Late bus riders against late bike riders\n", 1),
                 "the week map does not carry"))
    negative("WT96", "a warm-up with no topic for the week map refuses", "carries 0 topic extension(s)",
             _refuses(world, lambda d: _claim(d, "wu-2-q").pop("topic"), "carries 0 topic extension(s)"))
    negative("WT97", "a quick check with no topic for the week map refuses",
             "missing required field topic",
             _refuses(world, lambda d: _check(d, "o3").pop("topic"), "missing required field topic"))
    negative("WT98", "a week-map line that names minutes refuses (the map is screened as prose)",
             "the week map (o1, Worked examples)",
             _refuses(world, lambda d: _example(d, "e2").update({"title": "Two clubs in ten minutes"}),
                      "the week map (o1, Worked examples)"))

    # --- 2. places to stop -------------------------------------------------------------------------
    def _stops():
        _need_format()
        md, html = _md(world), _html(world)
        o1, o2, o3 = _section(md, 1), _section(md, 2), _section(md, 3)
        line1 = "**A good place to stop:** after Example 1"
        assert _example_block(o1, 1).count(line1) == 1 and o1.count("**A good place to stop:**") == 1
        lecture = o2.split("## Lecture\n", 1)[1].split("\n## ", 1)[0]
        assert lecture.rstrip().endswith("**A good place to stop:** after the lecture"), lecture[-120:]
        assert _example_block(o2, 1).count(line1) == 1 and o2.count("**A good place to stop:**") == 2
        assert "good place to stop" not in o3.lower(), "an unmarked objective prints a place to stop"
        assert html.count('<p class="stop">') == 3
        for line in re.findall(r"^\*\*A good place to stop:\*\* .*$", md, re.M):
            assert not tfmt.DAY_NAME_RX.search(line) and not tfmt.TIME_UNIT_RX.search(line)
            assert not tfmt.CLASS_COUNT_RX.search(line), line
    positive("WT99", "places to stop: each marked place prints in place as one line (after Objective 1's "
                     "Example 1; after Objective 2's lecture and its Example 1), an objective with "
                     "none prints none, the week map lists them with the end of each objective, and "
                     "no line names a day, a class count, or minutes", _stops)
    negative("WT100", "a place to stop after another objective's worked example refuses",
             "neither the lecture nor one of this objective's own worked examples",
             _refuses(world, lambda d: d["objective_scopes"][0].update({"stopping_points": ["e3"]}),
                      "neither the lecture nor one of this objective's own worked examples"))
    negative("WT101", "places to stop out of the section's order refuse",
             "is not in the order the section prints them",
             _refuses(world, lambda d: d["objective_scopes"][1].update(
                 {"stopping_points": ["e3", "lecture"]}), "is not in the order the section prints them"))
    negative("WT102", "a place to stop listed twice refuses", "names a place to stop twice",
             _refuses(world, lambda d: d["objective_scopes"][0].update(
                 {"stopping_points": ["e1", "e1"]}), "names a place to stop twice"))
    negative("WT103", "a place-to-stop label that counts classes refuses in the profile",
             "counts classes", _profile_refuses(world, lambda m: m["teaching_format"]["stopping_points"]
                                                .update({"label": "End of the first class"}),
                                                "counts classes"))
    negative("WT104", "the rendered check refuses a place to stop printed where none is marked",
             "prints 2 place(s) to stop and marks 1",
             _rendered_refuses(world, lambda md: md.replace(
                 "\n## Likely confusions and what to say\n",
                 "\n**A good place to stop:** after Example 2\n\n## Likely confusions and what to say\n",
                 1), "prints 2 place(s) to stop and marks 1"))

    # --- 3. what students should leave with -----------------------------------------------------------
    def _takeaways():
        _need_format()
        md, html = _md(world), _html(world)
        for k in (1, 2, 3):
            section = _section(md, k)
            first = [ln for ln in section.split("\n") if ln.startswith("## ")][0]
            assert first == "## What students should leave with", (k, first)
            block = section.split("## What students should leave with\n", 1)[1].split("\n## ", 1)[0]
            items = [ln for ln in block.split("\n") if ln.startswith("- ")]
            assert 2 <= len(items) <= 3, (k, items)
            for item in items:
                assert item.endswith((".", "?", "!")) and len(item[2:].split()) >= 5, item
        assert html.count('<div class="blk take">') == 3
        for role in doc["roles"]:
            if role["role_id"] == "objective_takeaways":
                assert all(c["register"] == "guide_suggestion" and c["drafted"] is True
                           for c in role["claims"])
    positive("WT105", "what students should leave with opens every objective, directly under its "
                      "heading, as two or three drafted full sentences, boxed in the HTML", _takeaways)
    negative("WT106", "an objective without takeaways refuses", "TAKEAWAYS MISSING",
             _refuses(world, lambda d: d["roles"].remove(_role(d, "objective_takeaways", "o2")),
                      "TAKEAWAYS MISSING"))
    negative("WT107", "an objective with one takeaway refuses",
             "the profile requires at least 2 for role objective_takeaways",
             _refuses(world, lambda d: _role(d, "objective_takeaways", "o3")["claims"].pop(),
                      "the profile requires at least 2 for role objective_takeaways"))
    negative("WT108", "an objective with four takeaways refuses",
             "the profile bounds role objective_takeaways at 3",
             _refuses(world, lambda d: _role(d, "objective_takeaways", "o1")["claims"].append(
                 dict(_claim(d, "tk-1-dot"), claim_id="tk-1-extra",
                      text="A display is only as fair as its scale.")),
                      "the profile bounds role objective_takeaways at 3"))
    negative("WT109", "a takeaway that is not a full sentence refuses", "is not written as a full sentence",
             _refuses(world, lambda d: _claim(d, "tk-1-counts").update({"text": "Proportions, not counts"}),
                      "is not written as a full sentence"))
    negative("WT110", "a takeaway that is not drafted refuses",
             "which role objective_takeaways does not admit",
             _refuses(world, lambda d: _claim(d, "tk-2-two").update(
                 {"register": "derived", "source_ref":
                  "public_course:public_course/week05-comparing-groups.md"}) or
                 [_claim(d, "tk-2-two").pop(k) for k in ("drafted",)],
                 "which role objective_takeaways does not admit"))

    # --- 4. data tables and result tables -----------------------------------------------------------
    def _tables():
        _need_format()
        md, html = _md(world), _html(world)
        e3 = _example_block(_section(md, 2), 1)
        assert e3.index("| Studio | Volumes in milliliters |") < e3.index("**Step 1."), \
            "a data table does not print with the problem"
        e4 = _example_block(_section(md, 2), 2)
        assert e4.index("**Step 4.") < e4.index("| Tray | Minimum |") < e4.index("**Answer.**"), \
            "a result table does not print after the steps and before the answer"
        assert html.count('<table class="result">') == 1
        assert tfmt.table_kind(_example(doc, "e3")) == "data" and \
            tfmt.table_kind(_example(doc, "e4")) == "result"
    positive("WT111", "a worked example's data table prints with the problem, before the steps, and its "
                      "result table after the steps and before the answer (Objective 2's seedling "
                      "trays' five-number summaries)", _tables)
    negative("WT112", "a worked-example table that does not say what it is refuses",
             "must be exactly {header, rows, kind}",
             _refuses(world, lambda d: _example(d, "e4")["table"].pop("kind"),
                      "must be exactly {header, rows, kind}"))
    negative("WT113", "an unknown table kind refuses", "table.kind 'summary' is outside",
             _refuses(world, lambda d: _example(d, "e4")["table"].update({"kind": "summary"}),
                      "table.kind 'summary' is outside"))
    negative("WT114", "the rendered check refuses a result table printed before the steps",
             "result table does not print after the steps",
             _rendered_refuses(world, lambda md: md.replace(
                 "\n| Tray | Minimum | Lower quartile | Median | Upper quartile | Maximum |\n"
                 "|---|---|---|---|---|---|\n| Tray A | 4 | 5 | 6.5 | 15 | 16 |\n"
                 "| Tray B | 8 | 9 | 10.5 | 12 | 13 |\n", "\n", 1).replace(
                 "**Step 1. Find the medians.** Each tray",
                 "| Tray | Minimum | Lower quartile | Median | Upper quartile | Maximum |\n"
                 "|---|---|---|---|---|---|\n| Tray A | 4 | 5 | 6.5 | 15 | 16 |\n"
                 "| Tray B | 8 | 9 | 10.5 | 12 | 13 |\n\n**Step 1. Find the medians.** Each tray", 1),
                 "result table does not print after the steps"))

    # --- 6. ask the class ------------------------------------------------------------------------------
    def _ask():
        _need_format()
        md, html = _md(world), _html(world)
        e1 = _example_block(_section(md, 1), 1)
        assert e1.index("**Step 1.") < e1.index("**Ask the class**") < e1.index("**Step 2."), \
            "a question named for step 1 does not print after step 1"
        assert e1.count("**Ask the class**") == 2
        assert e1.rindex("**Ask the class**") > e1.index("**Step 4.") and \
            e1.rindex("**Ask the class**") < e1.index("**Answer.**")
        e4 = _example_block(_section(md, 2), 2)
        assert e4.index("**Step 3.") < e4.index("**Ask the class**") < e4.index("**Step 4.")
        assert "- Before anyone draws, what does one dot stand for in these plots? **Expected answer.** " \
               "One loaf of bread, placed at its weight in grams." in e1
        n = sum(len(e.get("ask_the_class") or []) for e in doc["worked_examples"])
        assert html.count('<p class="ask-q">') == n == 6
        assert html.count('<div class="ask">') == 6
        # an evidence result stated only in a question for the class counts as stated
        d2 = copy.deepcopy(doc)
        _example(d2, "e6")["arithmetic_evidence"].append({"expression": "502-501", "equals": 1})
        _example(d2, "e6")["ask_the_class"][0]["expected_answer"] = (
            "One. Machine 2's lightest bag is 501 grams, and only Machine 1's 502-gram bag is heavier, "
            "by 502 - 501 = 1 gram.")
        assert not _validate(world, doc=d2), _validate(world, doc=d2)[:2]
    positive("WT115", "ask the class: one or two questions print under the label after the step the "
                      "author names, or after the steps, each with its expected answer, in the "
                      "Markdown and the HTML; an evidence result a question's answer states counts "
                      "as stated", _ask)
    negative("WT116", "three questions for the class refuse", "must hold one or two questions",
             _refuses(world, lambda d: _example(d, "e1")["ask_the_class"].append(
                 {"question": "Which loaf is heaviest?", "expected_answer": "The 580-gram loaf."}),
                 "must hold one or two questions"))
    negative("WT117", "a question for the class at a step the example does not have refuses",
             "names no step of this example",
             _refuses(world, lambda d: _example(d, "e2")["ask_the_class"][0].update({"at_step": 5}),
                      "names no step of this example"))
    negative("WT118", "a question for the class with no expected answer refuses",
             "must be {question, expected_answer}",
             _refuses(world, lambda d: _example(d, "e3")["ask_the_class"][0].pop("expected_answer"),
                      "must be {question, expected_answer}"))
    negative("WT119", "a question for the class that names a day refuses", "a day of the week",
             _refuses(world, lambda d: _example(d, "e6")["ask_the_class"][0].update(
                 {"question": "Which machine would you trust on a Friday?"}), "a day of the week"))

    # --- 7. one quick-check statement -------------------------------------------------------------------
    def _one_statement():
        _need_format()
        md = _md(world)
        assert md.lower().count("not an exit ticket") == 1
        week_map = md.split("\n## Week map\n", 1)[1].split("\n## ", 1)[0]
        assert "not an exit ticket" in week_map.lower() and "nothing is handed in or graded" in week_map
        assert md.count("## Quick check (not graded)\n") == 3
        for k in (1, 2, 3):
            check = _section(md, k).split("## Quick check (not graded)\n", 1)[1].split("\n## ", 1)[0]
            assert check.lstrip().startswith(">"), "objective %d's quick check opens with a lead-in" % k
    positive("WT120", "one quick-check statement: that a quick check is not an exit ticket and is "
                      "neither handed in nor graded prints once, in the week map; each quick check "
                      "keeps the label 'Quick check (not graded)' and opens directly with its question",
             _one_statement)
    negative("WT121", "the rendered check refuses the statement printed a second time",
             "prints 2 time(s)",
             _rendered_refuses(world, lambda md: md.replace(
                 "## Quick check (not graded)\n", "## Quick check (not graded)\n\nIt is not an exit "
                 "ticket: nothing is handed in or graded.\n", 1), "prints 2 time(s)"))
    negative("WT122", "a quick-check section that declares its own lead-in again refuses in the "
                      "profile", "declares a lead_in",
             _profile_refuses(world, lambda m: next(r for r in m["roles"] if r["role_id"] ==
                                                    "objective_quick_check").update(
                 {"lead_in": "Ask it at the end of whichever class reaches this objective."}),
                 "declares a lead_in"))
    negative("WT123", "a week map whose lead-in drops the statement refuses in the profile",
             "does not say 'not an exit ticket'",
             _profile_refuses(world, lambda m: m["teaching_format"]["week_map"].update(
                 {"lead_in": "Each objective's section at a glance, in teaching order."}),
                 "does not say 'not an exit ticket'"))

    # --- 8. self-contained board problems ------------------------------------------------------------------
    for case_id, name, text, listed in (
            ("WT124", "the shared example", "Use the two pottery studios from the shared example. Find "
             "each studio's median, mean, and range.", "the shared example"),
            ("WT125", "above", "Use the data above. Find each studio's median, mean, and range.", "above"),
            ("WT126", "from Objective", "Use the mugs from Objective 1. Find each studio's median, mean, "
             "and range.", "an objective by its number or place"),
            ("WT127", "as before", "Find each studio's median, mean, and range as before.", "as before")):
        negative(case_id, "a worked example's statement that points elsewhere for its data (%s) refuses"
                 % name, "listed as %r" % listed,
                 _refuses(world, lambda d, t=text: _example(d, "e3").update({"statement": t}),
                          "listed as %r" % listed))
    negative("WT128", "a quick check's question that points elsewhere for its data refuses",
             "NOT SELF-CONTAINED: quick_checks[0].question",
             _refuses(world, lambda d: _check(d, "o1").update(
                 {"question": "Look again at the same data. What would you change before comparing "
                              "the gardens, and why?"}), "NOT SELF-CONTAINED: quick_checks[0].question"))
    negative("WT129", "an extra problem's prompt that points elsewhere for its data refuses",
             "NOT SELF-CONTAINED: extra_problems[x5].prompt",
             _refuses(world, lambda d: _problem(d, "x5").update(
                 {"prompt": "Use the two bakeries from Example 1 and write one honest sentence about "
                            "the difference."}), "NOT SELF-CONTAINED: extra_problems[x5].prompt"))

    def _pointers_both_ways():
        _need_format()
        statements = [
            ("the shared example", "Use the two studios from the shared example."),
            ("the example the week shares", "Use the mugs from the example the week shares."),
            ("above", "Use the data above."),
            ("an objective by its number or place", "Use the trays from Objective 2."),
            ("as before", "Compare the groups as before."),
            ("another example or problem by its number", "Use the clubs from Example 2."),
            ("an earlier or later part of the guide", "Use the numbers from the previous example."),
            ("the same data", "Find the median of the same data."),
            ("the warm-up or the lecture", "Use the counts from the warm-up."),
            ("the course page", "Use the table on the course page.")]
        # (corrective 003 widened the list; each of these ten entries is still listed, and WT159
        # reads the whole final list)
        listed_names = [n for n, _rx in tfmt.POINTER_PHRASES]
        assert all(n in listed_names for n, _t in statements), listed_names
        for listed, text in statements:
            hits = tfmt.pointer_problems([("s", text)])
            assert hits and ("listed as %r" % listed) in hits[0], (listed, hits)
        for text in ("How many loaves weigh above 500 grams?", "Find x1 and x2 for each tray.",
                     "A lecture hall seats 120 students in two sections.", "Both lists give the ten "
                     "patients in the same order."):
            assert not tfmt.pointer_problems([("s", text)]), text
        for e in doc["worked_examples"]:
            assert not tfmt.pointer_problems([("e", e["statement"])]), e["example_id"]
        d2 = copy.deepcopy(doc)
        _example(d2, "e2")["steps"][1]["text"] += " Do it as before, as in Example 1."
        _claim(d2, "cf-2-box")["text"] = "Point to Tray A in Example 2, as before."
        assert not [p for p in _validate(world, doc=d2) if "NOT SELF-CONTAINED" in p]
    positive("WT130", "the pointer-phrase list both ways: each of its ten corrective-002 entries is "
                      "still listed and refuses in a statement, naming its entry; a self-contained "
                      "statement passes, including 'above' directly before a number; a step or a reply "
                      "may still point back", _pointers_both_ways)

    # --- 9. honest claims ---------------------------------------------------------------------------------
    for case_id, name, mutate, needle in (
            ("WT131", "'significant' in the lecture", lambda d: _claim(d, "lc-3-spread").update(
                {"text": "A 3-gram gap between narrow groups is a significant difference."}),
             "CLAIM PAST THE DATA: claim lc-3-spread says 'significant'"),
            ("WT132", "'strong evidence' in a worked example's answer", lambda d: _example(d, "e6").update(
                {"answer": "Large. The 3-gram difference is strong evidence that the machines differ."}),
             "CLAIM PAST THE DATA: worked example e6 answer says 'strong evidence'"),
            ("WT133", "'a strong signal' in a worked example's statement",
             lambda d: _example(d, "e5").update(
                 {"statement": _example(d, "e5")["statement"].replace(
                     "Is the difference in means large or small next to the spread inside each bakery?",
                     "Is the difference in means a strong signal?")}),
             "CLAIM PAST THE DATA: worked example e5 statement says 'strong signal'"),
            ("WT134", "'proof' in a quick check's expected answer", lambda d: _check(d, "o3").update(
                {"expected_answer": "Machine A's bottles hold about 502 - 498 = 4 mL more on average, "
                                    "which is proof that the machines differ."}),
             "CLAIM PAST THE DATA: quick check o3 expected_answer says 'proof'"),
            ("WT135", "'statistically' in an extra problem's solution", lambda d: _problem(d, "x5").update(
                {"walkthrough": _problem(d, "x5")["walkthrough"] + " The breeds are not statistically "
                                                                    "different."}),
             "CLAIM PAST THE DATA: extra problem X5 walkthrough says 'statistically'")):
        negative(case_id, "with no objective naming inference, %s refuses" % name, needle,
                 _refuses(world, mutate, needle))

    def _honest_off():
        _need_format()
        assert not tfmt.objectives_name_inference(doc)
        flagged = ("significant", "strong evidence", "a strong signal", "proof", "statistically")
        overclaim = "The gap is significant, strong evidence, a strong signal, statistically clear, and proof."
        # (corrective 003: "test" counts only inside an inferential phrase, so a hypothesis test stands
        # where bare "testing" stood; WT150 reads every listed term)
        for word in ("inference", "a hypothesis test", "significance"):
            d2 = copy.deepcopy(doc)
            _claim(d2, "lg-3")["text"] = ("Describe a difference in context and use %s to judge it."
                                          % word)
            _claim(d2, "lc-3-spread")["text"] = overclaim
            _example(d2, "e6")["answer"] = "Large. " + overclaim
            problems = _validate(world, doc=d2)
            assert not [p for p in problems if "CLAIM PAST THE DATA" in p], (word, problems[:2])
            assert tfmt.objectives_name_inference(d2), word
        # with the screen on, it does not read a student's words, a common error, a wrong turn, or a
        # prompt, each of which may quote the overclaim the guide corrects
        d3 = copy.deepcopy(doc)
        _claim(d3, "cf-3-different")["student_says"] = "The 3-gram gap is significant, so it is proof."
        _example(d3, "e5")["common_error"] = "Calling the 3-gram gap a strong signal or significant."
        _problem(d3, "x5")["wrong_turn"] = "Calling the 2.2 kg gap statistically significant proof."
        _problem(d3, "x7")["prompt"] = _problem(d3, "x7")["prompt"].replace(
            "Explain what", "A rival says the gap is strong evidence. Explain what")
        assert not [p for p in _validate(world, doc=d3) if "CLAIM PAST THE DATA" in p]
        assert all(tfmt.honest_claim_problems([("t", w)]) for w in flagged)
        assert not tfmt.honest_claim_problems([("t", "Round to two significant figures; improve the "
                                                      "plot; the gap is small next to the spread.")])
    positive("WT136", "the honest-claims screen is off when a learning objective names inference, a "
                      "hypothesis test, or significance, and with it on it reads neither a student's "
                      "words, a common error, a wrong turn, nor a prompt; 'significant figures' and "
                      "'improve' pass", _honest_off)

    # --- 10. a real-data extra problem ---------------------------------------------------------------------
    def _data_source():
        _need_format()
        md, html = _md(world), _html(world)
        x8 = _problem(doc, "x8")
        line = tfmt.data_source_line(x8)
        card = md.split("### X8. Two sleep drugs, ten patients\n", 1)[1].split("\n### ", 1)[0]
        assert card.index("> In a study published in 1905") < card.index("**Data:** %s" % line) < \
            card.index("**Solution.**"), "the data line does not print under the problem"
        assert line.startswith('Cushny and Peebles (1905), "The Action of Optical Isomers: II. Hyoscines,"')
        assert '<p class="data"><b>Data:</b> ' in html
        assert "Drug 1: %s." % ", ".join(SLEEP_DRUG_1) in x8["prompt"]
        assert "Drug 2: %s." % ", ".join(SLEEP_DRUG_2) in x8["prompt"]
        from fractions import Fraction as F

        def median(values):
            s = sorted(F(v) for v in values)
            return (s[4] + s[5]) / 2
        one, two = [F(v) for v in SLEEP_DRUG_1], [F(v) for v in SLEEP_DRUG_2]
        diffs = [b - a for a, b in zip(one, two)]
        for value, text in ((median(SLEEP_DRUG_1), "0.35"), (max(one) - min(one), "5.3"),
                            (median(SLEEP_DRUG_2), "1.75"), (max(two) - min(two), "5.6"),
                            (median([str(d) for d in diffs]), "1.3")):
            assert value == F(text) and text in x8["walkthrough"], (text, value)
        assert min(diffs) >= 0 and "None is negative" in x8["walkthrough"]
        assert "| X8 | Extra sleep under two drugs in a 1905 study | Compute | Harder | 1 and 2 |" in md
    positive("WT137", "a real-data extra problem names its source, printed under the problem as "
                      "'Data: ...' in the Markdown and the HTML; the variety and arithmetic rules "
                      "apply unchanged, and its figures are R's built-in sleep data set exactly, with "
                      "every median, range, and difference recomputed here", _data_source)
    negative("WT138", "a data source with no citation refuses", "must be exactly {citation, note}",
             _refuses(world, lambda d: _problem(d, "x8")["data_source"].pop("citation"),
                      "must be exactly {citation, note}"))
    negative("WT139", "a data source that carries a web address refuses", "carries a web address",
             _refuses(world, lambda d: _problem(d, "x8")["data_source"].update(
                 {"note": "See https://example.org/sleep for the figures."}), "carries a web address"))

    # --- 12. the shared example's reach ------------------------------------------------------------------
    def _reach():
        _need_format()
        shared = doc_check._shared_example_texts(doc)
        users = tfmt.examples_using_shared(doc["worked_examples"], shared)
        assert sorted(e["example_id"] for e, _v in users) == ["e1", "e5"], [e["example_id"] for e, _v in users]
        assert sorted({e["objective_scope"] for e, _v in users}) == ["o1", "o3"]
        e5 = next(v for e, v in users if e["example_id"] == "e5")
        # (corrective 003: e5's statement now gives both bakeries' lightest and heaviest loaves, so its
        # steps work from the board alone)
        assert sorted(int(x) for x in e5) == [450, 480, 510, 513, 540, 580], e5
        assert not tfmt.shared_reach_problems(doc["worked_examples"], shared, ["o1", "o2", "o3"], 2)
        assert tfmt.shared_reach_problems(doc["worked_examples"], shared, ["o1", "o2", "o3"], 1)
    positive("WT140", "the shared example's reach: worked examples whose data share three or more "
                      "distinctive numbers with it (the number-reuse reading) use it — Objective 1's "
                      "first example and Objective 3's first — so it reaches two objectives, the limit",
             _reach)
    negative("WT141", "a third objective's worked example built on the shared example refuses",
             "SHARED EXAMPLE OVERUSED",
             _refuses(world, lambda d: _example(d, "e3").update(
                 {"statement": "North Street Bakery's loaves weigh 480, 495, 505, 515, and 520 grams. Find "
                               "the median, the mean, and the range."}), "SHARED EXAMPLE OVERUSED"))

    # --- 5. old-format leftovers ---------------------------------------------------------------------------
    negative("WT142", "a course-policy fact from the syllabus under materials refuses",
             "which role week_materials does not permit",
             _refuses(world, lambda d: _role(d, "week_materials", "guide")["claims"].append(
                 {"claim_id": "wm-free", "register": "derived", "presentation": "body",
                  "source_ref": "syllabus:materials-open",
                  "text": "All course materials are provided at no cost."}),
                 "which role week_materials does not permit"))
    negative("WT143", "the quiet-room decision printed in This week refuses",
             "wears register 'selected', which role week_arc does not admit",
             _refuses(world, lambda d: _role(d, "week_arc", "guide")["claims"].append(
                 {"claim_id": "arc-open", "register": "selected", "presentation": "body",
                  "decision_ref": "term-access-prep",
                  "text": "Plan for a quiet room; structure tasks around individual work first."}),
                 "wears register 'selected', which role week_arc does not admit"))
    negative("WT144", "an open question on a control the format does not read refuses, never dropped",
             "which the teaching format does not read",
             _refuses(world, lambda d: d["open_questions"].append(
                 {"question_id": "q-fallback", "control_ref": "fallback_depth",
                  "question": "How much spare work do you want ready this week, if any?",
                  "status": "open"}), "which the teaching format does not read"))

    def _profile_refusals():
        _need_format()
        print_profile = world["print_profile"]

        def tf(m):
            return m["teaching_format"]

        def role(m, rid):
            return next(r for r in m["roles"] if r["role_id"] == rid)
        content = (
            (lambda m: tf(m).pop("week_map"), "teaching_format.week_map must be exactly"),
            (lambda m: tf(m)["week_map"].update({"lead_in": "At a glance."}), "does not say 'not an exit ticket'"),
            (lambda m: tf(m)["stopping_points"].update({"map_label": "Stops for class 2"}), "counts classes"),
            (lambda m: tf(m)["takeaways"].update({"required_at_every_objective": False}),
             "required_at_every_objective must be exactly true"),
            (lambda m: role(m, "objective_takeaways").update({"min_claims": 1}),
             "must declare min_claims 2 and max_claims 3"),
            (lambda m: role(m, "objective_warm_up").update({"claim_extensions": ["board"]}),
             "must admit the topic claim extension"),
            (lambda m: role(m, "objective_lecture").update({"claim_extensions": ["subheading", "board", "topic"]}),
             "admits the topic extension, which only the warm-up carries"),
            (lambda m: tf(m).update({"shared_example_max_objectives": 3}),
             "shared_example_max_objectives must be an integer from 1 to 2"),
            (lambda m: tf(m).update({"honest_claims": "anything_goes"}), "honest_claims must be the closed literal"),
            (lambda m: tf(m).update({"self_contained_problems": False}),
             "self_contained_problems must be exactly true"),
            (lambda m: role(m, "week_materials").update({"allowed_sources": ["public_course", "syllabus"]}),
             "draws on the syllabus"),
            (lambda m: role(m, "week_arc").update({"contributing_registers": ["derived", "selected", "guide_suggestion"],
                                                   "allowed_controls": ["interaction_model"]}),
             "allows the first format's teaching control 'interaction_model'"),
            (lambda m: role(m, "week_arc").update({"contributing_registers": ["derived", "selected", "guide_suggestion"],
                                                   "allowed_controls": ["site_role"]}),
             "allows the first format's teaching control 'site_role'"),
            (lambda m: m["extra_problem_reserve"]["problem_fields"].remove("data_source"),
             "problem_fields must equal the teaching format's closed problem grammar"),
        )
        for mutate, needle in content:
            m = copy.deepcopy(world["profile"])
            mutate(m)
            hits = [p for p in profile_check.validate_record(m) if needle in p]
            assert hits, (needle, profile_check.validate_record(m)[:3])
        layout = (
            (lambda m: m["layout"].update({"objectives_follow_overview": False}),
             "layout.objectives_follow_overview must be exactly true"),
            (lambda m: m["layout"].update({"objectives_begin_new_page": True}),
             "layout carries unknown key 'objectives_begin_new_page'"),
            (lambda m: m["layout"].update({"week_map_kept_on_one_page": False}),
             "layout.week_map_kept_on_one_page must be exactly true"),
            (lambda m: m["layout"].pop("solution_kept_with_wrong_turn"),
             "layout.solution_kept_with_wrong_turn must be exactly true"),
        )
        for mutate, needle in layout:
            m = copy.deepcopy(print_profile)
            mutate(m)
            hits = [p for p in print_check.validate_record(m) if needle in p]
            assert hits, (needle, print_check.validate_record(m)[:3])
    positive("WT145", "the profile refusals named one by one: each corrective-002 declaration, when "
                      "dropped, weakened, or changed, is refused with its own message (fourteen "
                      "content-profile and four print-profile mutations), so no refusal passes for "
                      "another reason", _profile_refusals)


# ---------------------------------------------------------------------------------------------------
# corrective 002: plan-time refusals, the approval summary, and the printed layout (the actual activation)
# ---------------------------------------------------------------------------------------------------

def _planning_lifecycle_cases(base, state):
    def _decision_refusals(kind):
        def run():
            _need_format()
            root = state.get("world_root")
            assert root, "WT85 did not establish the actual activation's authority root"
            input_root = copy_input_world(base, "input-decisions-%s" % kind,
                                          first_format_input=(kind == "standard"))
            if kind == "term":
                path = os.path.join(input_root, "instructor_input", "teaching_decisions.yml")
                record = _yaml(path)
                record["decisions"] += [
                    {"decision_id": "term-class-time", "kind": "teaching_control", "scope": "term",
                     "control_ref": "class_time_stance", "value": "do_not_re_narrate_the_page",
                     "decided_by": "Casey Quill", "decided_on": "2099-08-20",
                     "statement": "Work past the page in class rather than re-narrating it."},
                    {"decision_id": "term-site", "kind": "teaching_control", "scope": "term",
                     "control_ref": "site_role", "value": "instructor_reference_only",
                     "decided_by": "Casey Quill", "decided_on": "2099-08-20",
                     "statement": "Use the course site as an instructor reference only."}]
                _write(path, yaml.safe_dump(record, sort_keys=False, allow_unicode=True))
            target = os.path.join(base, "homes", "decisions-%s-guide" % kind)
            plan = teaching_request(input_root, target,
                                    os.path.join(base, "delivered", "decisions-%s.pdf" % kind))
            with _Under(root):
                try:
                    wig.resolve_plan(copy.deepcopy(plan), input_root)
                except wig.WeeklyInstructorGuideError as e:
                    message = str(e)
                else:
                    raise AssertionError("a teaching-format plan carrying unused decisions resolved")
                if kind == "standard":
                    needles = ("This plan uses the teaching format, which does not use 4 of the "
                               "instructor decisions this plan carries, so they would print nowhere",
                               "term-interaction (interaction_model, a teaching control this format "
                               "does not read)",
                               "wk05-mon-emphasis (meeting_emphasis, made for the Monday meeting)",
                               "wk05-wed-confusion (named_confusion, made for the Wednesday meeting)",
                               "wk05-fri-scope (scope_boundary, made for the Friday meeting)",
                               "Remove these decisions from the instructor-input record this plan binds")
                else:
                    needles = ("does not use 2 of the instructor decisions",
                               "term-class-time (class_time_stance, a teaching control this format "
                               "does not read)",
                               "term-site (site_role, a teaching control this format does not read)")
                for needle in needles:
                    assert needle in message, (needle, message[:400])
                assert "term-access-prep" not in message, "the decision the format uses was named"
                # the same request bound to the teaching input record resolves
                clean_root = copy_input_world(base, "input-decisions-%s-clean" % kind)
                clean = teaching_request(clean_root, target + "-clean",
                                         os.path.join(base, "delivered", "decisions-%s-clean.pdf" % kind))
                resolved = wig.resolve_plan(clean, clean_root)
                assert [d["decision_id"] for d in resolved["instructor_decisions"]] == ["term-access-prep"]
        return run
    positive("WT146", "plan time: a teaching-format request bound to the standard instructor-input "
                      "record — its quiet-room term decision and its three meeting decisions — is "
                      "refused with one plain message naming each decision and why, and not the "
                      "access decision the format prints; the same request bound to the teaching "
                      "input record resolves", _decision_refusals("standard"))
    positive("WT147", "plan time: term decisions on re-narrating the page and on the site's role are "
                      "refused by name too, since the format reads none of the first format's "
                      "teaching controls", _decision_refusals("term"))

    def _summary_glosses():
        _need_format()
        summary = _read(state["mwf"]["plan"]["summary"])
        for gloss in FIRST_FORMAT_GLOSSES:
            assert gloss not in summary, gloss
        assert "Still yours to choose" not in summary
        assert "Carried exactly as you wrote it: Bring large-print copies" in summary
        assert "It uses none of the earlier format's teaching choices" in summary
        profile, print_profile = _teaching_profiles()
        bare = resolved_shape_plan("mwf")
        bare["instructor_decisions"] = []
        text = wig.approval_summary_text(bare, profile_record=profile, print_profile_record=print_profile)
        assert "Still yours to choose" not in text and "- None are carried.\n" in text
        first = wig.approval_summary_text(wig.synthetic_clean_plan_for_document(),
                                          profile_record=profile_check.load_canonical(),
                                          print_profile_record=print_check.load_canonical())
        assert first.count("Still yours to choose") >= 3
        for gloss in ("whether class time repeats the reading or works past it",
                      "whether to hold spare work, and how much"):
            assert gloss in first, gloss
    positive("WT148", "the approval summary under the teaching format offers no gloss for a control the "
                      "format does not read (none of the seven, and no 'still yours to choose' line), "
                      "carries the access decision it prints, and says the earlier format's choices "
                      "are not used; the first format's summary still lists its open glosses",
             _summary_glosses)

    def _layout():
        _need_format()
        pages, text = state["mwf_pdf"]
        sheets = text.split("\x0c")
        if sheets and not sheets[-1].strip():
            sheets = sheets[:-1]
        assert len(sheets) == pages
        homework = _occurrence_page(sheets, "Homework questions", 1)
        first_objective = _occurrence_page(sheets, "What students should leave with", 1)
        assert homework == first_objective, \
            "Objective 1 does not follow the overview on its page (%s, %s)" % (homework, first_objective)
        map_page = _occurrence_page(sheets, "Week map", 1)
        for k in (1, 2, 3):
            assert _occurrence_page(sheets, "Good places to stop", k) == map_page, \
                "the week map runs over a page break"
        n = sum(1 for p in _yaml(TEACHING_DOC)["extra_problems"])
        for k in range(1, n + 1):
            assert _occurrence_page(sheets, "Solution.", k) == \
                _occurrence_page(sheets, "Common wrong turn.", k), \
                "extra problem %d's solution and common wrong turn are on different pages" % k
        assert "Common wrong turn." in sheets[-1], "the last page holds the footer alone"
        state["layout"] = {"pages": pages, "homework_and_objective_1_page": homework + 1,
                           "week_map_page": map_page + 1}
        print("    layout: %d pages; the week map on page %d; Objective 1 follows the overview on "
              "page %d" % (pages, map_page + 1, homework + 1))
    positive("WT149", "the printed layout (the demonstration week's PDF): Objective 1 follows the "
                      "overview on the same page, the week map stays on one page, every extra "
                      "problem's solution shares its page with its common wrong turn, and the last "
                      "page is not the footer alone", _layout)


# ---------------------------------------------------------------------------------------------------
# corrective 003: the screens say what they check, the smaller rules refuse by name, and the model week
# (the in-memory world; then the run report, from WT85's production under the actual activation)
# ---------------------------------------------------------------------------------------------------
# One synthetic learning objective per listed inference term (with spelling variants), the words the
# objective test must report for it, and objectives that name no inference and leave the screen on.
INFERENCE_OBJECTIVES = (
    ("Infer a population mean from a sample.", "Infer"),
    ("Use inferential reasoning about two groups.", "inferential"),
    ("Interpret a p-value in context.", "p-value"),
    ("Read two P values side by side.", "P values"),
    ("Construct and interpret a confidence interval for a difference in means.", "confidence interval"),
    ("Give an interval estimate for a mean.", "interval estimate"),
    ("Read an interval of plausible values for a mean.", "interval of plausible values"),
    ("Estimate a population mean with a margin of error.", "margin of error"),
    ("Measure a distance in standard errors.", "standard errors"),
    ("State the hypotheses for a claim about two means.", "hypotheses"),
    ("Describe a null distribution built by simulation.", "null"),
    ("State an alternative claim in plain words.", "alternative claim"),
    ("Separate a statistically significant result from an important one.", "significant"),
    ("Describe a bootstrap resample.", "bootstrap"),
    ("Name what meta-analysis cannot repair.", "meta-analysis"),
    ("Read every part of a forest plot.", "forest plot"),
    ("Say what a chi-square statistic compares.", "chi-square statistic"),
    ("Describe a randomization test with cards.", "randomization test"),
    ("Compute a test statistic from two means.", "test statistic"),
    ("Run a two-sample t test by hand.", "t test"),
    ("Explain how to test a claim about two means.", "test a claim"),
    ("Use ANOVA to compare several means.", "ANOVA"),
    ("Name a Type I error in context.", "Type I error"),
    ("Describe the sampling distribution of a mean.", "sampling distribution"),
)
NON_INFERENCE_OBJECTIVES = (
    "Explain, using counts, why an accurate test for a rare condition produces mostly false positives.",
    "Explain what a screening test's false positives cost.",
    "Read a diagnostic test's sensitivity off a table.",
    "Report each summary to two significant figures.",
    "Keep three significant digits in every mean.",
    "Describe a randomization as a procedure and compute the statistic it tests.",
    "Choose an alternative display for two groups.",
    "Compare two groups with side-by-side displays.",
)
# The board-problem list's self-contained statements that must pass (corrective 003, section 3.2.4).
SELF_CONTAINED = ("The students in the lecture hall on six days: 98, 102, 95, 110, 101, and 99.",
                  "The same values on three days, 61, 64, and 67.",
                  "For example 3 of the 12 cups leaked.",
                  "Of the 20 problems 15 were right.")
ACCESS_DECISION = "term-access-prep"


def _corrective_003_cases(world):
    doc = world["doc"]
    overclaim = ("A p-value this small is strong evidence against the null hypothesis, and the gap is "
                 "significant.")

    # --- 3.1.1 the objective test -------------------------------------------------------------------
    def _objective_test():
        _need_format()
        for objective, words in INFERENCE_OBJECTIVES:
            d2 = copy.deepcopy(doc)
            _claim(d2, "lg-3")["text"] = objective
            _claim(d2, "lc-3-spread")["text"] = overclaim
            assert tfmt.objectives_name_inference(d2) == [("lg-3", words)], \
                (objective, tfmt.objectives_name_inference(d2))
            problems = _validate(world, doc=d2)
            assert not [p for p in problems if "CLAIM PAST THE DATA" in p], (objective, problems[:2])
        for objective in NON_INFERENCE_OBJECTIVES:
            d2 = copy.deepcopy(doc)
            _claim(d2, "lg-3")["text"] = objective
            _claim(d2, "lc-3-spread")["text"] = overclaim
            assert not tfmt.objectives_name_inference(d2), (objective, tfmt.objectives_name_inference(d2))
            assert any("CLAIM PAST THE DATA: claim lc-3-spread" in p for p in _validate(world, doc=d2)), \
                objective
    positive("WT150", "the objective test both ways, term by term: a learning objective naming any "
                      "listed inference term (inference, a p-value, an interval estimate, a margin of "
                      "error, a standard error, a hypothesis, a null or alternative claim, significance, "
                      "a bootstrap, meta-analysis, a forest plot, a chi-square statistic, a test in an "
                      "inferential phrase, ANOVA, a Type I error, a sampling distribution) switches the "
                      "honest-claims screen off and is reported by its words, while an everyday or "
                      "diagnostic test, significant figures or digits, 'the statistic it tests', or an "
                      "alternative display leaves it on and the same overclaim refuses", _objective_test)
    negative("WT151", "with an objective naming a diagnostic test ('an accurate test for a rare "
                      "condition') the screen stays on: 'strong evidence' in a worked example's answer "
                      "refuses", "CLAIM PAST THE DATA: worked example e6 answer says 'strong evidence'",
             _refuses(world, lambda d: _claim(d, "lg-3").update(
                 {"text": "Explain, using counts, why an accurate test for a rare condition produces "
                          "mostly false positives."}) or _example(d, "e6").update(
                 {"answer": "Large. The 3-gram difference is strong evidence that the machines differ."}),
                      "CLAIM PAST THE DATA: worked example e6 answer says 'strong evidence'"))
    negative("WT152", "with an objective naming significant figures the screen stays on: 'proof' in a "
                      "quick check's expected answer refuses",
             "CLAIM PAST THE DATA: quick check o3 expected_answer says 'proof'",
             _refuses(world, lambda d: _claim(d, "lg-3").update(
                 {"text": "Describe a difference in context, reporting each summary to two significant "
                          "figures."}) or _check(d, "o3").update(
                 {"expected_answer": "Machine A's bottles hold about 502 - 498 = 4 mL more on average, "
                                     "which is proof that the machines differ."}),
                 "CLAIM PAST THE DATA: quick check o3 expected_answer says 'proof'"))

    # --- 3.1.2 only what the guide's author writes ------------------------------------------------------
    def _not_screened():
        _need_format()
        plan2 = copy.deepcopy(world["plan"])
        statement = "Bring large-print copies of any handout; they have proved useful in past terms."
        next(x for x in plan2["instructor_decisions"]
             if x["decision_id"] == ACCESS_DECISION)["statement"] = statement
        d2 = copy.deepcopy(doc)
        _claim(d2, "lg-3")["text"] = ("Explain why a difference between two samples does not prove a "
                                      "difference between populations.")
        _claim(d2, "arc-goal")["text"] = ("This week students learn that a difference in the data is not "
                                          "proof of a difference in the world, and that a statistically "
                                          "careful sentence names the spread.")
        _claim(d2, "acc-print")["text"] = statement
        displays = next(v for v in d2["visuals"] if v["visual_id"] == "v-displays")
        displays["payload"]["rows"][0][2] = "hides gaps; no proof of a difference"
        _problem(d2, "x8")["data_source"]["citation"] = (
            'A. Author (2001), "Proving a significant difference," Journal of Examples 1, 1-2.')
        d2 = bind(d2, plan2)
        assert not tfmt.objectives_name_inference(d2), "the derived objective switched the screen off"
        problems = _validate(world, doc=d2, plan=plan2)
        assert not problems, problems[:3]
        texts = [label for label, _t in doc_check._honest_claim_texts(d2)]
        for unread in ("claim lg-3", "claim arc-goal", "claim acc-print", "visual v-displays payload"):
            assert not [t for t in texts if t.startswith(unread)], unread
        assert "visual v-displays description" in texts and \
            [t for t in texts if t.startswith("visual v-ladder payload")]
        assert "extra problem X8 data_source note" in texts and \
            "extra problem X8 data_source citation" not in texts
    positive("WT153", "the honest-claims screen reads only what the guide's author writes: with the "
                      "screen on, listed phrases in a derived objective, a derived arc sentence, a "
                      "selected access statement (the instructor's own words, as the plan carries "
                      "them), an adapted visual's payload, and a data source's citation are admitted, "
                      "and the screen's text list holds none of them but holds the adapted visual's "
                      "description, the author's own visual, and the data source's note", _not_screened)
    for case_id, name, mutate, needle in (
            ("WT154", "a worked example's title",
             lambda d: _example(d, "e5").update({"title": "Proof that three grams is small"}),
             "CLAIM PAST THE DATA: worked example e5 title says 'Proof'"),
            ("WT155", "an extra problem's setting",
             lambda d: _problem(d, "x3").update({"setting": "Significant rainfall in two towns"}),
             "CLAIM PAST THE DATA: extra problem X3 setting says 'Significant'"),
            ("WT156", "the author's own visual",
             lambda d: next(v for v in d["visuals"] if v["visual_id"] == "v-ladder")["payload"]["rungs"][3]
             .update({"text": "What one honest sentence may claim: proof, and no more."}),
             "CLAIM PAST THE DATA: visual v-ladder payload.rungs[3].text says 'proof'"),
            ("WT157", "an adapted visual's description (the author's own words beside a source's "
                      "content)",
             lambda d: next(v for v in d["visuals"] if v["visual_id"] == "v-displays").update(
                 {"description": "The page's display table - which display gives the strongest evidence "
                                 "of a difference."}),
             "CLAIM PAST THE DATA: visual v-displays description says 'strongest evidence'"),
            ("WT158", "a data source's note",
             lambda d: _problem(d, "x8")["data_source"].update(
                 {"note": _problem(d, "x8")["data_source"]["note"] + " The drugs differ statistically."}),
             "CLAIM PAST THE DATA: extra problem X8 data_source note says 'statistically'")):
        negative(case_id, "with no objective naming inference, a listed phrase in %s refuses" % name,
                 needle, _refuses(world, mutate, needle))

    # --- 3.2 the board-problem list ---------------------------------------------------------------------
    def _pointer_list():
        _need_format()
        statements = [
            ("the shared example", "Use the studios from the shared bakery example."),
            ("the example the week shares", "Use the mugs from the example the week shares."),
            ("above", "Use the data above."),
            ("an objective by its number or place", "Use the trays from the second objective."),
            ("as before", "Compare the groups as before."),
            ("another example or problem by its number", "Use Problems 1 and 2."),
            ("an example by its place", "Use the numbers from the first worked example."),
            ("an extra problem by its id", "Use X2's table."),
            ("an earlier or later part of the guide", "Use the numbers from the previous section."),
            ("the same data", "Find the median of the same dataset."),
            ("the warm-up or the lecture", "Use the counts from the warmup."),
            ("the course page", "Use the table on the week's page."),
            ("earlier work", "Use the values given previously.")]
        assert [n for n, _rx in tfmt.POINTER_PHRASES] == [n for n, _t in statements]
        for listed, text in statements:
            hits = tfmt.pointer_problems([("s", text)])
            assert hits and ("listed as %r" % listed) in hits[0], (listed, hits)
        more = ("Use the numbers from the first example.", "Use the opening example's loaves.",
                "Use the data in X1.", "Find the median of the same data set.", "Use the same table.",
                "Compare the shared examples.", "Use the shared-example numbers.",
                "Use the numbers from earlier.", "Use Problem X3.")
        for text in more:
            assert tfmt.pointer_problems([("s", text)]), text
        for text in SELF_CONTAINED + ("Find x1 and x2 for each tray.", "How many loaves weigh above 500 "
                                      "grams?", "Both lists give the ten patients in the same order.",
                                      "A lecture hall seats 120 students in two sections."):
            assert not tfmt.pointer_problems([("s", text)]), text
        for text in SELF_CONTAINED:
            d2 = copy.deepcopy(doc)
            _example(d2, "e3")["statement"] = text + " Find each studio's median, mean, and range."
            assert not [p for p in _validate(world, doc=d2) if "NOT SELF-CONTAINED" in p], text
        # both screens read curly apostrophes and quotes as straight ones
        assert "listed as 'the warm-up or the lecture'" in tfmt.pointer_problems(
            [("s", "Use the lecture’s numbers.")])[0]
        assert tfmt.honest_claim_problems([("t", "Call the gap “significant”.")])
        assert tfmt.straight("the lecture’s “data”") == "the lecture's \"data\""
    positive("WT159", "the board-problem list both ways, as corrective 003 left it: each of its thirteen "
                      "entries refuses a statement and names its entry (with the review's misses: the "
                      "first example, the same dataset, the shared bakery example, X1, and previously), "
                      "while the four self-contained statements, x1 notation, and the corrective 002 "
                      "passes pass, in the screen and in the whole record check; both screens read "
                      "curly apostrophes and quotes as straight ones", _pointer_list)
    for case_id, name, mutate, needle in (
            ("WT160", "a worked example's statement naming an example by its place ('the first "
             "example')", lambda d: _example(d, "e3").update(
                 {"statement": "Use the mugs from the first example. Find each studio's median, mean, "
                               "and range."}), "listed as 'an example by its place'"),
            ("WT161", "an extra problem's prompt naming another problem by its id ('X2's table')",
             lambda d: _problem(d, "x5").update(
                 {"prompt": "Use X2's table, and write one honest sentence about the difference."}),
             "listed as 'an extra problem by its id'"),
            ("WT162", "a statement using 'the same dataset'", lambda d: _example(d, "e3").update(
                {"statement": "Find each studio's median, mean, and range from the same dataset."}),
             "listed as 'the same data'"),
            ("WT163", "a statement naming the shared example with words between ('the shared bakery "
             "example')", lambda d: _example(d, "e3").update(
                 {"statement": "Use the loaves from the shared bakery example. Find each bakery's "
                               "median, mean, and range."}), "listed as 'the shared example'"),
            ("WT164", "a quick check's question pointing to earlier work ('previously')",
             lambda d: _check(d, "o1").update(
                 {"question": "Look again at the plants measured previously. What would you change "
                              "before comparing the gardens, and why?"}), "listed as 'earlier work'"),
            ("WT165", "a statement with a curly apostrophe ('the lecture’s numbers')",
             lambda d: _example(d, "e3").update(
                 {"statement": "Use the lecture’s numbers. Find each studio's median, mean, and "
                               "range."}), "listed as 'the warm-up or the lecture'")):
        negative(case_id, "the board-problem screen refuses %s" % name, needle,
                 _refuses(world, mutate, needle))

    # --- 3.3 result tables --------------------------------------------------------------------------------
    negative("WT166", "a result table whose statement carries no numeral of its own refuses, by name (the "
                      "mugs' table set to result)", "RESULT TABLE WITHOUT BOARD DATA: worked example e3",
             _refuses(world, lambda d: _example(d, "e3")["table"].update({"kind": "result"}),
                      "RESULT TABLE WITHOUT BOARD DATA: worked example e3"))

    def _result_tables_pass():
        _need_format()
        assert tfmt.table_kind(_example(doc, "e4")) == "result" and \
            re.search(r"\d", _example(doc, "e4")["statement"])
        assert not [p for p in _validate(world) if "RESULT TABLE" in p]
        d2 = copy.deepcopy(doc)
        e3 = _example(d2, "e3")
        e3["statement"] = ("Two pottery studios each made eight mugs of the same design. Studio A's hold "
                           "296, 298, 299, 300, 300, 301, 302, and 304 milliliters; Studio B's hold 270, "
                           "282, 291, 300, 300, 309, 318, and 330 milliliters. Find each studio's median, "
                           "mean, and range, and say which summaries show how the studios differ.")
        e3["table"] = {"kind": "result", "header": ["Studio", "Median", "Mean", "Range"],
                       "rows": [["Studio A", "300", "300", "8"], ["Studio B", "300", "300", "60"]]}
        problems = _validate(world, doc=d2)
        assert not problems, problems[:3]
        md = _md(world, doc=d2)
        block = _example_block(_section(md, 2), 1)
        assert block.index("**Step 3.") < block.index("| Studio | Median | Mean | Range |") < \
            block.index("**Answer.**")
        assert not doc_check.validate_rendered(d2, world["profile"], md, plan=world["plan"])
    positive("WT167", "a result table passes when its statement keeps the data on the board: the trays' "
                      "table, and the mugs' summaries as a result table once the volumes are written "
                      "into the statement, printed after the steps and before the answer",
             _result_tables_pass)

    # --- 3.4 the records' text ----------------------------------------------------------------------------
    def _records_text():
        _need_format()
        profile = world["profile"]
        target = " ".join(profile["output_extent"]["preferred_rendered_target"].split())
        assert "follow the overview directly" in target and "only the extra problems open a new page" in \
            target and "from a new page" not in target, target
        raw = {rel: _read(os.path.join(ROOT, *rel.split("/"))) for rel in (
            TEACHING_PROFILE_REL, TEACHING_PRINT_REL, STANDARD_REL,
            "contracts/authoring/weekly_instructor_guide_document.yml",
            "contracts/authoring/weekly_instructor_guide_extra_problems.yml",
            "contracts/authoring/weekly_instructor_guide_print_profile.yml",
            "contracts/authoring/weekly_instructor_guide_profile.yml",
            "docs/weekly-instructor-guide-model.md", "docs/production-profiles.md")}
        flat = {rel: " ".join(text.split()) for rel, text in raw.items()}
        stale = ("one after another from a new page", "the learning objectives' sections from a new page",
                 "with a lead-in saying it is not an exit ticket", "names inference, testing, or significance",
                 "no screened text calls a difference", "A problem's prompt carries its own data",
                 "holds board problems to their own data", "carry their own data and use none")
        for rel, text in flat.items():
            for phrase in stale:
                assert phrase not in text, (rel, phrase)
        for rel in ("contracts/authoring/weekly_instructor_guide_document.yml", STANDARD_REL,
                    "docs/weekly-instructor-guide-model.md"):
            assert "listed inference term" in flat[rel], rel
            assert "the guide's author writes" in flat[rel], rel
        for rel in ("contracts/authoring/weekly_instructor_guide_document.yml",
                    "docs/weekly-instructor-guide-model.md", STANDARD_REL):
            assert "result table" in flat[rel].lower() and "prints nowhere" in flat[rel], rel
        assert "objectives_follow_overview" in flat["contracts/authoring/weekly_instructor_guide_print_profile.yml"]
    positive("WT168", "the records' text: the content profile's output extent describes the flowing "
                      "layout (the objectives follow the overview directly, and only the extra problems "
                      "open a new page), and no swept record - the two profiles, the standard, the four "
                      "contracts, or the two docs - still describes superseded behavior; the document "
                      "contract, the standard, and the model doc carry corrective 003's rules",
             _records_text)

    # --- 3.5 the smaller rules ------------------------------------------------------------------------------
    def _ask_in_place():
        _need_format()
        d2 = copy.deepcopy(doc)
        # a question that repeats the board text (e2's last sentence), at step 1 ...
        _example(d2, "e2")["ask_the_class"][0]["question"] = "Which club did better?"
        # ... and one that repeats a step's sentence (e3's step 1), after the steps
        _example(d2, "e3")["ask_the_class"][0]["question"] = (
            "Each studio has eight mugs, so the median is the average of the fourth and fifth values in "
            "order.")
        assert not _validate(world, doc=d2), _validate(world, doc=d2)[:3]
        md = _md(world, doc=d2)
        assert _example_block(_section(md, 1), 2).count("Which club did better?") == 2
        assert not doc_check.validate_rendered(d2, world["profile"], md, plan=world["plan"]), \
            doc_check.validate_rendered(d2, world["profile"], md, plan=world["plan"])[:3]
    positive("WT169", "ask the class: the rendered check finds each question inside its expected place, "
                      "so a question that repeats the board text (at step 1) or a step's sentence "
                      "(after the steps) passes where it prints", _ask_in_place)
    first_ask = ("**Ask the class**\n\n- Before anyone draws, what does one dot stand for in these plots? "
                 "**Expected answer.** One loaf of bread, placed at its weight in grams.\n\n")
    negative("WT170", "ask the class: the rendered check still refuses a question printed after the wrong "
                      "step", "does not print its question for the class after step 1",
             _rendered_refuses(world, lambda md: md.replace(first_ask, "", 1).replace(
                 "**Step 3. Read the spread.**", first_ask + "**Step 3. Read the spread.**", 1),
                 "does not print its question for the class after step 1"))

    def _warm_up_not_applicable():
        _need_format()
        d2 = copy.deepcopy(doc)
        _role(d2, "objective_warm_up", "o2").update(
            {"status": "not_applicable", "reason": "the objective goes straight on from the last one",
             "claims": []})
        assert not _validate(world, doc=d2), _validate(world, doc=d2)[:3]
        entry = next(e for e in tfmt.week_map(d2, world["profile"]) if e["scope_id"] == "o2")
        assert [lab for lab, _t in entry["lines"]] == ["Worked examples", "Quick check (not graded)",
                                                       "Good places to stop"], entry["lines"]
        md = _md(world, doc=d2)
        week_map = md.split("\n## Week map\n", 1)[1].split("\n## ", 1)[0]
        assert "- Warm-up: \n" not in week_map and week_map.count("- Warm-up: ") == 2
        assert "## Warm-up" not in _section(md, 2)
        assert not doc_check.validate_rendered(d2, world["profile"], md, plan=world["plan"])
    positive("WT171", "a warm-up recorded not_applicable: the week map prints no empty warm-up line for "
                      "its objective (two warm-up lines for three objectives), the section prints no "
                      "warm-up, and the record and the rendered check pass", _warm_up_not_applicable)
    negative("WT172", "a place to stop after a lecture recorded not_applicable refuses at record time, "
                      "with a plain message", "STOP AFTER NOTHING: objective_scopes[1]",
             _refuses(world, lambda d: _role(d, "objective_lecture", "o2").update(
                 {"status": "not_applicable", "reason": "the objective is taught from its examples",
                  "claims": []}), "STOP AFTER NOTHING: objective_scopes[1]"))
    negative("WT173", "a malformed question for the class (a number) is refused by name, never raised",
             "ask_the_class must hold one or two questions",
             _refuses(world, lambda d: _example(d, "e2").update({"ask_the_class": 5}),
                      "ask_the_class must hold one or two questions"))
    negative("WT174", "a malformed data source (keys of mixed types) is refused by name, never raised",
             "data_source must be exactly {citation, note}",
             _refuses(world, lambda d: _problem(d, "x8")["data_source"].update({1: "page 501"}),
                      "data_source must be exactly {citation, note}"))

    def _curly_takeaway():
        _need_format()
        for text in ("Say it plainly: “compare proportions, not counts.”",
                     'Say it plainly: "compare proportions, not counts."',
                     "Ask first: ‘what is each count out of?’"):
            d2 = copy.deepcopy(doc)
            _claim(d2, "tk-1-counts")["text"] = text
            assert not _validate(world, doc=d2), (text, _validate(world, doc=d2)[:2])
        d2 = copy.deepcopy(doc)
        _claim(d2, "tk-1-counts")["text"] = "Say it plainly: “compare proportions, not counts”"
        assert any("is not written as a full sentence" in p for p in _validate(world, doc=d2))
    positive("WT175", "a takeaway whose full stop or question mark sits inside a closing quote, curly or "
                      "straight, is a full sentence, and one with no closing punctuation still refuses",
             _curly_takeaway)
    negative("WT176", "a carried decision the format uses that prints nowhere refuses by name: the plan "
                      "carries the access decision and the access section is omitted",
             "DECISION PRINTS NOWHERE: the plan carries the instructor decision 'term-access-prep'",
             _refuses(world, lambda d: _role(d, "accessibility_preparation", "guide").update(
                 {"status": "omitted_advisory", "reason": "nothing to prepare this week", "claims": []}),
                 "DECISION PRINTS NOWHERE: the plan carries the instructor decision 'term-access-prep'"))
    negative("WT177", "a carried decision the format uses that prints nowhere refuses by name: the access "
                      "section holds only drafted text", "DECISION PRINTS NOWHERE",
             _refuses(world, lambda d: _role(d, "accessibility_preparation", "guide").update(
                 {"claims": [{"claim_id": "acc-draft", "register": "guide_suggestion",
                              "presentation": "body", "drafted": True,
                              "text": "Bring large-print copies of any handout."}]}),
                 "DECISION PRINTS NOWHERE"))

    # --- 3.6 the demonstration week as the format's model ---------------------------------------------
    def _model_week():
        _need_format()
        from fractions import Fraction as F
        # X3: Town Q's few wet months skew one dry cluster, so (c)'s answer is true and agrees with
        # Objective 2's lesson about gaps
        x3 = _problem(doc, "x3")
        q = [int(v) for v in re.search(r"Town Q: ([\d, ]+)\.", x3["prompt"]).group(1).split(", ")]
        s = sorted(q)
        median, mean = F(s[5] + s[6], 2), F(sum(q), len(q))
        dry, wet = [v for v in q if v <= 33], [v for v in q if v > 33]
        assert median == 28 and mean == F("48.25") and len(dry) == 9 and len(wet) == 3
        assert max(dry) < mean < min(wet) and all(abs(v - median) < abs(v - mean) for v in dry)
        walk = " ".join(x3["walkthrough"].split())
        assert "(c) The median." in walk and "579 / 12 = 48.25 mm" in walk
        assert "empty stretch between 33 and 96 mm" in walk and "closer to most months" not in walk
        # X2: the flyer's truncated scale makes the nursery's own advantage look larger
        x2 = _problem(doc, "x2")
        prompt = " ".join(x2["prompt"].split())
        assert '"Our seedlings" is drawn on a scale from 0% to 100%, with a bar reaching 93%' in prompt
        assert 'seedlings" is drawn on a scale from 85% to 100%, with a bar reaching 88%' in prompt
        assert F(93, 100) > F(88 - 85, 100 - 85) == F(1, 5)
        assert "4.65 times as tall" in " ".join(x2["walkthrough"].split())
        # no answer claims more than the data show
        e4 = " ".join(tfmt.example_texts(_example(doc, "e4"))).lower()
        assert "kinds of seedlings" not in e4 and "really two groups" not in e4 and "two clusters" in e4
        x5 = " ".join(_problem(doc, "x5")["walkthrough"].split())
        assert "says little about its weight" not in x5 and "many Breed K dogs are heavier" not in x5
        assert "the means and ranges alone do not say how many" in x5
        x8 = " ".join(_problem(doc, "x8")["walkthrough"].split())
        honest = x8.split("An honest sentence:", 1)[1]
        for verb in (" gave ", " gives ", " caused ", " made ", " produced ", " led to ", " because "):
            assert verb not in honest, verb
        assert "1.75 - 0.35 = 1.4 hours" in x8 and "1.8 + 1.2 = 3.0 hours" in x8
        e6 = _example(doc, "e6")
        assert "barely overlap" not in e6["answer"] and \
            "share only the weights 501 and 502" in e6["answer"] and \
            "share only the weights 501 and 502" in e6["steps"][2]["text"]
        # Objective 1's warm-up counts riders against riders
        board = " ".join(_claim(doc, "wu-1-q")["board"].split())
        assert "9 bus riders were late at least once" in board and "late 9 times" not in board
        # the quartile convention on every board statement that asks for quartiles
        for e in doc["worked_examples"]:
            if re.search(r"quartile|five-number summary", e["statement"], re.I):
                assert "median of one half" in e["statement"], e["example_id"]
        for p in doc["extra_problems"]:
            if re.search(r"quartile|five-number summary", p["prompt"], re.I):
                assert "median of each half" in p["prompt"], p["problem_id"]
        # X1's prompt asks in the terms its answers use
        x1 = _problem(doc, "x1")
        assert "a count compared across groups of different sizes" in x1["prompt"] and \
            "a count compared across groups of different sizes" in x1["walkthrough"]
        assert "use the same summary for both groups" in x1["prompt"] and \
            "the rule to use the same summary for both groups" in x1["walkthrough"]
        # Objective 3's first example works from its own board statement: every number its steps and
        # answer use is given there or computed by its arithmetic evidence
        e5 = _example(doc, "e5")
        given = {v for _t, v in tfmt.number_tokens(e5["statement"])}
        computed = {F(str(x["equals"])) for x in e5["arithmetic_evidence"]}
        for text in [st["text"] for st in e5["steps"]] + [e5["answer"]]:
            for _t, v in tfmt.number_tokens(text):
                assert v in given or v in computed, (text, v)
        assert "450 to 580" in e5["statement"] and "480 to 540" in e5["statement"]
        assert "dot plot" not in " ".join(st["text"] for st in e5["steps"])
    positive("WT178", "the demonstration week reads correctly as the format's model: X3's answer is true "
                      "(the median sits among the nine drier months, the mean in the empty stretch), "
                      "X2's truncated scale flatters the nursery, no answer claims more than its data "
                      "(Tray A's clusters, X5's means and ranges, X8's descriptive sentence, the "
                      "machines' shared weights), the warm-up counts riders, every board problem that "
                      "asks for quartiles states the convention, X1 asks in its answers' terms, and "
                      "Objective 3's first example works from its board statement alone", _model_week)


def _corrective_003_lifecycle_cases(state):
    def _report_lines():
        _need_format()
        assert state.get("mwf"), "WT85's production did not run"
        report = _read(os.path.join(state["mwf"]["target"], wig.REPORT_REL))
        lines = report.split("\n")
        board = [ln for ln in lines if ln.startswith("- Board problems:")]
        assert board == ["- Board problems: no worked example's statement, quick check's question, or "
                         "extra problem's prompt uses a listed pointer phrase (%d listed); a word screen, "
                         "and a reviewer still reads every problem." % len(tfmt.POINTER_PHRASES)], board
        claims = [ln for ln in lines if ln.startswith("- Claims about the week's data:")]
        assert claims == ["- Claims about the week's data: no learning objective names a listed "
                          "inference term, and no text the guide's author writes uses a listed "
                          "overclaiming phrase (%d listed); a source's or the instructor's own words are "
                          "not screened, and a reviewer still reads every claim."
                          % len(tfmt.HONEST_CLAIM_PHRASES)], claims
        for stale in ("carries its own data", "none points to", "no screened text calls"):
            assert stale not in report, stale
    positive("WT179", "the run report's board-problem and claims lines say what their screens check - no "
                      "listed pointer phrase, no listed inference term, and no listed overclaiming "
                      "phrase in what the author writes - and not the property the lists approximate",
             _report_lines)


# ---------------------------------------------------------------------------------------------------
# the 2026-10-02 activation: new evidence under the actual activation (WT180-WT182)
# ---------------------------------------------------------------------------------------------------
# The named mutation of WT181, looked up when the case runs (a vacuity control may replace it with a no-op
# and watch the case fail): a NEW request naming the first format's exact pair instead of the teaching one.
ACTIVATION_MUTATIONS = {"name the first format's pair": lambda plan: plan.update(
    copy.deepcopy(FIRST_FORMAT_PINS))}


def _first_format_request(input_root, target_root, delivery_path):
    """The standard week-5 request of the first format, naming its exact pair, with every byte digest
    computed in this world (the request fixture's digests read PATCHED-AT-RUN-TIME)."""
    plan = _yaml(os.path.join(FIXTURES, "plan.weekly_guide.request.yml"))
    s = plan["sources"]
    s["official_syllabus"]["sha256"] = _sha(os.path.join(input_root, "course_sources", "syllabus.md"))
    s["schedule_calendar"]["sha256"] = _sha(os.path.join(input_root, "course_sources", "schedule.yml"))
    for m in s["public_course"]["members"]:
        m["sha256"] = _sha(os.path.join(input_root, *m["path"].split("/")))
    s["assessment_projection"]["sha256"] = _sha(
        os.path.join(input_root, *s["assessment_projection"]["path"].split("/")))
    s["instructor_input"]["sha256"] = _sha(
        os.path.join(input_root, *s["instructor_input"]["path"].split("/")))
    plan.update(copy.deepcopy(FIRST_FORMAT_PINS))
    plan["plan_id"] = "wigp-stat20100-f2099-week05-first-format-r1"
    plan["target_root"] = target_root
    plan["delivery"] = {"clean_pdf_path": delivery_path}
    return plan


def _activation_cases(base):
    # (2026-12-09 selection) these cases run in the 2026-10-02 authority world, the selector as that
    # activation left it, byte for byte (built on first use, so a world that cannot be built fails
    # the case that needs it)
    def _in_october(fn):
        def run():
            with _Under(_october(base)):
                fn()
        return run

    def _live_activation():
        october = _october(base)
        assert wig.ROOT == october and pkg_check.ROOT == october, \
            "not under the 2026-10-02 authority world"
        current = _yaml(os.path.join(october, *da_check.SELECTOR_RECORD.split("/")))["current_epoch"]
        assert current["decision_id"] == ACTIVATION_EPOCH_ID and current["record"] == ACTIVATION_EPOCH_REL, \
            current
        assert _sha(os.path.join(october, *ACTIVATION_EPOCH_REL.split("/"))) == current["sha256"]
        return current, _yaml(os.path.join(october, *ACTIVATION_EPOCH_REL.split("/")))

    def _standalone():
        _need_format()
        current, epoch = _live_activation()
        out = produce_teaching_week(base, "act")
        resolved = _yaml(out["plan"]["resolved"])
        da = resolved["default_authority"]
        assert da["epoch"] == {k: current[k] for k in ("decision_id", "epoch_version", "record",
                                                       "sha256")}, da["epoch"]
        assert da["pins_supplied"] == "neither", da["pins_supplied"]
        assert da["selector"] == {"record": da_check.SELECTOR_RECORD,
                                  "schema_type": da_check.SELECTOR_SCHEMA,
                                  "selector_version": "0.1.0"}, da["selector"]
        for slot, key, kind in (("content_profile", "profile", "weekly_instructor_guide_profile"),
                                ("print_profile", "print_profile",
                                 "weekly_instructor_guide_print_profile")):
            pin = epoch["standing_defaults"][slot]
            assert da[slot] == pin, (slot, da[slot])
            assert resolved[key] == {"ref": pin["profile"], "template_kind": kind,
                                     "version": pin["version"], "record_path": pin["record"],
                                     "record_sha256": pin["sha256"]}, (key, resolved[key])
            assert pin["sha256"] == _sha(os.path.join(ROOT, *pin["record"].split("/"))), slot
        assert resolved["profile"]["ref"] == "template_profile:instructor_guide_weekly_teaching_guide"
        summary = _read(out["plan"]["summary"])
        questions = [ln for ln in summary.split("\n")
                     if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
        assert questions == [wig.APPROVAL_QUESTION], questions
        approval = _yaml(out["approval"])
        assert approval["plan_digest"] == out["plan"]["digest"] and approval["approved_by"] == "Casey Quill"
        assert out["result"].get("idempotent") is False, out["result"]
        problems = pkg_check.validate_path(out["target"], expected_target=out["target"])
        assert not problems, problems[:3]
        assert _sha(out["delivery"]) == _sha(os.path.join(out["target"], wig.PDF_NAME))
    positive("WT180", "one standalone teaching-format week under the 2026-10-02 activation, in its "
                      "authority world, end to end: a "
                      "request naming neither pin resolves from the 2026-10-02 epoch (the selector bound "
                      "by identity, the epoch by path and digest, both profiles by the epoch's exact "
                      "four facts), its approval summary asks the one question, the approval is "
                      "recorded, production prints and delivers the clean PDF, and the package checks",
             _in_october(_standalone))

    def _first_pair_refused(mutation):
        def run():
            _need_format()
            _live_activation()
            input_root = copy_input_world(base, "input-first-pair")
            plan = teaching_request(input_root, os.path.join(base, "homes", "first-pair-guide"),
                                    os.path.join(base, "delivered", "first-pair.pdf"), inherit=False)
            ACTIVATION_MUTATIONS[mutation](plan)
            wig.resolve_plan(plan, input_root)
        return run
    negative("WT181", "under the 2026-10-02 activation, in its authority world, a NEW plan naming the "
                      "first format's exact pair "
                      "(0.6.0/0.3.0, by id, version, path, and digest) is refused as an unselected "
                      "profile: the selection gate admits only the 2026-10-02 epoch's pair",
             "UNSELECTED PROFILE", _in_october(_first_pair_refused("name the first format's pair")))

    def _r1_plan_still_verifies():
        _need_format()
        _live_activation()
        root = r1_current_authority_world(os.path.join(base, "r1-world"))
        input_root = copy_input_world(base, "input-r1", first_format_input=True)
        target = os.path.join(base, "homes", "r1-guide")
        delivery = os.path.join(base, "delivered", "r1.pdf")
        request_path = os.path.join(input_root, "plan.weekly_guide.yml")
        _write(request_path, yaml.safe_dump(_first_format_request(input_root, target, delivery),
                                            sort_keys=False))
        with _Under(root):
            out = wig.prepare_plan(request_path, input_root)
            approval = wig.record_approval(out["resolved"], input_root, "Casey Quill", "approved")
            doc = _yaml(os.path.join(FIXTURES, "guide_document.week05.yml"))
            doc.pop("expect_error_contains", None)
            doc["plan_ref"] = os.path.basename(out["resolved"])
            doc["plan_digest"] = out["digest"]
            doc_path = os.path.join(input_root, "guide_document.first-format.yml")
            _write(doc_path, yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))
            first = wig.produce(out["resolved"], approval, doc_path, input_root)
            assert first.get("idempotent") is False, first
        bound = _yaml(out["resolved"])
        assert bound["default_authority"]["epoch"]["decision_id"] == R1_CURRENT_EPOCHS[0][0], \
            bound["default_authority"]["epoch"]
        assert bound["profile"]["ref"] == "template_profile:instructor_guide_weekly_guide"
        # back under the 2026-10-02 activation: the plan re-measures the r1 epoch it bound, by path and
        # digest, and resolves to the same identity; its package checks; production recognizes it
        assert wig.ROOT == _october(base) and pkg_check.ROOT == _october(base)
        again = wig.resolve_plan(copy.deepcopy(bound), input_root)
        again = {k: v for k, v in again.items() if not str(k).startswith("_")}
        assert wig.plan_digest(again) == out["digest"], "the r1-bound plan does not re-resolve identically"
        problems = pkg_check.validate_path(target, expected_target=target)
        assert not problems, problems[:3]
        recognized = wig.produce(out["resolved"], approval, doc_path, input_root)
        assert recognized.get("idempotent") is True, recognized
    positive("WT182", "a first-format plan resolved, approved, and produced where the 2026-08-29-r1 "
                      "epoch is current still verifies under the 2026-10-02 activation, in its "
                      "authority world: it re-resolves to "
                      "the same identity because the epoch it bound is re-measured, its package checks, "
                      "and production recognizes it rather than rebuilding it",
             _in_october(_r1_plan_still_verifies))


# --- the obligation probe reads grading, not quantities (CURR-WEEKLY-GUIDE-OBLIGATION-SCREEN-V01-001)
# "Worth" and a number declare an obligation only when a grading unit follows the number directly.
# MISSION.md section 2's table through the teaching document checker's quick-check screen (WT183 to
# WT194); validate_v3_weekly_instructor_guide.py carries it through the other consumers (WG293 to
# WG337). The sentence replaces quick check o3's question, whose arithmetic evidence keeps the
# number rules quiet. The quick check's graded-work list answers before the pattern for a sentence
# that names an exit ticket, a quiz, or a midterm, so the pattern cannot see three of the table's
# sentences here: the negatives carry their units in sentences that name no graded work, and WT194
# records how the three are refused.
QUICK_CHECK_OBLIGATION_REFUSE = (
    ("It is worth 20 points.", "worth 20"),  # the table's "The quiz is worth 20 points."
    ("Each problem is worth 4.5 points.", "worth 4"),
    ("Each one is worth 2 pts.", "worth 2"),  # "Each exit ticket is worth 2 pts."
    ("It is worth 20%.", "worth 20"),  # "The midterm is worth 20%."
    ("The project is worth 15 percent of the course grade.", "worth 15"),
    ("This lab is worth 1 credit.", "worth 1"),
)
QUICK_CHECK_GRADED_WORDS = (("The quiz is worth 20 points.", "quiz"),
                            ("Each exit ticket is worth 2 pts.", "exit ticket"),
                            ("The midterm is worth 20%.", "midterm"))
QUICK_CHECK_OBLIGATION_PASS = ("about eight years younger, worth 4.16 mm Hg",
                               "worth 0.5 mm Hg at every age", "a gap worth 2 percentage points",
                               "worth 1.3 days", "ten more minutes worth the same 0.5 mm Hg")


def _quick_check_question(sentence):
    return lambda d: _check(d, "o3").update({"question": sentence})


def _quick_check_where(doc):
    return "quick_checks[%d].question" % [q["objective_scope"] for q in doc["quick_checks"]].index("o3")


def _quick_check_admits(world, sentence):
    """The quick-check screen does not read the sentence as graded work. The one other rule that reads it
    is the assessment-separation screen, whose own probe refuses "worth" and a digit in drafted text as a
    scoring fact; that probe is not this pattern and is unchanged, so the case names it exactly and
    requires nothing else."""
    def run():
        _need_format()
        doc = copy.deepcopy(world["doc"])
        _quick_check_question(sentence)(doc)
        problems = _validate(world, doc=doc)
        graded = [p for p in problems if p.startswith("GRADED WORK")]
        assert not graded, graded
        scoring = re.search(r"\bworth\s+\d", sentence)
        if scoring:
            assert len(problems) == 1 and \
                problems[0].startswith("%s carries a scoring fact" % _quick_check_where(doc)) and \
                "(%r)" % scoring.group(0) in problems[0], problems
        else:
            assert not problems, problems
    return run


def _graded_words_answer_first(world):
    def run():
        _need_format()
        for sentence, word in QUICK_CHECK_GRADED_WORDS:
            doc = copy.deepcopy(world["doc"])
            _quick_check_question(sentence)(doc)
            graded = [p for p in _validate(world, doc=doc) if p.startswith("GRADED WORK")]
            assert len(graded) == 1 and \
                graded[0].startswith("GRADED WORK: %s says %r" % (_quick_check_where(doc), word)), graded
    return run


def _obligation_screen_cases(world):
    where = _quick_check_where(world["doc"])
    for n, (sentence, phrase) in enumerate(QUICK_CHECK_OBLIGATION_REFUSE):
        needle = "GRADED WORK: %s says %r" % (where, phrase)
        negative("WT%d" % (183 + n), "a quick check whose question says %r refuses as graded work, "
                 "quoting %r" % (sentence, phrase), needle,
                 _refuses(world, _quick_check_question(sentence), needle))
    for n, sentence in enumerate(QUICK_CHECK_OBLIGATION_PASS):
        positive("WT%d" % (189 + n), "a quick check whose question says %r is not read as graded work; "
                 "%s" % (sentence, "the assessment-separation screen's own probe still reads its "
                                   "'worth' and digit as a scoring fact, unchanged" if
                         re.search(r"\bworth\s+\d", sentence) else "the record validates"),
                 _quick_check_admits(world, sentence))
    positive("WT194", "in a quick check, the three table sentences that name an exit ticket, a quiz, or a "
                      "midterm refuse as graded work by that word, which the quick check's graded-work "
                      "list finds before the pattern is consulted", _graded_words_answer_first(world))


if __name__ == "__main__":
    sys.exit(main())
