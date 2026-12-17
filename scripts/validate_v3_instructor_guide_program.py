#!/usr/bin/env python3
"""validate_v3_instructor_guide_program — the dedicated synthetic validator of the Instructor
Guide Program kernel v0.1 CANDIDATE (mission CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001).

ISOLATION, stated exactly: this validator creates its ENTIRE world inside one system temporary
directory — every session input root, every program target, every delivery root, and the mirror
BOTH kernels' attempt histories are written under (the weekly kernel's documented
synthetic-validation seam, wig.EXECUTION_ROOT, is re-pointed there and restored afterward; the
program kernel computes its own state paths from that same seam at call time, so one re-point
isolates both). It copies the wholly synthetic fixture corpus out of the repository, computes
every byte digest at run time, and writes NOTHING inside the repository: neither kernel's
`_state/` appears, no tracked file is touched, and `git status --porcelain` is proven
byte-identical before and after. It opens no assessment material, no real course, no private
workspace, and no linked worktree.

WHAT IT PROVES: the complete synthetic lifecycle of the candidate PARENT — quote-evidenced
complete-inventory resolution over the five-week synthetic term (produce / no_instruction /
hold / defer, failed only ever an attempt outcome), planning that writes no course output, the
one recorded program approval, TRUTHFUL projected child approvals accepted by the weekly kernel
through produce, revise, rerender, exact recovery, and settlement, serial child production with
per-week delivery directories, the marker-first completion declaration with restart-safe
resumption at every named interruption window, honest child-failure accounting with NO manifest,
idempotent recognition, the parent package's closed membership and exact reconciliation, the
three-state child report, and the focused refusals the mission names. A render REQUIRES the
locally installed print engine: a missing engine FAILS this validator, never a skip-pass.
Exit 0 = clean; prints RESULT: N ERROR. Evidence, not certification.

CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 (2026-09-22) adds IGP57-IGP58 on the unchanged
five-week corpus: a program that declares no assessment time allocation keeps every key, child,
summary line, and approval it had, and the in-process evaluation keyword is inert on it; and the
parent's own allocation refusals hold before any child is derived. The producer -> Program ->
child timing path over real planning exports is proved by the assessment-guide metadata
validator (AGM140-AGM159), which owns the synthetic Assessment Program world.

THE 2026-10-02 ACTIVATION (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, integration and activation). Every
week of a new Program plan now inherits the teaching format. The five-week corpus is a first-format
corpus, so IGP01-IGP58 run under an r1-current authority world (the selector as it stood at canonical
639caf7 and byte copies of every template profile, the instructor-guide decision records, and the
Program runbook and policy), built in the same temporary directory, with the weekly
kernel's and the weekly package checker's ROOT re-pointed there and restored afterward (IGP59 records
it). IGP53 reads the repository's own live default. IGP60-IGP62 run under the repository's actual
activation: a Program over two teaching-format weeks resolves, is approved, and produces, and a week that
declares allocations or binds a planning export is refused by name.

CURR-AUTHORSHIP-NAME-SCREEN-V01-001 (2026-10-21; rule B under its addenda 01 and 02, 2026-10-22) adds the NS
cases, after every case above. Every authorship name screen in the repository now refuses a name only when its
old test AND the one shared name matcher in scripts/_name_screen.py both match, so "Jane Abbott", "Pat
Selfridge" and "Jo Agentson" pass while "the harness", "Claude Code", "a bot", "a robot" and "claudebot"
refuse. A Program approval records a person's decision in their own name, so the mission's table and addendum
01's rows are carried here, once, through every name screen the census found, each driven through its own entry
point (the Program approval's own gate is the union gate, case prefix NUN); NSM01-NSM04 test the matcher
directly, and NSM05 (2026-12-15) holds every screen that names an AI product to the same list of them. The
battery reads committed records and writes only inside this run's temporary world.

CURR-HARNESS-V1-FINAL-TIDY-001 (2026-12-16) adds IGP65-IGP67 on the five-week corpus: the parent-record screen
that runs when a program closes is now asked when its plan is resolved and when its approval is recorded, and
the approver's own quoted sentence may name a folder. Both whole-semester programs of December 2026 had stopped
at the last step, with every guide made, because the sentence approving them said where to save the drafts.
"""
import contextlib
import copy
import io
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
import _instructor_guide_program as igp  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import _weekly_instructor_guide as wig  # noqa: E402
import authoring_cli  # noqa: E402
import check_instructor_guide_program_approval_structure as pappr  # noqa: E402
import check_instructor_guide_program_documents as pdocs  # noqa: E402
import check_instructor_guide_program_package as ppkg  # noqa: E402
import check_instructor_guide_program_plan_structure as pplan  # noqa: E402
import check_instructor_guide_program_runtime_records as prr  # noqa: E402
import check_weekly_instructor_guide_approval_structure as wappr  # noqa: E402
import check_weekly_instructor_guide_default_authority as wda  # noqa: E402
import check_weekly_instructor_guide_package as wpkg  # noqa: E402  (its ROOT moves with the kernel's)

ROOT = os.path.dirname(HERE)
FIXTURES = os.path.join(ROOT, "examples", "instructor_guide_program_fixtures")

ERRORS = []
CASES = [0]

_cases = rt.PrintingCases(CASES, ERRORS, detail_excerpt=400, needle_excerpt=300)
ok, fail, positive, negative = _cases.ok, _cases.fail, _cases.positive, _cases.negative
_sha, _read, _write = rt.sha256_file, rt.read_text, rt.write_text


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


def _copy_fixture_world(base, name):
    input_root = os.path.join(base, name)
    for sub in ("course_sources", "public_course", "instructor_input"):
        shutil.copytree(os.path.join(FIXTURES, sub), os.path.join(input_root, sub))
        for dirpath, dirnames, filenames in os.walk(os.path.join(input_root, sub)):
            for n in dirnames + filenames:
                try:
                    os.chmod(os.path.join(dirpath, n), stat.S_IWRITE)
                except OSError:
                    pass
    return input_root


def _patched_program(input_root, target_root, delivery_root):
    plan = yaml.safe_load(_read(os.path.join(FIXTURES, "program.request.yml")))
    s = plan["sources"]
    s["official_syllabus"]["sha256"] = _sha(
        os.path.join(input_root, "course_sources", "syllabus.md"))
    s["schedule_calendar"]["sha256"] = _sha(
        os.path.join(input_root, "course_sources", "schedule.yml"))
    for m in s["public_course"]["members"]:
        m["sha256"] = _sha(os.path.join(input_root, *m["path"].split("/")))
    for w in plan["week_inputs"]:
        w["instructor_input"]["sha256"] = _sha(
            os.path.join(input_root, *w["instructor_input"]["path"].split("/")))
    plan["target_root"] = target_root.replace("\\", "/")
    plan["delivery"]["clean_pdf_root"] = delivery_root.replace("\\", "/")
    return plan


def _write_program(input_root, plan, name="program.yml"):
    path = os.path.join(input_root, name)
    _write(path, yaml.safe_dump(plan, sort_keys=False))
    return path


def _patched_doc(week, plan_ref, plan_digest):
    doc = yaml.safe_load(_read(os.path.join(FIXTURES, "guide_document.week%02d.yml" % week)))
    doc["plan_ref"] = plan_ref
    doc["plan_digest"] = plan_digest
    return doc


def _write_documents(input_root, emit):
    entries = []
    for e in emit["week_inventory"]:
        if e["disposition"] != "produce":
            continue
        doc = _patched_doc(e["week"], e["child"]["plan_ref"], e["child"]["plan_digest"])
        name = "guide_document.week%02d.yml" % e["week"]
        _write(os.path.join(input_root, name), yaml.safe_dump(doc, sort_keys=False))
        entries.append({"week": e["week"], "path": name,
                        "sha256": _sha(os.path.join(input_root, name)),
                        "child_plan_digest": e["child"]["plan_digest"]})
    manifest = {"schema_type": pdocs.SCHEMA,
                "program_plan_digest": igp.plan_digest(emit), "entries": entries}
    path = os.path.join(input_root, "documents.yml")
    _write(path, yaml.safe_dump(manifest, sort_keys=False))
    return path


def _load_emit(resolved_path):
    return {k: v for k, v in igp.load_plan(resolved_path).items()
            if not str(k).startswith("_")}


def _git_status():
    out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True,
                         text=True, timeout=300)
    return out.stdout


def _new_world(base, homes, delivered, tag):
    input_root = _copy_fixture_world(base, "input-%s" % tag)
    target = os.path.join(homes, "program-%s" % tag)
    droot = os.path.join(delivered, "delivered-%s" % tag)
    plan = _patched_program(input_root, target, droot)
    return input_root, target, droot, plan


def _prepared(base, homes, delivered, tag):
    input_root, target, droot, plan = _new_world(base, homes, delivered, tag)
    path = _write_program(input_root, plan)
    out = igp.prepare_plan(path, input_root)
    return input_root, target, droot, out


def _approved(base, homes, delivered, tag):
    input_root, target, droot, out = _prepared(base, homes, delivered, tag)
    approval = igp.record_approval(out["resolved"], input_root, "Casey Quill", "approved")
    emit = _load_emit(out["resolved"])
    docs = _write_documents(input_root, emit)
    return {"input": input_root, "target": target, "delivery": droot, "resolved":
            out["resolved"], "digest": out["digest"], "approval": approval, "docs": docs,
            "emit": emit}


# ---------------------------------------------------------------------------------------------------
# the r1-current authority world (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, integration and activation)
# ---------------------------------------------------------------------------------------------------
# Since the 2026-10-02 owner epoch the repository's weekly default is the TEACHING FORMAT, and every
# week of a new Program plan inherits it. The five-week corpus above is a FIRST format corpus (its
# instructor-input records carry that format's teaching decisions, and its documents are that format's),
# so IGP01-IGP58 run under an authority world in which the 2026-08-29-r1 epoch is current: the selector
# as it stood at canonical 639caf7 (its pointer and its listing put back; the 2026-10-02 entry absent)
# and byte copies of every record the kernels read through ROOT (the template profiles, the
# instructor-guide decision records as at 639caf7, the Program runbook and policy). `main` builds it
# inside this run's temporary world and re-points the weekly kernel's and the weekly package
# checker's ROOT at it for that battery (the Program reads the weekly kernel's); IGP59 records it.
# IGP60-IGP62 then run under the repository's actual activation. The offering-interpretation
# validator reuses this world for its Program case.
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
AUTHORITY_ROOT = [None]   # the r1-current world while IGP01-IGP59 run
OCTOBER_ROOT = [None]     # the 2026-10-02 authority world while IGP60-IGP62 run (since 2026-12-09)


def r1_current_authority_world(root):
    """Write the r1-current authority world under `root` and return `root`. It holds byte copies of
    every record the kernel and the package checker read through their ROOT: the whole template_profiles
    tree, every decisions/instructor_guide record as it stood at 639caf7 (the 2026-10-02 epoch is not
    copied), and the Program runbook and policy. The selector is the live one with its pointer and its
    listing put back as they stood at 639caf7: each listed epoch keeps its 639caf7 identity, version,
    path, and digest, checked against the live listing and the bytes on disk before anything is copied.
    The world must validate live, or this raises."""
    live = yaml.safe_load(_read(os.path.join(ROOT, *wda.SELECTOR_RECORD.split("/")))) or {}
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
        if rel not in (ACTIVATION_EPOCH_REL, LIVE_EPOCH_REL, wda.SELECTOR_RECORD) and \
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
    path = os.path.join(root, *wda.SELECTOR_RECORD.split("/"))
    with open(path, "wb") as fh:
        fh.write(yaml.safe_dump(selector, sort_keys=False, allow_unicode=True,
                                width=100000).encode("utf-8"))
    problems = wda.validate_live(root)
    assert not problems, "the r1-current authority world does not validate: %s" % problems[:3]
    return root


# ---------------------------------------------------------------------------------------------------
# a teaching-format Program world, under the actual activation (IGP60-IGP62)
# ---------------------------------------------------------------------------------------------------
# The same five-week synthetic term, built in this run's temporary world from the committed corpora with
# nothing new committed: each produce week (2 and 5) binds the teaching format's synthetic instructor-
# input record (one term decision, the access preparation the format prints), the week page the
# teaching format's synthetic document was written from, and a not_applicable assessment projection.
WIG_FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")
TEACHING_DOC = os.path.join(WIG_FIXTURES, "teaching_format", "guide_document.week05.teaching.yml")
TEACHING_INPUT = os.path.join(WIG_FIXTURES, "teaching_format", "teaching_decisions.teaching.yml")
TEACHING_PAGE = os.path.join(WIG_FIXTURES, "public_course", "week05-comparing-groups.md")
TEACHING_EXPORT = os.path.join(WIG_FIXTURES, "projections", "projection.week05.export.clean.yml")
TEACHING_NOT_APPLICABLE = "the teaching format leaves graded work out of the guide"
TEACHING_WEEK_PAGE = "public_course/week05-comparing-groups.md"


def _teaching_program_world(base, homes, delivered, tag):
    input_root, target, droot, plan = _new_world(base, homes, delivered, tag)
    shutil.copyfile(TEACHING_INPUT, os.path.join(input_root, "instructor_input", "teaching.yml"))
    page = os.path.join(input_root, *TEACHING_WEEK_PAGE.split("/"))
    os.chmod(page, stat.S_IWRITE)
    shutil.copyfile(TEACHING_PAGE, page)
    for m in plan["sources"]["public_course"]["members"]:
        m["sha256"] = _sha(os.path.join(input_root, *m["path"].split("/")))
    for w in plan["week_inputs"]:
        if w["week"] in (2, 5):
            w["instructor_input"] = {"path": "instructor_input/teaching.yml",
                                     "sha256": _sha(os.path.join(input_root, "instructor_input",
                                                                 "teaching.yml"))}
            w["assessment_projection"] = {"status": "not_applicable",
                                          "reason": TEACHING_NOT_APPLICABLE}
            w["public_course_members"] = ["public_course/index.md", TEACHING_WEEK_PAGE]
    return input_root, target, droot, plan


def _teaching_documents(input_root, emit):
    """The teaching format's synthetic document, bound to each produce week's resolved child: its plan
    identity, the week's number and theme, and the plan-mirroring fields (the offering, the meeting
    scopes, the dropped meetings), none of which the teaching format prints."""
    entries = []
    for e in emit["week_inventory"]:
        if e["disposition"] != "produce":
            continue
        child = yaml.safe_load(_read(os.path.join(input_root, e["child"]["plan_ref"])))
        doc = yaml.safe_load(_read(TEACHING_DOC))
        doc["guide_id"] = "wig-stat20100-f2099-week%02d-teaching" % e["week"]
        doc["plan_ref"] = e["child"]["plan_ref"]
        doc["plan_digest"] = e["child"]["plan_digest"]
        doc["course"]["offering"] = child["course"]["offering"]
        doc["week"] = {"number": child["week"]["number"], "theme": child["week"]["theme"]}
        doc["meeting_scopes"] = [{"scope_id": m["scope_id"], "label": m["label"],
                                  "order_index": m["order_index"]} for m in child["meeting_instances"]]
        doc["dropped_meetings"] = [{"weekday": m["weekday"], "reason": m["reason"]}
                                   for m in (child.get("dropped_meetings") or [])]
        name = "guide_document.week%02d.yml" % e["week"]
        _write(os.path.join(input_root, name), yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))
        entries.append({"week": e["week"], "path": name,
                        "sha256": _sha(os.path.join(input_root, name)),
                        "child_plan_digest": e["child"]["plan_digest"]})
    manifest = {"schema_type": pdocs.SCHEMA,
                "program_plan_digest": igp.plan_digest(emit), "entries": entries}
    path = os.path.join(input_root, "documents.yml")
    _write(path, yaml.safe_dump(manifest, sort_keys=False))
    return path


def _bind_export(input_root, week):
    """An AVAILABLE assessment projection the Program parent can bind: a planning export copied into the
    session root. The teaching format refuses it before any source is read, so its content is not used."""
    os.makedirs(os.path.join(input_root, "projections"), exist_ok=True)
    rel = "projections/week05.export.yml"
    shutil.copyfile(TEACHING_EXPORT, os.path.join(input_root, *rel.split("/")))
    week["assessment_projection"] = {"status": "available", "path": rel,
                                     "sha256": _sha(os.path.join(input_root, *rel.split("/")))}


def _declare_allocations(input_root, week):
    _bind_export(input_root, week)   # the Program admits allocations only beside an export
    week[pplan.TIMING_KEY] = [{"assessment_ref": "weekly-quizzes-w05-fri", "meeting_scope": "friday",
                               "sitting_minutes": 15, "transition_minutes": 3}]


# the two named mutations of IGP61 and IGP62, looked up when each case runs (a vacuity control may
# replace either with a no-op and watch its case fail)
TEACHING_PROGRAM_MUTATIONS = {"allocations": _declare_allocations, "projection": _bind_export}


