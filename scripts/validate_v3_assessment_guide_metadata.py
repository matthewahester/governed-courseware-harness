#!/usr/bin/env python3
"""validate_v3_assessment_guide_metadata — the dedicated synthetic validator of assessment metadata
feeding instructor-guide planning (mission CURR-ASSESSMENT-GUIDE-METADATA-V01-001, 2026-09-12).

WHAT IT PROVES, end to end and in one isolated temporary world: a REAL producer run — the
Assessment Production-owned planning export over a synthetic Assessment Program that was planned
and approved through the program kernel's own seams — writes a serialized grammar 0.3.0 projection;
the ACTUAL weekly guide consumer binds that file, derives per-meeting time plans from the guide's
declared allocations and the export's planned durations, discloses them in the approval summary,
composes them onto the page, prints the page, and the printed text carries the displayed pacing.
Around that spine: the exporter's read allowlist is proven by intercepting every file-open and
directory-enumeration primitive during the real export over a program root planted with the
committed forbidden-file sentinels; the fall-break case exports the program's calendar week 5 as
the schedule's teaching week 4; and the named regressions each refuse for exactly their reason —
wrong course/term, stale or substituted sources (plan, approval, calendar, edited export), calendar
conflicts, missing duration, absent optional and required metadata, forbidden fields, timing
mismatch (12 set aside for a planned 15), an overfilled meeting, an unmeasurable meeting, a page
whose displayed pacing disagrees with the plan, and historical compatibility (a 0.1.0 projection
and an allocation-free plan resolve to records with no timing key and a page with no timing block).

ISOLATION: the whole world lives under one system temporary directory; the weekly kernel's attempt
history seam is re-pointed there and restored; no Assessment Program is PRODUCED (planning and
approval only, so no program ledger is written); nothing inside the repository is written, and
`git status --porcelain` is proven byte-identical before and after. A render REQUIRES the locally
installed print engine and the PDF tools; a missing dependency FAILS this validator, never a skip.
Exit 0 = clean; prints RESULT: N ERROR. Evidence, not certification.

CORRECTED at CURR-ASSESSMENT-GUIDE-METADATA-V01-002 (2026-09-12) for the four review findings:
(1) the EXECUTION BOUNDARY — the synthetic program world binds `syllabus_like` (the status the
ordinary program surface refuses) and resolves under the in-process synthetic-fixture scope; every
positive export runs through the in-process synthetic evaluation path and every guide through the
kernel's in-process synthetic seam; the normal CLI entry and --verify are proved INACTIVE (refusing
before a single input is opened, under the same open/enumeration audit) and the ordinary consumer
path is proved to refuse every export; a synthetic authority root proves the activation gate's
positive grammar and that the two admission sets stay disjoint even once activated; (2) WORKLOAD
versus CLASSROOM ALLOCATION — an 80-minute homework the program places on Friday is out-of-class
workload that takes no class time, an undeclared setting stays explicit, and the placement rules
per setting; (3) the DISPLAYED PACING — prose-only changes to the existing flow ("quiz first, about
12 minutes") beside a correct structured block refuse at production, teaching time that overfills
the meeting refuses, unreadable time claims refuse and are never reported as checked, and the run
report states each meeting's verdict; (4) BYTE-EXACT VERIFICATION — unchanged bytes verify and
report the digest of the file read, an LF-to-CRLF conversion and a content edit refuse.

CORRECTED at CURR-ASSESSMENT-GUIDE-METADATA-V01-003 (2026-09-13) for the one open finding of the
V01-002 review (finding 3, partial): the displayed-pacing scan reads EVERY printed text the
document checker enumerates — point-of-use cues, the guide-scoped roles' claims, rendered open
questions, visual strings, labels, theme, footer, lead — never the flow prose alone; a
guide-level time claim naming an allocated assessment is held to that allocation and one naming
none is carried in the report as NOT checked against any meeting; and each verdict names what was
read (AGM120-131, beside the V01-002 prose cases AGM100-106 and the recomposed report AGM34).

EXTENDED at CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 (2026-09-22): (a) the named-assessment rule
on a meeting WITHOUT a time plan — a named figure is held to that assessment's own allocation, an
unreadable or doubly-named one is unverifiable, and the report separates the meeting's unchecked
time from the named claims that agreed and the timed sentences not checked (AGM132-AGM136); (b) the
Instructor Guide Program over the ACTUAL producer's exports of the same approved synthetic program
(AGM140-AGM159): the two-week corpus, allocations carried exactly into the resolved inventory and
the derived children, the weekly kernel's derivations and refusals surfaced through the Program,
the summary's plain disclosure, the one approval's binding, drift after approval, parent privacy,
production with a failure between the children and resumption, recognition, and the report seam —
every seam reached with the in-process keyword while the ordinary path refuses.

CORRECTED at CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002 (2026-09-23): the weekly package check
admits the one EARLIER run-report composition beside the current one, exactly and never mixed
(AGM160-AGM164) — an exact earlier report validates; every departure from both compositions refuses
for the report alone; a report mixing the two wordings refuses; a named timing contradiction refuses
whichever wording the report carries; and the kernel's own recognition reaches the repaired check.

ACTIVATED at CURR-ASSESSMENT-GUIDE-TIMING-INTEGRATION-ACTIVATION-V01-001 (2026-09-23): Matt Hester's
owner activation of the producer seam is recorded, so the governed root now corroborates it (AGM05)
and every guarantee that used to be proved against an inactive governed root is proved against an
EXPLICITLY INACTIVE, owned authority copy instead — the gate's refusal (AGM05), the real CLI's
refusal from an execution copy of the scripts (AGM13), refusal before any read (AGM80), and the
ordinary consumer's refusal (AGM84) — while copies of the actual owner record refuse every drift and
malformation (AGM165). The ORDINARY path is then proved on the actual activation, with no in-process
keyword and no authority override, over the official-shaped synthetic program (its bound syllabus
status is `syllabus`; every word, date, and approval is invented): the real CLI exporter and its
--verify (AGM166), the four-file boundary and the producer check's re-derivation (AGM167), the
ordinary weekly plan (AGM168), its production and recognition (AGM169), and the ordinary Instructor
Guide Program's plan, approval, production, recognition, and report (AGM170-AGM171) — each still
refusing a synthetic evaluation export, which the in-process seam alone admits.

THE FIRST FORMAT'S AUTHORITY WORLD (2026-10-02, CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001 integration and
activation). The repository's weekly default is now the teaching format, which leaves graded work out of
the guide. Every guide here is a first-format guide that consumes assessment metadata, so the whole
battery runs under an r1-current authority world (the selector as it stood at canonical 639caf7 and byte
copies of every template profile, the instructor-guide decision records, and the Program runbook and
policy), built in the same temporary directory, with the weekly kernel's and the
weekly package checker's ROOT re-pointed there for the battery and restored afterward (AGM172).

CURR-HARNESS-V1-AUDIT-FIX-001 (2026-12-12): --verify takes only what verifying reads (the note, the
plan, the input root, and the schedule); --week, --out-dir and --produced-by are required only when a
note is written. Without them the real CLI verifies AGM166's note byte-exact (exit 0), and a write
that omits them is a usage error (exit 2) that names them and writes nothing (AGM173).
"""
import builtins
import copy
import hashlib
import io
import json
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
import _assessment_program as prog  # noqa: E402
import _assessment_program_guide_export as exporter  # noqa: E402
import _instructor_guide_program as igp  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import _weekly_instructor_guide as wig  # noqa: E402
import check_assessment_program_guide_planning_export as export_check  # noqa: E402
import check_instructor_guide_program_documents as pdocs  # noqa: E402
import check_instructor_guide_program_package as ppkg  # noqa: E402
import check_instructor_guide_program_plan_structure as pplan  # noqa: E402
import check_instructor_guide_program_runtime_records as prr  # noqa: E402
import check_weekly_instructor_guide_assessment_projection as proj_check  # noqa: E402
import check_weekly_instructor_guide_default_authority as da_check  # noqa: E402  (the r1-current world)
import check_weekly_instructor_guide_document as doc_check  # noqa: E402
import check_weekly_instructor_guide_package as pkg_check  # noqa: E402
import check_weekly_instructor_guide_plan_structure as plan_check  # noqa: E402
import check_weekly_instructor_guide_print_profile as print_check  # noqa: E402
import check_weekly_instructor_guide_profile as profile_check  # noqa: E402

ROOT = os.path.dirname(HERE)
WIG_FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")
AP_FIXTURES = os.path.join(ROOT, "examples", "assessment_program_fixtures")
AGM_FIXTURES = os.path.join(ROOT, "examples", "assessment_guide_metadata_fixtures")
# the two-week Instructor Guide Program corpus of CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001
IGP_TIMING_FIXTURES = os.path.join(ROOT, "examples", "instructor_guide_program_fixtures",
                                   "assessment_timing_v01")
CLI = os.path.join(HERE, "assessment_production_cli.py")
# Matt Hester's owner activation of the producer seam (CURR-ASSESSMENT-GUIDE-TIMING-INTEGRATION-
# ACTIVATION-V01-001); the governed contract names exactly this record
ACTIVATION_REL = ("decisions/assessment_production/"
                  "assessment_program_guide_planning_export_activation.2026-09-23.yml")

ERRORS = []
CASES = [0]

_cases = rt.PrintingCases(CASES, ERRORS, detail_excerpt=None, needle_excerpt=400)
ok, fail, positive, negative = _cases.ok, _cases.fail, _cases.positive, _cases.negative
_sha, _read, _write = rt.sha256_file, rt.read_text, rt.write_text


def _write_yaml(path, record):
    _write(path, yaml.safe_dump(record, sort_keys=False, allow_unicode=False, width=100))


def _rmtree(path):
    refused = []

    def _force(func, p, _exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except OSError as exc:
            refused.append("%s (%s)" % (p, exc.__class__.__name__))
    if os.path.isdir(path):
        shutil.rmtree(path, onerror=_force)
    return refused


def _git_status():
    out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True,
                         text=True, timeout=300)
    return out.stdout


# =====================================================================================================
# the r1-current authority world (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, integration and activation)
# =====================================================================================================
# Since the 2026-10-02 owner epoch the repository's current default is the TEACHING FORMAT, which
# leaves graded work out of the guide: a new plan resolved there inherits the teaching pair, refuses
# class-time allocations and a bound planning export, and a plan naming the first format's pair is
# refused as an UNSELECTED PROFILE. Every guide this validator plans, approves, or produces is a FIRST
# format guide that consumes assessment metadata, so the battery runs under an authority world in which
# the 2026-08-29-r1 epoch is current: the selector as it stood at canonical 639caf7 (its pointer and its
# listing put back; the 2026-10-02 entry absent) and byte copies of every record the kernels read
# through ROOT (the template profiles, the instructor-guide decision records as at 639caf7, the Program
# runbook and policy). `main`
# builds it inside this run's temporary world and re-points the weekly kernel's and the weekly package
# checker's ROOT at it for the battery (the Program reads the weekly kernel's); nothing in the
# repository is written. AGM172 records it.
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
ACTIVATION_EPOCH_ID = "weekly_instructor_guide_default_epoch_2026_10_02"
ACTIVATION_EPOCH_REL = "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-10-02.yml"
# the live default since the 2026-12-09 selection (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001): the epoch that
# selects the teaching format's second edition; like the 2026-10-02 epoch, never copied into the r1 world
LIVE_EPOCH_ID = "weekly_instructor_guide_default_epoch_2026_12_09"
LIVE_EPOCH_REL = "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml"
AUTHORITY_ROOT = [None]   # the r1-current world while the battery runs


def r1_current_authority_world(root):
    """Write the r1-current authority world under `root` and return `root`. It holds byte copies of
    every record the kernel and the package checker read through their ROOT: the whole template_profiles
    tree, every decisions/instructor_guide record as it stood at 639caf7 (the 2026-10-02 epoch is not
    copied), and the Program runbook and policy. The selector is the live one with its pointer and its
    listing put back as they stood at 639caf7: each listed epoch keeps its 639caf7 identity, version,
    path, and digest, checked against the live listing and the bytes on disk before anything is copied.
    The world must validate live, or this raises."""
    live = yaml.safe_load(_read(os.path.join(ROOT, *da_check.SELECTOR_RECORD.split("/")))) or {}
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


def _r1_world_case():
    """AGM172: the authority world every case of the battery ran under. Called by `main` after the
    battery, while the world is still in force."""
    def _r1_world_held():
        root = AUTHORITY_ROOT[0]
        assert root and wig.ROOT == root and pkg_check.ROOT == root, \
            "the battery did not run under the r1-current authority world"
        selector = yaml.safe_load(_read(os.path.join(root, *da_check.SELECTOR_RECORD.split("/"))))
        did, ver, rel, sha, _status = R1_CURRENT_EPOCHS[0]
        assert selector["current_epoch"] == {"decision_id": did, "epoch_version": ver, "record": rel,
                                             "sha256": sha}, selector["current_epoch"]
        assert [(e["decision_id"], str(e["epoch_version"]), e["record"], e["sha256"], e["status"])
                for e in selector["known_epochs"]] == list(R1_CURRENT_EPOCHS), selector["known_epochs"]
        for record_rel in [e[2] for e in R1_CURRENT_EPOCHS] + list(R1_WORLD_PINNED):
            assert _sha(os.path.join(root, *record_rel.split("/"))) == \
                _sha(os.path.join(ROOT, *record_rel.split("/"))), "%s is not a byte copy" % record_rel
        for later in (ACTIVATION_EPOCH_REL, LIVE_EPOCH_REL):
            assert not os.path.exists(os.path.join(root, *later.split("/"))), \
                "a later epoch (%s) is in the r1-current world" % later
        assert not da_check.validate_live(root), da_check.validate_live(root)[:3]
        live = yaml.safe_load(_read(os.path.join(ROOT, *da_check.SELECTOR_RECORD.split("/"))))
        assert live["current_epoch"]["decision_id"] == LIVE_EPOCH_ID, live["current_epoch"]
    positive("AGM172", "every case of the battery ran under the r1-current authority world: the "
                       "selector as it stood at canonical 639caf7 (the 2026-08-29-r1 epoch current, the "
                       "three epochs it listed at their exact identities, versions, paths, and digests) "
                       "and byte copies of every record the kernels read (the template profiles, the "
                       "instructor-guide decision records, the Program runbook and policy), "
                       "re-pointed for the weekly kernel and "
                       "the weekly package checker; the world validates live, and the repository's own "
                       "default is the 2026-12-09 second-edition epoch", _r1_world_held)


# =====================================================================================================
# the synthetic Assessment Program world (planned and approved, never produced)
# =====================================================================================================
def _declarations(break_term, declare_settings=True):
    """The STAT 20100 structured declarations over the committed synthetic syllabus. Every quote
    is verbatim from the fixture. The break-term variant declares the five no-class days of the
    fall break so the program's arithmetic calendar keeps week 4 while its universe expands
    nothing into it. V01-002: each family (except the deferred final) declares WHERE its graded
    work happens, on the syllabus's own words; declare_settings=False leaves every family
    undeclared, which is the explicit state the corrective must carry through."""
    weeks = [{"week": n + 1, "start_date": d, "label": lab} for n, (d, lab) in enumerate((
        ("2099-08-24", "Data and evidence"), ("2099-08-31", "Study design"),
        ("2099-09-07", "Summaries"), ("2099-09-14", "Fall break" if break_term else "Comparisons"),
        ("2099-09-21", "Comparing two groups"), ("2099-09-28", "Association"),
        ("2099-10-05", "Synthesis")))]
    if break_term:
        no_class = [{"date": "2099-09-%02d" % d, "note": "fall break",
                     "evidence": "There is no class on 2099-09-14, 2099-09-15, 2099-09-16, "
                                 "2099-09-17, or 2099-09-18, the fall break week."}
                    for d in (14, 15, 16, 17, 18)]
    else:
        no_class = [{"date": "2099-09-07", "note": "no class that Monday",
                     "evidence": "There is no class on 2099-09-07."}]
    settings = {
        "exit_tickets": {"value": "in_class", "evidence": "Exit tickets are completed in class."},
        "weekly_quizzes": {"value": "in_class", "evidence": "Quizzes are taken in class."},
        "homework": {"value": "out_of_class", "evidence": "Homework is completed outside class."},
        "midterm": {"value": "in_class", "evidence": "The midterm sitting is held in class."},
    }
    declared = {
        "families": [
            {"family_key": "exit_tickets", "syllabus_name": "Exit tickets",
             "document_family": "exit_ticket",
             "weight": {"percent": 20,
                        "evidence": "Exit tickets are worth 20 percent of the course grade."},
             "cadence": {"kind": "recurring_weekdays", "weekdays": ["monday"], "weeks": "all",
                         "evidence": "Exit tickets are collected each Monday.",
                         "corroboration": "mechanical"},
             "allowed_resources": [], "drop_policy_note": "the lowest two are dropped"},
            {"family_key": "weekly_quizzes", "syllabus_name": "Weekly quizzes",
             "document_family": "quiz_exam",
             "weight": {"percent": 20,
                        "evidence": "Weekly quizzes are worth 20 percent of the course grade."},
             "cadence": {"kind": "weekly", "weekday": "friday", "weeks": "all",
                         "evidence": "A quiz closes each week on Friday.",
                         "corroboration": "mechanical"},
             "allowed_resources": ["a basic calculator"]},
            {"family_key": "homework", "syllabus_name": "Homework",
             "document_family": "problem_set",
             "weight": {"percent": 20,
                        "evidence": "Homework is worth 20 percent of the course grade."},
             "cadence": {"kind": "approximately_biweekly", "weekday": "friday",
                         "interval_weeks": 2, "start_week": 2, "weeks": "all",
                         "evidence": "Homework is assigned every two weeks on Friday.",
                         "corroboration": "mechanical"},
             "allowed_resources": []},
            {"family_key": "midterm", "syllabus_name": "Midterm exam",
             "document_family": "quiz_exam",
             "weight": {"percent": 20,
                        "evidence": "The midterm exam is worth 20 percent of the course grade."},
             "cadence": {"kind": "explicit_dates", "dates": ["2099-10-02"],
                         "evidence": "The midterm sitting is held on 2099-10-02.",
                         "corroboration": "mechanical"},
             "allowed_resources": []},
            {"family_key": "final_exam", "syllabus_name": "Final exam",
             "document_family": "quiz_exam",
             "weight": {"percent": 20,
                        "evidence": "The final exam is worth 20 percent of the course grade."},
             "cadence": {"kind": "ambiguous",
                         "unresolved_reason": "the registrar sets the final exam period after "
                                              "the syllabus is issued",
                         "evidence": "The final exam period is scheduled by the registrar "
                                     "after this syllabus is issued.",
                         "corroboration": "human_interpreted",
                         "interpretation_note": "The final exam period is scheduled by the "
                                                "registrar after this syllabus is issued."},
             "allowed_resources": []},
        ],
        "calendar": {
            "term_start": "2099-08-24", "term_end": "2099-10-09",
            "term_evidence": ["Classes begin 2099-08-24.", "Classes end 2099-10-09."],
            "weeks": weeks,
            "no_class_dates": no_class,
        },
    }
    if declare_settings:
        for family in declared["families"]:
            if family["family_key"] in settings:
                family["setting"] = dict(settings[family["family_key"]])
    return declared


def _doctrine(families, produced):
    shape = {"exit_tickets": ("formative_check", "light"),
             "weekly_quizzes": ("formative_check", "moderate"),
             "homework": ("homework_problem_set", "deep"),
             "midterm": ("exam", "moderate"),
             "final_exam": ("exam", "moderate")}
    roles, outcomes = {}, []
    for n, family in enumerate(families, 1):
        role_name, depth = shape[family]
        role = {"depth_level": depth, "assessment_role": role_name,
                "deep_practice": depth in ("deep", "cumulative")}
        if role["deep_practice"]:
            role.update({"substantive_task_count": 4,
                         "production_mode": "multi_step_computation",
                         "role_signals": ["multi_step_computation", "evidence_based_argument"]})
        roles[family] = role
        outcomes.append({"outcome_id": "o%d" % n, "covered_by_family": family,
                         "evidence_role": "primary" if role["deep_practice"] else "supporting"})
    support = []
    if "midterm" in produced and "homework" in produced:
        support.append({"exam_family": "midterm", "supported_by_family": "homework"})
    return {
        "ecology": {"mode": "full_course", "deep_practice_floor": 0,
                    "homework_equivalent_count": 0, "consecutive_light_weeks_max": 60,
                    "exam_support": support, "waivers": []},
        "depth_roles": roles,
        "coverage": {"outcomes": outcomes, "orphans": {"outcomes_without_assessment": []}},
        "validity": {"mode": "intentionally_absent",
                     "rationale": "this drafting path holds no rendered semantic review because "
                                  "a reviewer must read each finished assessment, so the retained "
                                  "validity doctrine is deliberately not performed here"},
    }


