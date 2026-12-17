#!/usr/bin/env python3
"""validate_v3_instructor_guide — FOCUSED self-tests for the Instructor Guide PREPARE vertical.

It drives the REAL adapter (scripts/polish_instructor_guide.py) over a committed, inert, SYNTHETIC meeting
corpus and proves the vertical's load-bearing properties:

  * it RESOLVES through the bounded resolver at lane `authoring`, target_surface `private`, authorization
    `produce_private` — the first lane-bound private-surface Polish operation, and the first exercise of
    produce_private anywhere (the resolver's own self-test proves authoring+private only at `draft`);
  * it opens, derives, projects, attributes, assembles, renders, and reports, producing the honest
    six-section run report whose Gates section is DERIVED from the written check-result trace;
  * the profile ACTIVATION gate is verified from BOTH ENDS and fails closed on a stale-version signature,
    an unsigned selection, or a profile that is not active — so an unselected teaching control can never be
    carried as though somebody had chosen it;
  * every UNSELECTED meeting-scope control leaves its required role UNSATISFIED and raises a targeted
    question that stays OPEN; none is defaulted, and no drafted claim satisfies, closes, or suppresses one;
  * assessment metadata arrives ONLY through the trusted selective reader, the projection is closed at nine
    fields, and the POISON-FIELD containment plus GUARD-LIVENESS negatives hold;
  * the operation is PREPARE-ONLY: approve / apply / rollback fail closed with a governed message, the driver
    reaches past the runtime into no engine primitive, and a spec naming a course-write or private-grant
    field is REFUSED rather than ignored;
  * ZERO-WRITE is proven rather than promised — every declared artifact root is byte-identical before and
    after a full run, and a file that CHANGED, VANISHED, or APPEARED fails the run closed;
  * the render FAILS on a missing toolchain rather than skip-passing, because a rendered-extent claim without
    a render is a claim without evidence.

SINCE 2026-07-28 IT ALSO DRIVES THE WEEKLY-PACKET VERTICAL over its own synthetic week corpus (the `WEEK:`
tests), which is where the product correction is proven rather than described:

  * one teaching page PER SCHEDULED MEETING, and a COMPRESSED week emits fewer pages and records WHY — the
    modal-week template is what `absence_is_data` exists to refuse, so the fixture week whose own row excludes
    a Monday is the test that would catch it;
  * attribution stays TOTAL and EXCLUSIVE in the RECORD while NOTHING prints a mark, a display label, or a
    legend — the complementary assertion to the one-meeting vertical's, not a weaker one;
  * every drafted MATHEMATICAL claim carries its POINT-OF-USE cue where it is READ, which is the compensating
    obligation that has to survive the marks coming off the page;
  * a `record_only` claim is kept, checked, and never printed — a suppressed detail is RELOCATED and never
    deleted, and the run report is where it surfaces;
  * SECTION NEUTRALITY is a mechanism rather than a discipline: a packet that would print a section number, a
    room, a clock time, an LMS shell, office hours, a due date, or a person's name fails the run CLOSED, and
    a week record carries no derived meeting date at all;
  * a disclosure may be held off the page ONLY while the page carries nothing it is about; suppressing one the
    guide owes fails closed.

All committed inputs are synthetic, so the suite runs identically live and in a cold export. The two REAL
course roots are exercised when present and reported SKIPPED with a reason when absent, rather than quietly
asserting nothing. Evidence, not certification. Exit 0 = clean.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _ap_projection as apx  # noqa: E402
import _ig_render as igr  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import check_instructor_guide_output as igout  # noqa: E402
import check_instructor_guide_projection as igproj  # noqa: E402
import polish_engine as pe  # noqa: E402
import polish_instructor_guide as ig  # noqa: E402
import polish_resolver as pr  # noqa: E402
import polish_workbench as wb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "examples/instructor_guide_prepare/synthetic_meeting"
SPEC = BASE + "/instructor_guide_prepare_operation.yml"
REQUEST = BASE + "/selection_request.yml"
PUBLIC = os.path.join(ROOT, BASE, "public")
PRIVATE = os.path.join(ROOT, BASE, "private")
PROFILE_ID = "template_profile:instructor_guide_compact_meeting_notes"

# The WEEKLY PACKET vertical (2026-07-28). Its own synthetic corpus, because a week packet needs shapes the
# one-meeting corpus does not have and should not grow: three declared rhythm sentences, several teaching
# sections to split, a table to anchor on, and a COMPRESSED week whose own row excludes a meeting.
WBASE = "examples/instructor_guide_prepare/synthetic_week"
WSPEC = WBASE + "/instructor_guide_prepare_operation.yml"
WPUBLIC = os.path.join(ROOT, WBASE, "public")
WPRIVATE = os.path.join(ROOT, WBASE, "private")
WPROFILE_ID = "template_profile:instructor_guide_weekly_packet"

RESULTS = []
# Cases that did not execute. NEVER folded into RESULTS: a skip is not a pass.
SKIPPED = []
# Every run directory lives in this validator's OWN world (a `_scratch` allocation off the repository, removed at
# the end): `<world>/_state/polish/_validation/instructor_guide/pid<N>/<name>`. Until 2026-09-19 it was the
# repository's gitignored `_state/polish/_validation/instructor_guide`, which is why this validator had to run
# alone in the suite (CURR-SUITE-STATE-ISOLATION-V01-001). Inputs are read from ROOT exactly as before.
WORLD = rt.ValidationWorld("instructor-guide-")
_VALROOT = WORLD.state("polish", "_validation", "instructor_guide")


positive, negative = rt.immediate_case_recorders(RESULTS)


def skipped(case_id, name, reason):
    """Record a case that did NOT run.

    It used to append `(name, True, ...)`, i.e. a PASS whose detail line the printer only shows on FAILURE.
    A case that never executed was therefore reported as passed, with its reason invisible on a green run —
    the exact over-claim this harness exists to refuse. Skips now live in their own list, are printed in the
    governed `SKIPPED[<case_id>]: <reason>` shape that check:skip_inventory reconciles against
    registries/expected_skips.v3.yml, and are counted separately from passes.
    """
    SKIPPED.append((case_id, name, reason))


def _run_dir(name):
    # A per-process subdir keeps each suite run FRESH (a new pid never reopens a prior run's durable state);
    # the world holding it is discarded when this validator exits.
    d = os.path.join(_VALROOT, "pid%d" % os.getpid(), name)
    os.makedirs(d, exist_ok=True)
    return d


def _hash_tree(root):
    out = {}
    for dp, _dn, fns in os.walk(root):
        for fn in fns:
            full = os.path.join(dp, fn)
            out[os.path.relpath(full, root).replace(os.sep, "/")] = pe.sha256_file(full)
    return out


def _request(**over):
    req = wb.load_yaml(os.path.join(ROOT, REQUEST))
    if "operation" in over:
        req["operation"] = {**req["operation"], **over.pop("operation")}
    req.update(over)
    return req


def _prepared(name):
    run = _run_dir(name)
    op = ig.InstructorGuidePrepareOperation.open(run, ROOT, os.path.join(ROOT, SPEC))
    op.inspect(run)
    op.preview(run)
    op.report(run)
    return op, run


_SHARED = {}


# ============================ resolution ========================================================
@positive("resolves at lane authoring / produce_private / private (owner authoring)")
def _t_resolve():
    plan = pr.resolve(_request(), root=ROOT)["resolved_run_plan"]
    assert plan["lane"] == "authoring", plan["lane"]
    assert plan["target_surface"] == "private", plan["target_surface"]
    assert plan["authorization"] == "produce_private", plan["authorization"]
    assert plan["owner"] == "authoring", plan["owner"]
    kinds = [t["template_kind"] for t in plan["template_profiles"]]
    assert kinds == ["instructor_guide_profile"], kinds
    assert plan["runbook"]["ref"] == "runbook:polish:polish_instructor_guide"


@negative("authorization raised above the runbook grant is refused")
def _t_auth_above():
    pr.resolve(_request(operation={"authorization": "promote_public"}), root=ROOT)


@negative("a PUBLIC target surface is refused (runbook mismatch)")
def _t_public_surface():
    pr.resolve(_request(operation={"target_surface": "public"}), root=ROOT)


@negative("an LMS target surface is refused (lms is permitted to NO lane)")
def _t_lms_surface():
    pr.resolve(_request(operation={"target_surface": "lms"}), root=ROOT)


@negative("owner that does not equal lane is refused")
def _t_owner_mismatch():
    pr.resolve(_request(operation={"owner": "none"}), root=ROOT)


@negative("a lane-less operation is refused for this OWNER-SCOPED runbook")
def _t_lane_less():
    pr.resolve(_request(operation={"lane": "none", "owner": "none"}), root=ROOT)


# ============================ the full vertical =================================================
@positive("full open -> inspect -> prepare -> report over the synthetic corpus")
def _t_full():
    op, run = _prepared("full")
    _SHARED["op"], _SHARED["run"] = op, run
    for name in (ig.GUIDE_RECORD, ig.PROJECTION_RECORD, ig.GUIDE_MARKDOWN, ig.RENDER_EVIDENCE,
                 wb.WORKSPACE, wb.LEDGER, wb.BASELINE, wb.CHECK_RESULT_TRACE, wb.HUMAN_DECISION_TRACE,
                 wb.RUN_REPORT, wb.SESSION_LOG):
        assert os.path.exists(wb.sp(run, name)), "missing durable record: %s" % name


@positive("the run report carries exactly the six separated sections")
def _t_report_sections():
    text = wb.read_text(wb.sp(_SHARED["run"], wb.RUN_REPORT))
    for section in wb.REPORT_SECTIONS:
        assert ("## %s" % section) in text, "missing section: %s" % section
    assert text.count("## ") == len(wb.REPORT_SECTIONS), "unexpected extra sections"


@positive("the Gates section is DERIVED from the written check-result trace, not restated")
def _t_gates_derived():
    trace = wb.load_yaml(wb.sp(_SHARED["run"], wb.CHECK_RESULT_TRACE))
    text = wb.read_text(wb.sp(_SHARED["run"], wb.RUN_REPORT))
    gates = text.split("## Gates", 1)[1].split("## Human-reserved", 1)[0]
    for entry in trace["trace"]:
        assert entry["check_id"] in gates, "check %s absent from Gates" % entry["check_id"]
        assert entry["gate_status"] in gates, "status for %s absent from Gates" % entry["check_id"]
        assert entry["gate_status"] in wb.AUTOMATED_GATE, "automation claimed %s" % entry["gate_status"]


@positive("every runbook-required check was INVOKED and its real verdict traced")
def _t_checks_invoked():
    trace = wb.load_yaml(wb.sp(_SHARED["run"], wb.CHECK_RESULT_TRACE))
    ids = {e["check_id"] for e in trace["trace"]}
    for cid in (ig.PROFILE_CHECK_ID, ig.SELECTION_CHECK_ID, ig.PROJECTION_CHECK_ID, ig.OUTPUT_CHECK_ID):
        assert cid in ids, "check not traced: %s" % cid
    for e in trace["trace"]:
        assert e["gate_status"] == "passed_automated", "%s: %s — %s" % (e["check_id"], e["gate_status"], e["note"])


@positive("the produced guide passes the produced-guide attribution check (record AND render)")
def _t_output_check():
    run = _SHARED["run"]
    errs = igout.validate(wb.sp(run, ig.GUIDE_RECORD), markdown_path=wb.sp(run, ig.GUIDE_MARKDOWN))
    assert not errs, errs


@positive("the three UNSELECTED meeting-scope controls each leave their role unsatisfied and ask a question")
def _t_unselected():
    guide = wb.load_yaml(wb.sp(_SHARED["run"], ig.GUIDE_RECORD))
    unsat = {r["role_id"]: r for r in guide["roles"] if r["status"] == "unsatisfied_unselected"}
    for role_id in ("meeting_objective", "named_confusion", "scope_boundary"):
        assert role_id in unsat, "required role %s was not reported unsatisfied" % role_id
        assert not unsat[role_id].get("claims"), "%s was filled despite an unselected control" % role_id
        assert unsat[role_id].get("status_reason"), "%s gives no reason" % role_id
    controls = {q["control_ref"] for q in guide["open_questions"]}
    assert controls == {"meeting_emphasis", "named_confusion", "scope_boundary"}, controls
    for q in guide["open_questions"]:
        assert q["status"] == "open", "a targeted question was not left open: %s" % q["question_id"]


@positive("a drafted claim stands BESIDE an open question and satisfies nothing")
def _t_drafts_beside():
    guide = wb.load_yaml(wb.sp(_SHARED["run"], ig.GUIDE_RECORD))
    drafted = [c for r in guide["roles"] for c in (r.get("claims") or [])
               if c.get("register") == "guide_suggestion"]
    assert drafted, "no drafted support was produced for a meeting with three unselected controls"
    beside = [c for c in drafted if c.get("stands_beside_question")]
    assert beside, "no drafted claim names the open question it stands beside"
    open_ids = {q["question_id"] for q in guide["open_questions"]}
    for c in beside:
        assert c["stands_beside_question"] in open_ids, c["stands_beside_question"]
    maths = [c for c in drafted if c.get("unverified")]
    assert maths, "no drafted mathematical claim carries the per-claim unverified mark"


@positive("the section-variable slots are all present and all EMPTY")
def _t_slots():
    guide = wb.load_yaml(wb.sp(_SHARED["run"], ig.GUIDE_RECORD))
    profile = wb.load_yaml(os.path.join(ROOT, "template_profiles", "instructor_guide.compact_meeting_notes.yml"))
    declared = set(profile["section_variable_slots"]["slot_ids"])
    role = next(r for r in guide["roles"] if r["role_id"] == "section_variables")
    got = {s["slot_id"] for s in role["slots"]}
    assert got == declared, "slot set differs from the profile: %s" % (got ^ declared)
    for s in role["slots"]:
        assert not str(s.get("value") or "").strip(), "slot %s is filled" % s["slot_id"]


@positive("the conditional calendar-irregularity role is absent WITH a reason when no irregularity exists")
def _t_irregularity():
    guide = wb.load_yaml(wb.sp(_SHARED["run"], ig.GUIDE_RECORD))
    role = next(r for r in guide["roles"] if r["role_id"] == "calendar_irregularity")
    assert role["status"] == "not_applicable", role["status"]
    assert role.get("status_reason"), "absence of a conditional role must state why"


@positive("the sealed-syllabus conflict is DISCLOSED and resolved in neither direction")
def _t_disclosure():
    guide = wb.load_yaml(wb.sp(_SHARED["run"], ig.GUIDE_RECORD))
    assert guide["disclosures"], "the recorded site_role conflict was not disclosed"
    d = guide["disclosures"][0]
    assert d.get("direction") and d.get("source_position"), d
    assert d.get("conflict_status") == "unresolved", d.get("conflict_status")
    for role in guide["roles"]:
        for c in (role.get("claims") or []):
            if c.get("control_ref") == "site_role":
                assert c["register"] == "selected", "a direction was carried as %s, not selected" % c["register"]


# ============================ the closed projection =============================================
@positive("the trusted selective reader returns exactly the closed nine-field set")
def _t_projection_closed():
    rec = wb.load_yaml(wb.sp(_SHARED["run"], ig.PROJECTION_RECORD))
    for p in rec["projected"]:
        assert set(p) == set(apx.PROJECTED), sorted(set(p) ^ set(apx.PROJECTED))
        assert p["declared_minutes"] == apx.ABSENT and p["declared_band"] == apx.ABSENT, p
    assert not igproj.validate(wb.sp(_SHARED["run"], ig.PROJECTION_RECORD))


@positive("POISON-FIELD containment and GUARD LIVENESS hold (the required negative test)")
def _t_poison():
    errs = apx.self_test()
    assert not errs, errs


@positive("the record-level projection checker rejects every bad fixture for the RIGHT reason")
def _t_projection_fixtures():
    errs = igproj.self_test()
    assert not errs, errs


@positive("the produced-guide checker rejects every bad fixture for the RIGHT reason")
def _t_output_fixtures():
    errs = igout.self_test()
    assert not errs, errs


@negative("a manifest whose projected value is non-scalar is refused, never flattened")
def _t_nonscalar():
    apx.project(os.path.join(ROOT, "examples", "instructor_guide_projection_fixtures",
                             "manifest_nonscalar.bad.yml"), "bank/manifests/x.yml")


# ============================ PREPARE-ONLY ======================================================
@positive("the driver reaches past the runtime into NO engine primitive")
def _t_no_bypass():
    problems = wb.driver_bypass_problems(os.path.join(ROOT, "scripts", "polish_instructor_guide.py"))
    assert not problems, problems


@negative("approve is refused")
def _t_approve():
    _SHARED["op"].approve(_SHARED["run"], decision_maker="Matt Hester", response="yes")


@negative("apply is refused")
def _t_apply():
    _SHARED["op"].apply(_SHARED["run"])


@negative("rollback is refused")
def _t_rollback():
    _SHARED["op"].rollback(_SHARED["run"])


@positive("no change batch and no write-authorization grant exist anywhere in the run")
def _t_no_batch():
    run = _SHARED["run"]
    assert not os.path.exists(wb.sp(run, wb.CHANGE_BATCH)), "a change batch was assembled"
    for dirpath, _dn, filenames in os.walk(run):
        for fn in filenames:
            assert "write_authorization" not in fn, "a write-authorization record exists: %s" % fn


def _spec_with(**extra):
    spec = copy.deepcopy(wb.load_yaml(os.path.join(ROOT, SPEC)))
    spec.update(extra)
    path = os.path.join(_run_dir("badspec"), "spec.yml")
    wb.dump_yaml(spec, path)
    return path


@negative("a spec carrying writable_scope is REFUSED, not ignored")
def _t_spec_writable():
    ig.validate_spec(_spec_with(writable_scope=["notes/*.qmd"]), ROOT)


@negative("a spec carrying write_authorization_ref is REFUSED")
def _t_spec_grant():
    ig.validate_spec(_spec_with(write_authorization_ref="grant.yml"), ROOT)


@negative("a spec carrying private_content_grants is REFUSED")
def _t_spec_private_grant():
    ig.validate_spec(_spec_with(private_content_grants=[{"material_ref": "bank/"}]), ROOT)


@negative("a spec carrying a proof_id is REFUSED (this vertical adds no fourth proof)")
def _t_spec_proof():
    ig.validate_spec(_spec_with(proof_id="ap_polish_proof_2"), ROOT)


@negative("an authorization ceiling above produce_private is REFUSED")
def _t_spec_ceiling():
    spec = copy.deepcopy(wb.load_yaml(os.path.join(ROOT, SPEC)))
    spec["operation"]["authorization_ceiling"] = "promote_public"
    path = os.path.join(_run_dir("badspec2"), "spec.yml")
    wb.dump_yaml(spec, path)
    ig.validate_spec(path, ROOT)


@positive("this vertical carries no proof identity at all")
def _t_proof_neutral():
    assert ig.InstructorGuidePrepareOperation.proof_id is None
    runbook = wb.load_yaml(os.path.join(ROOT, "runbooks", "polish", "polish_instructor_guide.yml"))
    assert "proof_pilot" not in runbook, "the runbook carries a proof_pilot"


# ============================ zero-write ========================================================
@positive("ZERO-WRITE: both synthetic artifact roots are byte-identical before and after a full run")
def _t_zero_write():
    before = {"public": _hash_tree(PUBLIC), "private": _hash_tree(PRIVATE)}
    _prepared("zerowrite")
    after = {"public": _hash_tree(PUBLIC), "private": _hash_tree(PRIVATE)}
    assert before == after, "a declared artifact root CHANGED during a Prepare-only run"


@negative("a source artifact that CHANGES mid-run fails the run closed")
def _t_source_moved():
    op, _run = _prepared("moved")
    before = op.source_hashes()
    before["public"]["notes/week04-synthetic-comparisons.qmd"] = "0" * 64   # simulate a moved source
    op._assert_sources_untouched(before, "negative-test")


@negative("a source artifact that VANISHES mid-run fails the run closed")
def _t_source_vanished():
    op, _run = _prepared("vanished")
    before = op.source_hashes()
    before["private"]["a_file_that_is_no_longer_there.txt"] = "0" * 64
    op._assert_sources_untouched(before, "negative-test")


@positive("the git HEAD of a version-controlled root is observed read-only, and a non-repo root says so")
def _t_git():
    report = _SHARED["op"].git_report()
    assert "private_root_is_version_controlled" in report
    assert report["private_root_is_version_controlled"] is False, report


# ============================ the render ========================================================
@positive("the review render measures page extent and REPORTS it as evidence, gating nothing")
def _t_extent():
    ev = wb.load_yaml(wb.sp(_SHARED["run"], ig.RENDER_EVIDENCE))
    assert ev["rendered"] is True
    assert isinstance(ev["measured_pages"], int) and ev["measured_pages"] >= 1, ev
    assert ev["posture"] == "evidence_only", ev["posture"]
    assert ev["target_is_a_preference_not_a_validity_ceiling"] is True, ev
    ledger = wb.load_yaml(wb.sp(_SHARED["run"], wb.LEDGER))
    for f in ledger["findings"]:
        blob = (f.get("evidence") or "").lower()
        assert "page" not in blob or "extent" not in blob, "a finding was raised for rendered extent: %s" % f["finding_id"]


@negative("a missing PDF toolchain FAILS the render rather than skip-passing")
def _t_toolchain_required():
    saved = igr.TOOLCHAIN_OK
    try:
        igr.TOOLCHAIN_OK = False
        igr.render_review_pdf({"meeting": {}, "roles": [], "register_legend": []}, _run_dir("notoolchain"))
    finally:
        igr.TOOLCHAIN_OK = saved


@positive("importing the render modules probes no PDF program (CURR-HARNESS-V1-AUDIT-FIX-001): with "
          "CURRICULUM_AGENT_V3_PDFTOTEXT naming no program that runs and a pdflatex on PATH, _pdf_render and "
          "_ig_render import cleanly, and the misnamed program is REFUSED (PdfProgramError, never folded into "
          "False) only when the toolchain is asked about")
def _t_toolchain_probe_is_lazy():
    # Until this mission `_pdf_render.TOOLCHAIN_OK` was computed AT IMPORT, so this exact environment killed every
    # importer (assessment_production_cli.py, polish_cli.py, even `--help`) with a traceback. The child runs in a
    # fresh interpreter so this process's cached probe cannot answer for it. The pdflatex stub is never started:
    # the probe only asks PATH whether one is there, and it must be there for the pdftotext probe to be reached.
    import subprocess
    work = _run_dir("lazy-toolchain")
    stub_dir = os.path.join(work, "bin")
    os.makedirs(stub_dir, exist_ok=True)
    stub = os.path.join(stub_dir, "pdflatex.cmd" if os.name == "nt" else "pdflatex")
    with open(stub, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("exit 1\n")
    if os.name != "nt":
        os.chmod(stub, 0o755)
    child = ("import sys\n"
             "sys.path.insert(0, %r)\n"
             "import _pdf_programs, _pdf_render, _ig_render\n"
             "print('IMPORTED')\n"
             "for mod in (_pdf_render, _ig_render):\n"
             "    try:\n"
             "        mod.TOOLCHAIN_OK\n"
             "        print('ANSWERED %%s' %% mod.__name__)\n"
             "    except _pdf_programs.PdfProgramError as exc:\n"
             "        print('REFUSED %%s %%s' %% (mod.__name__, 'CURRICULUM_AGENT_V3_PDFTOTEXT' in str(exc)))\n"
             % os.path.dirname(os.path.abspath(__file__)))
    env = dict(os.environ)
    env["CURRICULUM_AGENT_V3_PDFTOTEXT"] = os.path.join(work, "no-such-pdftotext.exe")
    env["PATH"] = stub_dir + os.pathsep + env.get("PATH", "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run([sys.executable, "-B", "-c", child], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, cwd=work, timeout=300)
    out = proc.stdout or ""
    assert proc.returncode == 0 and "IMPORTED" in out, \
        "importing the render modules failed (exit %s): %s" % (proc.returncode, (proc.stderr or out)[-600:])
    for name in ("_pdf_render", "_ig_render"):
        assert ("REFUSED %s True" % name) in out, \
            "%s.TOOLCHAIN_OK did not refuse the misnamed pdftotext by name at call time: %r" % (name, out)


# ============================ activation ========================================================
@negative("a STALE-VERSION signature binds nothing")
def _t_stale_version():
    run = _run_dir("stale")
    op = ig.InstructorGuidePrepareOperation.open(run, ROOT, os.path.join(ROOT, SPEC))
    scs, plan, profile, tp = wb.resolve_plan(run, ROOT, op.spec["resolver_selection_request"],
                                             persist=False, template_kind=ig.TEMPLATE_KIND)
    moved = copy.deepcopy(profile)
    moved["version"] = "9.9.9"
    op._verify_activation(moved, tp)


@negative("a profile that is not ACTIVE grounds nothing")
def _t_not_active():
    run = _run_dir("proposed")
    op = ig.InstructorGuidePrepareOperation.open(run, ROOT, os.path.join(ROOT, SPEC))
    scs, plan, profile, tp = wb.resolve_plan(run, ROOT, op.spec["resolver_selection_request"],
                                             persist=False, template_kind=ig.TEMPLATE_KIND)
    proposed = copy.deepcopy(profile)
    proposed["lifecycle"] = "proposed"
    op._verify_activation(proposed, tp)


@positive("the activation binding is verified from BOTH ends and names its human signer")
def _t_activation():
    act = _SHARED["op"].activation
    assert act["profile_ref"] == PROFILE_ID, act
    assert act["decision_maker"], "the activation records no human decision_maker"
    assert "two-way" in act["binding"], act["binding"]


# ============================ the WEEKLY PACKET vertical ========================================
def _prepared_week(name, spec_path=None):
    run = _run_dir(name)
    op = ig.InstructorGuidePrepareOperation.open(run, ROOT, spec_path or os.path.join(ROOT, WSPEC))
    op.inspect(run)
    op.preview(run)
    op.report(run)
    return op, run


@positive("WEEK: full open -> inspect -> prepare -> report over the synthetic week corpus")
def _t_week_full():
    op, run = _prepared_week("week_full")
    _SHARED["wop"], _SHARED["wrun"] = op, run
    _SHARED["wguide"] = wb.load_yaml(wb.sp(run, ig.GUIDE_RECORD))
    assert _SHARED["wguide"]["granularity"] == "one_week", _SHARED["wguide"]["granularity"]
    assert _SHARED["wguide"]["profile_ref"] == WPROFILE_ID, _SHARED["wguide"]["profile_ref"]


@positive("WEEK: the produced packet passes the produced-guide check at body_marks `none` (record AND render)")
def _t_week_output_check():
    run = _SHARED["wrun"]
    errs = igout.validate(wb.sp(run, ig.GUIDE_RECORD), markdown_path=wb.sp(run, ig.GUIDE_MARKDOWN))
    assert not errs, errs


@positive("WEEK: attribution stays TOTAL and EXCLUSIVE in the record even though nothing prints a mark")
def _t_week_attribution_recorded():
    guide = _SHARED["wguide"]
    claims = [c for r in guide["roles"] for c in (r.get("claims") or [])]
    assert claims, "the packet carries no atomic claims"
    for c in claims:
        reg = c.get("register")
        assert reg in ("derived", "selected", "guide_suggestion", "common", "section_variable"), c
        assert not isinstance(reg, (list, tuple)), c
    assert len(guide["register_legend"]) == 5, guide["register_legend"]


@positive("WEEK: the rendered packet prints NO register mark, NO display label, and NO legend")
def _t_week_unmarked_render():
    text = wb.read_text(wb.sp(_SHARED["wrun"], ig.GUIDE_MARKDOWN))
    for reg in _SHARED["wguide"]["register_legend"]:
        assert ("[%s]" % reg["compact_label"]) not in text, reg["compact_label"]
        assert reg["display_label"].lower() not in text.lower(), reg["display_label"]


@positive("WEEK: every drafted MATHEMATICAL claim carries a point-of-use cue where it is read")
def _t_week_cue():
    guide, run = _SHARED["wguide"], _SHARED["wrun"]
    lines = wb.read_text(wb.sp(run, ig.GUIDE_MARKDOWN)).splitlines()
    maths = [c for r in guide["roles"] for c in (r.get("claims") or [])
             if c.get("unverified") and c.get("presentation") != "record_only"]
    assert maths, "no drafted mathematical claim was produced for a week with three meetings"
    for c in maths:
        cue = " ".join(str(c.get("point_of_use_cue") or "").split())
        assert cue, "drafted mathematical claim %s carries no cue" % c["claim_id"]
        probe = " ".join(str(c["text"]).split())[:48]
        hosts = [i for i, ln in enumerate(lines) if probe in ln]
        assert hosts, "claim %s does not appear in the render" % c["claim_id"]
        assert cue in "\n".join(lines[hosts[0]:hosts[0] + 5]), c["claim_id"]


@positive("WEEK: a `record_only` claim is kept, checked, and NEVER printed")
def _t_week_record_only():
    guide, run = _SHARED["wguide"], _SHARED["wrun"]
    text = wb.read_text(wb.sp(run, ig.GUIDE_MARKDOWN))
    hidden = [c for r in guide["roles"] for c in (r.get("claims") or [])
              if c.get("presentation") == "record_only"]
    assert hidden, "nothing was relocated; the absent projected fields should be record_only"
    for c in hidden:
        assert c.get("register"), "a record_only claim lost its register"
        assert " ".join(str(c["text"]).split())[:48] not in text, c["claim_id"]


@positive("WEEK: one teaching page per SCHEDULED meeting, and every required meeting role on each")
def _t_week_pages():
    guide = _SHARED["wguide"]
    scopes = [s["scope_id"] for s in guide["meeting_scopes"]]
    assert scopes == ["monday", "wednesday", "friday"], scopes
    for sid in scopes:
        roles = {r["role_id"] for r in guide["roles"] if r.get("scope") == sid}
        for required in ("meeting_teaching_goal", "meeting_lesson_arc", "meeting_anchor_example",
                         "meeting_scope_line", "meeting_misconception", "meeting_fallback_example",
                         "instructor_notes_space"):
            assert required in roles, "meeting %s has no %s" % (sid, required)
    notes = [r for r in guide["roles"] if r["role_id"] == "instructor_notes_space"]
    assert len(notes) == len(scopes) and all(r.get("notes_space") for r in notes), notes


@positive("WEEK: an anchor example is DERIVED from the page and names it; the CHOICE of section is drafted")
def _t_week_anchor():
    guide = _SHARED["wguide"]
    anchors = [r for r in guide["roles"] if r["role_id"] == "meeting_anchor_example"]
    assert anchors, "no anchor example role"
    for r in anchors:
        regs = {c["register"] for c in r["claims"]}
        assert "derived" in regs, "an anchor carries no derived material from the page"
        assert "guide_suggestion" in regs, "the CHOICE of anchor section must be drafted, never derived"
        for c in r["claims"]:
            if c["register"] == "derived":
                assert c.get("source_ref"), "a derived anchor claim names no source"
    tables = [c for r in anchors for c in r["claims"] if c.get("display_table")]
    assert tables, "the corpus carries a table and no anchor reproduced it"


@positive("WEEK: a COMPRESSED week emits fewer teaching pages and records WHY, never a modal-week template")
def _t_week_compressed():
    spec = copy.deepcopy(wb.load_yaml(os.path.join(ROOT, WSPEC)))
    spec["meeting"]["week"] = 3
    spec["meeting"]["week_theme"] = "Synthetic summaries"
    spec["operation_id"] = "ig_prepare_synthetic_week03_weekly"
    spec["assessment_projection"]["manifests"] = []
    # The operation records its spec by a path RELATIVE to its root, and the activation check it runs binds
    # the signed selection record by a path relative to ITS module ROOT, so a mutated spec must lie under the
    # root the kernel and its checks were loaded from. It lies under the world's MIRROR of the checkout (an
    # independent copy of the committed inputs), and the kernel is imported FROM the mirror for this one
    # case (the real code, byte for byte, with the mirror as its ROOT); the run directory stays in the world.
    mirror = WORLD.mirror()
    spec_dir = os.path.join(mirror, "_state", "polish", "_validation", "instructor_guide", "week_compressed_spec")
    os.makedirs(spec_dir, exist_ok=True)
    path = os.path.join(spec_dir, "spec.yml")
    wb.dump_yaml(spec, path)
    run = _run_dir("week_compressed")
    with WORLD.modules("polish_instructor_guide") as (mig,):
        op = mig.InstructorGuidePrepareOperation.open(run, mirror, path)
        guide = op.inspect(run)
    scopes = [s["scope_id"] for s in guide["meeting_scopes"]]
    assert scopes == ["wednesday", "friday"], scopes
    dropped = {d["scope_id"]: d["reason"] for d in guide["dropped_meeting_scopes"]}
    assert "monday" in dropped and dropped["monday"], dropped
    assert not [r for r in guide["roles"] if r.get("scope") == "monday"], "a dropped meeting still got a page"
    irr = next(r for r in guide["roles"] if r["role_id"] == "calendar_irregularity")
    assert irr["status"] == "satisfied", "the dropped meeting was not reported as an irregularity"
    assert len(guide["open_questions"]) == 6, len(guide["open_questions"])


@positive("WEEK: every meeting-scope control raises ONE open question PER MEETING, and all stay open")
def _t_week_questions():
    guide = _SHARED["wguide"]
    got = {(q["control_ref"], q["meeting_scope"]) for q in guide["open_questions"]}
    want = {(c, s) for c in ("meeting_emphasis", "named_confusion", "scope_boundary")
            for s in ("monday", "wednesday", "friday")}
    assert got == want, sorted(got ^ want)
    for q in guide["open_questions"]:
        assert q["status"] == "open", q["question_id"]
    drafted = [c for r in guide["roles"] for c in (r.get("claims") or [])
               if c.get("stands_beside_question")]
    ids = {q["question_id"] for q in guide["open_questions"]}
    for c in drafted:
        assert c["register"] == "guide_suggestion", c["claim_id"]
        assert c["stands_beside_question"] in ids, c["stands_beside_question"]


@positive("WEEK: a drafted teaching goal does not CLOSE the question it stands beside")
def _t_week_draft_closes_nothing():
    ledger = wb.load_yaml(wb.sp(_SHARED["wrun"], wb.LEDGER))
    ig_findings = [f for f in ledger["findings"] if "instructor_guide" in f["finding_id"]]
    scoped = [f for f in ig_findings if any(k in f["finding_id"]
                                            for k in ("meeting_emphasis", "named_confusion", "scope_boundary"))]
    assert len(scoped) == 9, [f["finding_id"] for f in scoped]
    for f in scoped:
        # `awaiting_human` is the ledger's own word for a question that has been ASKED and not answered. What
        # matters is that no drafted claim moved a finding to a closed disposition.
        assert f["disposition"] in ("open", "awaiting_human"), "%s is %s" % (f["finding_id"], f["disposition"])
        assert f.get("active_question_ref"), "%s carries no open question" % f["finding_id"]


@positive("WEEK: the record carries NO section, NO weekday, NO slot, and NO derived date")
def _t_week_section_neutral_record():
    m = _SHARED["wguide"]["meeting"]
    for absent in ("section", "weekday", "slot", "date"):
        assert not m.get(absent), "a section-neutral week record carries %s=%r" % (absent, m.get(absent))


@negative("WEEK: a packet that would PRINT a section fact fails the run CLOSED")
def _t_week_section_leak():
    op = _SHARED["wop"]
    guide = copy.deepcopy(_SHARED["wguide"])
    guide["roles"][0]["claims"][0]["text"] = ("Section 01 meets in room ED 214 at 09:00 AM; office hours "
                                              "follow.")
    op._assert_section_neutral(guide)


@negative("WEEK: a packet naming a person fails the run CLOSED even when the lexicon is clean")
def _t_week_person_leak():
    op = _SHARED["wop"]
    guide = copy.deepcopy(_SHARED["wguide"])
    guide["roles"][0]["claims"][0]["text"] = "Prepared by Matt Hester for whoever teaches this week."
    op._assert_section_neutral(guide)


@negative("WEEK: a DERIVED meeting date on a week record fails the run CLOSED")
def _t_week_derived_date():
    guide = copy.deepcopy(_SHARED["wguide"])
    guide["meeting"]["date"] = "2026-09-16"
    ig.InstructorGuidePrepareOperation._assert_no_derived_date(guide)


@negative("WEEK: holding a disclosure off the page while PRINTING a claim it is about fails CLOSED")
def _t_week_disclosure_suppressed():
    guide = copy.deepcopy(_SHARED["wguide"])
    guide["disclosures"] = [{"disclosure_id": "d", "control_ref": "site_role", "presentation": "record_only"}]
    guide["roles"][0]["claims"][0]["control_ref"] = "site_role"
    guide["roles"][0]["claims"][0]["presentation"] = "body"
    ig.InstructorGuidePrepareOperation._assert_disclosure_owed_is_disclosed(guide)


@positive("WEEK: the packet carries NO `common` claim, so no general course policy reached the page")
def _t_week_no_policy():
    regs = [c["register"] for r in _SHARED["wguide"]["roles"] for c in (r.get("claims") or [])]
    assert "common" not in regs, "a sealed-syllabus policy claim reached the weekly packet"


@positive("WEEK: the run report names what was REMOVED, the attribution counts, and the AP references")
def _t_week_report():
    text = wb.read_text(wb.sp(_SHARED["wrun"], wb.RUN_REPORT))
    for section in wb.REPORT_SECTIONS:
        assert ("## %s" % section) in text, section
    assert text.count("## ") == len(wb.REPORT_SECTIONS), "unexpected extra sections"
    for probe in ("What was REMOVED from the ordinary output", "Attribution retained internally",
                  "AP references used", "Handbook entries that need a later human read",
                  "guard:section_neutrality"):
        assert probe in text, "the report does not carry %r" % probe


@positive("WEEK: ZERO-WRITE — the synthetic week roots are byte-identical before and after a full run")
def _t_week_zero_write():
    before = {"public": _hash_tree(WPUBLIC), "private": _hash_tree(WPRIVATE)}
    _prepared_week("week_zerowrite")
    after = {"public": _hash_tree(WPUBLIC), "private": _hash_tree(WPRIVATE)}
    assert before == after, "a declared artifact root CHANGED during a Prepare-only week run"


@positive("WEEK: the projection stays CLOSED at nine fields and the poison-field negative still holds")
def _t_week_projection():
    rec = wb.load_yaml(wb.sp(_SHARED["wrun"], ig.PROJECTION_RECORD))
    for p in rec["projected"]:
        assert set(p) == set(apx.PROJECTED), sorted(set(p) ^ set(apx.PROJECTED))
    assert not igproj.validate(wb.sp(_SHARED["wrun"], ig.PROJECTION_RECORD))
    assert not apx.self_test()


@positive("WEEK: a slot-less artifact reaches its meeting only through the calendar's own rhythm sentence")
def _t_week_unslotted_artifact():
    guide = _SHARED["wguide"]
    friday = [r for r in guide["roles"]
              if r.get("scope") == "friday" and r["role_id"] == "meeting_assessment_reference"]
    assert friday and friday[0]["status"] == "satisfied", friday
    assert any("quiz" in c["text"] for c in friday[0]["claims"]), friday[0]["claims"]
    rec = wb.load_yaml(wb.sp(_SHARED["wrun"], ig.PROJECTION_RECORD))
    quiz = next(p for p in rec["projected"] if p["assessment_type"] == "quiz")
    assert quiz["slot"] == apx.ABSENT, "the fixture quiz declares a slot, so the second route is untested"


@negative("WEEK: PREPARE-ONLY holds for the week vertical too — apply is refused")
def _t_week_apply_refused():
    _SHARED["wop"].apply(_SHARED["wrun"])


# ============================ the REAL course roots (live when present) =========================
def _real():
    spec_path = os.path.join(ROOT, "_state", "ig_f26_week04_wednesday",
                             "instructor_guide_prepare_operation.yml")
    if not os.path.exists(spec_path):
        return None
    spec = wb.load_yaml(spec_path)
    if not (os.path.isdir(spec["public_artifact_root"]) and os.path.isdir(spec["private_artifact_root"])):
        return None
    return spec_path, spec


_r = _real()
if _r is None:
    skipped("G31", "REAL course roots: zero-write over both source repositories",
            "the real Intro Statistics checkouts are not present on this machine (cold export); the "
            "synthetic zero-write proof above still runs, and this run asserts nothing about the real trees")
else:
    _spec_path, _spec = _r

    @positive("G31 REAL course roots: both source repositories are byte-identical before and after a full run")
    def _t_real_zero_write():
        pub, priv = _spec["public_artifact_root"], _spec["private_artifact_root"]
        before = {"public": _hash_tree(pub), "private": _hash_tree(priv)}
        run = _run_dir("real")
        op = ig.InstructorGuidePrepareOperation.open(run, ROOT, _spec_path)
        op.inspect(run)
        op.preview(run)
        op.report(run)
        after = {"public": _hash_tree(pub), "private": _hash_tree(priv)}
        assert before["public"] == after["public"], "the PUBLIC course repository changed during a Prepare"
        assert before["private"] == after["private"], "the PRIVATE course workspace changed during a Prepare"
        errs = igout.validate(wb.sp(run, ig.GUIDE_RECORD), markdown_path=wb.sp(run, ig.GUIDE_MARKDOWN))
        assert not errs, errs


def main():
    ok = sum(1 for _n, good, _d in RESULTS if good)
    print("validate_v3_instructor_guide (Instructor Guide PREPARE — focused self-tests)")
    for name, good, detail in RESULTS:
        print("  %s  %s%s" % ("PASS" if good else "FAIL", name, "" if good else "  <- %s" % detail))
    for case_id, name, reason in SKIPPED:
        print("  SKIPPED[%s]: %s — %s" % (case_id, name, reason))
    print("RESULT: %d/%d passed%s"
          % (ok, len(RESULTS), (", %d SKIPPED (not run, not passed)" % len(SKIPPED)) if SKIPPED else ""))
    print("VERDICT:", "OK" if ok == len(RESULTS) else "FAIL")
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    return 0 if ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