def _run_battery(base):
    homes = os.path.join(base, "homes")
    delivered = os.path.join(base, "delivered")
    os.makedirs(homes, exist_ok=True)
    os.makedirs(delivered, exist_ok=True)

    # ---------------- checker self-tests, in process --------------------------------------------
    for case_id, name, mod in (("IGP01", "program plan checker self-test", pplan),
                               ("IGP02", "program approval checker self-test", pappr),
                               ("IGP03", "program documents checker self-test", pdocs),
                               ("IGP04", "program runtime-records checker self-test", prr),
                               ("IGP05", "program package checker self-test", ppkg)):
        errs = mod.self_test()
        if errs:
            fail(case_id, name, errs[:3])
        else:
            ok(case_id, name)

    # ---------------- planning: complete inventory, no course output ----------------------------
    input_a, target_a, droot_a, out_a = _prepared(base, homes, delivered, "a")

    def _plan_shape():
        emit = _load_emit(out_a["resolved"])
        inv = {e["week"]: e["disposition"] for e in emit["week_inventory"]}
        assert inv == {1: "no_instruction", 2: "produce", 3: "hold", 4: "defer",
                       5: "produce"}, inv
        assert emit["resolution"] == pplan.RESOLUTION
        assert emit["program_profile_epoch"]["epoch"]["decision_id"] == \
            "weekly_instructor_guide_default_epoch_2026_08_29_r1"
        errs = pplan.validate_record(emit, resolved=True)
        assert not errs, errs[:3]
        summary = _read(os.path.join(input_a, "program_approval_summary.%s.md"
                                     % out_a["digest"][:12]))
        questions = [ln for ln in summary.split("\n")
                     if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
        assert questions == [igp.APPROVAL_QUESTION], questions
        assert "Week 1" in summary and "Week 4" in summary and "set aside" in summary
    positive("IGP06", "the five-week inventory resolves complete — produce/no_instruction/"
                      "hold/defer, the honest posture literal, the bound epoch, and a summary "
                      "asking exactly the one program question", _plan_shape)

    def _no_output():
        assert not os.path.exists(target_a), "planning created the program target"
        assert not os.path.exists(droot_a), "planning created the delivery root"
    positive("IGP07", "planning writes no course output — no target tree and no delivery root "
                      "exist from resolution alone", _no_output)

    negative("IGP08", "declining records nothing", "NOTHING was recorded",
             lambda: igp.record_approval(out_a["resolved"], input_a, "Casey Quill", "not yet"))

    def _decline_left_nothing():
        assert not any(n.startswith("program_approval.") and n.endswith(".yml")
                       for n in os.listdir(input_a)), "a declined approval left a record"
    positive("IGP09", "the declined approval left no approval file", _decline_left_nothing)

    approval_a = igp.record_approval(out_a["resolved"], input_a, "Casey Quill", "approved")
    emit_a = _load_emit(out_a["resolved"])
    docs_a = _write_documents(input_a, emit_a)

    negative("IGP10", "the unfilled template is refused as an approval",
             "template_note",
             lambda: igp.produce(out_a["resolved"],
                                 os.path.join(input_a, "program_approval_template.%s.yml"
                                              % out_a["digest"][:12]),
                                 docs_a, input_a))

    # ---------------- the happy path: serial production, per-week delivery ----------------------
    def _produce_a():
        result = igp.produce(out_a["resolved"], approval_a, docs_a, input_a)
        assert result["produced_weeks"] == [2, 5], result
        problems = ppkg.validate_path(target_a)
        assert not problems, problems[:3]
        for wk in (2, 5):
            pdf = os.path.join(droot_a, "week-%02d" % wk,
                               "stat20100-week-%02d-instructor-guide.pdf" % wk)
            assert os.path.isfile(pdf), "week %d clean PDF missing at %s" % (wk, pdf)
            assert len(os.listdir(os.path.dirname(pdf))) == 1, \
                "the week-%02d delivery directory holds more than the clean PDF" % wk
            child_appr = yaml.safe_load(_read(os.path.join(
                input_a, "approval.%s.yml"
                % [e for e in emit_a["week_inventory"] if e["week"] == wk][0]
                ["child"]["plan_digest"][:12])))
            assert child_appr["decision_source"] == wappr.PROGRAM_PROJECTION_SOURCE
            assert child_appr["approval_question"] == igp.APPROVAL_QUESTION
            assert child_appr["program_authority"]["week"] == wk
        rep = igp.report(out_a["resolved"], approval_a, input_a)
        assert rep["intact"] == [2, 5] and not rep["revised"] and not rep["broken"], rep
        aid = yaml.safe_load(_read(approval_a))["approval_id"]
        errs = prr.verify_ledger(igp.load_ledger(aid), aid)
        assert not errs, errs[:3]
    positive("IGP11", "the approved program produces weeks 2 and 5 serially through the weekly "
                      "kernel — projected child approvals recorded truthfully, one clean PDF "
                      "in each week's own delivery directory, the parent package closed and "
                      "reconciled, and the report intact", _produce_a)

    def _idempotent_a():
        aid = yaml.safe_load(_read(approval_a))["approval_id"]
        before = len(igp.load_ledger(aid).get("events"))
        wk2_aid = None
        result = igp.produce(out_a["resolved"], approval_a, docs_a, input_a)
        assert result.get("idempotent") is True, result
        after = igp.load_ledger(aid).get("events")
        assert len(after) == before + 1 and \
            after[-1]["event"] == "program_recognized_prior_success", after[-1]
    positive("IGP12", "a rerun after full success is idempotent recognition, never a rebuild",
             _idempotent_a)

    # ---------------- projected approvals through the child lifecycle ---------------------------
    wk2 = [e for e in emit_a["week_inventory"] if e["week"] == 2][0]
    wk5 = [e for e in emit_a["week_inventory"] if e["week"] == 5][0]
    wk2_resolved = os.path.join(input_a, wk2["child"]["plan_ref"])
    wk5_resolved = os.path.join(input_a, wk5["child"]["plan_ref"])
    wk2_approval = os.path.join(input_a, "approval.%s.yml" % wk2["child"]["plan_digest"][:12])
    wk5_approval = os.path.join(input_a, "approval.%s.yml" % wk5["child"]["plan_digest"][:12])

    def _revise_wk2():
        doc_path = os.path.join(input_a, "guide_document.week02.yml")
        wig.revise_guide(wk2_resolved, wk2_approval, doc_path, input_a)
        receipt = yaml.safe_load(_read(os.path.join(
            target_a, "weeks", "week-02", "_state", "weekly_instructor_guide",
            "production_receipt.yml")))
        assert receipt["revision_seq"] == 1, receipt["revision_seq"]
        rep = igp.report(out_a["resolved"], approval_a, input_a)
        assert rep["revised"] == [2] and rep["intact"] == [5] and not rep["broken"], rep
        problems = ppkg.validate_path(target_a)
        assert not problems, problems[:3]
    positive("IGP13", "same-plan child REVISION under the projected approval succeeds without "
                      "re-consulting the program approval, and the parent reports "
                      "child_revised_since_program_completion — a fact, not a failure",
             _revise_wk2)

    def _rerender_wk5():
        wig.render_again(wk5_resolved, wk5_approval, input_a)
        rep = igp.report(out_a["resolved"], approval_a, input_a)
        assert 5 in rep["intact"], rep
        problems = ppkg.validate_path(target_a)
        assert not problems, problems[:3]
    positive("IGP14", "child RERENDER under the projected approval succeeds — the delivered "
                      "PDF follows the standing package and the week stays intact",
             _rerender_wk5)

    def _recover_wk5():
        refused = _rmtree(os.path.join(target_a, "weeks", "week-05"))
        assert not refused, refused
        doc_path = os.path.join(input_a, "guide_document.week05.yml")
        wig.produce(wk5_resolved, wk5_approval, doc_path, input_a)
        receipt = yaml.safe_load(_read(os.path.join(
            target_a, "weeks", "week-05", "_state", "weekly_instructor_guide",
            "production_receipt.yml")))
        assert receipt["mode"] == "recovery", receipt["mode"]
        rep = igp.report(out_a["resolved"], approval_a, input_a)
        assert 5 in rep["intact"] and not rep["broken"], rep
        problems = ppkg.validate_path(target_a)
        assert not problems, problems[:3]
    positive("IGP15", "EXACT RECOVERY of a lost child under the projected approval rebuilds "
                      "the same governed guide, and the parent reports it intact",
             _recover_wk5)

    def _revoked_entry():
        text = _read(approval_a)
        _write(approval_a, text + "revoked: true\nrevocation:\n  revoked_by: Casey Quill\n"
                                  "  revoked_on: '2099-09-03'\n  reason: synthetic revocation\n")
        try:
            igp.produce(out_a["resolved"], approval_a, docs_a, input_a)
            raise AssertionError("a revoked program approval was honored")
        except igp.InstructorGuideProgramError as e:
            assert "revoked" in str(e), e
        finally:
            _write(approval_a, text)
    positive("IGP16", "a revoked program approval authorizes nothing at any later seam — and "
                      "already-recorded child approvals keep their own standing", _revoked_entry)

    # ---------------- child-level settlement under a projected approval -------------------------
    def _settlement_world():
        # REWORKED AT V01-002 (Repair A): the child now begins UNDER THE STANDING PROGRAM
        # MARKER — the program is interrupted after the marker's durable binding, the child is
        # produced-and-interrupted beneath that marker under its projected approval, and the
        # program's resume lets the WEEKLY kernel's own settlement finish the child. An
        # unmarked child beginning is the repaired refusal IGP41 proves.
        w = _approved(base, homes, delivered, "b")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"],
                        fail_point="after_marker_before_children")
            raise AssertionError("the injected program interruption did not fire")
        except igp._InjectedFailure:
            pass
        emit = w["emit"]
        wk2e = [e for e in emit["week_inventory"] if e["week"] == 2][0]
        child_resolved = os.path.join(w["input"], wk2e["child"]["plan_ref"])
        approval = yaml.safe_load(_read(w["approval"]))
        approval["_source_path"] = w["approval"].replace("\\", "/")
        child_approval = wig.record_approval(
            child_resolved, w["input"], approved_by=approval["approved_by"],
            response="approved", approved_on=approval["approved_on"],
            recorded_by=igp.PROJECTION_RECORDER,
            decision_source=wappr.PROGRAM_PROJECTION_SOURCE,
            program_authority=igp._program_authority_block(approval, 2))
        os.makedirs(os.path.join(w["delivery"], "week-02"), exist_ok=True)
        doc_path = os.path.join(w["input"], "guide_document.week02.yml")
        try:
            wig.produce(child_resolved, child_approval, doc_path, w["input"],
                        fail_point="after_promote_before_delivery")
            raise AssertionError("the injected child interruption did not fire")
        except Exception as e:  # noqa: BLE001 — the injected kill is not a refusal
            assert "after_promote_before_delivery" in str(e), e
        result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert result["produced_weeks"] == [2, 5], result
        problems = ppkg.validate_path(w["target"])
        assert not problems, problems[:3]
    positive("IGP17", "a child interrupted mid-production under its PROJECTED approval, "
                      "beneath the standing program marker, is settled by the weekly kernel's "
                      "own settlement when the program resumes, and the program completes",
             _settlement_world)

    # ---------------- honest failure: no manifest, completed children stand ---------------------
    def _failure_world():
        w = _approved(base, homes, delivered, "c")
        docs = yaml.safe_load(_read(w["docs"]))
        wk5_name = [e["path"] for e in docs["entries"] if e["week"] == 5][0]
        doc5_path = os.path.join(w["input"], wk5_name)
        good = _read(doc5_path)
        broken = yaml.safe_load(good)
        broken["week"]["number"] = 4  # a document for the wrong week refuses in the child
        _write(doc5_path, yaml.safe_dump(broken, sort_keys=False))
        for e in docs["entries"]:
            if e["week"] == 5:
                e["sha256"] = _sha(doc5_path)
        _write(w["docs"], yaml.safe_dump(docs, sort_keys=False))
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a failing child did not fail the attempt")
        except igp.InstructorGuideProgramError as e:
            assert "recorded honestly" in str(e), e
        aid = yaml.safe_load(_read(w["approval"]))["approval_id"]
        events = igp.load_ledger(aid)["events"]
        assert events[-1]["event"] == "program_attempt_failed" and \
            events[-1]["week"] == 5, events[-1]
        assert os.path.isdir(os.path.join(w["target"], "weeks", "week-02")), \
            "the completed week-2 child did not stand"
        assert not os.path.exists(os.path.join(w["target"], igp.RECORDS_REL)), \
            "a manifest was written under a standing failure"
        # fix the document; the next run resumes: week 2 recognized, week 5 produced
        _write(doc5_path, good)
        for e in docs["entries"]:
            if e["week"] == 5:
                e["sha256"] = _sha(doc5_path)
        _write(w["docs"], yaml.safe_dump(docs, sort_keys=False))
        result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert result["produced_weeks"] == [2, 5], result
        wk2e = [e for e in w["emit"]["week_inventory"] if e["week"] == 2][0]
        child_aid = "wiga-%s-%s" % (
            re.sub(r"^wigp-", "", wk2e["child"]["plan_id"])[:60],
            wk2e["child"]["plan_digest"][:8])
        child_events = wig.load_ledger(child_aid)["events"]
        assert any(e["event"] == "recognized_prior_success" for e in child_events), \
            "week 2 was rebuilt rather than recognized on resume"
        problems = ppkg.validate_path(w["target"])
        assert not problems, problems[:3]
    positive("IGP18", "a failed child ends the attempt honestly — named in the program history, "
                      "completed children standing, NO manifest — and re-entry resumes: the "
                      "completed week recognized, only the remainder produced", _failure_world)

    # ---------------- restart safety at every named interruption window -------------------------
    def _interruption_case(case_id, point, description, tag):
        def _run():
            # SHORT tag on purpose: a descriptive directory name pushed the child's deepest
            # render-scratch (Edge profile cache) past Windows MAX_PATH and its removal
            # partially failed — 19 undeletable survivors in every long-named world, none in
            # the short-named ones. The point stays in the CASE NAME, where names belong.
            w = _approved(base, homes, delivered, tag)
            try:
                igp.produce(w["resolved"], w["approval"], w["docs"], w["input"],
                            fail_point=point)
                raise AssertionError("the injected interruption did not fire")
            except igp._InjectedFailure:
                pass
            result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            # a resume may PRODUCE the remainder, SETTLE a promoted-but-undeclared world, or
            # RECOGNIZE a completed one — the settled dict carries no produced_weeks key, so
            # the disjunction reads the optional keys first
            assert (result.get("settled") or result.get("idempotent")
                    or result.get("produced_weeks") == [2, 5]), result
            if result.get("settled"):
                second = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
                assert second.get("idempotent") is True, second
            problems = ppkg.validate_path(w["target"])
            assert not problems, problems[:3]
            aid = yaml.safe_load(_read(w["approval"]))["approval_id"]
            errs = prr.verify_ledger(igp.load_ledger(aid), aid)
            assert not errs, errs[:3]
        positive(case_id, description, _run)

    _interruption_case("IGP19", "after_marker_before_children",
                       "killed after the marker, before any child: the marker resumes and the "
                       "program completes", "d1")
    _interruption_case("IGP20", "between_children",
                       "killed between children: the completed child is recognized, only the "
                       "remainder is produced", "d2")
    _interruption_case("IGP21", "after_children_before_promote",
                       "killed after every child, before the records promote: resumption "
                       "recognizes the children and promotes", "d3")
    _interruption_case("IGP22", "after_promote_before_marker_removal",
                       "killed between the promote and the marker shed: re-entry finishes the "
                       "declaration, settling exactly once", "d4")
    _interruption_case("IGP23", "after_marker_removal_before_terminal",
                       "killed between the marker shed and the terminal: the terminal is "
                       "settled exactly once from the completed evidence", "d5")

    # ---------------- markers, foreign state, never adopted -------------------------------------
    def _foreign_marker():
        w = _approved(base, homes, delivered, "e")
        marker_path = os.path.join(w["target"], igp.MARKER_REL)
        os.makedirs(os.path.dirname(marker_path), exist_ok=True)
        foreign = {"schema_type": prr.MARKER_SCHEMA,
                   "approval_id": "igpa-foreign-%s" % ("7" * 8), "plan_digest": "7" * 64,
                   "target_root": w["target"].replace("\\", "/"),
                   "records_staging": igp.STAGING_REL.replace("\\", "/"), "pid": 1,
                   "started": "2099-01-01T00:00:00", "meaning": prr.MARKER_MEANING}
        _write(marker_path, yaml.safe_dump(foreign, sort_keys=False))
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a foreign marker was adopted")
        except igp.InstructorGuideProgramError as e:
            assert "does not corroborate" in str(e), e
    positive("IGP24", "a FOREIGN marker refuses without touching the target", _foreign_marker)

    def _malformed_marker():
        w = _approved(base, homes, delivered, "f")
        marker_path = os.path.join(w["target"], igp.MARKER_REL)
        os.makedirs(os.path.dirname(marker_path), exist_ok=True)
        _write(marker_path, "just: prose\n")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a malformed marker was adopted")
        except igp.InstructorGuideProgramError as e:
            assert "does not corroborate" in str(e), e
    positive("IGP25", "a MALFORMED marker refuses without touching the target",
             _malformed_marker)

    def _foreign_content():
        w = _approved(base, homes, delivered, "g")
        os.makedirs(w["target"], exist_ok=True)
        _write(os.path.join(w["target"], "somebody-elses-notes.md"), "not ours\n")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("foreign target content was adopted")
        except igp.InstructorGuideProgramError as e:
            assert "NEVER adopted" in str(e), e
    positive("IGP26", "target content with neither a corroborated marker nor a corroborated "
                      "completed program is NEVER adopted", _foreign_content)

    def _stranded_residue_isolated():
        w = _approved(base, homes, delivered, "h")
        os.makedirs(os.path.join(w["delivery"], "week-05"), exist_ok=True)
        stranded = os.path.join(w["delivery"], "week-05", wig.DELIVER_TMP_PREFIX + "stray")
        _write(stranded, "stranded")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a stranded delivery residue did not fail the attempt")
        except igp.InstructorGuideProgramError:
            pass
        # PER-WEEK DELIVERY DIRECTORIES ISOLATE THE BLAST RADIUS: week 2 delivered fine
        pdf2 = os.path.join(w["delivery"], "week-02",
                            "stat20100-week-02-instructor-guide.pdf")
        assert os.path.isfile(pdf2), "week 2's delivery was blocked by week 5's residue"
        os.unlink(stranded)
        result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert result["produced_weeks"] == [2, 5], result
        problems = ppkg.validate_path(w["target"])
        assert not problems, problems[:3]
    positive("IGP27", "a stranded .wig-deliver-* residue blocks ONLY its own week's delivery "
                      "directory — the other weeks deliver, and after a human clears it the "
                      "program resumes to completion", _stranded_residue_isolated)

    # ---------------- planning refusals over damaged worlds -------------------------------------
    def _damaged(tag, mutate_files=None, mutate_plan=None):
        input_root, target, droot, plan = _new_world(base, homes, delivered, tag)
        if mutate_files:
            mutate_files(input_root)
            s = plan["sources"]
            s["official_syllabus"]["sha256"] = _sha(
                os.path.join(input_root, "course_sources", "syllabus.md"))
            s["schedule_calendar"]["sha256"] = _sha(
                os.path.join(input_root, "course_sources", "schedule.yml"))
        if mutate_plan:
            mutate_plan(plan)
        return _write_program(input_root, plan), input_root

    def _drop_week3(input_root):
        p = os.path.join(input_root, "course_sources", "schedule.yml")
        sched = yaml.safe_load(_read(p))
        sched["weeks"] = [r for r in sched["weeks"] if r["week"] != 3]
        _write(p, yaml.safe_dump(sched, sort_keys=False))
    path, root = _damaged("gap", mutate_files=_drop_week3)
    negative("IGP28", "a schedule GAP refuses before any child is derived",
             "complete contiguous", lambda: igp.prepare_plan(path, root))

    def _remove_meetings_key(input_root):
        p = os.path.join(input_root, "course_sources", "schedule.yml")
        sched = yaml.safe_load(_read(p))
        row = [r for r in sched["weeks"] if r["week"] == 3][0]
        del row["meetings"]
        _write(p, yaml.safe_dump(sched, sort_keys=False))
    path, root = _damaged("nokey", mutate_files=_remove_meetings_key)
    negative("IGP29", "a week row whose meetings key is ABSENT refuses — 'does not meet' and "
                      "'does not say' are different facts", "no meetings key",
             lambda: igp.prepare_plan(path, root))

    def _empty_without_reasons(input_root):
        p = os.path.join(input_root, "course_sources", "schedule.yml")
        sched = yaml.safe_load(_read(p))
        row = [r for r in sched["weeks"] if r["week"] == 1][0]
        del row["no_class"]
        _write(p, yaml.safe_dump(sched, sort_keys=False))
    path, root = _damaged("noreason", mutate_files=_empty_without_reasons)
    negative("IGP30", "an empty week with no no-class reasons binds nothing",
             "neither a meeting nor a no-class day", lambda: igp.prepare_plan(path, root))

    path, root = _damaged("uncovered", mutate_plan=lambda p: p.update(
        {"week_inputs": [w for w in p["week_inputs"] if w["week"] != 3]}))
    negative("IGP31", "a meetings-bearing week with neither inputs nor a directive refuses",
             "does not say how week 3 is covered", lambda: igp.prepare_plan(path, root))

    path, root = _damaged("unsupported", mutate_plan=lambda p: p["term_calendar"]["facts"][0]
                          .update({"evidence": "the calendar is the authority for dates"}))
    negative("IGP32", "week-count evidence that does not state the count refuses — "
                      "completeness is quote-evidenced, never inferred",
             "expressly support", lambda: igp.prepare_plan(path, root))

    path, root = _damaged("misquote", mutate_plan=lambda p: p["sources"]["official_syllabus"]
                          ["facts"][0].update({"evidence": "words the syllabus never says"}))
    negative("IGP33", "a syllabus fact whose quote does not verify refuses",
             "SYLLABUS EVIDENCE MISMATCH", lambda: igp.prepare_plan(path, root))

    path, root = _damaged("directive-empty", mutate_plan=lambda p: p["week_directives"]
                          .append({"week": 1, "directive": "hold",
                                   "reason": "held for the self-test"}))
    negative("IGP34", "a directive on a no-meeting week refuses — no_instruction is derived, "
                      "never directed", "never held or deferred",
             lambda: igp.prepare_plan(path, root))

    path, root = _damaged("target-in-repo", mutate_plan=lambda p: p.update(
        {"target_root": os.path.join(ROOT, "examples", "synthetic-igp-target")
         .replace("\\", "/")}))
    # (2026-10-02 activation) the target check comes before any authority read, and this case's
    # meaning is the REPOSITORY root: with the kernel's ROOT at the r1-current world the target would
    # not overlap it, and the lineage's '.git' marker would refuse it instead. So it runs with the
    # kernel's ROOT put back at the repository, exactly as at 639caf7.
    negative("IGP35", "a program target inside the repository refuses", "",
             lambda: _with_repository_root(lambda: igp.prepare_plan(path, root)))

    path, root = _damaged("machine-notes", mutate_plan=lambda p: p.update(
        {"notes_for_reviewer": "the resolver pins each digest into the manifest"}))
    negative("IGP36", "a summary that would carry machine vocabulary refuses itself",
             "machine vocabulary", lambda: igp.prepare_plan(path, root))

    # ---------------- approval and documents refusals -------------------------------------------
    def _tampered_plan():
        w = _approved(base, homes, delivered, "i")
        text = _read(w["resolved"])
        _write(w["resolved"], text.replace("min_per_meeting: 2", "min_per_meeting: 3"))
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a tampered resolved plan was honored")
        except (igp.InstructorGuideProgramError, wig.WeeklyInstructorGuideError) as e:
            # the immutable digest-scoped child-artifact seam legitimately fires FIRST on a
            # tampered plan (the re-derived child request differs and plan artifacts are never
            # overwritten); either refusal is the fail-closed answer
            assert ("MATERIAL DRIFT" in str(e) or "different identity" in str(e)
                    or "digest scope" in str(e)
                    or "immutable and digest-scoped" in str(e)), e
    positive("IGP37", "a tampered resolved program plan refuses as MATERIAL DRIFT at the "
                      "produce seam", _tampered_plan)

    def _docs_missing_week():
        w = _approved(base, homes, delivered, "j")
        docs = yaml.safe_load(_read(w["docs"]))
        docs["entries"] = [e for e in docs["entries"] if e["week"] != 5]
        _write(w["docs"], yaml.safe_dump(docs, sort_keys=False))
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("an incomplete documents manifest was honored")
        except igp.InstructorGuideProgramError as e:
            assert "one document per produce week" in str(e), e
    positive("IGP38", "a documents manifest that does not cover the produce set exactly "
                      "refuses", _docs_missing_week)

    def _docs_drifted():
        w = _approved(base, homes, delivered, "k")
        docs = yaml.safe_load(_read(w["docs"]))
        name = [e["path"] for e in docs["entries"] if e["week"] == 2][0]
        p = os.path.join(w["input"], name)
        _write(p, _read(p) + "\n# drifted\n")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a drifted document was honored")
        except igp.InstructorGuideProgramError as e:
            assert "SOURCE DRIFT" in str(e), e
    positive("IGP39", "a document whose bytes drift from the manifest binding refuses as "
                      "SOURCE DRIFT, never re-hashed into agreement", _docs_drifted)

    negative("IGP40", "the recording interface refuses a machine approver",
             "human-authorship gate",
             lambda: igp.record_approval(
                 _prepared(base, homes, delivered, "m")[3]["resolved"],
                 os.path.join(base, "input-m"), "operating assistant agent", "approved"))

    _v01_002_battery(base, homes, delivered)