class ProgramWorld:
    """One synthetic STAT 20100 program: fixtures copied into a scratch input root, a private
    target beside it, planned and approved through the program kernel's own seams.

    V01-002: the world binds `syllabus_like` — the syllabus status the ordinary program-plan
    command REFUSES to resolve — and resolves under the kernel's in-process synthetic-fixture
    scope, so its resolved, approved plan is STRUCTURALLY a synthetic regression world. The
    `official=True` variant binds an official `syllabus` status over the very same invented
    words, dates, and paths; it exists only to prove that the synthetic evaluation path refuses
    a program that could be real, whatever it looks like."""

    def __init__(self, base, name, *, break_term=False, homework_start_week=2,
                 quiz_title="Week {week} quiz", official=False, declare_settings=True):
        import _assessment_program_cadence as cadence_model
        self.official = bool(official)
        self.dir = os.path.join(base, name)
        self.inputs = os.path.join(self.dir, "session-inputs")
        self.target = os.path.join(self.dir, "draft-homes", "program")
        os.makedirs(os.path.join(self.inputs, "course_sources"))
        os.makedirs(os.path.join(self.dir, "draft-homes"), exist_ok=True)
        syllabus = "syllabus.stat20100_break_term.md" if break_term else \
            "syllabus.stat20100_program.md"
        shutil.copy(os.path.join(AGM_FIXTURES, syllabus), os.path.join(self.inputs, "syllabus.md"))
        for source in ("unit-notes.md", "outcomes.md"):
            shutil.copy(os.path.join(AP_FIXTURES, "course_sources", source),
                        os.path.join(self.inputs, "course_sources", source))
        declared = _declarations(break_term, declare_settings)
        for f in declared["families"]:
            if f["family_key"] == "homework":
                f["cadence"]["start_week"] = homework_start_week
        universe, _ex = cadence_model.expand_universe(declared)
        artifacts = []
        titles = {"exit_tickets": "Exit ticket", "weekly_quizzes": quiz_title,
                  "homework": "Homework set {week}", "midterm": "Midterm sitting",
                  "final_exam": "Final sitting"}
        for occurrence in universe:
            key = occurrence["family_key"]
            oid = occurrence["occurrence_id"]
            aid = oid.replace("_", "-")
            title = titles[key].replace("{week}", str(occurrence.get("week")))
            if occurrence.get("unresolved"):
                artifacts.append({"artifact_id": aid, "family_key": key, "occurrence_id": oid,
                                  "title": title, "disposition": "defer",
                                  "defer_reason": "the syllabus does not pin this sitting down"})
            elif key == "midterm":
                artifacts.append({"artifact_id": aid, "family_key": key, "occurrence_id": oid,
                                  "title": title, "disposition": "hold",
                                  "hold_reason": "held by the synthetic regression"})
            else:
                minutes = {"exit_tickets": 10, "weekly_quizzes": 15, "homework": 80}[key]
                artifacts.append({
                    "artifact_id": aid, "family_key": key, "occurrence_id": oid,
                    "title": title, "disposition": "produce",
                    "purpose": "a synthetic check of the week's idea",
                    "coverage": {"units": ["Week %s" % occurrence["week"]],
                                 "topics": ["cases and variables"],
                                 "outcomes": ["identify cases and variables"]},
                    "alignment_source_ids": ["unit-notes", "outcomes"],
                    "expectations": {"student_time_minutes": minutes,
                                     "item_count": 2 if key == "weekly_quizzes" else 1,
                                     "item_types": ["short_written"]},
                    "balance": {"interpretation": "heavy", "computation": "none",
                                "visual_reasoning": "none", "explanation": "light",
                                "transfer": "none"},
                    "allowed_resources": [],
                    "response": {"medium": "on_paper", "response_space_policy": "inherit"},
                    **({"document_structure": {
                        "profile": "template_profile:assessment_document_anatomy_quiz_compact",
                        "version": "0.1.0"}} if key == "weekly_quizzes" else {})})
        produced = {a["family_key"] for a in artifacts if a["disposition"] == "produce"}
        titles_by = {"unit-notes": "STAT 20100 synthetic unit notes",
                     "outcomes": "STAT 20100 synthetic outcome statements"}
        self.request = {
            "schema_type": "assessment_program_plan",
            "plan_id": "app-stat20100-%s" % name,
            "kernel_version": "0.1.0",
            "course": {"title": "Foundations of Statistical Reasoning", "label": "STAT 20100",
                       "term": "Fall 2099"},
            "syllabus": {"path": "syllabus.md", "sha256": _sha(os.path.join(self.inputs, "syllabus.md")),
                         "status": "syllabus" if self.official else "syllabus_like"},
            "syllabus_declarations": declared,
            "doctrine": _doctrine([f["family_key"] for f in declared["families"]], produced),
            "public_sources": [
                {"source_id": sid, "title": titles_by[sid], "role": role, "access": "local_file",
                 "path": "course_sources/%s.md" % sid,
                 "sha256": _sha(os.path.join(self.inputs, "course_sources", "%s.md" % sid))}
                for sid, role in (("unit-notes", "coverage_basis"), ("outcomes", "outcome_basis"))],
            "program": {"title": "STAT 20100 assessment plan",
                        "purpose": "the complete set of student-facing drafts for the synthetic "
                                   "course, planned from the official syllabus"},
            "artifacts": artifacts,
            "assumptions": ["quiz timing was read from the graded-work section"],
            "ambiguities": ["the registrar had not set the final exam period"],
            "target_root": self.target.replace("\\", "/"),
            "ceiling": {"draft_only": True, "no_publication": True, "no_lms": True,
                        "no_release": True, "no_answer_material": True},
        }
        _write_yaml(os.path.join(self.inputs, "program.yml"), self.request)
        self.prepared = None
        self.approval = None

    def plan(self):
        # the in-process synthetic-fixture scope is what admits syllabus_like; the official
        # variant resolves exactly as a real program would
        self.prepared = prog.prepare_program("program.yml", self.inputs,
                                             synthetic_fixture_scope=not self.official)
        self.resolved_rel = os.path.basename(self.prepared["resolved_plan"])
        self.digest = self.prepared["plan_digest"]
        return self.prepared

    def approve(self):
        # a CLEARLY SIMULATED approval through the kernel's own recording seam — the same
        # fixture mechanism the Assessment Program validator uses; nothing here is real
        self.approval = prog.record_program_approval(self.resolved_rel, self.inputs,
                                                     "Morgan Reviewer", response="approved",
                                                     approved_on="2099-09-01")
        return self.approval

    def plant_sentinels(self):
        """The committed forbidden-file sentinels, planted inside the program root and its
        target root exactly where private material would stand."""
        src = os.path.join(AGM_FIXTURES, "forbidden_sentinels")
        for dirpath, _dirs, files in os.walk(src):
            for fn in files:
                rel = os.path.relpath(os.path.join(dirpath, fn), src)
                if rel.startswith("assessments"):
                    dst = os.path.join(self.target, rel)
                else:
                    dst = os.path.join(self.inputs, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(os.path.join(dirpath, fn), dst)


class OpenAudit:
    """Intercept EVERY file-open and directory-enumeration primitive a Python process has, so the
    exporter's read set is observed rather than reported by the exporter itself."""

    def __init__(self):
        self.opened = []
        self.enumerated = []
        self._saved = {}

    def __enter__(self):
        real_open = builtins.open
        real_io_open = io.open
        audit = self

        def spy_open(file, mode="r", *args, **kwargs):
            if "w" not in str(mode) and "a" not in str(mode) and "x" not in str(mode) \
                    and isinstance(file, (str, bytes, os.PathLike)):
                audit.opened.append(os.path.normcase(os.path.abspath(os.fspath(file))))
            return real_open(file, mode, *args, **kwargs)

        def spy_io_open(file, mode="r", *args, **kwargs):
            if "w" not in str(mode) and "a" not in str(mode) and "x" not in str(mode) \
                    and isinstance(file, (str, bytes, os.PathLike)):
                audit.opened.append(os.path.normcase(os.path.abspath(os.fspath(file))))
            return real_io_open(file, mode, *args, **kwargs)

        real_scandir, real_listdir, real_walk = os.scandir, os.listdir, os.walk

        def spy_scandir(path="."):
            audit.enumerated.append(os.path.normcase(os.path.abspath(os.fspath(path))))
            return real_scandir(path)

        def spy_listdir(path="."):
            audit.enumerated.append(os.path.normcase(os.path.abspath(os.fspath(path))))
            return real_listdir(path)

        def spy_walk(top, *args, **kwargs):
            audit.enumerated.append(os.path.normcase(os.path.abspath(os.fspath(top))))
            return real_walk(top, *args, **kwargs)

        self._saved = {"open": real_open, "io_open": real_io_open, "scandir": real_scandir,
                       "listdir": real_listdir, "walk": real_walk}
        builtins.open = spy_open
        io.open = spy_io_open
        os.scandir = spy_scandir
        os.listdir = spy_listdir
        os.walk = spy_walk
        return self

    def __exit__(self, *exc):
        builtins.open = self._saved["open"]
        io.open = self._saved["io_open"]
        os.scandir = self._saved["scandir"]
        os.listdir = self._saved["listdir"]
        os.walk = self._saved["walk"]
        return False


# =====================================================================================================
# the guide world
# =====================================================================================================
def _copy_guide_world(base, name):
    input_root = os.path.join(base, name)
    for sub in ("course_sources", "public_course", "projections", "instructor_input"):
        shutil.copytree(os.path.join(WIG_FIXTURES, sub), os.path.join(input_root, sub))
        for dirpath, dirnames, filenames in os.walk(os.path.join(input_root, sub)):
            for n in dirnames + filenames:
                try:
                    os.chmod(os.path.join(dirpath, n), stat.S_IWRITE)
                except OSError:
                    pass
    return input_root


HOMEWORK_SENTENCE = "Homework sets are assigned every other week and completed outside class."


def _declare_homework_in_guide_world(input_root):
    """The committed weekly fixture syllabus names quizzes and exit tickets only; a temp copy that
    must consume a homework entry gains one sentence, and its plan one inventory fact."""
    path = os.path.join(input_root, "course_sources", "syllabus.md")
    _write(path, _read(path).rstrip("\n") + "\n\n" + HOMEWORK_SENTENCE + "\n")


def _guide_plan(input_root, target_root, delivery_path, projection_rel, allocations=None,
                homework=False):
    plan = yaml.safe_load(_read(os.path.join(WIG_FIXTURES, "plan.weekly_guide.request.yml")))
    s = plan["sources"]
    if homework:
        s["official_syllabus"]["facts"].append({
            "fact_id": "syl-homework", "kind": "assessment_inventory", "family": "homework",
            "statement": "Homework sets are assigned every other week and completed outside class.",
            "evidence": HOMEWORK_SENTENCE})
    s["official_syllabus"]["sha256"] = _sha(os.path.join(input_root, "course_sources", "syllabus.md"))
    s["schedule_calendar"]["sha256"] = _sha(os.path.join(input_root, "course_sources", "schedule.yml"))
    for m in s["public_course"]["members"]:
        m["sha256"] = _sha(os.path.join(input_root, *m["path"].split("/")))
    if projection_rel is None:
        s["assessment_projection"] = {"status": "absent", "reason": "no planning export was made",
                                      "essential": False}
    else:
        s["assessment_projection"] = {"status": "available", "path": projection_rel,
                                      "sha256": _sha(os.path.join(input_root, *projection_rel.split("/")))}
    s["instructor_input"]["sha256"] = _sha(
        os.path.join(input_root, "instructor_input", "teaching_decisions.yml"))
    plan["profile"]["record_sha256"] = _sha(
        os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_guide.yml"))
    plan["print_profile"]["record_sha256"] = _sha(
        os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_guide_print.yml"))
    plan["target_root"] = target_root
    plan["delivery"] = {"clean_pdf_path": delivery_path}
    if allocations is not None:
        plan[plan_check.TIMING_REQUEST_KEY] = allocations
    return plan


def _guide_document(plan_ref, plan_digest, time_plans=None, refs=None):
    doc = yaml.safe_load(_read(os.path.join(WIG_FIXTURES, "guide_document.week05.yml")))
    doc.pop("expect_error_contains", None)
    doc["plan_ref"] = plan_ref
    doc["plan_digest"] = plan_digest
    if refs is not None:
        # the fixture cites the 0.1.0 fixture's identities; retarget every projection citation
        # onto the export's identities (same families, same placements)
        mapping = dict(zip(["wk05-exit-ticket-1", "wk05-quiz-1"], refs))
        for role in doc["roles"]:
            for claim in role.get("claims") or []:
                sref = str(claim.get("source_ref") or "")
                if sref.startswith("projection:"):
                    claim["source_ref"] = "projection:%s" % mapping[sref.split(":", 1)[1]]
        doc["assessment_refs"] = list(refs)
    if time_plans is not None:
        doc[plan_check.TIMING_DERIVED_KEY] = copy.deepcopy(time_plans)
    return doc


ALLOC_OK = [{"assessment_ref": "exit-tickets-w05-mon", "meeting_scope": "monday",
             "sitting_minutes": 10, "transition_minutes": 2},
            {"assessment_ref": "weekly-quizzes-w05-fri", "meeting_scope": "friday",
             "sitting_minutes": 15, "transition_minutes": 3}]


class ProgramTimingWorld:
    """CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001: the two-week synthetic Instructor Guide Program
    over planning exports the ACTUAL producer writes from a planned-and-approved ProgramWorld.

    The corpus (examples/instructor_guide_program_fixtures/assessment_timing_v01) is copied into a
    scratch session input root; for each teaching week the producer's synthetic evaluation path
    writes a grammar 0.3.0 export into that root and its own verification re-derives it
    byte-exact; the request is patched with the real digests, export paths, and the two roots.
    `schedule_edit(text) -> text` changes the calendar BEFORE the exports are placed against it.
    Every program seam is then reached through the Program kernel itself; nothing here derives a
    time plan, a workload block, or a child plan.

    `ordinary=True` (CURR-ASSESSMENT-GUIDE-TIMING-INTEGRATION-ACTIVATION-V01-001) builds the SAME
    world over an official-syllabus program on the ACTIVATED ordinary path: the exports come from
    the producer's normal entry and its verification under the governed root, and preparation,
    approval, and production call the Program without the in-process keyword. The default is the
    synthetic world, unchanged."""

    WEEKS = (1, 2)

    def __init__(self, base, name, program, homes, delivered, produced_on="2099-08-20",
                 schedule_edit=None, ordinary=False):
        self.name = name
        self.program = program
        self.ordinary = bool(ordinary)
        self.input = os.path.join(base, name)
        for sub in ("course_sources", "public_course", "instructor_input"):
            shutil.copytree(os.path.join(IGP_TIMING_FIXTURES, sub), os.path.join(self.input, sub))
        for dirpath, dirnames, filenames in os.walk(self.input):
            for n in dirnames + filenames:
                try:
                    os.chmod(os.path.join(dirpath, n), stat.S_IWRITE)
                except OSError:
                    pass
        self.schedule = os.path.join(self.input, "course_sources", "schedule.yml")
        if schedule_edit is not None:
            _write(self.schedule, schedule_edit(_read(self.schedule)))
        # SHORT names on purpose: each child's render scratch nests beneath the target
        self.target = os.path.join(homes, name)
        self.delivery = os.path.join(delivered, name)
        out_dir = os.path.join(self.input, "projections")
        os.makedirs(out_dir)
        self.exports = {}
        export = exporter.export_guide_planning if self.ordinary else \
            exporter.evaluate_export_synthetic
        verify = exporter.verify_export if self.ordinary else exporter.verify_export_synthetic
        for week in self.WEEKS:
            result = export(program.resolved_rel, program.inputs, self.schedule, week, out_dir,
                            produced_by="Robin Vale", produced_on=produced_on)
            verified = verify(result["export"], program.resolved_rel, program.inputs,
                              self.schedule)
            if not (verified["verified"] and verified["export_sha256"] == result["export_sha256"]):
                raise AssertionError("week %d's export did not re-derive byte-exact" % week)
            self.exports[week] = result
        self.request = self.patched_request()

    def export_rel(self, week):
        return "projections/%s" % os.path.basename(self.exports[week]["export"])

    def patched_request(self):
        plan = yaml.safe_load(_read(os.path.join(IGP_TIMING_FIXTURES, "program.request.yml")))
        s = plan["sources"]
        s["official_syllabus"]["sha256"] = _sha(os.path.join(self.input, "course_sources",
                                                             "syllabus.md"))
        s["schedule_calendar"]["sha256"] = _sha(self.schedule)
        for m in s["public_course"]["members"]:
            m["sha256"] = _sha(os.path.join(self.input, *m["path"].split("/")))
        for w in plan["week_inputs"]:
            w["instructor_input"]["sha256"] = _sha(
                os.path.join(self.input, *w["instructor_input"]["path"].split("/")))
            w["assessment_projection"]["path"] = self.export_rel(w["week"])
            w["assessment_projection"]["sha256"] = self.exports[w["week"]]["export_sha256"]
        plan["target_root"] = self.target.replace("\\", "/")
        plan["delivery"]["clean_pdf_root"] = self.delivery.replace("\\", "/")
        return plan

    def write_request(self, plan=None, name="program.yml"):
        path = os.path.join(self.input, name)
        _write_yaml(path, self.request if plan is None else plan)
        return path

    def prepare(self, plan=None, name="program.yml", synthetic=None):
        synthetic = (not self.ordinary) if synthetic is None else synthetic
        return igp.prepare_plan(self.write_request(plan, name), self.input,
                                synthetic_export_evaluation=synthetic)

    def approve(self, prepared, who="Casey Quill"):
        # a CLEARLY SIMULATED fixture decision through the kernel's own recording seam
        return igp.record_approval(prepared["resolved"], self.input, who, "approved",
                                   approved_on="2099-08-21",
                                   synthetic_export_evaluation=not self.ordinary)

    def emit(self, prepared):
        return {k: v for k, v in igp.load_plan(prepared["resolved"]).items()
                if not str(k).startswith("_")}

    def child_plan(self, emit, week):
        entry = next(e for e in emit["week_inventory"] if e["week"] == week)
        return yaml.safe_load(_read(os.path.join(self.input, entry["child"]["plan_ref"])))

    def write_documents(self, emit, edit=None):
        """The model-drafted documents: each week's corpus document with its resolved child's
        identity and BOTH derived timing blocks copied in exactly (a document carries the plan's
        derivation, never its own). `edit(week, doc)` applies one named drafting variation."""
        entries = []
        for e in emit["week_inventory"]:
            if e["disposition"] != "produce":
                continue
            doc = yaml.safe_load(_read(os.path.join(IGP_TIMING_FIXTURES,
                                                    "guide_document.week%02d.yml" % e["week"])))
            doc["plan_ref"] = e["child"]["plan_ref"]
            doc["plan_digest"] = e["child"]["plan_digest"]
            child = self.child_plan(emit, e["week"])
            for key in (plan_check.TIMING_DERIVED_KEY, plan_check.WORKLOAD_DERIVED_KEY):
                if child.get(key) is not None:
                    doc[key] = copy.deepcopy(child[key])
            if edit is not None:
                edit(e["week"], doc)
            name = "guide_document.week%02d.yml" % e["week"]
            _write_yaml(os.path.join(self.input, name), doc)
            entries.append({"week": e["week"], "path": name,
                            "sha256": _sha(os.path.join(self.input, name)),
                            "child_plan_digest": e["child"]["plan_digest"]})
        path = os.path.join(self.input, "documents.yml")
        _write_yaml(path, {"schema_type": pdocs.SCHEMA,
                           "program_plan_digest": igp.plan_digest(emit), "entries": entries})
        return path

    def produce(self, prepared, approval, docs, **kw):
        kw.setdefault("synthetic_export_evaluation", not self.ordinary)
        return igp.produce(prepared["resolved"], approval, docs, self.input, **kw)


# THE IN-PROCESS SYNTHETIC SEAMS (V01-002). The kernel's ordinary path admits only an ORDINARY
# export, and only while the producer seam is active (it is, since the owner activation of
# 2026-09-23); these wrappers are the only way a guide over a SYNTHETIC EVALUATION export is
# prepared, approved, or produced here, and no CLI reaches the keyword.
def _sprep(plan_path, root, **kw):
    return wig.prepare_plan(plan_path, root, synthetic_export_evaluation=True, **kw)


def _sapprove(resolved, root, who, response, **kw):
    return wig.record_approval(resolved, root, who, response, synthetic_export_evaluation=True, **kw)


def _sproduce(plan, approval, doc, root, **kw):
    return wig.produce(plan, approval, doc, root, synthetic_export_evaluation=True, **kw)


def _synthetic_authority(base, name, *, lifecycle="active", maker="Jordan Hale",
                         status="recorded", seam=None, drift_contract=False, drop_record=False):
    """A SYNTHETIC activation authority root: copies of the real producer contract and check with
    the lifecycle set as asked and a FIXTURE activation record pinning the copies' bytes. It exists
    only to prove the gate's grammar; nothing here touches the governed root. Since the owner
    activation of 2026-09-23 the governed contract is itself active and names Matt Hester's record,
    so the copy re-points that record to its own fixture decision (before, it switched a proposed
    contract on)."""
    root = os.path.join(base, name)
    contract_rel = proj_check.PRODUCER_CONTRACT_REL
    check_rel = proj_check.PRODUCER_CHECK_REL
    record_rel = "decisions/assessment_production/assessment_program_guide_planning_export_activation.2099-01-01.yml"
    for rel in (contract_rel, check_rel):
        dst = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, *rel.split("/")), dst)
    contract_path = os.path.join(root, *contract_rel.split("/"))
    contract_text = _read(contract_path)
    governed_record = "  record: %s\n" % ACTIVATION_REL
    assert "lifecycle: active\n" in contract_text and governed_record in contract_text
    contract_text = contract_text.replace("lifecycle: active\n", "lifecycle: %s\n" % lifecycle, 1)
    contract_text = contract_text.replace(governed_record, "  record: %s\n" % record_rel, 1)
    _write(contract_path, contract_text)
    contract = yaml.safe_load(contract_text)
    record = {
        "schema_type": "integration_seam_activation",
        "activation_id": "planning-export-2099-01-01",
        "seam": seam or proj_check.PRODUCER_CONTRACT_ID,
        "decision_maker": maker,
        "decision_source": "explicit_decision_in_session",
        "decided_on": "2099-01-01",
        "recorded_by": "the synthetic validator (a fixture, not a decision)",
        "status": status,
        "response_verbatim": "synthetic fixture",
        "activates": {
            "contract": {"id": proj_check.PRODUCER_CONTRACT_ID, "version": str(contract.get("version")),
                         "record": contract_rel, "sha256": _sha(contract_path)},
            "check": {"id": proj_check.PRODUCER_CHECK_ID, "version": "synthetic",
                      "record": check_rel, "sha256": _sha(os.path.join(root, *check_rel.split("/")))},
        },
    }
    if not drop_record:
        _write_yaml(os.path.join(root, *record_rel.split("/")), record)
    if drift_contract:
        _write(contract_path, contract_text + "# drifted after activation\n")
    return root


def _inactive_authority(base, name):
    """An EXPLICITLY INACTIVE authority root inside the world (CURR-ASSESSMENT-GUIDE-TIMING-
    INTEGRATION-ACTIVATION-V01-001): the projection checker's own self-test fixture — copies of the
    governed contract and check with the contract's lifecycle and activation record returned to
    their pre-activation values. Every guarantee once proved against the inactive governed root is
    proved here now that the governed root is active; the governed root is never written."""
    root = proj_check._inactive_authority_copy(os.path.join(base, name))
    problems = proj_check.seam_activation_problems(root)
    assert problems and "lifecycle 'proposed'" in problems[0], problems
    return root


def _execution_copy(base, name):
    """An EXECUTION COPY of the operator surface under an explicitly inactive authority: every
    top-level script (the assessment CLI and every module it imports) copied beside the inactive
    authority's two records, so the REAL CLI, run from here, answers exactly as it did before the
    owner activation. Nothing else of the repository is copied; the refusal it must produce comes
    before any other record is read."""
    root = _inactive_authority(base, name)
    scripts = os.path.join(root, "scripts")
    os.makedirs(scripts)
    for fn in sorted(os.listdir(HERE)):
        if fn.endswith(".py") and os.path.isfile(os.path.join(HERE, fn)):
            shutil.copyfile(os.path.join(HERE, fn), os.path.join(scripts, fn))
    if os.path.isdir(os.path.join(HERE, "_gch")):
        shutil.copytree(os.path.join(HERE, "_gch"), os.path.join(scripts, "_gch"),
                        ignore=shutil.ignore_patterns("__pycache__"))
    return root


def _run_battery(base):
    # ---------------- checker self-tests, in process ------------------------------------------------
    for case_id, name, mod in (("AGM01", "projection checker self-test (both grammars)", proj_check),
                               ("AGM02", "planning-export checker self-test", export_check),
                               ("AGM03", "plan checker self-test (timing grammar)", plan_check),
                               ("AGM04", "document checker self-test", doc_check)):
        errs = mod.self_test()
        if errs:
            fail(case_id, name, "; ".join(errs[:3]))
        else:
            ok(case_id, name)

    # ---------------- the producer: a planned and approved synthetic program -------------------------
    program = ProgramWorld(base, "program-a")
    state = {}

    def _plan_and_approve():
        out = program.plan()
        resolved = yaml.safe_load(_read(out["resolved_plan"]))
        weeks = {a["artifact_id"]: a["occurrence"]["week"] for a in resolved["artifacts"]
                 if a.get("occurrence")}
        assert weeks["weekly-quizzes-w05-fri"] == 5 and weeks["exit-tickets-w05-mon"] == 5
        assert "homework-w05-fri" not in weeks, "the base program plans no homework in week 5"
        assert weeks.get("homework-w04-fri") == 4, "homework lands on Fridays now (V01-002)"
        program.approve()
        program.plant_sentinels()
        state["resolved"] = resolved
    positive("AGM10", "the synthetic program is planned and approved through the program kernel's "
                      "own seams, and the forbidden-file sentinels are planted", _plan_and_approve)
    if "resolved" not in state:
        return

    guide_root = _copy_guide_world(base, "guide-a")
    schedule_path = os.path.join(guide_root, "course_sources", "schedule.yml")
    out_dir = os.path.join(guide_root, "projections")

    def _export_under_audit():
        with OpenAudit() as audit:
            result = exporter.evaluate_export_synthetic(
                program.resolved_rel, program.inputs, schedule_path, 5, out_dir,
                produced_by="Robin Vale", produced_on="2099-09-15")
        state["export"] = result
        allow = {os.path.normcase(os.path.abspath(p)) for p in (
            os.path.join(program.inputs, program.resolved_rel),
            os.path.join(program.inputs, "program_approval.%s.yml" % program.digest[:12]),
            os.path.join(program.inputs, "program_summary.%s.md" % program.digest[:12]),
            schedule_path)}
        opened = set(audit.opened)
        # reads of the repository's own governance records (the checkers' canonical profiles and
        # decision records) are not program-root reads; the allowlist is about the program root
        # and the calendar, so anything under the temporary world must be on it — except the
        # export's OWN read-back after the write (V01-002: the bytes on disk are re-read and
        # compared with the bytes written, and the reported digest is theirs)
        world = os.path.normcase(os.path.abspath(base))
        written_export = os.path.normcase(os.path.abspath(result["export"]))
        stray = sorted(p for p in opened if p.startswith(world) and p not in allow
                       and p != written_export)
        assert not stray, "the exporter opened files outside its allowlist: %s" % stray
        assert allow <= opened, "the exporter did not read every allowlisted input: %s" % (
            sorted(allow - opened))
        enumerated = sorted(p for p in set(audit.enumerated) if p.startswith(world))
        assert not enumerated, "the exporter enumerated a directory inside the world: %s" % enumerated
        assert result["written"] is True and result["status"] == "available"
        refs = [(e["assessment_ref"], e["meeting_hint"], e["planned_duration_minutes"], e["family"],
                 e["setting"]) for e in result["entries"]]
        assert refs == [("exit-tickets-w05-mon", "monday", 10, "exit_ticket", "in_class"),
                        ("weekly-quizzes-w05-fri", "friday", 15, "quiz", "in_class")], refs
        record = yaml.safe_load(_read(result["export"]))
        assert record["record_version"] == "0.3.0" and record["week"] == 5
        assert record["execution_scope"] == "synthetic_evaluation"
        assert result["export_sha256"] == _sha(result["export"]), "the digest of the bytes on disk"
        assert os.path.basename(result["export"]) == "assessment_planning_export.week-05.%s-%s.yml" % (
            program.digest[:12], _sha(schedule_path)[:12]), "scoped by plan AND calendar digests"
        assert record["provenance"]["program_plan_digest"] == program.digest
        assert record["provenance"]["program_approval_id"] == program.approval["approval_id"]
        assert record["provenance"]["schedule_sha256"] == _sha(schedule_path)
        text = _read(result["export"]).lower()
        for forbidden in ("2099-09-2", "student_time", "child_plan", "target_root", "disposition",
                          "occurrence", "sentinel", "learning_targets", "preparation_needs",
                          "resource_conditions", "draft-homes", "session-inputs"):
            assert forbidden not in text, "the export carries %r" % forbidden
        assert not proj_check.validate_record(record)
        assert not export_check.validate_path(result["export"], input_root=program.inputs,
                                              plan_rel=program.resolved_rel, schedule=schedule_path)
        held = [x for x in result["not_exported"] if x["artifact_id"] == "midterm-w06-fri"]
        assert held and "hold" in held[0]["reason"], "the held midterm is reported, never exported"
    positive("AGM11", "a REAL synthetic-path export over the sentinel-planted program root opens "
                      "exactly its four allowlisted files, enumerates nothing, and serializes "
                      "identity, family, placement, setting, planned duration, and provenance only",
             _export_under_audit)
    if "export" not in state:
        return
    export_path = state["export"]["export"]

    positive("AGM12", "re-running the export is scoped-immutable recognition (identical bytes, "
                      "nothing rewritten)",
             lambda: (lambda r: (_ for _ in ()).throw(AssertionError("rewrote")) if r["written"]
                      else None)(exporter.evaluate_export_synthetic(
                          program.resolved_rel, program.inputs, schedule_path, 5, out_dir,
                          produced_by="Robin Vale", produced_on="2099-09-15")))

    def _cli_export_and_verify():
        cli_out = os.path.join(base, "cli-out")
        os.makedirs(cli_out, exist_ok=True)  # later cases aim refused and quiet-week exports here
        # BEFORE the owner activation of 2026-09-23 the real CLI refused here from the repository
        # itself. The same real CLI now runs from an EXECUTION COPY of the scripts beside an
        # explicitly inactive authority, and must answer exactly as it did then.
        copy_root = _execution_copy(base, "exec-inactive")
        copy_cli = os.path.join(copy_root, "scripts", "assessment_production_cli.py")
        inactive_out = os.path.join(base, "exec-inactive-out")
        os.makedirs(inactive_out)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        args = [sys.executable, copy_cli, "program-guide-planning-export",
                "--plan", program.resolved_rel, "--input-root", program.inputs,
                "--schedule", schedule_path, "--week", "5", "--out-dir", inactive_out,
                "--produced-by", "Robin Vale"]
        run = subprocess.run(args + ["--produced-on", "2099-09-15"], capture_output=True,
                             text=True, timeout=300, env=env)
        assert run.returncode == 2, (run.returncode, run.stdout[-300:], run.stderr[-300:])
        assert "REFUSED: INACTIVE SEAM" in run.stderr, run.stderr[-400:]
        assert "nothing was read and nothing was written" in run.stderr
        assert os.listdir(inactive_out) == [], "the inactive command wrote into the output folder"
        run = subprocess.run(args + ["--verify", export_path, "--json"], capture_output=True,
                             text=True, timeout=300, env=env)
        assert run.returncode == 2 and "INACTIVE SEAM" in run.stdout, run.stdout[-300:]
        assert '"refused": true' in run.stdout
        assert os.listdir(inactive_out) == []
        # the operator interface itself (the repository's CLI) stays plain, and now says the note is
        # switched on, without implying that a note approves anything or authorizes a course run
        top = " ".join(subprocess.run([sys.executable, CLI, "--help"], capture_output=True,
                                      text=True, timeout=120, env=env).stdout.lower().split())
        for word in ("projection", "digest", "sha256", "schema", "kernel", "runbook"):
            assert word not in top, "the interface leaks %r" % word
        assert "not yet switched on" not in top, "the interface still says it is not switched on"
        for phrase in ("switched on by the course owner on 2026-09-23 for weekly guide planning",
                       "a note approves nothing and authorizes no course run"):
            assert phrase in top, "the interface does not say %r" % phrase
    positive("AGM13", "wherever the seam is not active the operator command and its --verify refuse "
                      "INACTIVE SEAM (exit 2) and write nothing — the REAL CLI run from an execution "
                      "copy of the scripts beside an explicitly inactive authority — and the "
                      "interface stays plain and says the note is switched on for weekly guide "
                      "planning without implying any approval or course run", _cli_export_and_verify)

    # ---------------- stale or substituted sources at the producer -----------------------------------
    positive("AGM14", "a standing export re-derives byte-for-byte from its sources",
             lambda: exporter.verify_export_synthetic(export_path, program.resolved_rel, program.inputs,
                                            schedule_path))

    def _edited_export():
        edited = os.path.join(base, "edited-export.yml")
        _write(edited, _read(export_path).replace("planned_duration_minutes: 15",
                                                  "planned_duration_minutes: 20"))
        exporter.verify_export_synthetic(edited, program.resolved_rel, program.inputs, schedule_path)
    negative("AGM15", "an edited export (planned 15 rewritten as 20) refuses re-derivation",
             "EXPORT DRIFT", _edited_export)

    def _substituted_schedule():
        other = os.path.join(base, "other-schedule.yml")
        _write(other, _read(schedule_path).replace("reading day - no class",
                                                   "reading day; no class"))
        exporter.verify_export_synthetic(export_path, program.resolved_rel, program.inputs, other)
    negative("AGM16", "an export verified against a changed calendar refuses as stale",
             "STALE OR SUBSTITUTED SOURCE", _substituted_schedule)

    program_b = ProgramWorld(base, "program-b", quiz_title="Week {week} check")

    def _substituted_program():
        program_b.plan()
        program_b.approve()
        exporter.verify_export_synthetic(export_path, program_b.resolved_rel, program_b.inputs, schedule_path)
    negative("AGM17", "an export verified against a different (retitled) program refuses as a "
                      "substituted source", "STALE OR SUBSTITUTED SOURCE", _substituted_program)

    def _wrong_course_schedule():
        other = os.path.join(base, "wrong-course-schedule.yml")
        _write(other, _read(schedule_path).replace("course_label: STAT 20100",
                                                   "course_label: STAT 20200"))
        exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs, other, 5,
                                       os.path.join(base, "cli-out"), produced_by="Robin Vale")
    negative("AGM18", "a calendar naming another course refuses before anything is exported",
             "names course 'STAT 20200'", _wrong_course_schedule)

    def _wrong_term_schedule():
        other = os.path.join(base, "wrong-term-schedule.yml")
        _write(other, _read(schedule_path).replace("term: Fall 2099", "term: Spring 2100"))
        exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs, other, 5,
                                       os.path.join(base, "cli-out"), produced_by="Robin Vale")
    negative("AGM19", "a calendar naming another term refuses before anything is exported",
             "names term 'Spring 2100'", _wrong_term_schedule)

    def _unapproved_program():
        program_c = ProgramWorld(base, "program-c")
        program_c.plan()
        exporter.evaluate_export_synthetic(program_c.resolved_rel, program_c.inputs, schedule_path, 5,
                                       os.path.join(base, "cli-out"), produced_by="Robin Vale")
    negative("AGM20", "an unapproved program exports nothing", "no program approval is recorded",
             _unapproved_program)

    def _revoked_program():
        program_d = ProgramWorld(base, "program-d")
        program_d.plan()
        program_d.approve()
        path = os.path.join(program_d.inputs, "program_approval.%s.yml" % program_d.digest[:12])
        _write(path, _read(path) + "revoked: true\n")
        exporter.evaluate_export_synthetic(program_d.resolved_rel, program_d.inputs, schedule_path, 5,
                                       os.path.join(base, "cli-out"), produced_by="Robin Vale")
    negative("AGM21", "a revoked program approval exports nothing", "revoked", _revoked_program)

    def _tampered_plan():
        program_e = ProgramWorld(base, "program-e")
        program_e.plan()
        program_e.approve()
        path = os.path.join(program_e.inputs, program_e.resolved_rel)
        _write(path, _read(path).replace("student_time_minutes: 15", "student_time_minutes: 25"))
        exporter.evaluate_export_synthetic(program_e.resolved_rel, program_e.inputs, schedule_path, 5,
                                       os.path.join(base, "cli-out"), produced_by="Robin Vale")
    negative("AGM22", "a resolved plan edited under its own name refuses (digest scope broken)",
             "does not carry its own canonical digest scope", _tampered_plan)

    negative("AGM23", "a request plan (not the resolved form) is not a supported source",
             "not the resolved form",
             lambda: exporter.evaluate_export_synthetic("program.yml", program.inputs, schedule_path,
                                                    5, os.path.join(base, "cli-out"),
                                                    produced_by="Robin Vale"))

    negative("AGM24", "a teaching week the calendar does not declare refuses",
             "declares no week 9",
             lambda: exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs,
                                                    schedule_path, 9, os.path.join(base, "cli-out"),
                                                    produced_by="Robin Vale"))

    # ---------------- calendar conflicts and the fall-break mapping ----------------------------------
    negative("AGM25", "the program's Friday sittings in the schedule's reading-day week refuse as a "
                      "CALENDAR CONFLICT (no date is moved)", "CALENDAR CONFLICT",
             lambda: exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs,
                                                    schedule_path, 6, os.path.join(base, "cli-out"),
                                                    produced_by="Robin Vale"))

    def _quiet_week():
        result = exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs, schedule_path,
                                                4, os.path.join(base, "cli-out"),
                                                produced_by="Robin Vale", produced_on="2099-09-15")
        record = yaml.safe_load(_read(result["export"]))
        # the base program's week 4 sittings exist (2099-09-14..18 is an ordinary program week),
        # but the schedule fixture's week 4 is 2099-09-14..18 too, so they ARE exported; assert
        # the honest not_applicable shape on a week that truly has nothing instead
        assert record["status"] == "available"
    positive("AGM26", "an ordinary neighbouring week exports its own sittings", _quiet_week)

    program_break = ProgramWorld(base, "program-break", break_term=True)
    break_schedule = os.path.join(AGM_FIXTURES, "schedule.stat20100_break_term.yml")

    def _fall_break():
        program_break.plan()
        program_break.approve()
        resolved = yaml.safe_load(_read(program_break.prepared["resolved_plan"]))
        stamped = {a["artifact_id"]: a["occurrence"] for a in resolved["artifacts"]
                   if a.get("occurrence")}
        assert stamped["weekly-quizzes-w05-fri"]["week"] == 5, "the program's calendar week"
        assert stamped["weekly-quizzes-w05-fri"]["date"] == "2099-09-25"
        assert "weekly-quizzes-w04-fri" not in stamped, "no sitting expands into the break"
        result = exporter.evaluate_export_synthetic(program_break.resolved_rel, program_break.inputs,
                                                break_schedule, 4, os.path.join(base, "cli-out"),
                                                produced_by="Robin Vale", produced_on="2099-09-15")
        record = yaml.safe_load(_read(result["export"]))
        got = {e["assessment_ref"]: (e["week"], e["meeting_hint"]) for e in record["entries"]}
        assert got == {"exit-tickets-w05-mon": (4, "monday"), "weekly-quizzes-w05-fri": (4, "friday")}, \
            "teaching week 4 from the calendar and the occurrence DATE, never the program's week 5: %s" % got
        assert record["week"] == 4 and "week04" in record["projection_id"]
        state["break_export"] = result["export"]
        # and the resolved plan is untouched: the program still says calendar week 5
        again = yaml.safe_load(_read(program_break.prepared["resolved_plan"]))
        assert again == resolved
    positive("AGM27", "FALL BREAK: the program's calendar week 5 (2099-09-21..) exports as the "
                      "schedule's teaching week 4, resolved from the occurrence date; nothing in "
                      "the program is changed to make it fit", _fall_break)

    def _break_no_class_conflict():
        other = os.path.join(base, "break-reading-day.yml")
        text = _read(break_schedule).replace(
            '      - {label: Friday, weekday: friday, date: "2099-09-25", slot: morning block, time: "9:05-9:55 AM"}\n',
            '    no_class:\n      - {weekday: friday, date: "2099-09-25", reason: reading day - no class}\n')
        assert text != _read(break_schedule)
        _write(other, text)
        exporter.evaluate_export_synthetic(program_break.resolved_rel, program_break.inputs, other, 4,
                                       os.path.join(base, "cli-out"), produced_by="Robin Vale")
    negative("AGM28", "a sitting on a day the schedule declares no class is a CALENDAR CONFLICT",
             "CALENDAR CONFLICT", _break_no_class_conflict)

    def _gap_reported():
        other = os.path.join(base, "break-partial.yml")
        # a schedule that declares only teaching weeks 4..6: the program's earlier sittings fall
        # in no declared week and are reported as a gap, never placed or moved
        record = yaml.safe_load(_read(break_schedule))
        record["weeks"] = [w for w in record["weeks"] if w["week"] >= 4]
        _write_yaml(other, record)
        result = exporter.evaluate_export_synthetic(program_break.resolved_rel, program_break.inputs,
                                                other, 4, os.path.join(base, "cli-out"),
                                                produced_by="Robin Vale", produced_on="2099-09-15")
        gaps = [x for x in result["not_exported"] if x["reason"].startswith("calendar gap")]
        assert any(x["artifact_id"] == "exit-tickets-w01-mon" for x in gaps), result["not_exported"]
        assert [e["assessment_ref"] for e in result["entries"]] == \
            ["exit-tickets-w05-mon", "weekly-quizzes-w05-fri"]
    positive("AGM29", "sittings outside every declared schedule week are reported as a calendar "
                      "gap and never placed", _gap_reported)

    # ---------------- the consumer: the actual weekly kernel over the real export -------------------
    homes = os.path.join(base, "homes")
    delivered = os.path.join(base, "delivered")
    os.makedirs(homes, exist_ok=True)
    os.makedirs(delivered, exist_ok=True)
    export_rel = "projections/%s" % os.path.basename(export_path)
    target_a = os.path.join(homes, "week05-guide")
    delivery_a = os.path.join(delivered, "STAT_20100_02_Week_05_Instructor_Guide.pdf")
    plan_a = _guide_plan(guide_root, target_a, delivery_a, export_rel, allocations=ALLOC_OK)
    plan_a_path = os.path.join(guide_root, "plan.weekly_guide.yml")
    _write_yaml(plan_a_path, plan_a)
    gstate = {}

    def _prepare():
        out = _sprep(plan_a_path, guide_root)
        gstate.update(out)
        resolved = yaml.safe_load(_read(out["resolved"]))
        plans = resolved[plan_check.TIMING_DERIVED_KEY]
        by_scope = {tp["scope_id"]: tp for tp in plans}
        assert sorted(by_scope) == ["friday", "monday"], sorted(by_scope)
        fri = by_scope["friday"]
        assert fri["meeting_minutes"] == 50 and fri["allocated_minutes"] == 18 \
            and fri["remaining_minutes"] == 32, fri
        assert fri["allocations"][0]["planned_duration_minutes"] == 15 \
            and fri["allocations"][0]["sitting_minutes"] == 15 \
            and fri["allocations"][0]["public_label"] == "Week 5 quiz"
        mon = by_scope["monday"]
        assert mon["allocated_minutes"] == 12 and mon["remaining_minutes"] == 38
        assert resolved[plan_check.TIMING_REQUEST_KEY] == ALLOC_OK
        summary = _read(out["summary"])
        for needle in ("Class time set aside for graded work",
                       "Week 5 quiz (quiz) is planned for 15 minutes",
                       "sets aside 15 minutes plus 3 for handing out and collecting, leaving 32 "
                       "of the meeting's 50 minutes",
                       "planned length from the assessment plan, not a measured time",
                       "no finished assessment is implied to exist"):
            assert needle in summary, "the summary does not disclose %r" % needle
        gstate["plans"] = plans
    positive("AGM30", "the ACTUAL guide consumer binds the export, derives the per-meeting time "
                      "plans (50-minute meeting, 15 planned + 3 handling, 32 remain), and the "
                      "approval summary discloses them as planned, not measured", _prepare)
    if "resolved" not in gstate:
        return

    positive("AGM31", "re-preparing the same plan is idempotent (the derived time plans reproduce)",
             lambda: _sprep(plan_a_path, guide_root))

    def _approve():
        gstate["approval"] = _sapprove(gstate["resolved"], guide_root, "Casey Quill",
                                                 "approved")
    positive("AGM32", "the one affirmative approval is recorded", _approve)

    refs = ["exit-tickets-w05-mon", "weekly-quizzes-w05-fri"]
    doc = _guide_document(os.path.basename(gstate["resolved"]), gstate["digest"],
                          time_plans=gstate["plans"], refs=refs)
    doc_path = os.path.join(guide_root, "guide_document.yml")
    _write_yaml(doc_path, doc)

    def _produce():
        out = _sproduce(gstate["resolved"], gstate["approval"], doc_path, guide_root)
        assert out["idempotent"] is False and out["mode"] == "initial"
        problems = pkg_check.validate_path(target_a, expected_target=target_a)
        assert not problems, problems[:3]
        md = _read(os.path.join(target_a, wig.MD_NAME))
        html = _read(os.path.join(target_a, wig.HTML_NAME))
        for needle in ("## Time set aside for graded work",
                       "- Week 5 quiz (quiz): planned for 15 minutes; 15 minutes set aside, plus 3 "
                       "for handing out and collecting.",
                       "- 32 of this meeting's 50 minutes remain for teaching. Planned lengths, not "
                       "measured times; the flow around them stays flexible.",
                       "- Exit ticket (exit ticket): planned for 10 minutes; 10 minutes set aside, "
                       "plus 2 for handing out and collecting.",
                       "- 38 of this meeting's 50 minutes remain for teaching."):
            assert needle in md, "the composed page does not display %r" % needle
        assert "<h2>Time set aside for graded work</h2>" in html
        assert md.count("## Time set aside for graded work") == 2, "Monday and Friday only"
        # the frozen projection is the export, byte for byte
        frozen = os.path.join(target_a, wig.PROJECTION_REL)
        assert _sha(frozen) == _sha(export_path)
        # THE PRINTED PAGE carries the displayed pacing: the render was needed for exactly this
        pdf = os.path.join(target_a, wig.PDF_NAME)
        # READING ORDER, as the later cases read the printed guide (CURR-PDF-TOOLS-AND-SCRATCH-V01-001): with
        # -layout, Poppler's pdftotext interleaves the neighbouring column into the pacing line where Xpdf's does
        # not, so the reading held for one converter only; the four sentences required below are unchanged
        text = subprocess.run([pdf_programs.require("pdftotext"), pdf, "-"], capture_output=True,
                              text=True, timeout=300).stdout
        flat = " ".join(text.split())
        for needle in ("Time set aside for graded work",
                       "Week 5 quiz (quiz): planned for 15 minutes; 15 minutes set aside, plus 3 "
                       "for handing out and collecting.",
                       "32 of this meeting's 50 minutes remain for teaching.",
                       "Planned lengths, not measured times"):
            assert needle in flat, "the PRINTED guide does not carry %r" % needle
        assert os.path.isfile(delivery_a) and _sha(delivery_a) == _sha(pdf)
        gstate["md"] = md
    positive("AGM33", "production composes the time plans onto the page, the package check holds, "
                      "the frozen projection is the export byte-for-byte, and the PRINTED PDF text "
                      "carries the displayed pacing", _produce)

    def _report_states_planning():
        report = _read(os.path.join(target_a, wig.REPORT_REL))
        for needle in ("- Displayed pacing, Monday: checked against the time plan",
                       "12 minute(s) set aside for graded work plus 0 timed minute(s)",
                       "- Displayed pacing, Wednesday: NOT checked",
                       "- Displayed pacing, Friday: checked against the time plan",
                       "18 minute(s) set aside for graded work plus 4 timed minute(s) of teaching "
                       "or activity in its printed texts, inside a 50-minute meeting",
                       # V01-003: the verdict names what was read — the Friday page's eleven body
                       # claims, no cue, one rendered question, nineteen visual strings, its label
                       "Read: every printed text the guide record binds to this meeting (11 claims, "
                       "0 point-of-use cues, 1 open questions, 19 visual strings, the meeting "
                       "label; 1 timed sentences)",
                       "- Displayed pacing, guide-level texts (the overview page and every printed "
                       "text not bound to one meeting): read 15 claims, 0 point-of-use cues, 1 "
                       "open questions, 14 visual strings, the week theme, the provenance footer, "
                       "and the unresolved-question lead; 0 timed sentence(s) named an allocated "
                       "assessment and agreed with its allocation; 0 timed sentence(s) named no "
                       "allocated assessment and were NOT checked against any meeting.",
                       "- Displayed pacing, not read: the practice appendix"):
            assert needle in report, "the run report does not state %r" % needle
        evidence = yaml.safe_load(_read(os.path.join(target_a, wig.EVIDENCE_REL)))
        assert evidence["n_pages"] >= 5
        # the report is a pure recomposition of the frozen records — the plan's PINNED profile
        # included — re-derived byte-for-byte
        doc = yaml.safe_load(_read(os.path.join(target_a, wig.GUIDE_RECORD_REL)))
        plan = yaml.safe_load(_read(os.path.join(target_a, wig.FROZEN_PLAN_REL)))
        receipt = yaml.safe_load(_read(os.path.join(target_a, wig.RECEIPT_REL)))
        pinned, pin_problems = profile_check.load_pinned_record(
            plan["profile"], ROOT, "weekly_instructor_guide_profile", "the frozen plan's profile pin")
        assert pinned is not None and not pin_problems, pin_problems
        assert wig.compose_run_report(doc, plan, receipt, pinned) == report
    positive("AGM34", "the package's run report states each meeting's displayed-pacing verdict "
                      "(Monday and Friday checked with their figures AND with what was read; "
                      "Wednesday NOT checked; the guide-level texts read; the not-read surfaces "
                      "named) and recomposes byte-for-byte from the frozen records and the pinned "
                      "profile", _report_states_planning)

    # ---------------- consumer regressions --------------------------------------------------------
    def _plan_with(allocations, name, projection_rel=export_rel, root=guide_root, homework=False):
        target = os.path.join(homes, name)
        delivery = os.path.join(delivered, "%s.pdf" % name)
        p = _guide_plan(root, target, delivery, projection_rel, allocations=allocations,
                        homework=homework)
        path = os.path.join(root, "plan.%s.yml" % name)
        _write_yaml(path, p)
        return path

    negative("AGM40", "TIMING CONFLICT: 12 minutes set aside for a planned 15-minute quiz refuses "
                      "and changes neither plan", "TIMING CONFLICT",
             lambda: _sprep(_plan_with([dict(ALLOC_OK[0]),
                                                  dict(ALLOC_OK[1], sitting_minutes=12)],
                                                 "conflict-12"), guide_root))
    negative("AGM41", "TIMING CONFLICT: 20 minutes set aside for a planned 15-minute quiz refuses "
                      "too — a wider setting-aside lives only in the bounded handling minutes",
             "TIMING CONFLICT",
             lambda: _sprep(_plan_with([dict(ALLOC_OK[0]),
                                                  dict(ALLOC_OK[1], sitting_minutes=20)],
                                                 "conflict-20"), guide_root))
    negative("AGM42", "UNALLOCATED ASSESSMENT: an in-meeting planned assessment with no allocation "
                      "refuses (its minutes never silently vanish)", "UNALLOCATED ASSESSMENT",
             lambda: _sprep(_plan_with([dict(ALLOC_OK[0])], "unallocated"), guide_root))
    negative("AGM43", "an export with no allocations at all refuses for the same reason",
             "UNALLOCATED ASSESSMENT",
             lambda: _sprep(_plan_with(None, "no-allocations"), guide_root))
    negative("AGM44", "an allocation for an assessment the export does not carry refuses",
             "does not carry",
             lambda: _sprep(_plan_with(ALLOC_OK + [
                 {"assessment_ref": "midterm-w06-fri", "meeting_scope": "friday",
                  "sitting_minutes": 50}], "foreign-ref"), guide_root))
    negative("AGM45", "an allocation at a meeting other than the export's placement refuses",
             "places it on friday",
             lambda: _sprep(_plan_with([dict(ALLOC_OK[0]),
                                                  dict(ALLOC_OK[1], meeting_scope="wednesday")],
                                                 "wrong-meeting"), guide_root))
    negative("AGM46", "a duplicate allocation refuses", "repeats",
             lambda: _sprep(_plan_with(ALLOC_OK + [dict(ALLOC_OK[1])], "duplicate"),
                                      guide_root))
    negative("AGM47", "handling minutes beyond the bound refuse", "transition_minutes must be",
             lambda: _sprep(_plan_with([dict(ALLOC_OK[0]),
                                                  dict(ALLOC_OK[1], transition_minutes=16)],
                                                 "handling-16"), guide_root))
    negative("AGM48", "allocations against the historical 0.1.0 projection refuse — planned "
                      "durations exist only on a planning export", "grammar 0.1.0 projection",
             lambda: _sprep(_plan_with(
                 [{"assessment_ref": "wk05-quiz-1", "meeting_scope": "friday", "sitting_minutes": 15}],
                 "v1-allocs", projection_rel="projections/projection.week05.clean.yml"), guide_root))
    negative("AGM49", "allocations with the projection honestly absent refuse",
             "no available projection",
             lambda: _sprep(_plan_with(ALLOC_OK, "absent-allocs", projection_rel=None),
                                      guide_root))

    def _overfilled():
        # a calendar whose Friday meeting is 25 minutes: the export must be re-derived against it
        # (the calendar digest is bound), and then 15 + 15 handling minutes overfill the meeting
        root = _copy_guide_world(base, "guide-short")
        sched = os.path.join(root, "course_sources", "schedule.yml")
        text = _read(sched).replace(
            '{label: Friday, weekday: friday, date: "2099-09-25", slot: morning block, time: "9:05-9:55 AM"}',
            '{label: Friday, weekday: friday, date: "2099-09-25", slot: morning block, time: "9:05-9:30 AM"}')
        assert text != _read(sched)
        _write(sched, text)
        result = exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs, sched, 5,
                                                os.path.join(root, "projections"),
                                                produced_by="Robin Vale", produced_on="2099-09-15")
        rel = "projections/%s" % os.path.basename(result["export"])
        _sprep(_plan_with([dict(ALLOC_OK[0]), dict(ALLOC_OK[1], transition_minutes=15)],
                                    "overfilled", projection_rel=rel, root=root), root)
    negative("AGM50", "OVERFILLED MEETING: 15 planned + 15 handling minutes in a 25-minute meeting "
                      "refuses; nothing is trimmed to fit", "OVERFILLED MEETING", _overfilled)

    def _unmeasurable():
        root = _copy_guide_world(base, "guide-untimed")
        sched = os.path.join(root, "course_sources", "schedule.yml")
        text = _read(sched).replace(
            '{label: Friday, weekday: friday, date: "2099-09-25", slot: morning block, time: "9:05-9:55 AM"}',
            '{label: Friday, weekday: friday, date: "2099-09-25", slot: morning block}')
        assert text != _read(sched)
        _write(sched, text)
        result = exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs, sched, 5,
                                                os.path.join(root, "projections"),
                                                produced_by="Robin Vale", produced_on="2099-09-15")
        rel = "projections/%s" % os.path.basename(result["export"])
        _sprep(_plan_with(ALLOC_OK, "untimed", projection_rel=rel, root=root), root)
    negative("AGM51", "UNMEASURABLE MEETING: an allocation at a meeting whose span the schedule "
                      "does not state refuses rather than standing unchecked",
             "UNMEASURABLE MEETING", _unmeasurable)

    def _stale_calendar():
        root = _copy_guide_world(base, "guide-stale")
        sched = os.path.join(root, "course_sources", "schedule.yml")
        _write(sched, _read(sched).replace("reading day - no class", "reading day; no class"))
        shutil.copyfile(export_path, os.path.join(root, "projections", os.path.basename(export_path)))
        _sprep(_plan_with(ALLOC_OK, "stale", root=root), root)
    negative("AGM52", "STALE OR SUBSTITUTED CALENDAR: the export placed against other calendar "
                      "bytes than the plan binds refuses at the consumer",
             "STALE OR SUBSTITUTED CALENDAR", _stale_calendar)

    def _wrong_course_export():
        root = _copy_guide_world(base, "guide-wrong-course")
        dst = os.path.join(root, "projections", os.path.basename(export_path))
        _write(dst, _read(export_path).replace("course_label: STAT 20100", "course_label: STAT 20200"))
        _sprep(_plan_with(ALLOC_OK, "wrong-course", root=root), root)
    negative("AGM53", "an export naming another course refuses at the consumer (exact binding)",
             "not the plan's", _wrong_course_export)

    def _wrong_term_export():
        root = _copy_guide_world(base, "guide-wrong-term")
        dst = os.path.join(root, "projections", os.path.basename(export_path))
        _write(dst, _read(export_path).replace("term: Fall 2099", "term: Spring 2100"))
        _sprep(_plan_with(ALLOC_OK, "wrong-term", root=root), root)
    negative("AGM54", "an export naming another term refuses at the consumer",
             "not the plan's", _wrong_term_export)

    def _wrong_week_export():
        root = _copy_guide_world(base, "guide-wrong-week")
        shutil.copyfile(state["break_export"],
                        os.path.join(root, "projections", os.path.basename(state["break_export"])))
        rel = "projections/%s" % os.path.basename(state["break_export"])
        _sprep(_plan_with(ALLOC_OK, "wrong-week", projection_rel=rel, root=root), root)
    negative("AGM55", "the fall-break export (teaching week 4) bound into a week-5 plan refuses "
                      "on week AND calendar (it was placed against the other calendar)",
             "STALE OR SUBSTITUTED CALENDAR", _wrong_week_export)

    def _missing_duration_export():
        root = _copy_guide_world(base, "guide-no-duration")
        dst = os.path.join(root, "projections", os.path.basename(export_path))
        _write(dst, _read(export_path).replace("  planned_duration_minutes: 15\n", ""))
        _sprep(_plan_with(ALLOC_OK, "no-duration", root=root), root)
    negative("AGM56", "an export entry with no planned duration refuses at the consumer",
             "missing required field planned_duration_minutes", _missing_duration_export)

    def _forbidden_field_export():
        root = _copy_guide_world(base, "guide-forbidden-field")
        dst = os.path.join(root, "projections", os.path.basename(export_path))
        _write(dst, _read(export_path).replace(
            "  planned_duration_minutes: 15\n",
            "  planned_duration_minutes: 15\n  preparation_needs:\n  - the answer key is short\n"))
        _sprep(_plan_with(ALLOC_OK, "forbidden-field", root=root), root)
    negative("AGM57", "an export smuggling a forbidden free-text field refuses at the consumer",
             "FORBIDDEN here", _forbidden_field_export)

    def _foreign_authority_export():
        root = _copy_guide_world(base, "guide-foreign-authority")
        dst = os.path.join(root, "projections", os.path.basename(export_path))
        _write(dst, _read(export_path).replace("authority: assessment_program_planning_export",
                                               "authority: synthetic_fixture_only"))
        _sprep(_plan_with(ALLOC_OK, "foreign-authority", root=root), root)
    negative("AGM58", "a planning export wearing the synthetic-fixture authority FAILS CLOSED",
             "FAILS CLOSED", _foreign_authority_export)

    def _v1_wearing_export_authority():
        root = _copy_guide_world(base, "guide-v1-export-authority")
        src = os.path.join(root, "projections", "projection.week05.clean.yml")
        _write(src, _read(src).replace("authority: synthetic_fixture_only",
                                       "authority: assessment_program_planning_export"))
        _sprep(_plan_with(None, "v1-export-authority",
                                    projection_rel="projections/projection.week05.clean.yml",
                                    root=root), root)
    negative("AGM59", "the 0.1.0 synthetic-only gate is NOT widened: a historical-grammar record "
                      "wearing the export authority FAILS CLOSED", "FAILS CLOSED",
             _v1_wearing_export_authority)

    def _optional_metadata_absent():
        # sequence and transition_minutes are OPTIONAL: an export without sequences and a plan
        # without handling minutes both resolve
        root = _copy_guide_world(base, "guide-optional")
        dst = os.path.join(root, "projections", os.path.basename(export_path))
        text = _read(export_path).replace("  sequence: 1\n", "").replace("  sequence: 2\n", "")
        assert text != _read(export_path)
        # a hand-edited export is no longer the producer's bytes, but the consumer judges the
        # grammar it binds; the producer-side re-derivation is a separate check (AGM15)
        _write(dst, text)
        allocations = [{k: v for k, v in a.items() if k != "transition_minutes"} for a in ALLOC_OK]
        out = _sprep(_plan_with(allocations, "optional", root=root), root)
        resolved = yaml.safe_load(_read(out["resolved"]))
        fri = [tp for tp in resolved[plan_check.TIMING_DERIVED_KEY] if tp["scope_id"] == "friday"][0]
        assert fri["allocations"][0]["transition_minutes"] == 0 and fri["remaining_minutes"] == 35
    positive("AGM60", "absent OPTIONAL metadata (no sequence, no handling minutes) resolves, with "
                      "handling minutes derived as zero", _optional_metadata_absent)

    def _displayed_disagreement():
        root = _copy_guide_world(base, "guide-display")
        target = os.path.join(homes, "display")
        delivery = os.path.join(delivered, "display.pdf")
        shutil.copyfile(export_path, os.path.join(root, "projections", os.path.basename(export_path)))
        p = _guide_plan(root, target, delivery, export_rel, allocations=ALLOC_OK)
        ppath = os.path.join(root, "plan.display.yml")
        _write_yaml(ppath, p)
        out = _sprep(ppath, root)
        approval = _sapprove(out["resolved"], root, "Casey Quill", "approved")
        plans = copy.deepcopy(yaml.safe_load(_read(out["resolved"]))[plan_check.TIMING_DERIVED_KEY])
        for tp in plans:
            if tp["scope_id"] == "friday":
                tp["allocations"][0]["sitting_minutes"] = 12
                tp["allocated_minutes"] = 15
                tp["remaining_minutes"] = 35
        d = _guide_document(os.path.basename(out["resolved"]), out["digest"], time_plans=plans,
                            refs=refs)
        dpath = os.path.join(root, "guide_document.yml")
        _write_yaml(dpath, d)
        _sproduce(out["resolved"], approval, dpath, root)
    negative("AGM61", "a guide record whose displayed pacing says 12 where the plan derived 15 is "
                      "refused at production (TIMING DISAGREEMENT), never reconciled",
             "TIMING", _displayed_disagreement)

    def _document_without_block():
        root = _copy_guide_world(base, "guide-noblock")
        target = os.path.join(homes, "noblock")
        delivery = os.path.join(delivered, "noblock.pdf")
        shutil.copyfile(export_path, os.path.join(root, "projections", os.path.basename(export_path)))
        p = _guide_plan(root, target, delivery, export_rel, allocations=ALLOC_OK)
        ppath = os.path.join(root, "plan.noblock.yml")
        _write_yaml(ppath, p)
        out = _sprep(ppath, root)
        approval = _sapprove(out["resolved"], root, "Casey Quill", "approved")
        d = _guide_document(os.path.basename(out["resolved"]), out["digest"], refs=refs)
        dpath = os.path.join(root, "guide_document.yml")
        _write_yaml(dpath, d)
        _sproduce(out["resolved"], approval, dpath, root)
    negative("AGM62", "a guide record that drops the derived time plans is refused — the planned "
                      "minutes must reach the page", "carries none", _document_without_block)

    # ---------------- historical compatibility ----------------------------------------------------
    def _historical():
        root = _copy_guide_world(base, "guide-historical")
        p = _guide_plan(root, os.path.join(homes, "historical"),
                        os.path.join(delivered, "historical.pdf"),
                        "projections/projection.week05.clean.yml")
        ppath = os.path.join(root, "plan.historical.yml")
        _write_yaml(ppath, p)
        out = wig.prepare_plan(ppath, root)  # the ORDINARY path: 0.1.0 needs no seam
        resolved = yaml.safe_load(_read(out["resolved"]))
        assert plan_check.TIMING_DERIVED_KEY not in resolved and \
            plan_check.TIMING_REQUEST_KEY not in resolved, \
            "a historical plan gains no timing key"
        summary = _read(out["summary"])
        assert "Class time set aside" not in summary
        assert "public labels, placement, and preparation notes are read" in summary, \
            "the historical source line is unchanged"
        profile = profile_check.load_canonical()
        print_profile = print_check.load_canonical()
        d = _guide_document(os.path.basename(out["resolved"]), out["digest"])
        md = wig.compose_markdown(d, profile, plan=resolved)
        html = wig.compose_html(d, profile, print_profile, plan=resolved)
        assert "Time set aside" not in md and "Time set aside" not in html, \
            "a document without time plans composes no timing block"
        # and the committed 0.1.0 fixtures still validate as they always did
        assert not proj_check.validate_path(os.path.join(WIG_FIXTURES, "projections",
                                                         "projection.week05.clean.yml"))
        assert not proj_check.validate_path(os.path.join(WIG_FIXTURES, "projections",
                                                         "projection.not_applicable.clean.yml"))
        assert proj_check.record_grammar(yaml.safe_load(_read(os.path.join(
            WIG_FIXTURES, "projections", "projection.week05.clean.yml")))) == "0.1.0"
    positive("AGM70", "HISTORICAL COMPATIBILITY: the untouched 0.1.0 corpus resolves to a plan with "
                      "no timing key, an unchanged summary line, and a page with no timing block",
             _historical)

    def _derivation_unit():
        # the unscheduled branch and the empty derivation, at the one shared derivation seam
        record = yaml.safe_load(_read(export_path))
        record["entries"][1]["meeting_hint"] = "unscheduled"
        instances = [{"scope_id": "monday", "weekday": "monday", "time": "9:05-9:55 AM"},
                     {"scope_id": "friday", "weekday": "friday", "time": "9:05-9:55 AM"}]
        plans = plan_check.derive_meeting_time_plans([dict(ALLOC_OK[0])], record, instances)
        assert [tp["scope_id"] for tp in plans] == ["monday"], "an unscheduled entry needs no allocation"
        try:
            plan_check.derive_meeting_time_plans(ALLOC_OK, record, instances)
            raise AssertionError("class time for an unscheduled assessment was admitted")
        except plan_check.TimingProblem as e:
            assert "unscheduled" in str(e)
        assert plan_check.derive_meeting_time_plans(None, None, instances) is None
        v1 = yaml.safe_load(_read(os.path.join(WIG_FIXTURES, "projections", "projection.week05.clean.yml")))
        assert plan_check.derive_meeting_time_plans(None, v1, instances) is None, \
            "a 0.1.0 projection derives nothing"
        assert plan_check.derive_assessment_workload(v1) is None and \
            plan_check.derive_assessment_workload(None) is None
    positive("AGM71", "the shared derivation: an unscheduled export entry needs and admits no "
                      "class-time allocation; nothing derives from a 0.1.0 or absent projection",
             _derivation_unit)

    # ================= V01-002, finding 1: the execution boundary ================================
    def _seam_grammar():
        # THE STANDING STATE. Until 2026-09-23 this case asserted that the governed root read
        # INACTIVE (lifecycle proposed, no record). Matt Hester's owner activation is recorded now,
        # so the governed root must CORROBORATE exactly that decision.
        assert proj_check.seam_activation_problems() == [], proj_check.seam_activation_problems()
        contract_path = os.path.join(ROOT, *proj_check.PRODUCER_CONTRACT_REL.split("/"))
        check_path = os.path.join(ROOT, *proj_check.PRODUCER_CHECK_REL.split("/"))
        contract = yaml.safe_load(_read(contract_path))
        assert contract["lifecycle"] == "active" and \
            contract["activation"]["record"] == ACTIVATION_REL, contract.get("activation")
        record = yaml.safe_load(_read(os.path.join(ROOT, *ACTIVATION_REL.split("/"))))
        assert (record["schema_type"], record["seam"], record["decision_maker"],
                record["decision_source"], str(record["decided_on"]), record["status"]) == (
            "integration_seam_activation", proj_check.PRODUCER_CONTRACT_ID, "Matt Hester",
            "explicit_decision_in_session", "2026-09-23", "recorded"), record
        assert record["response_verbatim"] == (
            "ok lets integrate and activate, then summarize for me what we have done and what our "
            "next steps should be"), record["response_verbatim"]
        pins = record["activates"]
        assert pins["contract"]["sha256"] == _sha(contract_path), "the contract pin"
        assert pins["check"]["sha256"] == _sha(check_path), "the check pin"
        assert pins["contract"]["version"] == str(contract["version"])
        assert pins["check"]["version"] == str(yaml.safe_load(_read(check_path))["version"])
        # THE INACTIVE STATE, now proved on an explicitly inactive authority copy (asserted inside:
        # the gate reads it inactive for its proposed lifecycle, first)
        _inactive_authority(base, "authority-inactive")
        good = _synthetic_authority(base, "authority-good")
        assert not proj_check.seam_activation_problems(good), proj_check.seam_activation_problems(good)
        for name, kw, needle in (
                ("lifecycle left proposed", {"lifecycle": "proposed"}, "lifecycle 'proposed'"),
                ("contract drifted after activation", {"drift_contract": True}, "hashes to"),
                ("record missing", {"drop_record": True}, "names no existing record"),
                ("another seam", {"seam": "contract:courseware_gateway"}, "activates seam"),
                ("non-human decision maker", {"maker": "the harness"}, "human-authorship"),
                ("status proposed", {"status": "proposed"}, "status 'proposed'")):
            root = _synthetic_authority(base, "authority-%s" % re.sub(r"[^a-z]+", "-", name), **kw)
            problems = proj_check.seam_activation_problems(root)
            assert problems and any(needle in p for p in problems), (name, problems)
    positive("AGM05", "the seam activation grammar: the governed root CORROBORATES Matt Hester's "
                      "recorded activation of 2026-09-23 (lifecycle active; the named record's "
                      "owner, source, date, status, and verbatim words; its pins equal to the "
                      "current contract and check bytes and versions); an explicitly inactive "
                      "authority copy reads inactive for its proposed lifecycle; a synthetic "
                      "authority pinning its own copies reads active; a proposed lifecycle, a "
                      "drifted contract, a missing record, another seam, a non-human maker, or a "
                      "non-recorded status each read inactive", _seam_grammar)

    def _inactive_before_any_read():
        cli_out = os.path.join(base, "inactive-out")
        os.makedirs(cli_out, exist_ok=True)
        world = os.path.normcase(os.path.abspath(base))
        # BEFORE the owner activation of 2026-09-23 the governed root itself was the inactive
        # authority here. The same refusal is proved now under an explicitly inactive authority
        # inside the world, whose own two records are governance the gate reads — never input.
        inactive = _inactive_authority(base, "authority-inactive-audit")
        authority = os.path.normcase(os.path.abspath(inactive)) + os.sep
        for label, call in (
                ("export", lambda: exporter.export_guide_planning(
                    program.resolved_rel, program.inputs, schedule_path, 5, cli_out,
                    produced_by="Robin Vale", produced_on="2099-09-15",
                    activation_authority_root=inactive)),
                ("verify", lambda: exporter.verify_export(export_path, program.resolved_rel,
                                                          program.inputs, schedule_path,
                                                          activation_authority_root=inactive))):
            with OpenAudit() as audit:
                try:
                    call()
                    raise AssertionError("the inactive normal %s did not refuse" % label)
                except prog.AssessmentProgramError as e:
                    assert "INACTIVE SEAM" in str(e), e
            governance = sorted(p for p in set(audit.opened) if p.startswith(authority))
            opened = sorted(p for p in set(audit.opened)
                            if p.startswith(world) and not p.startswith(authority))
            enumerated = sorted(p for p in set(audit.enumerated) if p.startswith(world))
            assert governance, "the gate read none of the inactive authority's records"
            assert not opened, "the inactive %s opened %s before refusing" % (label, opened)
            assert not enumerated, "the inactive %s enumerated %s" % (label, enumerated)
        assert os.listdir(cli_out) == []
    positive("AGM80", "under an explicitly INACTIVE authority the normal entry (export and verify) "
                      "refuses INACTIVE SEAM before it opens or enumerates ANYTHING in the world "
                      "beyond that authority's own records, and writes nothing (before the owner "
                      "activation this was the governed root itself)", _inactive_before_any_read)

    official = ProgramWorld(base, "program-official", official=True)

    def _synthetic_path_refuses_official():
        official.plan()
        official.approve()
        official.plant_sentinels()
        resolved = yaml.safe_load(_read(official.prepared["resolved_plan"]))
        assert resolved["syllabus"]["status"] == "syllabus", "an official-syllabus program"
        cli_out = os.path.join(base, "official-out")
        os.makedirs(cli_out, exist_ok=True)
        allow_plan = os.path.normcase(os.path.abspath(os.path.join(official.inputs,
                                                                   official.resolved_rel)))
        world = os.path.normcase(os.path.abspath(official.dir))
        with OpenAudit() as audit:
            try:
                exporter.evaluate_export_synthetic(official.resolved_rel, official.inputs,
                                                   schedule_path, 5, cli_out,
                                                   produced_by="Robin Vale", produced_on="2099-09-15")
                raise AssertionError("the synthetic path evaluated an official-syllabus program")
            except prog.AssessmentProgramError as e:
                assert "SYNTHETIC EVALUATION REFUSED" in str(e) and "syllabus_like" in str(e), e
        opened = sorted(p for p in set(audit.opened) if p.startswith(world))
        assert opened == [allow_plan], "only the plan (read 1) may be opened before the refusal: %s" % opened
        assert os.listdir(cli_out) == []
        # the same names, the same invented dates, the same paths: none of it classifies
        assert resolved["course"]["label"] == "STAT 20100" and resolved["course"]["term"] == "Fall 2099"
    positive("AGM82", "the synthetic evaluation path REFUSES a program that binds an official "
                      "syllabus — identical invented names, 2099 dates, and scratch paths — after "
                      "reading only the plan, before its approval, summary, or calendar is opened "
                      "and before any write", _synthetic_path_refuses_official)

    def _ordinary_consumer_refuses_export():
        p = _plan_with(ALLOC_OK, "ordinary-path")
        try:
            # the ORDINARY path under the governed root, whose seam is ACTIVE since 2026-09-23: a
            # synthetic evaluation export still never feeds an ordinary guide
            wig.prepare_plan(p, guide_root)
            raise AssertionError("the ordinary consumer admitted a planning export")
        except wig.WeeklyInstructorGuideError as e:
            assert "never feeds an ordinary guide" in str(e), e
        # and a record wearing the ordinary scope refuses wherever the seam is inactive: before the
        # owner activation that was the governed root; now it is an explicitly inactive authority
        root = _copy_guide_world(base, "guide-ordinary-scope")
        dst = os.path.join(root, "projections", os.path.basename(export_path))
        _write(dst, _read(export_path).replace("execution_scope: synthetic_evaluation",
                                               "execution_scope: ordinary"))
        inactive = _inactive_authority(base, "authority-inactive-consumer")
        try:
            wig.prepare_plan(_plan_with(ALLOC_OK, "ordinary-scope", root=root), root,
                             activation_authority_root=inactive)
            raise AssertionError("the ordinary consumer admitted an ordinary export while inactive")
        except wig.WeeklyInstructorGuideError as e:
            assert "INACTIVE SEAM" in str(e), e
        # the synthetic seam refuses the ordinary-scope record: the two admission sets are disjoint
        try:
            _sprep(_plan_with(ALLOC_OK, "ordinary-scope-synthetic", root=root), root)
            raise AssertionError("the synthetic seam admitted an ordinary export")
        except wig.WeeklyInstructorGuideError as e:
            assert "SYNTHETIC EVALUATION REFUSED" in str(e), e
    positive("AGM84", "the ACTUAL weekly consumer on its ordinary path refuses a synthetic evaluation "
                      "export under the ACTIVE governed seam (never feeds an ordinary guide) AND an "
                      "ordinary-scope export under an explicitly inactive authority (INACTIVE SEAM); "
                      "the synthetic seam refuses the ordinary-scope record — disjoint by "
                      "construction", _ordinary_consumer_refuses_export)

    def _activated_ordinary_path():
        authority = _synthetic_authority(base, "authority-live")
        out_dir = os.path.join(base, "official-live-out")
        os.makedirs(out_dir, exist_ok=True)
        result = exporter.export_guide_planning(official.resolved_rel, official.inputs, schedule_path,
                                                5, out_dir, produced_by="Robin Vale",
                                                produced_on="2099-09-15",
                                                activation_authority_root=authority)
        record = yaml.safe_load(_read(result["export"]))
        assert record["execution_scope"] == "ordinary"
        exporter.verify_export(result["export"], official.resolved_rel, official.inputs,
                               schedule_path, activation_authority_root=authority)
        # the activated normal entry still refuses the syllabus_like world: disjoint programs
        try:
            exporter.export_guide_planning(program.resolved_rel, program.inputs, schedule_path, 5,
                                           out_dir, produced_by="Robin Vale",
                                           activation_authority_root=authority)
            raise AssertionError("the activated normal entry exported a synthetic regression world")
        except prog.AssessmentProgramError as e:
            assert "never leaves the synthetic evaluation path" in str(e), e
        # the ordinary consumer, activated, admits the ordinary export ...
        root = _copy_guide_world(base, "guide-activated")
        rel = "projections/%s" % os.path.basename(result["export"])
        shutil.copyfile(result["export"], os.path.join(root, "projections", os.path.basename(result["export"])))
        shutil.copyfile(export_path, os.path.join(root, "projections", os.path.basename(export_path)))
        out = wig.prepare_plan(_plan_with(ALLOC_OK, "activated", projection_rel=rel, root=root), root,
                               activation_authority_root=authority)
        resolved = yaml.safe_load(_read(out["resolved"]))
        assert resolved[plan_check.TIMING_DERIVED_KEY], "the activated ordinary path derives time plans"
        # ... and still refuses the synthetic evaluation export
        try:
            wig.prepare_plan(_plan_with(ALLOC_OK, "activated-synthetic", root=root), root,
                             activation_authority_root=authority)
            raise AssertionError("an activated ordinary consumer admitted a synthetic evaluation export")
        except wig.WeeklyInstructorGuideError as e:
            assert "never feeds an ordinary guide" in str(e), e
        # the synthetic seam never consumes the ordinary export either
        try:
            _sprep(_plan_with(ALLOC_OK, "activated-cross", projection_rel=rel, root=root), root)
            raise AssertionError("the synthetic seam admitted an ordinary export")
        except wig.WeeklyInstructorGuideError as e:
            assert "SYNTHETIC EVALUATION REFUSED" in str(e), e
        # a drifted authority is inactive again, on both sides
        drifted = _synthetic_authority(base, "authority-drifted", drift_contract=True)
        try:
            exporter.export_guide_planning(official.resolved_rel, official.inputs, schedule_path, 5,
                                           out_dir, produced_by="Robin Vale",
                                           activation_authority_root=drifted)
            raise AssertionError("a drifted authority activated the export")
        except prog.AssessmentProgramError as e:
            assert "INACTIVE SEAM" in str(e) and "hashes to" in str(e), e
        try:
            wig.prepare_plan(_plan_with(ALLOC_OK, "activated-drift", projection_rel=rel, root=root),
                             root, activation_authority_root=drifted)
            raise AssertionError("a drifted authority activated the consumer")
        except wig.WeeklyInstructorGuideError as e:
            assert "INACTIVE SEAM" in str(e), e
    positive("AGM86", "under a SYNTHETIC activation authority the normal entry exports and verifies "
                      "an ordinary record from the official-syllabus world (and still refuses the "
                      "synthetic world), the ordinary consumer admits it and still refuses a "
                      "synthetic evaluation export, the synthetic seam refuses the ordinary record, "
                      "and a drifted authority reads inactive on both sides", _activated_ordinary_path)

    def _v1_untouched_by_seam():
        root = _copy_guide_world(base, "guide-v1-seam")
        p = _plan_with(None, "v1-seam", projection_rel="projections/projection.week05.clean.yml",
                       root=root)
        wig.prepare_plan(p, root)
        _sprep(p, root)
        # the withdrawn V01-001 candidate literal refuses by name on both paths
        dst = os.path.join(root, "projections", os.path.basename(export_path))
        withdrawn_text = _read(export_path).replace("record_version: 0.3.0", "record_version: 0.2.0")
        assert withdrawn_text != _read(export_path)
        _write(dst, withdrawn_text)
        for call in (lambda: wig.prepare_plan(_plan_with(ALLOC_OK, "withdrawn", root=root), root),
                     lambda: _sprep(_plan_with(ALLOC_OK, "withdrawn-s", root=root), root)):
            try:
                call()
                raise AssertionError("the withdrawn 0.2.0 candidate grammar was admitted")
            except wig.WeeklyInstructorGuideError as e:
                assert "WITHDRAWN" in str(e), e
    positive("AGM87", "grammar 0.1.0 resolves identically with and without the synthetic seam, and "
                      "the withdrawn 0.2.0 candidate literal refuses by name on both paths",
             _v1_untouched_by_seam)

    # ================= V01-002, finding 2: workload versus classroom allocation ==================
    program_hw = ProgramWorld(base, "program-homework", homework_start_week=1)
    wstate = {}

    def _homework_is_workload():
        program_hw.plan()
        program_hw.approve()
        program_hw.plant_sentinels()
        resolved = yaml.safe_load(_read(program_hw.prepared["resolved_plan"]))
        hw = next(a for a in resolved["artifacts"] if a["artifact_id"] == "homework-w05-fri")
        assert hw["occurrence"]["date"] == "2099-09-25", "an 80-minute homework dated Friday"
        assert hw["expectations"]["student_time_minutes"] == 80
        summary = _read(os.path.join(program_hw.inputs, "program_summary.%s.md" % program_hw.digest[:12]))
        for needle in ("## Where graded work happens",
                       "- Homework: done outside class, taking no class time, from: Homework is "
                       "completed outside class.",
                       "- Weekly quizzes: done in class, taking class time, from: Quizzes are taken in class."):
            assert needle in summary, "the program summary does not disclose %r" % needle
        root = _copy_guide_world(base, "guide-homework")
        _declare_homework_in_guide_world(root)
        sched = os.path.join(root, "course_sources", "schedule.yml")
        result = exporter.evaluate_export_synthetic(program_hw.resolved_rel, program_hw.inputs, sched, 5,
                                                    os.path.join(root, "projections"),
                                                    produced_by="Robin Vale", produced_on="2099-09-15")
        entries = {e["assessment_ref"]: e for e in result["entries"]}
        assert entries["homework-w05-fri"]["setting"] == "out_of_class"
        assert entries["homework-w05-fri"]["meeting_hint"] == "friday", "associated with Friday"
        assert entries["weekly-quizzes-w05-fri"]["setting"] == "in_class"
        rel = "projections/%s" % os.path.basename(result["export"])
        wstate.update({"root": root, "rel": rel, "export": result["export"]})
        # the same allocations as the base world: NO allocation for the homework, and it resolves
        out = _sprep(_plan_with(ALLOC_OK, "homework-plan", projection_rel=rel, root=root,
                                homework=True), root)
        resolved = yaml.safe_load(_read(out["resolved"]))
        fri = next(tp for tp in resolved[plan_check.TIMING_DERIVED_KEY] if tp["scope_id"] == "friday")
        assert fri["allocated_minutes"] == 18 and fri["remaining_minutes"] == 32, \
            "the 80-minute homework consumed class time: %s" % fri
        assert resolved[plan_check.WORKLOAD_DERIVED_KEY] == [{
            "assessment_ref": "homework-w05-fri", "public_label": "Homework set 5",
            "family": "homework", "setting": "out_of_class", "planned_duration_minutes": 80,
            "meeting_hint": "friday"}], resolved[plan_check.WORKLOAD_DERIVED_KEY]
        summary = _read(out["summary"])
        assert "## Graded work not scheduled into class time" in summary
        assert ("- Homework set 5 (homework): planned for 80 minutes of work outside class, "
                "associated with Friday; it takes no class time.") in summary
        wstate["out"] = out
    positive("AGM90", "WORKLOAD: an 80-minute homework the program places on Friday exports as "
                      "out_of_class, consumes NONE of the 50-minute class (15 + 3 quiz, 32 remain), "
                      "derives into the workload block, and the program and guide summaries say so",
             _homework_is_workload)
    if "out" not in wstate:
        return

    def _homework_allocation_refuses():
        _sprep(_plan_with(ALLOC_OK + [{"assessment_ref": "homework-w05-fri", "meeting_scope": "friday",
                                      "sitting_minutes": 80}], "homework-alloc",
                         projection_rel=wstate["rel"], root=wstate["root"], homework=True),
               wstate["root"])
    negative("AGM91", "WORKLOAD, NOT CLASS TIME: an allocation of class time to the out-of-class "
                      "homework refuses", "WORKLOAD, NOT CLASS TIME", _homework_allocation_refuses)

    def _workload_reaches_the_page():
        root, out = wstate["root"], wstate["out"]
        approval = _sapprove(out["resolved"], root, "Casey Quill", "approved")
        resolved = yaml.safe_load(_read(out["resolved"]))
        d = _guide_document(os.path.basename(out["resolved"]), out["digest"],
                            time_plans=resolved[plan_check.TIMING_DERIVED_KEY], refs=refs)
        d[plan_check.WORKLOAD_DERIVED_KEY] = copy.deepcopy(resolved[plan_check.WORKLOAD_DERIVED_KEY])
        dpath = os.path.join(root, "guide_document.yml")
        _write_yaml(dpath, d)
        target = os.path.join(homes, "homework-plan")
        _sproduce(out["resolved"], approval, dpath, root)
        md = _read(os.path.join(target, wig.MD_NAME))
        assert "## Graded work not scheduled into class time" in md
        assert ("- Homework set 5 (homework): planned for 80 minutes of work outside class, "
                "associated with Friday; it takes no class time.") in md
        assert "- 32 of this meeting's 50 minutes remain for teaching." in md
        assert not pkg_check.validate_path(target, expected_target=target)
        # a record that drops the workload block refuses at production
        d.pop(plan_check.WORKLOAD_DERIVED_KEY)
        _write_yaml(dpath, d)
        try:
            wig.revise_guide(out["resolved"], approval, dpath, root, synthetic_export_evaluation=True)
            raise AssertionError("a record without the workload block was produced")
        except wig.WeeklyInstructorGuideError as e:
            assert "carries none" in str(e), e
    positive("AGM92", "the workload block reaches the produced page beside the unchanged Friday "
                      "time plan, the package check holds, and a record that drops it is refused",
             _workload_reaches_the_page)

    program_und = ProgramWorld(base, "program-undeclared", declare_settings=False)
    ustate = {}

    def _undeclared_stays_explicit():
        program_und.plan()
        program_und.approve()
        summary = _read(os.path.join(program_und.inputs, "program_summary.%s.md" % program_und.digest[:12]))
        assert "Where graded work happens" not in summary, "nothing declared, nothing disclosed"
        root = _copy_guide_world(base, "guide-undeclared")
        sched = os.path.join(root, "course_sources", "schedule.yml")
        result = exporter.evaluate_export_synthetic(program_und.resolved_rel, program_und.inputs, sched, 5,
                                                    os.path.join(root, "projections"),
                                                    produced_by="Robin Vale", produced_on="2099-09-15")
        assert {e["setting"] for e in result["entries"]} == {"undeclared"}, result["entries"]
        rel = "projections/%s" % os.path.basename(result["export"])
        ustate.update({"root": root, "rel": rel})
        # an allocation against an undeclared entry refuses; no allocation resolves with the
        # entries carried EXPLICITLY as undeclared, not silently in-class and not dropped
        try:
            _sprep(_plan_with(ALLOC_OK, "undeclared-alloc", projection_rel=rel, root=root), root)
            raise AssertionError("class time was set aside for an undeclared-setting assessment")
        except wig.WeeklyInstructorGuideError as e:
            assert "SETTING UNDECLARED" in str(e), e
        out = _sprep(_plan_with(None, "undeclared-plan", projection_rel=rel, root=root), root)
        resolved = yaml.safe_load(_read(out["resolved"]))
        assert plan_check.TIMING_DERIVED_KEY not in resolved
        rows = resolved[plan_check.WORKLOAD_DERIVED_KEY]
        assert [(r["assessment_ref"], r["setting"], r["meeting_hint"]) for r in rows] == [
            ("exit-tickets-w05-mon", "undeclared", "monday"),
            ("weekly-quizzes-w05-fri", "undeclared", "friday")], rows
        summary = _read(out["summary"])
        assert ("- Week 5 quiz (quiz): planned for 15 minutes, associated with Friday; the assessment "
                "plan does not say whether this is an in-class sitting, so no class time is set aside "
                "for it here and the flow does not assume it.") in summary
        ustate["out"] = out
    positive("AGM93", "UNDECLARED stays explicit: a program declaring no setting exports every entry "
                      "as undeclared; an allocation against one refuses (SETTING UNDECLARED); with "
                      "no allocation the plan resolves with both entries carried in words as "
                      "undeclared, never silently in-class and never dropped", _undeclared_stays_explicit)

    def _in_class_on_non_meeting_day():
        root = _copy_guide_world(base, "guide-no-monday")
        sched = os.path.join(root, "course_sources", "schedule.yml")
        text = _read(sched).replace(
            '      - {label: Monday, weekday: monday, date: "2099-09-21", slot: morning block, time: "9:05-9:55 AM"}\n', "")
        assert text != _read(sched), "week 5 Monday meeting removed"
        _write(sched, text)
        exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs, sched, 5,
                                           os.path.join(root, "projections"),
                                           produced_by="Robin Vale", produced_on="2099-09-15")
    negative("AGM94", "an in-class exit ticket dated a day with no class meeting is a CALENDAR "
                      "CONFLICT at the producer (a date is not a sitting, and a sitting takes a meeting)",
             "no class meeting", _in_class_on_non_meeting_day)

    def _out_of_class_on_no_class_day():
        # week 6's Friday is the schedule's reading day: the in-class quiz refuses there (AGM25),
        # but the out-of-class homework alone (weeks 2, 4, 6) is merely unscheduled
        root = _copy_guide_world(base, "guide-reading-day-hw")
        sched = os.path.join(root, "course_sources", "schedule.yml")
        try:
            exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs, sched, 6,
                                               os.path.join(root, "projections"),
                                               produced_by="Robin Vale", produced_on="2099-09-15")
            raise AssertionError("the in-class quiz on the reading day was not refused")
        except prog.AssessmentProgramError as e:
            assert "CALENDAR CONFLICT" in str(e) and "weekly-quizzes-w06-fri" in str(e), e
        # the same date carries the out-of-class homework: place it on its own by holding the quiz
        held = ProgramWorld(base, "program-hold-quiz6")
        for a in held.request["artifacts"]:
            if a["artifact_id"] == "weekly-quizzes-w06-fri":
                for k in list(a):
                    if k not in ("artifact_id", "family_key", "occurrence_id", "title", "disposition"):
                        a.pop(k)
                a.update({"disposition": "hold", "hold_reason": "held by the synthetic regression"})
        _write_yaml(os.path.join(held.inputs, "program.yml"), held.request)
        held.plan()
        held.approve()
        result = exporter.evaluate_export_synthetic(held.resolved_rel, held.inputs, sched, 6,
                                                    os.path.join(root, "projections"),
                                                    produced_by="Robin Vale", produced_on="2099-09-15")
        entries = {e["assessment_ref"]: (e["setting"], e["meeting_hint"]) for e in result["entries"]}
        assert entries.get("homework-w06-fri") == ("out_of_class", "unscheduled"), entries
    positive("AGM95", "out-of-class homework dated the schedule's reading day exports as unscheduled "
                      "workload (nothing is refused and no date is moved), while the in-class quiz on "
                      "the same day stays a CALENDAR CONFLICT", _out_of_class_on_no_class_day)

    def _setting_quote_not_in_syllabus():
        bad = ProgramWorld(base, "program-bad-setting-quote")
        for f in bad.request["syllabus_declarations"]["families"]:
            if f["family_key"] == "weekly_quizzes":
                f["setting"]["evidence"] = "Quizzes are taken at home."
        _write_yaml(os.path.join(bad.inputs, "program.yml"), bad.request)
        bad.plan()
    negative("AGM96", "a declared setting whose quoted passage is not in the bound syllabus refuses "
                      "at program resolution (SYLLABUS EVIDENCE MISMATCH): the setting is source-bound",
             "SYLLABUS EVIDENCE MISMATCH", _setting_quote_not_in_syllabus)

    # ================= V01-002, finding 3: the displayed pacing in prose ========================
    def _prose_world(name, flow_text, scope="friday", allocations=ALLOC_OK):
        root = _copy_guide_world(base, name)
        shutil.copyfile(export_path, os.path.join(root, "projections", os.path.basename(export_path)))
        p = _guide_plan(root, os.path.join(homes, name), os.path.join(delivered, "%s.pdf" % name),
                        export_rel, allocations=allocations)
        ppath = os.path.join(root, "plan.%s.yml" % name)
        _write_yaml(ppath, p)
        out = _sprep(ppath, root)
        approval = _sapprove(out["resolved"], root, "Casey Quill", "approved")
        resolved = yaml.safe_load(_read(out["resolved"]))
        d = _guide_document(os.path.basename(out["resolved"]), out["digest"],
                            time_plans=resolved[plan_check.TIMING_DERIVED_KEY], refs=refs)
        # ONLY the existing Flexible flow prose changes; the structured block stays correct
        for role in d["roles"]:
            if role.get("role_id") == "meeting_flow" and role.get("scope") == scope:
                role["claims"][0]["text"] = flow_text
        dpath = os.path.join(root, "guide_document.yml")
        _write_yaml(dpath, d)
        return out, approval, dpath, root

    def _prose_only_contradiction():
        out, approval, dpath, root = _prose_world(
            "prose-12", "Quiz first, about 12 minutes, then the ladder one rung at a time.")
        _sproduce(out["resolved"], approval, dpath, root)
    negative("AGM100", "PROSE-ONLY REGRESSION: the flow says 'quiz first, about 12 minutes' while the "
                       "structured block correctly says 15 — production refuses (TIMING CONTRADICTION)",
             "TIMING CONTRADICTION", _prose_only_contradiction)

    def _prose_agrees():
        out, approval, dpath, root = _prose_world(
            "prose-15", "Quiz first, 15 minutes, plus 3 minutes to hand out and collect; then the ladder.")
        _sproduce(out["resolved"], approval, dpath, root)
        report = _read(os.path.join(os.path.join(homes, "prose-15"), wig.REPORT_REL))
        assert "- Displayed pacing, Friday: checked against the time plan" in report
        assert "18 minute(s) set aside for graded work plus 4 timed minute(s)" in report
        assert "the meeting label; 2 timed sentences)" in report  # the agreeing one + the quiet room
    positive("AGM101", "prose that states the allocation's own figures (15, plus 3 to hand out and "
                       "collect) produces, and the report records Friday as checked", _prose_agrees)

    def _prose_overfills():
        out, approval, dpath, root = _prose_world(
            "prose-overfill", "Mini-lecture, 20 minutes. Group work, 15 minutes. Then the rewrite.")
        _sproduce(out["resolved"], approval, dpath, root)
    negative("AGM102", "declared teaching time (20 + 15) plus the four quiet-room minutes plus the 18 "
                       "set aside for the quiz exceed the 50-minute meeting — production refuses "
                       "(OVERFILLED FLOW)", "OVERFILLED FLOW", _prose_overfills)

    def _prose_unverifiable():
        out, approval, dpath, root = _prose_world("prose-range", "Quiz first, 10 to 15 minutes, then the ladder.")
        _sproduce(out["resolved"], approval, dpath, root)
    negative("AGM103", "a range ('10 to 15 minutes') on a meeting that sets class time aside is "
                       "UNVERIFIABLE TIMING and refuses; it is never reported as checked",
             "UNVERIFIABLE TIMING", _prose_unverifiable)

    def _prose_vague():
        out, approval, dpath, root = _prose_world("prose-vague", "Spend a few minutes on the caption, then the ladder.")
        _sproduce(out["resolved"], approval, dpath, root)
    negative("AGM104", "a vague quantity ('a few minutes') is UNVERIFIABLE TIMING", "UNVERIFIABLE TIMING",
             _prose_vague)

    def _unallocated_meeting_not_checked():
        out, approval, dpath, root = _prose_world(
            "prose-wednesday", "Spend 10 to 15 minutes on the summaries, then the pricing.",
            scope="wednesday")
        _sproduce(out["resolved"], approval, dpath, root)
        report = _read(os.path.join(os.path.join(homes, "prose-wednesday"), wig.REPORT_REL))
        assert "- Displayed pacing, Wednesday: NOT checked" in report
        assert "Wednesday: checked" not in report
    positive("AGM105", "the same range on Wednesday, where no class time is set aside, produces and "
                       "is reported NOT checked — unverifiable timing is never reported as checked",
             _unallocated_meeting_not_checked)

    def _prose_times_undeclared():
        root, out = ustate["root"], ustate["out"]
        approval = _sapprove(out["resolved"], root, "Casey Quill", "approved")
        resolved = yaml.safe_load(_read(out["resolved"]))
        d = _guide_document(os.path.basename(out["resolved"]), out["digest"], refs=refs)
        d[plan_check.WORKLOAD_DERIVED_KEY] = copy.deepcopy(resolved[plan_check.WORKLOAD_DERIVED_KEY])
        for role in d["roles"]:
            if role.get("role_id") == "meeting_flow" and role.get("scope") == "friday":
                role["claims"][0]["text"] = "Quiz first, 15 minutes, then the ladder."
        dpath = os.path.join(root, "guide_document.yml")
        _write_yaml(dpath, d)
        _sproduce(out["resolved"], approval, dpath, root)
    negative("AGM106", "prose that times an assessment whose setting the program plan does not declare "
                       "refuses (SETTING UNDECLARED): the flow may not assume class time the plan never "
                       "established", "SETTING UNDECLARED", _prose_times_undeclared)

    # ================= V01-003: EVERY printed surface is read, and the verdict names it =========
    # The same spine as AGM100-106 (a real plan, approval, and production through the kernel's
    # synthetic seam), with ONE edit to a surface beyond the flow prose — a point-of-use cue, the
    # guide-scoped role's claim, a rendered open question, a visual string — while the structured
    # block stays the plan's exact derivation.
    def _surface_world(name, edit, allocations=ALLOC_OK):
        root = _copy_guide_world(base, name)
        shutil.copyfile(export_path, os.path.join(root, "projections", os.path.basename(export_path)))
        p = _guide_plan(root, os.path.join(homes, name), os.path.join(delivered, "%s.pdf" % name),
                        export_rel, allocations=allocations)
        ppath = os.path.join(root, "plan.%s.yml" % name)
        _write_yaml(ppath, p)
        out = _sprep(ppath, root)
        approval = _sapprove(out["resolved"], root, "Casey Quill", "approved")
        resolved = yaml.safe_load(_read(out["resolved"]))
        d = _guide_document(os.path.basename(out["resolved"]), out["digest"],
                            time_plans=resolved[plan_check.TIMING_DERIVED_KEY], refs=refs)
        edit(d)
        dpath = os.path.join(root, "guide_document.yml")
        _write_yaml(dpath, d)
        return out, approval, dpath, root

    def _claim_of(d, cid):
        return next(c for r in d["roles"] for c in (r.get("claims") or []) if c.get("claim_id") == cid)

    def _question_of(d, qid):
        return next(q for q in d["open_questions"] if q.get("question_id") == qid)

    def _visual_of(d, vid):
        return next(v for v in d["visuals"] if v.get("visual_id") == vid)

    def _refused(name, edit):
        out, approval, dpath, root = _surface_world(name, edit)
        _sproduce(out["resolved"], approval, dpath, root)

    # the produced worlds, by name, so a later case can read a package without a second render
    # (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002 reuses AGM136's)
    produced = {}

    def _produced_report(name, edit):
        out, approval, dpath, root = _surface_world(name, edit)
        _sproduce(out["resolved"], approval, dpath, root)
        produced[name] = (out, approval, dpath, root)
        return _read(os.path.join(os.path.join(homes, name), wig.REPORT_REL))

    # (a) a point-of-use cue on an allocated meeting
    negative("AGM120", "a Friday point-of-use cue 'Quiz first, about 12 minutes.' beside the correct "
                       "15-minute block refuses at production (TIMING CONTRADICTION)",
             "TIMING CONTRADICTION",
             lambda: _refused("cue-12", lambda d: _claim_of(d, "ma-fri").update(
                 point_of_use_cue="Quiz first, about 12 minutes.")))

    def _cue_agrees():
        report = _produced_report("cue-15", lambda d: _claim_of(d, "ma-fri").update(
            point_of_use_cue="Quiz first, 15 minutes; check the numbers."))
        assert "- Displayed pacing, Friday: checked against the time plan" in report
        assert ("(11 claims, 1 point-of-use cues, 1 open questions, 19 visual strings, the meeting "
                "label; 2 timed sentences)") in report, report
    positive("AGM121", "the agreeing cue ('Quiz first, 15 minutes') produces, and the Friday verdict "
                       "names the cue it read", _cue_agrees)

    # (b) the guide-scoped role's claim naming an allocated assessment
    negative("AGM122", "a guide-scoped claim \"Friday's quiz takes 12 minutes\" on the overview page "
                       "refuses at production (TIMING CONTRADICTION against Friday's allocation)",
             "TIMING CONTRADICTION",
             lambda: _refused("guide-claim-12", lambda d: _claim_of(d, "ao-quiz").update(
                 text="Friday's quiz takes 12 minutes.")))

    def _guide_claim_agrees():
        report = _produced_report("guide-claim-15", lambda d: _claim_of(d, "ao-quiz").update(
            text="Friday's quiz takes 15 minutes, plus 3 to hand out and collect."))
        assert ("1 timed sentence(s) named an allocated assessment and agreed with its allocation; "
                "0 timed sentence(s) named no allocated assessment") in report, report
    positive("AGM123", "the agreeing guide-scoped claim produces, and the guide-level verdict counts "
                       "it as checked against its allocation", _guide_claim_agrees)

    # (c) a rendered open question
    negative("AGM124", "a rendered Friday open question 'Should the quiz take 12 minutes, or go last?' "
                       "refuses at production (TIMING CONTRADICTION)", "TIMING CONTRADICTION",
             lambda: _refused("question-12", lambda d: _question_of(d, "q-focus-friday").update(
                 question="Should the quiz take 12 minutes, or go last?")))

    def _question_agrees():
        report = _produced_report("question-15", lambda d: _question_of(d, "q-focus-friday").update(
            question="Should the quiz's 15 minutes come first, or last?"))
        assert "- Displayed pacing, Friday: checked against the time plan" in report
        assert "1 open questions, 19 visual strings, the meeting label; 2 timed sentences)" in report
    positive("AGM125", "the agreeing rendered question produces, and Friday's verdict names the "
                       "question it read", _question_agrees)

    # (d) a visual string (the printed caption of the Friday comparison plot)
    negative("AGM126", "a Friday visual caption timing the quiz at 12 minutes refuses at production "
                       "(TIMING CONTRADICTION)", "TIMING CONTRADICTION",
             lambda: _refused("visual-12", lambda d: _visual_of(d, "v-spread").update(
                 description="two tracks on one axis, drawn while the quiz's 12 minutes run")))

    def _visual_agrees():
        report = _produced_report("visual-15", lambda d: _visual_of(d, "v-spread").update(
            description="two tracks on one axis, drawn while the quiz's 15 minutes run"))
        assert "- Displayed pacing, Friday: checked against the time plan" in report
        assert "19 visual strings, the meeting label; 2 timed sentences)" in report
    positive("AGM127", "the agreeing visual caption produces, and Friday's verdict counts the visual "
                       "strings it read", _visual_agrees)

    # (e) a guide-level time claim naming no allocated assessment: produced, carried explicitly,
    # never reported as checked
    def _unattributed_guide_claim():
        report = _produced_report("guide-unattributed", lambda d: _claim_of(d, "tp-doing").update(
            text="Spend twenty minutes of every meeting on doing."))
        assert ("1 timed sentence(s) named no allocated assessment and were NOT checked against any "
                "meeting — the guide-level teaching_principles (claim tp-doing): 'Spend twenty "
                "minutes of every meeting on doing.'.") in report, report
        assert "0 timed sentence(s) named an allocated assessment" in report
        # and no meeting's verdict absorbed it: Monday and Friday keep their own figures
        assert "12 minute(s) set aside for graded work plus 0 timed minute(s)" in report
        assert "18 minute(s) set aside for graded work plus 4 timed minute(s)" in report
    positive("AGM128", "a guide-level time claim naming no allocated assessment ('Spend twenty minutes "
                       "of every meeting on doing.') produces, and the report carries it as NOT "
                       "checked against any meeting — never as checked, never silently",
             _unattributed_guide_claim)

    negative("AGM129", "an unreadable guide-level claim naming the quiz ('10 to 15 minutes') refuses "
                       "(UNVERIFIABLE TIMING)", "UNVERIFIABLE TIMING",
             lambda: _refused("guide-range", lambda d: _claim_of(d, "ao-quiz").update(
                 text="Friday's quiz takes 10 to 15 minutes.")))

    # (f) OVERFILLED FLOW reads the new surfaces too: a Friday visual note claiming 30 minutes of
    # activity beside the quiet room's 4 and the 18 set aside exceeds the 50-minute meeting
    negative("AGM130", "a Friday visual track note 'read it aloud for 30 minutes' (30 + 4 + 18 > 50) "
                       "refuses (OVERFILLED FLOW)", "OVERFILLED FLOW",
             lambda: _refused("visual-overfill", lambda d: _visual_of(d, "v-spread")["payload"][
                 "tracks"][0].update(note="read it aloud for 30 minutes")))

    # (g) the not-checked case still prints NOT checked. V01-003 wrote "whatever the new surfaces
    # say"; since CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 a sentence there that NAMES an
    # allocated assessment is held to that allocation (AGM132-AGM136). This case's claim — an
    # UNNAMED timed range on the unallocated meeting produces and the meeting is reported NOT
    # checked — is unchanged, and its cue names no allocated assessment.
    def _wednesday_cue_not_checked():
        report = _produced_report("cue-wednesday", lambda d: _claim_of(d, "ma-wed").update(
            point_of_use_cue="Give this 10 to 15 minutes."))
        assert "- Displayed pacing, Wednesday: NOT checked" in report
        assert "Wednesday: checked" not in report
    positive("AGM131", "a Wednesday cue with a range, where no class time is set aside, produces and "
                       "Wednesday is still reported NOT checked", _wednesday_cue_not_checked)

    # ================= CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001: the named rule, uniformly =====
    # BEFORE: on a meeting WITHOUT a time plan every timed sentence was read for SETTING UNDECLARED
    # only, so a Wednesday cue timing Friday's quiz at 12 minutes produced beside the correct
    # 15-minute allocation (the V01-003 review's reserved observation; never a case, only a probe).
    # AFTER: such a sentence is held to the named assessment's own allocation exactly as a
    # guide-level sentence is, while the meeting's own time stays NOT checked and the report says
    # which named claims agreed and which timed sentences were not checked.
    negative("AGM132", "the V01-003 reviewer's Wednesday cue 'Quiz first, about 12 minutes.' — on a "
                       "meeting with no class time set aside, beside Friday's correct 15-minute "
                       "allocation — now refuses at production (TIMING CONTRADICTION)",
             "TIMING CONTRADICTION",
             lambda: _refused("wed-named-12", lambda d: _claim_of(d, "ma-wed").update(
                 point_of_use_cue="Quiz first, about 12 minutes.")))

    def _wednesday_named_agrees():
        report = _produced_report("wed-named-15", lambda d: _claim_of(d, "ma-wed").update(
            point_of_use_cue="Friday's quiz runs 15 minutes, plus 3 to hand out and collect."))
        line = [ln for ln in report.splitlines()
                if ln.startswith("- Displayed pacing, Wednesday:")]
        assert len(line) == 1, line
        line = line[0]
        assert line.startswith("- Displayed pacing, Wednesday: NOT checked as a meeting"), line
        for needle in ("no class time is set aside for graded work here",
                       "its minutes are not added up against the meeting's length",
                       "1 point-of-use cues", "1 timed sentences",
                       "1 timed sentence(s) named an allocated assessment and agreed with that "
                       "assessment's own allocation (its planned length, not whether it belongs "
                       "at this meeting)",
                       "0 timed sentence(s) named no allocated assessment and were NOT checked."):
            assert needle in line, (needle, line)
        assert "Wednesday: checked" not in report
        # Friday's own verdict and figures are untouched by a Wednesday sentence
        assert "18 minute(s) set aside for graded work plus 4 timed minute(s)" in report
    positive("AGM133", "the agreeing named Wednesday cue (15, plus 3) produces; the report counts it "
                       "as a named claim that agreed with the quiz's own allocation while Wednesday "
                       "stays NOT checked as a meeting — never 'checked' because one claim was",
             _wednesday_named_agrees)

    negative("AGM134", "an unreadable named figure on the unallocated meeting ('Quiz first, 10 to 15 "
                       "minutes.') refuses (UNVERIFIABLE TIMING), as it does at guide level",
             "UNVERIFIABLE TIMING",
             lambda: _refused("wed-named-range", lambda d: _claim_of(d, "ma-wed").update(
                 point_of_use_cue="Quiz first, 10 to 15 minutes.")))

    negative("AGM135", "a timed sentence on the unallocated meeting naming TWO allocated assessments "
                       "refuses (UNVERIFIABLE TIMING)", "UNVERIFIABLE TIMING",
             lambda: _refused("wed-named-two", lambda d: _claim_of(d, "ma-wed").update(
                 point_of_use_cue="The exit ticket and the quiz take 15 minutes together.")))

    def _wednesday_named_and_unrelated():
        def edit(d):
            _claim_of(d, "ma-wed").update(point_of_use_cue="Friday's quiz runs 15 minutes.")
            for role in d["roles"]:
                if role.get("role_id") == "meeting_flow" and role.get("scope") == "wednesday":
                    role["claims"][0]["text"] = "Spend 10 minutes on the summaries, then the pricing."
        report = _produced_report("wed-named-mixed", edit)
        line = [ln for ln in report.splitlines()
                if ln.startswith("- Displayed pacing, Wednesday:")][0]
        for needle in ("NOT checked as a meeting", "2 timed sentences",
                       "1 timed sentence(s) named an allocated assessment and agreed",
                       "1 timed sentence(s) named no allocated assessment and were NOT checked — "
                       "the Wednesday page's meeting_flow (claim fl-wed): 'Spend 10 minutes on the "
                       "summaries, then the pricing.'."):
            assert needle in line, (needle, line)
        # the unrelated ten minutes are NOT summed anywhere: no meeting budget exists on Wednesday,
        # and Monday's and Friday's figures are their own
        assert "12 minute(s) set aside for graded work plus 0 timed minute(s)" in report
        assert "18 minute(s) set aside for graded work plus 4 timed minute(s)" in report
    positive("AGM136", "REPORT HONESTY: a named agreeing cue and an unrelated timed flow sentence on "
                       "the unallocated meeting produce; the report states three separate facts — "
                       "the meeting's own time NOT checked, one named claim agreed with its "
                       "allocation, and the unrelated sentence NOT checked (with its location)",
             _wednesday_named_and_unrelated)

    # ================= V01-002, finding 4: byte-exact verification ==============================
    def _byte_exact_unchanged():
        raw = open(export_path, "rb").read()
        assert b"\r" not in raw, "the exporter writes LF"
        result = exporter.verify_export_synthetic(export_path, program.resolved_rel, program.inputs,
                                                  schedule_path)
        assert result["verified"] is True
        assert result["export_sha256"] == hashlib.sha256(raw).hexdigest(), "the digest of the bytes read"
        assert exporter.serialize_export_bytes(yaml.safe_load(raw.decode("utf-8"))) == raw
    positive("AGM110", "unchanged bytes verify, and the reported digest is the digest of the file "
                       "actually read", _byte_exact_unchanged)

    def _crlf_copy():
        raw = open(export_path, "rb").read()
        crlf = os.path.join(base, "export-crlf.yml")
        with open(crlf, "wb") as fh:
            fh.write(raw.replace(b"\n", b"\r\n"))
        assert yaml.safe_load(open(crlf, "rb").read().decode("utf-8")) == yaml.safe_load(raw.decode("utf-8")), \
            "the CRLF copy parses to the same record — only the bytes differ"
        exporter.verify_export_synthetic(crlf, program.resolved_rel, program.inputs, schedule_path)
    negative("AGM111", "an LF-to-CRLF converted copy (identical parsed record, different bytes) refuses "
                       "EXPORT DRIFT", "EXPORT DRIFT", _crlf_copy)

    def _content_edit():
        raw = open(export_path, "rb").read()
        edited = os.path.join(base, "export-edited.yml")
        with open(edited, "wb") as fh:
            fh.write(raw.replace(b"planned_duration_minutes: 15", b"planned_duration_minutes: 16"))
        exporter.verify_export_synthetic(edited, program.resolved_rel, program.inputs, schedule_path)
    negative("AGM112", "a one-byte content edit refuses EXPORT DRIFT", "EXPORT DRIFT", _content_edit)

    def _byte_exact_rerun_and_decode():
        # a CRLF file standing at the scoped name refuses the re-run rather than being trusted
        root = _copy_guide_world(base, "guide-crlf-standing")
        out_dir = os.path.join(root, "projections")
        raw = open(export_path, "rb").read()
        with open(os.path.join(out_dir, os.path.basename(export_path)), "wb") as fh:
            fh.write(raw.replace(b"\n", b"\r\n"))
        try:
            exporter.evaluate_export_synthetic(program.resolved_rel, program.inputs,
                                               os.path.join(root, "course_sources", "schedule.yml"),
                                               5, out_dir, produced_by="Robin Vale",
                                               produced_on="2099-09-15")
            raise AssertionError("a CRLF file at the scoped name was accepted as the export")
        except prog.AssessmentProgramError as e:
            assert "already exists with different bytes" in str(e), e
        # a non-UTF-8 byte refuses with the decode reason, never a generous read
        bad = os.path.join(base, "export-latin1.yml")
        with open(bad, "wb") as fh:
            fh.write(raw.replace(b"Robin Vale", b"Robin Val\xe9"))
        try:
            exporter.verify_export_synthetic(bad, program.resolved_rel, program.inputs, schedule_path)
            raise AssertionError("a non-UTF-8 export was verified")
        except prog.AssessmentProgramError as e:
            assert "not strict UTF-8" in str(e), e
    positive("AGM113", "re-running the export over a CRLF file at the scoped name refuses (byte-exact "
                       "scoped recognition), and a non-UTF-8 byte refuses with its decode reason",
             _byte_exact_rerun_and_decode)

    _program_timing_battery(base, program)

    # ================= CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002: the earlier report composition =
    # V01-001 revised the NOT-checked line, and the package check recomposes the run report byte for
    # byte, so an otherwise unchanged timing package produced before that revision stopped validating
    # on that one line (the v01-001 differential). The check now admits the CURRENT composition of a
    # package's frozen records or the one EARLIER composition of the same records, and nothing
    # between them. The earlier sentence is typed here from canonical main eaede8f's
    # compose_run_report rather than taken from the helper under test, and every departure is
    # applied to a COPY of a produced package, never to the package itself (except AGM164, last).
    earlier_line = ("- Displayed pacing, %s: NOT checked — no class time is set aside for graded "
                    "work at this meeting, so there is no authoritative allocation to check its "
                    "timed prose against.")
    report_needle = "run report does not equal the deterministic recomposition"

    def _records(target):
        rdoc = yaml.safe_load(_read(os.path.join(target, wig.GUIDE_RECORD_REL)))
        rplan = yaml.safe_load(_read(os.path.join(target, wig.FROZEN_PLAN_REL)))
        rreceipt = yaml.safe_load(_read(os.path.join(target, wig.RECEIPT_REL)))
        pinned, pin_problems = profile_check.load_pinned_record(
            rplan["profile"], ROOT, "weekly_instructor_guide_profile", "the frozen plan's profile pin")
        assert pinned is not None and not pin_problems, pin_problems
        return rdoc, rplan, rreceipt, pinned

    def _earlier_of(report, labels):
        """The earlier composition built BY HAND from a produced current report: each named
        meeting's one NOT-checked line replaced by the pinned earlier sentence, nothing else."""
        lines = report.split("\n")
        for label in labels:
            hits = [i for i, ln in enumerate(lines)
                    if ln.startswith("- Displayed pacing, %s: NOT checked as a meeting" % label)]
            assert len(hits) == 1, (label, hits)
            lines[hits[0]] = earlier_line % label
        return "\n".join(lines)

    def _package_copy(target, name):
        root = os.path.join(base, "compat-copies", name)
        shutil.copytree(target, root)
        for dirpath, dirnames, filenames in os.walk(root):
            for n in dirnames + filenames:
                os.chmod(os.path.join(dirpath, n), stat.S_IWRITE)
        return root

    def _with_report(target, name, text):
        root = _package_copy(target, name)
        _write(os.path.join(root, wig.REPORT_REL), text)
        return pkg_check.validate_path(root, expected_target=target)

    def _earlier_report_validates():
        assert "wed-named-mixed" in produced, "AGM136 produced no package to read"
        target = os.path.join(homes, "wed-named-mixed")
        rdoc, rplan, rreceipt, pinned = _records(target)
        standing = _read(os.path.join(target, wig.REPORT_REL))
        current = wig.compose_run_report(rdoc, rplan, rreceipt, pinned)
        earlier = wig.compose_legacy_run_report(rdoc, rplan, rreceipt, pinned)
        # the producer wrote the CURRENT composition, and here the two compositions differ
        assert standing == current, "the producer did not write the current composition"
        assert earlier != current, "a Wednesday without a time plan must read differently"
        assert wig.LEGACY_NOT_CHECKED_PACING_LINE == earlier_line
        assert earlier == _earlier_of(current, ["Wednesday"]), \
            "the helper is not the pinned earlier composition of the same records"
        # exact new and exact old each validate
        assert not pkg_check.validate_path(target, expected_target=target)
        problems = _with_report(target, "earlier-exact", earlier)
        assert not problems, problems[:3]
    positive("AGM160", "an EXACT earlier (pre-TIMING-V01-001) run report validates on a timing "
                       "package whose unallocated Wednesday names the quiz with an agreeing figure "
                       "and times an unrelated activity, beside the exact current report the "
                       "producer wrote; the earlier composition is the hand-built pinned one",
             _earlier_report_validates)

    def _earlier_report_departures():
        target = os.path.join(homes, "wed-named-mixed")
        rdoc, rplan, rreceipt, pinned = _records(target)
        current = wig.compose_run_report(rdoc, rplan, rreceipt, pinned)
        earlier = _earlier_of(current, ["Wednesday"])
        old_wed = earlier_line % "Wednesday"
        new_wed = [ln for ln in current.split("\n")
                   if ln.startswith("- Displayed pacing, Wednesday:")][0]
        departures = {
            "reworded": earlier.replace("at this meeting, so there is", "at this meeting; there is"),
            "dash": earlier.replace(old_wed, old_wed.replace(" — ", " - ")),
            "line-missing": earlier.replace(old_wed + "\n", ""),
            "both-lines": earlier.replace(old_wed, old_wed + "\n" + new_wed),
            "extra-line": earlier + "- An extra line nobody's record carries.\n",
            "trailing-space": earlier.replace(old_wed, old_wed + " "),
            "warning": earlier.replace("record_only claim(s) are kept", "record_only claim(s) were kept"),
            "gate": earlier.replace("Evidence, not certification", "Evidence and certification"),
            "reserved": earlier.replace("was not pedagogical acceptance", "was pedagogical acceptance"),
            "checked-figure": earlier.replace("18 minute(s) set aside", "17 minute(s) set aside"),
        }
        for tag, text in departures.items():
            assert text != earlier, "the departure %s changed nothing" % tag
            problems = _with_report(target, "earlier-" + tag, text)
            assert len(problems) == 1 and report_needle in problems[0], (tag, problems[:3])
    positive("AGM161", "THE WHOLE REPORT IS COMPARED: from the exact earlier report, a reworded or "
                       "re-punctuated NOT-checked sentence, the line missing, both wordings present, "
                       "an extra line, a trailing space, a changed warning, gate, reserved decision, "
                       "or checked-meeting figure each refuse for exactly the report and nothing else",
             _earlier_report_departures)

    def _mixture_refuses():
        # A NEW render, and why: a mixed composition needs two or more meetings without a time
        # plan, and no retained specimen or produced package here has more than one. Every entry of
        # AGM93's export is undeclared, so no meeting has a time plan and all three are NOT checked.
        assert "rel" in ustate, "AGM93 produced no undeclared export"
        name = "compat-undeclared"
        root = _copy_guide_world(base, name)
        shutil.copyfile(os.path.join(ustate["root"], *ustate["rel"].split("/")),
                        os.path.join(root, *ustate["rel"].split("/")))
        out = _sprep(_plan_with(None, name, projection_rel=ustate["rel"], root=root), root)
        approval = _sapprove(out["resolved"], root, "Casey Quill", "approved")
        resolved = yaml.safe_load(_read(out["resolved"]))
        d = _guide_document(os.path.basename(out["resolved"]), out["digest"], refs=refs)
        d[plan_check.WORKLOAD_DERIVED_KEY] = copy.deepcopy(resolved[plan_check.WORKLOAD_DERIVED_KEY])
        dpath = os.path.join(root, "guide_document.yml")
        _write_yaml(dpath, d)
        _sproduce(out["resolved"], approval, dpath, root)
        target = os.path.join(homes, name)
        rdoc, rplan, rreceipt, pinned = _records(target)
        current = _read(os.path.join(target, wig.REPORT_REL))
        labels = ["Monday", "Wednesday", "Friday"]
        earlier = _earlier_of(current, labels)
        assert earlier == wig.compose_legacy_run_report(rdoc, rplan, rreceipt, pinned)
        assert not pkg_check.validate_path(target, expected_target=target)
        assert not _with_report(target, "mix-none", earlier), "the exact earlier report refused"
        for keep in labels:
            for tag, mixed in (("one-current", _earlier_of(current, [x for x in labels if x != keep])),
                               ("one-earlier", _earlier_of(current, [keep]))):
                problems = _with_report(target, "mix-%s-%s" % (tag, keep.lower()), mixed)
                assert len(problems) == 1 and report_needle in problems[0], (tag, keep, problems[:3])
    positive("AGM162", "NEVER A MIXTURE: on a package whose three meetings carry no time plan (every "
                       "entry undeclared), the all-earlier and all-current reports validate while "
                       "each report mixing the two wordings (one meeting current, or one earlier) "
                       "refuses", _mixture_refuses)

    def _contradiction_under_earlier_report():
        target = os.path.join(homes, "wed-named-mixed")
        root = _package_copy(target, "earlier-contradiction")
        rdoc, rplan, rreceipt, pinned = _records(root)
        print_pinned, pin_problems = profile_check.load_pinned_record(
            rplan["print_profile"], ROOT, "weekly_instructor_guide_print_profile",
            "the frozen plan's print profile pin")
        assert print_pinned is not None and not pin_problems, pin_problems
        cue = _claim_of(rdoc, "ma-wed")
        assert cue.get("point_of_use_cue") == "Friday's quiz runs 15 minutes.", cue
        cue["point_of_use_cue"] = "Friday's quiz runs 12 minutes."
        _write(os.path.join(root, wig.GUIDE_RECORD_REL), wig._dump_yaml(rdoc))
        # the package guards are intact: the edited record alone is caught by its own bindings
        problems = pkg_check.validate_path(root, expected_target=target)
        for needle in ("guide markdown does not equal", "composed HTML does not equal",
                       "recomputed governed digest"):
            assert any(needle in p for p in problems), (needle, problems[:4])
        # re-bound exactly as production binds: markdown and HTML recomposed, the receipt's two
        # bindings and its governed digest recomputed; the PDF is not re-rendered (no check reads
        # its text), and the report is the EXACT earlier composition of the edited records
        md = wig.compose_markdown(rdoc, pinned, plan=rplan)
        html = wig.compose_html(rdoc, pinned, print_pinned, plan=rplan)
        _write(os.path.join(root, wig.MD_NAME), md)
        _write(os.path.join(root, wig.HTML_NAME), html)
        rreceipt["markdown_sha256"] = wig._sha256_bytes(md.encode("utf-8"))
        rreceipt["html_sha256"] = wig._sha256_bytes(html.encode("utf-8"))
        rreceipt["governed_digest"] = wig._governed_digest(root)
        _write(os.path.join(root, wig.RECEIPT_REL), wig._dump_yaml(rreceipt))
        current = wig.compose_run_report(rdoc, rplan, rreceipt, pinned)
        earlier = _earlier_of(current, ["Wednesday"])
        assert earlier == wig.compose_legacy_run_report(rdoc, rplan, rreceipt, pinned)
        _write(os.path.join(root, wig.REPORT_REL), earlier)
        problems = pkg_check.validate_path(root, expected_target=target)
        assert problems and all("TIMING CONTRADICTION" in p for p in problems), problems[:4]
        assert any("the Wednesday page's meeting_anchor_example" in p for p in problems), problems[:4]
        # whichever wording the report carries, the refusal is the same semantic one
        _write(os.path.join(root, wig.REPORT_REL), current)
        assert pkg_check.validate_path(root, expected_target=target) == problems
    positive("AGM163", "RECOGNITION IS NOT A BYPASS: a coherently re-bound copy whose unallocated "
                       "Wednesday times the quiz at 12 refuses TIMING CONTRADICTION and nothing else "
                       "under the EXACT earlier report, the same as under the current one; the "
                       "edited record alone is first caught by the markdown, HTML, and governed-"
                       "digest guards", _contradiction_under_earlier_report)

    def _recognition_reaches_the_check():
        # LAST of the cases that read AGM136's package: this case rewrites it in place
        out, approval, dpath, root = produced["wed-named-mixed"]
        target = os.path.join(homes, "wed-named-mixed")
        rdoc, rplan, rreceipt, pinned = _records(target)
        report_path = os.path.join(target, wig.REPORT_REL)
        os.chmod(report_path, stat.S_IWRITE)
        _write(report_path, wig.compose_legacy_run_report(rdoc, rplan, rreceipt, pinned))
        members = (wig.REPORT_REL, wig.RECEIPT_REL, wig.GUIDE_RECORD_REL, wig.MD_NAME, wig.PDF_NAME)
        before = {rel: _sha(os.path.join(target, rel)) for rel in members}
        result = _sproduce(out["resolved"], approval, dpath, root)
        assert result.get("idempotent") is True, result
        assert {rel: _sha(os.path.join(target, rel)) for rel in members} == before, \
            "recognition rewrote a package member"
        aid = yaml.safe_load(_read(os.path.join(target, wig.FROZEN_APPROVAL_REL)))["approval_id"]
        assert wig.load_ledger(aid)["events"][-1]["event"] == "recognized_prior_success"
    positive("AGM164", "the KERNEL's own idempotent recognition reaches the repaired check: the same "
                       "approval run again over its package carrying the exact earlier report is "
                       "recognized_prior_success, with every package byte unchanged",
             _recognition_reaches_the_check)

    # ================= CURR-ASSESSMENT-GUIDE-TIMING-INTEGRATION-ACTIVATION-V01-001 ==================
    # THE ACTIVATED ORDINARY PATH. Matt Hester's owner activation of 2026-09-23 is recorded under the
    # governed root, and nothing below passes the in-process keyword or an authority override. The
    # program is AGM82's official-shaped synthetic world: its bound syllabus status is `syllabus`, so
    # the ORDINARY program surface resolved it, while every word, date, and approval in it is
    # invented (the approval is a clearly simulated fixture person's, never a claim that anyone
    # approved a real program).
    ostate = {}

    def _actual_record_copies():
        rels = (proj_check.PRODUCER_CONTRACT_REL, proj_check.PRODUCER_CHECK_REL, ACTIVATION_REL)

        def copy_root(name):
            root = os.path.join(base, "actual-authority", name)
            for rel in rels:
                dst = os.path.join(root, *rel.split("/"))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(os.path.join(ROOT, *rel.split("/")), dst)
            return root

        def at(root, rel):
            return os.path.join(root, *rel.split("/"))

        untouched = copy_root("untouched")
        assert not proj_check.seam_activation_problems(untouched), \
            proj_check.seam_activation_problems(untouched)

        def append_byte(rel):
            def edit(root):
                with open(at(root, rel), "ab") as fh:
                    fh.write(b"# drifted after activation\n")
            return edit

        def record_field(mutate):
            def edit(root):
                record = yaml.safe_load(_read(at(root, ACTIVATION_REL)))
                mutate(record)
                _write_yaml(at(root, ACTIVATION_REL), record)
            return edit

        def contract_bytes(old, new):
            def edit(root):
                path = at(root, proj_check.PRODUCER_CONTRACT_REL)
                with open(path, "rb") as fh:
                    data = fh.read()
                assert data.count(old) == 1, old
                with open(path, "wb") as fh:
                    fh.write(data.replace(old, new, 1))
            return edit

        cases = (
            ("a contract byte after activation", append_byte(proj_check.PRODUCER_CONTRACT_REL),
             "hashes to"),
            ("a check byte after activation", append_byte(proj_check.PRODUCER_CHECK_REL),
             "hashes to"),
            ("an altered contract pin", record_field(
                lambda r: r["activates"]["contract"].update(sha256="0" * 64)), "hashes to"),
            ("an altered check pin", record_field(
                lambda r: r["activates"]["check"].update(sha256="0" * 64)), "hashes to"),
            ("a pinned version the contract does not declare", record_field(
                lambda r: r["activates"]["contract"].update(version="0.2.0")),
             "pins contract version"),
            ("another seam", record_field(lambda r: r.update(seam="contract:courseware_gateway")),
             "activates seam"),
            ("a proposed status", record_field(lambda r: r.update(status="proposed")),
             "status 'proposed'"),
            ("a non-human maker", record_field(lambda r: r.update(decision_maker="the harness")),
             "human-authorship"),
            ("another decision source", record_field(
                lambda r: r.update(decision_source="mission_brief")), "decision_source"),
            ("an impossible date", record_field(lambda r: r.update(decided_on="2026-02-30")),
             "not a real YYYY-MM-DD date"),
            ("a missing required key", record_field(lambda r: r.pop("decision_maker")), "lacks"),
            ("an id outside the grammar", record_field(
                lambda r: r.update(activation_id="Planning Export!")),
             "constrained lowercase identifier"),
            ("unreadable YAML", lambda root: _write(at(root, ACTIVATION_REL),
                                                    "schema_type: [unclosed\n"),
             "not readable UTF-8 YAML"),
            ("the record missing", lambda root: os.remove(at(root, ACTIVATION_REL)),
             "names no existing record"),
            ("a record named outside the route", contract_bytes(
                ("  record: %s\n" % ACTIVATION_REL).encode("ascii"),
                b"  record: decisions/integration/courseware_gateway_activation.2026-09-11.yml\n"),
             "outside the governed"),
        )
        for n, (name, edit, needle) in enumerate(cases, 1):
            root = copy_root("m%02d" % n)
            edit(root)
            problems = proj_check.seam_activation_problems(root)
            assert problems and any(needle in p for p in problems), (name, problems[:3])
    positive("AGM165", "THE ACTUAL OWNER RECORD, COPIED: the governed contract, check, and Matt "
                       "Hester's activation record copied byte-for-byte under owned roots "
                       "corroborate there too; a drifted contract or check byte, an altered pin, a "
                       "pinned version the contract does not declare, another seam, a proposed "
                       "status, a non-human maker, another decision source, an impossible date, a "
                       "missing key, an id outside the grammar, unreadable YAML, the record missing, "
                       "or a record named outside the route each refuse", _actual_record_copies)

    def _cli_activated():
        assert official.approval is not None, "AGM82 did not plan and approve the official program"
        out_dir = os.path.join(base, "cli-ordinary-out")
        os.makedirs(out_dir)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        args = [sys.executable, CLI, "program-guide-planning-export",
                "--plan", official.resolved_rel, "--input-root", official.inputs,
                "--schedule", schedule_path, "--week", "5", "--out-dir", out_dir,
                "--produced-by", "Robin Vale", "--produced-on", "2099-09-15"]
        run = subprocess.run(args, capture_output=True, text=True, timeout=300, env=env)
        assert run.returncode == 0, (run.returncode, run.stdout[-400:], run.stderr[-400:])
        assert "PLANNING NOTE WRITTEN:" in run.stdout, run.stdout[-400:]
        names = os.listdir(out_dir)
        assert names == ["assessment_planning_export.week-05.%s-%s.yml" % (
            official.digest[:12], _sha(schedule_path)[:12])], names
        export = os.path.join(out_dir, names[0])
        with open(export, "rb") as fh:
            assert b"\r" not in fh.read(), "the exporter writes LF"
        record = yaml.safe_load(_read(export))
        assert record["execution_scope"] == "ordinary" and record["week"] == 5, record
        prov = record["provenance"]
        assert (prov["program_plan_digest"], prov["program_approval_id"], prov["schedule_sha256"]) \
            == (official.digest, official.approval["approval_id"], _sha(schedule_path)), prov
        assert [(e["assessment_ref"], e["meeting_hint"], e["setting"], e["planned_duration_minutes"])
                for e in record["entries"]] == [
            ("exit-tickets-w05-mon", "monday", "in_class", 10),
            ("weekly-quizzes-w05-fri", "friday", "in_class", 15)], record["entries"]
        # a re-run is byte-exact scoped recognition, and --verify re-derives the note byte-exact
        again = subprocess.run(args, capture_output=True, text=True, timeout=300, env=env)
        assert again.returncode == 0 and "PLANNING NOTE ALREADY PRESENT:" in again.stdout, \
            (again.returncode, again.stdout[-300:], again.stderr[-300:])
        assert os.listdir(out_dir) == names
        verify = subprocess.run(args[:-2] + ["--verify", export, "--json"], capture_output=True,
                                text=True, timeout=300, env=env)
        assert verify.returncode == 0, (verify.stdout[-300:], verify.stderr[-300:])
        result = json.loads(verify.stdout)
        assert result["verified"] is True and result["execution_scope"] == "ordinary", result
        assert result["export_sha256"] == _sha(export), "the digest of the bytes read"
        # the same command over the syllabus_like synthetic world refuses and writes nothing
        refused_out = os.path.join(base, "cli-ordinary-refused")
        os.makedirs(refused_out)
        run = subprocess.run([sys.executable, CLI, "program-guide-planning-export",
                              "--plan", program.resolved_rel, "--input-root", program.inputs,
                              "--schedule", schedule_path, "--week", "5", "--out-dir", refused_out,
                              "--produced-by", "Robin Vale"],
                             capture_output=True, text=True, timeout=300, env=env)
        assert run.returncode == 2 and "never leaves the synthetic evaluation path" in run.stderr, \
            (run.returncode, run.stderr[-400:])
        assert os.listdir(refused_out) == []
        ostate["export"] = export
    positive("AGM166", "THE REAL CLI ON THE ACTIVATED PATH: over the official-shaped synthetic program "
                       "the operator command writes an ORDINARY week-5 note (exit 0), a re-run is "
                       "recognition, and its --verify re-derives it byte-exact and reports the "
                       "digest of the bytes read; over the syllabus_like world the same command "
                       "refuses and writes nothing", _cli_activated)

    def _cli_verify_needs_only_what_it_reads():
        assert "export" in ostate, "AGM166 wrote no ordinary export"
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        common = [sys.executable, CLI, "program-guide-planning-export",
                  "--plan", official.resolved_rel, "--input-root", official.inputs,
                  "--schedule", schedule_path]
        verify = subprocess.run(common + ["--verify", ostate["export"], "--json"],
                                capture_output=True, text=True, timeout=300, env=env)
        assert verify.returncode == 0, (verify.returncode, verify.stdout[-300:],
                                        verify.stderr[-300:])
        result = json.loads(verify.stdout)
        assert result["verified"] is True and result["execution_scope"] == "ordinary", result
        assert result["export_sha256"] == _sha(ostate["export"]), "the digest of the bytes read"
        plain = subprocess.run(common + ["--verify", ostate["export"]], capture_output=True,
                               text=True, timeout=300, env=env)
        assert plain.returncode == 0 and "PLANNING NOTE VERIFIED:" in plain.stdout, \
            (plain.returncode, plain.stdout[-300:], plain.stderr[-300:])
        # writing still needs all three, refused as a usage error before anything is read or written
        out_dir = os.path.join(base, "cli-verify-args-out")
        os.makedirs(out_dir)
        for dropped in ("--week", "--out-dir", "--produced-by"):
            write = {"--week": "5", "--out-dir": out_dir, "--produced-by": "Robin Vale"}
            write.pop(dropped)
            argv = common + [token for pair in write.items() for token in pair]
            refused = subprocess.run(argv, capture_output=True, text=True, timeout=300, env=env)
            assert refused.returncode == 2 and dropped in refused.stderr \
                and "required unless --verify" in refused.stderr \
                and "Traceback" not in refused.stderr, \
                (dropped, refused.returncode, refused.stderr[-300:])
            assert os.listdir(out_dir) == [], os.listdir(out_dir)
    positive("AGM173", "--verify NEEDS ONLY WHAT IT READS: with no --week, --out-dir or "
                       "--produced-by the real CLI verifies AGM166's note byte-exact (exit 0, JSON "
                       "and plain), while a write missing any one of them is a usage error (exit 2) "
                       "that names it and writes nothing", _cli_verify_needs_only_what_it_reads)

    def _ordinary_boundary_and_producer_check():
        assert "export" in ostate, "AGM166 wrote no ordinary export"
        out_dir = os.path.join(base, "ordinary-audit-out")
        os.makedirs(out_dir)
        world = os.path.normcase(os.path.abspath(base))
        with OpenAudit() as audit:
            result = exporter.export_guide_planning(official.resolved_rel, official.inputs,
                                                    schedule_path, 5, out_dir,
                                                    produced_by="Robin Vale",
                                                    produced_on="2099-09-15")
        allow = {os.path.normcase(os.path.abspath(p)) for p in (
            os.path.join(official.inputs, official.resolved_rel),
            os.path.join(official.inputs, "program_approval.%s.yml" % official.digest[:12]),
            os.path.join(official.inputs, "program_summary.%s.md" % official.digest[:12]),
            schedule_path)}
        opened = {p for p in audit.opened if p.startswith(world)}
        written = os.path.normcase(os.path.abspath(result["export"]))
        stray = sorted(p for p in opened if p not in allow and p != written)
        assert not stray, "the activated exporter opened files outside its allowlist: %s" % stray
        assert allow <= opened, "an allowlisted input was not read: %s" % sorted(allow - opened)
        enumerated = sorted(p for p in set(audit.enumerated) if p.startswith(world))
        assert not enumerated, "the activated exporter enumerated %s" % enumerated
        # the authority it corroborated is the repository's own recorded decision, not the world's
        repo = os.path.normcase(os.path.abspath(ROOT)) + os.sep
        record_path = os.path.normcase(os.path.abspath(os.path.join(ROOT, *ACTIVATION_REL.split("/"))))
        assert record_path in {p for p in audit.opened if p.startswith(repo)}
        assert result["written"] is True and result["execution_scope"] == "ordinary", result
        assert _sha(result["export"]) == _sha(ostate["export"]), \
            "the in-process normal entry and the CLI must write the same bytes"
        # the producer check re-derives the ordinary export byte-exact from its own program ...
        assert not export_check.validate_path(result["export"], input_root=official.inputs,
                                              plan_rel=official.resolved_rel, schedule=schedule_path)
        # ... and a synthetic evaluation export RELABELED ordinary is not what any ordinary program
        # yields: the consumer binds metadata and never opens a program, so source authority stays
        # with this re-derivation, which refuses it
        relabeled = os.path.join(base, "relabeled-ordinary-export.yml")
        _write(relabeled, _read(export_path).replace("execution_scope: synthetic_evaluation",
                                                     "execution_scope: ordinary"))
        assert _read(relabeled) != _read(export_path)
        problems = export_check.validate_path(relabeled, input_root=program.inputs,
                                              plan_rel=program.resolved_rel, schedule=schedule_path)
        assert problems and "never leaves the synthetic evaluation path" in problems[0], problems[:2]
    positive("AGM167", "THE FOUR-FILE BOUNDARY ON THE ACTIVATED PATH: the normal entry over the "
                       "sentinel-planted official program opens exactly its four allowlisted files "
                       "(its authority is the repository's recorded decision), enumerates nothing, "
                       "and writes the CLI's bytes; the producer check re-derives that export, and "
                       "refuses a synthetic evaluation export relabeled ordinary",
             _ordinary_boundary_and_producer_check)

    def _ordinary_weekly_plan():
        assert "export" in ostate, "AGM166 wrote no ordinary export"
        root = _copy_guide_world(base, "guide-ordinary")
        name = os.path.basename(ostate["export"])
        shutil.copyfile(ostate["export"], os.path.join(root, "projections", name))
        shutil.copyfile(export_path, os.path.join(root, "projections", os.path.basename(export_path)))
        rel = "projections/%s" % name
        # THE ORDINARY PATH: no in-process keyword and no authority override
        out = wig.prepare_plan(_plan_with(ALLOC_OK, "ordinary-weekly", projection_rel=rel, root=root),
                               root)
        resolved = yaml.safe_load(_read(out["resolved"]))
        plans = resolved[plan_check.TIMING_DERIVED_KEY]
        by_scope = {tp["scope_id"]: tp for tp in plans}
        assert sorted(by_scope) == ["friday", "monday"], sorted(by_scope)
        fri, mon = by_scope["friday"], by_scope["monday"]
        assert (fri["meeting_minutes"], fri["allocated_minutes"], fri["remaining_minutes"]) == \
            (50, 18, 32), fri
        assert (mon["allocated_minutes"], mon["remaining_minutes"]) == (12, 38), mon
        assert resolved[plan_check.TIMING_REQUEST_KEY] == ALLOC_OK
        assert plans == gstate["plans"], \
            "the ordinary path derives exactly what the synthetic path derives from the same facts"
        summary = _read(out["summary"])
        for needle in ("Class time set aside for graded work",
                       "Week 5 quiz (quiz) is planned for 15 minutes",
                       "sets aside 15 minutes plus 3 for handing out and collecting, leaving 32 "
                       "of the meeting's 50 minutes",
                       "planned length from the assessment plan, not a measured time",
                       "no finished assessment is implied to exist"):
            assert needle in summary, "the summary does not disclose %r" % needle
        # on the same ordinary path the synthetic evaluation export still refuses ...
        try:
            wig.prepare_plan(_plan_with(ALLOC_OK, "ordinary-weekly-synthetic",
                                        projection_rel=export_rel, root=root), root)
            raise AssertionError("the activated ordinary path admitted a synthetic evaluation export")
        except wig.WeeklyInstructorGuideError as e:
            assert "never feeds an ordinary guide" in str(e), e
        # ... and the in-process synthetic seam refuses the ordinary export
        try:
            _sprep(_plan_with(ALLOC_OK, "ordinary-weekly-seam", projection_rel=rel, root=root), root)
            raise AssertionError("the synthetic seam admitted an ordinary export")
        except wig.WeeklyInstructorGuideError as e:
            assert "SYNTHETIC EVALUATION REFUSED" in str(e), e
        ostate.update(root=root, out=out)
    positive("AGM168", "THE ORDINARY WEEKLY PLAN: bound to the ordinary export and resolved with no "
                       "keyword and no override, it derives Monday 10+2 and Friday 15+3 of 50 exactly "
                       "as the synthetic path derives them and discloses them as planned, not "
                       "measured; on the same path the synthetic evaluation export still refuses, and "
                       "the synthetic seam refuses the ordinary export", _ordinary_weekly_plan)

    def _ordinary_weekly_production():
        assert "out" in ostate, "AGM168 prepared no ordinary plan"
        root, out = ostate["root"], ostate["out"]
        # a CLEARLY SIMULATED fixture decision through the kernel's own ORDINARY recording seam
        approval = wig.record_approval(out["resolved"], root, "Casey Quill", "approved")
        resolved = yaml.safe_load(_read(out["resolved"]))
        d = _guide_document(os.path.basename(out["resolved"]), out["digest"],
                            time_plans=resolved[plan_check.TIMING_DERIVED_KEY], refs=refs)
        dpath = os.path.join(root, "guide_document.yml")
        _write_yaml(dpath, d)
        result = wig.produce(out["resolved"], approval, dpath, root)
        assert result["idempotent"] is False and result["mode"] == "initial", result
        target = os.path.join(homes, "ordinary-weekly")
        assert not pkg_check.validate_path(target, expected_target=target)
        frozen = os.path.join(target, wig.PROJECTION_REL)
        assert _sha(frozen) == _sha(ostate["export"]), "the frozen projection is the ordinary export"
        assert yaml.safe_load(_read(frozen))["execution_scope"] == "ordinary"
        pdf = os.path.join(target, wig.PDF_NAME)
        flat = " ".join(subprocess.run([pdf_programs.require("pdftotext"), pdf, "-"], capture_output=True,
                                       text=True, timeout=300).stdout.split())
        for needle in ("Time set aside for graded work",
                       "Week 5 quiz (quiz): planned for 15 minutes; 15 minutes set aside, plus 3 "
                       "for handing out and collecting.",
                       "32 of this meeting's 50 minutes remain for teaching.",
                       "Exit ticket (exit ticket): planned for 10 minutes; 10 minutes set aside, "
                       "plus 2 for handing out and collecting.",
                       "38 of this meeting's 50 minutes remain for teaching."):
            assert needle in flat, "the PRINTED ordinary guide does not carry %r" % needle
        delivery = os.path.join(delivered, "ordinary-weekly.pdf")
        assert os.path.isfile(delivery) and _sha(delivery) == _sha(pdf)
        # the run report is the CURRENT composition of the frozen records, and the one earlier
        # composition of the same records is still admitted: report compatibility is unchanged
        rdoc, rplan, rreceipt, pinned = _records(target)
        report = _read(os.path.join(target, wig.REPORT_REL))
        assert wig.compose_run_report(rdoc, rplan, rreceipt, pinned) == report
        earlier = wig.compose_legacy_run_report(rdoc, rplan, rreceipt, pinned)
        assert earlier != report, "the unallocated Wednesday reads differently in the earlier form"
        problems = _with_report(target, "ordinary-earlier", earlier)
        assert not problems, problems[:3]
        # idempotent recognition: the same approval again rewrites no package byte
        members = (wig.REPORT_REL, wig.RECEIPT_REL, wig.GUIDE_RECORD_REL, wig.MD_NAME, wig.PDF_NAME,
                   wig.PROJECTION_REL)
        before = {rel: _sha(os.path.join(target, rel)) for rel in members}
        again = wig.produce(out["resolved"], approval, dpath, root)
        assert again.get("idempotent") is True, again
        assert {rel: _sha(os.path.join(target, rel)) for rel in members} == before, \
            "recognition rewrote a package member"
        aid = yaml.safe_load(_read(os.path.join(target, wig.FROZEN_APPROVAL_REL)))["approval_id"]
        assert wig.load_ledger(aid)["events"][-1]["event"] == "recognized_prior_success"
    positive("AGM169", "ORDINARY PRODUCTION AND RECOGNITION: the one recorded (simulated) approval and "
                       "the ordinary produce yield a valid package whose frozen projection is the "
                       "ordinary export byte-for-byte and whose PRINTED text carries the approved "
                       "minutes; the report is the current composition and the earlier composition "
                       "of the same records is still admitted; a second produce is idempotent "
                       "recognition with every package byte unchanged", _ordinary_weekly_production)

    _ordinary_program_battery(base, official)


# =====================================================================================================
# CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001: producer -> Instructor Guide Program -> weekly child
# =====================================================================================================
_PROGRAM_LABELS = ("Week 1 quiz", "Week 2 quiz", "Exit ticket", "Homework set 2")
_PROGRAM_REFS = ("exit-tickets-w01-mon", "weekly-quizzes-w01-fri", "exit-tickets-w02-mon",
                 "weekly-quizzes-w02-fri", "homework-w02-fri")


def _string_leaves(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _string_leaves(v, "%s.%s" % (path, k) if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _string_leaves(v, "%s[%d]" % (path, i))
    elif isinstance(node, str):
        yield path, node


def _program_timing_battery(base, program):
    """The two-week Program over the ACTUAL producer's exports of the same planned-and-approved
    synthetic Assessment Program: the allocations are carried exactly, every derivation and
    refusal is the weekly kernel's, the one summary discloses the effect without naming an
    assessment, the approval binds it, drift refuses, the parent stays structural, and the whole
    path produces, fails honestly between children, resumes, recognizes, and reports — every
    seam reached with the in-process synthetic keyword and the ordinary path refusing."""
    if program.approval is None:
        fail("AGM140", "the Program timing battery needs the approved synthetic program", "AGM10 did not complete")
        return
    homes = os.path.join(base, "ph")   # SHORT: each child's render scratch nests beneath it
    delivered = os.path.join(base, "pd")
    os.makedirs(homes, exist_ok=True)
    os.makedirs(delivered, exist_ok=True)
    pstate = {}

    def _world():
        w = ProgramTimingWorld(base, "pa", program, homes, delivered)
        got = {wk: sorted((e["assessment_ref"], e["meeting_hint"], e["setting"],
                           e["planned_duration_minutes"]) for e in r["entries"])
               for wk, r in w.exports.items()}
        assert got == {1: [("exit-tickets-w01-mon", "monday", "in_class", 10),
                           ("weekly-quizzes-w01-fri", "friday", "in_class", 15)],
                       2: [("exit-tickets-w02-mon", "monday", "in_class", 10),
                           ("homework-w02-fri", "friday", "out_of_class", 80),
                           ("weekly-quizzes-w02-fri", "friday", "in_class", 15)]}, got
        for wk, r in w.exports.items():
            record = yaml.safe_load(_read(r["export"]))
            assert record["execution_scope"] == "synthetic_evaluation" and record["week"] == wk
            assert record["provenance"]["schedule_sha256"] == _sha(w.schedule)
        pstate["w"] = w
    positive("AGM140", "the ACTUAL producer's synthetic path exports teaching weeks 1 and 2 of the "
                       "two-week Program calendar from the approved synthetic program (in-class exit "
                       "ticket and quiz each week, an out-of-class homework in week 2), each "
                       "re-derived byte-exact by the producer's own verification", _world)
    if "w" not in pstate:
        return
    w = pstate["w"]

    def _round_trip():
        prepared = w.prepare()
        emit = w.emit(prepared)
        requested = {x["week"]: x[pplan.TIMING_KEY] for x in w.request["week_inputs"]}
        for e in emit["week_inventory"]:
            assert e["disposition"] == "produce", e
            assert e[pplan.TIMING_KEY] == requested[e["week"]], "carried EXACTLY"
            child = w.child_plan(emit, e["week"])
            assert child[plan_check.TIMING_REQUEST_KEY] == requested[e["week"]], "child carries it"
            plans = {tp["scope_id"]: (tp["allocated_minutes"], tp["remaining_minutes"],
                                      tp["meeting_minutes"])
                     for tp in child[plan_check.TIMING_DERIVED_KEY]}
            assert plans == {"monday": (12, 38, 50), "friday": (18, 32, 50)}, plans
            workload = child.get(plan_check.WORKLOAD_DERIVED_KEY)
            if e["week"] == 1:
                assert workload is None, workload
            else:
                assert [(r["assessment_ref"], r["setting"]) for r in workload] == \
                    [("homework-w02-fri", "out_of_class")], workload
        assert not pplan.validate_record(emit, resolved=True)
        again = w.prepare()
        assert again["digest"] == prepared["digest"], "request -> resolved -> re-resolved is exact"
        # re-resolving the RESOLVED plan reproduces it byte-for-byte (the kernel's own seam)
        resolved = igp.resolve_plan(igp.load_plan(prepared["resolved"]), w.input,
                                    synthetic_export_evaluation=True)
        assert igp.plan_digest({k: v for k, v in resolved.items()
                                if not str(k).startswith("_")}) == prepared["digest"]
        pstate.update(prepared=prepared, emit=emit)
    positive("AGM141", "the Program carries each week's allocations EXACTLY into its resolved "
                       "inventory and derived child; the WEEKLY kernel derives the time plans "
                       "(Monday 10+2 of 50, Friday 15+3 of 50) and the week-2 workload; re-planning "
                       "and re-resolving the resolved plan reproduce the identity exactly",
             _round_trip)
    if "emit" not in pstate:
        return
    prepared, emit = pstate["prepared"], pstate["emit"]

    def _disclosure():
        summary = _read(prepared["summary"])
        for needle in (
                "- Week 1 (2099-08-24 to 2099-08-28): a guide IS made",
                "  - Monday, 2099-08-24: 10 minutes of class time set aside for one planned graded "
                "sitting, plus 2 for handing out and collecting; 38 of the meeting's 50 minutes "
                "remain for teaching.",
                "  - Wednesday, 2099-08-26: no class time is set aside for graded work.",
                "  - Friday, 2099-08-28: 15 minutes of class time set aside for one planned graded "
                "sitting, plus 3 for handing out and collecting; 32 of the meeting's 50 minutes "
                "remain for teaching.",
                "  - Friday, 2099-09-04: 15 minutes of class time set aside",
                "  - Outside class time: 1 planned graded item(s) done outside class, taking no "
                "class time.",
                "planned lengths, not measured times",
                "never gathered into one course-wide list here"):
            assert needle in summary, "the summary does not disclose %r" % needle
        assert summary.count("Outside class time") == 1, "week 2 only"
        for token in _PROGRAM_LABELS + _PROGRAM_REFS:
            assert token not in summary, "the program summary names %r" % token
        questions = [ln for ln in summary.split("\n")
                     if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
        assert questions == [igp.APPROVAL_QUESTION], questions
    positive("AGM142", "the one program summary discloses the allocation effect per week and meeting "
                       "in plain words (minutes set aside, handling, what remains; the meeting with "
                       "none; the out-of-class count) and names no assessment and no identifier",
             _disclosure)

    # EVERY variation plans in its OWN fresh session input root. A child left unchanged by a
    # variation resolves to the same child digest, and the weekly kernel's digest-scoped approval
    # template names the stem-bearing resolved file, so re-planning under another request name in
    # the SAME root refuses as an immutable artifact before the variation is even measured (the
    # kernels' existing posture, observed in this mission's first development run).
    def _through_program(name, mutate, schedule_edit=None, synthetic=True):
        world = ProgramTimingWorld(base, name, program, homes, delivered,
                                   schedule_edit=schedule_edit)
        plan = copy.deepcopy(world.request)
        if mutate is not None:
            mutate(plan)
        return world.prepare(plan, synthetic=synthetic)

    negative("AGM143", "the ORDINARY Program path (no in-process keyword) refuses the synthetic "
                       "export at the child — an ordinary call never admits one",
             "never feeds an ordinary guide",
             lambda: _through_program("po", None, synthetic=False))

    def _week(plan, week):
        return next(x for x in plan["week_inputs"] if x["week"] == week)

    negative("AGM144", "UNALLOCATED ASSESSMENT through the Program: week 1 omits the quiz it places "
                       "in class, and the child refuses", "UNALLOCATED ASSESSMENT",
             lambda: _through_program("u1", lambda p: _week(p, 1).update(
                 {pplan.TIMING_KEY: _week(p, 1)[pplan.TIMING_KEY][:1]})))
    negative("AGM145", "TIMING CONFLICT through the Program: 12 minutes set aside for the planned "
                       "15-minute quiz refuses", "TIMING CONFLICT",
             lambda: _through_program("c1", lambda p: _week(p, 1)[pplan.TIMING_KEY][1].update(
                 {"sitting_minutes": 12})))
    negative("AGM146", "a WRONG-MEETING allocation (the Friday quiz allocated on Wednesday) refuses",
             "meeting-scoped time agrees with the placement",
             lambda: _through_program("m1", lambda p: _week(p, 1)[pplan.TIMING_KEY][1].update(
                 {"meeting_scope": "wednesday"})))
    negative("AGM147", "class time allocated to the out-of-class homework refuses (WORKLOAD, NOT "
                       "CLASS TIME)", "WORKLOAD, NOT CLASS TIME",
             lambda: _through_program("h1", lambda p: _week(p, 2)[pplan.TIMING_KEY].append(
                 {"assessment_ref": "homework-w02-fri", "meeting_scope": "friday",
                  "sitting_minutes": 80})))
    negative("AGM148", "a DUPLICATE allocation refuses at the program grammar", "repeats",
             lambda: _through_program("d1", lambda p: _week(p, 1)[pplan.TIMING_KEY].append(
                 dict(_week(p, 1)[pplan.TIMING_KEY][0]))))
    negative("AGM149", "a MISMATCHED WEEK/EXPORT (week 2 bound to week 1's export) refuses at the "
                       "child", "covers week 1, not the plan's week 2",
             lambda: _through_program("x1", lambda p: _week(p, 2).update(
                 {"assessment_projection": dict(_week(p, 1)["assessment_projection"])})))
    negative("AGM150", "a week naming an assessment its own export does not carry (week 2 "
                       "allocating week 1's quiz) refuses", "does not carry",
             lambda: _through_program("r1", lambda p: _week(p, 2)[pplan.TIMING_KEY][1].update(
                 {"assessment_ref": "weekly-quizzes-w01-fri"})))
    negative("AGM151", "OVERFILLED MEETING through the Program: a 15-minute Friday span holding "
                       "15 + 3 refuses (the exports re-placed against that calendar)",
             "OVERFILLED MEETING",
             lambda: _through_program("of", None, schedule_edit=lambda t: t.replace(
                 'date: "2099-08-28", slot: morning block, time: "9:05-9:55 AM"',
                 'date: "2099-08-28", slot: morning block, time: "9:05-9:20 AM"')))
    negative("AGM152", "UNMEASURABLE MEETING through the Program: a Friday with no stated span "
                       "cannot host an allocation", "UNMEASURABLE MEETING",
             lambda: _through_program("um", None, schedule_edit=lambda t: t.replace(
                 'date: "2099-08-28", slot: morning block, time: "9:05-9:55 AM"}',
                 'date: "2099-08-28", slot: morning block}')))

    # ---- the one approval binds the allocations; drift after approval refuses -------------------
    def _approved(name):
        world = ProgramTimingWorld(base, name, program, homes, delivered)
        prepared_ = world.prepare()
        approval_ = world.approve(prepared_)
        docs_ = world.write_documents(world.emit(prepared_))
        return world, prepared_, approval_, docs_

    def _binding():
        record = yaml.safe_load(_read(w.approve(prepared)))
        assert record["plan_digest"] == prepared["digest"]
        assert record["summary_sha256"] == _sha(prepared["summary"])
        pstate["approval"] = os.path.join(w.input, "program_approval.%s.yml"
                                          % prepared["digest"][:12])
        # the recorded approval cannot drive a revised plan: one changed handling minute is a new
        # plan identity (planned, as every revision is, in its own session input root)
        rv = ProgramTimingWorld(base, "rv", program, homes, delivered)
        revised = copy.deepcopy(rv.request)
        _week(revised, 1)[pplan.TIMING_KEY][1]["transition_minutes"] = 2
        other = rv.prepare(revised)
        assert other["digest"] != prepared["digest"], "a changed allocation is a new identity"
        other_emit = rv.emit(other)
        drift = igp._approval_problems(igp.load_approval(pstate["approval"]), other_emit, rv.input)
        assert drift and drift[0].startswith("MATERIAL DRIFT"), drift[:1]
        docs = rv.write_documents(other_emit)
        try:
            igp.produce(other["resolved"], pstate["approval"], docs, rv.input,
                        synthetic_export_evaluation=True)
            raise AssertionError("an approval drove a plan it does not bind")
        except igp.InstructorGuideProgramError as e:
            assert "binds plan_ref" in str(e) or "MATERIAL DRIFT" in str(e), e
        assert not os.path.exists(rv.target) and not os.path.exists(w.target), \
            "nothing was produced"
    positive("AGM153", "the one fixture approval binds the plan digest (covering every week's "
                       "allocations and child digest) and the disclosing summary's bytes; a revised "
                       "handling minute is a new plan identity the old approval cannot drive",
             _binding)

    def _drift_allocation():
        world, prepared_, approval_, docs_ = _approved("dA")
        path = prepared_["resolved"]
        text = _read(path)
        assert text.count("transition_minutes: 3") >= 1
        _write(path, text.replace("transition_minutes: 3", "transition_minutes: 2", 1))
        try:
            world.produce(prepared_, approval_, docs_)
            raise AssertionError("a drifted allocation was honored")
        except (igp.InstructorGuideProgramError, wig.WeeklyInstructorGuideError) as e:
            assert ("MATERIAL DRIFT" in str(e) or "immutable and digest-scoped" in str(e)
                    or "digest scope" in str(e)), e
        assert not os.path.exists(world.target), "refused before any child act"
    positive("AGM154", "DRIFT AFTER APPROVAL (allocation): editing a bound allocation in the approved "
                       "resolved plan refuses before any child act (the re-derived child differs)",
             _drift_allocation)

    def _drift_export():
        world, prepared_, approval_, docs_ = _approved("dE")
        export = world.exports[1]["export"]
        _write(export, _read(export).replace("planned_duration_minutes: 15",
                                             "planned_duration_minutes: 16"))
        try:
            world.produce(prepared_, approval_, docs_)
            raise AssertionError("a drifted export was honored")
        except igp.InstructorGuideProgramError as e:
            assert "SOURCE DRIFT" in str(e) and "week 1 assessment projection" in str(e), e
        assert not os.path.exists(world.target)
        # and the calendar: a changed schedule byte is a changed program
        world2, prepared2, approval2, docs2 = _approved("dC")
        _write(world2.schedule, _read(world2.schedule) + "# edited after approval\n")
        try:
            world2.produce(prepared2, approval2, docs2)
            raise AssertionError("a drifted calendar was honored")
        except igp.InstructorGuideProgramError as e:
            assert "SOURCE DRIFT" in str(e) and "schedule calendar" in str(e), e
        assert not os.path.exists(world2.target)
    positive("AGM155", "DRIFT AFTER APPROVAL (source): a bound export edited after approval, and a "
                       "bound calendar edited after approval, each refuse SOURCE DRIFT before any "
                       "child act", _drift_export)

    # ---- production: a failure between the children, resume, recognition, report --------------
    def _wed_named(text):
        def edit(week, doc):
            if week == 2:
                for role in doc["roles"]:
                    for c in role.get("claims") or []:
                        if c.get("claim_id") == "ma-wed":
                            c["point_of_use_cue"] = text
        return edit

    def _produce_fail_resume():
        docs = w.write_documents(emit, edit=_wed_named("Friday's quiz runs 12 minutes."))
        try:
            w.produce(prepared, pstate["approval"], docs)
            raise AssertionError("week 2's contradictory Wednesday cue was produced")
        except igp.InstructorGuideProgramError as e:
            assert "week 2's child production refused" in str(e) and \
                "TIMING CONTRADICTION" in str(e), e
        aid = yaml.safe_load(_read(pstate["approval"]))["approval_id"]
        events = igp.load_ledger(aid)["events"]
        assert events[-1]["event"] == "program_attempt_failed" and events[-1]["week"] == 2, events[-1]
        assert os.path.isfile(os.path.join(w.target, "weeks", "week-01", wig.PDF_NAME)), \
            "the completed week-1 child stands"
        assert not os.path.exists(os.path.join(w.target, igp.RECORDS_REL)), "no manifest"
        assert os.path.isfile(os.path.join(w.target, igp.MARKER_REL)), "the marker stands"
        assert ppkg.validate_path(w.target), "an incomplete program never validates"
        # the corrected document (the agreeing named cue, plus an unrelated timed flow sentence)
        def fixed(week, doc):
            _wed_named("Friday's quiz runs 15 minutes, plus 3 to hand out and collect.")(week, doc)
            if week == 2:
                for role in doc["roles"]:
                    if role.get("role_id") == "meeting_flow" and role.get("scope") == "wednesday":
                        role["claims"][0]["text"] = ("Spend 10 minutes on the summaries, then the "
                                                     "pricing.")
        docs = w.write_documents(emit, edit=fixed)
        result = w.produce(prepared, pstate["approval"], docs)
        assert result["produced_weeks"] == [1, 2], result
        wk1 = next(e for e in emit["week_inventory"] if e["week"] == 1)
        child_aid = "wiga-%s-%s" % (re.sub(r"^wigp-", "", wk1["child"]["plan_id"])[:60],
                                    wk1["child"]["plan_digest"][:8])
        assert any(e["event"] == "recognized_prior_success"
                   for e in wig.load_ledger(child_aid)["events"]), "week 1 was rebuilt, not recognized"
        assert not ppkg.validate_path(w.target)
        again = w.produce(prepared, pstate["approval"], docs)
        assert again.get("idempotent") is True, again
        assert not prr.verify_ledger(igp.load_ledger(aid), aid)
        pstate["docs"] = docs
    positive("AGM156", "the full path produces: week 2's drafted Wednesday cue timing the quiz at 12 "
                       "refuses in the child under the widened rule, the attempt fails honestly "
                       "(week 1 standing, marker standing, no manifest, never valid); the corrected "
                       "document resumes — week 1 recognized, week 2 produced, the parent package "
                       "valid — and a third call is idempotent recognition", _produce_fail_resume)
    if "docs" not in pstate:
        return

    def _outputs_and_report():
        manifest = yaml.safe_load(_read(os.path.join(w.target, igp.RECORDS_REL,
                                                     "program_manifest.yml")))
        assert manifest["counts"] == {"produce": 2, "no_instruction": 0, "hold": 0, "defer": 0}
        frozen = yaml.safe_load(_read(os.path.join(w.target, igp.RECORDS_REL,
                                                   "approved_program_plan.yml")))
        assert [e[pplan.TIMING_KEY] for e in frozen["week_inventory"]] == \
            [x[pplan.TIMING_KEY] for x in w.request["week_inputs"]], "the frozen plan binds them"
        # PARENT PRIVACY: every parent record is structural; the refs appear ONLY inside the
        # allocations, and no label reaches any parent record
        for name in ppkg.RECORD_NAMES:
            text = _read(os.path.join(w.target, igp.RECORDS_REL, name))
            for label in _PROGRAM_LABELS:
                assert label not in text, "%s carries the label %r" % (name, label)
        for path, leaf in _string_leaves(frozen):
            if any(ref in leaf for ref in _PROGRAM_REFS):
                assert pplan.TIMING_KEY in path and path.endswith("assessment_ref"), path
        for wk in (1, 2):
            pdf = os.path.join(w.target, "weeks", "week-%02d" % wk, wig.PDF_NAME)
            delivered_pdf = os.path.join(w.delivery, "week-%02d" % wk,
                                         "stat20100-week-%02d-instructor-guide.pdf" % wk)
            assert _sha(pdf) == _sha(delivered_pdf)
            # READING ORDER, not -layout: the meeting page is two-column, and a layout extraction
            # interleaves the neighbouring column into a wrapped line (observed on Monday's line in
            # this mission's first development run); the kernel's own extraction reads this order
            text = subprocess.run([pdf_programs.require("pdftotext"), pdf, "-"], capture_output=True,
                                  text=True, timeout=300).stdout
            flat = " ".join(text.split())
            for needle in ("Time set aside for graded work",
                           "Week %d quiz (quiz): planned for 15 minutes; 15 minutes set aside, "
                           "plus 3 for handing out and collecting." % wk,
                           "Exit ticket (exit ticket): planned for 10 minutes; 10 minutes set "
                           "aside, plus 2 for handing out and collecting.",
                           "32 of this meeting's 50 minutes remain for teaching.",
                           "38 of this meeting's 50 minutes remain for teaching."):
                assert needle in flat, "week %d's PRINTED guide lacks %r" % (wk, needle)
            if wk == 2:
                assert "Homework set 2 (homework): planned for 80 minutes of work outside class" \
                    in flat
        report = _read(os.path.join(w.target, "weeks", "week-02", wig.REPORT_REL))
        line = [ln for ln in report.splitlines() if ln.startswith("- Displayed pacing, Wednesday:")][0]
        for needle in ("NOT checked as a meeting",
                       "1 timed sentence(s) named an allocated assessment and agreed",
                       "1 timed sentence(s) named no allocated assessment and were NOT checked — "
                       "the Wednesday page's meeting_flow (claim fl-wed)"):
            assert needle in line, (needle, line)
        rep = igp.report(prepared["resolved"], pstate["approval"], w.input,
                         synthetic_export_evaluation=True)
        assert rep["intact"] == [1, 2] and not rep["revised"] and not rep["broken"], rep
    positive("AGM157", "the completed program: manifest counts exact, the frozen plan binds each "
                       "week's allocations, no parent record carries a label and references appear "
                       "only inside the allocations, both delivered PDFs equal their packages and "
                       "PRINT the approved sitting and handling minutes (and week 2's workload), "
                       "week 2's report separates the named and unrelated Wednesday facts, and the "
                       "report seam finds both weeks intact", _outputs_and_report)

    negative("AGM158", "the report seam WITHOUT the in-process keyword refuses a synthetic-evaluation "
                       "program: the ordinary path never re-admits its exports",
             "never feeds an ordinary guide",
             lambda: igp.report(prepared["resolved"], pstate["approval"], w.input))

    def _undeclared_through_program():
        # the same synthetic program with NO family declaring where its graded work happens: every
        # entry exports `undeclared`, nothing may be allocated class time, and the one summary says
        # the setting is not stated and sets nothing aside — the workload path of the disclosure
        program_u = ProgramWorld(base, "apu", declare_settings=False)
        program_u.plan()
        program_u.approve()
        world = ProgramTimingWorld(base, "pu", program_u, homes, delivered)
        for wk, r in world.exports.items():
            assert r["entries"] and all(e["setting"] == "undeclared" for e in r["entries"]), wk
        plan = copy.deepcopy(world.request)
        for x in plan["week_inputs"]:
            x.pop(pplan.TIMING_KEY)
        prepared_u = world.prepare(plan)
        emit_u = world.emit(prepared_u)
        assert not any(pplan.TIMING_KEY in e for e in emit_u["week_inventory"])
        for e in emit_u["week_inventory"]:
            child = world.child_plan(emit_u, e["week"])
            assert child.get(plan_check.TIMING_DERIVED_KEY) is None
            assert {r["setting"] for r in child[plan_check.WORKLOAD_DERIVED_KEY]} == {"undeclared"}
        summary = _read(prepared_u["summary"])
        for needle in ("  - Monday, 2099-08-24: no class time is set aside for graded work.",
                       "  - Friday, 2099-09-04: no class time is set aside for graded work.",
                       "  - Setting not stated: 2 planned graded item(s) whose setting the "
                       "assessment plan does not state, so no class time is set aside for them and "
                       "the teaching flow does not assume them.",
                       "  - Setting not stated: 3 planned graded item(s)"):
            assert needle in summary, "the summary does not disclose %r" % needle
        assert "minutes of class time set aside" not in summary
        for token in _PROGRAM_LABELS + _PROGRAM_REFS:
            assert token not in summary, "the program summary names %r" % token
        # and an allocation for an undeclared entry refuses at the child
        world2 = ProgramTimingWorld(base, "pv", program_u, homes, delivered)
        try:
            world2.prepare()
            raise AssertionError("class time was allocated to an undeclared entry")
        except igp.InstructorGuideProgramError as e:
            assert "SETTING UNDECLARED" in str(e), e
    positive("AGM159", "UNDECLARED SETTINGS through the Program: every entry exports undeclared, a "
                       "week with no allocation derives only the workload block, the summary says "
                       "the setting is not stated and sets nothing aside (no name, no identifier), "
                       "and allocating class time to an undeclared entry refuses (SETTING "
                       "UNDECLARED)", _undeclared_through_program)


# =====================================================================================================
# CURR-ASSESSMENT-GUIDE-TIMING-INTEGRATION-ACTIVATION-V01-001: the ORDINARY Program, activated
# =====================================================================================================
def _ordinary_program_battery(base, official):
    """The same two-week Instructor Guide Program as AGM140-AGM159, over ORDINARY exports of the
    official-shaped synthetic program, on the ACTIVATED path: the producer's normal entry writes
    and verifies each week's export under the governed root, and planning, the one approval,
    production, recognition, and the report are reached WITHOUT the in-process keyword and without
    an authority override. Every word, date, and approval is invented; the approval is a fixture
    person's, never a claim that anyone approved a real program."""
    if official.approval is None:
        fail("AGM170", "the ordinary Program needs the approved official-shaped program",
             "AGM82 did not complete")
        return
    homes = os.path.join(base, "oh")   # SHORT: each child's render scratch nests beneath it
    delivered = os.path.join(base, "od")
    os.makedirs(homes, exist_ok=True)
    os.makedirs(delivered, exist_ok=True)
    ostate = {}

    def _plan_and_approve():
        w = ProgramTimingWorld(base, "oa", official, homes, delivered, ordinary=True)
        got = {wk: sorted((e["assessment_ref"], e["meeting_hint"], e["setting"],
                           e["planned_duration_minutes"]) for e in r["entries"])
               for wk, r in w.exports.items()}
        assert got == {1: [("exit-tickets-w01-mon", "monday", "in_class", 10),
                           ("weekly-quizzes-w01-fri", "friday", "in_class", 15)],
                       2: [("exit-tickets-w02-mon", "monday", "in_class", 10),
                           ("homework-w02-fri", "friday", "out_of_class", 80),
                           ("weekly-quizzes-w02-fri", "friday", "in_class", 15)]}, got
        for wk, r in w.exports.items():
            record = yaml.safe_load(_read(r["export"]))
            assert record["execution_scope"] == "ordinary" and record["week"] == wk, record
            assert record["provenance"]["program_plan_digest"] == official.digest
            assert record["provenance"]["schedule_sha256"] == _sha(w.schedule)
        prepared = w.prepare()   # the ORDINARY Program path: no keyword
        emit = w.emit(prepared)
        requested = {x["week"]: x[pplan.TIMING_KEY] for x in w.request["week_inputs"]}
        for e in emit["week_inventory"]:
            assert e["disposition"] == "produce", e
            assert e[pplan.TIMING_KEY] == requested[e["week"]], "carried EXACTLY"
            child = w.child_plan(emit, e["week"])
            assert child[plan_check.TIMING_REQUEST_KEY] == requested[e["week"]], "child carries it"
            plans = {tp["scope_id"]: (tp["allocated_minutes"], tp["remaining_minutes"],
                                      tp["meeting_minutes"])
                     for tp in child[plan_check.TIMING_DERIVED_KEY]}
            assert plans == {"monday": (12, 38, 50), "friday": (18, 32, 50)}, plans
            workload = child.get(plan_check.WORKLOAD_DERIVED_KEY)
            if e["week"] == 1:
                assert workload is None, workload
            else:
                assert [(r["assessment_ref"], r["setting"]) for r in workload] == \
                    [("homework-w02-fri", "out_of_class")], workload
        assert not pplan.validate_record(emit, resolved=True)
        assert w.prepare()["digest"] == prepared["digest"], "re-planning reproduces the identity"
        summary = _read(prepared["summary"])
        for needle in (
                "- Week 1 (2099-08-24 to 2099-08-28): a guide IS made",
                "  - Monday, 2099-08-24: 10 minutes of class time set aside for one planned graded "
                "sitting, plus 2 for handing out and collecting; 38 of the meeting's 50 minutes "
                "remain for teaching.",
                "  - Wednesday, 2099-08-26: no class time is set aside for graded work.",
                "  - Friday, 2099-09-04: 15 minutes of class time set aside",
                "  - Outside class time: 1 planned graded item(s) done outside class, taking no "
                "class time.",
                "planned lengths, not measured times"):
            assert needle in summary, "the summary does not disclose %r" % needle
        for token in _PROGRAM_LABELS + _PROGRAM_REFS:
            assert token not in summary, "the program summary names %r" % token
        w.approve(prepared)   # the ORDINARY recording seam; a clearly simulated fixture decision
        approval = os.path.join(w.input, "program_approval.%s.yml" % prepared["digest"][:12])
        record = yaml.safe_load(_read(approval))
        assert record["plan_digest"] == prepared["digest"]
        assert record["summary_sha256"] == _sha(prepared["summary"])
        # the in-process SYNTHETIC Program refuses the same ordinary exports at the child
        cross = ProgramTimingWorld(base, "ox", official, homes, delivered, ordinary=True)
        try:
            cross.prepare(synthetic=True)
            raise AssertionError("the in-process synthetic Program admitted ordinary exports")
        except (igp.InstructorGuideProgramError, wig.WeeklyInstructorGuideError) as e:
            assert "SYNTHETIC EVALUATION REFUSED" in str(e), e
        ostate.update(w=w, prepared=prepared, emit=emit, approval=approval)
    positive("AGM170", "THE ORDINARY PROGRAM PLAN: two weeks of ORDINARY exports from the normal "
                       "entry, planned with no keyword and no override — allocations carried "
                       "exactly, the weekly kernel's derivations (Monday 10+2 and Friday 15+3 of 50, "
                       "the week-2 workload), the summary's plain disclosure naming no assessment "
                       "and no identifier, and the one (simulated) approval binding the plan digest "
                       "and the summary bytes; the in-process synthetic Program refuses the same "
                       "ordinary exports", _plan_and_approve)
    if "approval" not in ostate:
        return

    def _produce_recognize_report():
        w, prepared, emit, approval = (ostate[k] for k in ("w", "prepared", "emit", "approval"))
        docs = w.write_documents(emit)
        result = w.produce(prepared, approval, docs)   # the ORDINARY Program path: no keyword
        assert result["produced_weeks"] == [1, 2], result
        assert not ppkg.validate_path(w.target)
        again = w.produce(prepared, approval, docs)
        assert again.get("idempotent") is True, again
        aid = yaml.safe_load(_read(approval))["approval_id"]
        assert not prr.verify_ledger(igp.load_ledger(aid), aid)
        manifest = yaml.safe_load(_read(os.path.join(w.target, igp.RECORDS_REL,
                                                     "program_manifest.yml")))
        assert manifest["counts"] == {"produce": 2, "no_instruction": 0, "hold": 0, "defer": 0}
        frozen = yaml.safe_load(_read(os.path.join(w.target, igp.RECORDS_REL,
                                                   "approved_program_plan.yml")))
        assert [e[pplan.TIMING_KEY] for e in frozen["week_inventory"]] == \
            [x[pplan.TIMING_KEY] for x in w.request["week_inputs"]], "the frozen plan binds them"
        # PARENT PRIVACY: every parent record stays structural
        for name in ppkg.RECORD_NAMES:
            text = _read(os.path.join(w.target, igp.RECORDS_REL, name))
            for label in _PROGRAM_LABELS:
                assert label not in text, "%s carries the label %r" % (name, label)
        for path, leaf in _string_leaves(frozen):
            if any(ref in leaf for ref in _PROGRAM_REFS):
                assert pplan.TIMING_KEY in path and path.endswith("assessment_ref"), path
        for wk in (1, 2):
            week_dir = os.path.join(w.target, "weeks", "week-%02d" % wk)
            frozen_export = os.path.join(week_dir, wig.PROJECTION_REL)
            assert _sha(frozen_export) == w.exports[wk]["export_sha256"]
            assert yaml.safe_load(_read(frozen_export))["execution_scope"] == "ordinary"
            pdf = os.path.join(week_dir, wig.PDF_NAME)
            delivered_pdf = os.path.join(w.delivery, "week-%02d" % wk,
                                         "stat20100-week-%02d-instructor-guide.pdf" % wk)
            assert _sha(pdf) == _sha(delivered_pdf)
            flat = " ".join(subprocess.run([pdf_programs.require("pdftotext"), pdf, "-"], capture_output=True,
                                           text=True, timeout=300).stdout.split())
            for needle in ("Time set aside for graded work",
                           "Week %d quiz (quiz): planned for 15 minutes; 15 minutes set aside, "
                           "plus 3 for handing out and collecting." % wk,
                           "Exit ticket (exit ticket): planned for 10 minutes; 10 minutes set "
                           "aside, plus 2 for handing out and collecting."):
                assert needle in flat, "week %d's PRINTED guide lacks %r" % (wk, needle)
        rep = igp.report(prepared["resolved"], approval, w.input)   # the ordinary report seam
        assert rep["intact"] == [1, 2] and not rep["revised"] and not rep["broken"], rep
    positive("AGM171", "ORDINARY PROGRAM PRODUCTION: with no keyword the Program produces both weekly "
                       "children through the weekly kernel (each frozen export the ordinary one, each "
                       "PRINTED guide carrying the approved minutes), the parent package validates, "
                       "no parent record carries a label and references appear only inside the "
                       "allocations, a second call is idempotent recognition with a valid ledger, "
                       "and the ordinary report seam finds both weeks intact",
             _produce_recognize_report)


def main():
    try:
        wig._edge_binary()
    except Exception as e:  # noqa: BLE001
        print("ERROR: %s" % e)
        print("RESULT: 1 ERROR")
        return 1
    if not pdf_programs.available("pdftotext", "pdfinfo"):
        print("ERROR: the PDF inspection tools (pdftotext + pdfinfo) are unavailable; this "
              "validator FAILS rather than skip-passing, and under the no-install posture it "
              "installs nothing")
        print("RESULT: 1 ERROR")
        return 1
    status_before = _git_status()
    # the kernels' gitignored private state, which git status cannot see: since the Program timing
    # battery (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001) both kernels run here, and neither may
    # write the repository's _state (the re-pointed EXECUTION_ROOT seam isolates them together)
    repo_state = [os.path.join(ROOT, "_state", d)
                  for d in ("weekly_instructor_guide", "instructor_guide_program")]
    state_before = [os.path.exists(p) for p in repo_state]
    system_temp = os.path.realpath(tempfile.gettempdir())
    base = os.path.realpath(tempfile.mkdtemp(prefix="v3-agm-validation-"))
    if os.path.dirname(base) != system_temp or not os.path.basename(base).startswith(
            "v3-agm-validation-"):
        print("ERROR: the temporary world %r is not a direct child of the resolved system temp "
              "directory %r — nothing was created or removed" % (base, system_temp))
        print("RESULT: 1 ERROR")
        return 1
    real_execution_root = wig.EXECUTION_ROOT
    wig.EXECUTION_ROOT = os.path.join(base, "harness-mirror")
    os.makedirs(wig.EXECUTION_ROOT, exist_ok=True)
    print("=== validate_v3_assessment_guide_metadata (isolated world: %s) ===" % base)
    real_roots = (wig.ROOT, pkg_check.ROOT)
    try:
        # (2026-10-02 activation) every first-format guide here is planned and produced under the
        # r1-current authority world; the weekly kernel's and package checker's ROOT are restored below
        try:
            AUTHORITY_ROOT[0] = r1_current_authority_world(os.path.join(base, "authority-r1"))
        except (AssertionError, OSError, yaml.YAMLError) as e:
            AUTHORITY_ROOT[0] = None
            ERRORS.append("the r1-current authority world could not be built, so no first-format case "
                          "ran: %s" % e)
        if AUTHORITY_ROOT[0]:
            wig.ROOT = pkg_check.ROOT = AUTHORITY_ROOT[0]
            print("authority: the r1-current world %s (the selector as it stood at canonical 639caf7)"
                  % AUTHORITY_ROOT[0])
            _run_battery(base)
            _r1_world_case()
    finally:
        wig.ROOT, pkg_check.ROOT = real_roots
        AUTHORITY_ROOT[0] = None
        wig.EXECUTION_ROOT = real_execution_root
        again = os.path.realpath(base)
        if os.path.dirname(again) == os.path.realpath(tempfile.gettempdir()) and \
                os.path.basename(again).startswith("v3-agm-validation-"):
            refused = _rmtree(again)
            if refused or os.path.isdir(again):
                time.sleep(2.0)
                refused = _rmtree(again)
            if refused or os.path.isdir(again):
                ERRORS.append("CLEANUP INCOMPLETE: the temporary world %r survived two removal "
                              "passes; %d path(s) refused" % (again, len(refused)))
        else:
            ERRORS.append("CLEANUP REFUSED: %r no longer resolves to a direct child of the system "
                          "temp directory; nothing was removed" % again)
    status_after = _git_status()
    if status_before != status_after:
        ERRORS.append("the repository's git status changed during validation:\n%s" % status_after)
    if [os.path.exists(p) for p in repo_state] != state_before:
        ERRORS.append("ZERO-WRITE VIOLATION: a repository _state directory appeared during "
                      "validation — the synthetic execution-root seam did not hold")
    print("cases: %d" % CASES[0])
    print("RESULT: %d ERROR" % len(ERRORS))
    for e in ERRORS:
        print("  ERROR: %s" % e)
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