def _v01_002_battery(base, homes, delivered):
    """The V01-002 repair battery: exact-state, carrier-identity, and contextual settlement
    authority — unmarked adoption gone, the canonical ancestry/kind mechanism at every listed
    surface, the exact marker transaction, nondestructive exact staging, the contextual
    completed-program verifier, full weekly receipt authority, and the truthful-governance
    gates. Detector-seam cases state the real Windows reparse-point ceiling honestly: real
    junction creation needs elevation, so those branches are proven through the canonical
    detector's own seam, exactly as the weekly family proves its own."""
    import _authoring_runtime as art

    def _snapshot_tree(*roots):
        out = {}
        for r in roots:
            rows = {}
            if os.path.isdir(r):
                for dirpath, _dirs, files in os.walk(r):
                    for n in sorted(files):
                        p = os.path.join(dirpath, n)
                        rows[os.path.relpath(p, r)] = _sha(p)
            out[r] = rows
        return out

    # ---- IGP41: valid-looking children and WIG siblings under an UNMARKED target refuse, with
    # zero mutation and no event ------------------------------------------------------------------
    def _unmarked_children_refuse():
        w = _approved(base, homes, delivered, "r1")
        emit = w["emit"]
        wk2e = [e for e in emit["week_inventory"] if e["week"] == 2][0]
        child_resolved = os.path.join(w["input"], wk2e["child"]["plan_ref"])
        approval = yaml.safe_load(_read(w["approval"]))
        approval["_source_path"] = w["approval"].replace("\\", "/")
        child_approval = wig.record_approval(
            child_resolved, w["input"], approved_by=approval["approved_by"],
            response="approved", approved_on=approval["approved_on"],
            recorded_by=igp.PROJECTION_RECORDER,
            decision_source=wappr.PROGRAM_PROJECTION_SOURCE,
            program_authority=igp._program_authority_block(approval, 2))
        os.makedirs(os.path.join(w["delivery"], "week-02"), exist_ok=True)
        doc_path = os.path.join(w["input"], "guide_document.week02.yml")
        wig.produce(child_resolved, child_approval, doc_path, w["input"])
        sibling = os.path.join(w["target"], "weeks", ".week-05" + wig.STAGING_SUFFIX)
        os.makedirs(sibling)
        _write(os.path.join(sibling, "somebody.md"), "a WIG-style sibling\n")
        before = _snapshot_tree(w["target"], w["delivery"])
        aid = approval["approval_id"]
        events_before = len(igp.load_ledger(aid).get("events") or [])
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("an unmarked target holding a valid-looking child was adopted")
        except igp.InstructorGuideProgramError as e:
            assert "NEVER adopted" in str(e), e
        after = _snapshot_tree(w["target"], w["delivery"])
        assert before == after, "the refusal mutated the target or delivery surface"
        assert len(igp.load_ledger(aid).get("events") or []) == events_before, \
            "the refusal appended an event"
    positive("IGP41", "REPAIR A: a valid-looking child package and a WIG transactional sibling "
                      "under an UNMARKED target refuse with zero mutation and no event — "
                      "unmarked adoption is gone, corroborated receipts included",
             _unmarked_children_refuse)

    # ---- IGP42: the link / wrong-kind matrix through the canonical mechanism -------------------
    def _kind_and_link_matrix():
        w = _approved(base, homes, delivered, "r2")
        # (a) the target standing as a FILE refuses before anything beneath is read
        _write(w["target"], "a file where the program target should stand\n")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a wrong-kind target was accepted")
        except igp.InstructorGuideProgramError as e:
            assert "stands as file" in str(e), e
        os.unlink(w["target"])
        # (b) DETECTOR-SEAM: a link-classified target refuses as link — and a DANGLING link is
        # never absent, because the canonical detector classifies before lexists is consulted
        # (real junction/reparse creation needs elevation on Windows; this is the same seam the
        # weekly family proves its own branches through — a stated ceiling, not a hidden one)
        victim = os.path.abspath(w["target"])
        real = art._is_link_like
        try:
            art._is_link_like = lambda p: os.path.normcase(os.path.abspath(str(p))) == \
                os.path.normcase(victim)
            try:
                igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
                raise AssertionError("a link-classified target was accepted")
            except igp.InstructorGuideProgramError as e:
                assert "link" in str(e), e
            assert not os.path.lexists(victim), "the dangling-link probe expected no entry"
        finally:
            art._is_link_like = real
        # (c) a wrong-kind MARKER (a directory wearing the marker's name) refuses before read
        os.makedirs(os.path.join(w["target"], igp.MARKER_REL))
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a directory-valued marker was accepted")
        except igp.InstructorGuideProgramError as e:
            assert "stands as dir" in str(e), e
        os.rmdir(os.path.join(w["target"], igp.MARKER_REL))
        os.rmdir(os.path.dirname(os.path.join(w["target"], igp.MARKER_REL)))
        os.rmdir(os.path.join(w["target"], "_state"))
        # (d) produce fully, then prove the parent-record and delivered-PDF kind gates
        result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert result["produced_weeks"] == [2, 5], result
        records = os.path.join(w["target"], igp.RECORDS_REL)
        manifest_path = os.path.join(records, "program_manifest.yml")
        morig = _read(manifest_path)
        os.unlink(manifest_path)
        os.makedirs(manifest_path)
        problems = ppkg.validate_path(w["target"])
        assert problems and any("stands as dir" in p for p in problems), problems[:3]
        os.rmdir(manifest_path)
        _write(manifest_path, morig)
        pdf = os.path.join(w["delivery"], "week-05",
                           "stat20100-week-05-instructor-guide.pdf")
        pdf_bytes = open(pdf, "rb").read()
        os.unlink(pdf)
        os.makedirs(pdf)
        # V01-002 authorized expectation correction: report() passes through the contextual
        # verifier, so a CHILD_BROKEN package REFUSES rather than being narrated; the broken
        # classification is observed separately through the observation seam itself.
        try:
            igp.report(w["resolved"], w["approval"], w["input"])
            raise AssertionError("report narrated a CHILD_BROKEN package")
        except igp.InstructorGuideProgramError as e:
            assert "CHILD_BROKEN" in str(e), e
        frozen_plan = yaml.safe_load(_read(os.path.join(
            w["target"], igp.RECORDS_REL, "approved_program_plan.yml")))
        manifest = yaml.safe_load(_read(os.path.join(
            w["target"], igp.RECORDS_REL, "program_manifest.yml")))
        states = ppkg.classify_children(w["target"], frozen_plan, manifest)
        assert states.get(5) == "child_broken", states
        os.rmdir(pdf)
        with open(pdf, "wb") as fh:
            fh.write(pdf_bytes)
        problems = ppkg.validate_path(w["target"])
        assert not problems, problems[:3]
        # (e) V01-002 REVIEW REPAIR — the LOCK's own matrix: classified contention,
        # creation-time identity, and the never-read/never-removed rule
        aid = yaml.safe_load(_read(w["approval"]))["approval_id"]
        lock_path = igp.ledger_path(aid) + igp.LOCK_SUFFIX
        os.makedirs(lock_path)  # a DIRECTORY wearing the lock's name
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a directory-valued lock was accepted")
        except igp.InstructorGuideProgramError as e:
            assert "never read" in str(e) and "never removed" in str(e), e
        assert os.path.isdir(lock_path), "the wrong-kind lock was removed"
        os.rmdir(lock_path)
        # DETECTOR-SEAM: a link-classified lock refuses BEFORE the contention read (the same
        # stated Windows elevation ceiling as the target's own link branch)
        real = art._is_link_like
        try:
            art._is_link_like = lambda p: os.path.normcase(os.path.abspath(str(p))) == \
                os.path.normcase(os.path.abspath(lock_path))
            try:
                igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
                raise AssertionError("a link-classified lock was accepted")
            except igp.InstructorGuideProgramError as e:
                assert "link" in str(e), e
        finally:
            art._is_link_like = real
        # a lock REPLACED while held is LEFT STANDING: the exit reverifies the exact
        # creation-time identity under the canonical classification before any removal
        intruder = b"pid=0\nstarted=intruder\n"
        real_verify = igp._verify_completed_program

        def replace_lock_then_verify(*a, **k):
            out = real_verify(*a, **k)
            with open(lock_path, "wb") as fh:
                fh.write(intruder)
            return out
        igp._verify_completed_program = replace_lock_then_verify
        try:
            try:
                igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
                raise AssertionError("a replaced lock passed the exit reverification")
            except igp.InstructorGuideProgramError as e:
                assert "creation-time identity" in str(e), e
        finally:
            igp._verify_completed_program = real_verify
        assert os.path.isfile(lock_path), "the replaced lock was not left standing"
        with open(lock_path, "rb") as fh:
            assert fh.read() == intruder, "the replaced lock's bytes were touched"
        os.unlink(lock_path)  # the probe's own bytes, removed by the validator itself
        third = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert third.get("idempotent") is True, third
    positive("IGP42", "REPAIR B: the wrong-kind and link matrix — a file-valued target, a "
                      "link-classified target (detector seam; a dangling link is never "
                      "absent), a directory-valued marker, a directory-valued parent record, "
                      "and a directory-valued delivered PDF each refuse through the ONE "
                      "canonical mechanism before anything beneath is read — and the LOCK's "
                      "own matrix: a directory-valued lock and a link-classified lock refuse "
                      "never-read/never-removed, while a lock replaced during the run fails "
                      "the exit's creation-time identity reverification and is left standing",
             _kind_and_link_matrix)

    # ---- IGP43: the exact marker transaction at its seams ---------------------------------------
    def _marker_identity_seams():
        w = _approved(base, homes, delivered, "r3")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"],
                        fail_point="between_children")
            raise AssertionError("the injected interruption did not fire")
        except igp._InjectedFailure:
            pass
        marker_path = os.path.join(w["target"], igp.MARKER_REL)
        original = open(marker_path, "rb").read()
        tampered = yaml.safe_load(original.decode("utf-8"))
        tampered["pid"] = 424242
        _write(marker_path, yaml.safe_dump(tampered, sort_keys=False))
        before = _snapshot_tree(w["target"])
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a rewritten marker was honored")
        except igp.InstructorGuideProgramError as e:
            assert "never durably bound" in str(e) or "exact bytes" in str(e), e
        assert _snapshot_tree(w["target"]) == before, "the refusal mutated the target"
        with open(marker_path, "wb") as fh:
            fh.write(original)
        result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert result["produced_weeks"] == [2, 5], result
    positive("IGP43", "REPAIR C: a marker rewritten after its durable binding refuses at the "
                      "next seam with zero mutation and no fabricated terminal, and restoring "
                      "the exact bound bytes lets re-entry resume to completion",
             _marker_identity_seams)

    def _marker_shed_seam():
        w = _approved(base, homes, delivered, "r4")
        marker_path = os.path.join(w["target"], igp.MARKER_REL)
        saved = {}

        def rewrite(path):
            with open(path, "rb") as fh:
                saved["original"] = fh.read()
            m = yaml.safe_load(saved["original"].decode("utf-8"))
            m["pid"] = 999999
            _write(path, yaml.safe_dump(m, sort_keys=False))
        igp._BEFORE_MARKER_SHED[0] = rewrite
        try:
            try:
                igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
                raise AssertionError("a marker rewritten at the shed seam was unlinked")
            except igp.InstructorGuideProgramError as e:
                assert "exact bytes" in str(e), e
        finally:
            igp._BEFORE_MARKER_SHED[0] = None
        assert os.path.isfile(marker_path), "the shed unlinked a rewritten marker"
        aid = yaml.safe_load(_read(w["approval"]))["approval_id"]
        assert not any(e["event"] == "program_produced"
                       for e in igp.load_ledger(aid)["events"]), \
            "a terminal was fabricated over a refused shed"
        # the rewritten marker no longer matches its bound attempt; that state is the explicit
        # human-inspection ceiling — the HUMAN act is restoring the exact bound bytes, and the
        # marker-standing settlement then finishes the promoted program exactly once
        with open(marker_path, "wb") as fh:
            fh.write(saved["original"])
        result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert result.get("settled") is True, result
        second = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert second.get("idempotent") is True, second
    positive("IGP44", "REPAIR C: the shed seam re-reads the exact bytes immediately before "
                      "unlink — a marker rewritten there survives un-unlinked with no "
                      "fabricated terminal, and restoring the exact bound bytes settles the "
                      "promoted program exactly once", _marker_shed_seam)

    # ---- IGP45: nondestructive, exact parent staging --------------------------------------------
    def _staging_exactness():
        w = _approved(base, homes, delivered, "r5")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"],
                        fail_point="after_staging_write_before_promote")
            raise AssertionError("the injected staging interruption did not fire")
        except igp._InjectedFailure:
            pass
        staging = os.path.join(w["target"], igp.STAGING_REL)
        assert os.path.isdir(staging), "the staging did not stand after the kill"
        manifest_staged = os.path.join(staging, "program_manifest.yml")
        original = open(manifest_staged, "rb").read()
        # (a) a CHANGED standing member refuses with every standing byte preserved
        with open(manifest_staged, "ab") as fh:
            fh.write(b"# drifted\n")
        drifted = open(manifest_staged, "rb").read()
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a drifted staged member was accepted")
        except igp.InstructorGuideProgramError as e:
            assert "exact" in str(e) and "preserved" in str(e), e
        assert open(manifest_staged, "rb").read() == drifted, \
            "the refusal deleted or rewrote the standing staged bytes"
        # (b) an UNEXPECTED member refuses, standing bytes preserved
        with open(manifest_staged, "wb") as fh:
            fh.write(original)
        stray = os.path.join(staging, "stray-note.md")
        _write(stray, "not an intended record\n")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a foreign staged member was accepted")
        except igp.InstructorGuideProgramError as e:
            assert "unexpected member" in str(e), e
        assert os.path.isfile(stray), "the refusal deleted the foreign member"
        os.unlink(stray)  # the validator removes ITS OWN probe, not the kernel
        # (c) an EXACT SUBSET resumes: drop two members; re-entry rewrites only the missing
        os.unlink(manifest_staged)
        os.unlink(os.path.join(staging, "program_run_report.md"))
        result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert result["produced_weeks"] == [2, 5], result
        problems = ppkg.validate_path(w["target"])
        assert not problems, problems[:3]
    positive("IGP45", "REPAIR D: staging is nondestructive and exact — a drifted member and a "
                      "foreign member each refuse with every standing byte preserved, an "
                      "exact subset resumes by writing only what is missing, and promotion "
                      "remains one rename", _staging_exactness)

    # ---- IGP46: a DIFFERENT internally-valid program at the same target refuses ----------------
    def _different_program_same_target():
        w1 = _approved(base, homes, delivered, "r6")
        result = igp.produce(w1["resolved"], w1["approval"], w1["docs"], w1["input"])
        assert result["produced_weeks"] == [2, 5], result
        input2 = _copy_fixture_world(base, "input-r6b")
        plan2 = _patched_program(input2, w1["target"], w1["delivery"])
        plan2["extra_problem_reserve"]["min_per_meeting"] = 3
        path2 = _write_program(input2, plan2)
        out2 = igp.prepare_plan(path2, input2)
        assert out2["digest"] != w1["digest"], "the second program did not differ"
        approval2 = igp.record_approval(out2["resolved"], input2, "Casey Quill", "approved")
        emit2 = _load_emit(out2["resolved"])
        docs2 = _write_documents(input2, emit2)
        before = _snapshot_tree(w1["target"])
        aid2 = yaml.safe_load(_read(approval2))["approval_id"]
        try:
            igp.produce(out2["resolved"], approval2, docs2, input2)
            raise AssertionError("a different program adopted another decision's tree")
        except igp.InstructorGuideProgramError as e:
            assert "DIFFERENT plan" in str(e), e
        assert _snapshot_tree(w1["target"]) == before, "the refusal changed a byte"
        assert not (igp.load_ledger(aid2).get("events") or []), \
            "the refusal appended an event to the second program's history"
    positive("IGP46", "REPAIR E: a complete, internally valid program belonging to a "
                      "DIFFERENT current plan/approval at the same target refuses through the "
                      "contextual verifier — no event appended, no byte changed",
             _different_program_same_target)

    # ---- IGP47: missing-terminal settlement requires the matching marker-bound dangling run ----
    def _no_minted_adoption():
        w = _approved(base, homes, delivered, "r7")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"],
                        fail_point="after_marker_removal_before_terminal")
            raise AssertionError("the injected interruption did not fire")
        except igp._InjectedFailure:
            pass
        aid = yaml.safe_load(_read(w["approval"]))["approval_id"]
        ledger = igp.load_ledger(aid)
        rid = igp._dangling_run(ledger)
        assert rid is not None
        # settle the dangling run out from under the completed tree (a test seam: the honest
        # terminal an operator's own settlement would append), leaving records complete, no
        # terminal, and NO dangling attempt to own one
        igp._append_event(aid, {"event": "program_attempt_failed", "run_id": rid,
                                "at": "2099-09-02T00:00:00",
                                "detail": "settled by the validator to prove the no-minting "
                                          "rule"})
        events_before = len(igp.load_ledger(aid)["events"])
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("an unexplained completed tree was adopted by minting a run")
        except igp.InstructorGuideProgramError as e:
            assert "minting" in str(e), e
        assert len(igp.load_ledger(aid)["events"]) == events_before, \
            "the refusal appended an event"
    positive("IGP47", "REPAIR E: a completed tree with no terminal settles ONLY onto the "
                      "exact dangling attempt whose start binds the plan, target, and "
                      "consumed marker — an otherwise unexplained tree is never adopted by "
                      "minting a recognition run", _no_minted_adoption)

    # ---- IGP48: recognition rechecks BOTH terminal-bound digests; the canonical receipt
    # authority governs the child read ------------------------------------------------------------
    def _both_digests_and_canonical_receipt():
        w = _approved(base, homes, delivered, "r8")
        result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert result["produced_weeks"] == [2, 5], result
        records = os.path.join(w["target"], igp.RECORDS_REL)
        receipt_path = os.path.join(records, "program_receipt.yml")
        rorig = _read(receipt_path)
        r = yaml.safe_load(rorig)
        r["checks"] = list(reversed(r["checks"]))
        _write(receipt_path, yaml.safe_dump(r, sort_keys=False))
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("a receipt whose bytes drifted from the terminal binding "
                                 "was recognized")
        except igp.InstructorGuideProgramError as e:
            assert "receipt" in str(e) and "bindings" in str(e), e
        _write(receipt_path, rorig)
        second = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert second.get("idempotent") is True, second
        # the child receipt is governed by the WEEKLY family's own validator: every key
        # present, identity intact, only the declared-check list reordered — refused
        child_receipt = os.path.join(w["target"], "weeks", "week-02",
                                     "_state", "weekly_instructor_guide",
                                     "production_receipt.yml")
        corig = _read(child_receipt)
        c = yaml.safe_load(corig)
        c["checks"] = list(reversed(c["checks"]))
        _write(child_receipt, yaml.safe_dump(c, sort_keys=False))
        # V01-002 authorized expectation correction: the contextual verifier makes report()
        # REFUSE a CHILD_BROKEN package rather than narrate it.
        try:
            igp.report(w["resolved"], w["approval"], w["input"])
            raise AssertionError("report narrated a CHILD_BROKEN package")
        except igp.InstructorGuideProgramError as e:
            assert "CHILD_BROKEN" in str(e), e
        problems = ppkg.validate_path(w["target"])
        assert problems and any("CHILD_BROKEN" in p for p in problems), problems[:3]
        _write(child_receipt, corig)
        rep = igp.report(w["resolved"], w["approval"], w["input"])
        assert 2 in rep["intact"], rep
        # V01-002 REVIEW REPAIR — the report's OWN terminal context, through the ONE verifier:
        # a terminal-MISMATCHED tree refuses at report (the receipt's bytes drifted from the
        # terminal binding while staying internally valid)...
        _write(receipt_path, yaml.safe_dump(r, sort_keys=False))
        try:
            igp.report(w["resolved"], w["approval"], w["input"])
            raise AssertionError("report narrated a terminal-mismatched tree")
        except igp.InstructorGuideProgramError as e:
            assert "terminal" in str(e) and "bindings" in str(e), e
        _write(receipt_path, rorig)
        # ...and a terminal-LESS completed tree refuses at report, while the produce seam's
        # explicitly distinct missing-terminal settlement rule still settles it
        w2 = _approved(base, homes, delivered, "r8b")
        try:
            igp.produce(w2["resolved"], w2["approval"], w2["docs"], w2["input"],
                        fail_point="after_marker_removal_before_terminal")
            raise AssertionError("the injected failure did not fire")
        except igp._InjectedFailure:
            pass
        try:
            igp.report(w2["resolved"], w2["approval"], w2["input"])
            raise AssertionError("report narrated a terminal-less tree")
        except igp.InstructorGuideProgramError as e:
            assert "terminal" in str(e), e
        settled = igp.produce(w2["resolved"], w2["approval"], w2["docs"], w2["input"])
        assert settled.get("settled") is True, settled
        rep2 = igp.report(w2["resolved"], w2["approval"], w2["input"])
        assert 2 in rep2["intact"], rep2
    positive("IGP48", "REPAIRS E+F: recognition rechecks BOTH terminal-bound digests "
                      "(a drifted receipt refuses even with the manifest intact), a "
                      "malformed-but-minimally-plausible child receipt refuses through the "
                      "weekly family's own canonical validator — and the report REQUIRES the "
                      "program_produced terminal through the shared verifier: a "
                      "terminal-mismatched tree and a terminal-less tree each refuse at "
                      "report, while missing-terminal settlement keeps its own distinct "
                      "recovery", _both_digests_and_canonical_receipt)

    # ---- IGP63: the report from another clone (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001) -------------
    def _report_from_another_clone():
        w = _approved(base, homes, delivered, "r63")
        igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        aid = yaml.safe_load(_read(w["approval"]))["approval_id"]
        records = os.path.join(w["target"], igp.RECORDS_REL)
        history = os.path.join(records, igp.COMPLETION_HISTORY_NAME)
        # the portable completion history stands beside the parent records, as an exact copy of
        # the attempt history at its terminal, and the package check admits it
        assert os.path.isfile(history), "no portable completion history was written"
        with open(history, "rb") as fh, open(igp.ledger_path(aid), "rb") as gh:
            assert fh.read() == gh.read(), "the portable history is not an exact copy"
        assert not ppkg.validate_path(w["target"]), ppkg.validate_path(w["target"])[:3]
        assert igp.report(w["resolved"], w["approval"], w["input"])["history"] == "local"
        own_root = wig.EXECUTION_ROOT
        try:
            # ANOTHER CLONE: a harness state that holds no history of this approval
            wig.EXECUTION_ROOT = os.path.join(base, "another-clone-r63")
            os.makedirs(wig.EXECUTION_ROOT, exist_ok=True)
            rep = igp.report(w["resolved"], w["approval"], w["input"])
            assert rep["history"] == "portable" and rep["intact"] == [2, 5], rep
            # the producing clone's history, named, read only
            named = igp.report(w["resolved"], w["approval"], w["input"],
                               history_path=os.path.join(own_root, igp.LEDGER_DIRNAME,
                                                         "%s.yml" % aid))
            assert named["history"] == "named", named
            assert not os.listdir(wig.EXECUTION_ROOT), "the report wrote into the other clone"
            # a tampered portable history refuses, at the package check and at the report
            raw = _read(history)
            h = yaml.safe_load(raw)
            terminal = [e for e in h["events"] if e.get("event") == "program_produced"][-1]
            terminal["receipt_sha256"] = "0" * 64
            _write(history, yaml.safe_dump(h, sort_keys=False))
            assert any("portable completion history" in p for p in ppkg.validate_path(w["target"]))
            try:
                igp.report(w["resolved"], w["approval"], w["input"])
                raise AssertionError("a tampered portable history was reported")
            except igp.InstructorGuideProgramError as e:
                assert "portable completion history" in str(e), e
            # a program with no portable history (produced before it was introduced) refuses by
            # name in another clone, and the named history still reports it
            os.remove(history)
            assert not ppkg.validate_path(w["target"]), ppkg.validate_path(w["target"])[:3]
            try:
                igp.report(w["resolved"], w["approval"], w["input"])
                raise AssertionError("a program with no history anywhere was reported")
            except igp.InstructorGuideProgramError as e:
                assert "no attempt history" in str(e) and "name the producing clone" in str(e), e
            again = igp.report(w["resolved"], w["approval"], w["input"],
                               history_path=os.path.join(own_root, igp.LEDGER_DIRNAME,
                                                         "%s.yml" % aid))
            assert again["history"] == "named" and again["intact"] == [2, 5], again
            _write(history, raw)
        finally:
            wig.EXECUTION_ROOT = own_root
        # an unaccounted file among the parent records still refuses
        _write(os.path.join(records, "program_notes.yml"), "x: 1\n")
        assert any("unaccounted entry among the parent records" in p
                   for p in ppkg.validate_path(w["target"]))
        os.remove(os.path.join(records, "program_notes.yml"))
    positive("IGP63", "the report runs from another clone: a completed program carries an exact "
                      "portable copy of its attempt history, which the package check admits only "
                      "while its chain verifies and its terminal binds the standing records; a "
                      "clone with no history of its own reports through it, a named history is "
                      "read only, a tampered copy refuses, and a program with no history anywhere "
                      "refuses by name", _report_from_another_clone)

    # ---- IGP49-IGP51: the truthful-governance gates ---------------------------------------------
    def _week_count_context():
        assert pplan.week_count_supported(5, "The term runs five instructional weeks")
        assert pplan.week_count_supported(5, "a compact term of 5 weeks")
        assert pplan.week_count_supported(16, "The term runs sixteen weeks")
        assert not pplan.week_count_supported(5, "Each quiz is worth 5 points across the term")
        assert not pplan.week_count_supported(
            5, "five assessments are spread across the closing weeks")
        assert not pplan.week_count_supported(5, "The term runs many weeks")
        assert not pplan.week_count_supported(None, "five weeks")
    positive("IGP49", "REPAIR G: an unrelated numeral cannot masquerade as a week count — "
                      "the declared count must stand in a week/weeks context",
             _week_count_context)

    def _summary_evidence_literal():
        w = _prepared(base, homes, delivered, "r9")
        summary = _read(w[3]["summary"])
        assert "The term runs five instructional weeks" in summary, \
            "the summary does not reproduce the bound week-count evidence"
        assert "bound word-for-word" in summary, \
            "the summary does not state the binding truthfully"
    positive("IGP50", "REPAIR G: the summary's syllabus-evidence statement is literally true "
                      "— the bound week-count wording appears verbatim beside its claim",
             _summary_evidence_literal)

    def _gna_closed():
        d = pappr._clean_fixture()
        d["grants_no_authority"]["quiet_extra_denial"] = False
        errs = pappr.validate_approval(d)
        assert any("unknown key" in e for e in errs), errs
    positive("IGP51", "REPAIR G: grants_no_authority is genuinely closed — an unknown key "
                      "refuses even when its value is false", _gna_closed)

    # ---- IGP52: the marker-write-to-binding window is a human-inspection ceiling ---------------
    def _binding_gap_ceiling():
        w = _approved(base, homes, delivered, "r10")
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"],
                        fail_point="after_marker_write_before_binding")
            raise AssertionError("the injected interruption did not fire")
        except igp._InjectedFailure:
            pass
        assert os.path.isfile(os.path.join(w["target"], igp.MARKER_REL)), \
            "the marker did not stand"
        assert not os.path.exists(os.path.join(w["target"], "weeks")), \
            "weeks/ was created before the marker's durable binding (Repair A ordering)"
        try:
            igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
            raise AssertionError("an unbound marker authorized child work")
        except igp.InstructorGuideProgramError as e:
            assert "never durably bound" in str(e), e
    positive("IGP52", "REPAIRS A+C: a hard stop between the marker's write and its durable "
                      "attempt binding leaves an explicit human-inspection ceiling — weeks/ "
                      "does not exist yet, and the unbound marker authorizes no child work",
              _binding_gap_ceiling)

    # ---- IGP53-IGP54: owner-recorded activation and exact operator surface ----------------------
    def _active_authority():
        # THE LIVE DEFAULT, read from the repository itself (never the r1-current world this battery
        # resolves under). Re-aimed on 2026-10-02 from the r1 epoch at the teaching-format epoch, with
        # the same assertions, plus one: the Program authority is the r1 epoch's, carried pin for pin.
        # Re-aimed again on 2026-12-09 at the second-edition epoch, which carries the same authority.
        errs = wda.validate_live(ROOT)
        assert not errs, errs[:3]
        selector = yaml.safe_load(_read(os.path.join(ROOT, *wda.SELECTOR_RECORD.split("/"))))
        current = selector["current_epoch"]
        assert current["decision_id"] == LIVE_EPOCH_ID, current["decision_id"]
        assert current["record"] == LIVE_EPOCH_REL, current["record"]
        epoch = yaml.safe_load(_read(os.path.join(ROOT, *current["record"].split("/"))))
        pa = epoch["program_authority"]
        assert pa["kernel_version"] == igp.PROGRAM_KERNEL_VERSION == "0.3.0"
        assert pa["validation_scope"] == "synthetic_fixture_only"
        assert epoch["decision_effects"]["instructor_guide_program_selection"] is True
        assert epoch["grants_no_authority"]["instructor_guide_program_plan_approval"] is False
        assert epoch["grants_no_authority"]["real_course_execution"] is False
        r1 = yaml.safe_load(_read(os.path.join(ROOT, *R1_CURRENT_EPOCHS[0][2].split("/"))))
        assert pa == r1["program_authority"], "the Program authority was not carried forward unchanged"
        october = yaml.safe_load(_read(os.path.join(ROOT, *ACTIVATION_EPOCH_REL.split("/"))))
        assert pa == october["program_authority"], "the 2026-10-02 Program authority was not carried"
        assert pplan.RESOLUTION["program_lifecycle"] == "active"
        assert pplan.RESOLUTION["activation"] == "owner_recorded"
    positive("IGP53", "the live owner epoch (since 2026-12-09 the second-edition epoch) exactly selects "
                      "the active Program, carrying the 2026-08-29-r1 and 2026-10-02 epochs' Program "
                      "authority forward "
                      "pin for pin, while keeping synthetic evidence and withholding plan approval and "
                      "real-course execution", _active_authority)

    def _operator_surface():
        parser = authoring_cli.parser()
        actions = [a for a in parser._actions if hasattr(a, "choices") and a.choices]
        names = sorted(set().union(*[set(a.choices) for a in actions]))
        have = sorted(n for n in names if n.startswith("weekly-guide-program-"))
        assert have == ["weekly-guide-program-approve", "weekly-guide-program-plan",
                        "weekly-guide-program-produce"], have
        for forbidden in ("weekly-guide-program-publish", "weekly-guide-program-release",
                          "weekly-guide-program-lms"):
            assert forbidden not in names, names
        code = authoring_cli.main(["weekly-guide-program-plan", "--plan", "no-such.yml",
                                   "--input-root", os.path.join(base, "cli-probe")])
        assert code == 2, code
    positive("IGP54", "exactly three explicit Program commands are reachable, no publication/LMS/"
                      "release command exists, and a Program refusal reaches the operator as exit 2",
             _operator_surface)

    _v01_007_battery(base, homes, delivered)


def _v01_007_battery(base, homes, delivered):
    """The V01-007 repair battery: the week-inventory evidence gate admits TWO honest forms.

    Contextual phrase evidence is the V01-002 rule, unchanged. An explicit first-column Wk/Week
    table enumerating rows 1..N is admitted beside it, because a real syllabus commonly states
    its term length as a table rather than a sentence, and refusing that forced a syllabus edit
    made only to satisfy a parser. The reading stays narrow: first column only, week heading
    required, labels exactly 1..N in order. The verbatim-against-the-syllabus gate and the
    independent schedule-equality gate are untouched and still do their own work."""

    # ---- IGP55: the two admissible week-inventory evidence modes, and their bounds -------------
    def _tex(labels, heading=r"\textbf{Wk}"):
        rows = [heading + r" & \textbf{Dates} & \textbf{Theme} \\ \hline"]
        rows += ["%s & Sep. %s & A theme \\\\" % (x, x) for x in labels]
        return " ".join(rows)

    def _md(labels, heading="Week"):
        rows = ["| %s | Dates | Theme |" % heading, "|---|---|---|"]
        rows += ["| %s | Sep. %s | A theme |" % (x, x) for x in labels]
        return "\n".join(rows)

    def _week_inventory_evidence():
        full = [str(i) for i in range(1, 16)]
        # POSITIVE: both prose forms still pass, unchanged
        assert pplan.week_count_supported(5, "The term runs five instructional weeks")
        assert pplan.week_count_supported(15, "a compact term of 15 weeks")
        assert pplan.week_count_supported(5, "weeks in the term: five")
        # POSITIVE: both bounded table forms pass, and a declared non-week row is ignored
        assert pplan.week_count_supported(15, _tex(full))
        assert pplan.week_count_supported(15, _md(full))
        assert pplan.week_count_supported(15, _tex(full[:13] + ["--"] + full[13:]))
        assert pplan.week_count_supported(15, " ".join(_md(full).split()))
        # NEGATIVE: every way an enumeration can fail to be a complete 1..N inventory
        assert not pplan.week_table_supported(15, _tex([x for x in full if x != "7"]))
        assert not pplan.week_table_supported(15, _tex(full + ["7"]))
        assert not pplan.week_table_supported(
            15, _tex(full[:7] + ["9", "8"] + full[9:]))
        assert not pplan.week_table_supported(15, _tex(full + ["16"]))
        assert not pplan.week_table_supported(15, _tex(["0"] + full))
        assert not pplan.week_table_supported(15, _tex(["-1"] + full))
        assert not pplan.week_table_supported(15, _tex(full[:4]))
        assert not pplan.week_table_supported(15, _tex(full, heading=r"\textbf{Item}"))
        assert not pplan.week_table_supported(15, _md(full, heading="Item"))
        assert not pplan.week_table_supported(
            15, r"\textbf{Wk} & \textbf{Dates} \\ \hline "
                r"Fall & Aug. 24--28, Sep. 1--15, Oct. 1--15 \\")
        # only the FIRST column is a week identity
        assert not pplan.week_table_supported(
            15, r"\textbf{Wk} & \textbf{N} \\ \hline "
                + " ".join(r"x & %s \\" % i for i in full))
        # the two modes stay separable and neither claims the other's evidence
        assert not pplan.week_count_phrase_supported(15, _tex(full))
        assert not pplan.week_table_supported(
            15, "The term runs fifteen instructional weeks")
        assert not pplan.week_table_supported(14, _tex(full))

        # --- V01-007A: the modes are EXCLUSIVE at dispatch --------------------------------
        # A carrier presenting a table is judged ONLY as a table. V01-007 combined the modes
        # with OR, and the real Fall 2026 table then falsely supported 14 because the phrase
        # rule's proximity window crossed a row boundary onto a later row's date column.
        assert pplan.week_table_present(_tex(full))
        assert not pplan.week_table_present("The term runs fifteen instructional weeks")
        mixed = "The term runs fourteen weeks. " + _tex(full)
        assert pplan.week_table_present(mixed), "prose prepended to a table hid the table"
        assert not pplan.week_count_supported(14, mixed), "a phrase rescued a 1..15 table"
        assert pplan.week_count_supported(15, mixed)
        # the exact row-crossing shape the real syllabus carries
        crossing = (r"\textbf{Wk} & \textbf{Dates} \\ \hline "
                    r"1 & Aug. 24--28, compressed W/F week. \\ 2 & Sep. 14--18 \\")
        assert pplan.week_table_present(crossing)
        assert not pplan.week_count_supported(14, crossing), \
            "a table borrowed a later row's date numeral as a week count"
        assert pplan.week_count_supported(2, crossing)

        # --- V01-007A: the first column is a CLOSED vocabulary ----------------------------
        # An unknown identity invalidates the candidate; it is never silently skipped, and it
        # never falls through to the phrase rule either.
        for bad in (_tex(full + ["16a"]),
                    _tex(full[:2] + ["TBD"] + full[2:]),
                    _tex(full[:2] + [""] + full[2:]),
                    _tex(["+1"] + full[1:]),
                    _tex(["-1"] + full[1:]),
                    _tex(full[:2] + ["1.5"] + full[2:]),
                    _tex(full[:2] + [r"\textbf{Wk}"] + full[2:]),
                    _md(full[:2] + ["TBD"] + full[2:])):
            assert not pplan.week_table_supported(15, bad)
            assert not pplan.week_count_supported(15, bad)
        # a Markdown alignment separator is a dash marker, not an unknown identity
        assert pplan.week_table_supported(15, _md(full))

        # --- V01-007A: every recognized representation must agree -------------------------
        two_tables = _tex(full) + "\n" + _md(full[:4])
        assert len(pplan._table_candidates(two_tables)) == 2
        assert not pplan.week_count_supported(15, two_tables)
        assert not pplan.week_count_supported(4, two_tables)
        # a table NEVER relaxes inventory completeness: the resolved 1..N gate still refuses
        res = pplan._clean_resolved()
        res["term_calendar"]["facts"][0]["evidence"] = _tex([str(i) for i in range(1, 6)])
        assert not pplan.validate_record(res, resolved=True)
        res["week_inventory"].pop(2)
        assert pplan.validate_record(res, resolved=True)
        # and the verbatim gate still owns the last word: a perfectly formed 1..15 table the
        # BOUND syllabus does not carry refuses at the term-calendar evidence seam
        input_root, _t, _d, plan = _new_world(base, homes, delivered, "wi7")
        plan["term_calendar"]["weeks_declared"] = 15
        plan["term_calendar"]["facts"][0]["evidence"] = _tex(full)
        path = _write_program(input_root, plan, name="program.table-evidence.yml")
        try:
            igp.prepare_plan(path, input_root)
        except igp.InstructorGuideProgramError as e:
            assert "TERM CALENDAR EVIDENCE MISMATCH" in str(e), str(e)
        else:
            raise AssertionError("a week table the bound syllabus does not carry resolved")

        # --- V01-007A: syllabus and schedule are SEPARATE corroborating authorities --------
        # A planner controls both records, so the gate must not be satisfiable by making them
        # agree on a false N. A 1..15 table declared as 14 weeks refuses at the WEEK-COUNT
        # EVIDENCE gate inside validate_record — which reads no schedule at all — so a
        # fabricated 1..14 schedule never gets the chance to legitimize the wrong count.
        probe = dict(plan)
        probe["term_calendar"] = {"weeks_declared": 14,
                                  "facts": [dict(plan["term_calendar"]["facts"][0],
                                                 evidence=_tex(full))]}
        errs = pplan.validate_record(probe, resolved=False)
        assert errs and "week_count evidence" in errs[0] and "14" in errs[0], errs
        input2, _t2, _d2, plan2 = _new_world(base, homes, delivered, "wi7b")
        plan2["term_calendar"]["weeks_declared"] = 14
        plan2["term_calendar"]["facts"][0]["evidence"] = _tex(full)
        path2 = _write_program(input2, plan2, name="program.false-n.yml")
        try:
            igp.prepare_plan(path2, input2)
        except igp.InstructorGuideProgramError as e:
            msg = str(e)
            assert "does not validate" in msg and "week_count evidence" in msg, msg
            assert "schedule" not in msg.lower(), \
                "the refusal reached the schedule layer; the evidence gate must refuse first"
        else:
            raise AssertionError("a 1..15 table wrongly evidenced a 14-week term")

    positive("IGP55", "REPAIR V01-007: the week-inventory evidence gate admits contextual prose "
                      "AND an explicit first-column Wk/Week table 1..N — first column only, week "
                      "heading required, and no gap, duplicate, reordering, zero, negative, "
                      "over-N row, or partial table can establish completeness",
             _week_inventory_evidence)

    # ---- IGP56: the run report's warning is a scope statement; the legacy wording stays valid --
    def _report_wording():
        w = _approved(base, homes, delivered, "ep1")
        result = igp.produce(w["resolved"], w["approval"], w["docs"], w["input"])
        assert result["produced_weeks"] == [2, 5], result
        assert not ppkg.validate_path(w["target"]), "the freshly produced package must be clean"
        report_path = os.path.join(w["target"], ppkg.STATE_DIRNAME, ppkg.PROGRAM_STATE,
                                   ppkg.RECORDS_DIRNAME, "program_run_report.md")
        original = _read(report_path)
        assert ppkg.CURRENT_WARNING_LINE in original, "the kernel writes the current wording"
        assert "no real-course run has occurred" not in original, \
            "the report must not claim an execution history"

        def _write_report(text):
            with open(report_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        legacy = original.replace(ppkg.CURRENT_WARNING_LINE, ppkg.LEGACY_WARNING_LINE, 1)
        assert legacy != original
        _write_report(legacy)
        assert not ppkg.validate_path(w["target"]), \
            "a package produced before 2026-09-10 carries the legacy wording and stays valid"
        _write_report(legacy.replace(ppkg.LEGACY_WARNING_LINE, "- Some other warning.", 1))
        errs = ppkg.validate_path(w["target"])
        assert errs and any("deterministic recomposition" in e for e in errs), errs[:3]
        _write_report(original)
        assert not ppkg.validate_path(w["target"])
    positive("IGP56", "the run report's Warnings line is a validation-scope statement, never a "
                      "claim about execution history; the legacy wording that packages produced "
                      "before 2026-09-10 carry stays valid, and any other wording refuses as a "
                      "non-deterministic recomposition",
             _report_wording)

    _timing_v01_battery(base, homes, delivered)


def _timing_v01_battery(base, homes, delivered):
    """CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 on the unchanged five-week corpus: a program
    that declares no allocation stays EXACTLY what it was — no new key in its inventory or its
    children, no new summary line, and the in-process evaluation keyword changes nothing about it
    — and the parent's own allocation refusals hold before any child is derived. The producer ->
    Program -> child path over real planning exports is proved end to end by the dedicated
    assessment-guide metadata validator (AGM140-AGM159), which owns the synthetic program world."""

    # ---- IGP57: a historical program is untouched, and the keyword is inert on it -------------
    def _historical_untouched():
        input_root, target, droot, out = _prepared(base, homes, delivered, "t1")
        emit = _load_emit(out["resolved"])
        assert not any(pplan.TIMING_KEY in e for e in emit["week_inventory"]), \
            "a program that declares no allocation gained the key"
        for e in emit["week_inventory"]:
            if e["disposition"] != "produce":
                continue
            child = yaml.safe_load(_read(os.path.join(input_root, e["child"]["plan_ref"])))
            for key in ("assessment_time_allocations", "meeting_time_plans",
                        "assessment_workload"):
                assert key not in child, "week %d's child gained %s" % (e["week"], key)
        summary_path = out["summary"]
        summary = _read(summary_path)
        for words in ("minutes of class time set aside", "no class time is set aside",
                      "Where a week sets class time aside", "Outside class time"):
            assert words not in summary, "a timing line reached a program with no timing"
        before = {n: _sha(os.path.join(input_root, n)) for n in sorted(os.listdir(input_root))
                  if os.path.isfile(os.path.join(input_root, n))}
        # the SAME request planned again WITH the in-process keyword: every digest-scoped artifact
        # is immutable (identical bytes are recognized, any difference refuses), so a successful
        # call that leaves every file byte-identical proves the keyword changed nothing
        again = igp.prepare_plan(os.path.join(input_root, "program.yml"), input_root,
                                 synthetic_export_evaluation=True)
        assert again["digest"] == out["digest"], "the keyword changed a historical identity"
        after = {n: _sha(os.path.join(input_root, n)) for n in sorted(os.listdir(input_root))
                 if os.path.isfile(os.path.join(input_root, n))}
        assert after == before, "the keyword changed or added a planning artifact"
        # and the approval recorded under the keyword is the same record the ordinary path makes
        approval = igp.record_approval(out["resolved"], input_root, "Casey Quill", "approved",
                                       approved_on="2099-08-21", synthetic_export_evaluation=True)
        record = yaml.safe_load(_read(approval))
        assert record["plan_digest"] == out["digest"] and \
            record["summary_sha256"] == _sha(summary_path)
    positive("IGP57", "a program that declares no allocation is untouched: no new key in its "
                      "inventory or children, no timing line in its summary, and planning it "
                      "again with the in-process evaluation keyword reproduces every artifact "
                      "byte-for-byte (the keyword is inert on it)", _historical_untouched)

    # ---- IGP58: the parent's own allocation refusals, before any child is derived --------------
    allocation = [{"assessment_ref": "weekly-quizzes-w05-fri", "meeting_scope": "friday",
                   "sitting_minutes": 15, "transition_minutes": 3}]

    def _refusal(tag, mutate, needle):
        input_root, target, droot, plan = _new_world(base, homes, delivered, tag)
        mutate(plan)
        path = _write_program(input_root, plan)
        before = sorted(os.listdir(input_root))
        try:
            igp.prepare_plan(path, input_root)
            raise AssertionError("the program plan was accepted")
        except igp.InstructorGuideProgramError as e:
            assert needle in str(e), e
        assert sorted(os.listdir(input_root)) == before, "a refused plan wrote an artifact"

    def _allocation_refusals():
        # beside a not_applicable projection: planned durations exist only on an export
        _refusal("t2", lambda p: [w.update({pplan.TIMING_KEY: copy.deepcopy(allocation)})
                                  for w in p["week_inputs"] if w["week"] == 5],
                 "planned durations exist only")
        # on a week the named human defers by directive: refused, never silently dropped
        def deferred(p):
            p["week_inputs"].append({
                "week": 4,
                "instructor_input": dict(p["week_inputs"][0]["instructor_input"]),
                "assessment_projection": {"status": "available",
                                          "path": "projections/unread-export.yml",
                                          "sha256": "0" * 64},
                "public_course_members": ["public_course/index.md"],
                pplan.TIMING_KEY: copy.deepcopy(allocation)})
        _refusal("t3", deferred, "allocations bind only a week this program produces")
        # an empty list is not a declaration
        _refusal("t4", lambda p: [w.update({
            pplan.TIMING_KEY: [],
            "assessment_projection": {"status": "available", "path": "projections/x.yml",
                                      "sha256": "0" * 64}})
            for w in p["week_inputs"] if w["week"] == 5], "must be a non-empty list")
    positive("IGP58", "the parent's own allocation refusals hold before any child is derived and "
                      "write nothing: allocations beside a not_applicable projection, allocations on "
                      "a week deferred by directive (never silently dropped), and an empty list",
             _allocation_refusals)

    _closing_screen_battery(base, homes, delivered)


def _program_cli(*argv):
    """One Program command through the real command line, in process: (exit code, what it printed)."""
    said = io.StringIO()
    with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        code = authoring_cli.main(list(argv))
    return code, said.getvalue()


def _closing_screen_battery(base, homes, delivered):
    """CURR-HARNESS-V1-FINAL-TIDY-001 (2026-12-16): what the closing step refuses in a plan or an approval is
    refused when it is planned or approved, and a folder named in the approver's own sentence is no reason."""

    def _tree(*roots):
        return {os.path.join(folder, n): _sha(os.path.join(folder, n))
                for root in roots for folder, _dirs, files in os.walk(root) for n in files}

    # ---- IGP65: the approver's sentence names the folders, and the program closes ----------------------
    def _folder_sentence_closes():
        input_root, target, droot, out = _prepared(base, homes, delivered, "v1")
        sentence = "Yes, I approve this plan. Save the drafts in %s and the PDFs in %s." % (
            target, droot.replace("\\", "/"))
        assert ppkg.ABS_LEAF_RX.search(sentence), "the sentence names no drive-qualified folder"
        code, said = _program_cli(
            "weekly-guide-program-approve", "--plan", os.path.basename(out["resolved"]), "--input-root",
            input_root, "--approved-by", "Casey Quill", "--response", "approved", "--verbatim", sentence)
        assert code == 0, said
        name = "program_approval.%s.yml" % out["digest"][:12]
        approval = os.path.join(input_root, name)
        assert yaml.safe_load(_read(approval))["response_verbatim"] == sentence, "the sentence was reworded"
        before = _sha(approval)
        _write_documents(input_root, _load_emit(out["resolved"]))
        produce = ("weekly-guide-program-produce", "--plan", os.path.basename(out["resolved"]), "--approval",
                   name, "--documents", "documents.yml", "--input-root", input_root)

        # the rule as it stood at 0cc434a: every guide is made, then the last step refuses the sentence
        current = ppkg.approval_screen_problems

        def former(record, what="the frozen approval"):
            errs = []
            ppkg._screen_parent_record(record, what, errs, exempt_fields=("target_root", "delivery_root"))
            return errs
        ppkg.approval_screen_problems = former
        try:
            code, said = _program_cli(*produce)
        finally:
            ppkg.approval_screen_problems = current
        assert code == 2 and "path shape at response_verbatim" in said, said[-600:]
        assert os.path.exists(os.path.join(target, igp.MARKER_REL)), "the stopped program lost its marker"
        weeks = _tree(os.path.join(target, "weeks"), droot)
        assert len([p for p in weeks if p.startswith(droot)]) == 2, "both teacher PDFs stand already"

        # the same command under the present rule: the program closes, and no guide is made again
        code, said = _program_cli(*produce)
        assert code == 0, said[-600:]
        assert not os.path.exists(os.path.join(target, igp.MARKER_REL)), "the marker still stands"
        assert not ppkg.validate_path(target), ppkg.validate_path(target)[:3]
        assert _tree(os.path.join(target, "weeks"), droot) == weeks, "closing changed a finished guide"
        assert _sha(approval) == before, "closing changed the approval"
        rep = igp.report(out["resolved"], approval, input_root)
        assert rep["intact"] == [2, 5] and not rep["revised"] and not rep["broken"], rep
        code, said = _program_cli(*produce)
        assert code == 0 and not ppkg.validate_path(target), said[-600:]
    positive("IGP65", "an approval sentence that names the program's folders is recorded word for word and the "
                      "program closes; a program that the former rule stopped at its last step closes when the "
                      "same command runs again, with no guide made again and the approval unchanged",
             _folder_sentence_closes)

    # ---- IGP66: what the sentence may still not say is refused when it is recorded ---------------------
    def _sentence_refused_at_approval():
        input_root, target, droot, out = _prepared(base, homes, delivered, "v2")
        before = _tree(input_root)
        for sentence, needle in (
                ("Approved. Send the PDFs to casey.quill@example.edu.", "email-address shape"),
                ("Approved. Call me at 555-123-4567 when it is done.", "phone-number shape"),
                ("Approved. The class roster is in D:/teaching.", "student-data token 'roster'")):
            code, said = _program_cli(
                "weekly-guide-program-approve", "--plan", os.path.basename(out["resolved"]), "--input-root",
                input_root, "--approved-by", "Casey Quill", "--response", "approved", "--verbatim", sentence)
            assert code == 2 and needle in said and "response_verbatim" in said, (sentence, said)
            assert "was not written" in said, said
            assert _tree(input_root) == before, "a refused approval wrote a file"
        # a path anywhere else in the approval keeps its refusal
        try:
            igp.record_approval(out["resolved"], input_root, "Casey Quill", "approved",
                                basis="see D:/teaching/notes.md")
            raise AssertionError("a path in the approval's basis was recorded")
        except igp.InstructorGuideProgramError as e:
            assert "path shape at basis" in str(e), e
        assert _tree(input_root) == before, "a refused approval wrote a file"
    positive("IGP66", "an email address, a phone number or student data in the approver's sentence, and a path in "
                      "any other approval field, are refused when the approval is recorded, and nothing is written",
             _sentence_refused_at_approval)

    # ---- IGP67: a plan that could not close is refused before anything is written ----------------------
    def _plan_refused_at_planning():
        path = "D:/teaching/stat20100/notes.md"
        for tag, mutate, field in (
                ("v3", lambda p: p.update({"notes_for_reviewer": "The old syllabus is %s." % path}),
                 "notes_for_reviewer"),
                ("v4", lambda p: p["week_directives"][0].update({"reason": "Waiting for %s." % path}),
                 "reason"),
                ("v5", lambda p: p["week_inputs"][0].update({"theme": "Two groups (%s)" % path}),
                 "theme")):
            input_root, target, droot, plan = _new_world(base, homes, delivered, tag)
            mutate(plan)
            _write_program(input_root, plan)
            before = _tree(input_root)
            code, said = _program_cli("weekly-guide-program-plan", "--plan", "program.yml", "--input-root",
                                      input_root)
            assert code == 2 and "could not be closed as written" in said and field in said, (tag, said)
            assert _tree(input_root) == before, "a refused plan wrote a file"
            assert not os.path.exists(target) and not os.path.exists(droot)
        # a plan resolved before this check stood is refused when someone tries to approve it
        input_root, target, droot, plan = _new_world(base, homes, delivered, "v6")
        plan["notes_for_reviewer"] = "The old syllabus is %s." % path
        _write_program(input_root, plan)
        current = ppkg.plan_screen_problems
        ppkg.plan_screen_problems = lambda record, what="": []
        try:
            out = igp.prepare_plan(os.path.join(input_root, "program.yml"), input_root)
        finally:
            ppkg.plan_screen_problems = current
        before = _tree(input_root)
        try:
            igp.record_approval(out["resolved"], input_root, "Casey Quill", "approved")
            raise AssertionError("a plan that could not close was approved")
        except igp.InstructorGuideProgramError as e:
            assert "could not be closed as written" in str(e), e
        assert _tree(input_root) == before, "a refused approval wrote a file"
    positive("IGP67", "a folder path in a plan's reviewer notes, a week's reason or a week's theme is refused when "
                      "the program is planned, before anything is written, and a plan resolved before that check "
                      "stood is refused when it is approved", _plan_refused_at_planning)


def _with_repository_root(fn):
    """Run `fn` with the weekly kernel's ROOT at the repository rather than the r1-current authority
    world, and put the world back afterward (2026-10-02 activation). For IGP35, whose refusal comes
    before every authority read and whose meaning is the repository root itself."""
    world = wig.ROOT
    wig.ROOT = ROOT
    try:
        return fn()
    finally:
        wig.ROOT = world


def _r1_world_case():
    """IGP59 (2026-10-02 activation): the authority world IGP01-IGP58 ran under. Called by `main`
    after that battery, while the world is still in force."""
    def _r1_world_held():
        root = AUTHORITY_ROOT[0]
        assert root and wig.ROOT == root and wpkg.ROOT == root, \
            "the battery did not run under the r1-current authority world"
        selector = yaml.safe_load(_read(os.path.join(root, *wda.SELECTOR_RECORD.split("/"))))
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
        assert not wda.validate_live(root), wda.validate_live(root)[:3]
        live = yaml.safe_load(_read(os.path.join(ROOT, *wda.SELECTOR_RECORD.split("/"))))
        assert live["current_epoch"]["decision_id"] == LIVE_EPOCH_ID, live["current_epoch"]
    positive("IGP59", "IGP01-IGP58 ran under the r1-current authority world: the selector as it stood "
                      "at canonical 639caf7 (the 2026-08-29-r1 epoch current, the three epochs it listed "
                      "at their exact identities, versions, paths, and digests) and byte copies of every "
                      "record the kernels read (the template profiles, the instructor-guide decision "
                      "records, the Program runbook and policy), re-pointed for the weekly kernel and "
                      "the weekly package checker; the world validates live, and the repository's own "
                      "default is the 2026-12-09 second-edition epoch", _r1_world_held)


def _activation_battery(base):
    """IGP60-IGP62 (2026-10-02 activation), under that activation: no substituted owner record, and since
    the 2026-12-09 selection in its authority world (OCTOBER_ROOT: byte copies of the records the
    kernels read, the selector as the activation left it, byte for byte). A Program plan over two produce weeks, each with the teaching format's
    synthetic inputs and a not_applicable projection, resolves every child under the 2026-10-02 epoch
    with the teaching pair, asks its one question, records its approval, produces both weeks, and its
    packages check; a week that declares allocations, or binds a planning export, is refused by name."""
    homes = os.path.join(base, "ha")       # SHORT names on purpose: each child's render scratch nests
    delivered = os.path.join(base, "da")   # beneath its target
    os.makedirs(homes, exist_ok=True)
    os.makedirs(delivered, exist_ok=True)

    def _teaching_program():
        world = OCTOBER_ROOT[0]
        assert world and wig.ROOT == world and wpkg.ROOT == world, \
            "not under the 2026-10-02 authority world"
        selector = yaml.safe_load(_read(os.path.join(world, *wda.SELECTOR_RECORD.split("/"))))
        current = selector["current_epoch"]
        assert current["decision_id"] == ACTIVATION_EPOCH_ID, current["decision_id"]
        epoch = yaml.safe_load(_read(os.path.join(world, *current["record"].split("/"))))
        input_root, target, droot, plan = _teaching_program_world(base, homes, delivered, "tp")
        out = igp.prepare_plan(_write_program(input_root, plan), input_root)
        emit = _load_emit(out["resolved"])
        inv = {e["week"]: e["disposition"] for e in emit["week_inventory"]}
        assert inv == {1: "no_instruction", 2: "produce", 3: "hold", 4: "defer", 5: "produce"}, inv
        bound = {k: current[k] for k in ("decision_id", "epoch_version", "record", "sha256")}
        assert emit["program_profile_epoch"]["epoch"] == bound, emit["program_profile_epoch"]
        for e in emit["week_inventory"]:
            if e["disposition"] != "produce":
                continue
            child = yaml.safe_load(_read(os.path.join(input_root, e["child"]["plan_ref"])))
            da = child["default_authority"]
            assert da["epoch"] == bound and da["pins_supplied"] == "neither", (e["week"], da)
            for slot, key in (("content_profile", "profile"), ("print_profile", "print_profile")):
                pin = epoch["standing_defaults"][slot]
                assert da[slot] == pin, (e["week"], slot, da[slot])
                assert child[key]["ref"] == pin["profile"] and child[key]["version"] == pin["version"]
                assert child[key]["record_path"] == pin["record"]
                assert child[key]["record_sha256"] == pin["sha256"] == \
                    _sha(os.path.join(world, *pin["record"].split("/"))), (e["week"], slot)
            assert child["profile"]["ref"] == "template_profile:instructor_guide_weekly_teaching_guide"
            assert child["sources"]["assessment_projection"]["status"] == "not_applicable"
            assert pplan.TIMING_KEY not in child, "a teaching-format child carries allocations"
            assert [d["decision_id"] for d in child["instructor_decisions"]] == ["term-access-prep"]
        summary = _read(out["summary"])
        questions = [ln for ln in summary.split("\n")
                     if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
        assert questions == [igp.APPROVAL_QUESTION], questions
        approval = igp.record_approval(out["resolved"], input_root, "Casey Quill", "approved")
        docs = _teaching_documents(input_root, emit)
        result = igp.produce(out["resolved"], approval, docs, input_root)
        assert result["produced_weeks"] == [2, 5], result
        problems = ppkg.validate_path(target)
        assert not problems, problems[:3]
        for wk in (2, 5):
            week_root = os.path.join(target, "weeks", "week-%02d" % wk)
            frozen = yaml.safe_load(_read(os.path.join(week_root, wig.FROZEN_PLAN_REL)))
            assert frozen["profile"]["ref"] == "template_profile:instructor_guide_weekly_teaching_guide"
            assert frozen["default_authority"]["epoch"] == bound
            md = _read(os.path.join(week_root, wig.MD_NAME))
            assert "\n# Objective 1: " in md and "\n## Week map\n" in md, \
                "week %d: not the teaching format" % wk
            pdf = os.path.join(droot, "week-%02d" % wk, "stat20100-week-%02d-instructor-guide.pdf" % wk)
            assert os.path.isfile(pdf) and _sha(pdf) == _sha(os.path.join(week_root, wig.PDF_NAME)), \
                "week %d's clean PDF is not the package's" % wk
        rep = igp.report(out["resolved"], approval, input_root)
        assert rep["intact"] == [2, 5] and not rep["revised"] and not rep["broken"], rep
    positive("IGP60", "under the 2026-10-02 activation, in its authority world, a Program plan over two produce weeks, each with the "
                      "teaching format's synthetic instructor input and a not_applicable projection, "
                      "resolves every child under the 2026-10-02 epoch with the teaching pair (the "
                      "epoch's exact four-fact pins), asks its one question, records its approval, and "
                      "produces both weeks in the teaching format, whose packages check and whose clean "
                      "PDFs are delivered; the report is intact", _teaching_program)

    def _teaching_program_refuses(kind):
        def run():
            input_root, _target, _droot, plan = _teaching_program_world(
                base, homes, delivered, "tn%s" % kind[0])
            week5 = next(w for w in plan["week_inputs"] if w["week"] == 5)
            TEACHING_PROGRAM_MUTATIONS[kind](input_root, week5)
            igp.prepare_plan(_write_program(input_root, plan), input_root)
        return run
    negative("IGP61", "under the 2026-10-02 activation, in its authority world, a Program week that declares class-time "
                      "allocations (beside the export the Program requires for them) is refused by name: "
                      "its child, in the teaching format, cannot set class time aside for graded work",
             "cannot set class time aside for graded work", _teaching_program_refuses("allocations"))
    negative("IGP62", "under the 2026-10-02 activation, in its authority world, a Program week that binds an assessment planning "
                      "export is refused by name: its child, in the teaching format, binds no "
                      "assessment projection or planning export",
             "binds no assessment projection or planning export",
             _teaching_program_refuses("projection"))


def _live_default_battery(base):
    """IGP64 (2026-12-09 selection), under the repository's own live default: a Program plan over two
    produce weeks resolves every child from the 2026-12-09 epoch with the second edition's pair (the
    epoch's exact four-fact pins) and asks its one question. Production of a second-edition week is the
    weekly teaching validator's (WT223): it needs a record held to the second edition's caps and, for
    the calm render checks, Poppler's pdftotext."""
    homes = os.path.join(base, "hl")
    delivered = os.path.join(base, "dl")
    os.makedirs(homes, exist_ok=True)
    os.makedirs(delivered, exist_ok=True)

    def _live_program():
        assert wig.ROOT == ROOT and wpkg.ROOT == ROOT, "not under the repository's own authority"
        selector = yaml.safe_load(_read(os.path.join(ROOT, *wda.SELECTOR_RECORD.split("/"))))
        current = selector["current_epoch"]
        assert (current["decision_id"], current["record"]) == (LIVE_EPOCH_ID, LIVE_EPOCH_REL), current
        epoch = yaml.safe_load(_read(os.path.join(ROOT, *LIVE_EPOCH_REL.split("/"))))
        input_root, _target, _droot, plan = _teaching_program_world(base, homes, delivered, "lp")
        out = igp.prepare_plan(_write_program(input_root, plan), input_root)
        emit = _load_emit(out["resolved"])
        bound = {k: current[k] for k in ("decision_id", "epoch_version", "record", "sha256")}
        assert emit["program_profile_epoch"]["epoch"] == bound, emit["program_profile_epoch"]
        produced = 0
        for e in emit["week_inventory"]:
            if e["disposition"] != "produce":
                continue
            produced += 1
            child = yaml.safe_load(_read(os.path.join(input_root, e["child"]["plan_ref"])))
            da = child["default_authority"]
            assert da["epoch"] == bound and da["pins_supplied"] == "neither", (e["week"], da)
            for slot, key in (("content_profile", "profile"), ("print_profile", "print_profile")):
                pin = epoch["standing_defaults"][slot]
                assert da[slot] == pin, (e["week"], slot, da[slot])
                assert (child[key]["ref"], str(child[key]["version"]), child[key]["record_path"],
                        child[key]["record_sha256"]) == (pin["profile"], "0.2.0", pin["record"],
                                                          pin["sha256"]), (e["week"], slot)
                assert pin["sha256"] == _sha(os.path.join(ROOT, *pin["record"].split("/")))
            assert child["profile"]["ref"] == "template_profile:instructor_guide_weekly_teaching_guide_v2"
            assert child["print_profile"]["ref"] == \
                "template_profile:instructor_guide_weekly_teaching_guide_print_v2"
        assert produced == 2, produced
        summary = _read(out["summary"])
        questions = [ln for ln in summary.split("\n")
                     if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
        assert questions == [igp.APPROVAL_QUESTION], questions
    positive("IGP64", "under the repository's own live default, the 2026-12-09 owner epoch, a Program "
                      "plan over two produce weeks resolves every child from that epoch with the "
                      "teaching format's second edition (the epoch's exact four-fact pins, no pin "
                      "supplied) and asks its one question", _live_program)


# =====================================================================================================
# THE NAME-SCREEN BATTERY (CURR-AUTHORSHIP-NAME-SCREEN-V01-001, 2026-10-21): the NS cases
# =====================================================================================================
# Every authorship name screen now refuses a name only when its old test (a substring test for most, a
# word-set test for the release gates) AND the one shared name matcher in scripts/_name_screen.py both match.
# The matcher (rule B) finds a marker as itself, as a derived form, as a run-together of machine words, as a
# several-word marker run together, or as a listed machine word. This battery carries the mission's section 2
# table and addendum 01's rows both ways through EVERY name screen the census found, each driven through its own
# entry point, so the table is written once and a colleague who approves a plan in their own name meets the same
# rule at every gate. The screens' modules are imported inside the battery, so nothing else in this validator
# depends on them.
#
# Case ids are <prefix><nnn>, one three-letter prefix per screen (NS_SCREENS). nnn 001-099 are the must-refuse
# rows in table order (001-054 the mission's, 055-080 addendum 01's, 081-087 the Codex and Cursor rows of
# 2026-12-15) and 101-199 the must-pass rows (101-128 the mission's, 129-135 addendum 01's, 136-141 addendum
# 03's, 142 of 2026-12-15); 2nn is must-refuse row nn where that screen's own old test never refused it (a
# strictly narrower rule cannot start to), proved admitted before and after. A row none of whose markers the
# screen can name (its own markers, the listed machine words it uses, and the joined several-word markers every
# screen shares) has no case there. NSM01-NSM04 test the matcher directly; NSM05 holds every screen that names an
# AI product to the same list of them.
#
# A negative passes only when the screen refuses with its own refusal text AND the matcher names the marker
# the table gives the row (or the row is blank, the operation's id, or a whole-value rule of that screen). A
# positive passes only when the screen does not refuse. Every value is printed with ascii(), because a
# validator's output is read in the console's code page.

NS_OP_ID = "polish-op-ns-check"          # the operation / grant id the two gates compare a value against
NS_BLANK = "blank"
NS_OPID = "operation id"
NS_WHOLE = "whole value"

# (value, the markers that make it a machine; the matcher must name one of them)
NS_MUST_REFUSE = (
    ("", NS_BLANK), ("   ", NS_BLANK),
    ("the harness", ("harness",)), ("Harness", ("harness",)), ("the resolver", ("resolver",)),
    ("runbook:authoring:author_week_slice", ("runbook",)), ("checker", ("checker",)),
    ("agent", ("agent",)), ("agents", ("agent",)), ("a bot", ("bot",)), ("AutoBot", ("bot", "auto")),
    ("chatbot", ("chatbot", "bot")), ("Copilot", ("copilot",)),
    ("claude", ("claude",)), ("Claude Code", ("claude",)), ("ClaudeCode", ("claude",)),
    ("claude-opus-5", ("claude",)), ("claude_opus_5_5", ("claude",)),
    ("GPT-5", ("gpt",)), ("gpt5", ("gpt",)), ("ChatGPT", ("gpt", "chatgpt")), ("gemini-2.5-pro", ("gemini",)),
    ("an LLM", ("llm",)),
    ("AI", ("ai",)), ("the AI", ("ai",)), ("AI assistant", ("assistant", "ai assistant", "ai")),
    ("ai-generated", ("ai-generated", "generated", "ai")),
    ("auto", ("auto",)), ("auto-approved", ("auto",)), ("automation", ("automation",)),
    ("automated process", ("automated", "process")), ("system", ("system",)), ("the system", ("system",)),
    ("engine", ("engine",)), ("runtime", ("runtime",)), ("script", ("script",)), ("model", ("model",)),
    ("the model", ("model",)),
    ("generated", ("generated",)), ("derived", ("derived",)), ("inferred", ("inferred",)),
    ("computed", ("computed",)), ("state", ("state",)), ("state_claim", ("state", "state_claim")),
    ("record", ("record",)), ("records", ("record", "records")), ("profile", ("profile",)),
    ("prior_output", ("prior_output", "prior output")), ("prior output", ("prior_output", "prior output")),
    ("self", ("self",)), ("self-grant", ("self-grant", "self")),
    ("operation", ("operation",)), ("the operation", ("the operation", "operation")),
    (NS_OP_ID, NS_OPID),
)
# Addendum 01's must-refuse rows (055-080): derived forms, listed machine words, run-togethers of machine words
# and several-word markers run together, each with its markers in the order the matcher names them. Each is
# tested through every screen whose old test refuses it; NSM03 proves each such screen has its negative case.
NS_MUST_REFUSE_ADDED = (
    ("recording interface", ("record",)), ("the recorder", ("record",)), ("a robot", ("robot",)),
    ("the robots", ("robots",)), ("Robot", ("robot",)),
    ("automatic process", ("automatic", "process")), ("automatically approved", ("automatically",)),
    ("the automaton", ("automaton",)), ("automating service", ("automating",)),
    ("scripted run", ("run", "script")), ("scripting host", ("script",)), ("modeling service", ("model",)),
    ("modelled approval", ("model",)), ("engineering fixture", ("engine",)), ("agentic workflow", ("agent",)),
    ("profiler", ("profile",)), ("stateful service", ("state",)), ("harnessed run", ("run", "harness")),
    ("systemic process", ("process", "system")),
    ("claudebot", ("claude", "bot")), ("gptmodel", ("gpt", "model")), ("GPTModel", ("gpt", "model")),
    ("aiassistant", ("ai assistant", "aiassistant")), ("AIAssistant", ("ai assistant", "aiassistant")),
    ("llmagent", ("llm", "agent")), ("selfgrant", ("self-grant", "selfgrant")),
)
# CURR-HARNESS-V1-UX-POLISH-001's must-refuse rows (081-087): Codex and Cursor, added on 2026-12-15 to every screen
# that names an AI product, so the old test of those screens refuses them too. A screen that names no product has
# only the rows whose other word it knows.
NS_MUST_REFUSE_PRODUCTS = (
    ("Codex", ("codex",)), ("Codex CLI", ("codex",)), ("codex-cli", ("codex",)), ("OpenAI Codex", ("codex",)),
    ("Cursor", ("cursor",)), ("Cursor Agent", ("cursor", "agent")), ("cursoragent", ("cursor", "agent")),
)
# The AI products a screen knows by name, and the screens that know any (NSM05).
NS_PRODUCTS = ("claude", "gpt", "gemini", "copilot", "codex", "cursor")
NS_PRODUCT_SCREENS = ("NUN", "NPG", "NRA", "NLB", "NOR", "NWA", "NWC", "NWD", "NSU")
NS_MUST_PASS = (
    "Jane Abbott", "Sam Talbot", "Ann Cabot", "Dana Botha", "Rui Botelho", "Sue Botts", "Liam Bottomley",
    "Pat Selfridge", "Ann Recordon", "Kim Stateler", "Ola Staten", "Jo Agentson", "Gina Autorino",
    "Ed Modelski", "Claudette Dubois", "Matt Hester", "Matthew Hester", "Lee Autrey", "Chris Systrom",
    "Maria Garcia", "Wei Zhang", "Se\u00e1n \u00d3 Briain", "Jos\u00e9 N\u00fa\u00f1ez",
    "Zo\u00eb Salda\u00f1a", "Anne-Marie Dubois", "D'Angelo Russell", "Nguy\u1ec5n Th\u1ecb Minh",
    "\u738b\u4f1f",
)
# Addendum 01's must-pass names (129-135), through every screen.
NS_MUST_PASS_ADDED = ("Tom Botting", "Ruth Profilet", "Ian Recordati", "Art Modell", "Camille Claudel",
                      "Robert Recorde", "Claudia Rossi")
# Addendum 03's must-pass names (136-141), through every screen: a name that holds a marker in its spelling,
# beside a department or a place whose word is no form of "state" ("statistics", "station").
NS_MUST_PASS_ADDED_03 = ("Sam Talbot, Statistics", "Jane Abbott, Department of Statistics",
                         "Pat Selfridge, Statistics", "Kim Stateler (statistics)", "Jane Abbott, Station 4",
                         "Claudette Dubois, Statistics")
# The must-pass name of 2026-12-15 (142), through every screen: a surname that holds "gemini" in its spelling.
NS_MUST_PASS_PRODUCTS = ("Francesca Geminiani",)
NS_REFUSE_ROWS = NS_MUST_REFUSE + NS_MUST_REFUSE_ADDED + NS_MUST_REFUSE_PRODUCTS
NS_PASS_NAMES = NS_MUST_PASS + NS_MUST_PASS_ADDED + NS_MUST_PASS_ADDED_03 + NS_MUST_PASS_PRODUCTS
# Every distinct value of a name field in the YAML and JSON records tracked at 37a8667 (section 5.4 of the
# mission, read there with `git show`), carried here so NSM03's strictly-narrower check runs over them too.
NS_RECORDED_NAMES = (
    '',
    '   ',
    '  MORGAN reviewer ',
    'A Human',
    'A Named Human',
    'Casey Human Owner',
    'Casey Human Owner (synthetic fixture)',
    'Casey Quill',
    "Claude Code (Opus 5.5), the implementing session of mission CURR-OFFERING-LAB-INTEGRATION-ACTIVATION-V01-001, writing down the owner decision recorded in that mission's DISPOSITION.md",
    "Claude Code (Opus 5.5), the implementing session of mission CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001, writing down the owner decision recorded in that mission's DISPOSITION.md and REPAIR_DISPOSITION.md",
    'Dana Whitfield',
    'Matt (Proof-3 authorization 2026-07-16)',
    'Matt (ap_polish_proof_2 authorization 2026-07-16)',
    'Matt (explicit mission authorization 2026-07-16)',
    'Matt (mission authorization 2026-07-12)',
    'Matt (synthetic external write-path validation)',
    'Matt (synthetic external-operation validation)',
    'Matt Hester',
    'Matt Hester (synthetic validator fixture)',
    'Morgan Reviewer',
    'PENDING_HUMAN_DECISION',
    'Robin Fixture Owner',
    'Robin Vale',
    'SYNTHETIC reviewer',
    'SYNTHETIC reviewer (non-production fixture)',
    'SYNTHETIC reviewer (non-production)',
    'Synthetic Course Owner',
    'Synthetic Fixture Approver (NOT A REAL PERSON \u2014 SYNTHETIC FIXTURE ONLY)',
    'Synthetic Fixture Approver (NOT A REAL PERSON)',
    'Synthetic Instructor',
    'The supersession ALIAS. The successor profile declares `superseded_ids`; polish_resolver.load_canonical indexes the retired identity as `lifecycle: superseded` pointing at its successor and refuses it for new selection; polish_supersession.plan_delta collapses the removed/added pair into an `identity_supersessions` row with SUPERSEDED (not UNSUPPORTED) semantics. Historical pins are readable again without one byte of `_state/` being rewritten.\n',
    'a prior verification record',
    'assistant (prepared); SIGNED by the named decider below',
    'authoring harness',
    'authoring runtime',
    'automation',
    'check:run_resolution',
    'contract:template_profile_selection',
    'course draft recording interface (fixture generation)',
    'curriculum-agent-v3 Instructor Guide approval tranche (mechanical; not a human review)',
    'curriculum-agent-v3 owner/surface decollapse tranche (mechanical; not a human review)',
    'decider',
    'decisions/authoring/weekly_course_profile_ratification.yml',
    'engineering fixture fabrication',
    'grant editor interface',
    'harness',
    'human (instructor)',
    'human_reserved',
    'implementing assistant session (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, integration and activation)',
    'mission CURR-SUITE-BASELINE-V01-001 (Claude Code implementer session)',
    'operating assistant session',
    "operating assistant session (COURSE-SITE-FINALIZATION-COMMIT-GATE-003; repointed at the 2026-09-10 epoch by CURR-QUIET-MATH-DEFAULT-V01-001 on Matt Hester's in-session decision)",
    'operating assistant session (CURR-ASSESSMENT-DRAFT-DRIVE-REVISION-AND-DIRECTIONS-007)',
    'operating assistant session (CURR-ASSESSMENT-DRAFT-KERNEL-V01-001)',
    'operating assistant session (CURR-ASSESSMENT-DRAFT-KERNEL-V01-001; repointed at the 2026-08-13 epoch by CURR-ASSESSMENT-DRAFT-RESPONSE-PRESENTATION-V02-001; repointed at the 2026-08-14 epoch by CURR-ASSESSMENT-DRAFT-DRIVE-REVISION-AND-DIRECTIONS-007; repointed at the 2026-08-16 epoch by CURR-ASSESSMENT-PROGRAM-PRODUCTION-V01-001; repointed at the 2026-08-20 epoch by CURR-ASSESSMENT-VISUAL-STIMULUS-STANDING-DEFAULT-V01-001; repointed at the 2026-09-07 epoch by CURR-ASSESSMENT-TAGGED-DEFAULT-V01-001)',
    'operating assistant session (CURR-ASSESSMENT-DRAFT-RESPONSE-PRESENTATION-V02-001)',
    'operating assistant session (CURR-ASSESSMENT-PROGRAM-PRODUCTION-V01-001)',
    'operating assistant session (CURR-ASSESSMENT-PROGRAM-PRODUCTION-V01-RATIFY-006)',
    'operating assistant session (CURR-ASSESSMENT-PROGRAM-VISUAL-STIMULUS-V01-001; authority record corrected and activation gate added under -CORRECTIVE-002)',
    'operating assistant session (CURR-ASSESSMENT-TAGGED-DEFAULT-V01-001)',
    'operating assistant session (CURR-ASSESSMENT-VISUAL-STIMULUS-STANDING-DEFAULT-V01-001)',
    'operating assistant session (CURR-COURSE-DRAFT-KERNEL-V02-001)',
    'operating assistant session (CURR-COURSE-DRAFT-LIVE-PRESENTATION-INTAKE-001)',
    'operating assistant session (CURR-GATEWAY-ACTIVATION-V01-001)',
    'operating assistant session (CURR-INSTRUCTOR-GUIDE-PROGRAM-ACTIVATION-PIN-REPAIR-V01-005)',
    'operating assistant session (CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001)',
    'operating assistant session (CURR-INSTRUCTOR-GUIDE-PROGRAM-NORMAL-PATH-ACTIVATION-V01-004)',
    'operating assistant session (CURR-QUIET-MATH-DEFAULT-V01-001)',
    'operating assistant session (CURR-WEEKLY-INSTRUCTOR-GUIDE-NORMAL-PATH-ACTIVATION-V01-019)',
    "operating assistant session (Claude Code, mission CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-001), for Codex's independent review and Matt Hester's disposition",
    "operating assistant session (Claude Code, mission CURR-SYLLABUS-TO-PLAN-V01-001), for independent review by the orchestrating session and Matt Hester's disposition",
    'operating assistant session (Claude Code, the implementer of mission CURR-ASSESSMENT-GUIDE-TIMING-INTEGRATION-ACTIVATION-V01-001)',
    'operating assistant session (INTRO-STATS-AND-COURSE-SITE-FINALIZATION-002)',
    'operating assistant session (mission CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001)',
    'operating implementation session (CURR-ASSESSMENT-DRAFT-EXISTING-SOURCE-ORIGIN-V01-002; design adjudicated read-only under CURR-ASSESSMENT-TAGGED-PDF-HW03-PILOT-V01-016B and CURR-ASSESSMENT-DRAFT-EXISTING-SOURCE-AUTHORITY-V01-001)',
    'planning assistant bot',
    'read-only inspection; nothing was deleted or modified',
    'recording agent runtime',
    'recording interface (synthetic fixture)',
    'synthetic recording interface',
    'the CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-001 validation fixtures (operating session); no human decided anything recorded here',
    'the CURR-SYLLABUS-TO-PLAN-V01-001 validation fixtures (operating session); no human decided anything recorded here',
    'the curriculum harness',
    'the harness',
    'the resolver',
    'validate_v3_courseware_gateway synthetic fixture materializer',
    'weekly instructor guide recording interface (fixture)',
)
# The first return's derived-form probe (49 phrasings) and addendum 01's stated limits, carried so NSM03's
# strictly-narrower check runs over them too. Which phrasings refuse where is measured outside this validator.
NS_PROBE = (
    "recording interface", "the recorder", "recorded by the system log", "a robot", "the robots", "Robot",
    "automatic process", "automatically approved", "the automaton", "automating service", "the generator",
    "generation service", "scripted run", "scripting host", "modeling service", "modelled approval",
    "engineering fixture", "agentic workflow", "inference service", "derivation step", "computation job",
    "profiler", "stateful service", "harnessed run", "the checkers", "checking service", "resolving step",
    "runtimes", "the engines", "systemic process", "runbooks",
    "claudebot", "authoringharness", "gptmodel", "GPTModel", "aiassistant", "AIAssistant", "copilotx",
    "llmagent", "botuser", "autoapprove", "selfgrant",
    "chatbots", "LLMs", "the systems", "self-service", "model-based reviewer", "robot-bot", "Claude's helper",
)
NS_LIMITS = ("botuser", "autoapprove", "copilotx", "authoringharness", "Claude", "Ai", "Self", "Harness", "Model",
             "Botes", "Stater", "Recorder", "Modeler")
# The 1,167 distinct string literals that the validators and checkers tracked at 37a8667 use as names, or in a list
# with a machine name (the first return's census), carried so NSM03's strictly-narrower check runs over them too.
# (2026-12-01: the two machine-local path literals were replaced by made-up paths of the same shapes, matching
# check_instructor_guide_program_package.py's PATH_SCREEN_REFUSE.)
NS_TEST_LITERALS = (
    '', '   ', '  MORGAN reviewer ', '!_state/', '*.pyc', '- just\n- a\n- list\n', '--current-state',
    '--input-root', '--self-test', '../outside.yml', '.git', '.quarto', '.yml', '/', '/decisions/x.yml',
    '/etc/passwd', '0.1.0', '0.2.0', '0.2.1', '0.3.0', '0.4.0', '0.4.1', '0.6.0', '0.7.0', '<script', '@import',
    'A Human', 'A Person', 'A lecture hall seats 120 students in two sections.', 'B_bind_by_selected_profile',
    'Both lists give the ten patients in the same order.', 'C:/evil/decision.yml', 'Casey Human Owner',
    'Casey Quill', 'Claude', 'Claude assistant', 'D:/work/notes.md',
    'D:\\work\\course-program-v01', 'Find x1 and x2 for each tray.', 'H',
    'How many loaves weigh above 500 grams?', 'LAB PROFILE DRIFT', 'Matt', 'Matt Hester', 'Matthew Hester',
    'Morgan Reviewer', 'NOT_A_RECORD', 'Note: see the frozen plan for both roots', 'Online, self-paced', 'PENDING',
    'PENDING_HUMAN_DECISION', 'PowerShell', 'RECORDBODY-ALPHA', 'RECORDBODY-BRAVO', 'RECORDBODY-CHARLIE',
    'RECORDBODY-DELTA', 'RECORDBODY-ECHO', 'RECORDBODY-FOXTROT', 'REVISION_IDENTITY_REUSED', 'Robin Vale',
    'Runtime Agent', 'SOURCE_NOT_UTF8', 'Someone Else', 'State an alternative claim in plain words.',
    'State the hypotheses for a claim about two means.', 'Synthetic Instructor', 'YAML', '[chosen]',
    '[commitment]', '[common]', '[course]', '[derived]', '[guide_suggestion]', '[selected]', '[yours]',
    '\\bos\\.(system|popen|exec[lv]|spawn|fork)\\b', '__pycache__', '_freeze', '_quarto.yml', '_site', '_state',
    '_state/assessment_draft/production_receipt.yml', '_state/assessment_program/approved_program_plan.yml',
    '_state/assessment_program/program_manifest.yml', '_state/authoring/course_navigation.yml',
    '_state/authoring/course_site_shell.yml', '_state/authoring/public_syllabus_stub.yml',
    '_state/course_draft/approved_plan.yml', '_state/course_draft/local_render_evidence.yml',
    '_state/course_draft/production_receipt.yml', '_state/polish/integral_transforms_format_consistency_01',
    '_state/polish/itx_fc_repair_week15_01', '_state/polish/planted.yml', '_state/studio_authoring_bridge/',
    'a colon that is not a drive letter', 'a corrupt plan record', 'a drive-qualified Windows path',
    'a drive-qualified forward-slash path', 'a plan that is not a record', 'a process-spawning construct',
    'a recorded instructor choice', 'a thing a student says and the reply', 'accessibility_certification',
    'accessibility_readiness', 'accessibility_strategy', 'activation_grammar', 'activation_record',
    'activation_requirements', 'active_courses', 'adaptation', 'adjustments', 'advisory', 'advisory_notes',
    'agent', 'ai', 'ai assistant', 'ai-generated', 'allowed_resources', 'alternate data stream',
    'alternative claim', 'amends_syllabus', 'an AI model (automated)', 'an automated assistant',
    'an empty plan record', 'analytic', 'analyzer', 'anatomy_profile', 'answer', 'anything',
    'ap_private_draft_runtime_check', 'appearance_description', 'applies_to_entity', 'approval', 'approval record',
    'approval.grants_publication.bad.yml', 'approval.recorder_is_approver.bad.yml',
    'approval.template_unfilled.bad.yml', 'approvalId', 'approval_id', 'approval_question',
    'approval_record.template.yml', 'approval_record.yml', 'approval_ref', 'approve_plan', 'approvedBy',
    'approved_by', 'approved_on', 'approved_program_plan.yml', 'artifact_relationship', 'artifact_root',
    'artifact_surface_scope', 'ask the class', 'ask_model', 'assemble_instructor_companion.yml', 'assess',
    'assessment', 'assessment_document_anatomy.exit_ticket_v2.yml',
    'assessment_document_anatomy.problem_set_v4.yml', 'assessment_document_anatomy.quiz_compact_v2.yml',
    'assessment_draft', 'assessment_family', 'assessment_guide_metadata', 'assessment_production',
    'assessment_production/keys.yml', 'assessment_program', 'assessment_review_render', 'assessment_runtime',
    'assessment_title', 'assessment_validity', 'assessments', 'assistant', 'assisted', 'at most two objectives',
    'attested_by', 'attested_on', 'author', 'authoring_preview', 'authoring_preview runtime',
    'authoring_profile_ratification', 'authoring_rich_course_fixture', 'authoring_runtime',
    'authoring_runtime_check', 'authority', 'authority_id', 'authority_kind', 'authority_posture',
    'authority_source', 'authorization', 'authorization_ref', 'authorized_by', 'authorized_preview_id',
    'authors_code', 'auto', 'auto_accepted', 'auto_apply', 'automated', 'automated harness', 'automated model',
    'automated_status', 'automation', 'autonomous authorship of', 'autonomous_executor', 'autonomously authored',
    'backslash traversal', 'balance', 'between', 'body', 'body_only', 'body_or_record', 'bot', 'both',
    'boundary_model', 'boundary_statement', 'builds_file', 'bundle_id', 'cache_stale',
    'callerSuppliedArtifactPathsAccepted', 'cannot_lower_human_reserved', 'cannot_remove_invariants',
    'cannot_weaken_boundary', 'canonical', 'capability', 'caption', 'captured_output', 'captured_values', 'cdo-',
    'cdo-activation-self-test', 'cdo-activation-validation-test', 'ceiling', 'certified', 'certified_effective',
    'certifies', 'certifies_correctness', 'chain_head', 'chain_sha256', 'changelog', 'chatbot', 'check:',
    'check:ap_access_grant', 'check:ap_operation_grant', 'check:ap_package_structure', 'check:ap_private_boundary',
    'check:ap_private_draft_runtime', 'check:boundary_model', 'check:course_draft_approval_structure',
    'check:course_draft_plan_structure', 'check:course_draft_runtime_records',
    'check:public_assessment_outline_structure', 'check:public_boundary_scan', 'check:rubric_key_separation',
    'check:run_report_structure', 'check:run_resolution', 'check:verification_record_integrity',
    'check:weekly_instructor_guide_approval_structure', 'check:weekly_instructor_guide_assessment_projection',
    'check:weekly_instructor_guide_document', 'check:weekly_instructor_guide_extra_problems',
    'check:weekly_instructor_guide_instructor_input', 'check:weekly_instructor_guide_package',
    'check:weekly_instructor_guide_plan_structure', 'check:weekly_instructor_guide_print_profile',
    'check:weekly_instructor_guide_profile', 'check:weekly_instructor_guide_runtime_records',
    'check:weekly_instructor_guide_schedule', 'check_ap_private_draft_runtime.py', 'check_authoring_runtime.py',
    'check_boundary_model.py', 'check_control_model.py', 'check_control_profile_structure.py',
    'check_course_family_page_profile.py', 'check_instructor_guide_profile.py', 'check_polish_repair_closure.py',
    'checked by the harness', 'checker', 'checks', 'checks/authoring/public_boundary_scan.yml',
    'checks/intake/course_brief_structure.yml', 'checks/intake/derived_model_charter_consistency.yml',
    'checks/integration/courseware_gateway.yml', 'checks/integration/studio_authoring_bridge.yml',
    'checks/security/instruction_integrity_scan.yml', 'checks/shared/accessibility_report_structure.yml',
    'checks/shared/boundary_model.yml', 'checks/shared/control_model.yml',
    'checks/shared/control_profile_structure.yml', 'checks/shared/qa_report_structure.yml',
    'checks/shared/release_checklist_structure.yml', 'checks/shared/release_gate_status_consistency.yml',
    'checks/shared/release_review_evidence_bundle.yml', 'checks/source/source_authority_map_structure.yml',
    'checks/verification/ap_operation_grant.yml', 'checks/verification/rubric_key_separation.yml',
    'checks/verification/verification_record_integrity.yml', 'child_approval_recording',
    'child_defect_repair_and_retry', 'child_key_free_composition', 'child_lost_draft_reconstruction',
    'child_pdf_production', 'child_plan_binding', 'child_same_plan_rerender', 'child_same_plan_revision',
    'children_resolved', 'chosen', 'claim_limits_or_reflection', 'class_time_stance', 'claude',
    'clean_pdf_render_and_delivery', 'closure', 'closure-protocol record shapes + trusted registry',
    'co_instructor', 'code_or_analysis_task', 'coi-', 'common', 'common_error', 'compact',
    'completeness_certified', 'completion_declaration', 'compliance_date_governs', 'composed HTML does not equal',
    'composition', 'computed', 'computed_evidence_status', 'computed_value', 'config', 'configuration',
    'configuration_id', 'conflicts', 'conformance_verdict', 'content_origin', 'content_profile',
    'content_profile_selection', 'contract:', 'contract_record', 'contracts',
    'contracts/authoring/authoring_execution_request.yml', 'contracts/authoring/authoring_runtime_receipt.yml',
    'contracts/authoring/course_family_page_profile.yml', 'contracts/authoring/weekly_authoring_draft_grant.yml',
    'contracts/authoring/weekly_authoring_preview_receipt.yml', 'contracts/intake/course_brief.yml',
    'contracts/intake/course_charter.yml', 'contracts/intake/derived_course_model.yml',
    'contracts/intake/production_strategy.yml', 'contracts/intake/source_authority_map.yml',
    'contracts/integration/courseware_gateway.yml', 'contracts/integration/studio_authoring_bridge.yml',
    'contracts/polish/polish_format_consistency_operation.yml', 'contracts/polish/polish_reinspection_link.yml',
    'contracts/polish/polish_structural_observation.yml', 'contracts/shared/accessibility_report.yml',
    'contracts/shared/control_profile.yml', 'contracts/shared/qa_report.yml',
    'contracts/shared/release_checklist.yml', 'contracts/shared/release_review_evidence_bundle.yml',
    'contracts/verification/answer_key_candidate.yml', 'contracts/verification/ap_operation_grant.yml',
    'contracts/verification/rubric_candidate.yml', 'contracts/verification/verification_batch.yml',
    'contracts/verification/verification_key_audit_trail.yml', 'contracts/verification/verification_queue.yml',
    'contracts/verification/verification_record.yml', 'control', 'control_model', 'control_profile',
    'control_profile:', 'control_profile:course_draft_baseline', 'control_profiles',
    'control_profiles/base_invariant.yml', 'control_profiles/x', 'control_ref', 'control_selection_ref',
    'controls', 'controls/accessibility/rendered_accessibility_review.yml',
    'controls/boundary/public_private_lms_boundary.yml',
    'controls/correctness/verification_record_key_audit_trail.yml', 'controls/policy/instructor_guide_program.yml',
    'controls/policy/narrative_charter_wins.yml', 'controls/release/human_release_authority.yml',
    'controls/source/source_authority.yml', 'copilot', 'core.autocrlf', 'correctness_certification',
    'correctness_signoff_status', 'course', 'course commitment:', 'course navigation', 'course shell',
    'course-family profile governance', 'courseRoot', 'course_draft', 'course_draft_instructional_lab',
    'course_draft_labs', 'course_draft_offering_route', 'course_draft_presentation',
    'course_draft_runtime_records', 'course_draft_starting_configuration', 'course_family_profile',
    'course_identity', 'course_label', 'course_offering_interpretation', 'course_offering_interpretation_check',
    'course_production', 'course_root', 'course_title', 'course_version', 'course_version_instructor', 'coverage',
    'covers', 'cryptographically verified', 'current_epoch', 'current_phase', 'curriculum-agent-v3',
    'curriculum_sweep', 'date', 'decided_by', 'decided_on', 'decision', 'decision_effects', 'decision_id',
    'decision_maker', 'decision_record_sha256', 'decision_source', 'decision_type', 'decisions',
    'decisions/../x.yml', 'decisions\\x.yml', 'default_authority', 'deferred', 'deferred_hardening_questions',
    'definitions', 'delivered_sha256', 'delivery', 'delivery_pdf_target', 'delivery_root', 'department', 'derived',
    'description', 'destination', 'deterministic_interruption_settlement', 'diagnostic_or_check', 'digest',
    'displaced_pdf_sha256', 'display_title', 'disposition', 'docs/authoring-preview-model.md',
    'docs/boundary-model.md', 'docs/control-floor.md', 'docs/control-model.md', 'docs/courseware-gateway-model.md',
    'docs/intake-model.md', 'docs/release-review-model.md', 'docs/security-model.md',
    'docs/studio-authoring-bridge-model.md', 'docs/verification-keying-model.md', 'doctrine_evidence',
    'document_structure', 'dot hop', 'draft, unreviewed', 'draft-approve', 'draft-produce', 'draft_endorsed',
    'drive-qualified interior', 'dropped_meetings', 'edge_headless_print_to_pdf_plus_pdftotext',
    'effective_resolution', 'emphasis', 'emphasize', 'engine', 'engine_path', 'engine_version', 'entry_conditions',
    'entry_type', 'environment', 'epoch', 'epoch_and_selector', 'epoch_version', 'error', 'events',
    'every canonical control conforms to the shared model', 'every step', 'evidence', 'evidence_based_argument',
    'evidence_posture', 'evidence_sha256', 'exact_recovery_of_lost_guide', 'exact_title', 'examples',
    'examples/course_draft_starting_configuration_fixtures/x', 'examples/course_offering_interpretation_fixtures/',
    'examples/security_fixtures/clean_control.yml', 'examples/security_fixtures/poisoned_source_excerpt.yml',
    'examples/security_fixtures/poisoned_state_claim.yml', 'examples/studio_authoring_bridge/', 'excluded_paths',
    'exclusions', 'exercise', 'exercise_history', 'exercise_state', 'exercise_status', 'exercised',
    'exercised via validate_v3_proofs', 'exercised_on', 'expectations', 'expected_kind', 'expected_surface',
    'extent_verified', 'external_operation', 'extra_problem_reserve', 'extraction', 'extractor_path', 'fact_id',
    'faithfulness_review', 'fallback_depth', 'false', 'family', 'family_binding_by_discipline_name', 'family_id',
    'fetch_remote', 'fetch_url', 'file:', 'filesystem mutation', 'final_release_decision', 'findings',
    'findings_seed', 'fits_the_period', 'fixture', 'forbidden_actions', 'format_consistency', 'foundation',
    'from the course:', 'full sentences', 'full solution', 'gate_status', 'gemini', 'generated',
    'generated_artifact', 'generation', 'generation_engine', 'governance', 'governed_by', 'governed_digest', 'gpt',
    'grant', 'grant editor interface', 'grant_id', 'granted_by', 'granted_on', 'grants_no_authority',
    'grants_write', 'guaranteed_minutes', 'guide markdown does not equal', 'guide_id', 'guide_suggestion',
    'guide_suggestion_approved', 'guided', 'harness', 'harness authored', 'held', 'http:', 'http://', 'https:',
    'https://', 'human', 'human (instructor)', 'human_approved', 'human_authorization',
    'human_confirmed_applicability', 'human_reserved', 'human_reserved_decision_status', 'human_reserved_status',
    'hybrid_studio_supported', 'hypotheses', 'id', 'identity is verified', 'identity verified', 'index.qmd',
    'inferred', 'input_version', 'inputs', 'instructional_baseline', 'instructional_labs',
    'instructor guide program recording interface (synthetic validation)',
    'instructor-guide profile governance + register attribution', 'instructor_decisions', 'instructor_guide',
    'instructor_guide_profile', 'instructor_guide_profile_binding', 'instructor_guide_program',
    'instructor_guide_program_cli_exposure', 'instructor_guide_program_lifecycle_activation',
    'instructor_guide_program_runbook_activation', 'instructor_guide_program_selection',
    'instructor_guide_projection', 'instructor_guide_selection', 'instructor_must', 'interaction_model',
    'interpretation_only', 'invariant_evidence_policy', 'invariant_locked_groups', 'inventory_path',
    'is authenticated', 'is_conformant', 'is_effective', 'javascript:',
    "keep wording about the week's data descriptive", 'kernel', 'kernel_version', 'key', 'kind', 'known_epochs',
    'lab_production_scope', 'labs/*.qmd', 'lane', 'learning objectives', 'ledger', 'legal_applicability',
    'lifecycle', 'limitations', 'list', 'live_apply', 'live_endpoint', 'llm', 'maintenance_state', 'manifest',
    'manifest.yml', 'manifest_path', 'manifest_version', 'marker', 'meaning', 'meaning_bearing', 'measured_extent',
    'meeting', 'meeting_emphasis', 'meeting_instances', 'meeting_scope', 'migration', 'migration_closure', 'mixed',
    'mode', 'model', 'modelInvocation', 'model_answer', 'model_drafting_under_approved_plan',
    'model_or_evidence_construction', 'multi_paragraph_argument', 'multi_step_computation',
    'multi_step_derivation', 'multi_step_reasoning', 'named_confusion', 'named_material', 'native', 'neither',
    'networkUsed', 'never name a day of the week', 'new settings', 'no assessment content', 'no class minutes',
    'no longer resolves', 'no_self_release_statement', 'node_modules',
    'normal_private_authoring_default_selection', 'normal_whole_course_workflow', 'not a course_draft_plan record',
    'not graded work', 'note', 'now resolves from', 'obligation_class', 'observed_toolchain_root', 'offering',
    'official_publisher', 'omissions', 'one guide for every section', 'online_asynchronous', 'openly available',
    'operating assistant agent', 'operating assistant session',
    'operating assistant session (live-scope regression fixture)',
    'operating assistant session (self-test fixture)', 'operating_authorization', 'operation', 'operation_id',
    'operator_cli', 'operator_guided', 'ordinary_activation', 'os.chmod', 'os.chown', 'os.exec', 'os.link',
    'os.mkdir', 'os.posix_spawn', 'os.remove', 'os.remove(p)', 'os.rename', 'os.rmdir', 'os.spawn', 'os.startfile',
    'os.symlink', 'os.system', 'os.truncate', 'os.utime', 'output', 'owner', 'owns_artifact_domain', 'package.yml',
    'package_id', 'package_pdf_sha256', 'page_construction', 'page_malformed', 'page_observation',
    'page_observations', 'page_observed_anatomy', 'page_observed_visual_evidence', 'page_ref', 'parent traversal',
    'passed_automated', 'path', 'payload', 'pdf_appearance', 'pedagogy_verdict', 'permitted_checks', 'pid',
    'pins_supplied', 'pipeline', 'place no graded work', 'placement', 'places to stop', 'plan', 'planDigest',
    'plan_digest', 'plan_id', 'plan_ref', 'planned', 'planning assistant bot', 'policy',
    'policy:polish_route_and_disposition', 'polish_format_consistency.py', 'polish_page_anatomy.py',
    'polish_profile_eval.py', 'population_tier_decided', 'portfolio_registry', 'predecessor_governed_digest',
    'predecessor_pdf_sha256', 'predecessor_receipt_sha256', 'predecessor_revision_seq', 'predecessor_root',
    'preparation items', 'prepare_delivery.yml', 'prepare_secure_variants.yml', 'prepare_student_final.yml',
    'prepared_evidence', 'primitive', 'print_profile', 'print_profile_selection', 'prior output', 'prior_output',
    'prior_outputs', 'prior_recorded_delivery_sha256', 'prior_standing_destination_sha256', 'privacy_attestation',
    'private_content_grant', 'private_guide_composition', 'private_root_fingerprint', 'private_root_identity',
    'process', 'produce_draft', 'produce_private_package.yml', 'produced', 'produced_on', 'produces',
    'product_direction', 'production_mode builds_file but no generated_artifact signal', 'production_plan.yml',
    'profile', 'profile_absent', 'profile_activation', 'profile_application', 'profile_approved',
    'profile_calibration', 'profile_chain', 'profile_coverage', 'profile_lifecycle_activation', 'profile_missing',
    'profile_ref', 'profile_settings_do_not_override_controls', 'profile_version', 'profiles',
    'program_approval_record.yml', 'program_id', 'program_manifest.yml', 'program_manifest_reconciliation',
    'program_plan_digest', 'program_profile_epoch', 'program_receipt.yml', 'program_receipt_and_report',
    'program_run_report.md', 'program_title', 'projection', 'proof2', 'proof3', 'proof_id', 'proofs',
    'proposal_id', 'proposed_by', 'proposed_on', 'prose_provenance', 'provenance', 'provenance_and_limits',
    'provenance_posture', 'public syllabus', 'public_course', 'public_sources', 'publication_date', 'publish_site',
    'purpose', 'quick check', 'quiz_exam_determination', 'ratification', 'read_permission', 'readable_scope',
    "reads none of the first format's teaching controls", 'real data', 'receipt', 'receipt_sha256',
    'recommendation', 'recommended_for_instructor', 'recomputed governed digest', 'reconciliation', 'record',
    'record_id', 'record_identity', 'record_only', 'record_path', 'record_sha256', 'record_version', 'recorded_by',
    'recorded_on', 'recording interface', 'recording interface (self-test)', 'records',
    'records/C:/Windows/win.ini', 'records/C:rec.yml', 'records/E:/r.yml', 'records_staging', 'ref', 'register',
    'register_legend', 'registries', 'reinspection', 'release_authority', 'release_gate', 'release_tier',
    'remaining_uses', 'render', 'render_course', 'rendered_pages_verified', 'repair.yml', 'repair_closure',
    'repair_handoff_ref', 'repair_record', 'report', 'repository', 'required_gates', 'required_inputs',
    'required_template_profiles', 'resolution', 'resolutions', 'resolved_run_plan', 'resolved_run_plan.yml',
    'resolver', 'resolver_path', 'resolver_selection_request', 'resolves_conflict', 'response',
    'results after the work', 'retrieval_date', 'review_checklist.yml', 'reviewed and approved',
    'reviewed_artifacts', 'reviewed_by_harness', 'reviewer_status', 'revision', 'revocation', 'revoked', 'roles',
    'run_date', 'run_id', 'run_plan', 'run_report', 'run_report.md', 'run_validator', 'runbook', 'runbook:',
    'runbook_activation', 'runbook_ref', 'runbooks', 'runbooks/assessment_production/verify_and_key.yml',
    'runbooks/authoring/author_course_shell.yml', 'runbooks/authoring/author_public_assessment_outline.yml',
    'runbooks/authoring/author_week_slice.yml', 'runbooks/authoring/instructor_guide_program.yml',
    'runbooks/intake/intake_diagnose.yml', 'runbooks/polish/polish_accessibility_readiness.yml',
    'runbooks/polish/polish_format_consistency.yml', 'runbooks/polish/polish_inspect.yml',
    'runbooks/polish/polish_instructor_guide.yml', 'runbooks/polish/polish_repair_assessment.yml',
    'runbooks/polish/polish_repair_authoring.yml', 'runbooks/review/release_review.yml', 'runner', 'runtime',
    'runtime_fetch', 'runtime_proof_or_executor', 'runtime_receipt.yml', 'runtime_safety',
    'same_plan_content_revision', 'same_plan_rerender', 'scalar-transcriptions', 'schedule', 'schema',
    'schema_type', 'scope', 'scope_boundary', 'scope_statement', 'scratch_root', 'script', 'script_provenance',
    'scripts', 'scripts/__pycache__', 'scripts/_boundary_terms.py', 'scripts/_control_model.py',
    'scripts/_course_draft_labs.py', 'scripts/_course_offering_interpretation.py',
    'scripts/_courseware_gateway.py', 'scripts/_ig_week.py', 'scripts/_studio_authoring_bridge.py',
    'scripts/_studio_authoring_state.py', 'scripts/check_accessibility_report_structure.py',
    'scripts/check_ap_operation_grant.py', 'scripts/check_boundary_model.py', 'scripts/check_control_model.py',
    'scripts/check_control_profile_structure.py', 'scripts/check_course_draft_lab.py',
    'scripts/check_course_draft_starting_configuration.py', 'scripts/check_course_offering_interpretation.py',
    'scripts/check_instruction_integrity_scan.py', 'scripts/check_public_boundary_scan.py',
    'scripts/check_qa_report_structure.py', 'scripts/check_release_checklist_structure.py',
    'scripts/check_release_gate_status_consistency.py', 'scripts/check_release_review_evidence_bundle.py',
    'scripts/check_rubric_key_separation.py', 'scripts/check_source_authority_map_structure.py',
    'scripts/check_verification_record_integrity.py', 'scripts/courseware_gateway.py',
    'scripts/polish_instructor_guide.py', 'scripts/studio_authoring_bridge.py',
    'scripts/validate_studio_authoring_bridge.py', 'scripts/validate_v3_course_draft_labs.py',
    'scripts/validate_v3_course_draft_offering_route.py', 'scripts/validate_v3_course_offering_interpretation.py',
    'scripts/validate_v3_courseware_gateway.py', 'section_variable', 'seed_policy', 'selected',
    'selected_control_set', 'selected_control_set.yml', 'selected_controls', 'selected_controls: [\n',
    'selected_for_course', 'selection', 'selector', 'selector_version', 'self', 'self-grant',
    'self-test (in memory)', 'setting', 'settings', 'sha256', 'shutil.chown', 'shutil.copyfile', 'shutil.copymode',
    'shutil.copystat', 'shutil.copytree', 'shutil.move', 'shutil.rmtree', 'site_layout', 'site_presentation',
    'site_role', 'solution', 'source', 'source_basis', 'source_digest', 'source_files', 'source_id', 'source_ref',
    'source_type', 'sources', 'spacing_description', 'spec', 'spent', 'spent_on', 'src=', 'staged_assets',
    'staged_pages', 'staged_pdf_sha256', 'staging', 'stale_cache', 'standing', 'standing_defaults',
    'standing_defaults_source', 'standing_receipt_sha256', 'stands on its own', 'started',
    'starting_configuration:', 'starting_configurations/x', 'state', 'state_claim', 'statement',
    'stats_visual_intensive', 'status', 'steps', 'stop_conditions', 'structural_checking_and_repair',
    'structure_description', 'subprocess.Popen', 'subprocessExecution', 'summary_ref', 'summary_sha256',
    'summary_stale', 'supersedes', 'supersedes_syllabus', 'supersession', 'syllabus', 'synthesis_project',
    'synthetic evaluation', 'synthetic recording interface', 'synthetic recording seam (self-test)',
    'synthetic_evaluation', 'synthetic_evaluation_grammar', 'synthetic_self_test_stub_no_compile', 'system',
    'targetRoot', 'target_ref', 'target_root', 'teaching_purpose', 'teaching_quality', 'tempfile.mkdtemp',
    'tempfile.mkstemp', 'template_kind', 'template_profile', 'template_profile:',
    'template_profile:assessment_document_anatomy_exit_ticket',
    'template_profile:assessment_document_anatomy_exit_ticket_v2',
    'template_profile:assessment_document_anatomy_problem_set_v3',
    'template_profile:assessment_document_anatomy_problem_set_v4',
    'template_profile:assessment_document_anatomy_quiz_compact',
    'template_profile:assessment_document_anatomy_quiz_compact_v2',
    'template_profile:assessment_pdf_style_analytic_brief', 'template_profile:assessment_pdf_style_compact_exam',
    'template_profile:assessment_pdf_style_department_standard',
    'template_profile:assessment_pdf_style_guided_worksheet_lab', 'template_profile:other',
    'template_profile:page_anatomy_public_course_page', 'template_profile:site_layout_course_family_live',
    'template_profile:site_layout_course_family_offering', 'template_profile:site_layout_course_family_reference',
    'template_profile:site_layout_course_family_sections', 'template_profile:site_layout_course_site_standard',
    'template_profile_application', 'template_profiles', 'template_profiles/../../../../Windows/win.ini',
    'template_profiles/./../template_profiles/x.yml', 'template_profiles/C:/Windows/win.ini',
    'template_profiles/identity_assets/', 'template_profiles/instructor_guide.weekly_guide.yml',
    'template_profiles/instructor_guide.weekly_guide.yml:evil',
    'template_profiles/instructor_guide.weekly_guide_print.yml', 'template_profiles/style_assets/',
    'template_profiles/x', 'template_profiles/x.yml', 'template_profiles\\..\\..\\secret.yml', 'term',
    'term_label', 'the AP runtime filesystem/Markdown checker is sound',
    'the Authoring runtime output/evidence checker is sound', 'the POSIX root itself',
    'the bounded authoring runtime', 'the course draft kernel', 'the frozen program approval', 'the harness',
    'the harness wrote the week', 'the model', 'the offering route kernel', 'the operating assistant session',
    'the operation', "the plan loader's record type, after the lock", 'the public/private/LMS boundary model',
    'the resolver', 'the synthetic validator (a fixture, not a decision)', 'the verified-source access statement',
    'this operation', 'title', 'toolchain', 'transcriptions', 'transfer_or_synthesis', 'units',
    'unresolved_assumptions', 'unresolved_blockers', 'unresolved_items', 'url(', 'used', 'used_on',
    'uses_remaining', 'v3_native_capability', 'validation recording interface (disposable gate world)',
    'validation recording interface (disposable world)',
    'validation world: the selector as it stood at canonical 639caf7', 'validation_scope', 'validator', 'value',
    'verification_method', 'verification_status', 'verified correct', 'verify_and_key.yml', 'version',
    'versions_must_be_pinned', 'visual_contract', 'visual_id', 'visual_role', 'visual_stimuli', 'visual_waiver',
    'week', 'week_inventory', 'week_label', 'weekly instructor guide recording interface (synthetic validation)',
    'weekly_instructor_guide', 'weekly_instructor_guide_print_profile', 'weekly_instructor_guide_profile',
    'weekly_teaching_guide', 'what students should leave with', 'what_the_source_records',
    'which no profile record', 'wig_approval_structure', 'wig_document', 'wig_extra_problems',
    'wig_instructor_input', 'wig_package', 'wig_plan_structure', 'wig_print_profile', 'wig_profile',
    'wig_projection', 'wig_schedule', 'will_fit', 'workspace_location', 'writable_scope', 'write_authorization',
    'write_started', 'write_state', 'writesPerformed', 'x', 'x subscript i baseline',
    'x subscript i baseline superscript 2 baseline', 'x superscript 2 baseline', 'x^(2)', 'x_(i)', 'x_(i)^(2)',
    'yours to fill',
)


class NameScreenRefusal(Exception):
    """Raised by an NS case when the screen under test refused; its message names the refusal and marker."""


def _ns_sorted(markers):
    return tuple(sorted(markers)) if isinstance(markers, (set, frozenset)) else tuple(markers)


def _ns_blank_fragment(screen, value):
    blank = screen["blank"]
    return blank.get(value) if isinstance(blank, dict) else blank


def _ns_hits(problems, *fragments):
    return [p for p in problems if any(f in p for f in fragments)]


def _ns_screens(scratch):
    """Each screen: its prefix, label, vocabulary, whole-value rules, refusal texts, the refusal it makes now
    (driven through its own entry point; None when it admits), and its old test as 37a8667 wrote it (held here
    as a literal, used only to prove the narrowing)."""
    import _assessment_review_render as arr
    import _assessment_runtime as asr
    import _authoring_runtime as art
    import _course_offering_interpretation as coi
    import _release_gates as rgates
    import authoring_draft_grant as adg
    import authoring_preview as aprev
    import check_ap_operation_grant as apg
    import check_ap_private_draft_runtime as apd
    import check_authoring_profile_ratification as rat
    import check_course_draft_lab as cdl
    import check_course_draft_plan_structure as cdp
    import check_polish_external_operation_structure as ceos
    import polish_profile_eval as pev
    import polish_supersession as psup
    import polish_workbench as pwb

    auto = _ns_sorted(art.AUTOMATION_MARKERS)
    fab = tuple(apg.FABRICATION_SOURCES)
    tokens = tuple(ceos.NON_HUMAN_AUTHORIZER_TOKENS)

    def old_polish(v, op_id=NS_OP_ID):
        w = str(v or "").strip().lower()
        if not w:
            return True
        return bool(w in ceos.NON_HUMAN_AUTHORIZERS or (op_id and w == str(op_id).lower())
                    or any(t in w for t in tokens) or re.search(r"\bai\b", w))

    def old_union(v):
        text = str(v or "").strip().lower()
        if not text:
            return True
        return old_polish(text) or any(m in text for m in auto) or any(s in text for s in fab)

    def old_substring(vocab, blank=True, fold=str.lower):
        def old(v):
            text = str(v or "").strip()
            return (blank and not text) or any(m in fold(text) for m in vocab)
        return old

    def flag(fn, label):
        def refusal(v, strict=True):
            return ("%s refuses" % label) if fn(v) else None
        return refusal

    def raising(fn, errors, accept_after=None):
        def refusal(v, strict=True):
            try:
                fn(v)
            except errors as e:
                msg = str(e)
                if accept_after and accept_after in msg:
                    return None
                return msg
            return None
        return refusal

    def listing(make, fragments):
        """A screen inside a record checker: the refusal is the problem carrying its text. Every other problem
        must be exactly one the same record reports for a named human, so a case cannot pass on a problem the
        name did not cause (a committed clean record reports none at all)."""
        reference = []

        def split(v):
            problems = make(v)
            hits = _ns_hits(problems, *fragments)
            return hits, [p for p in problems if p not in hits]

        def refusal(v, strict=True):
            hits, rest = split(v)
            if strict:
                if not reference:
                    reference.append(split("Matt Hester")[1])
                if rest != reference[0]:
                    raise AssertionError("the record's other problems differ from those it reports for a named "
                                         "human: %s" % ascii([p for p in rest if p not in reference[0]])[:300])
            return hits[0] if hits else None
        return refusal

    def from_record(path):
        return yaml.safe_load(_read(os.path.join(ROOT, *path.split("/"))))

    # --- the AP operation grant: granted_by only (its origin keeps the substring test) -----------------
    opgrant = from_record("examples/verification_fixtures/ap_opgrant.clean.yml")

    def opgrant_problems(v):
        d = copy.deepcopy(opgrant)
        d["grants"][0]["granted_by"] = v
        return apg.validate(d)

    # --- the AW-1 preview request: refused next by its undeclared code-execution posture ---------------
    def preview(v):
        aprev.validate_request({"schema_type": aprev.REQUEST_SCHEMA, "run_id": "ns-run", "requested_by": v,
                                "responds_to_plan_intent": "ns", "authoring_supplement": {"sections": []}}, {})

    # --- the trusted private-read grant: the grant's other fields are absent and refused separately ------
    def private_grant(v):
        errs = []
        apd._validate_trusted_private_read_grant(errs, {}, {}, {}, [], {"granted_by": v}, "ns-root")
        return errs

    # --- the authoring profile ratification package, as committed, with its signer replaced -------------
    ratification = from_record("decisions/authoring/weekly_course_profile_ratification.yml")

    # read against an EMPTY root, so the package's profile bindings resolve to nothing and are refused the same
    # way for every signer (four constant problems); against the repository each call re-measures every profile
    ratification_root = tempfile.mkdtemp(prefix="ns-ratification-root-", dir=scratch)

    def ratification_problems(v):
        d = copy.deepcopy(ratification)
        d["decision_maker"] = v
        path = os.path.join(scratch, "ns-ratification", "weekly_course_profile_ratification.yml")
        _write(path, yaml.safe_dump(d, sort_keys=False, allow_unicode=True))
        return rat.validate(path, root=ratification_root)

    # --- the owner decisions and activations, as committed, with their decision_maker replaced -----------
    course_draft = from_record("decisions/authoring/course_draft_kernel_v02.yml")
    epoch = from_record("decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-10-02.yml")
    lab = from_record("decisions/authoring/course_draft_instructional_lab_activation.yml")
    route = from_record("decisions/authoring/course_draft_offering_route_activation.yml")

    def replaced(record, check, **kw):
        def problems(v):
            d = copy.deepcopy(record)
            d["decision_maker"] = v
            return check(d, **kw)
        return problems

    # --- a Polish course-family profile decision -------------------------------------------------------
    def profile_decision(v):
        return pev.profile_decision_problems(
            {"schema_type": pev.PROFILE_DECISION_SCHEMA, "decision_type": pev.PROFILE_DECISION_TYPE,
             "decision_source": pev.PROFILE_DECISION_SOURCES[0], "decision_maker": v, "date": "2026-10-21"},
            {"id": "ns-profile", "version": "1.0.0"})

    # --- the Polish workbench: a recorded answer, then a resumed run's coherence ------------------------
    def answer(v):
        ledger = {"findings": [{"finding_id": "NSX", "disposition": "awaiting_human"}]}
        workspace = {"active_questions": [{"finding_ref": "NSX", "status": "awaiting_human",
                                           "question_id": "NSQ"}]}
        pwb.record_human_answer(None, workspace, ledger,
                                {"finding_ref": "NSX", "question_ref": "NSQ", "answered_by": v,
                                 "scope": "a scope that names no finding"}, "2026-10-21", "NSD", "ns")

    def coherence(field):
        def problems(v):
            run = tempfile.mkdtemp(prefix="ns-run-", dir=scratch)
            answered = v if field == "answered_by" else "Matt Hester"
            decider = v if field == "decision_maker" else "Matt Hester"
            for name, data in (
                    (pwb.WORKSPACE, {}), (pwb.BASELINE, {"artifacts": []}),
                    (pwb.LEDGER, {"findings": [{"finding_id": "NSX", "disposition": "awaiting_human",
                                                "human_answers": [{"answered_by": answered, "scope": "NSX",
                                                                   "human_supplied": True}]}]}),
                    (pwb.HUMAN_DECISION_TRACE, {"decisions": [{"status": "passed_by_human",
                                                               "decision_maker": decider}]})):
                _write(os.path.join(run, name), yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
            return pwb.verify_coherence(run)
        return problems

    def carried(v):
        ledger = {"findings": [{"finding_id": "NSX", "human_answers": [
            {"answer_id": "NSA", "answered_by": v, "scope": "NSX", "human_supplied": True}]}]}
        return psup.decision_carry(ledger, {}, {}, {}, {}, "ns-course", "ns-course")[0]["basis_failures"]

    nhd_cd = tuple(cdp.NON_HUMAN_DECIDERS)

    def old_lab(v):
        text = str(v or "")
        return bool(text) and (old_union(text) or any(t in text.casefold() for t in nhd_cd))

    def old_setter(v):
        words = {w for w in re.split(r"\W+", str(v or "").strip().lower()) if w}
        return bool(words & rgates.AUTOMATION_SETTERS) or str(v or "").strip().lower() in rgates.AUTOMATION_SETTERS

    screens = [
        dict(prefix="NUN", label="the union gate (authoring_draft_grant.non_human_author)",
             markers=tokens + ("ai",) + auto + fab, whole=ceos.NON_HUMAN_AUTHORIZERS, op_id=True,
             fragment="non_human_author refuses", blank="non_human_author refuses",
             refusal=flag(lambda v: adg.non_human_author(v, NS_OP_ID), "non_human_author"), old=old_union),
        dict(prefix="NPG", label="the Polish authorizer gate (check_polish_external_operation_structure)",
             markers=tokens + ("ai",), whole=ceos.NON_HUMAN_AUTHORIZERS, op_id=True,
             fragment="non_human_authorizer refuses", blank="non_human_authorizer refuses",
             refusal=flag(lambda v: ceos.non_human_authorizer(v, NS_OP_ID), "non_human_authorizer"),
             old=old_polish),
        dict(prefix="NOG", label="the AP operation grant's granted_by (check_ap_operation_grant.validate)",
             markers=fab, whole=(), op_id=False, fragment="is FABRICATED", blank="has no granted_by",
             refusal=listing(opgrant_problems, ("is FABRICATED", "has no granted_by")),
             old=lambda v: not str(v or "").strip() or any(s in str(v or "").strip().lower() for s in fab)),
        dict(prefix="NPR", label="the AW-1 preview request's requested_by (authoring_preview.validate_request)",
             markers=auto, whole=(), op_id=False, fragment="is not a named human",
             blank="declares no requested_by",
             refusal=raising(preview, (aprev.PreviewRefused,), accept_after="code_execution is"),
             old=lambda v: not str(v or "").strip() or any(m in str(v or "").lower() for m in auto)),
        dict(prefix="NPD", label="the trusted private-read grant (check_ap_private_draft_runtime)",
             markers=_ns_sorted(apd.AUTOMATION_MARKERS), whole=(), op_id=False,
             fragment="trusted access grant is not named as a human grant",
             blank="trusted access grant is not named as a human grant",
             refusal=listing(private_grant, ("trusted access grant is not named as a human grant",)),
             old=old_substring(apd.AUTOMATION_MARKERS)),
        dict(prefix="NRR", label="the private review render's authorizer (_assessment_review_render._human)",
             markers=_ns_sorted(arr.AUTOMATION_MARKERS), whole=(), op_id=False, fragment="must name a human",
             blank="must name a human",
             refusal=raising(lambda v: arr._human(v, "human_authorization.granted_by"),
                             (arr.AssessmentReviewRenderError,)),
             old=old_substring(arr.AUTOMATION_MARKERS, fold=str.casefold)),
        dict(prefix="NAR", label="the assessment runtime's grantor (_assessment_runtime._human)",
             markers=_ns_sorted(asr.AUTOMATION_MARKERS), whole=(), op_id=False, fragment="must name a human",
             blank="must name a human",
             refusal=raising(lambda v: asr._human(v, "human_authorization.granted_by"),
                             (asr.AssessmentRuntimeError,)),
             old=old_substring(asr.AUTOMATION_MARKERS)),
        dict(prefix="NAW", label="the Authoring runtime's grantor (_authoring_runtime._named_human)",
             markers=auto, whole=(), op_id=False, fragment="is not a named human",
             blank="missing authority.granted_by",
             refusal=raising(lambda v: art._named_human(v, "authority.granted_by"), (art.AuthoringRuntimeError,)),
             old=old_substring(art.AUTOMATION_MARKERS)),
        dict(prefix="NRA", label="the profile ratification's signer (check_authoring_profile_ratification)",
             markers=tuple(rat.NON_HUMAN_DECIDERS), whole=(), op_id=False, fragment="is not a named human",
             blank="names no decision_maker",
             refusal=listing(ratification_problems, ("is not a named human", "names no decision_maker")),
             old=old_substring(rat.NON_HUMAN_DECIDERS)),
        dict(prefix="NCD", label="the Course Draft owner decision (check_course_draft_plan_structure)",
             markers=nhd_cd, whole=(), op_id=False, fragment="is not a named human",
             blank="declares no decision_maker",
             refusal=listing(replaced(course_draft, cdp.validate_owner_decision),
                             ("is not a named human", "declares no decision_maker")),
             old=old_substring(nhd_cd, fold=str.casefold)),
        dict(prefix="NDA", label="the weekly guide default epoch (check_weekly_instructor_guide_default_authority)",
             markers=tuple(wda.NON_HUMAN_DECIDERS), whole=(), op_id=False, fragment="is not a named human",
             blank="declares no decision_maker",
             refusal=listing(replaced(epoch, wda.validate_owner_decision),
                             ("is not a named human", "declares no decision_maker")),
             old=old_substring(wda.NON_HUMAN_DECIDERS, fold=str.casefold)),
        dict(prefix="NLB", label="the lab family's owner activation (check_course_draft_lab.validate_authority)",
             markers=tokens + ("ai",) + auto + fab + nhd_cd, whole=ceos.NON_HUMAN_AUTHORIZERS, op_id=False,
             fragment="is not a named human",
             blank={"": "declares no decision_maker", "   ": "is not a named human"},
             refusal=listing(replaced(lab, cdl.validate_authority, root=ROOT),
                             ("is not a named human", "declares no decision_maker")),
             old=lambda v: not str(v or "") or old_lab(v)),
        dict(prefix="NOR", label="the offering route's owner activation (_course_offering_interpretation)",
             markers=tokens + ("ai",) + auto + fab + nhd_cd, whole=ceos.NON_HUMAN_AUTHORIZERS, op_id=False,
             fragment="is not a named human",
             blank={"": "declares no decision_maker", "   ": "is not a named human"},
             refusal=listing(replaced(route, coi.validate_route_authority, root=ROOT),
                             ("is not a named human", "declares no decision_maker")),
             old=lambda v: not str(v or "") or old_lab(v)),
        dict(prefix="NPE", label="a Polish profile decision's maker (polish_profile_eval)",
             markers=tuple(pev.MODEL_AUTHOR_TOKENS), whole=(), op_id=False,
             fragment="reads as model-authored, not human", blank="no decision_maker",
             refusal=listing(profile_decision, ("reads as model-authored, not human", "no decision_maker")),
             old=old_substring(pev.MODEL_AUTHOR_TOKENS)),
        dict(prefix="NWA", label="a recorded Polish answer (polish_workbench.record_human_answer)",
             markers=tuple(pwb.MODEL_TOKENS), whole=(), op_id=False,
             fragment="no genuine human answered_by", blank="no genuine human answered_by",
             refusal=raising(answer, (pwb.WorkbenchError,), accept_after="scope does not name its finding"),
             old=old_substring(pwb.MODEL_TOKENS)),
        dict(prefix="NWC", label="a resumed Polish run's answer (polish_workbench.verify_coherence, answered_by)",
             markers=tuple(pwb.MODEL_TOKENS), whole=(), op_id=False,
             fragment="answered_by is a model-authored verdict", blank=None,
             refusal=listing(coherence("answered_by"), ("answered_by is a model-authored verdict",)),
             old=old_substring(pwb.MODEL_TOKENS, blank=False)),
        dict(prefix="NWD", label="a resumed Polish run's decider (polish_workbench.verify_coherence, decision_maker)",
             markers=tuple(pwb.MODEL_TOKENS), whole=(), op_id=False,
             fragment="decision_maker is a model, not a human", blank="has no decision_maker",
             refusal=listing(coherence("decision_maker"),
                             ("decision_maker is a model, not a human", "has no decision_maker")),
             old=old_substring(pwb.MODEL_TOKENS)),
        dict(prefix="NSU", label="a carried Polish answer (polish_supersession.decision_carry)",
             markers=tuple(pwb.MODEL_TOKENS), whole=(), op_id=False,
             fragment="reads as model-authored, not human", blank=None,
             refusal=listing(carried, ("reads as model-authored, not human",)),
             old=old_substring(pwb.MODEL_TOKENS, blank=False)),
        dict(prefix="NRG", label="the release gates' setter (_release_gates.is_automation_setter)",
             markers=_ns_sorted(rgates.AUTOMATION_SETTERS), whole=rgates.AUTOMATION_SETTERS, op_id=False,
             fragment="is_automation_setter refuses", blank=None,
             refusal=flag(rgates.is_automation_setter, "is_automation_setter"), old=old_setter),
    ]
    return screens


def _ns_expected(screen, value, intended):
    """The label a refusal of `value` must carry at this screen, or None when the screen can name none of the
    row's markers (its own, the listed machine words it uses, and the joined several-word markers every screen
    shares); the row is then not this screen's to test."""
    import _name_screen as names
    if intended == NS_BLANK:
        return NS_BLANK if screen["blank"] is not None else None
    if intended == NS_OPID:
        return NS_OPID if screen["op_id"] else None
    if screen["whole"] and value.strip().lower() in screen["whole"]:
        return NS_WHOLE
    held = names.effective_markers(screen["markers"]) + names.SHARED_JOINED
    for marker in intended:
        if marker in held:
            return "marker %r" % marker
    return None


def _ns_label(screen, value, intended):
    """The label of the refusal the screen just made, from the value and the matcher itself."""
    import _name_screen as names
    if intended == NS_BLANK:
        return NS_BLANK
    if intended == NS_OPID:
        return NS_OPID
    if screen["whole"] and value.strip().lower() in screen["whole"]:
        return NS_WHOLE
    return "marker %r" % names.matched_marker(value, screen["markers"])


def _ns_plan(screens):
    """Every NS case as (kind, case_id, name, needle, screen, value, intended); computed before any case runs,
    so a control can swap the values the plan already holds."""
    plan = []
    for s in screens:
        for i, (value, intended) in enumerate(NS_REFUSE_ROWS, 1):
            expected = _ns_expected(s, value, intended)
            if expected is None:
                continue
            if not s["old"](value):
                plan.append(("admitted", "%s%03d" % (s["prefix"], 200 + i),
                             "%s admitted %s before this mission and still does (its old test never refused "
                             "it)" % (s["label"], ascii(value)), None, s, value, intended))
                continue
            fragment = _ns_blank_fragment(s, value) if intended == NS_BLANK else s["fragment"]
            plan.append(("refuse", "%s%03d" % (s["prefix"], i),
                         "%s refuses %s (%s)" % (s["label"], ascii(value), expected),
                         "%s | %s" % (fragment, expected), s, value, intended))
        for j, value in enumerate(NS_PASS_NAMES, 1):
            plan.append(("pass", "%s%03d" % (s["prefix"], 100 + j),
                         "%s admits %s" % (s["label"], ascii(value)), None, s, value, None))
    return plan


def _ns_case_body(kind, screen, value, intended):
    def refuse():
        text = screen["refusal"](value)
        if text is None:
            return
        fragment = _ns_blank_fragment(screen, value) if intended == NS_BLANK else screen["fragment"]
        if fragment not in text:
            raise AssertionError("refused for another reason: %s" % ascii(text)[:300])
        raise NameScreenRefusal("%s | %s | %s" % (fragment, _ns_label(screen, value, intended), ascii(text)[:300]))

    def admit():
        text = screen["refusal"](value)
        if text is not None:
            raise NameScreenRefusal("refused: %s" % ascii(text)[:300])

    def admitted():
        if screen["old"](value):
            raise NameScreenRefusal("the old test refuses it, so it belongs among the negatives")
        admit()
    return {"refuse": refuse, "pass": admit, "admitted": admitted}[kind]


def _ns_run(plan):
    for kind, case_id, name, needle, screen, value, intended in plan:
        body = _ns_case_body(kind, screen, value, intended)
        if kind == "refuse":
            negative(case_id, name, needle, body)
        else:
            positive(case_id, name, body)


def _ns_matcher_word_rule():
    import _name_screen as names
    want = {
        "gpt5": ["gpt", "5"], "ClaudeCode": ["claude", "code"], "AutoBot": ["auto", "bot"],
        "claude_opus_5_5": ["claude", "opus", "5", "5"], "gemini-2.5-pro": ["gemini", "2", "5", "pro"],
        "runbook:authoring:author_week_slice": ["runbook", "authoring", "author", "week", "slice"],
        "D'Angelo Russell": ["d", "angelo", "russell"], "Anne-Marie Dubois": ["anne", "marie", "dubois"],
        "a/b.c d": ["a", "b", "c", "d"], "LeBot": ["le", "bot"], "GPTModel": ["gptmodel"],
        "Nguy\u1ec5n Th\u1ecb Minh": ["nguy\u1ec5n", "th\u1ecb", "minh"], "\u738b\u4f1f": ["\u738b\u4f1f"],
        "Jos\u00e9 N\u00fa\u00f1ez": ["jos\u00e9", "n\u00fa\u00f1ez"],
        # a combining mark stays with its letter: the decomposed form splits where the composed form does
        "Jose\u0301 Nu\u0301n\u0303ez": ["jose\u0301", "nu\u0301n\u0303ez"],
        "STRASSE Stra\u00dfe": ["strasse", "strasse"], "": [], "   ": [],
    }
    bad = {ascii(v): (ascii(names.words(v)), ascii(w)) for v, w in want.items() if names.words(v) != w}
    if bad:
        raise AssertionError("the word rule split these differently (got, wanted): %s" % bad)


def _ns_matcher_marker_rule():
    import _name_screen as names
    checks = [
        # the first version's whole-word rule, kept, and named first (an exact word before a derived one)
        (("bots", ("bot",)), "bot"), (("agents", ("agent",)), "agent"),
        (("prior_output", ("prior output",)), "prior output"), (("prior output", ("prior_output",)), "prior_output"),
        (("self-grant", ("self-grant",)), "self-grant"), (("ChatGPT", ("gpt",)), "gpt"), (("the AI", ("ai",)), "ai"),
        (("checker", ("check", "checker")), "checker"), (("scripted run", ("script", "run")), "run"),
        # clause 2: a derived form, the final "e" dropped only before a suffix that starts with "e" (ed, er, ers,
        # es), and the doubled "model"
        (("recording interface", ("record",)), "record"), (("the recorder", ("record",)), "record"),
        (("agentic workflow", ("agent",)), "agent"), (("engineering fixture", ("engine",)), "engine"),
        (("profiler", ("profile",)), "profile"), (("modeling service", ("model",)), "model"),
        (("modelled approval", ("model",)), "model"),
        # ... and never before any other suffix: these words are no forms of "state" or "profile"
        (("statistics", ("state",)), None), (("statistical", ("state",)), None), (("station", ("state",)), None),
        (("static", ("state",)), None), (("profiling", ("profile",)), None),
        # clause 3: a run-together of machine words, its parts from EVERY name screen's vocabulary
        (("claudebot", ("bot",)), "bot"), (("claudebot", ("claude",)), "claude"), (("llmagent", ("agent",)), "agent"),
        (("gptmodel", ("model", "gpt")), "gpt"), (("chatbots", ("bot",)), "bot"), (("chatbot", ("agent",)), "chat"),
        # clause 4: a several-word marker run together, from EVERY name screen's vocabulary
        (("selfgrant", ("self-grant",)), "self-grant"), (("selfgrant", ("self",)), "selfgrant"),
        (("aiassistant", ("assistant",)), "aiassistant"), (("stateclaims", ("state",)), "stateclaim"),
        # clause 5: a listed machine word, only where the screen holds a marker it contains
        (("a robot", ("bot",)), "robot"), (("a robot", ("agent",)), None),
        (("automatic process", ("auto",)), "automatic"), (("chatbot", ("bot",)), "chatbot"),
        (("chatgpt", ("gpt",)), "chatgpt"), (("chatgpts", ("gpt",)), "gpt"),
        # names that pass
        (("Sue Botts", ("bot",)), None), (("Jo Agentson", ("agent",)), None), (("Pat Selfridge", ("self",)), None),
        (("Tom Botting", ("bot",)), None), (("Art Modell", ("model",)), None),
        (("Camille Claudel", ("claude",)), None), (("Briain", ("ai",)), None),
        (("prior outputs", ("prior output",)), None), (("", ("bot",)), None),
        # the stated limits: a marker run together with an ordinary word passes; a marker word, or a marker plus
        # listed suffixes, is refused even as a surname
        (("botuser", ("bot",)), None), (("autoapprove", ("auto",)), None), (("copilotx", ("copilot",)), None),
        (("authoringharness", ("harness",)), None), (("Claude", ("claude",)), "claude"),
        (("LeBot", ("bot",)), "bot"), (("Botes", ("bot",)), "bot"), (("Stater", ("state",)), "state"),
        (("Recorder", ("record",)), "record"), (("Modeler", ("model",)), "model"),
    ]
    bad = [(ascii(a), m, names.matched_marker(*a)) for a, m in checks if names.matched_marker(*a) != m]
    robots = ("robot", "robots", "robotic", "robotics", "chatbot")
    want = [(("bot", "agent"), ("bot", "agent") + robots), (("gpt",), ("gpt", "chatgpt")), (("model",), ("model",)),
            (("auto",), ("auto", "automatic", "automatically", "automaton", "automatons", "automata", "automate",
                         "automates", "automating")),
            (frozenset(("system", "bot")), ("bot", "system") + robots)]
    for markers, effective in want:
        if names.effective_markers(markers) != effective:
            bad.append(("effective_markers %s (a set is read in sorted order)" % sorted(markers),
                        names.effective_markers(markers)))
    if names.MACHINE_PARTS != ("chat", "ai", "llm", "gpt", "auto", "robo"):
        bad.append(("the machine parts", names.MACHINE_PARTS))
    for label, listed in (("SHARED_PARTS", names.SHARED_PARTS), ("SHARED_JOINED", names.SHARED_JOINED)):
        if list(listed) != sorted(set(listed)):
            bad.append(("%s is not sorted and distinct" % label, listed))
    if bad:
        raise AssertionError("the marker rule disagrees: %s" % bad)


def _ns_matcher_table(screens):
    """The direct table test: the matcher alone over every screen's vocabulary; a negative case for each of
    addendum 01's and the product rows at every screen whose old test refuses it; then the strictly-narrower
    check over the table, the probe, the stated limits, the recorded names and the test literals (a refusal now
    implies the old test refused)."""
    import _name_screen as names
    problems = []
    for s in screens:
        for value in NS_PASS_NAMES:
            m = names.matched_marker(value, s["markers"])
            if m is not None:
                problems.append("%s: the matcher names %r in must-pass %s" % (s["prefix"], m, ascii(value)))
        for value, intended in NS_REFUSE_ROWS:
            if intended in (NS_BLANK, NS_OPID):
                continue
            expected = _ns_expected(s, value, intended)
            if expected is None or expected == NS_WHOLE:
                continue
            m = names.matched_marker(value, s["markers"])
            if m not in intended:
                problems.append("%s: the matcher names %r in must-refuse %s, not one of %s"
                                % (s["prefix"], m, ascii(value), intended))
        for value, intended in NS_MUST_REFUSE_ADDED + NS_MUST_REFUSE_PRODUCTS:
            if s["old"](value) and _ns_expected(s, value, intended) is None:
                problems.append("%s: its old test refuses added row %s, and the plan has no case for it there"
                                % (s["prefix"], ascii(value)))
    values = list(dict.fromkeys([v for v, _i in NS_REFUSE_ROWS] + list(NS_PASS_NAMES) + list(NS_PROBE)
                                + list(NS_LIMITS) + list(NS_RECORDED_NAMES) + list(NS_TEST_LITERALS)))
    widened, count = [], 0
    for s in screens:
        for value in values:
            count += 1
            if not s["old"](value) and s["refusal"](value, strict=False) is not None:
                widened.append("%s %s" % (s["prefix"], ascii(value)))
    if widened:
        problems.append("refused now and admitted by the old test (the rule widened): %s" % widened[:20])
    if problems:
        raise AssertionError("; ".join(problems)[:3000])
    return count


def _ns_shared_lists(screens):
    """Addendum 02's drift check: the matcher's literal lists of run-together parts (SHARED_PARTS) and joined
    several-word markers (SHARED_JOINED) equal the lists recomputed from every name screen's own vocabulary
    constants, and every screen this battery drives reads only those vocabularies."""
    import _assessment_review_render as arr
    import _assessment_runtime as asr
    import _authoring_runtime as art
    import _name_screen as names
    import _release_gates as rgates
    import check_ap_operation_grant as apg
    import check_ap_private_draft_runtime as apd
    import check_authoring_profile_ratification as rat
    import check_course_draft_plan_structure as cdp
    import check_polish_external_operation_structure as ceos
    import polish_profile_eval as pev
    import polish_workbench as pwb
    # ("ai",) is the Polish gate's standalone `ai` probe, a vocabulary of one
    vocabularies = (ceos.NON_HUMAN_AUTHORIZER_TOKENS, ("ai",), art.AUTOMATION_MARKERS, apd.AUTOMATION_MARKERS,
                    arr.AUTOMATION_MARKERS, asr.AUTOMATION_MARKERS, apg.FABRICATION_SOURCES, rat.NON_HUMAN_DECIDERS,
                    cdp.NON_HUMAN_DECIDERS, wda.NON_HUMAN_DECIDERS, pev.MODEL_AUTHOR_TOKENS, pwb.MODEL_TOKENS,
                    rgates.AUTOMATION_SETTERS)
    parts, joined = set(), set()
    for vocabulary in vocabularies:
        for marker in vocabulary:
            split = names.words(marker)
            if len(split) == 1:
                parts.add(split[0])
            elif split:
                joined.add("".join(split))
    problems = []
    for label, literal, computed in (("SHARED_PARTS", names.SHARED_PARTS, parts),
                                     ("SHARED_JOINED", names.SHARED_JOINED, joined)):
        if tuple(literal) != tuple(sorted(computed)):
            problems.append("%s differs from the list recomputed from the screens' vocabularies (missing %s, extra "
                            "%s, or out of order)" % (label, sorted(computed - set(literal)),
                                                      sorted(set(literal) - computed)))
    counted = {marker for vocabulary in vocabularies for marker in vocabulary}
    for s in screens:
        stray = sorted(set(s["markers"]) - counted)
        if stray:
            problems.append("%s reads markers no counted vocabulary holds: %s" % (s["prefix"], stray))
    if problems:
        raise AssertionError("; ".join(problems))
    return len(parts), len(joined)


def _ns_products(screens):
    """A screen that names one AI product names every one listed, so a name refused at one approval is never
    admitted at the next; and the screens that name products are the ones listed, so none can quietly stop."""
    naming = [s for s in screens if set(NS_PRODUCTS) & set(s["markers"])]
    problems = ["%s names an AI product but not %s" % (s["prefix"], [p for p in NS_PRODUCTS if p not in s["markers"]])
                for s in naming if not set(NS_PRODUCTS) <= set(s["markers"])]
    if tuple(s["prefix"] for s in naming) != NS_PRODUCT_SCREENS:
        problems.append("the screens that name an AI product are %s, not %s"
                        % ([s["prefix"] for s in naming], list(NS_PRODUCT_SCREENS)))
    if problems:
        raise AssertionError("; ".join(problems))
    return len(naming)


def _name_screen_battery(base):
    """CURR-AUTHORSHIP-NAME-SCREEN-V01-001: section 2's table through every name screen (NS cases)."""
    scratch = tempfile.mkdtemp(prefix="ns-", dir=base)
    print("--- the name-screen battery: whole words through every authorship name screen ---")
    try:
        screens = _ns_screens(scratch)
    except Exception as e:  # noqa: BLE001 - a screen that cannot be imported is a recorded failure
        fail("NSM01", "the name screens import", "%s: %s" % (type(e).__name__, e))
        return
    positive("NSM01", "the word rule: non-letters and non-digits, letter-digit runs and lower-to-upper case "
                      "changes split a value; words are case-folded; Unicode letters and combining marks hold",
             _ns_matcher_word_rule)
    positive("NSM02", "the marker rule (rule B): the first version's whole words named first, derived forms, "
                      "run-togethers and joined several-word markers from every screen's vocabulary, listed machine "
                      "words only where the screen holds a marker they contain, and the stated limits",
             _ns_matcher_marker_rule)
    positive("NSM03", "the direct table test over %d screens: no marker in a must-pass name, the table's marker "
                      "in each must-refuse row, a case for each of addendum 01's rows wherever its old test refuses "
                      "it, and over the table, the probe, the stated limits, %d recorded names and %d test literals "
                      "no screen refuses a value its old test admitted"
                      % (len(screens), len(NS_RECORDED_NAMES), len(NS_TEST_LITERALS)),
             lambda: _ns_matcher_table(screens))
    positive("NSM04", "the shared lists: the matcher's run-together parts and joined several-word markers equal "
                      "the lists recomputed from every name screen's own vocabulary, and every screen here reads "
                      "only those vocabularies", lambda: _ns_shared_lists(screens))
    positive("NSM05", "the AI product names: the %d screens that name one all name the same %d (%s)"
                      % (len(NS_PRODUCT_SCREENS), len(NS_PRODUCTS), ", ".join(NS_PRODUCTS)),
             lambda: _ns_products(screens))
    _ns_run(_ns_plan(screens))


def main():
    try:
        wig._edge_binary()
    except Exception as e:  # noqa: BLE001
        print("ERROR: %s" % e)
        print("RESULT: 1 ERROR")
        return 1
    if not pdf_programs.available("pdftotext", "pdfinfo"):
        print("ERROR: the PDF inspection tools (pdftotext + pdfinfo) are unavailable — this "
              "validator FAILS rather than skip-passing, and under the no-install posture it "
              "installs nothing")
        print("RESULT: 1 ERROR")
        return 1

    status_before = _git_status()
    repo_state_wig = os.path.join(ROOT, "_state", "weekly_instructor_guide")
    repo_state_igp = os.path.join(ROOT, "_state", "instructor_guide_program")
    state_before = (os.path.exists(repo_state_wig), os.path.exists(repo_state_igp))

    system_temp = os.path.realpath(tempfile.gettempdir())
    base = os.path.realpath(tempfile.mkdtemp(prefix="v3-igp-validation-"))
    if os.path.dirname(base) != system_temp or not os.path.basename(base).startswith(
            "v3-igp-validation-"):
        print("ERROR: the temporary world %r is not a direct child of the resolved system "
              "temp directory %r — nothing was created or removed" % (base, system_temp))
        print("RESULT: 1 ERROR")
        return 1
    real_execution_root = wig.EXECUTION_ROOT
    wig.EXECUTION_ROOT = os.path.join(base, "harness-mirror")
    os.makedirs(wig.EXECUTION_ROOT, exist_ok=True)
    print("=== validate_v3_instructor_guide_program (isolated world: %s) ===" % base)
    real_roots = (wig.ROOT, wpkg.ROOT)
    try:
        # (2026-10-02 activation) IGP01-IGP59 run under the r1-current authority world; IGP60-IGP62
        # under the repository's own, actual activation, once the two ROOTs are put back
        try:
            AUTHORITY_ROOT[0] = r1_current_authority_world(os.path.join(base, "authority-r1"))
        except (AssertionError, OSError, yaml.YAMLError) as e:
            AUTHORITY_ROOT[0] = None
            ERRORS.append("the r1-current authority world could not be built, so no first-format case "
                          "ran: %s" % e)
        if AUTHORITY_ROOT[0]:
            wig.ROOT = wpkg.ROOT = AUTHORITY_ROOT[0]
            print("authority: the r1-current world %s (the selector as it stood at canonical 639caf7)"
                  % AUTHORITY_ROOT[0])
            try:
                _run_battery(base)
                _r1_world_case()
            finally:
                wig.ROOT, wpkg.ROOT = real_roots
                AUTHORITY_ROOT[0] = None
        # (2026-12-09 selection) IGP60-IGP62 run in the 2026-10-02 authority world, the selector as
        # that activation left it, byte for byte; IGP64 under the repository's own live default
        import validate_v3_weekly_teaching_guide as vwtg
        try:
            OCTOBER_ROOT[0] = vwtg.october_authority_world(os.path.join(base, "authority-1002"))
        except (AssertionError, OSError, yaml.YAMLError) as e:
            OCTOBER_ROOT[0] = None
            ERRORS.append("the 2026-10-02 authority world could not be built, so IGP60-IGP62 did not "
                          "run: %s" % e)
        if OCTOBER_ROOT[0]:
            wig.ROOT = wpkg.ROOT = OCTOBER_ROOT[0]
            print("authority: the 2026-10-02 world %s (the selector as that activation left it) for "
                  "IGP60-IGP62" % OCTOBER_ROOT[0])
            try:
                _activation_battery(base)
            finally:
                wig.ROOT, wpkg.ROOT = real_roots
                OCTOBER_ROOT[0] = None
        print("authority: the repository's own (the 2026-12-09 selection) for IGP64")
        _live_default_battery(base)
        print("the name-screen battery (CURR-AUTHORSHIP-NAME-SCREEN-V01-001): NS cases")
        _name_screen_battery(base)
    finally:
        wig.ROOT, wpkg.ROOT = real_roots
        AUTHORITY_ROOT[0] = None
        wig.EXECUTION_ROOT = real_execution_root
        again = os.path.realpath(base)
        if os.path.dirname(again) == os.path.realpath(tempfile.gettempdir()) and \
                os.path.basename(again).startswith("v3-igp-validation-"):
            refused = _rmtree(again)
            if refused or os.path.isdir(again):
                time.sleep(2.0)
                refused = _rmtree(again)
            if refused or os.path.isdir(again):
                ERRORS.append("CLEANUP INCOMPLETE: the temporary world %r survived two removal "
                              "passes; %d path(s) refused%s"
                              % (again, len(refused),
                                 (", first: %s" % refused[0]) if refused else
                                 " (the directory itself remains)"))
        else:
            ERRORS.append("CLEANUP REFUSED: %r no longer resolves to a direct child of the "
                          "system temp directory; nothing was removed" % again)

    status_after = _git_status()
    if status_after != status_before:
        ERRORS.append("ZERO-WRITE VIOLATION: git status changed across the run:\nBEFORE:\n%s\n"
                      "AFTER:\n%s" % (status_before, status_after))
    if (os.path.exists(repo_state_wig), os.path.exists(repo_state_igp)) != state_before:
        ERRORS.append("ZERO-WRITE VIOLATION: a repository _state directory appeared during a "
                      "validation run — the synthetic seam did not hold")

    print("cases run: %d" % CASES[0])
    for e in ERRORS:
        print("ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(ERRORS))
    print("VERDICT: %s" % ("FAIL" if ERRORS else
                           "OK (the candidate parent's records are coherent — EVIDENCE, not "
                           "certification. The Program is owner-selected and operator-guided but "
                           "its evidence remains synthetic-only; no real course was "
                           "touched)"))
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
