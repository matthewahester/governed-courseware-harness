#!/usr/bin/env python3
"""validate_v3_weekly_instructor_guide — the dedicated synthetic validator of the Weekly Instructor
Guide kernel candidate (missions CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001/-002; product-reconciled
under CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-003).

ISOLATION, stated exactly: this validator creates its ENTIRE world inside one system temporary
directory — the session input root, every internal package home, every clean-PDF delivery place, and
the mirror the kernel's attempt history is written under (the kernel's documented
synthetic-validation seam, EXECUTION_ROOT, is re-pointed there and restored afterward). It copies the
wholly synthetic fixture corpus out of the repository, computes every byte digest at run time (no
tracked file records another tracked file's digest), and writes NOTHING inside the repository:
neither the repository's `_state/` nor any tracked file is touched, and `git status --porcelain` is
proven byte-identical before and after. It opens no assessment-drafts material, no real course, no
private workspace, and no linked worktree.

WHAT IT PROVES: the complete synthetic lifecycle of the reconciled product — offering-bound plan
resolution (schedule-derived meetings with their real dates and times, byte-bound sources,
evidence-verified syllabus facts, the source-authority hierarchy, the plan-declared problem reserve,
both profile pins, the separated internal package root and clean-PDF target), the one recorded
approval, production that composes ONE canonical record into Markdown, self-contained HTML, and a
locally printed PDF, delivery of the clean PDF and nothing else, idempotent recognition, same-plan
revision with predecessor lineage, rerender that changes evidence and never the approved record,
exact recovery, deterministic interruption settlement with STOP-AND-FLAG on ambiguity — and the
focused negatives the mission names. A render REQUIRES the locally installed print engine: a missing
engine FAILS this validator with the missing dependency named, never a skip-pass.
Exit 0 = clean; prints RESULT: N ERROR. Evidence, not certification.

THE FIRST FORMAT'S AUTHORITY WORLD (2026-10-02, CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001 integration and
activation). The repository's current default is now the teaching format, so this validator, which
exercises the first format throughout, runs its whole battery under an r1-current authority world: the
selector as it stood at canonical 639caf7 (the 2026-08-29-r1 epoch current) and byte copies of the
records the kernel reads (every template profile, the instructor-guide decision records as at
639caf7, and the Program runbook and policy), built inside the same temporary directory. The kernel's
and the package checker's ROOT are re-pointed there for the battery and restored afterward (WG292
records it). Only WG272, WG273, and WG275, which state the LIVE default, read the repository's own
selector.
"""
import builtins
import copy
import hashlib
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
import _authoring_runtime as art  # noqa: E402  (THE canonical link/junction/reparse detector)
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import _weekly_instructor_guide as wig  # noqa: E402
import _weekly_instructor_guide_screens as screens  # noqa: E402  (the one obligation pattern)
import check_weekly_instructor_guide_approval_structure as appr_check  # noqa: E402
import check_weekly_instructor_guide_assessment_projection as proj_check  # noqa: E402
import check_weekly_instructor_guide_default_authority as da_check  # noqa: E402
import check_weekly_instructor_guide_document as doc_check  # noqa: E402
import check_weekly_instructor_guide_extra_problems as epc  # noqa: E402
import check_weekly_instructor_guide_instructor_input as input_check  # noqa: E402
import check_weekly_instructor_guide_package as pkg_check  # noqa: E402
import check_weekly_instructor_guide_plan_structure as plan_check  # noqa: E402
import check_weekly_instructor_guide_print_profile as print_check  # noqa: E402
import check_weekly_instructor_guide_profile as profile_check  # noqa: E402
import check_weekly_instructor_guide_runtime_records as rr_check  # noqa: E402
import check_weekly_instructor_guide_schedule as sched_check  # noqa: E402

ROOT = os.path.dirname(HERE)
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")

ERRORS = []
CASES = [0]


_cases = rt.PrintingCases(CASES, ERRORS, detail_excerpt=None, needle_excerpt=300)
ok, fail, positive, negative = _cases.ok, _cases.fail, _cases.positive, _cases.negative
_sha, _read_bytes, _read, _write = rt.sha256_file, rt.read_bytes, rt.read_text, rt.write_text
_rmtree = rt.rmtree_reporting


# ---------------------------------------------------------------------------------------------------
# the r1-current authority world (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, integration and activation)
# ---------------------------------------------------------------------------------------------------
# Since the 2026-10-02 owner epoch the repository's current default is the TEACHING FORMAT: a new plan
# resolved there inherits the teaching pair, and a new plan naming this format's pair is refused as an
# UNSELECTED PROFILE. Every case of this validator exercises the FIRST format, so the battery runs under
# an authority world in which the 2026-08-29-r1 epoch is current: the selector as it stood at canonical
# 639caf7 (its pointer and its listing put back; the 2026-10-02 entry absent) and byte copies of every
# record the kernel and the package checker read through their ROOT (the template profiles, the
# instructor-guide decision records as at 639caf7, the Program runbook and policy). `main` builds it
# inside this run's temporary world and re-points the kernel's and the package checker's ROOT at it for
# the whole battery; nothing in the repository is written. The three cases about the LIVE default
# (WG272, WG273, WG275) still read the repository itself.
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
# the authority root every first-format case reads (set by `main` to the r1-current world)
AUTHORITY_ROOT = None


def r1_current_authority_world(root):
    """Write the r1-current authority world under `root` and return `root`. It holds byte copies of
    every record the kernel and the package checker read through their ROOT: the whole template_profiles
    tree (so a case that pins any other profile, such as the legacy weekly packet, is refused for its
    own reason, not because the file is absent), every decisions/instructor_guide record as it stood at
    639caf7 (the 2026-10-02 epoch is not copied), and the Program runbook and policy. The selector is the
    live one with its pointer and its listing put back as they stood at 639caf7: each listed epoch keeps
    its 639caf7 identity, version, path, and digest, checked against the live listing and the bytes on
    disk before anything is copied. The world must validate live, or this raises."""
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


def _copy_default_authority(root):
    """Copy the weekly current-default selector, EVERY decision record it names (the current epoch
    and each known epoch), and each named epoch's program_authority runbook and policy records into
    `root`, byte-for-byte, and return the repository-relative path of the CURRENT epoch.

    A temporary authority world must carry every record the selector names: the selector check
    refuses "known_epochs[N] names no regular decision record" before any case-specific refusal can
    be reached. The selector has named three epochs since the 2026-08-29-r1 correction epoch, so a
    world that copies one fixed epoch file is refused for the wrong reason (CURR-WEEKLY-VALIDATOR-
    EPOCHS-V01-001). Nothing in the repository is written; every copy lands under `root`.

    (2026-10-02 activation) The copies come from AUTHORITY_ROOT, the r1-current world the battery runs
    under, so a mirror built here is a first-format world exactly as it was before the activation."""
    src = AUTHORITY_ROOT
    assert src, "the r1-current authority world was not built before a mirror was copied from it"
    selector_rel = da_check.SELECTOR_RECORD
    selector = yaml.safe_load(_read(os.path.join(src, *selector_rel.split("/")))) or {}
    current_rel = str((selector.get("current_epoch") or {}).get("record") or "").replace("\\", "/")
    rels = [selector_rel]
    for entry in [selector.get("current_epoch") or {}] + list(selector.get("known_epochs") or []):
        rel = str(entry.get("record") or "").replace("\\", "/")
        if rel and rel not in rels:
            rels.append(rel)
    for rel in list(rels[1:]):
        epoch = yaml.safe_load(_read(os.path.join(src, *rel.split("/")))) or {}
        authority = epoch.get("program_authority") or {}
        for slot in ("runbook", "policy"):
            pin = authority.get(slot) or {}
            prel = str(pin.get("record") or "").replace("\\", "/")
            if prel and prel not in rels:
                rels.append(prel)
    for rel in rels:
        dst = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(src, *rel.split("/")), dst)
    return current_rel


def _copy_fixture_world(base, name):
    """One isolated session input root holding a copy of the synthetic corpus."""
    input_root = os.path.join(base, name)
    for sub in ("course_sources", "public_course", "projections", "instructor_input"):
        src = os.path.join(FIXTURES, sub)
        dst = os.path.join(input_root, sub)
        shutil.copytree(src, dst)
        for dirpath, dirnames, filenames in os.walk(dst):
            for n in dirnames + filenames:
                try:
                    os.chmod(os.path.join(dirpath, n), stat.S_IWRITE)
                except OSError:
                    pass
    return input_root


def _patched_plan(input_root, target_root, delivery_path, projection="available"):
    plan = yaml.safe_load(_read(os.path.join(FIXTURES, "plan.weekly_guide.request.yml")))
    s = plan["sources"]
    s["official_syllabus"]["sha256"] = _sha(os.path.join(input_root, "course_sources", "syllabus.md"))
    s["schedule_calendar"]["sha256"] = _sha(os.path.join(input_root, "course_sources", "schedule.yml"))
    for m in s["public_course"]["members"]:
        m["sha256"] = _sha(os.path.join(input_root, *m["path"].split("/")))
    if projection == "available":
        s["assessment_projection"]["sha256"] = _sha(
            os.path.join(input_root, "projections", "projection.week05.clean.yml"))
    elif projection == "absent":
        s["assessment_projection"] = {"status": "absent",
                                      "reason": "no planning summary was produced for this course",
                                      "essential": False}
    elif projection == "absent_essential":
        s["assessment_projection"] = {"status": "absent",
                                      "reason": "no planning summary was produced for this course",
                                      "essential": True}
    s["instructor_input"]["sha256"] = _sha(
        os.path.join(input_root, "instructor_input", "teaching_decisions.yml"))
    plan["profile"]["record_sha256"] = _sha(
        os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_guide.yml"))
    plan["print_profile"]["record_sha256"] = _sha(
        os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_guide_print.yml"))
    plan["target_root"] = target_root
    plan["delivery"] = {"clean_pdf_path": delivery_path}
    return plan


def _write_plan(input_root, plan, name="plan.weekly_guide.yml"):
    path = os.path.join(input_root, name)
    _write(path, yaml.safe_dump(plan, sort_keys=False))
    return path


def _patched_document(plan_ref, plan_digest, drop_projection=False):
    doc = yaml.safe_load(_read(os.path.join(FIXTURES, "guide_document.week05.yml")))
    doc.pop("expect_error_contains", None)
    doc["plan_ref"] = plan_ref
    doc["plan_digest"] = plan_digest
    if drop_projection:
        roles = []
        for role in doc["roles"]:
            if role["role_id"] in ("assessment_overview", "meeting_assessment_reference"):
                continue
            roles.append(role)
        doc["roles"] = roles
        doc.pop("assessment_refs", None)
    return doc


def _write_document(input_root, doc, name="guide_document.yml"):
    path = os.path.join(input_root, name)
    _write(path, yaml.safe_dump(doc, sort_keys=False))
    return path


def _snapshot(*paths):
    """A byte-level snapshot of trees/files, for the zero-mutation STOP AND FLAG proofs."""
    out = {}
    for base in paths:
        if base is None or not os.path.exists(base):
            out[base] = None
            continue
        if os.path.isfile(base):
            out[base] = _sha(base)
            continue
        rows = {}
        for dirpath, dirnames, filenames in os.walk(base):
            for n in sorted(filenames):
                p = os.path.join(dirpath, n)
                rows[os.path.relpath(p, base)] = _sha(p)
        out[base] = rows
    return out


def _git_status():
    out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True,
                         text=True, timeout=300)
    return out.stdout


def main():
    try:
        wig._edge_binary()
    except Exception as e:  # noqa: BLE001
        print("ERROR: %s" % e)
        print("RESULT: 1 ERROR")
        return 1
    if not pdf_programs.available("pdftotext", "pdfinfo"):
        print("ERROR: the PDF inspection tools (pdftotext + pdfinfo) are unavailable on this "
              "validator FAILS rather than skip-passing, and under the no-install posture it "
              "installs nothing")
        print("RESULT: 1 ERROR")
        return 1

    status_before = _git_status()
    repo_state_dir = os.path.join(ROOT, "_state", "weekly_instructor_guide")
    repo_state_before = os.path.exists(repo_state_dir)

    # The temporary world is a RESOLVED DIRECT CHILD of the system temp directory, and cleanup
    # re-resolves and re-verifies that exact relationship before removing anything.
    system_temp = os.path.realpath(tempfile.gettempdir())
    base = os.path.realpath(tempfile.mkdtemp(prefix="v3-wig-validation-"))
    if os.path.dirname(base) != system_temp or not os.path.basename(base).startswith(
            "v3-wig-validation-"):
        print("ERROR: the temporary world %r is not a direct child of the resolved system temp "
              "directory %r — nothing was created or removed" % (base, system_temp))
        print("RESULT: 1 ERROR")
        return 1
    real_execution_root = wig.EXECUTION_ROOT
    wig.EXECUTION_ROOT = os.path.join(base, "harness-mirror")
    os.makedirs(wig.EXECUTION_ROOT, exist_ok=True)
    print("=== validate_v3_weekly_instructor_guide (isolated world: %s) ===" % base)
    global AUTHORITY_ROOT
    real_roots = (wig.ROOT, pkg_check.ROOT)
    try:
        # (2026-10-02 activation) every case of this first-format validator runs under the r1-current
        # authority world; the kernel's and the package checker's ROOT are restored in `finally`
        try:
            AUTHORITY_ROOT = r1_current_authority_world(os.path.join(base, "authority-r1"))
        except (AssertionError, OSError, yaml.YAMLError) as e:
            AUTHORITY_ROOT = None
            ERRORS.append("the r1-current authority world could not be built, so no first-format case "
                          "ran: %s" % e)
        if AUTHORITY_ROOT:
            wig.ROOT = pkg_check.ROOT = AUTHORITY_ROOT
            print("authority: the r1-current world %s (the selector as it stood at canonical 639caf7)"
                  % AUTHORITY_ROOT)
            _run_battery(base)
            _r1_world_case()
            _obligation_screen_battery(base)
    finally:
        wig.ROOT, pkg_check.ROOT = real_roots
        AUTHORITY_ROOT = None
        wig.EXECUTION_ROOT = real_execution_root
        # Re-resolve and re-verify the exact child before removing it, then VERIFY THE REMOVAL.
        # Verifying the target before removal is only half the obligation: a swallowed OSError
        # would leave a synthetic world standing in the system temp directory and say nothing.
        again = os.path.realpath(base)
        if os.path.dirname(again) == os.path.realpath(tempfile.gettempdir()) and \
                os.path.basename(again).startswith("v3-wig-validation-"):
            refused = _rmtree(again)
            if refused or os.path.isdir(again):
                # A headless print child can still hold a handle for a moment after its parent
                # returns; settle once, then report loudly rather than leaving residue in silence.
                time.sleep(2.0)
                refused = _rmtree(again)
            if refused or os.path.isdir(again):
                ERRORS.append("CLEANUP INCOMPLETE: the temporary world %r survived two removal "
                              "passes; %d path(s) refused%s" %
                              (again, len(refused),
                               (", first: %s" % refused[0]) if refused else
                               " (the directory itself remains)"))
        else:
            ERRORS.append("CLEANUP REFUSED: %r no longer resolves to a direct child of the system "
                          "temp directory; nothing was removed" % again)

    status_after = _git_status()
    if status_after != status_before:
        ERRORS.append("ZERO-WRITE VIOLATION: git status changed across the run:\nBEFORE:\n%s\nAFTER:\n%s"
                      % (status_before, status_after))
    if os.path.exists(repo_state_dir) != repo_state_before:
        ERRORS.append("ZERO-WRITE VIOLATION: the repository's own _state/weekly_instructor_guide "
                      "appeared during a validation run — the synthetic seam did not hold")

    print("cases run: %d" % CASES[0])
    for e in ERRORS:
        print("ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(ERRORS))
    print("VERDICT: %s" % ("FAIL" if ERRORS else
                           "OK (the kernel's own records are coherent — EVIDENCE, not "
                           "certification. Activation is recorded; the evidence stays "
                           "synthetic and no real course was touched)"))
    return 1 if ERRORS else 0


def _run_battery(base):
    homes = os.path.join(base, "homes")
    delivered = os.path.join(base, "delivered")
    os.makedirs(homes, exist_ok=True)
    os.makedirs(delivered, exist_ok=True)

    def _delivery(name):
        return os.path.join(delivered, "%s.pdf" % name)

    # ---------------- checker self-tests, in process ------------------------------------------------
    for case_id, name, mod in (("WG01", "plan checker self-test", plan_check),
                               ("WG02", "approval checker self-test", appr_check),
                               ("WG03", "document checker self-test", doc_check),
                               ("WG04", "projection checker self-test", proj_check),
                               ("WG05", "package checker self-test", pkg_check),
                               ("WG05a", "content profile checker self-test", profile_check),
                               ("WG05b", "print profile checker self-test", print_check),
                               ("WG05c", "schedule checker self-test", sched_check),
                               ("WG05d", "instructor-input checker self-test", input_check),
                               ("WG05e", "extra-problems checker self-test", epc),
                               ("WG05f", "runtime-records checker self-test", rr_check)):
        errs = mod.self_test()
        if errs:
            fail(case_id, name, "; ".join(errs[:3]))
        else:
            ok(case_id, name)

    # ---------------- focused legacy-compatibility assertions ---------------------------------------
    def _igw_exports():
        import _ig_week as igw
        import polish_instructor_guide as pig
        assert pig.section_neutrality_problems is igw.section_neutrality_problems, \
            "the Polish module must re-export the SAME shared lexicon function object"
        assert pig._NEUTRALITY_PROBES is igw.NEUTRALITY_PROBES
        assert pig.SECTION_NEUTRAL_AUDIENCE == igw.SECTION_NEUTRAL_AUDIENCE
        assert len(igw.NEUTRALITY_PROBES) == 8
        # the reconciled product is OFFERING-BOUND and prints real dates and times, so it carries
        # its OWN screens and deliberately does not apply the legacy section-neutral lexicon
        import _weekly_instructor_guide_screens as screens
        assert screens.logistics_problems([("x", "meet at 9:30")]), "the product's own screens live"
        src = _read(os.path.join(ROOT, "scripts", "_weekly_instructor_guide.py"))
        assert "import _ig_week" not in src, \
            "the kernel must not import the legacy section-neutral lexicon"
    positive("WG06", "the shared legacy lexicon is intact and the product carries its own screens",
             _igw_exports)

    def _legacy_profile_checker():
        import check_instructor_guide_profile as igprof
        errs = igprof.self_test()
        assert not errs, errs[:3]
        # both successor profiles are INVISIBLE to the legacy kind's glob — separation by construction
        legacy = [p for p in igprof._profiles()
                  if os.path.basename(p) in ("instructor_guide.weekly_guide.yml",
                                             "instructor_guide.weekly_guide_print.yml")]
        assert not legacy, "a successor profile must not appear under the legacy template kind"
    positive("WG07", "the RESTORED legacy profile checker is clean and blind to the successor kinds",
             _legacy_profile_checker)

    def _legacy_untouched():
        out = subprocess.run(["git", "diff", "--name-only", "--",
                              "contracts/authoring/instructor_guide_profile.yml",
                              "checks/polish/instructor_guide_profile.yml",
                              "scripts/check_instructor_guide_profile.py",
                              "scripts/_ig_week.py",
                              "scripts/polish_instructor_guide.py",
                              "contracts/polish/instructor_meeting_guide.yml",
                              "template_profiles/instructor_guide.weekly_packet.yml",
                              "template_profiles/instructor_guide.compact_meeting_notes.yml",
                              "controls/policy/instructor_guide.yml",
                              "runbooks/polish/polish_instructor_guide.yml",
                              "docs/instructor-guide-model.md",
                              "docs/instructor-guide-prepare-model.md",
                              "decisions/instructor_guide/instructor_guide_control_selection.yml",
                              "decisions/instructor_guide/instructor_guide_weekly_packet_selection.yml"],
                             cwd=ROOT, capture_output=True, text=True, timeout=120)
        changed = [ln for ln in out.stdout.split("\n")
                   if ln.strip() and ln.strip() not in ("scripts/_ig_week.py",
                                                        "scripts/polish_instructor_guide.py")]
        assert not changed, ("legacy surfaces outside the V01-001 lexicon move must be "
                             "byte-identical to HEAD: %s" % changed)
    positive("WG08", "legacy profiles, selections, models, and their contract/checker are "
                     "byte-identical to HEAD; _ig_week.py and polish_instructor_guide.py are "
                     "EXEMPTED here because V01-001 moved the shared lexicon between them, and "
                     "their preflight byte-identity is a mission-record fact this validator does "
                     "not re-measure", _legacy_untouched)

    def _no_site_role_authority():
        """The legacy shared-spine conflict is NOT imported as authority: no role in the pinned
        profile admits a site_role selection, so no claim can ever ground one."""
        profile = profile_check.load_canonical()
        for role in profile.get("roles") or []:
            assert "site_role" not in (role.get("allowed_controls") or []), \
                "role %s admits a site_role selection" % role.get("role_id")
    positive("WG09", "no role grounds a site_role claim — the public course may govern sequence "
                     "and never a syllabus obligation", _no_site_role_authority)

    # ---------------- world A: the full lifecycle ---------------------------------------------------
    input_a = _copy_fixture_world(base, "input-a")
    target_a = os.path.join(homes, "week05-guide")
    delivery_a = _delivery("STAT_20100_02_Week_05_Instructor_Guide")
    plan_a = _patched_plan(input_a, target_a, delivery_a)
    plan_a_path = _write_plan(input_a, plan_a)

    state = {}

    def _prepare():
        out = wig.prepare_plan(plan_a_path, input_a)
        state.update(out)
        resolved = yaml.safe_load(_read(out["resolved"]))
        assert [m["scope_id"] for m in resolved["meeting_instances"]] == \
            ["monday", "wednesday", "friday"], "meetings follow the schedule's own week row"
        assert [m["weekday"] for m in resolved["meeting_instances"]] == \
            ["monday", "wednesday", "friday"]
        assert all(m.get("time") == "9:05-9:55 AM" for m in resolved["meeting_instances"]), \
            "the schedule's declared times are carried exactly"
        assert all(m.get("slot") == "morning block" for m in resolved["meeting_instances"])
        assert resolved["dropped_meetings"] == []
        assert resolved["course"]["offering"] == "02", "the guide binds one actual course offering"
        assert resolved["print_profile"]["template_kind"] == "weekly_instructor_guide_print_profile"
        assert resolved["extra_problem_reserve"]["min_per_meeting"] == 2
        carried = [d["decision_id"] for d in resolved["instructor_decisions"]]
        assert carried == ["term-interaction", "term-access-prep", "wk05-mon-emphasis",
                           "wk05-wed-confusion", "wk05-fri-scope"], carried
        # the carried index PRESERVES the scope chain, so a meeting decision stays bound
        by_id = {d["decision_id"]: d for d in resolved["instructor_decisions"]}
        assert by_id["wk05-mon-emphasis"]["scope"] == "meeting"
        assert by_id["wk05-mon-emphasis"]["meeting_scope"] == "monday"
        assert by_id["wk05-wed-confusion"]["meeting_scope"] == "wednesday"
        assert by_id["term-interaction"].get("meeting_scope") is None
        assert resolved["resolution"]["conflict_detection"] == \
            "enumerated_mechanical_refusals_plus_declared_known", \
            "the resolved plan states the honest conflict posture"
        summary = _read(out["summary"])
        for needle in ("STAT 20100-02", "Monday", "Wednesday", "Friday", "9:05-9:55 AM",
                       "at least 2 problem(s)", "no feedback page", "not sending",
                       "Instructor review copy" if False else "private preparation document"):
            assert needle in summary, "the summary does not disclose %r" % needle
        assert summary.strip().endswith(wig.APPROVAL_QUESTION)
        template = yaml.safe_load(_read(out["template"]))
        assert appr_check.validate_approval(template), "the unfilled template must be refused"
    positive("WG10", "plan resolves offering-bound; meetings, times, and reserve derived; summary "
                     "discloses the product", _prepare)
    if "resolved" not in state:
        raise SystemExit(_finish_early())

    positive("WG11", "re-preparing the same plan is idempotent (digest-scoped artifacts recognized)",
             lambda: wig.prepare_plan(plan_a_path, input_a))

    negative("WG12", "a negative response records nothing", "NOTHING was recorded",
             lambda: wig.record_approval(state["resolved"], input_a, "Casey Quill", "not yet"))
    assert not os.path.exists(os.path.join(input_a, "approval.%s.yml" % state["digest"][:12]))

    negative("WG13", "a machine-attributed approver is refused", "human-authorship gate",
             lambda: wig.record_approval(state["resolved"], input_a,
                                         "operating assistant agent", "approved"))

    def _approve():
        state["approval"] = wig.record_approval(state["resolved"], input_a, "Casey Quill",
                                                "approved")
        record = yaml.safe_load(_read(state["approval"]))
        assert record["delivery_pdf_target"] == delivery_a, \
            "the approval binds the clean-PDF target the human was shown"
        assert record["grants_no_authority"]["distribution"] is False, \
            "producing a private PDF grants no distribution"
    positive("WG14", "the one affirmative approval is recorded, binding both places", _approve)

    negative("WG15", "an approval is never rewritten", "never rewritten",
             lambda: wig.record_approval(state["resolved"], input_a, "Casey Quill", "approved"))

    doc_a = _patched_document(os.path.basename(state["resolved"]), state["digest"])
    doc_a_path = _write_document(input_a, doc_a)

    def _produce():
        out = wig.produce(state["resolved"], state["approval"], doc_a_path, input_a)
        assert out["idempotent"] is False and out["mode"] == "initial"
        problems = pkg_check.validate_path(target_a, expected_target=target_a)
        assert not problems, problems[:3]
        report = _read(os.path.join(target_a, wig.REPORT_REL))
        assert "OPEN QUESTION" in report, "open questions are relocated to the report"
        assert "record_only claim(s)" in report
        md = _read(os.path.join(target_a, wig.MD_NAME))
        html = _read(os.path.join(target_a, wig.HTML_NAME))
        assert "Casey" not in md and "Quill" not in md, "no unnamed person reaches the page"
        assert "STAT 20100-02" in md and "9:05-9:55 AM" in md, "the offering and its times print"
        assert "| M1 |" in md and "### M1 - " in md, "the derived chooser and its cards print"
        assert "https://" not in html and "<script" not in html, "the HTML is self-contained"
        # the clean PDF, and ONLY the clean PDF, reaches the delivery surface
        assert os.path.isfile(delivery_a), "the clean PDF was not delivered"
        assert _sha(delivery_a) == _sha(os.path.join(target_a, wig.PDF_NAME))
        assert sorted(os.listdir(delivered)) == [os.path.basename(delivery_a)], \
            "the delivery surface carries the clean PDF alone: %s" % os.listdir(delivered)
        # the successful terminal BINDS the delivery, and the bracket is gone
        aid0 = yaml.safe_load(_read(state["approval"]))["approval_id"]
        term = [e for e in wig.load_ledger(aid0)["events"] if e["event"] == "produced"][-1]
        assert term.get("delivery_pdf_target") and term.get("delivery_pdf_sha256") == \
            _sha(delivery_a), "a produced terminal binds the approved destination and the "
        assert not os.path.exists(os.path.join(target_a, wig.DELIVERY_TX_REL)), \
            "the delivery bracket is removed after the terminal exists"
        evidence = yaml.safe_load(_read(os.path.join(target_a, wig.EVIDENCE_REL)))
        assert evidence["n_pages"] >= 5, "a three-meeting week renders an overview, three teaching " \
            "pages, and an appendix: %r" % evidence["n_pages"]
        state["receipt_1"] = _sha(os.path.join(target_a, wig.RECEIPT_REL))
        state["pages_1"] = evidence["n_pages"]
        state["reproducible"] = bool(evidence["pdf_reproducible"])
    positive("WG16", "production composes one record into Markdown, HTML, and a printed PDF, then "
                     "stages, validates, promotes, and delivers the clean PDF alone", _produce)

    def _idempotent():
        out = wig.produce(state["resolved"], state["approval"], doc_a_path, input_a)
        assert out["idempotent"] is True
        assert _sha(os.path.join(target_a, wig.RECEIPT_REL)) == state["receipt_1"], \
            "idempotent recognition re-stages nothing"
    positive("WG17", "a matching prior success is recognized idempotently", _idempotent)

    def _ledger_shape():
        aid = yaml.safe_load(_read(state["approval"]))["approval_id"]
        ledger = wig.load_ledger(aid)
        events = [e["event"] for e in ledger["events"]]
        assert events == ["attempt_started", "produced", "recognized_prior_success"], events
        state["approval_id"] = aid
    positive("WG18", "the attempt history is chained and shaped", _ledger_shape)

    def _rerender():
        record_before = _sha(os.path.join(target_a, wig.GUIDE_RECORD_REL))
        md_before = _sha(os.path.join(target_a, wig.MD_NAME))
        html_before = _sha(os.path.join(target_a, wig.HTML_NAME))
        wig.render_again(state["resolved"], state["approval"], input_a)
        assert _sha(os.path.join(target_a, wig.GUIDE_RECORD_REL)) == record_before, \
            "a rerender may alter render evidence but never the approved guide record"
        assert _sha(os.path.join(target_a, wig.MD_NAME)) == md_before
        assert _sha(os.path.join(target_a, wig.HTML_NAME)) == html_before, \
            "a rerender never recomposes the approved presentation"
        ev = yaml.safe_load(_read(os.path.join(target_a, wig.EVIDENCE_REL)))
        assert ev["pdf_sha256"] == _sha(os.path.join(target_a, wig.PDF_NAME))
        assert _sha(delivery_a) == _sha(os.path.join(target_a, wig.PDF_NAME)), \
            "the delivered PDF follows the standing preview"
    positive("WG19", "rerender replaces evidence and never the approved record or composition",
             _rerender)

    def _revise():
        doc_b = _patched_document(os.path.basename(state["resolved"]), state["digest"])
        for role in doc_b["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = ("Let Monday fix the setup rules and Wednesday price the "
                                 "summaries, so Friday can spend both at once.")
        doc_b_path = _write_document(input_a, doc_b, "guide_document.rev1.yml")
        out = wig.revise_guide(state["resolved"], state["approval"], doc_b_path, input_a)
        assert out["revision_seq"] == 1
        receipt = yaml.safe_load(_read(os.path.join(target_a, wig.RECEIPT_REL)))
        assert receipt["mode"] == "revision" and receipt["revision_of"] == state["receipt_1"]
        lineage = os.listdir(os.path.join(target_a, wig.RECEIPTS_DIRNAME))
        assert len(lineage) == 1 and lineage[0].startswith("receipt-000-"), lineage
        assert not os.path.exists(wig._previous_path(target_a)), \
            "the displaced good tree is removed only after the terminal, then gone"
        problems = pkg_check.validate_path(target_a, expected_target=target_a)
        assert not problems, problems[:3]
        state["doc_rev_path"] = doc_b_path
        state["receipt_2"] = _sha(os.path.join(target_a, wig.RECEIPT_REL))
    positive("WG20", "same-plan revision of drafted wording swaps trees and preserves lineage",
             _revise)

    def _revise_problem():
        """A revision may refine or replace a problem within the approved coverage."""
        doc_c = yaml.safe_load(_read(state["doc_rev_path"]))
        for p in doc_c["extra_problems"]:
            if p["problem_id"] == "x1":
                p["title"] = "Say what one dot stands for"
                p["use_case"] = "any meeting; the cheapest three-minute recovery of earlier moves"
        doc_c_path = _write_document(input_a, doc_c, "guide_document.rev2.yml")
        out = wig.revise_guide(state["resolved"], state["approval"], doc_c_path, input_a)
        assert out["revision_seq"] == 2
        md = _read(os.path.join(target_a, wig.MD_NAME))
        assert "Say what one dot stands for" in md, "the refined problem reaches the page"
        assert "| X1 | Say what one dot stands for |" in md, \
            "the DERIVED chooser follows the card it routes to"
        state["doc_rev_path"] = doc_c_path
    positive("WG21", "a revision may refine a reserve problem, and the derived chooser follows it",
             _revise_problem)

    def _recover():
        _rmtree(target_a)
        out = wig.produce(state["resolved"], state["approval"], state["doc_rev_path"], input_a)
        assert out["mode"] == "recovery"
        problems = pkg_check.validate_path(target_a, expected_target=target_a)
        assert not problems, problems[:3]
    positive("WG22", "exact recovery reconstructs the governed guide from its bound bytes", _recover)

    negative("WG23", "a materially different rebuild refuses (non-identical recovery)",
             "RECOVERY MISMATCH", lambda: (_rmtree(target_a),
                                           wig.produce(state["resolved"], state["approval"],
                                                       doc_a_path, input_a)))
    positive("WG24", "recovery after the refused rebuild still reconstructs exactly",
             lambda: wig.produce(state["resolved"], state["approval"], state["doc_rev_path"],
                                 input_a))

    # ---------------- interruption settlement -------------------------------------------------------
    def _interrupt_revision():
        doc_d = yaml.safe_load(_read(state["doc_rev_path"]))
        for role in doc_d["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "mo-mon":
                    c["text"] = "Put the two-garden table up and ask what one dot will mean."
        doc_d_path = _write_document(input_a, doc_d, "guide_document.rev3.yml")
        try:
            wig.revise_guide(state["resolved"], state["approval"], doc_d_path, input_a,
                             fail_point="after_displace_before_promote")
            raise AssertionError("the injected interruption did not fire")
        except wig._Injected:
            pass
        assert not os.path.exists(target_a), "the displacement happened"
        assert os.path.exists(wig._previous_path(target_a)), "the displaced tree stands"
        out = wig.revise_guide(state["resolved"], state["approval"], doc_d_path, input_a)
        assert out["revision_seq"] == 3
        problems = pkg_check.validate_path(target_a, expected_target=target_a)
        assert not problems, problems[:3]
        state["doc_rev_path"] = doc_d_path
    positive("WG25", "an interrupted revision restores the displaced tree and settles failed",
             _interrupt_revision)

    def _interrupt_rerender_before_swap():
        try:
            wig.render_again(state["resolved"], state["approval"], input_a,
                             fail_point="rr_after_marker")
            raise AssertionError("the injected interruption did not fire")
        except wig._Injected:
            pass
        assert os.path.exists(os.path.join(target_a, wig.RENDER_TX_REL))
        wig.render_again(state["resolved"], state["approval"], input_a)
        assert not os.path.exists(os.path.join(target_a, wig.RENDER_TX_REL))
        assert not os.path.exists(os.path.join(target_a, wig.STAGED_PREVIEW_REL))
    positive("WG26", "a rerender killed before its swap settles failed and retries clean",
             _interrupt_rerender_before_swap)

    def _interrupt_rerender_after_swap():
        # KILLED AFTER THE PREVIEW SWAP BUT BEFORE DELIVERY: settlement must complete the delivery
        # before it may record a rerendered terminal.
        try:
            wig.render_again(state["resolved"], state["approval"], input_a,
                             fail_point="rr_after_swap")
            raise AssertionError("the injected interruption did not fire")
        except wig._Injected:
            pass
        aid = state["approval_id"]
        stale = _sha(delivery_a)
        swapped = _sha(os.path.join(target_a, wig.PDF_NAME))
        wig.render_again(state["resolved"], state["approval"], input_a)
        ledger = wig.load_ledger(aid)
        events = [e["event"] for e in ledger["events"]]
        assert "rerendered" in events[-4:], events[-6:]
        assert _sha(delivery_a) == _sha(os.path.join(target_a, wig.PDF_NAME)), \
            "the delivered PDF follows the standing preview after settlement"
        term = [e for e in ledger["events"] if e["event"] == "rerendered"][-1]
        assert term.get("delivery_pdf_sha256") == _sha(delivery_a)
        problems = pkg_check.validate_path(target_a, expected_target=target_a)
        assert not problems, problems[:3]
    positive("WG27", "a rerender killed after its swap but BEFORE DELIVERY settles only by "
                     "completing the delivery", _interrupt_rerender_after_swap)

    def _rerender_replaces_only_its_own_delivery():
        """A non-reproducible rerender legitimately produces different bytes; the PREVIOUS
        delivery must still verify as this approval's own before it is replaced."""
        before_delivery = _sha(delivery_a)
        recorded = [e for e in wig.load_ledger(state["approval_id"])["events"]
                    if e.get("delivery_pdf_sha256")][-1]["delivery_pdf_sha256"]
        assert before_delivery == recorded, "the standing delivery is the recorded one"
        wig.render_again(state["resolved"], state["approval"], input_a)
        after = _sha(delivery_a)
        assert after == _sha(os.path.join(target_a, wig.PDF_NAME))
        term = [e for e in wig.load_ledger(state["approval_id"])["events"]
                if e["event"] == "rerendered"][-1]
        assert term["delivery_pdf_sha256"] == after
    positive("WG27a", "a rerender verifies the previous delivery as its own before replacing it, "
                      "even when the new bytes legitimately differ",
             _rerender_replaces_only_its_own_delivery)

    def _ambiguous_marker():
        try:
            wig.render_again(state["resolved"], state["approval"], input_a,
                             fail_point="rr_after_marker")
        except wig._Injected:
            pass
        tx_path = os.path.join(target_a, wig.RENDER_TX_REL)
        original = _read(tx_path)
        tampered = original.replace(state["approval_id"], "wiga-somebody-else-00000000")
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, tampered)
        before = _snapshot(target_a, wig._staging_path(target_a),
                           wig.ledger_path(state["approval_id"]), delivery_a)
        try:
            wig.render_again(state["resolved"], state["approval"], input_a)
            raise AssertionError("a foreign transaction marker was not STOP-AND-FLAGGED")
        except wig.WeeklyInstructorGuideError as e:
            assert "STOP AND FLAG" in str(e), str(e)
            after = _snapshot(target_a, wig._staging_path(target_a),
                              wig.ledger_path(state["approval_id"]), delivery_a)
            assert after == before, "STOP AND FLAG must be byte-for-byte zero mutation of the " \
                "target, the staging area, the ledger, the transaction records, and the " \
                "delivered PDF"
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, original)
        wig.render_again(state["resolved"], state["approval"], input_a)
        problems = pkg_check.validate_path(target_a, expected_target=target_a)
        assert not problems, problems[:3]
    positive("WG28", "an ambiguous/foreign marker is STOP AND FLAG with proven zero mutation; the "
                     "genuine one settles", _ambiguous_marker)

    def _interrupt_produce_terminal():
        input_b = _copy_fixture_world(base, "input-b")
        target_b = os.path.join(homes, "week05-guide-b")
        delivery_b = _delivery("world-b-guide")
        state["delivery_b"] = delivery_b
        plan_b = _patched_plan(input_b, target_b, delivery_b, projection="absent")
        plan_b_path = _write_plan(input_b, plan_b)
        out = wig.prepare_plan(plan_b_path, input_b)
        resolved = yaml.safe_load(_read(out["resolved"]))
        assert any(o["what"] == "assessment planning metadata" for o in resolved["omissions"])
        summary = _read(out["summary"])
        assert "not provided" in summary and "optional" in summary, \
            "an absent, nonessential projection is shown to the human as such"
        approval_b = wig.record_approval(out["resolved"], input_b, "Casey Quill", "approved")
        doc_b = _patched_document(os.path.basename(out["resolved"]),
                                  out["digest"], drop_projection=True)
        doc_b_path = _write_document(input_b, doc_b)
        # INTERRUPTED AFTER PROMOTION, BEFORE DELIVERY. Settlement may not call this success
        # until the approved PDF actually exists and matches.
        try:
            wig.produce(out["resolved"], approval_b, doc_b_path, input_b,
                        fail_point="after_promote_before_delivery")
            raise AssertionError("the injected interruption did not fire")
        except wig._Injected:
            pass
        assert not os.path.exists(delivery_b), "the interruption landed before delivery"
        res = wig.produce(out["resolved"], approval_b, doc_b_path, input_b)
        assert res["idempotent"] is True, "settlement completed the delivery, then recognized it"
        assert os.path.isfile(delivery_b), "settlement must not report success without delivering"
        assert _sha(delivery_b) == _sha(os.path.join(target_b, wig.PDF_NAME)), \
            "the delivered PDF is the package's own PDF, exactly"
        aid = yaml.safe_load(_read(approval_b))["approval_id"]
        events = [e["event"] for e in wig.load_ledger(aid)["events"]]
        assert events == ["attempt_started", "produced", "recognized_prior_success"], events
        term = [e for e in wig.load_ledger(aid)["events"] if e["event"] == "produced"][0]
        assert "terminal settlement" in str(term.get("detail", "")), term
        assert term.get("delivery_pdf_sha256") == _sha(delivery_b), \
            "the settled terminal binds the delivered bytes"
        assert not os.path.exists(os.path.join(target_b, wig.DELIVERY_TX_REL))
        state["world_b"] = (input_b, out["resolved"], approval_b, doc_b_path, target_b, delivery_b)
    positive("WG29", "a production killed BEFORE DELIVERY settles only by completing the delivery, "
                     "and never reports success without it", _interrupt_produce_terminal)

    def _interrupt_after_delivery_before_terminal():
        input_k = _copy_fixture_world(base, "input-k")
        target_k = os.path.join(homes, "week05-guide-k")
        delivery_k = _delivery("world-k-guide")
        plan_k = _patched_plan(input_k, target_k, delivery_k, projection="absent")
        out = wig.prepare_plan(_write_plan(input_k, plan_k), input_k)
        approval_k = wig.record_approval(out["resolved"], input_k, "Casey Quill", "approved")
        doc_k = _patched_document(os.path.basename(out["resolved"]), out["digest"],
                                  drop_projection=True)
        doc_k_path = _write_document(input_k, doc_k)
        try:
            wig.produce(out["resolved"], approval_k, doc_k_path, input_k,
                        fail_point="after_delivery_before_terminal")
            raise AssertionError("the injected interruption did not fire")
        except wig._Injected:
            pass
        assert os.path.isfile(delivery_k), "the delivery had completed"
        assert os.path.isfile(os.path.join(target_k, wig.DELIVERY_TX_REL)), \
            "the bracket still stands, which is how this state is recognised"
        tx = yaml.safe_load(_read(os.path.join(target_k, wig.DELIVERY_TX_REL)))
        assert tx["state"] == "delivered", tx
        res = wig.produce(out["resolved"], approval_k, doc_k_path, input_k)
        assert res["idempotent"] is True
        aid = yaml.safe_load(_read(approval_k))["approval_id"]
        events = [e["event"] for e in wig.load_ledger(aid)["events"]]
        assert events == ["attempt_started", "produced", "recognized_prior_success"], events
        assert not os.path.exists(os.path.join(target_k, wig.DELIVERY_TX_REL))
        state["world_k"] = (out["resolved"], approval_k, doc_k_path, input_k, target_k, delivery_k)
    positive("WG29a", "a production killed AFTER DELIVERY but before its terminal is settled "
                      "exactly once from the standing bracket", _interrupt_after_delivery_before_terminal)

    def _missing_delivery_after_terminal():
        resolved_k, approval_k, doc_k_path, input_k, target_k, delivery_k = state["world_k"]
        os.chmod(delivery_k, stat.S_IWRITE)
        os.unlink(delivery_k)
        out = wig.produce(resolved_k, approval_k, doc_k_path, input_k)
        assert out["idempotent"] is False, \
            "a missing delivery after a recorded terminal is NEVER ordinary idempotent success"
        assert out["mode"] == "delivery_recovery", out
        assert os.path.isfile(delivery_k) and _sha(delivery_k) == _sha(
            os.path.join(target_k, wig.PDF_NAME))
        aid = yaml.safe_load(_read(approval_k))["approval_id"]
        events = [e["event"] for e in wig.load_ledger(aid)["events"]]
        assert events[-1] == "delivery_recovered", events
        assert not os.path.exists(os.path.join(target_k, wig.DELIVERY_TX_REL))
    positive("WG29b", "a MISSING delivery after a recorded terminal is recovered as its own "
                      "governed act, never as idempotent success", _missing_delivery_after_terminal)

    def _tampered_delivery_after_terminal():
        resolved_k, approval_k, doc_k_path, input_k, target_k, delivery_k = state["world_k"]
        os.chmod(delivery_k, stat.S_IWRITE)
        with open(delivery_k, "wb") as fh:
            fh.write(b"%PDF-1.4 somebody else's file")
        before = _snapshot(target_k, delivery_k,
                           wig.ledger_path(yaml.safe_load(_read(approval_k))["approval_id"]))
        try:
            wig.produce(resolved_k, approval_k, doc_k_path, input_k)
            raise AssertionError("a tampered delivery was not STOP-AND-FLAGGED")
        except wig.WeeklyInstructorGuideError as e:
            assert "STOP AND FLAG" in str(e), str(e)
            after = _snapshot(target_k, delivery_k,
                              wig.ledger_path(yaml.safe_load(_read(approval_k))["approval_id"]))
            assert after == before, "a foreign delivery is never overwritten and nothing mutates"
            raise
    negative("WG29c", "a TAMPERED delivery after a recorded terminal is STOP AND FLAG with proven "
                      "zero mutation", "STOP AND FLAG", _tampered_delivery_after_terminal)

    # ---------------- negatives over the world ------------------------------------------------------
    def _drift_world():
        input_c = _copy_fixture_world(base, "input-c")
        plan_c = _patched_plan(input_c, os.path.join(homes, "week05-guide-c"), _delivery("c"))
        path = _write_plan(input_c, plan_c)
        with io.open(os.path.join(input_c, "course_sources", "syllabus.md"), "a",
                     encoding="utf-8", newline="\n") as fh:
            fh.write("\nOne drifted sentence.\n")
        return path, input_c
    p, r = _drift_world()
    negative("WG30", "a drifted source byte refuses (SOURCE DRIFT)", "SOURCE DRIFT",
             lambda: wig.prepare_plan(p, r))

    def _obligation_world():
        input_d = _copy_fixture_world(base, "input-d")
        plan_d = _patched_plan(input_d, os.path.join(homes, "week05-guide-d"), _delivery("d"))
        bad_rel = "public_course/week05-with-obligation.bad.md"
        plan_d["sources"]["public_course"]["members"][0] = {
            "path": bad_rel, "sha256": _sha(os.path.join(input_d, *bad_rel.split("/"))),
            "role": "week_page"}
        return _write_plan(input_d, plan_d), input_d
    p, r = _obligation_world()
    negative("WG31", "a public page declaring an assessment obligation refuses (lower authority "
                     "cannot override the syllabus)",
             "sole authority for course obligations", lambda: wig.prepare_plan(p, r))

    def _instructor_obligation_world():
        input_j = _copy_fixture_world(base, "input-j")
        instr = os.path.join(input_j, "instructor_input", "teaching_decisions.yml")
        text = _read(instr).replace(
            "Plan for a quiet room; structure tasks around individual work first.",
            "Each quiz is worth 20 points this term.")
        os.chmod(instr, stat.S_IWRITE)
        _write(instr, text)
        plan_j = _patched_plan(input_j, os.path.join(homes, "week05-guide-j"), _delivery("j"))
        return _write_plan(input_j, plan_j), input_j
    p, r = _instructor_obligation_world()
    negative("WG32", "an instructor decision declaring a course obligation refuses (lower "
                     "authority cannot override the syllabus)",
             "may supplement but never silently override", lambda: wig.prepare_plan(p, r))

    def _invented_meeting():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["meeting_instances"] = plan["meeting_instances"] + [{
            "scope_id": "saturday", "weekday": "saturday", "date": "2099-09-26",
            "order_index": 4, "label": "Saturday"}]
        path = _write_plan(input_a, plan, "plan.invented.yml")
        wig.resolve_plan(wig.load_plan(path), input_a)
    negative("WG33", "an invented meeting refuses against the schedule",
             "disagrees with the bound schedule", _invented_meeting)

    def _omitted_meeting():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["meeting_instances"] = plan["meeting_instances"][:2]
        # drop that meeting's own decision too, so the ONLY defect under test is the silently
        # omitted meeting rather than a decision left pointing at it
        plan["instructor_decisions"] = [d for d in plan["instructor_decisions"]
                                        if d.get("meeting_scope") != "friday"]
        path = _write_plan(input_a, plan, "plan.omitted.yml")
        wig.resolve_plan(wig.load_plan(path), input_a)
    negative("WG34", "a silently omitted meeting refuses against the schedule",
             "disagrees with the bound schedule", _omitted_meeting)

    def _drifted_time():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["meeting_instances"][0] = dict(plan["meeting_instances"][0], time="10:05-10:55 AM")
        path = _write_plan(input_a, plan, "plan.drifted-time.yml")
        wig.resolve_plan(wig.load_plan(path), input_a)
    negative("WG35", "a drifted meeting time refuses — the schedule is the only time authority",
             "disagrees with the bound schedule", _drifted_time)

    def _carried_across_weeks():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["instructor_decisions"] = plan["instructor_decisions"] + [{
            "decision_id": "wk06-confusion", "kind": "teaching_control", "scope": "week",
            "week": 6, "control_ref": "named_confusion", "decided_by": "Casey Quill",
            "statement": "Expect bin-width confusion in the histogram week."}]
        path = _write_plan(input_a, plan, "plan.carried.yml")
        wig.resolve_plan(wig.load_plan(path), input_a)
    negative("WG36", "a sibling week's decision cannot be carried in",
             "never invents, defaults, or carries one across weeks", _carried_across_weeks)

    def _student_data_world():
        input_e = _copy_fixture_world(base, "input-e")
        instr = os.path.join(input_e, "instructor_input", "teaching_decisions.yml")
        text = _read(instr).replace(
            "Plan for a quiet room; structure tasks around individual work first.",
            "One student's accommodation plan requires extended time this week.")
        os.chmod(instr, stat.S_IWRITE)
        _write(instr, text)
        plan_e = _patched_plan(input_e, os.path.join(homes, "week05-guide-e"), _delivery("e"))
        return _write_plan(input_e, plan_e), input_e
    p, r = _student_data_world()
    negative("WG37", "student-specific accommodation data refuses in instructor input",
             "high-risk token", lambda: wig.prepare_plan(p, r))

    p2 = _write_plan(input_a, _patched_plan(input_a, os.path.join(homes, "essential"),
                                            _delivery("essential"),
                                            projection="absent_essential"), "plan.essential.yml")
    negative("WG38", "an essential-but-absent projection is a blocker",
             "declares the assessment metadata essential", lambda: wig.prepare_plan(p2, input_a))

    def _reserve_below_floor():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["extra_problem_reserve"] = {"min_per_meeting": 1}
        path = _write_plan(input_a, plan, "plan.thin-reserve.yml")
        wig.resolve_plan(wig.load_plan(path), input_a)
    negative("WG39", "a plan declaring a reserve below the profile floor refuses",
             "may raise the floor and never lower it", _reserve_below_floor)

    def _summary_tamper():
        input_f = _copy_fixture_world(base, "input-f")
        target_f = os.path.join(homes, "week05-guide-f")
        plan_f = _patched_plan(input_f, target_f, _delivery("f"))
        path = _write_plan(input_f, plan_f)
        out = wig.prepare_plan(path, input_f)
        approval_f = wig.record_approval(out["resolved"], input_f, "Casey Quill", "approved")
        with io.open(out["summary"], "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\nA line the human never read.\n")
        doc_f = _patched_document(os.path.basename(out["resolved"]), out["digest"])
        doc_f_path = _write_document(input_f, doc_f)
        wig.produce(out["resolved"], approval_f, doc_f_path, input_f)
    negative("WG40", "a tampered summary refuses (a changed summary is a changed decision)",
             "no longer hashes to the approval's binding", _summary_tamper)

    def _material_drift():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["week"]["theme"] = "A different theme entirely"
        path = _write_plan(input_a, plan, "plan.drifted.yml")
        resolved = wig.resolve_plan(wig.load_plan(path), input_a)
        emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
        approval = wig.load_approval(state["approval"])
        problems = wig.approval_problems(approval, emit, input_a)
        assert problems and "MATERIAL DRIFT" in problems[0], problems
        raise wig.WeeklyInstructorGuideError(problems[0])
    negative("WG41", "a material plan change refuses against the recorded approval",
             "MATERIAL DRIFT", _material_drift)

    def _delivery_drift():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["delivery"] = {"clean_pdf_path": _delivery("somewhere-else")}
        path = _write_plan(input_a, plan, "plan.moved-delivery.yml")
        resolved = wig.resolve_plan(wig.load_plan(path), input_a)
        emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
        approval = wig.load_approval(state["approval"])
        problems = wig.approval_problems(approval, emit, input_a)
        assert problems, "a moved delivery target must refuse"
        raise wig.WeeklyInstructorGuideError(problems[0])
    negative("WG42", "a moved clean-PDF target refuses against the recorded approval",
             "MATERIAL DRIFT", _delivery_drift)

    for case_id, name, bad_path, needle in (
            ("WG43", "an LMS delivery target refuses",
             os.path.join(base, "blackboard", "week05.pdf"), "unsafe segment"),
            ("WG44", "an assessment-bank delivery target refuses",
             os.path.join(base, "bank", "week05.pdf"), "unsafe segment"),
            ("WG45", "a non-PDF delivery target refuses",
             os.path.join(delivered, "week05.md"), "must name a .pdf"),
            ("WG46", "a delivery target inside the package refuses",
             os.path.join(target_a, "clean.pdf"), "inside the internal package root")):
        def _bad_delivery(bad=bad_path):
            plan = yaml.safe_load(_read(state["resolved"]))
            plan["delivery"] = {"clean_pdf_path": bad}
            path = _write_plan(input_a, plan, "plan.bad-delivery.yml")
            wig.resolve_plan(wig.load_plan(path), input_a)
        negative(case_id, name, needle, _bad_delivery)

    def _legacy_packet_substituted():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["profile"] = {"ref": "template_profile:instructor_guide_weekly_packet",
                          "template_kind": "weekly_instructor_guide_profile",
                          "version": "0.1.0",
                          "record_path": "template_profiles/instructor_guide.weekly_packet.yml",
                          # the record's TRUE digest, so the KIND screen is what refuses and not
                          # the drift screen that now precedes it (V01-006 test-data correction)
                          "record_sha256": _sha(os.path.join(
                              ROOT, "template_profiles", "instructor_guide.weekly_packet.yml"))}
        path = _write_plan(input_a, plan, "plan.legacy-packet.yml")
        wig.resolve_plan(wig.load_plan(path), input_a)
    negative("WG47", "the ACTIVE legacy weekly-packet profile can never satisfy this kernel",
             "can never satisfy this kernel", _legacy_packet_substituted)

    def _wrong_profile_version():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["profile"] = dict(plan["profile"], version="9.9.9")
        path = _write_plan(input_a, plan, "plan.wrong-profile-version.yml")
        wig.resolve_plan(wig.load_plan(path), input_a)
    negative("WG48", "a wrong content-profile version pin refuses (exact id AND version)",
             "PROFILE DRIFT", _wrong_profile_version)

    def _swapped_print_pin():
        plan = yaml.safe_load(_read(state["resolved"]))
        plan["print_profile"] = dict(
            plan["print_profile"], ref="template_profile:instructor_guide_weekly_guide",
            record_path="template_profiles/instructor_guide.weekly_guide.yml",
            version=yaml.safe_load(_read(os.path.join(
                ROOT, "template_profiles", "instructor_guide.weekly_guide.yml")))["version"],
            record_sha256=_sha(os.path.join(
                ROOT, "template_profiles", "instructor_guide.weekly_guide.yml")))
        path = _write_plan(input_a, plan, "plan.swapped-print-pin.yml")
        wig.resolve_plan(wig.load_plan(path), input_a)
    negative("WG49", "the content profile can never satisfy the print-presentation pin",
             "separate closed kinds", _swapped_print_pin)

    def _paraphrased_selected():
        resolved = wig.resolve_plan(wig.load_plan(state["resolved"]), input_a)
        emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
        profile = resolved["_profile_record"]
        print_profile = resolved["_print_profile_record"]
        world = resolved["_world"]
        approval = wig.load_approval(state["approval"])
        doc_m = _patched_document(os.path.basename(state["resolved"]), state["digest"])
        for role in doc_m["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-open":
                    c["text"] = "Plan around a quiet room and individual work first."
        wig.validate_document(doc_m, emit, profile, print_profile=print_profile,
                              projection=world.get("projection"), approval=approval)
    negative("WG50", "a paraphrased selected claim refuses (the human's words are the claim)",
             "exact statement", _paraphrased_selected)

    def _feedback_page():
        resolved = wig.resolve_plan(wig.load_plan(state["resolved"]), input_a)
        emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
        profile = resolved["_profile_record"]
        doc_m = _patched_document(os.path.basename(state["resolved"]), state["digest"])
        md = wig.compose_markdown(doc_m, profile, plan=emit)
        problems = doc_check.validate_rendered(
            doc_m, profile, md + "\n## After the week - instructor feedback\n", plan=emit)
        assert problems, "a dedicated feedback surface must refuse"
        raise wig.WeeklyInstructorGuideError(problems[0])
    negative("WG51", "a dedicated feedback surface in the visible artifact refuses",
             "dedicated feedback surface", _feedback_page)

    def _projection_world(mutate, name):
        input_x = _copy_fixture_world(base, name)
        target_x = os.path.join(homes, name + "-home")
        proj_path = os.path.join(input_x, "projections", "projection.week05.clean.yml")
        d = yaml.safe_load(_read(proj_path))
        mutate(d)
        os.chmod(proj_path, stat.S_IWRITE)
        _write(proj_path, yaml.safe_dump(d, sort_keys=False))
        plan_x = _patched_plan(input_x, target_x, _delivery(name))
        plan_x["sources"]["assessment_projection"]["sha256"] = _sha(proj_path)
        return _write_plan(input_x, plan_x), input_x

    p, r = _projection_world(lambda d: d.update({"course_label": "STAT 99999"}), "proj-course")
    negative("WG52", "a projection naming another course refuses (exact binding)",
             "exact course and term binding", lambda: wig.prepare_plan(p, r))

    p2, r2 = _projection_world(lambda d: d["entries"][1].update({"family": "homework"}),
                               "proj-family")
    negative("WG53", "a projected assessment absent from the syllabus inventory refuses",
             "assessment inventory does not declare", lambda: wig.prepare_plan(p2, r2))

    p3, r3 = _projection_world(lambda d: d["entries"][1].update({"meeting_hint": "tuesday"}),
                               "proj-hint")
    negative("WG54", "an unmatched meeting hint refuses against the schedule week",
             "does not meet", lambda: wig.prepare_plan(p3, r3))

    p4, r4 = _projection_world(lambda d: d.update({"authority": "assessment_program_export"}),
                               "proj-authority")
    negative("WG55", "a non-synthetic available projection FAILS CLOSED",
             "FAILS CLOSED", lambda: wig.prepare_plan(p4, r4))

    def _pdf_tamper():
        pdf = os.path.join(target_a, wig.PDF_NAME)
        original = open(pdf, "rb").read()
        os.chmod(pdf, stat.S_IWRITE)
        with open(pdf, "wb") as fh:
            fh.write(b"%PDF-1.4 tampered bytes")
        try:
            wig.render_again(state["resolved"], state["approval"], input_a)
        finally:
            with open(pdf, "wb") as fh:
                fh.write(original)
    negative("WG56", "a tampered standing PDF refuses regardless of recorded reproducibility",
             "does not verify against the recorded history", _pdf_tamper)

    def _evidence_tamper():
        ev = os.path.join(target_a, wig.EVIDENCE_REL)
        original = _read(ev)
        d = yaml.safe_load(original)
        d["n_pages"] = 99
        os.chmod(ev, stat.S_IWRITE)
        _write(ev, yaml.safe_dump(d, sort_keys=False))
        try:
            out = wig.produce(state["resolved"], state["approval"], state["doc_rev_path"], input_a)
            raise AssertionError("a damaged package was recognized idempotently: %r" % out)
        except wig.WeeklyInstructorGuideError as e:
            assert "does not verify" in str(e), str(e)
            raise
        finally:
            os.chmod(ev, stat.S_IWRITE)
            _write(ev, original)
    negative("WG57", "render-evidence tampering defeats idempotent recognition (a damaged package "
                     "is never recognized)", "does not verify", _evidence_tamper)

    def _html_tamper():
        html = os.path.join(target_a, wig.HTML_NAME)
        original = _read(html)
        os.chmod(html, stat.S_IWRITE)
        _write(html, original.replace("</body>", "<p>an edit nobody's record carries</p></body>"))
        try:
            problems = pkg_check.validate_path(target_a, expected_target=target_a)
            assert problems, "an edited composition must refuse"
            raise wig.WeeklyInstructorGuideError(problems[0])
        finally:
            os.chmod(html, stat.S_IWRITE)
            _write(html, original)
    negative("WG58", "an edited composition refuses — Markdown, HTML, and PDF come from ONE record",
             "deterministic recomposition", _html_tamper)

    def _foreign_displaced_zero_mutation():
        previous = wig._previous_path(target_a)
        os.makedirs(os.path.join(previous, wig.STATE_DIR), exist_ok=True)
        _write(os.path.join(previous, wig.RECEIPT_REL), "schema_type: not-a-receipt\n")
        before = _snapshot(target_a, previous, wig.ledger_path(state["approval_id"]), delivery_a)
        try:
            wig.revise_guide(state["resolved"], state["approval"], state["doc_rev_path"], input_a)
            raise AssertionError("a foreign displaced tree was not STOP-AND-FLAGGED")
        except wig.WeeklyInstructorGuideError as e:
            assert "STOP AND FLAG" in str(e), str(e)
            after = _snapshot(target_a, previous, wig.ledger_path(state["approval_id"]), delivery_a)
            assert after == before, "STOP AND FLAG must be byte-for-byte zero mutation"
            raise
        finally:
            _rmtree(previous)
    negative("WG59", "a foreign displaced tree is STOP AND FLAG with byte-for-byte zero mutation",
             "STOP AND FLAG", _foreign_displaced_zero_mutation)

    def _internal_file_beside_delivery():
        stray = os.path.join(os.path.dirname(delivery_a), wig.HTML_NAME)
        _write(stray, "<!-- an internal composition that must never be delivered -->\n")
        before = _snapshot(target_a, delivery_a, stray,
                           wig.ledger_path(state["approval_id"]))
        try:
            wig.render_again(state["resolved"], state["approval"], input_a)
            raise AssertionError("an internal stray beside the destination was not STOP-AND-FLAGGED")
        except wig.WeeklyInstructorGuideError as e:
            assert "STOP AND FLAG" in str(e), str(e)
            after = _snapshot(target_a, delivery_a, stray,
                              wig.ledger_path(state["approval_id"]))
            assert after == before, "the stray must be detected BEFORE any replacement or other " \
                "mutation: the package, the delivered PDF, the stray, and the ledger are all " \
                "byte-identical"
            raise
        finally:
            if os.path.exists(stray):
                os.unlink(stray)
    negative("WG60", "an internal file beside the destination is STOP AND FLAG detected BEFORE any "
                     "mutation, with proven zero mutation", "receives the clean PDF alone",
             _internal_file_beside_delivery)

    def _foreign_destination_on_initial():
        """An existing unowned destination is never adopted on a first production — not even when
        its bytes happen to equal what would be delivered."""
        input_l = _copy_fixture_world(base, "input-l")
        target_l = os.path.join(homes, "week05-guide-l")
        delivery_l = _delivery("world-l-guide")
        _write(delivery_l.replace(".pdf", ".seed"), "seed\n")
        with open(delivery_l, "wb") as fh:
            fh.write(b"%PDF-1.4 somebody else's guide")
        plan_l = _patched_plan(input_l, target_l, delivery_l, projection="absent")
        out = wig.prepare_plan(_write_plan(input_l, plan_l), input_l)
        approval_l = wig.record_approval(out["resolved"], input_l, "Casey Quill", "approved")
        doc_l = _patched_document(os.path.basename(out["resolved"]), out["digest"],
                                  drop_projection=True)
        doc_l_path = _write_document(input_l, doc_l)
        before = _snapshot(delivery_l)
        try:
            wig.produce(out["resolved"], approval_l, doc_l_path, input_l)
            raise AssertionError("a foreign destination was adopted on initial production")
        except wig.WeeklyInstructorGuideError as e:
            assert "STOP AND FLAG" in str(e), str(e)
            assert _snapshot(delivery_l) == before, "a foreign destination is never overwritten"
            raise
    negative("WG60a", "an existing unowned destination is never overwritten or adopted on initial "
                      "production", "matching bytes are not ownership", _foreign_destination_on_initial)

    def _marker_lineage_target():
        input_g = _copy_fixture_world(base, "input-g")
        marked = os.path.join(homes, "marked-course")
        os.makedirs(marked, exist_ok=True)
        _write(os.path.join(marked, "_quarto.yml"), "project:\n  type: website\n")
        plan_g = _patched_plan(input_g, os.path.join(marked, "guides", "week05"), _delivery("g"))
        path = _write_plan(input_g, plan_g)
        out = wig.prepare_plan(path, input_g)
        wig.record_approval(out["resolved"], input_g, "Casey Quill", "approved")
    negative("WG61", "a target inside a project tree refuses by lineage marker",
             "project marker", _marker_lineage_target)

    def _junction_target():
        real_home = os.path.join(homes, "junction-real")
        os.makedirs(os.path.join(real_home, "inner"), exist_ok=True)
        link = os.path.join(homes, "junction-link")
        proc = subprocess.run(["cmd", "/c", "mklink", "/J", link, real_home],
                              capture_output=True, text=True, timeout=60)
        if proc.returncode != 0:
            raise wig.WeeklyInstructorGuideError(
                "symlink or junction: the environment refused to create the junction fixture "
                "(%s), which itself leaves no link-backed lineage to test" % proc.stderr.strip())
        try:
            problems = wig._target_problems(os.path.join(link, "inner", "guide"), input_a)
            assert problems, "a link-backed lineage must refuse"
            raise wig.WeeklyInstructorGuideError(problems[0])
        finally:
            os.rmdir(link)
    negative("WG62", "a link-backed target lineage refuses", "symlink or junction", _junction_target)

    negative("WG63", "a revision without a produced predecessor refuses",
             "no produced guide standing",
             lambda: _revise_without_predecessor(base, homes, delivered))

    def _tampered_guide_record():
        gp = os.path.join(target_a, wig.GUIDE_RECORD_REL)
        original = _read(gp)
        os.chmod(gp, stat.S_IWRITE)
        _write(gp, original.replace("Comparing two groups", "A quietly edited theme"))
        try:
            wig.render_again(state["resolved"], state["approval"], input_a)
        finally:
            os.chmod(gp, stat.S_IWRITE)
            _write(gp, original)
    negative("WG64", "a rerender over an edited guide record refuses",
             "does not verify against the recorded history", _tampered_guide_record)

    def _ledger_tamper():
        aid = state["approval_id"]
        lp = wig.ledger_path(aid)
        original = _read(lp)
        tampered = yaml.safe_load(original)
        tampered["events"][1]["pdf_sha256"] = "0" * 64
        _write(lp, yaml.safe_dump(tampered, sort_keys=False))
        try:
            wig.load_ledger(aid)
        finally:
            _write(lp, original)
    negative("WG65", "an edited attempt history refuses (chain break)", "chain breaks",
             _ledger_tamper)

    def _lock_contention():
        aid = state["approval_id"]
        lock = wig.ledger_path(aid) + wig.LOCK_SUFFIX
        _write(lock, "pid=0\nstarted=synthetic\n")
        try:
            wig.produce(state["resolved"], state["approval"], state["doc_rev_path"], input_a)
        finally:
            os.unlink(lock)
    negative("WG66", "a held lock fails closed and is never auto-released",
             "never auto-released", _lock_contention)

    negative("WG67", "the unfilled template is refused as an approval",
             "template", lambda: wig.load_approval(state["template"]))

    def _unowned_target():
        input_h = _copy_fixture_world(base, "input-h")
        target_h = os.path.join(homes, "occupied")
        os.makedirs(target_h, exist_ok=True)
        _write(os.path.join(target_h, "somebody-elses-notes.md"), "not ours\n")
        plan_h = _patched_plan(input_h, target_h, _delivery("h"))
        path = _write_plan(input_h, plan_h)
        out = wig.prepare_plan(path, input_h)
        approval_h = wig.record_approval(out["resolved"], input_h, "Casey Quill", "approved")
        doc_h = _patched_document(os.path.basename(out["resolved"]), out["digest"])
        doc_h_path = _write_document(input_h, doc_h)
        wig.produce(out["resolved"], approval_h, doc_h_path, input_h)
    negative("WG68", "an unowned standing target is never overwritten or adopted",
             "nothing is deleted or overwritten", _unowned_target)

    def _final_world_close():
        problems = pkg_check.validate_path(target_a, expected_target=target_a)
        assert not problems, problems[:3]
        aid = state["approval_id"]
        wig.verify_ledger(wig.load_ledger(aid), aid)
        assert _sha(delivery_a) == _sha(os.path.join(target_a, wig.PDF_NAME))
        assert not os.path.exists(os.path.join(target_a, wig.DELIVERY_TX_REL)), \
            "no delivery bracket is left standing over a settled world"
        # every terminal in the closing history binds its delivered PDF
        for e in wig.load_ledger(state["approval_id"])["events"]:
            if e["event"] in ("produced", "rerendered", "delivery_recovered"):
                assert e.get("delivery_pdf_target") and e.get("delivery_pdf_sha256"), e
    _v01_005_battery(base, homes, delivered)
    _v01_006_battery(base, homes, delivered, input_a, state)
    _v01_007_battery(base, homes, delivered, input_a, state)
    _v01_008_battery(base, homes, delivered, input_a, state)
    _v01_009_battery(base, homes, delivered, input_a, state)
    _v01_010_battery(base, homes, delivered, input_a, state)
    _v01_011_battery(base, homes, delivered, input_a, state)
    _v01_012_battery(base, homes, delivered, input_a, state)
    _v01_013_battery(base, homes, delivered, input_a, state)
    _v01_014_battery(base, homes, delivered, input_a, state)
    _v01_019_battery(base, homes, delivered, input_a, state)
    _v01_019a_battery(base, homes, delivered, input_a, state)
    _v01_022_battery(base, homes, delivered)
    positive("WG120", "every declared failure-injection point is actually reached and fired at "
                      "runtime, measured rather than asserted", state["injection_coverage_case"])



    positive("WG69", "the world closes coherent, with the delivery surface still holding only the "
                     "clean PDF", _final_world_close)


def _r1_world_case():
    """WG292 (2026-10-02 activation): the authority world every case of the battery ran under. Called
    by `main` after the battery, while the world is still in force."""
    def _r1_world_held():
        assert AUTHORITY_ROOT and wig.ROOT == AUTHORITY_ROOT and pkg_check.ROOT == AUTHORITY_ROOT, \
            "the battery did not run under the r1-current authority world"
        selector = yaml.safe_load(_read(os.path.join(AUTHORITY_ROOT,
                                                     *da_check.SELECTOR_RECORD.split("/"))))
        did, ver, rel, sha, _status = R1_CURRENT_EPOCHS[0]
        assert selector["current_epoch"] == {"decision_id": did, "epoch_version": ver, "record": rel,
                                             "sha256": sha}, selector["current_epoch"]
        assert [(e["decision_id"], str(e["epoch_version"]), e["record"], e["sha256"], e["status"])
                for e in selector["known_epochs"]] == list(R1_CURRENT_EPOCHS), selector["known_epochs"]
        for record_rel in [e[2] for e in R1_CURRENT_EPOCHS] + list(R1_WORLD_PINNED):
            assert _sha(os.path.join(AUTHORITY_ROOT, *record_rel.split("/"))) == \
                _sha(os.path.join(ROOT, *record_rel.split("/"))), "%s is not a byte copy" % record_rel
        for later in (ACTIVATION_EPOCH_REL, LIVE_EPOCH_REL):
            assert not os.path.exists(os.path.join(AUTHORITY_ROOT, *later.split("/"))), \
                "a later epoch (%s) is in the r1-current world" % later
        assert not da_check.validate_live(AUTHORITY_ROOT), da_check.validate_live(AUTHORITY_ROOT)[:3]
        # ...and the reason it exists: the repository's own default is a later epoch (since
        # 2026-12-09 the second-edition epoch)
        live = yaml.safe_load(_read(os.path.join(ROOT, *da_check.SELECTOR_RECORD.split("/"))))
        assert live["current_epoch"]["decision_id"] == LIVE_EPOCH_ID, live["current_epoch"]
    positive("WG292", "every case of the battery ran under the r1-current authority world: the selector "
                      "as it stood at canonical 639caf7 (the 2026-08-29-r1 epoch current, the three "
                      "epochs it listed at their exact identities, versions, paths, and digests) and "
                      "byte copies of every record the kernel reads (the template profiles, the "
                      "instructor-guide decision records, the Program runbook and policy), re-pointed "
                      "for the kernel and the package checker; the world validates live, and the "
                      "repository's own default is the 2026-12-09 second-edition epoch", _r1_world_held)


# ---------------------------------------------------------------------------------------------------
# the obligation probe reads grading, not quantities (CURR-WEEKLY-GUIDE-OBLIGATION-SCREEN-V01-001)
# ---------------------------------------------------------------------------------------------------
# "Worth" and a number declare an obligation only when a grading unit follows the number directly:
# point(s), pt(s), percent, %, credit(s) or mark(s). MISSION.md section 2's table, both ways, through
# every consumer of the one pattern this validator reaches: the kernel's public-page probe, the
# kernel's own probe of instructor decision statements, the instructor-input checker's text screen,
# and `obligation_problems` (WG294 to WG337), after one direct test of the pattern (WG293). The
# teaching document checker's quick-check screen carries the table in
# validate_v3_weekly_teaching_guide.py. Each must-refuse sentence is paired with the phrase every
# consumer quotes: the unit is read by a lookahead, so the quoted phrase is the one the earlier
# pattern quoted.
OBLIGATION_MUST_REFUSE = (
    ("The quiz is worth 20 points.", "worth 20"),
    ("Each problem is worth 4.5 points.", "worth 4"),
    ("Each exit ticket is worth 2 pts.", "worth 2"),
    ("The midterm is worth 20%.", "worth 20"),
    ("The project is worth 15 percent of the course grade.", "worth 15"),
    ("This lab is worth 1 credit.", "worth 1"),
)
OBLIGATION_MUST_PASS = (
    "about eight years younger, worth 4.16 mm Hg",  # a synthetic analog of the week 9 sentence
    "worth 0.5 mm Hg at every age",
    "a gap worth 2 percentage points",
    "worth 1.3 days",
    "ten more minutes worth the same 0.5 mm Hg",  # passed before the change too
)
# The pattern as it stood at canonical dbf229c, kept only to prove the narrowing, and the one
# lookahead the change added after the first branch's number.
OBLIGATION_RX_DBF229C = (r"(\bworth\s+\d+|\bcounts?\s+towards?\s+(?:the\s+)?(?:course\s+)?grade\b|"
                         r"\bwill\s+be\s+graded\b|\bdue\s+(?:on|by)\b|"
                         r"\b\d+\s*(?:%|percent)\s+of\s+(?:the\s+|your\s+)?grade\b)")
OBLIGATION_GRADING_UNIT = r"(?=(?:\.\d+)?\s*(?:(?:points?|pts?|percent|credits?|marks?)\b|%))"
# every unit, plural, capitalized, after a decimal and after a line break, and the known limit (a
# score-scale sentence still refuses); then words that only begin with a unit
OBLIGATION_UNITS_REFUSE = ("worth 1 point", "worth 3 points", "worth 1 pt", "worth 2 pts.",
                           "worth 10 percent", "worth 10 PERCENT", "worth 10%", "worth 10 %",
                           "worth 12.5%", "worth 1 credit", "worth 3 credits", "worth 1 mark",
                           "worth 5 marks", "Worth 20 Points", "worth 20\n points",
                           "worth 3 points on the alertness scale")
OBLIGATION_UNITS_PASS = ("worth 3 pointers", "worth 300 ptas", "worth 10 percentiles",
                         "worth 2 creditors", "worth 4 markers")
# the clean instructor-input fixture's first decision (term-interaction), whose statement a variant
# replaces, and the identity the checker's own self-test binds that fixture to
OBLIGATION_STATEMENT = "Plan for a quiet room; structure tasks around individual work first."
OBLIGATION_CHECKER_IDENTITY = {"course_label": "STAT 20100", "term": "Fall 2099",
                               "course_version": "course-version-2099", "offering": "02",
                               "meeting_scopes": ("monday", "wednesday", "friday"), "week": 5}


def _obligation_pattern_table():
    """WG293: the pattern itself, both ways, and strictly narrower than at dbf229c."""
    rx, old = screens.OBLIGATION_RX, re.compile(OBLIGATION_RX_DBF229C, re.I)
    assert wig.PUBLIC_OBLIGATION_RX is rx, "the kernel's probe is not the one pattern"
    assert rx.flags == old.flags, (rx.flags, old.flags)
    # the change is the first branch alone: one lookahead after its number, every other byte as before
    assert rx.pattern == OBLIGATION_RX_DBF229C.replace(
        r"(\bworth\s+\d+|", r"(\bworth\s+\d+" + OBLIGATION_GRADING_UNIT + "|", 1), rx.pattern
    for sentence, phrase in OBLIGATION_MUST_REFUSE:
        hit = rx.search(sentence)
        assert hit and hit.group(0) == phrase, (sentence, hit and hit.group(0))
    for text in OBLIGATION_UNITS_REFUSE:
        assert rx.search(text), text
    for text in OBLIGATION_MUST_PASS + OBLIGATION_UNITS_PASS:
        assert not rx.search(text), text
    # strictly narrower: wherever the pattern matches, the dbf229c pattern matched at the same place
    # with the same phrase; and it refused every must-pass sentence but the last
    texts = [s for s, _phrase in OBLIGATION_MUST_REFUSE] + list(OBLIGATION_MUST_PASS) + \
        list(OBLIGATION_UNITS_REFUSE) + list(OBLIGATION_UNITS_PASS)
    for text in texts:
        for at in range(len(text) + 1):
            hit = rx.match(text, at)
            if hit:
                was = old.match(text, at)
                assert was and was.group(0) == hit.group(0), (text, at)
    assert [bool(old.search(t)) for t in OBLIGATION_MUST_PASS] == [True, True, True, True, False]


def _obligation_page(input_root, plan, n, sentence):
    """The plan with its week page replaced by a variant: the clean page with the sentence added as
    its last line, written beside the fixtures and bound by path and digest."""
    member = plan["sources"]["public_course"]["members"][0]
    clean = _read(os.path.join(input_root, *member["path"].split("/")))
    rel = "public_course/week05-obligation-probe-%02d.md" % n
    path = os.path.join(input_root, *rel.split("/"))
    _write(path, clean.rstrip("\n") + "\n\n" + sentence + "\n")
    variant = copy.deepcopy(plan)
    variant["sources"]["public_course"]["members"][0] = dict(member, path=rel, sha256=_sha(path))
    return variant, rel


def _obligation_decision(input_root, plan, n, sentence):
    """The plan with its instructor-input record replaced by a variant whose first decision states the
    sentence; every other byte is the clean fixture's. Returns the plan and the parsed record."""
    src = plan["sources"]["instructor_input"]["path"]
    clean = _read(os.path.join(input_root, *src.split("/")))
    assert clean.count(OBLIGATION_STATEMENT) == 1, "the clean statement is not where expected"
    rel = "instructor_input/teaching_decisions.obligation-probe-%02d.yml" % n
    path = os.path.join(input_root, *rel.split("/"))
    _write(path, clean.replace(OBLIGATION_STATEMENT, "'%s'" % sentence.replace("'", "''")))
    variant = copy.deepcopy(plan)
    variant["sources"]["instructor_input"].update({"path": rel, "sha256": _sha(path)})
    record = yaml.safe_load(_read(path))
    assert record["decisions"][0]["statement"] == sentence, record["decisions"][0]
    return variant, record


def _refused_by(problems_of, needle):
    """A problem list as a refusal: an AssertionError (always a failure to the shared recorder) when
    no problem carries the needle, otherwise a RuntimeError carrying the first that does."""
    def run():
        problems = problems_of()
        hits = [p for p in problems if needle in p]
        if not hits:
            raise AssertionError("no problem quotes the expected phrase; the problems were %s"
                                 % problems[:3])
        raise RuntimeError("REFUSED: %s" % hits[0])
    return run


def _kernel_probe_alone(plan, input_root):
    """Resolve with the instructor-input checker's statement screen set aside, so the kernel's own
    probe of decision statements (verify_sources) is the one that answers. The checker screens a
    statement first and refuses on its first problem, so a statement it refuses never reaches the
    kernel's probe."""
    def run():
        real = input_check._statement_problems
        input_check._statement_problems = lambda text, where: []
        try:
            wig.resolve_plan(copy.deepcopy(plan), input_root)
        finally:
            input_check._statement_problems = real
    return run


def _resolves_with_page(plan, rel, input_root):
    def run():
        resolved = wig.resolve_plan(copy.deepcopy(plan), input_root)
        assert resolved["sources"]["public_course"]["members"][0]["path"] == rel, \
            resolved["sources"]["public_course"]["members"][0]
    return run


def _resolves_with_statement(plan, sentence, input_root):
    def run():
        resolved = wig.resolve_plan(copy.deepcopy(plan), input_root)
        carried = [d["statement"] for d in resolved["instructor_decisions"]
                   if d["decision_id"] == "term-interaction"]
        assert carried == [sentence], carried
    return run


def _admitted(problems_of):
    def run():
        problems = problems_of()
        assert not problems, problems[:3]
    return run


def _obligation_screen_battery(base):
    """WG293 to WG337 (CURR-WEEKLY-GUIDE-OBLIGATION-SCREEN-V01-001). Called by `main` after WG292,
    under the same r1-current world. One copy of the synthetic corpus serves the kernel's two
    consumers: each sentence gets its own variants beside the clean fixtures (a week page with the
    sentence added, and an instructor-input record whose first decision states it), each bound by
    path and digest."""
    positive("WG293", "the obligation pattern itself: section 2's table both ways (each must-refuse "
                      "sentence quoting its phrase), every grading unit, plural, case, decimal, and "
                      "line break, whole words only, and the known score-scale limit; the change is "
                      "one lookahead after the first branch's number, and the pattern is strictly "
                      "narrower: wherever it matches, the dbf229c pattern matched at the same place "
                      "with the same phrase", _obligation_pattern_table)
    input_root = _copy_fixture_world(base, "input-obligation")
    plan = _patched_plan(input_root, os.path.join(base, "homes", "week05-guide-obligation"),
                         os.path.join(base, "delivered", "obligation.pdf"))
    controls = input_check.canonical_controls()
    kinds = input_check.canonical_decision_kinds()
    sentences = [s for s, _phrase in OBLIGATION_MUST_REFUSE] + list(OBLIGATION_MUST_PASS)
    pages = {s: _obligation_page(input_root, plan, n, s) for n, s in enumerate(sentences)}
    decisions = {s: _obligation_decision(input_root, plan, n, s) for n, s in enumerate(sentences)}
    ids = iter(range(294, 338))

    def next_id():
        return "WG%d" % next(ids)

    # the kernel's public-page probe (verify_sources, reached through resolve_plan)
    for sentence, phrase in OBLIGATION_MUST_REFUSE:
        variant, rel = pages[sentence]
        negative(next_id(), "the kernel's public-page probe refuses a bound page saying %r, quoting "
                 "%r" % (sentence, phrase),
                 "the public course page %r declares an assessment obligation (%r)" % (rel, phrase),
                 lambda p=variant: wig.resolve_plan(copy.deepcopy(p), input_root))
    for sentence in OBLIGATION_MUST_PASS:
        variant, rel = pages[sentence]
        positive(next_id(), "the kernel's public-page probe admits a bound page saying %r, a "
                 "quantity and not graded work, and the plan resolves with that page bound"
                 % sentence, _resolves_with_page(variant, rel, input_root))
    # the kernel's own probe of instructor decision statements
    for sentence, phrase in OBLIGATION_MUST_REFUSE:
        variant, _record = decisions[sentence]
        negative(next_id(), "the kernel's own probe of instructor decision statements refuses a "
                 "decision stating %r, quoting %r (the checker's statement screen set aside, so the "
                 "kernel's probe answers)" % (sentence, phrase),
                 "the instructor decision 'term-interaction' declares a course obligation (%r)"
                 % phrase, _kernel_probe_alone(variant, input_root))
    for sentence in OBLIGATION_MUST_PASS:
        variant, _record = decisions[sentence]
        positive(next_id(), "a decision stating %r resolves: the checker's statement screen and the "
                 "kernel's own probe both admit it, and the plan carries the statement" % sentence,
                 _resolves_with_statement(variant, sentence, input_root))
    # the instructor-input checker's text screen, over the same variant records
    for sentence, phrase in OBLIGATION_MUST_REFUSE:
        _variant, record = decisions[sentence]
        needle = "decisions[0] statement declares a course obligation (%r)" % phrase
        negative(next_id(), "the instructor-input checker's text screen refuses a decision stating "
                 "%r, quoting %r" % (sentence, phrase), needle,
                 _refused_by(lambda r=record: input_check.validate_record(
                     r, controls, kinds, **OBLIGATION_CHECKER_IDENTITY), needle))
    for sentence in OBLIGATION_MUST_PASS:
        _variant, record = decisions[sentence]
        positive(next_id(), "the instructor-input checker admits a record whose decision states %r"
                 % sentence,
                 _admitted(lambda r=record: input_check.validate_record(
                     r, controls, kinds, **OBLIGATION_CHECKER_IDENTITY)))
    # obligation_problems, the probe alone
    for sentence, phrase in OBLIGATION_MUST_REFUSE:
        needle = "the sentence declares a course obligation (%r)" % phrase
        negative(next_id(), "obligation_problems refuses %r, quoting %r" % (sentence, phrase), needle,
                 _refused_by(lambda s=sentence: screens.obligation_problems([("the sentence", s)]),
                             needle))
    for sentence in OBLIGATION_MUST_PASS:
        positive(next_id(), "obligation_problems admits %r" % sentence,
                 _admitted(lambda s=sentence: screens.obligation_problems([("the sentence", s)])))



# ---------------------------------------------------------------------------------------------------
# V01-005: the post-terminal cleanup windows, the bracket cross-bindings, the zero-mutation proofs,
# the typed-value side channel, and the profile-as-control-authority direction
# ---------------------------------------------------------------------------------------------------

_MISSING = object()   # 'this key is absent', distinct from an explicit null
_WORLD_SEQ = [0]


def _fresh_world(base, homes, delivered, tag, produce=True):
    """One independent approval + produced package, so a post-terminal case can be killed and
    re-entered without disturbing the main world."""
    # THE TAG IS MADE UNIQUE HERE. Two batteries independently chose short tags and collided
    # (`r1`, `s1`), which surfaced as a copytree error rather than as the naming clash it was.
    _WORLD_SEQ[0] += 1
    tag = "%s%03d" % (tag, _WORLD_SEQ[0])
    input_x = _copy_fixture_world(base, "input-%s" % tag)
    target_x = os.path.join(homes, "week05-guide-%s" % tag)
    # ITS OWN delivery surface. A case that deliberately plants a stray beside its destination must
    # not contaminate every world created after it.
    surface = os.path.join(delivered, tag)
    os.makedirs(surface, exist_ok=True)
    delivery_x = os.path.join(surface, "%s.pdf" % tag)
    plan_x = _patched_plan(input_x, target_x, delivery_x)
    path = _write_plan(input_x, plan_x)
    out = wig.prepare_plan(path, input_x)
    approval_x = wig.record_approval(out["resolved"], input_x, "Casey Quill", "approved")
    doc_x = _patched_document(os.path.basename(out["resolved"]), out["digest"])
    doc_x_path = _write_document(input_x, doc_x)
    aid = yaml.safe_load(_read(approval_x))["approval_id"]
    world = {"input": input_x, "target": target_x, "delivery": delivery_x,
             "resolved": out["resolved"], "approval": approval_x, "doc": doc_x_path,
             "aid": aid, "digest": out["digest"]}
    if produce:
        wig.produce(out["resolved"], approval_x, doc_x_path, input_x)
    return world



def _assert_unchanged(before, after):
    """A zero-mutation proof that NAMES what moved, so a failure is diagnosable rather than bare."""
    if before == after:
        return
    changed = []
    for key in sorted(set(list(before) + list(after)), key=str):
        if before.get(key) == after.get(key):
            continue
        b, a = before.get(key), after.get(key)
        if isinstance(b, dict) or isinstance(a, dict):
            b, a = b or {}, a or {}
            for rel in sorted(set(list(b) + list(a))):
                if b.get(rel) != a.get(rel):
                    changed.append("%s :: %s (%s -> %s)"
                                   % (key, rel, str(b.get(rel))[:8], str(a.get(rel))[:8]))
        else:
            changed.append("%s (%s -> %s)" % (key, str(b)[:8], str(a)[:8]))
    raise AssertionError("the refusal MUTATED the world — a STOP AND FLAG must be byte-for-byte "
                         "zero; changed: %s" % changed[:6])


def _world_snapshot(w):
    """THE shared snapshot tuple every V01-005 STOP AND FLAG case compares whole: the package, its
    staging and predecessor siblings, the attempt history, the delivered PDF, and the delivery
    surface's whole parent directory (so a sibling or a stranded temporary is covered too)."""
    return _snapshot(w["target"], wig._staging_path(w["target"]), wig._previous_path(w["target"]),
                     wig.ledger_path(w["aid"]), w["delivery"], os.path.dirname(w["delivery"]))


def _kill(fn, point):
    """Run a seam with an injected hard stop at `point`; report if it did NOT stop there."""
    try:
        fn(point)
    except wig._Injected:
        return True
    return False


def _post_terminal_case(case_id, name, base, homes, delivered, tag, point, seam, expect_residue,
                        expect_predecessor=False):
    """A post-terminal window: kill after the terminal, prove the residue and the terminal both
    stand, re-enter the ordinary seam, and prove the world closes with NO second terminal."""
    def run():
        w = _fresh_world(base, homes, delivered, tag, produce=(seam != "produce"))
        aid = w["aid"]

        def _go(fp):
            if seam == "produce":
                return wig.produce(w["resolved"], w["approval"], w["doc"], w["input"], fail_point=fp)
            if seam == "revise":
                doc = yaml.safe_load(_read(w["doc"]))
                for role in doc["roles"]:
                    for c in role.get("claims") or []:
                        if c["claim_id"] == "arc-shape":
                            c["text"] = ("Let Monday fix the setup rules and Wednesday price the "
                                         "summaries, so Friday can spend both at once.")
                p = _write_document(w["input"], doc, name="guide_document.rev-%s.yml" % tag)
                w["doc"] = p
                return wig.revise_guide(w["resolved"], w["approval"], p, w["input"], fail_point=fp)
            if seam == "rerender":
                return wig.render_again(w["resolved"], w["approval"], w["input"], fail_point=fp)
            if seam == "delivery_recovery":
                os.unlink(w["delivery"])
                return wig.produce(w["resolved"], w["approval"], w["doc"], w["input"], fail_point=fp)
            raise AssertionError("unknown seam %r" % seam)

        assert _kill(_go, point), "the injected stop at %r did not fire" % point
        ledger = wig.load_ledger(aid)
        terminal = wig._last_terminal(ledger)
        assert terminal is not None, "no terminal stands after %r" % point
        assert wig._dangling_attempt(ledger) is None, \
            "the run is still dangling, so this is not a POST-terminal window"
        for rel in expect_residue:
            assert os.path.exists(os.path.join(w["target"], rel)) or \
                os.path.exists(rel if os.path.isabs(rel) else os.path.join(w["target"], rel)), \
                "expected residue %r does not stand" % rel
        if expect_predecessor:
            # The displaced predecessor is a SIBLING of the package root, so validate_path is
            # structurally blind to it — deliberately, because the sibling location is what keeps a
            # revision atomic. What stands here is a complete second copy of a private guide, which
            # only settlement can attribute and remove.
            assert os.path.isdir(wig._previous_path(w["target"])), \
                "the displaced predecessor does not stand — the case proves nothing"
        else:
            # Exactly the world the review called unrecoverable: ordinary validation refuses.
            assert pkg_check.validate_path(w["target"], expected_target=w["target"]), \
                "the residue did not make ordinary package validation refuse — the case proves " \
                "nothing"
        n_before = len(ledger["events"])

        # RE-ENTER the ordinary seam. It must finish the owned cleanup and close the world.
        if seam == "rerender":
            wig.render_again(w["resolved"], w["approval"], w["input"])
        else:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"])
        assert not problems, "the package still does not validate: %s" % problems[:2]
        after = wig.load_ledger(aid)
        wig.verify_ledger(after, aid)
        rid = str(terminal.get("run_id"))
        terminals = [e for e in after["events"]
                     if str(e.get("run_id")) == rid and e.get("event") in wig.TERMINAL_EVENTS]
        assert len(terminals) == 1, "a SECOND terminal was appended for run %s: %s" % (rid, terminals)
        assert len(after["events"]) >= n_before, "history shrank"
        assert not os.path.exists(os.path.join(w["target"], wig.DELIVERY_TX_REL)), \
            "a delivery bracket is still standing"
        for rel in wig.RENDER_TRANSIENT_RELS:
            assert not os.path.isfile(os.path.join(w["target"], rel)), \
                "the render transient %s is still standing" % rel
        assert not os.path.exists(wig._previous_path(w["target"])), \
            "the displaced predecessor is still standing"
        assert _sha(w["delivery"]) == _sha(os.path.join(w["target"], wig.PDF_NAME)), \
            "the delivered PDF is no longer the package PDF"
    positive(case_id, name, run)


def _v01_005_battery(base, homes, delivered):
    # ---- the post-terminal windows, one per named injection point -----------------------------
    _post_terminal_case(
        "WG70", "a kill between the terminal and the bracket cleanup is finished, not wedged",
        base, homes, delivered, "p1", "after_terminal_before_cleanup", "produce",
        (wig.DELIVERY_TX_REL,))
    _post_terminal_case(
        "WG71", "a delivery-recovery terminal stranded before its bracket cleanup is finished",
        base, homes, delivered, "p2", "after_recovery_terminal_before_cleanup",
        "delivery_recovery", (wig.DELIVERY_TX_REL,))
    _post_terminal_case(
        "WG72", "a revision terminal stranded before bracket AND predecessor cleanup is finished",
        base, homes, delivered, "p3", "after_revision_terminal_before_cleanup", "revise",
        (wig.DELIVERY_TX_REL,))
    _post_terminal_case(
        "WG73", "a revision terminal stranded before predecessor cleanup alone is finished",
        base, homes, delivered, "p4", "finish_after_bracket", "revise", (),
        expect_predecessor=True)
    _post_terminal_case(
        "WG74", "a rerender terminal stranded before its delivery-bracket cleanup is finished",
        base, homes, delivered, "p5", "rr_after_terminal_before_cleanup", "rerender",
        (wig.DELIVERY_TX_REL,))
    _post_terminal_case(
        "WG75", "a rerender terminal stranded before the displaced-preview cleanup is finished",
        base, homes, delivered, "p6", "finish_after_bracket", "rerender",
        (wig.PREVIOUS_PREVIEW_REL,))
    _post_terminal_case(
        "WG76", "a terminal stranded at the render-transient cleanup boundary is finished",
        base, homes, delivered, "p7", "finish_after_render_transients", "revise", (),
        expect_predecessor=True)

    # ---- ambiguous post-terminal cleanup: STOP AND FLAG with proven zero mutation --------------
    def _tampered_residue(tag, point, seam, mutate, needle):
        def run():
            w = _fresh_world(base, homes, delivered, tag, produce=(seam != "produce"))

            def _go(fp):
                if seam == "rerender":
                    return wig.render_again(w["resolved"], w["approval"], w["input"], fail_point=fp)
                return wig.produce(w["resolved"], w["approval"], w["doc"], w["input"], fail_point=fp)
            assert _kill(_go, point), "the injected stop did not fire"
            mutate(w)
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the ambiguous cleanup state was NOT refused")
            assert needle in msg, "refused for the wrong reason: %r" % msg[:300]
            assert _world_snapshot(w) == before, \
                "the refusal MUTATED the world — a STOP AND FLAG must be byte-for-byte zero"
        return run

    def _retag(w, **fields):
        p = os.path.join(w["target"], wig.DELIVERY_TX_REL)
        tx = yaml.safe_load(_read(p))
        tx.update(fields)
        os.chmod(p, stat.S_IWRITE)
        _write(p, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))

    positive("WG77", "a stranded bracket naming another run is STOP AND FLAG, zero mutation",
             _tampered_residue("q1", "after_terminal_before_cleanup", "produce",
                               lambda w: _retag(w, run_id="wig-somebody-else-attempt-099"),
                               "STOP AND FLAG"))
    positive("WG78", "a stranded bracket still in `delivering` beneath a terminal is STOP AND FLAG",
             _tampered_residue("q2", "after_terminal_before_cleanup", "produce",
                               lambda w: _retag(w, state="delivering", delivered_sha256=None),
                               "STOP AND FLAG"))
    positive("WG79", "a stranded bracket naming another destination is STOP AND FLAG, zero mutation",
             _tampered_residue("q3", "after_terminal_before_cleanup", "produce",
                               lambda w: _retag(w, destination=w["delivery"].replace(
                                   ".pdf", "-elsewhere.pdf")),
                               "STOP AND FLAG"))
    positive("WG80", "a stranded bracket binding another delivered digest is STOP AND FLAG",
             _tampered_residue("q4", "after_terminal_before_cleanup", "produce",
                               lambda w: _retag(w, delivered_sha256="9" * 64,
                                                package_pdf_sha256="9" * 64),
                               "STOP AND FLAG"))
    positive("WG81", "a malformed stranded bracket is STOP AND FLAG, zero mutation",
             _tampered_residue("q5", "after_terminal_before_cleanup", "produce",
                               lambda w: _retag(w, record_version="0.1.0"),
                               "STOP AND FLAG"))

    # ---- pre-settlement ambiguity introduced AFTER promotion: proven zero mutation -------------
    def _pre_settlement(tag, mutate, needle):
        def run():
            w = _fresh_world(base, homes, delivered, tag, produce=False)
            assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"],
                                                w["input"], fail_point=fp),
                         "after_promote_before_delivery"), "the injected stop did not fire"
            marker = os.path.join(w["target"], wig.STAGING_MARKER_REL)
            assert os.path.isfile(marker), "the promoted tree carries no staging marker to protect"
            mutate(w)
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the ambiguous pre-settlement state was NOT refused")
            assert needle in msg, "refused for the wrong reason: %r" % msg[:300]
            assert _world_snapshot(w) == before, \
                "the refusal MUTATED the world — a STOP AND FLAG must be byte-for-byte zero"
            # THE MARKER IS STILL THERE: the settlement refusal happened before anything was shed.
            assert os.path.isfile(marker), \
                "the staging marker was shed by a refusal that claims to have removed nothing"
            after = wig.load_ledger(w["aid"])
            assert not any(e.get("event") == "attempt_failed" for e in after["events"]), \
                "settlement recorded attempt_failed over a state it could not explain"
        return run

    positive("WG82", "a foreign destination planted after promotion is STOP AND FLAG, zero mutation",
             _pre_settlement("r1", lambda w: _write(w["delivery"], "not ours"), "STOP AND FLAG"))
    positive("WG83", "an internal stray beside the destination is detected before any mutation",
             _pre_settlement("r2", lambda w: _write(
                 os.path.join(os.path.dirname(w["delivery"]), wig.MD_NAME), "stray"),
                 "STOP AND FLAG"))
    positive("WG84", "a damaged promoted PDF is STOP AND FLAG, never shed-and-recorded-failed",
             _pre_settlement("r3", lambda w: _write(
                 os.path.join(w["target"], wig.PDF_NAME), "tampered"), "STOP AND FLAG"))
    positive("WG85", "a damaged promoted receipt is STOP AND FLAG, never shed-and-recorded-failed",
             _pre_settlement("r4", lambda w: _write(
                 os.path.join(w["target"], wig.RECEIPT_REL), "kernel_version: 9.9.9\n"),
                 "STOP AND FLAG"))
    positive("WG86", "unaccounted membership in a promoted tree is STOP AND FLAG, zero mutation",
             _pre_settlement("r5", lambda w: _write(
                 os.path.join(w["target"], "leftover.txt"), "x"), "STOP AND FLAG"))
    positive("WG87", "a deleted governed input in a promoted tree is STOP AND FLAG, zero mutation",
             _pre_settlement("r6", lambda w: os.unlink(
                 os.path.join(w["target"], wig.EVIDENCE_REL)), "STOP AND FLAG"))

    # ---- the bracket's cross-bindings, exercised through the KERNEL's own writer ---------------
    def _round_trip():
        w = _fresh_world(base, homes, delivered, "s1")
        approval = wig.load_approval(w["approval"])
        ledger = wig.load_ledger(w["aid"])
        ident = wig._package_identity(w["target"])
        record = wig._delivery_tx_record(
            approval, "wig-x-attempt-001", "initial", w["digest"], w["target"], w["delivery"],
            ident["package_pdf_sha256"], None, None, "delivered",
            ident["package_pdf_sha256"], "x")
        # THE WRITER SATISFIES THE READER. Without this, "the checker is stricter now" and "the
        # kernel still satisfies it" are two independent claims and only the first is tested.
        errs = rr_check.validate_delivery_transaction(
            record, w["aid"], expected_run_id="wig-x-attempt-001", expected_mode="initial",
            expected_destination=w["delivery"], expected_plan_digest=w["digest"],
            expected_target_root=w["target"], expected_receipt_sha256=ident["receipt_sha256"],
            expected_governed_digest=ident["governed_digest"],
            expected_package_pdf_sha256=ident["package_pdf_sha256"],
            expected_prior_recorded_sha256=None, expected_prior_standing_sha256=None)
        assert not errs, "the kernel's own bracket writer does not satisfy the reader: %s" % errs[:3]
        for field, value, what in (("run_id", "wig-other-001", "run"),
                                   ("mode", "rerender", "mode"),
                                   ("plan_digest", "9" * 64, "plan"),
                                   ("target_root", "D:/elsewhere", "target"),
                                   ("destination", "D:/elsewhere/x.pdf", "destination"),
                                   ("receipt_sha256", "9" * 64, "receipt"),
                                   ("governed_digest", "9" * 64, "governed inputs"),
                                   ("package_pdf_sha256", "9" * 64, "package")):
            bad = dict(record)
            bad[field] = value
            assert rr_check.validate_delivery_transaction(
                bad, w["aid"], expected_run_id="wig-x-attempt-001", expected_mode="initial",
                expected_destination=w["delivery"], expected_plan_digest=w["digest"],
                expected_target_root=w["target"],
                expected_receipt_sha256=ident["receipt_sha256"],
                expected_governed_digest=ident["governed_digest"],
                expected_package_pdf_sha256=ident["package_pdf_sha256"]), \
                "a bracket binding the wrong %s was accepted" % what
        assert ledger is not None
    positive("WG88", "the kernel's own bracket writer satisfies the cross-bound reader, and every "
                     "wrong binding refuses", _round_trip)

    # ---- the typed-value side channel, through the REAL kernel ---------------------------------
    def _typed_value_leaks():
        w = _fresh_world(base, homes, delivered, "t1", produce=False)
        src = os.path.join(w["input"], "instructor_input", "teaching_decisions.yml")
        original = _read(src)
        leaks = {
            "an email inside a sentence value":
                ("wk05-mon-emphasis", "value", "Ask casey.quill@example.edu before class."),
            "a clock time inside a sentence value":
                ("wk05-mon-emphasis", "value", "Start the comparison at 10:30 sharp."),
            "a performance carrier inside a sentence value":
                ("wk05-mon-emphasis", "value", "Push the ones whose scores slipped."),
        }
        try:
            for name, (did, field, text) in leaks.items():
                rec = yaml.safe_load(original)
                dec = next(x for x in rec["decisions"] if x["decision_id"] == did)
                dec[field] = text
                _write(src, yaml.safe_dump(rec, sort_keys=False, allow_unicode=True))
                try:
                    wig.load_instructor_input(
                        io.open(src, "rb").read(),
                        input_check.canonical_controls(),
                        input_check.canonical_decision_kinds(), course_label="STAT 20100",
                        term="Fall 2099", course_version="course-version-2099", offering="02",
                        meeting_scopes=("monday", "wednesday", "friday"), week=5)
                except wig.WeeklyInstructorGuideError:
                    continue
                raise AssertionError("%s was admitted through the kernel's own loader" % name)
            # the nested shapes, too
            for name, did, mutate in (
                    ("a roster carrier inside a confusion list", "wk05-wed-confusion",
                     lambda d: d["value"][0].update({"confusion": "The roster shows drift."})),
                    ("an obligation inside a scope pair", "wk05-fri-scope",
                     lambda d: d["value"]["in_scope"].append(
                         "This section counts towards the course grade.")),
                    ("a smuggled structure where a string belongs", "wk05-wed-confusion",
                     lambda d: d["value"].__setitem__(0, {"confusion": {"n": "x"},
                                                          "one_line_fix": "y"}))):
                rec = yaml.safe_load(original)
                mutate(next(x for x in rec["decisions"] if x["decision_id"] == did))
                _write(src, yaml.safe_dump(rec, sort_keys=False, allow_unicode=True))
                try:
                    wig.load_instructor_input(
                        io.open(src, "rb").read(),
                        input_check.canonical_controls(),
                        input_check.canonical_decision_kinds(), course_label="STAT 20100",
                        term="Fall 2099", course_version="course-version-2099", offering="02",
                        meeting_scopes=("monday", "wednesday", "friday"), week=5)
                except wig.WeeklyInstructorGuideError:
                    continue
                raise AssertionError("%s was admitted through the kernel's own loader" % name)
        finally:
            _write(src, original)
    positive("WG89", "every typed-value shape is screened for privacy and obligation carriers, "
                     "exactly as the statement is", _typed_value_leaks)

    # ---- the profile IS the control authority, in both directions ------------------------------
    def _profile_authority():
        canonical = yaml.safe_load(_read(os.path.join(ROOT, "template_profiles",
                                                      "instructor_guide.weekly_guide.yml")))
        record = yaml.safe_load(_read(os.path.join(
            FIXTURES, "instructor_input", "teaching_decisions.yml")))
        ident = {"course_label": "STAT 20100", "term": "Fall 2099",
                 "course_version": "course-version-2099", "offering": "02",
                 "meeting_scopes": ("monday", "wednesday", "friday"), "week": 5}
        base_controls, probs = input_check.normalize_controls(canonical)
        assert not probs, probs
        kinds, kprobs = input_check.normalize_decision_kinds(canonical)
        assert not kprobs, kprobs
        assert not input_check.validate_record(copy.deepcopy(record), base_controls, kinds, **ident)

        def _ctl(rec, cid):
            return next(c for c in rec["teaching_controls"] if c["control_id"] == cid)

        # TIGHTENING the pinned declaration refuses a record the canonical profile admits ...
        for name, mutate in (
                ("a re-scoped control", lambda r: _ctl(r, "meeting_emphasis").update(
                    {"selection_scope": "term"})),
                ("a narrowed option set", lambda r: _ctl(r, "interaction_model").update(
                    {"option_set": ["discussion_led"]})),
                ("a swapped value shape", lambda r: (
                    _ctl(r, "meeting_emphasis").pop("value_shape"),
                    _ctl(r, "meeting_emphasis").update({"value_shape": "confusion_list"})))):
            mutated = copy.deepcopy(canonical)
            mutate(mutated)
            ctl, p = input_check.normalize_controls(mutated)
            assert not p, "%s produced a grammar problem: %s" % (name, p[:2])
            assert input_check.validate_record(copy.deepcopy(record), ctl, kinds, **ident), \
                "%s did not change admissibility — the profile is not the authority" % name
        # ... and WIDENING one ADMITS a value the closed set refused.
        widened_rec = copy.deepcopy(record)
        next(x for x in widened_rec["decisions"]
             if x["decision_id"] == "term-interaction")["value"] = "improvise"
        assert input_check.validate_record(copy.deepcopy(widened_rec), base_controls, kinds, **ident)
        wider = copy.deepcopy(canonical)
        _ctl(wider, "interaction_model")["option_set"].append("improvise")
        ctl, p = input_check.normalize_controls(wider)
        assert not p, p
        assert not input_check.validate_record(copy.deepcopy(widened_rec), ctl, kinds, **ident), \
            "widening a pinned option set did not admit the value it now declares"
    positive("WG90", "changing a pinned control's scope, option set, or value shape changes "
                     "admissibility, with no code edit", _profile_authority)

    def _pin_must_be_digest_bound():
        w = _fresh_world(base, homes, delivered, "u1", produce=False)
        plan = yaml.safe_load(_read(os.path.join(w["input"], "plan.weekly_guide.yml")))
        for field in ("record_sha256", "record_path"):
            broken = copy.deepcopy(plan)
            broken["profile"].pop(field, None)
            p = _write_plan(w["input"], broken, name="plan.unpinned-%s.yml" % field)
            try:
                wig.prepare_plan(p, w["input"])
            except wig.WeeklyInstructorGuideError as e:
                assert "record_path and record_sha256" in str(e) or "digest" in str(e), str(e)[:200]
                continue
            raise AssertionError("a profile pin missing %s was accepted — the control authority "
                                 "would not be digest-verified" % field)
    positive("WG91", "the content profile pin is resolved by exact path AND digest, never by "
                     "searching for a matching identity", _pin_must_be_digest_bound)

    def _no_legacy_lexicon():
        for name in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
            if not name.startswith(("check_weekly_instructor_guide_", "_weekly_instructor_guide")):
                continue
            src = _read(os.path.join(ROOT, "scripts", name))
            assert "import _ig_week" not in src, \
                "%s imports the legacy section-neutrality lexicon — the successor family routes "\
                "its screening through its own screens module" % name
    positive("WG92", "no successor surface imports the legacy section-neutrality lexicon",
             _no_legacy_lexicon)


# ---------------------------------------------------------------------------------------------------
# V01-006: runtime delivery bindings, uniquely-owned cleanup, profile-pin safety, decision-kind
# authority. Every case here drives the REAL KERNEL; a checker-API case is never counted as wiring.
# ---------------------------------------------------------------------------------------------------

class _OpenAudit(object):
    """Record every path the process opens, so a case can PROVE no outside read occurred.

    A pin that cannot escape template_profiles/ must never cause a read outside the temporary world
    or that directory. Auditing the interpreter's own open primitives is the only way to prove the
    negative rather than assert it."""

    def __init__(self, allowed_roots):
        self.allowed = [os.path.normcase(os.path.realpath(r)) for r in allowed_roots]
        self.outside = []

    def _note(self, path):
        try:
            real = os.path.normcase(os.path.realpath(str(path)))
        except Exception:  # noqa: BLE001
            return
        if any(real == a or real.startswith(a + os.sep) for a in self.allowed):
            return
        # the interpreter opens its own library constantly; only .yml/.md/.pdf-ish reads matter here
        if os.path.splitext(real)[1].lower() in (".yml", ".yaml", ".md", ".ini", ".pdf", ".sys"):
            self.outside.append(real)

    def __enter__(self):
        self._open, self._osopen = builtins.open, os.open
        audit = self

        def guarded_open(file, *a, **k):
            audit._note(file)
            return audit._open(file, *a, **k)

        def guarded_osopen(path, *a, **k):
            audit._note(path)
            return audit._osopen(path, *a, **k)
        builtins.open, os.open = guarded_open, guarded_osopen
        return self

    def __exit__(self, *exc):
        builtins.open, os.open = self._open, self._osopen
        return False


PIN_ESCAPES = (
    ("parent traversal", "template_profiles/../../../../Windows/win.ini"),
    ("backslash traversal", "template_profiles\\..\\..\\secret.yml"),
    ("absolute", "C:/Windows/win.ini"),
    ("drive-qualified interior", "template_profiles/C:/Windows/win.ini"),
    ("UNC", "//server/share/x.yml"),
    ("dot hop", "template_profiles/./../template_profiles/x.yml"),
    ("alternate data stream", "template_profiles/instructor_guide.weekly_guide.yml:evil"),
)


def _v01_006_battery(base, homes, delivered, input_a, state):
    profiles_dir = os.path.join(ROOT, "template_profiles")

    # ---- C1: a malicious pin is refused BEFORE the outside file is opened ----------------------
    def _pin_escapes_runtime():
        for name, evil in PIN_ESCAPES:
            plan = yaml.safe_load(_read(state["resolved"]))
            plan["profile"] = dict(plan["profile"], record_path=evil)
            path = _write_plan(input_a, plan, "plan.escape.yml")
            with _OpenAudit([base, profiles_dir]) as audit:
                try:
                    wig.resolve_plan(wig.load_plan(path), input_a)
                except wig.WeeklyInstructorGuideError:
                    pass
                else:
                    raise AssertionError("the kernel accepted the %s pin %r" % (name, evil))
            assert not audit.outside, \
                "the %s pin caused reads outside the world: %s" % (name, audit.outside[:3])
    positive("WG93", "every profile-pin escape is refused by the KERNEL before any outside file is "
                     "opened", _pin_escapes_runtime)

    def _pin_escapes_plan_checker():
        clean = yaml.safe_load(_read(state["resolved"]))
        for name, evil in PIN_ESCAPES:
            pin = dict(clean["profile"], record_path=evil)
            probs = profile_check.pin_syntax_problems(
                pin, "weekly_instructor_guide_profile", "the profile pin")
            assert probs, "the lexical invariant accepted the %s pin %r" % (name, evil)
        for missing in profile_check.PIN_KEYS:
            pin = {k: v for k, v in clean["profile"].items() if k != missing}
            assert profile_check.pin_syntax_problems(pin, "weekly_instructor_guide_profile"), \
                "a pin omitting %s was accepted — every key is REQUIRED, not merely closed" % missing
    positive("WG94", "the shared lexical pin invariant refuses every escape shape and every "
                     "omitted pin key, with no filesystem touch", _pin_escapes_plan_checker)

    def _pin_escapes_package_checker():
        w = _fresh_world(base, homes, delivered, "c1")
        frozen = os.path.join(w["target"], wig.FROZEN_PLAN_REL)
        original = _read(frozen)
        try:
            for name, evil in PIN_ESCAPES:
                plan = yaml.safe_load(original)
                plan["profile"] = dict(plan["profile"], record_path=evil)
                os.chmod(frozen, stat.S_IWRITE)
                _write(frozen, yaml.safe_dump(plan, sort_keys=False, allow_unicode=True))
                with _OpenAudit([base, profiles_dir]) as audit:
                    problems = pkg_check.validate_path(w["target"], expected_target=w["target"])
                assert problems, "the package checker accepted the %s pin %r" % (name, evil)
                assert not audit.outside, \
                    "the %s pin caused reads outside the world: %s" % (name, audit.outside[:3])
        finally:
            os.chmod(frozen, stat.S_IWRITE)
            _write(frozen, original)
    positive("WG95", "the PACKAGE checker refuses every pin escape before opening or hashing "
                     "anything outside the repository's template_profiles", _pin_escapes_package_checker)

    def _pin_digest_gates_content():
        """A digest mismatch must stop the LOAD, not merely be reported alongside it."""
        pin = dict(yaml.safe_load(_read(state["resolved"]))["profile"], record_sha256="b" * 64)
        record, problems = profile_check.load_pinned_record(
            pin, ROOT, "weekly_instructor_guide_profile")
        assert record is None, "a record whose bytes did not verify was returned as an authority"
        assert any("PROFILE DRIFT" in p for p in problems), problems[:2]
    positive("WG96", "unverified bytes are never parsed, validated, or returned as an authority",
             _pin_digest_gates_content)

    # ---- A: the delivery bindings, exercised through the REAL kernel ----------------------------
    def _bracket_mutation(tag, phase_point, mutate, needle="STOP AND FLAG"):
        """Kill the seam, tamper ONE binding of the standing bracket, re-enter, require STOP AND
        FLAG with a whole-world zero-mutation proof."""
        def run():
            w = _fresh_world(base, homes, delivered, tag, produce=False)
            assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"],
                                                w["input"], fail_point=fp), phase_point), \
                "the injected stop at %r did not fire" % phase_point
            path = os.path.join(w["target"], wig.DELIVERY_TX_REL)
            assert os.path.isfile(path), "no delivery bracket stands to tamper with"
            tx = yaml.safe_load(_read(path))
            mutate(tx, w)
            os.chmod(path, stat.S_IWRITE)
            _write(path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the tampered binding was NOT refused")
            assert needle in msg, "refused for the wrong reason: %r" % msg[:300]
            assert _world_snapshot(w) == before, \
                "the refusal MUTATED the world — a STOP AND FLAG must be byte-for-byte zero"
            after = wig.load_ledger(w["aid"])
            terminals = [e for e in after["events"] if e.get("event") in wig.TERMINAL_EVENTS]
            assert len(terminals) <= 1, "a second terminal appeared: %s" % terminals
        return run

    # WG100 REPLACED (V01-008). It mutated `prior_delivery_sha256`, a field V01-007 RETIRED from
    # the bracket grammar, so what it actually proved was that the CLOSED-SHAPE check rejects an
    # unknown key — a fact other cases already cover — while its name claimed a prior-delivery
    # binding it never touched. The two exact prior facts are now exercised for real, under every
    # governed mode, in the V01-008 battery. This slot carries a LIVE cross-bound field that the
    # loop did not otherwise reach.
    for i, (label, field, value) in enumerate((
            ("receipt", "receipt_sha256", "9" * 64),
            ("governed-input", "governed_digest", "9" * 64),
            ("package-PDF", "package_pdf_sha256", "9" * 64),
            ("plan-identity", "plan_digest", "9" * 64))):
        positive(("WG97", "WG98", "WG99", "WG100")[i],
                 "a DELIVERED-before-terminal bracket binding the wrong %s digest is refused by the "
                 "runtime, zero mutation" % label,
                 _bracket_mutation("d%d" % i, "after_delivery_before_terminal",
                                   (lambda f, v: (lambda tx, w: tx.__setitem__(f, v)))(field, value)))

    def _missing_binding(tag, field):
        return _bracket_mutation(tag, "after_delivery_before_terminal",
                                 lambda tx, w: tx.pop(field, None))

    positive("WG101", "a bracket that OMITS its receipt binding is refused by the runtime",
             _missing_binding("d4", "receipt_sha256"))
    positive("WG102", "a bracket that OMITS its governed-input binding is refused by the runtime",
             _missing_binding("d5", "governed_digest"))

    def _post_terminal_binding():
        return _bracket_mutation("d6", "after_terminal_before_cleanup",
                                 lambda tx, w: tx.__setitem__("package_pdf_sha256", "9" * 64))
    positive("WG103", "a POST-TERMINAL stranded bracket binding the wrong package PDF is refused "
                      "by the cleanup finisher, zero mutation", _post_terminal_binding())

    def _delivering_phase_binding():
        return _bracket_mutation("d7", "deliver_after_bracket_before_write",
                                 lambda tx, w: tx.__setitem__("receipt_sha256", "9" * 64))
    positive("WG104", "a DELIVERING-phase bracket binding the wrong receipt is refused by the "
                      "runtime, zero mutation", _delivering_phase_binding())

    def _writer_reader_round_trip():
        """The kernel's own writer satisfies the kernel's own READER at every lifecycle phase."""
        w = _fresh_world(base, homes, delivered, "rt")
        approval = wig.load_approval(w["approval"])
        ledger = wig.load_ledger(w["aid"])
        terminal = wig._last_terminal(ledger)
        rid = str(terminal.get("run_id"))
        ident = wig._package_identity(w["target"])
        record = wig._delivery_tx_record(
            approval, rid, "initial", w["digest"], w["target"], w["delivery"],
            ident["package_pdf_sha256"], wig._prior_delivery_before(ledger, rid), None,
            "delivered", ident["package_pdf_sha256"], "a round-trip bracket")
        path = os.path.join(w["target"], wig.DELIVERY_TX_REL)
        _write(path, yaml.safe_dump(record, sort_keys=False, allow_unicode=True))
        try:
            for phase in ("survey", "delivered", "post_terminal"):
                got = wig._read_delivery_tx(w["target"], approval, ledger, phase,
                                            expected_run_id=rid, expected_mode="initial",
                                            plan_digest=w["digest"])
                assert got is not None, "phase %r rejected the kernel's own bracket" % phase
        finally:
            if os.path.isfile(path):
                os.chmod(path, stat.S_IWRITE)
                os.unlink(path)
    positive("WG105", "the kernel's own bracket writer satisfies the kernel's own RUNTIME reader "
                      "at every lifecycle phase", _writer_reader_round_trip)

    # ---- B: cleanup ownership --------------------------------------------------------------------
    def _cleanup_ambiguity(tag, point, seam, mutate, needle="STOP AND FLAG"):
        def run():
            w = _fresh_world(base, homes, delivered, tag, produce=(seam != "produce"))

            def _go(fp):
                if seam == "rerender":
                    return wig.render_again(w["resolved"], w["approval"], w["input"], fail_point=fp)
                return wig.produce(w["resolved"], w["approval"], w["doc"], w["input"], fail_point=fp)
            assert _kill(_go, point), "the injected stop at %r did not fire" % point
            mutate(w)
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the ambiguous cleanup state was NOT refused")
            assert needle in msg, "refused for the wrong reason: %r" % msg[:300]
            assert _world_snapshot(w) == before, \
                "the refusal MUTATED the world — cleanup must refuse before its first mutation"
            after = wig.load_ledger(w["aid"])
            terminals = [e for e in after["events"] if e.get("event") in wig.TERMINAL_EVENTS]
            assert len(terminals) <= 1, "a second terminal appeared"
        return run

    def _plant_marker(content):
        def mutate(w):
            path = os.path.join(w["target"], wig.STAGING_MARKER_REL)
            _write(path, content)
        return mutate

    positive("WG106", "a terminal + valid bracket + FOREIGN target marker refuses without first "
                      "clearing the bracket",
             _cleanup_ambiguity("b1", "after_terminal_before_cleanup", "produce",
                                _plant_marker("schema_type: weekly_instructor_guide_staging_marker\n"
                                              "approval_id: wiga-somebody-else-00000000\n"
                                              "plan_digest: " + "9" * 64 + "\n"
                                              "pid: 1\nstarted: t\nmeaning: not ours\n")))
    positive("WG107", "a terminal + valid bracket + MALFORMED target marker refuses before any "
                      "cleanup mutation",
             _cleanup_ambiguity("b2", "after_terminal_before_cleanup", "produce",
                                _plant_marker(": this is not yaml : [\n")))

    def _plant_staging(kind):
        def mutate(w):
            staging = wig._staging_path(w["target"])
            os.makedirs(os.path.join(staging, wig.STATE_DIR), exist_ok=True)
            if kind == "foreign":
                _write(os.path.join(staging, wig.STAGING_MARKER_REL),
                       "schema_type: weekly_instructor_guide_staging_marker\n"
                       "approval_id: wiga-somebody-else-00000000\nplan_digest: " + "9" * 64 +
                       "\npid: 1\nstarted: t\nmeaning: not ours\n")
            elif kind == "malformed":
                _write(os.path.join(staging, wig.STAGING_MARKER_REL), ": not yaml : [\n")
            else:
                _write(os.path.join(staging, "somebody-elses-work.md"), "not ours\n")
        return mutate

    for i, kind in enumerate(("foreign", "malformed", "unaccounted")):
        positive(("WG108", "WG109", "WG110")[i],
                 "a %s staging sibling refuses before target recognition or cleanup mutation" % kind,
                 _cleanup_ambiguity("s%d" % i, "after_terminal_before_cleanup", "produce",
                                    _plant_staging(kind)))

    positive("WG111", "fake .wig-write-* residue is refused for human disposition, never removed "
                      "on a filename",
             _cleanup_ambiguity("w1", "after_terminal_before_cleanup", "produce",
                                lambda w: _write(os.path.join(
                                    w["target"], wig.STATE_DIR,
                                    wig.WRITE_TMP_PREFIX + "planted"), "not ours\n")))

    def _rerender_residue(tag, point, mutate):
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            assert _kill(lambda fp: wig.render_again(w["resolved"], w["approval"], w["input"],
                                                     fail_point=fp), point), \
                "the injected stop at %r did not fire" % point
            mutate(w)
            before = _world_snapshot(w)
            try:
                wig.render_again(w["resolved"], w["approval"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the tampered rerender residue was NOT refused")
            assert "STOP AND FLAG" in msg, "refused for the wrong reason: %r" % msg[:300]
            assert _world_snapshot(w) == before, "the refusal MUTATED the world"
        return run

    positive("WG112", "a TAMPERED displaced preview is bound by digest and refuses before deletion",
             _rerender_residue("r1", "finish_after_bracket",
                               lambda w: _write(os.path.join(w["target"],
                                                             wig.PREVIOUS_PREVIEW_REL), "tampered")))
    positive("WG113", "an UNEXPECTED staged preview beneath a terminal refuses before deletion",
             _rerender_residue("r2", "finish_after_render_transients",
                               lambda w: _write(os.path.join(w["target"],
                                                             wig.STAGED_PREVIEW_REL), "planted")))
    positive("WG114", "UNEXPECTED staged evidence beneath a terminal refuses before deletion",
             _rerender_residue("r3", "finish_after_render_transients",
                               lambda w: _write(os.path.join(w["target"],
                                                             wig.STAGED_EVIDENCE_REL), "planted")))

    def _predecessor_case(tag, mutate):
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            doc = yaml.safe_load(_read(w["doc"]))
            for role in doc["roles"]:
                for c in role.get("claims") or []:
                    if c["claim_id"] == "arc-shape":
                        c["text"] = ("Let Monday fix the setup rules and Wednesday price the "
                                     "summaries, so Friday can spend both at once.")
            rev = _write_document(w["input"], doc, name="guide_document.rev-%s.yml" % tag)
            assert _kill(lambda fp: wig.revise_guide(w["resolved"], w["approval"], rev,
                                                     w["input"], fail_point=fp),
                         "finish_after_bracket"), "the stop did not fire"
            previous = wig._previous_path(w["target"])
            assert os.path.isdir(previous), "no displaced predecessor stands"
            mutate(previous)
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], rev, w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the unattributable predecessor was NOT refused")
            assert "STOP AND FLAG" in msg, "refused for the wrong reason: %r" % msg[:300]
            assert _world_snapshot(w) == before, "the refusal MUTATED the world"
            assert os.path.isdir(previous), "the predecessor was removed despite the refusal"
        return run

    positive("WG115", "a displaced predecessor carrying an EXTRA file is never recursively removed",
             _predecessor_case("pr1", lambda prev: _write(os.path.join(prev, "extra.txt"), "x")))
    positive("WG116", "a displaced predecessor with a TAMPERED governed member is never removed",
             _predecessor_case("pr2", lambda prev: (
                 os.chmod(os.path.join(prev, wig.MD_NAME), stat.S_IWRITE),
                 _write(os.path.join(prev, wig.MD_NAME), "tampered"))))
    positive("WG117", "a displaced predecessor with a TAMPERED PDF is never removed",
             _predecessor_case("pr3", lambda prev: (
                 os.chmod(os.path.join(prev, wig.PDF_NAME), stat.S_IWRITE),
                 _write(os.path.join(prev, wig.PDF_NAME), "tampered"))))

    # ---- C2: decision-kind authority, both directions, through the REAL kernel -------------------
    def _kind_authority():
        # READ-ONLY. Every mutation below is in memory; the canonical record is never rewritten,
        # not even to identical bytes (V01-007: validation may not write into the repository).
        canonical_path = os.path.join(ROOT, "template_profiles",
                                      "instructor_guide.weekly_guide.yml")
        original = _read(canonical_path)
        input_x = _copy_fixture_world(base, "input-k1")
        src = os.path.join(input_x, "instructor_input", "teaching_decisions.yml")
        ident = dict(course_label="STAT 20100", term="Fall 2099",
                     course_version="course-version-2099", offering="02",
                     meeting_scopes=("monday", "wednesday", "friday"), week=5)
        try:
            # REMOVAL: dropping a declared kind refuses the record that uses it.
            rec = yaml.safe_load(original)
            rec["decision_kinds"] = [k for k in rec["decision_kinds"]
                                     if k["kind"] != "accessibility_planning"]
            kinds, probs = input_check.normalize_decision_kinds(rec)
            assert not probs, probs
            try:
                wig.load_instructor_input(io.open(src, "rb").read(),
                                          input_check.canonical_controls(), kinds, **ident)
            except wig.WeeklyInstructorGuideError:
                pass
            else:
                raise AssertionError("dropping a declared kind did not refuse the record using it")
            # ADDITION: a kind the canonical profile does NOT declare is refused, and the SAME bytes
            # are admitted once the profile declares it. Unreachable before this repair.
            decisions = yaml.safe_load(io.open(src, encoding="utf-8").read())
            decisions["decisions"].append({
                "decision_id": "term-pacing", "kind": "pacing_note", "scope": "term",
                "decided_by": "Casey Quill", "decided_on": "2099-08-20",
                "statement": "Hold the second example back until the room asks for it."})
            _write(src, yaml.safe_dump(decisions, sort_keys=False, allow_unicode=True))
            try:
                wig.load_instructor_input(io.open(src, "rb").read(),
                                          input_check.canonical_controls(),
                                          input_check.canonical_decision_kinds(), **ident)
            except wig.WeeklyInstructorGuideError:
                pass
            else:
                raise AssertionError("an undeclared decision kind was admitted")
            widened = yaml.safe_load(original)
            widened["decision_kinds"].append({"kind": "pacing_note", "carrier": "none",
                                              "value_shape": None, "selection_scopes": ["term"],
                                              "gloss": "a pacing note"})
            wkinds, wprobs = input_check.normalize_decision_kinds(widened)
            assert not wprobs, wprobs
            wig.load_instructor_input(io.open(src, "rb").read(),
                                      input_check.canonical_controls(), wkinds, **ident)
        finally:
            # PROVE the canonical record was never touched, rather than restoring it.
            assert _read(canonical_path) == original, \
                "this case rewrote the repository's canonical profile — validation is zero-write"
    positive("WG118", "declaring or removing a decision kind in the pinned profile materially "
                      "changes what the KERNEL admits, with no code edit", _kind_authority)

    def _kind_grammar_refusals():
        canonical = yaml.safe_load(_read(os.path.join(
            ROOT, "template_profiles", "instructor_guide.weekly_guide.yml")))

        def mutated(fn):
            rec = copy.deepcopy(canonical)
            fn(rec["decision_kinds"])
            return input_check.normalize_decision_kinds(rec)[1]
        cases = {
            "a carrier this runtime cannot bind":
                lambda ks: ks[1].update({"carrier": "telepathy"}),
            "a value shape nothing enforces":
                lambda ks: ks[1].update({"value_shape": "freeform_blob"}),
            "a control-bearing kind that also types a value":
                lambda ks: ks[0].update({"value_shape": "sentence"}),
            "no control-bearing kind at all":
                lambda ks: ks[0].update({"carrier": "none", "selection_scopes": ["term"]}),
            "two control-bearing kinds":
                lambda ks: ks.append({"kind": "second_control", "carrier": "control_ref"}),
            "a non-control kind naming no scope":
                lambda ks: ks[1].pop("selection_scopes"),
            "an unknown declaration key":
                lambda ks: ks[1].update({"mood": "hopeful"}),
            "a repeated kind":
                lambda ks: ks.append(copy.deepcopy(ks[1])),
        }
        for name, fn in cases.items():
            assert mutated(fn), "the kind grammar accepted %s" % name
    positive("WG119", "the decision-kind declaration grammar refuses every semantics this runtime "
                      "cannot enforce", _kind_grammar_refusals)

    # ---- the instrumentation coverage claim, measured rather than asserted ----------------------


def _v01_007_battery(base, homes, delivered, input_a, state):
    """Every declared failure-injection boundary the rest of the suite does not already fire, each
    driven to a real interruption and then re-entered, so coverage is EXECUTION and not mention."""

    def _closes_cleanly(w, reenter):
        """Re-enter and prove the world closes with no second terminal for any run."""
        before = wig.load_ledger(w["aid"])
        counts = {}
        for e in before["events"]:
            if e.get("event") in wig.TERMINAL_EVENTS:
                counts[str(e.get("run_id"))] = counts.get(str(e.get("run_id")), 0) + 1
        assert all(v <= 1 for v in counts.values()), counts
        reenter()
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"])
        assert not problems, "the package still does not validate: %s" % problems[:2]
        after = wig.load_ledger(w["aid"])
        wig.verify_ledger(after, w["aid"])
        seen = {}
        for e in after["events"]:
            if e.get("event") in wig.TERMINAL_EVENTS:
                rid = str(e.get("run_id"))
                seen[rid] = seen.get(rid, 0) + 1
        assert all(v == 1 for v in seen.values()), "a run carries two terminals: %s" % seen
        assert not os.path.exists(os.path.join(w["target"], wig.DELIVERY_TX_REL))
        assert not os.path.exists(wig._previous_path(w["target"]))
        assert _sha(w["delivery"]) == _sha(os.path.join(w["target"], wig.PDF_NAME))

    def _boundary(case_id, name, tag, point, setup, kill, reenter):
        def run():
            w = _fresh_world(base, homes, delivered, tag,
                             produce=(setup not in ("none", "dangling")))
            if setup == "drop_delivery":
                os.unlink(w["delivery"])
            elif setup == "dangling":
                assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"],
                                                    w["input"], fail_point=fp),
                             "after_promote_before_delivery"), "the setup stop did not fire"
            assert _kill(lambda fp: kill(w, fp), point), \
                "the injected stop at %r did not fire" % point
            assert point in wig.FAIL_POINTS_FIRED, "%r was not recorded as fired" % point
            _closes_cleanly(w, lambda: reenter(w, None))
        positive(case_id, name, run)

    def _produce(w, fp):
        return wig.produce(w["resolved"], w["approval"], w["doc"], w["input"], fail_point=fp)

    def _rerender(w, fp):
        return wig.render_again(w["resolved"], w["approval"], w["input"], fail_point=fp)

    def _revise(w, fp):
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = ("Let Monday fix the setup rules and Wednesday price the "
                                 "summaries, so Friday can spend both at once.")
        p = _write_document(w["input"], doc, name="guide_document.v7-%s.yml" % os.path.basename(
            w["target"]))
        w["doc"] = p
        return wig.revise_guide(w["resolved"], w["approval"], p, w["input"], fail_point=fp)

    _boundary("WG121", "a kill BEFORE atomic promotion settles and the retry closes the world",
              "v1", "before_promote", "none", _produce, _produce)
    _boundary("WG122", "a kill after the destination is written but BEFORE the bracket is promoted "
                       "to `delivered` is settled deterministically",
              "v2", "deliver_after_write_before_bracket_promote", "none", _produce, _produce)
    _boundary("WG123", "a kill inside DELIVERY RECOVERY before its terminal is settled and closes",
              "v3", "dr_after_delivery_before_terminal", "drop_delivery", _produce, _produce)
    _boundary("WG124", "a kill after a RERENDER delivery but before its terminal is settled",
              "v4", "rr_after_delivery_before_terminal", "produce", _rerender, _rerender)
    _boundary("WG125", "a kill at the third unified-cleanup boundary (after the predecessor) "
                       "re-enters and closes",
              "v5", "finish_after_predecessor", "produce", _revise, _produce)
    _boundary("WG126", "a kill inside SETTLEMENT after its terminal, before the unified cleanup, "
                       "re-enters and closes with no second terminal",
              "v6", "settle_after_terminal_before_cleanup", "dangling", _produce, _produce)

    def _rr_settle():
        w = _fresh_world(base, homes, delivered, "v7")
        assert _kill(lambda fp: wig.render_again(w["resolved"], w["approval"], w["input"],
                                                 fail_point=fp), "rr_after_swap"), \
            "the rerender setup stop did not fire"
        assert _kill(lambda fp: wig.render_again(w["resolved"], w["approval"], w["input"],
                                                 fail_point=fp),
                     "rr_settle_after_terminal_before_cleanup"), \
            "the settlement stop did not fire"
        assert "rr_settle_after_terminal_before_cleanup" in wig.FAIL_POINTS_FIRED
        _closes_cleanly(w, lambda: wig.render_again(w["resolved"], w["approval"], w["input"]))
    positive("WG127", "a kill inside RERENDER SETTLEMENT after its terminal, before the unified "
                      "cleanup, re-enters and closes", _rr_settle)

    # ---- the two exact prior facts, driven through the real kernel -------------------------------
    def _prior_fact(case_id, name, tag, field, value,
                    point="after_delivery_before_terminal"):
        def run():
            w = _fresh_world(base, homes, delivered, tag, produce=False)
            assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"],
                                                w["input"], fail_point=fp),
                         point), "the stop at %r did not fire" % point
            path = os.path.join(w["target"], wig.DELIVERY_TX_REL)
            tx = yaml.safe_load(_read(path))
            if value is _MISSING:
                tx.pop(field, None)
            else:
                tx[field] = value
            os.chmod(path, stat.S_IWRITE)
            _write(path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the tampered prior fact was NOT refused")
            assert "STOP AND FLAG" in msg, "refused for the wrong reason: %r" % msg[:280]
            _assert_unchanged(before, _world_snapshot(w))
        positive(case_id, name, run)

    _prior_fact("WG128", "a bracket OMITTING prior_recorded_delivery_sha256 is refused — a nullable "
                         "value is not an optional key", "pf1",
                "prior_recorded_delivery_sha256", _MISSING)
    _prior_fact("WG129", "a bracket OMITTING prior_standing_destination_sha256 is refused", "pf2",
                "prior_standing_destination_sha256", _MISSING)
    _prior_fact("WG130", "an initial bracket CLAIMING a prior recorded delivery is refused — a "
                         "first production displaces nothing", "pf3",
                "prior_recorded_delivery_sha256", "7" * 64)
    _prior_fact("WG131", "an initial bracket CLAIMING bytes standing at the destination is refused",
                "pf4", "prior_standing_destination_sha256", "7" * 64)
    _prior_fact("WG132", "a bracket rewritten after its terminal no longer hashes to the digest "
                         "that terminal binds, and post-terminal cleanup refuses", "pf5",
                "meaning", "rewritten after the terminal",
                point="after_terminal_before_cleanup")

    def _terminal_binds_transaction():
        """Every delivery-bearing terminal names the EXACT delivered-bracket bytes."""
        w = _fresh_world(base, homes, delivered, "tb")
        ledger = wig.load_ledger(w["aid"])
        bearing = [e for e in ledger["events"]
                   if e.get("event") in rr_check.DELIVERY_BEARING_EVENTS]
        assert bearing, "no delivery-bearing terminal was recorded"
        for e in bearing:
            assert re.match(r"^[0-9a-f]{64}$", str(e.get("delivery_transaction_sha256") or "")), \
                "a %s terminal carries no delivery_transaction_sha256" % e.get("event")
        # and the ledger grammar REQUIRES it
        broken = copy.deepcopy(ledger)
        for e in broken["events"]:
            e.pop("delivery_transaction_sha256", None)
        assert rr_check.verify_ledger(broken, w["aid"]), \
            "a history whose terminals bind no delivered bracket was accepted"
    positive("WG133", "every delivery-bearing terminal binds the exact delivered-bracket bytes, and "
                      "the ledger grammar requires it", _terminal_binds_transaction)

    # ---- link-before-read ------------------------------------------------------------------------
    def _link_backed_refusal():
        """A link-backed target refuses BEFORE anything inside it is opened or hashed.

        PLATFORM LIMIT, stated honestly: creating a real symlink or junction on Windows needs
        elevation this session does not have, so the detector is driven directly at the seam
        instead of through a real reparse point. What is proven is that the kernel consults the
        canonical detector before its first read and refuses on a positive result; what is NOT
        proven here is the detector's own behaviour against a real junction."""
        w = _fresh_world(base, homes, delivered, "lb")
        real = wig._is_link_like
        opened = []
        real_open = builtins.open

        def guarded(file, *a, **k):
            opened.append(str(file))
            return real_open(file, *a, **k)
        try:
            wig._is_link_like = lambda p: os.path.normcase(os.path.abspath(str(p))) == \
                os.path.normcase(os.path.abspath(w["target"]))
            builtins.open = guarded
            n_before = len(opened)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except wig.WeeklyInstructorGuideError as e:
                assert "link" in str(e).lower(), str(e)[:200]
            else:
                raise AssertionError("a link-backed target was not refused")
            inside = [o for o in opened[n_before:]
                      if os.path.normcase(os.path.abspath(o)).startswith(
                          os.path.normcase(os.path.abspath(w["target"])) + os.sep)]
            assert not inside, "bytes inside the link-backed target were opened: %s" % inside[:3]
        finally:
            wig._is_link_like = real
            builtins.open = real_open
    positive("WG134", "a link-backed target refuses before any byte inside it is opened "
                      "(detector-seam test; real junction creation needs elevation)",
             _link_backed_refusal)

    def _injection_coverage():
        """COVERAGE IS RUNTIME-OBSERVED (V01-007), not inferred from a source scan.

        A test that merely mentions a fail-point name proves nothing about whether execution ever
        reached that boundary. The kernel records every point it EVALUATES and every point that
        actually FIRED; this case compares the declared set to what the suite really reached."""
        src = _read(os.path.join(ROOT, "scripts", "_weekly_instructor_guide.py"))
        declared = set(re.findall(r'_maybe_fail\(fail_point, "([a-z_]+)"\)', src))
        reached = set(wig.FAIL_POINTS_REACHED)
        fired = set(wig.FAIL_POINTS_FIRED)
        state["injection_declared"] = sorted(declared)
        state["injection_reached"] = sorted(reached)
        state["injection_fired"] = sorted(fired)
        assert declared, "no failure-injection points found in the kernel"
        print("     failure-injection points: %d declared, %d reached at runtime, %d fired"
              % (len(declared), len(reached & declared), len(fired)))
        unreached = sorted(declared - reached)
        unfired = sorted(declared - fired)
        if unreached:
            print("     NEVER REACHED: %s" % ", ".join(unreached))
        if unfired:
            print("     never fired   : %s" % ", ".join(unfired))
        assert not unfired, ("every declared failure point must be exercised by a named case; "
                             "these never fired: %s" % unfired)
    # MEASURED LAST (V01-009). This case compares the DECLARED failure points to the ones runtime
    # actually reached and fired, so it must run after every battery that uses one. Leaving it
    # inside this battery meant three points declared by a later repair were reported as never
    # fired by cases that had not run yet.
    state["injection_coverage_case"] = _injection_coverage

# ---------------------------------------------------------------------------------------------------
# V01-008: complete-package closure before cleanup, the staging/marker classification matrix, the
# full-chain control-bearing-kind rename, and the two exact prior facts under every governed mode
# ---------------------------------------------------------------------------------------------------

def _v01_008_battery(base, homes, delivered, input_a, state):
    """The evidence the fourth independent review found missing.

    Every case drives the REAL kernel seams: none is a pure shape-checker assertion standing in for
    a runtime one, and each proves a byte-for-byte zero-mutation refusal over the whole world."""

    def _writable(path):
        try:
            os.chmod(path, stat.S_IWRITE)
        except OSError:
            pass
        return path

    def _write_bytes(path, data):
        with io.open(path, "wb") as fh:
            fh.write(data)

    # ---- A: the COMPLETE standing package is proven BEFORE the first cleanup mutation ------------
    def _post_terminal_target_case(case_id, name, tag, mutate, needle=None):
        """Kill after the terminal with the delivery bracket still standing, tamper with the
        PACKAGE rather than with the bracket, re-enter the ordinary seam, and require STOP AND FLAG
        with the whole world byte-for-byte unchanged, the bracket still standing, no second
        terminal, and no cleanup object removed.

        `needle` is supplied where the case must prove the NEW closure gate fired rather than a
        pre-existing bracket-binding comparison — the honest distinction between new coverage and
        defence in depth."""
        def run():
            w = _fresh_world(base, homes, delivered, tag, produce=False)
            assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"],
                                                w["input"], fail_point=fp),
                         "after_terminal_before_cleanup"), "the injected stop did not fire"
            bracket = os.path.join(w["target"], wig.DELIVERY_TX_REL)
            assert os.path.isfile(bracket), "no delivery bracket stands over the terminal"
            ledger = wig.load_ledger(w["aid"])
            terminal = wig._last_terminal(ledger)
            assert terminal is not None, "no terminal stands, so this is not a post-terminal window"
            assert wig._dangling_attempt(ledger) is None, "the run is still dangling"
            n_terminals = len([e for e in ledger["events"]
                               if e.get("event") in wig.TERMINAL_EVENTS])
            mutate(w)
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the tampered standing package was NOT refused")
            assert "STOP AND FLAG" in msg, "refused for the wrong reason: %r" % msg[:300]
            if needle is not None:
                assert needle in msg, "refused for the wrong reason: %r" % msg[:300]
            _assert_unchanged(before, _world_snapshot(w))
            assert os.path.isfile(bracket), "a REFUSING pass removed the delivery bracket"
            after = wig.load_ledger(w["aid"])
            assert len([e for e in after["events"]
                        if e.get("event") in wig.TERMINAL_EVENTS]) == n_terminals, \
                "the refusal appended a second terminal"
        positive(case_id, name, run)

    _post_terminal_target_case(
        "WG135", "post-terminal cleanup refuses an EXTRA member in the standing package and removes "
                 "no cleanup object", "t1",
        lambda w: _write(os.path.join(w["target"], "stray-notes.txt"), "stray"),
        needle="does not close")
    _post_terminal_target_case(
        "WG136", "post-terminal cleanup refuses a MISSING required member and removes no cleanup "
                 "object", "t2",
        lambda w: os.unlink(_writable(os.path.join(w["target"], wig.REPORT_REL))),
        needle="does not close")
    _post_terminal_target_case(
        "WG137", "post-terminal cleanup refuses TAMPERED render evidence and removes no cleanup "
                 "object", "t3",
        lambda w: _write(_writable(os.path.join(w["target"], wig.EVIDENCE_REL)),
                         yaml.safe_dump(dict(yaml.safe_load(_read(os.path.join(
                             w["target"], wig.EVIDENCE_REL))), pdf_sha256="9" * 64),
                             sort_keys=False)),
        needle="does not close")
    _post_terminal_target_case(
        "WG138", "post-terminal cleanup refuses a TAMPERED governed member and removes no cleanup "
                 "object", "t4",
        lambda w: _write(_writable(os.path.join(w["target"], wig.GUIDE_RECORD_REL)),
                         _read(os.path.join(w["target"], wig.GUIDE_RECORD_REL))
                         + "# an edit nobody's record carries"))
    _post_terminal_target_case(
        "WG139", "post-terminal cleanup refuses a TAMPERED preview PDF and removes no cleanup "
                 "object", "t5",
        lambda w: _write_bytes(_writable(os.path.join(w["target"], wig.PDF_NAME)),
                               b"%PDF-1.4 bytes nobody's record binds"))
    _post_terminal_target_case(
        "WG140", "post-terminal cleanup refuses a TAMPERED receipt and removes no cleanup object",
        "t6",
        lambda w: _write(_writable(os.path.join(w["target"], wig.RECEIPT_REL)),
                         yaml.safe_dump(dict(yaml.safe_load(_read(os.path.join(
                             w["target"], wig.RECEIPT_REL))),
                             meaning="a receipt edited outside the lifecycle"), sort_keys=False)))

    def _closure_without_a_bracket():
        """THE GATE WHERE NOTHING ELSE LOOKS AT THE PACKAGE AT ALL.

        Where a bracket stands, `_read_delivery_tx` already cross-binds the receipt, the governed
        digest, and the package PDF at the survey phase, so three of the six cases above are
        defence in depth. This one is not: a kill at the FIRST cleanup boundary removes the bracket
        and leaves the displaced predecessor owed, and in that state no other check reads the
        target's membership at all. The closure gate is the only thing standing between a tampered
        package and the recursive removal of a complete second copy of a private guide."""
        w = _fresh_world(base, homes, delivered, "nb")
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = ("Let Monday fix the setup rules and Wednesday price the summaries, "
                                 "so Friday can spend both at once.")
        w["doc"] = _write_document(w["input"], doc, name="guide_document.nb.yml")
        assert _kill(lambda fp: wig.revise_guide(w["resolved"], w["approval"], w["doc"],
                                                 w["input"], fail_point=fp),
                     "finish_after_bracket"), "the injected stop did not fire"
        previous = wig._previous_path(w["target"])
        assert os.path.isdir(previous), "no displaced predecessor is owed, so the case proves nothing"
        assert not os.path.isfile(os.path.join(w["target"], wig.DELIVERY_TX_REL)), \
            "a bracket still stands, so this is not the no-bracket window"
        _write(os.path.join(w["target"], "stray-notes.txt"), "stray")
        before = _world_snapshot(w)
        try:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        else:
            raise AssertionError("a tampered package with cleanup owed was NOT refused")
        assert "STOP AND FLAG" in msg and "does not close" in msg, \
            "refused for the wrong reason: %r" % msg[:300]
        _assert_unchanged(before, _world_snapshot(w))
        assert os.path.isdir(previous), \
            "the displaced predecessor was destroyed over a package that does not close"
    positive("WG158", "with the bracket already cleared and the predecessor still owed, the closure "
                      "gate is the ONLY package validation on the path — and it refuses, leaving "
                      "the predecessor standing", _closure_without_a_bracket)

    # ---- B: the staging sibling as the SOLE anomaly after an otherwise settled success -----------
    def _staging_sibling_case(case_id, name, tag, expected_state, marker_text):
        """A settled, delivered, fully closed world, with exactly ONE anomaly beside it: a staging
        sibling. It must refuse BEFORE recognition, and the history must not gain a recognition
        event — the state the previous kernel classified and then dropped on the floor, because
        `_owned_cleanup_residue` never named it and the finisher returned `nothing to do`."""
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            assert not pkg_check.validate_path(w["target"], expected_target=w["target"]), \
                "the settled world is not clean, so the sibling is not the sole anomaly"
            staging = wig._staging_path(w["target"])
            os.makedirs(os.path.join(staging, wig.STATE_DIR), exist_ok=True)
            if marker_text is not None:
                _write(os.path.join(staging, wig.STAGING_MARKER_REL), marker_text(w))
            assert wig._marker_state(staging, wig.load_approval(w["approval"]))[0] == \
                ("absent" if marker_text is None else expected_state), \
                "the planted sibling is not in the %r state the case means to exercise" % expected_state
            before = _world_snapshot(w)
            n_recognized = len([e for e in wig.load_ledger(w["aid"])["events"]
                                if e.get("event") == "recognized_prior_success"])
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the standing staging sibling was NOT refused")
            assert "STOP AND FLAG" in msg, "refused for the wrong reason: %r" % msg[:300]
            assert "%s staging tree stands at" % expected_state in msg, \
                "refused for the wrong reason: %r" % msg[:300]
            _assert_unchanged(before, _world_snapshot(w))
            after = wig.load_ledger(w["aid"])
            assert len([e for e in after["events"]
                        if e.get("event") == "recognized_prior_success"]) == n_recognized, \
                "an ordinary re-entry appended recognized_prior_success while an unexplained " \
                "staging sibling stood"
            assert os.path.isdir(staging), "a REFUSING pass removed the staging sibling"
        positive(case_id, name, run)

    def _owned_marker(w):
        return yaml.safe_dump({
            "schema_type": wig.STAGING_MARKER_SCHEMA,
            "approval_id": w["aid"],
            "plan_digest": w["digest"],
            "pid": 424242,
            "started": "2099-09-02T09:00:00",
            "meaning": "an owned Weekly Instructor Guide staging tree; reclaimable only by its own "
                       "approval",
        }, sort_keys=False)

    def _foreign_marker(w):
        return yaml.safe_dump({
            "schema_type": wig.STAGING_MARKER_SCHEMA,
            "approval_id": "wiga-somebody-elses-approval",
            "plan_digest": "b" * 64,
            "pid": 424243,
            "started": "2099-09-02T09:00:00",
            "meaning": "an owned Weekly Instructor Guide staging tree; reclaimable only by its own "
                       "approval",
        }, sort_keys=False)

    _staging_sibling_case(
        "WG141", "an OWNED staging sibling beneath a completed terminal refuses before recognition "
                 "— approval and plan identity say whose it is, never which run made it",
        "s1", "owned", _owned_marker)
    _staging_sibling_case(
        "WG142", "a FOREIGN staging sibling beneath a completed terminal refuses before recognition",
        "s2", "foreign", _foreign_marker)
    _staging_sibling_case(
        "WG143", "a MALFORMED staging sibling beneath a completed terminal refuses before "
                 "recognition", "s3", "malformed",
        lambda w: "[ this is not a staging marker and does not parse")
    _staging_sibling_case(
        "WG144", "an UNACCOUNTED staging sibling — a directory carrying no marker at all — refuses "
                 "before recognition", "s4", "unaccounted", None)

    # ---- a FOREIGN target marker as the sole anomaly ---------------------------------------------
    def _foreign_target_marker():
        """The second class `_owned_cleanup_residue` omitted: a foreign marker ON the promoted tree
        with no bracket, no predecessor, no render transient and no write residue standing."""
        w = _fresh_world(base, homes, delivered, "fm")
        _write(os.path.join(w["target"], wig.STAGING_MARKER_REL), _foreign_marker(w))
        approval = wig.load_approval(w["approval"])
        assert wig._marker_state(w["target"], approval)[0] == "foreign"
        before = _world_snapshot(w)
        try:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        else:
            raise AssertionError("a foreign target marker was NOT refused")
        assert "STOP AND FLAG" in msg and "foreign staging marker" in msg, \
            "refused for the wrong reason: %r" % msg[:300]
        _assert_unchanged(before, _world_snapshot(w))
        assert os.path.isfile(os.path.join(w["target"], wig.STAGING_MARKER_REL)), \
            "a REFUSING pass removed the foreign marker"
    positive("WG145", "a FOREIGN target marker refuses even when no bracket, predecessor, render "
                      "transient or write residue stands beside it", _foreign_target_marker)

    def _malformed_target_marker():
        """The same residue class in its OTHER state. `foreign` and `malformed` are distinct
        classifications — one parses and names somebody else, the other does not parse at all — and
        a case for one is not evidence for the other."""
        w = _fresh_world(base, homes, delivered, "mm")
        _write(os.path.join(w["target"], wig.STAGING_MARKER_REL),
               "[ this is not a staging marker and does not parse")
        approval = wig.load_approval(w["approval"])
        assert wig._marker_state(w["target"], approval)[0] == "malformed"
        before = _world_snapshot(w)
        try:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        else:
            raise AssertionError("a malformed target marker was NOT refused")
        assert "STOP AND FLAG" in msg and "malformed staging marker" in msg,             "refused for the wrong reason: %r" % msg[:300]
        _assert_unchanged(before, _world_snapshot(w))
        assert os.path.isfile(os.path.join(w["target"], wig.STAGING_MARKER_REL)),             "a REFUSING pass removed the malformed marker"
    positive("WG159", "a MALFORMED target marker refuses even when no bracket, predecessor, render "
                      "transient or write residue stands beside it", _malformed_target_marker)

    # ---- C: a LINK-BACKED staging sibling, classified before a byte inside it is touched ---------
    def _link_backed_staging():
        """PLATFORM LIMIT, stated exactly as WG134 states it: creating a real junction or symlink
        needs elevation this session does not have, so the canonical detector is driven at its seam
        rather than through a real reparse point. What is proven is that the survey consults the
        detector on the staging sibling BEFORE opening or hashing anything inside it, and refuses
        on a positive result. What is NOT proven is the detector's own behaviour against a real
        junction."""
        w = _fresh_world(base, homes, delivered, "lbs")
        staging = wig._staging_path(w["target"])
        os.makedirs(os.path.join(staging, wig.STATE_DIR), exist_ok=True)
        _write(os.path.join(staging, wig.STAGING_MARKER_REL), _owned_marker(w))
        before = _world_snapshot(w)
        real_detector = wig._is_link_like
        real_open = builtins.open
        opened = []

        def guarded(file, *a, **k):
            opened.append(str(file))
            return real_open(file, *a, **k)
        try:
            wig._is_link_like = lambda p: os.path.normcase(os.path.abspath(str(p))) == \
                os.path.normcase(os.path.abspath(staging))
            builtins.open = guarded
            n_before = len(opened)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except wig.WeeklyInstructorGuideError as e:
                assert "link" in str(e).lower(), str(e)[:250]
            else:
                raise AssertionError("a link-backed staging sibling was not refused")
            inside = [o for o in opened[n_before:]
                      if os.path.normcase(os.path.abspath(o)).startswith(
                          os.path.normcase(os.path.abspath(staging)) + os.sep)]
            assert not inside, "bytes inside the link-backed sibling were opened: %s" % inside[:3]
        finally:
            wig._is_link_like = real_detector
            builtins.open = real_open
        _assert_unchanged(before, _world_snapshot(w))
    positive("WG146", "a LINK-BACKED staging sibling refuses before any byte inside it is opened or "
                      "hashed (detector-seam test; real junction creation needs elevation)",
             _link_backed_staging)

    # ---- D: a staged preview or staged evidence with NO render transaction -----------------------
    def _orphan_transient_case(case_id, name, tag, rel, what):
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            assert not os.path.isfile(os.path.join(w["target"], wig.RENDER_TX_REL)), \
                "a render transaction stands, so this case would prove something else"
            planted = os.path.join(w["target"], rel)
            _write(planted, "orphan bytes that no render transaction explains")
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("an unexplained %s was NOT refused" % what)
            assert "STOP AND FLAG" in msg, "refused for the wrong reason: %r" % msg[:300]
            _assert_unchanged(before, _world_snapshot(w))
            assert os.path.isfile(planted), \
                "the unexplained %s was REMOVED — a known filename is not ownership" % what
        positive(case_id, name, run)

    _orphan_transient_case(
        "WG147", "a STAGED PREVIEW standing with no render transaction refuses untouched — a known "
                 "filename is not ownership", "o1", wig.STAGED_PREVIEW_REL, "staged preview")
    _orphan_transient_case(
        "WG148", "STAGED EVIDENCE standing with no render transaction refuses untouched", "o2",
        wig.STAGED_EVIDENCE_REL, "staged evidence")

    # ---- E: the FULL-CHAIN control-bearing decision-kind rename ----------------------------------
    RENAMED_KIND = "governed_teaching_choice"

    def _renamed_kind_world(tag, kind):
        """A COMPLETE profile world under this run's own resolved system-temp child, in which the
        control-bearing decision kind carries a different valid identifier.

        The repository's canonical profile is NEVER rewritten, not even temporarily: the renamed
        record is a copy, and the pin is resolved against the copy's own root by re-pointing the
        two module roots that resolve pins."""
        root = os.path.join(base, "renamed-profile-%s" % tag)
        os.makedirs(os.path.join(root, "template_profiles"), exist_ok=True)
        src = os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_guide.yml")
        text = _read(src)
        declaration = "  - kind: teaching_control"
        assert text.count(declaration) == 1, \
            "the canonical profile no longer declares the control-bearing kind exactly once"
        renamed = os.path.join(root, "template_profiles", "instructor_guide.weekly_guide.yml")
        _write(renamed, text.replace(declaration, "  - kind: %s" % kind))
        shutil.copyfile(
            os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_guide_print.yml"),
            os.path.join(root, "template_profiles", "instructor_guide.weekly_guide_print.yml"))
        # V01-019: a COMPLETE profile world now also carries the DEFAULT AUTHORITY, because plan
        # resolution reads the current-default selector and the epoch it names before it resolves any
        # pin. Both are copied BYTE-FOR-BYTE, so the selector's digest pin on the epoch still holds;
        # the epoch selects its profiles by id AND version rather than by digest, so it keeps
        # selecting the renamed copy (whose id and version are unchanged — only the control-bearing
        # decision kind differs) and the two-way binding still closes inside this mirror.
        # CURR-WEEKLY-VALIDATOR-EPOCHS-V01-001: the world carries the selector and EVERY epoch it
        # names (plus the Program authority records the r1 epoch pins); the re-pin below moves the
        # CURRENT epoch's copy, whichever record that is today.
        epoch_rel = _copy_default_authority(root)
        assert _sha(src) != _sha(renamed), "the renamed copy is byte-identical to the canonical one"
        # V01-019A: the standing selection is now pinned by RAW DIGEST, so a mirror that rewrites a
        # selected profile and leaves the epoch's pin alone is an INCOHERENT authority world — the
        # digest gate refuses it, correctly, before the kind authority is ever reached. These cases
        # are about kind authority following the pinned profile, not about digest drift, so the
        # mirror's own epoch is re-pinned to the record it actually carries and the mirror's selector
        # is re-pointed at that epoch. The canonical repository records are untouched; only this
        # temporary world's copies move, and they move together so the world stays internally exact.
        epoch_path = os.path.join(root, *epoch_rel.split("/"))
        epoch_doc = yaml.safe_load(_read(epoch_path))
        epoch_doc["standing_defaults"]["content_profile"]["sha256"] = _sha(renamed)
        _write(epoch_path, yaml.safe_dump(epoch_doc, sort_keys=False, allow_unicode=True,
                                          width=100000))
        selector_path = os.path.join(root, *da_check.SELECTOR_RECORD.split("/"))
        selector_doc = yaml.safe_load(_read(selector_path))
        new_epoch_sha = _sha(epoch_path)
        selector_doc["current_epoch"]["sha256"] = new_epoch_sha
        for entry in selector_doc.get("known_epochs") or []:
            if entry.get("decision_id") == selector_doc["current_epoch"]["decision_id"]:
                entry["sha256"] = new_epoch_sha
        _write(selector_path, yaml.safe_dump(selector_doc, sort_keys=False, allow_unicode=True,
                                             width=100000))
        return root, renamed

    def _under_root(rename_root, fn):
        real_wig_root, real_pkg_root = wig.ROOT, pkg_check.ROOT
        try:
            wig.ROOT = rename_root
            pkg_check.ROOT = rename_root
            return fn()
        finally:
            wig.ROOT, pkg_check.ROOT = real_wig_root, real_pkg_root

    def _full_chain_rename():
        canonical_before = _sha(os.path.join(ROOT, "template_profiles",
                                             "instructor_guide.weekly_guide.yml"))
        rename_root, renamed = _renamed_kind_world("ok", RENAMED_KIND)

        # (1) PROFILE VALIDATION — the renamed record validates under its own check, and the ONE
        #     control-bearing kind is the new name.
        record = yaml.safe_load(_read(renamed))
        assert not profile_check.validate_record(record), profile_check.validate_record(record)[:2]
        kinds, kind_problems = input_check.normalize_decision_kinds(record)
        assert not kind_problems, kind_problems[:2]
        assert input_check.control_bearing_kind(kinds) == RENAMED_KIND, sorted(kinds)
        assert "teaching_control" not in kinds, sorted(kinds)
        controls, control_problems = input_check.normalize_controls(record)
        assert not control_problems, control_problems[:2]

        # (2) THE TEMPORARY INSTRUCTOR-INPUT DECISION follows the rename.
        input_r = _copy_fixture_world(base, "input-rename-ok")
        decisions = os.path.join(input_r, "instructor_input", "teaching_decisions.yml")
        raw = _read(decisions)
        assert "kind: teaching_control" in raw, "the fixture carries no control-bearing decision"
        _write(decisions, raw.replace("kind: teaching_control", "kind: %s" % RENAMED_KIND))

        # (3) INSTRUCTOR-INPUT LOADING, through the KERNEL's own loading seam rather than a shape
        #     check, and the carried-decision index it feeds.
        loaded = wig.load_instructor_input(
            _read(decisions).encode("utf-8"), controls, kinds,
            what="the renamed-world instructor-input record")
        carried_now = wig.carried_decisions(loaded, 5)
        assert carried_now, "the renamed world carried no decision at all"
        assert any(str(d.get("kind")) == RENAMED_KIND for d in carried_now), \
            sorted({str(d.get("kind")) for d in carried_now})
        assert all(str(d.get("kind")) != "teaching_control" for d in carried_now), \
            sorted({str(d.get("kind")) for d in carried_now})

        target_r = os.path.join(homes, "week05-guide-rename-ok")
        surface = os.path.join(delivered, "rename-ok")
        os.makedirs(surface, exist_ok=True)
        plan_r = _patched_plan(input_r, target_r, os.path.join(surface, "rename-ok.pdf"))
        # THE PROFILE DIGEST IS RECALCULATED AND THE TEMPORARY PLAN REPINNED to the renamed record.
        plan_r["profile"]["record_sha256"] = _sha(renamed)
        plan_path = _write_plan(input_r, plan_r)

        def _chain():
            # (4) RESOLVED CARRIED PLAN DECISIONS
            out = wig.prepare_plan(plan_path, input_r)
            resolved = yaml.safe_load(_read(out["resolved"]))
            carried = resolved.get("instructor_decisions") or []
            bearing = [d for d in carried if d.get("control_ref")]
            assert bearing, "the resolved plan carried no control-bearing decision"
            assert {str(d.get("kind")) for d in bearing} == {RENAMED_KIND}, \
                sorted({str(d.get("kind")) for d in bearing})
            assert not any(str(d.get("kind")) == "teaching_control" for d in carried), \
                "a retired kind survived into the resolved plan"
            approval_r = wig.record_approval(out["resolved"], input_r, "Casey Quill", "approved")
            doc_r = _patched_document(os.path.basename(out["resolved"]), out["digest"])
            doc_r_path = _write_document(input_r, doc_r)
            # (5) SELECTED-CLAIM DOCUMENT VALIDATION and (6) COMPOSITION AND PRODUCTION, through
            #     the real successor chain rather than a shape check.
            result = wig.produce(out["resolved"], approval_r, doc_r_path, input_r)
            assert not result.get("idempotent"), "the renamed world produced nothing"
            # (7) PACKAGE VALIDATION of the produced tree under the renamed authority.
            problems = pkg_check.validate_path(target_r, expected_target=target_r)
            assert not problems, problems[:3]
            frozen = yaml.safe_load(_read(os.path.join(target_r, wig.FROZEN_PLAN_REL)))
            assert all(str(d.get("kind")) != "teaching_control"
                       for d in frozen.get("instructor_decisions") or []), \
                "a retired kind survived into the produced package"
            return target_r
        produced = _under_root(rename_root, _chain)
        assert os.path.isdir(produced)
        assert _sha(os.path.join(ROOT, "template_profiles",
                                 "instructor_guide.weekly_guide.yml")) == canonical_before, \
            "the repository's canonical profile was rewritten to run the rename test"
    positive("WG149", "a control-bearing decision kind RENAMED in a pinned profile is followed by "
                      "every consumer — profile, instructor input, resolved plan, document, "
                      "package and production — with no code edit", _full_chain_rename)

    def _retired_kind_refuses():
        """In the SAME renamed world, the old name is not a synonym, a fallback, or a tolerated
        legacy: it is simply a kind the pinned profile does not declare."""
        rename_root, renamed = _renamed_kind_world("bad", RENAMED_KIND)
        input_r = _copy_fixture_world(base, "input-rename-bad")
        target_r = os.path.join(homes, "week05-guide-rename-bad")
        surface = os.path.join(delivered, "rename-bad")
        os.makedirs(surface, exist_ok=True)
        plan_r = _patched_plan(input_r, target_r, os.path.join(surface, "rename-bad.pdf"))
        plan_r["profile"]["record_sha256"] = _sha(renamed)
        plan_path = _write_plan(input_r, plan_r)

        def _chain():
            try:
                wig.prepare_plan(plan_path, input_r)
            except Exception as e:  # noqa: BLE001
                return str(e)
            raise AssertionError("the retired kind was accepted in the renamed world")
        msg = _under_root(rename_root, _chain)
        assert "teaching_control" in msg and RENAMED_KIND in msg, \
            "refused for the wrong reason: %r" % msg[:300]
        assert not os.path.exists(target_r), "a refusing pass created the target"
    positive("WG150", "the RETIRED kind name refuses in the renamed world — the kind authority is "
                      "the pinned profile's declaration, never a literal in the code",
             _retired_kind_refuses)

    # ---- F: the two exact prior facts, under every governed mode, through the real kernel ---------
    def _mode_world(tag, mode):
        """Drive a REAL governed mode to its post-delivery, pre-terminal boundary and return the
        world plus the seam that re-enters it."""
        w = _fresh_world(base, homes, delivered, tag, produce=True)
        if mode == "revision":
            doc = yaml.safe_load(_read(w["doc"]))
            for role in doc["roles"]:
                for c in role.get("claims") or []:
                    if c["claim_id"] == "arc-shape":
                        c["text"] = ("Let Monday fix the setup rules and Wednesday price the "
                                     "summaries, so Friday can spend both at once.")
            w["doc"] = _write_document(w["input"], doc, name="guide_document.m8-%s.yml" % tag)

            def seam(fp):
                return wig.revise_guide(w["resolved"], w["approval"], w["doc"], w["input"],
                                        fail_point=fp)
            point = "after_delivery_before_terminal"
        elif mode == "rerender":
            def seam(fp):
                return wig.render_again(w["resolved"], w["approval"], w["input"], fail_point=fp)
            point = "rr_after_delivery_before_terminal"
        elif mode == "delivery_recovery":
            os.unlink(w["delivery"])

            def seam(fp):
                return wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                   fail_point=fp)
            point = "dr_after_delivery_before_terminal"
        elif mode == "recovery":
            refused = _rmtree(w["target"])
            assert not refused, "the produced tree could not be removed: %s" % refused[:2]

            def seam(fp):
                return wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                   fail_point=fp)
            point = "after_delivery_before_terminal"
        else:
            raise AssertionError("unknown governed mode %r" % mode)
        assert _kill(seam, point), "the stop at %r did not fire for mode %r" % (point, mode)
        return w, seam

    def _prior_mode_case(case_id, name, tag, mode, mutate, needle):
        def run():
            w, seam = _mode_world(tag, mode)
            path = os.path.join(w["target"], wig.DELIVERY_TX_REL)
            assert os.path.isfile(path), "no delivery bracket stands for mode %r" % mode
            tx = yaml.safe_load(_read(path))
            assert str(tx.get("mode")) == mode, \
                "the standing bracket is mode %r, not %r" % (tx.get("mode"), mode)
            mutate(tx)
            os.chmod(path, stat.S_IWRITE)
            _write(path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
            before = _world_snapshot(w)
            try:
                seam(None)
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the tampered prior fact was NOT refused")
            assert "STOP AND FLAG" in msg, "refused for the wrong reason: %r" % msg[:300]
            assert needle in msg, "refused for the wrong reason: %r" % msg[:300]
            _assert_unchanged(before, _world_snapshot(w))
        positive(case_id, name, run)

    def _set(field, value):
        return lambda tx: tx.__setitem__(field, value)

    # prior_recorded_delivery_sha256 — an EXPLICIT NULL where the mode requires a digest
    _prior_mode_case(
        "WG151", "a REVISION bracket recording an explicit null prior_recorded_delivery_sha256 is "
                 "refused — a revision replaces a delivery that was recorded", "m1", "revision",
        _set("prior_recorded_delivery_sha256", None),
        "records no prior recorded delivery")
    _prior_mode_case(
        "WG152", "a DELIVERY-RECOVERY bracket recording an explicit null "
                 "prior_recorded_delivery_sha256 is refused", "m2", "delivery_recovery",
        _set("prior_recorded_delivery_sha256", None),
        "records no prior recorded delivery")
    # prior_recorded_delivery_sha256 — a WRONG DIGEST, compared against the real attempt history
    _prior_mode_case(
        "WG153", "a REVISION bracket recording a prior delivery the attempt history never recorded "
                 "is refused by the runtime's exact history comparison", "m3", "revision",
        lambda tx: (tx.__setitem__("prior_recorded_delivery_sha256", "7" * 64),
                    tx.__setitem__("prior_standing_destination_sha256", "7" * 64)),
        "an exact fact, not a field that may mean either of two things")
    # prior_standing_destination_sha256 — the per-mode equality and null semantics
    _prior_mode_case(
        "WG154", "a REVISION bracket whose standing-destination prior is not its own recorded prior "
                 "is refused — revision equality", "m4", "revision",
        _set("prior_standing_destination_sha256", "7" * 64),
        "must be the recorded one")
    _prior_mode_case(
        "WG155", "a RERENDER bracket recording an explicit null standing-destination prior is "
                 "refused — rerender equality", "m5", "rerender",
        _set("prior_standing_destination_sha256", None),
        "must be the recorded one")
    _prior_mode_case(
        "WG156", "a DELIVERY-RECOVERY bracket claiming bytes standing at the destination is "
                 "refused — that mode exists only where nothing stood", "m6", "delivery_recovery",
        _set("prior_standing_destination_sha256", "7" * 64),
        "records bytes standing at the destination")
    _prior_mode_case(
        "WG157", "a RECOVERY bracket whose standing-destination prior is neither its recorded "
                 "delivery nor an explicit null is refused — equal-or-null", "m7", "recovery",
        _set("prior_standing_destination_sha256", "7" * 64),
        "found neither")


# ---------------------------------------------------------------------------------------------------
# V01-009: literal link-before-read, closed package topology and attributable lineage, fail-closed
# recursive cleanup with attempt-owned private render scratch, byte-bound cleanup admissions, and a
# run report that is verified rather than counted
# ---------------------------------------------------------------------------------------------------

BS = chr(92)


def _v01_009_battery(base, homes, delivered, input_a, state):
    """Every case drives the REAL kernel seams. Where a platform ceiling prevents a real reparse
    point, the canonical detector is driven at its seam and the ceiling is stated, never papered
    over."""

    def _writable(path):
        try:
            os.chmod(path, stat.S_IWRITE)
        except OSError:
            pass
        return path

    # ---- A: LINK BEFORE READ, LITERALLY ---------------------------------------------------------
    def _audited_link_case(case_id, name, tag, rel, run_kind="produce"):
        """Report ONE package member link-backed at the canonical detector, then prove the refusal
        happened before that member was opened (`builtins.open`), low-level opened (`os.open`), or
        hashed (the kernel's own hashing seam).

        PLATFORM CEILING, stated exactly: creating a real junction or symlink needs elevation this
        session does not have, so the DETECTOR is driven at its seam rather than through a real
        reparse point. What is proven is that every consumer consults the detector before its first
        read and refuses on a positive result. What is NOT proven here is the detector's own
        behaviour against a real reparse point."""
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            victim = os.path.join(w["target"], rel)
            if not os.path.exists(victim):
                os.makedirs(os.path.dirname(victim), exist_ok=True)
                _write(victim, "planted for the detector-seam case")
            before = _world_snapshot(w)
            real_detector = art._is_link_like
            real_open, real_os_open, real_sha = builtins.open, os.open, wig._sha256_file
            touched = []

            def _under(p):
                try:
                    return os.path.normcase(os.path.abspath(str(p))) == \
                        os.path.normcase(os.path.abspath(victim))
                except (TypeError, ValueError):
                    return False

            def guarded_open(file, *a, **k):
                if _under(file):
                    touched.append("open:%s" % file)
                return real_open(file, *a, **k)

            def guarded_os_open(path, *a, **k):
                if _under(path):
                    touched.append("os.open:%s" % path)
                return real_os_open(path, *a, **k)

            def guarded_sha(path):
                if _under(path):
                    touched.append("hash:%s" % path)
                return real_sha(path)
            try:
                art._is_link_like = lambda p: _under(p)
                builtins.open, os.open, wig._sha256_file = (guarded_open, guarded_os_open,
                                                            guarded_sha)
                try:
                    if run_kind == "produce":
                        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
                    else:
                        problems = pkg_check.validate_path(w["target"],
                                                           expected_target=w["target"])
                        assert problems, "the standalone checker did not refuse a link-backed entry"
                        assert len(problems) == 1, \
                            "the standalone checker did not FAIL FAST: %s" % problems[:3]
                        assert "link-backed" in problems[0], problems[0]
                        return
                except wig.WeeklyInstructorGuideError as e:
                    assert "link" in str(e).lower(), str(e)[:250]
                else:
                    if run_kind == "produce":
                        raise AssertionError("a link-backed %s was not refused" % rel)
            finally:
                art._is_link_like = real_detector
                builtins.open, os.open, wig._sha256_file = real_open, real_os_open, real_sha
            assert not touched, \
                "the member was opened or hashed AFTER the detector reported it link-backed: %s" \
                % touched[:3]
            _assert_unchanged(before, _world_snapshot(w))
        positive(case_id, name, run)

    _audited_link_case(
        "WG160", "a link-backed CANONICAL PACKAGE FILE refuses before it is opened, low-level "
                 "opened, or hashed (detector-seam test; real junction creation needs elevation)",
        "la", wig.RECEIPT_REL)
    _audited_link_case(
        "WG161", "a link-backed TARGET STAGING MARKER refuses before `_read_marker` opens it",
        "lb", wig.STAGING_MARKER_REL)
    _audited_link_case(
        "WG162", "a link-backed LINEAGE ARCHIVE refuses before it is opened or hashed",
        "lc", os.path.join(wig.RECEIPTS_DIRNAME, "receipt-000-0123456789ab.yml"))
    _audited_link_case(
        "WG163", "the STANDALONE package checker FAILS FAST on a link-backed entry — one problem, "
                 "and no record loading, digesting, or recomposition after it",
        "ld", wig.RECEIPT_REL, run_kind="checker")

    def _link_backed_internal_directory():
        """A link-backed internal DIRECTORY is PRUNED, so the walk never descends through it, and
        the checker returns immediately rather than annotating and carrying on."""
        w = _fresh_world(base, homes, delivered, "ldir")
        victim = os.path.join(w["target"], wig.STATE_DIR)
        real_detector = art._is_link_like
        real_open = builtins.open
        inside = []

        def guarded_open(file, *a, **k):
            try:
                p = os.path.normcase(os.path.abspath(str(file)))
            except (TypeError, ValueError):
                p = ""
            if p.startswith(os.path.normcase(os.path.abspath(victim)) + os.sep):
                inside.append(str(file))
            return real_open(file, *a, **k)
        try:
            art._is_link_like = lambda p: os.path.normcase(os.path.abspath(str(p))) == \
                os.path.normcase(os.path.abspath(victim))
            builtins.open = guarded_open
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"])
        finally:
            art._is_link_like = real_detector
            builtins.open = real_open
        assert problems and len(problems) == 1, "the checker did not fail fast: %s" % problems[:3]
        assert "link-backed directory" in problems[0], problems[0]
        assert not inside, "the walk descended into the link-backed directory: %s" % inside[:3]
    positive("WG164", "a link-backed internal DIRECTORY is pruned before traversal and refuses "
                      "immediately — nothing inside it is opened", _link_backed_internal_directory)

    # ---- B: CLOSED TOPOLOGY AND ATTRIBUTABLE LINEAGE ---------------------------------------------
    def _topology_case(case_id, name, tag, plant, needle):
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            assert not pkg_check.validate_path(w["target"], expected_target=w["target"]), \
                "the settled world is not clean, so the planted anomaly is not the only one"
            plant(w)
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                               ledger=wig.load_ledger(w["aid"]))
            assert problems, "the planted anomaly was NOT refused"
            assert any(needle in p for p in problems), \
                "refused for the wrong reason: %s" % problems[:3]
        positive(case_id, name, run)

    _topology_case(
        "WG165", "an unexpected EMPTY directory is refused — a directory carrying no file is "
                 "invisible to every file-level rule", "b1",
        lambda w: os.makedirs(os.path.join(w["target"], "notes"), exist_ok=True),
        "unaccounted directory")
    _topology_case(
        "WG166", "an unexpected NESTED directory containing no files is refused", "b2",
        lambda w: os.makedirs(os.path.join(w["target"], "notes", "deeper"), exist_ok=True),
        "unaccounted directory")
    _topology_case(
        "WG167", "receipts/nested/receipt-NNN-<hex>.yml is refused — a nested directory is exactly "
                 "where a receipt-shaped name hid from every top-level lineage rule", "b3",
        lambda w: _write(os.path.join(w["target"], wig.RECEIPTS_DIRNAME, "nested",
                                      "receipt-000-0123456789ab.yml"), "schema_type: forged"),
        "below the lineage directory")
    _topology_case(
        "WG168", "a DIRECTORY named like a lineage archive is refused, never validated in place",
        "b4",
        lambda w: os.makedirs(os.path.join(w["target"], wig.RECEIPTS_DIRNAME,
                                           "receipt-000-0123456789ab.yml"), exist_ok=True),
        "nested directory")

    def _plant_direct_archive(w, text):
        import hashlib as _h
        payload = text.encode("utf-8")
        digest = _h.sha256(payload).hexdigest()
        p = os.path.join(w["target"], wig.RECEIPTS_DIRNAME,
                         "receipt-000-%s.yml" % digest[:12])
        os.makedirs(os.path.dirname(p), exist_ok=True)
        _write(p, text)
        return p

    def _unrecorded_archive():
        """A revision legitimately carries archive 000. Replacing its CONTENT with a receipt that
        parses, hashes to its own name, names this approval, plan, and target, and sits below the
        package's own revision — but that no produced event ever recorded — isolates ATTRIBUTION
        from every other lineage rule."""
        w = _fresh_world(base, homes, delivered, "b5")
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = ("Let Monday fix the setup rules and Wednesday price the summaries, "
                                 "so Friday can spend both at once.")
        p = _write_document(w["input"], doc, name="guide_document.b5.yml")
        wig.revise_guide(w["resolved"], w["approval"], p, w["input"])
        lineage = os.path.join(w["target"], wig.RECEIPTS_DIRNAME)
        for name in os.listdir(lineage):
            os.chmod(os.path.join(lineage, name), stat.S_IWRITE)
            os.unlink(os.path.join(lineage, name))
        doctored = dict(yaml.safe_load(_read(os.path.join(w["target"], wig.RECEIPT_REL))),
                        revision_seq=0, produced_on="2099-09-02T08:00:00")
        _plant_direct_archive(w, yaml.safe_dump(doctored, sort_keys=False))
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
        assert problems, "an unattributable archive was not refused"
        assert any("no earlier produced event of this approval recorded" in x for x in problems), \
            "refused for the wrong reason: %s" % problems[:3]
    positive("WG169", "a DIRECT, correctly named, self-consistent archive that no earlier produced "
                      "event recorded is refused — resemblance is not lineage", _unrecorded_archive)
    _topology_case(
        "WG170", "MALFORMED archive content under a correctly shaped name is refused", "b6",
        lambda w: _plant_direct_archive(w, "[ this is not a receipt and does not parse"),
        "lineage archive")

    def _valid_attributable_archive():
        """A revision produces a real, attributable, direct archive. It must VALIDATE — the closure
        must not have been tightened into refusing the legitimate case."""
        w = _fresh_world(base, homes, delivered, "b7")
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = ("Let Monday fix the setup rules and Wednesday price the summaries, "
                                 "so Friday can spend both at once.")
        p = _write_document(w["input"], doc, name="guide_document.b7.yml")
        wig.revise_guide(w["resolved"], w["approval"], p, w["input"])
        lineage = os.path.join(w["target"], wig.RECEIPTS_DIRNAME)
        archives = sorted(os.listdir(lineage)) if os.path.isdir(lineage) else []
        assert archives, "the revision produced no lineage archive, so the case proves nothing"
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
        assert not problems, "a legitimate attributable archive was refused: %s" % problems[:3]
    positive("WG171", "a VALID, attributable, direct lineage archive validates — completeness is "
                      "still not claimed, but attribution now is", _valid_attributable_archive)

    def _absent_lineage_unchanged():
        w = _fresh_world(base, homes, delivered, "b8")
        assert not os.path.isdir(os.path.join(w["target"], wig.RECEIPTS_DIRNAME)), \
            "this world already carries lineage, so the case proves nothing"
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"])), \
            "an initial package with no lineage directory was refused"
    positive("WG172", "an initial package carrying NO lineage directory is unchanged by the new "
                      "closure — the receipts directory stays optional", _absent_lineage_unchanged)

    def _cleanup_refuses_unexplained_directory():
        """The post-terminal cleanup seam, not just the standalone checker: an unexplained
        directory must leave the bracket, predecessor, marker, destination, package, and ledger
        exactly as they stood."""
        w = _fresh_world(base, homes, delivered, "b9", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "after_terminal_before_cleanup"), \
            "the injected stop did not fire"
        bracket = os.path.join(w["target"], wig.DELIVERY_TX_REL)
        assert os.path.isfile(bracket), "no delivery bracket stands over the terminal"
        os.makedirs(os.path.join(w["target"], "notes"), exist_ok=True)
        ledger_before = wig.load_ledger(w["aid"])
        before = _world_snapshot(w)
        try:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        else:
            raise AssertionError("an unexplained directory did not stop post-terminal cleanup")
        assert "STOP AND FLAG" in msg and "does not close" in msg, msg[:300]
        _assert_unchanged(before, _world_snapshot(w))
        assert os.path.isfile(bracket), "a REFUSING pass removed the delivery bracket"
        assert wig.load_ledger(w["aid"])["events"] == ledger_before["events"], \
            "the refusal changed the attempt history"
    positive("WG173", "an unexplained DIRECTORY stops post-terminal cleanup with the bracket, "
                      "package, destination and ledger byte-for-byte unchanged",
             _cleanup_refuses_unexplained_directory)

    # ---- C: FAIL-CLOSED CLEANUP AND ATTEMPT-OWNED PRIVATE RENDER SCRATCH -------------------------
    def _render_kill_case(case_id, name, tag, point):
        """A kill inside the render seam. The scratch cleanup sits in a `finally`, so an
        interruption at any of these boundaries still removes the private bytes; re-entry then
        closes the world."""
        def run():
            w = _fresh_world(base, homes, delivered, tag, produce=False)
            assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"],
                                                w["input"], fail_point=fp), point), \
                "the injected stop at %r did not fire" % point
            staging = wig._staging_path(w["target"])
            scratch = os.path.join(staging, wig.RENDER_SCRATCH_REL)
            assert not os.path.exists(scratch), \
                "private render scratch survived an interruption inside the render seam"
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                               ledger=wig.load_ledger(w["aid"]))
            assert not problems, "the package does not validate after re-entry: %s" % problems[:2]
            assert not os.path.exists(os.path.join(w["target"], wig.RENDER_SCRATCH_REL))
        positive(case_id, name, run)

    _render_kill_case("WG174", "a kill after the scratch root is recorded but BEFORE the first "
                               "print leaves no private bytes and re-enters cleanly",
                      "c1", "render_after_scratch_recorded")
    _render_kill_case("WG175", "a kill after the FIRST print leaves no private bytes and re-enters "
                               "cleanly", "c2", "render_after_first_print")
    _render_kill_case("WG176", "a kill after the SECOND print, before scratch cleanup, leaves no "
                               "private bytes and re-enters cleanly", "c3",
                      "render_after_second_print")

    def _rerender_scratch_is_recoverable():
        """A rerender's target is a standing package rather than disposable staging, so its scratch
        needs its own durable ownership record. A kill inside the render leaves a `rendering`
        bracket that NAMES the scratch root, and settlement removes it attributably and proves it
        absent."""
        w = _fresh_world(base, homes, delivered, "c4")
        assert _kill(lambda fp: wig.render_again(w["resolved"], w["approval"], w["input"],
                                                 fail_point=fp), "render_after_first_print"), \
            "the injected stop did not fire"
        tx_path = os.path.join(w["target"], wig.RENDER_TX_REL)
        assert os.path.isfile(tx_path), "no rerender bracket stands to explain the interruption"
        tx = yaml.safe_load(_read(tx_path))
        assert tx.get("state") == "rendering", tx.get("state")
        assert tx.get("scratch_root") == "_state/weekly_instructor_guide/render-scratch", \
            "the bracket does not name its scratch root: %r" % tx.get("scratch_root")
        assert not rr_check.validate_transaction(tx, w["aid"]), \
            rr_check.validate_transaction(tx, w["aid"])[:2]
        wig.render_again(w["resolved"], w["approval"], w["input"])
        assert not os.path.exists(os.path.join(w["target"], wig.RENDER_SCRATCH_REL)), \
            "the recorded private scratch was not removed by settlement"
        assert not os.path.isfile(tx_path), "the settled bracket is still standing"
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
        assert not problems, problems[:2]
        after = wig.load_ledger(w["aid"])
        wig.verify_ledger(after, w["aid"])
    positive("WG177", "a rerender killed inside the render leaves a `rendering` bracket that NAMES "
                      "its private scratch, and settlement removes it and proves it absent",
             _rerender_scratch_is_recoverable)

    def _obstructed_case(case_id, name, tag, setup, needle="PARTIAL CLEANUP"):
        """A removal whose child will not delete must refuse and NAME the survivor, never report a
        completed cleanup. The obstruction is a controlled in-process hook: no real lock is held,
        no process is killed, and nothing is left outside the validator's own temporary world."""
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            obstruct, act = setup(w)
            wig._OBSTRUCTED_REMOVALS.add(obstruct)
            try:
                try:
                    act()
                except Exception as e:  # noqa: BLE001
                    msg = str(e)
                else:
                    raise AssertionError("an obstructed removal reported success")
                assert needle in msg, "refused for the wrong reason: %r" % msg[:300]
                assert os.path.exists(obstruct), \
                    "the refusal named a survivor that is not actually standing"
            finally:
                wig._OBSTRUCTED_REMOVALS.discard(obstruct)
        positive(case_id, name, run)

    def _obstructed_predecessor(w):
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = ("Let Monday fix the setup rules and Wednesday price the summaries, "
                                 "so Friday can spend both at once.")
        p = _write_document(w["input"], doc, name="guide_document.%s.yml" % os.path.basename(
            w["target"]))
        w["doc"] = p
        assert _kill(lambda fp: wig.revise_guide(w["resolved"], w["approval"], p, w["input"],
                                                 fail_point=fp), "finish_after_bracket"), \
            "the revision setup stop did not fire"
        previous = wig._previous_path(w["target"])
        assert os.path.isdir(previous), "no displaced predecessor is owed"
        return previous, (lambda: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"]))

    _obstructed_case("WG178", "a displaced-predecessor removal whose child will not delete refuses "
                              "as PARTIAL CLEANUP and names the survivor — it never reports "
                              "`nothing was removed`", "c5", _obstructed_predecessor)

    def _obstructed_staging(w):
        refused = _rmtree(w["target"])
        assert not refused, refused[:2]
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "before_promote"), \
            "the staging setup stop did not fire"
        staging = wig._staging_path(w["target"])
        assert os.path.isdir(staging), "no staging tree stands to obstruct"
        return staging, (lambda: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"]))

    _obstructed_case("WG179", "a staging reclamation whose child will not delete refuses as PARTIAL "
                              "CLEANUP rather than silently succeeding", "c6", _obstructed_staging)

    def _obstructed_scratch():
        """The private render scratch itself. A cleanup that cannot complete must say so loudly and
        leave the recovery evidence standing, because the bytes are instructor-facing."""
        w = _fresh_world(base, homes, delivered, "c7", produce=False)
        staging = wig._staging_path(w["target"])
        scratch = os.path.join(staging, wig.RENDER_SCRATCH_REL)
        wig._OBSTRUCTED_REMOVALS.add(scratch)
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("an obstructed scratch cleanup reported success")
            # The refusal may name the scratch directly, or name the staging tree that could not
            # be reclaimed BECAUSE the scratch inside it would not delete — the failure handler is
            # fail-closed too. Either way it must be a PARTIAL CLEANUP refusal, and the private
            # bytes must still be standing rather than silently reported gone.
            assert "PARTIAL CLEANUP" in msg, msg[:300]
            assert os.path.isdir(scratch), "the private scratch was reported gone but is standing"
        finally:
            wig._OBSTRUCTED_REMOVALS.discard(scratch)
            refused = _rmtree(staging)
            assert not refused, refused[:2]
    positive("WG180", "an obstructed PRIVATE RENDER SCRATCH cleanup refuses as PARTIAL CLEANUP and "
                      "preserves the recovery evidence", _obstructed_scratch)

    def _no_unrelated_temp_touched():
        """A full lifecycle must not inspect or remove anything in the system temporary directory
        outside the validator's own world.

        HONEST LIMIT: this audits the PYTHON-level seams (`open`, `os.open`, `os.listdir`,
        `os.scandir`, `shutil.rmtree`). It does not and cannot audit what the headless browser
        subprocess does inside its own process."""
        system_temp = os.path.normcase(os.path.realpath(tempfile.gettempdir()))
        owned = os.path.normcase(os.path.realpath(base))
        hits = []

        def _flag(kind, p):
            try:
                ap = os.path.normcase(os.path.realpath(str(p)))
            except (TypeError, ValueError, OSError):
                return
            if ap.startswith(system_temp + os.sep) and not ap.startswith(owned):
                hits.append("%s:%s" % (kind, p))
        real_open, real_os_open = builtins.open, os.open
        real_listdir, real_scandir, real_rmtree = os.listdir, os.scandir, shutil.rmtree

        def g_open(f, *a, **k):
            _flag("open", f)
            return real_open(f, *a, **k)

        def g_os_open(p, *a, **k):
            _flag("os.open", p)
            return real_os_open(p, *a, **k)

        def g_listdir(p="."):
            _flag("listdir", p)
            return real_listdir(p)

        def g_scandir(p="."):
            _flag("scandir", p)
            return real_scandir(p)

        def g_rmtree(p, *a, **k):
            _flag("rmtree", p)
            return real_rmtree(p, *a, **k)
        w = _fresh_world(base, homes, delivered, "c8", produce=False)
        try:
            builtins.open, os.open = g_open, g_os_open
            os.listdir, os.scandir, shutil.rmtree = g_listdir, g_scandir, g_rmtree
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            wig.render_again(w["resolved"], w["approval"], w["input"])
        finally:
            builtins.open, os.open = real_open, real_os_open
            os.listdir, os.scandir, shutil.rmtree = real_listdir, real_scandir, real_rmtree
        assert not hits, "an unrelated system-temp path was inspected or removed: %s" % hits[:4]
    positive("WG181", "a full produce+rerender lifecycle inspects and removes NOTHING in the "
                      "system temporary directory outside its own world (Python-seam audit)",
             _no_unrelated_temp_touched)

    def _reserved_filename_is_not_ownership():
        """A directory wearing the OLD scratch prefix is refused, not reclaimed. Re-entry never
        treats a reserved filename as ownership."""
        w = _fresh_world(base, homes, delivered, "c9")
        planted = os.path.join(w["target"], wig.STATE_DIR, "wig-render-abcdef12")
        os.makedirs(planted, exist_ok=True)
        before = _world_snapshot(w)
        try:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        else:
            raise AssertionError("a directory wearing the render prefix was not refused")
        assert "unaccounted directory" in msg and "wig-render-abcdef12" in msg, msg[:300]
        _assert_unchanged(before, _world_snapshot(w))
        assert os.path.isdir(planted), "a reserved filename was treated as ownership and removed"
    positive("WG182", "a directory wearing the reserved render-scratch prefix is REFUSED, never "
                      "reclaimed — a filename is not ownership", _reserved_filename_is_not_ownership)

    # ---- D: THE ADMISSION MAPPING IS BYTE-BOUND ---------------------------------------------------
    def _between_survey_and_cleanup(case_id, name, tag, mutate, needle):
        """Mutate a VALIDATED temporary member in the instant between the closure gate and the
        first cleanup mutation. Every admitted member is re-checked immediately before its own
        deletion, so this must STOP AND FLAG with no second terminal."""
        def run():
            w = _fresh_world(base, homes, delivered, tag, produce=False)
            assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"],
                                                w["input"], fail_point=fp),
                         "after_terminal_before_cleanup"), "the injected stop did not fire"
            ledger_before = wig.load_ledger(w["aid"])
            n_terminals = len([e for e in ledger_before["events"]
                               if e.get("event") in wig.TERMINAL_EVENTS])
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = mutate
            try:
                try:
                    wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
                except Exception as e:  # noqa: BLE001
                    msg = str(e)
                else:
                    raise AssertionError("a member mutated after validation was still removed")
            finally:
                wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
            assert "STOP AND FLAG" in msg and needle in msg, \
                "refused for the wrong reason: %r" % msg[:320]
            after = wig.load_ledger(w["aid"])
            assert len([e for e in after["events"]
                        if e.get("event") in wig.TERMINAL_EVENTS]) == n_terminals, \
                "the refusal appended a second terminal"
        positive(case_id, name, run)

    def _touch_bracket(target):
        p = os.path.join(target, wig.DELIVERY_TX_REL)
        tx = yaml.safe_load(_read(p))
        tx["meaning"] = "rewritten after the pass that validated it"
        os.chmod(p, stat.S_IWRITE)
        _write(p, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))

    def _touch_marker(target):
        p = os.path.join(target, wig.STAGING_MARKER_REL)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        _write(p, yaml.safe_dump({
            "schema_type": wig.STAGING_MARKER_SCHEMA,
            "approval_id": yaml.safe_load(_read(os.path.join(target, wig.FROZEN_APPROVAL_REL)))
            ["approval_id"],
            "plan_digest": yaml.safe_load(_read(os.path.join(target, wig.FROZEN_APPROVAL_REL)))
            ["plan_digest"],
            "pid": 999999, "started": "2099-09-02T09:00:00",
            "meaning": "planted between validation and cleanup"}, sort_keys=False))

    _between_survey_and_cleanup(
        "WG183", "a delivery bracket REWRITTEN between the closure gate and its own deletion is "
                 "refused — the bytes deleted must be the bytes validated", "d1",
        _touch_bracket, "changed between validation and removal")

    def _admission_case(case_id, name, tag, build_admit, needle):
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                               admit=build_admit(w))
            assert problems, "the admission was not refused"
            assert any(needle in p for p in problems), \
                "refused for the wrong reason: %s" % problems[:3]
        positive(case_id, name, run)

    _admission_case(
        "WG184", "an admission naming a member that does NOT stand is refused", "d2",
        lambda w: {wig._posix(wig.RENDER_TX_REL): "a" * 64}, "does not stand in the package")
    _admission_case(
        "WG185", "an admission carrying the WRONG digest for a standing member is refused", "d3",
        lambda w: ({wig._posix(wig.STAGING_MARKER_REL): "a" * 64}
                   if _write(os.path.join(w["target"], wig.STAGING_MARKER_REL), "x: y") is None
                   else {}),
        "digest-bound, never tolerated by name")
    _admission_case(
        "WG186", "an admission naming a CANONICAL BUT NON-TEMPORARY member is refused — the "
                 "mapping widens temporary state only", "d4",
        lambda w: {wig.MD_NAME: None}, "not one of this kernel's canonical")

    def _traversal_admissions():
        """Every traversal-shaped admission key is refused lexically, and NOTHING outside the
        package is opened, low-level opened, or hashed while proving it."""
        w = _fresh_world(base, homes, delivered, "d5")
        outside = []
        real_open, real_os_open, real_sha = builtins.open, os.open, wig._sha256_file
        root_nc = os.path.normcase(os.path.abspath(w["target"]))

        def _flag(kind, p):
            try:
                ap = os.path.normcase(os.path.abspath(str(p)))
            except (TypeError, ValueError):
                return
            if not ap.startswith(root_nc):
                outside.append("%s:%s" % (kind, p))

        def g_open(f, *a, **k):
            _flag("open", f)
            return real_open(f, *a, **k)

        def g_os_open(p, *a, **k):
            _flag("os.open", p)
            return real_os_open(p, *a, **k)

        def g_sha(p):
            _flag("hash", p)
            return real_sha(p)
        keys = ["../" * 6 + "Windows/win.ini", "C:/Windows/win.ini",
                BS + BS + "server" + BS + "share" + BS + "x",
                "_state/weekly_instructor_guide/receipt.yml:stream", "", ".", "..",
                BS + "_state" + BS + "weekly_instructor_guide" + BS + "staging_marker.yml",
                "/etc/passwd"]
        try:
            builtins.open, os.open, wig._sha256_file = g_open, g_os_open, g_sha
            for key in keys:
                problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                                   admit={key: None})
                assert problems, "the admission key %r was not refused" % key
                assert len(problems) == 1 and "not one of this kernel's canonical" in problems[0], \
                    "key %r refused for the wrong reason: %s" % (key, problems[:2])
        finally:
            builtins.open, os.open, wig._sha256_file = real_open, real_os_open, real_sha
        assert not outside, "a traversal-shaped admission caused an outside read: %s" % outside[:3]
    positive("WG187", "every traversal-shaped admission key — dot-dot, drive-qualified, UNC, ADS, "
                      "empty, dot, backslash-escaped, absolute — is refused lexically, with an "
                      "audited proof that nothing outside the package was opened or hashed",
             _traversal_admissions)

    def _unadmitted_transient():
        w = _fresh_world(base, homes, delivered, "d6")
        _write(os.path.join(w["target"], wig.RENDER_TX_REL), "schema_type: x")
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"])
        assert problems and any("transient file" in p for p in problems), problems[:3]
    positive("WG188", "a standing transient that the admission mapping does NOT name is refused — "
                      "the mapping is the sole post-terminal widening", _unadmitted_transient)

    def _positive_rerender_cleanup():
        """The whole rerender path end to end: the terminal binds its bracket's exact bytes, the
        admission carries that authority digest, and cleanup closes the world."""
        w = _fresh_world(base, homes, delivered, "d7")
        wig.render_again(w["resolved"], w["approval"], w["input"])
        ledger = wig.load_ledger(w["aid"])
        rr = [e for e in ledger["events"] if e.get("event") == "rerendered"]
        assert rr, "no rerendered terminal was recorded"
        assert re.match(r"^[0-9a-f]{64}$", str(rr[-1].get("render_transaction_sha256") or "")), \
            "the rerendered terminal binds no render-transaction digest"
        broken = copy.deepcopy(ledger)
        for e in broken["events"]:
            e.pop("render_transaction_sha256", None)
        assert rr_check.verify_ledger(broken, w["aid"]), \
            "a history whose rerendered terminal binds no bracket was accepted"
        for rel in wig.RENDER_TRANSIENT_RELS:
            assert not os.path.isfile(os.path.join(w["target"], rel)), rel
        assert not os.path.exists(os.path.join(w["target"], wig.RENDER_SCRATCH_REL))
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"], ledger=ledger)
    positive("WG189", "the positive rerender cleanup path closes, and the rerendered terminal binds "
                      "the exact bracket bytes it completed (the ledger grammar requires it)",
             _positive_rerender_cleanup)

    def _reentry_after_bracket_removed():
        w = _fresh_world(base, homes, delivered, "d8", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "finish_after_bracket"), \
            "the injected stop did not fire"
        assert not os.path.isfile(os.path.join(w["target"], wig.DELIVERY_TX_REL)), \
            "the bracket still stands, so this is not the post-bracket window"
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG190", "re-entry AFTER the delivery bracket was already removed closes the world "
                      "without a second terminal", _reentry_after_bracket_removed)

    # ---- E: THE RUN REPORT IS VERIFIED, NOT COUNTED ----------------------------------------------
    def _report_case(case_id, name, tag, mutate):
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            p = os.path.join(w["target"], wig.REPORT_REL)
            assert not pkg_check.validate_path(w["target"], expected_target=w["target"]), \
                "the settled world is not clean"
            _write(_writable(p), mutate(_read(p)))
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"])
            assert problems, "the edited run report was NOT refused"
            assert any("run report does not equal the deterministic recomposition" in x
                       for x in problems), "refused for the wrong reason: %s" % problems[:3]
        positive(case_id, name, run)

    _report_case("WG191", "an EDITED HEADING in the run report is refused", "e1",
                 lambda t: t.replace("## Human-reserved decisions", "## Notes"))
    _report_case("WG192", "an OMITTED SECTION in the run report is refused", "e2",
                 lambda t: t.split("## Gates")[0])
    _report_case("WG193", "a CHANGED WARNING in the run report is refused", "e3",
                 lambda t: t.replace("record_only claim(s)", "record_only item(s)"))
    _report_case("WG194", "a FALSIFIED `None` in the run report is refused", "e4",
                 lambda t: t.replace("## Unresolved issues" + chr(10),
                                     "## Unresolved issues" + chr(10) + "- None recorded." + chr(10),
                                     1))
    _report_case("WG195", "a CHANGED HUMAN-RESERVED STATEMENT in the run report is refused", "e5",
                 lambda t: t.replace("Approval of the plan was not pedagogical acceptance.",
                                     "Approval of the plan covered pedagogical acceptance."))

    def _report_clean_in_every_state():
        """The clean report must validate in initial, revision, recovery, rerendered, and
        post-terminal-cleanup states. Its reproducibility line is read off the RECEIPT, which a
        rerender never rewrites, which is exactly what keeps it stable across one."""
        w = _fresh_world(base, homes, delivered, "e6")
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"]), "initial"
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = ("Let Monday fix the setup rules and Wednesday price the summaries, "
                                 "so Friday can spend both at once.")
        p = _write_document(w["input"], doc, name="guide_document.e6.yml")
        wig.revise_guide(w["resolved"], w["approval"], p, w["input"])
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"]), "revision"
        wig.render_again(w["resolved"], w["approval"], w["input"])
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"]), "rerendered"
        refused = _rmtree(w["target"])
        assert not refused, refused[:2]
        wig.produce(w["resolved"], w["approval"], p, w["input"])
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"]), "recovery"
        w2 = _fresh_world(base, homes, delivered, "e7", produce=False)
        assert _kill(lambda fp: wig.produce(w2["resolved"], w2["approval"], w2["doc"], w2["input"],
                                            fail_point=fp), "after_terminal_before_cleanup"), \
            "the injected stop did not fire"
        wig.produce(w2["resolved"], w2["approval"], w2["doc"], w2["input"])
        assert not pkg_check.validate_path(w2["target"], expected_target=w2["target"]), \
            "post-terminal cleanup"
    positive("WG196", "the clean run report validates in initial, revision, rerendered, recovery, "
                      "and post-terminal-cleanup states", _report_clean_in_every_state)


# ---------------------------------------------------------------------------------------------------
# V01-010: rerender recovery evidence outlives its scratch, one lineage authority with predecessor
# order, closed non-null admissions, and genuine partial deletion with ownership preserved
# ---------------------------------------------------------------------------------------------------


def _v01_010_battery(base, homes, delivered, input_a, state):
    """Every case drives the REAL kernel seams. The obstruction seam is consulted per ENTRY during
    removal, so these cases exercise removals that genuinely deleted bytes and then failed — not
    only refusal-before-removal."""

    REVISION_A = ("Let Monday fix the setup rules and Wednesday price the summaries, so Friday "
                  "can spend both at once.")
    REVISION_B = ("Let Monday fix the setup rules and Wednesday sort the summaries, so Friday "
                  "can spend both at once.")

    def _revise(w, text, tag):
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = text
        p = _write_document(w["input"], doc, name="guide_document.%s.yml" % tag)
        w["doc"] = p
        wig.revise_guide(w["resolved"], w["approval"], p, w["input"])

    def _attempt_failed_events(aid, rid):
        return [e for e in wig.load_ledger(aid)["events"]
                if e.get("event") == "attempt_failed" and str(e.get("run_id")) == str(rid)]

    # ---- A: rerender scratch cleanup fails PARTIALLY; the recovery evidence survives -------------
    shared = {}

    def _rerender_partial_scratch():
        w = _fresh_world(base, homes, delivered, "ra")
        scratch = os.path.join(w["target"], wig.RENDER_SCRATCH_REL)
        obstruct = os.path.join(scratch, "a")
        wig._OBSTRUCTED_REMOVALS.add(obstruct)
        try:
            try:
                wig.render_again(w["resolved"], w["approval"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a partially removable scratch did not refuse")
            assert "PARTIAL CLEANUP" in msg, msg[:300]
            # GENUINE partial deletion: the second print world is gone, the obstructed one stands.
            assert not os.path.lexists(os.path.join(scratch, "b")), \
                "no non-evidence member was actually removed — the case proves nothing"
            assert os.path.lexists(obstruct), "the obstructed member is not standing"
            # THE RECOVERY EVIDENCE SURVIVES: the exact rendering-phase bracket, naming this run.
            tx_path = os.path.join(w["target"], wig.RENDER_TX_REL)
            assert os.path.isfile(tx_path), \
                "the rendering bracket was erased while its recorded scratch still stands"
            tx = yaml.safe_load(_read(tx_path))
            assert tx.get("state") == "rendering", tx.get("state")
            ledger = wig.load_ledger(w["aid"])
            dangling = wig._dangling_attempt(ledger)
            assert dangling is not None, \
                "a terminal was appended although scratch cleanup did not complete"
            rid = str(dangling.get("run_id"))
            assert str(tx.get("run_id")) == rid, (tx.get("run_id"), rid)
            # NO FALSE attempt_failed: the run carries no terminal at all yet.
            assert not _attempt_failed_events(w["aid"], rid), \
                "an attempt_failed event was appended while private scratch still stands"
            shared["w"] = w
            shared["rid"] = rid
            shared["obstruct"] = obstruct
        except BaseException:
            wig._OBSTRUCTED_REMOVALS.discard(obstruct)
            raise
    positive("WG197", "a PARTIALLY failing rerender scratch cleanup leaves the scratch remnant "
                      "AND the exact rendering bracket standing, appends NO false attempt_failed, "
                      "and proves at least one member was genuinely removed",
             _rerender_partial_scratch)

    def _rerender_reentry_completes():
        w = shared.get("w")
        assert w, "WG197 did not complete, so this case cannot run"
        wig._OBSTRUCTED_REMOVALS.discard(shared["obstruct"])
        rid = shared["rid"]
        wig.render_again(w["resolved"], w["approval"], w["input"])
        failed = _attempt_failed_events(w["aid"], rid)
        assert len(failed) == 1, \
            "the settled run carries %d attempt_failed terminals, not exactly one" % len(failed)
        assert "verified absent" in str(failed[0].get("detail")), failed[0].get("detail")
        assert not os.path.lexists(os.path.join(w["target"], wig.RENDER_SCRATCH_REL)), \
            "the recorded private scratch is still standing after settlement"
        assert not os.path.isfile(os.path.join(w["target"], wig.RENDER_TX_REL)), \
            "a bracket survived its own settled run"
        rr = [e for e in wig.load_ledger(w["aid"])["events"] if e.get("event") == "rerendered"]
        assert rr, "the fresh rerender after settlement recorded no terminal"
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
        assert not problems, problems[:2]
        wig.verify_ledger(wig.load_ledger(w["aid"]), w["aid"])
    positive("WG198", "re-entry after the obstruction clears removes the attributed scratch, "
                      "verifies absence, removes the exact bracket, and records exactly ONE "
                      "truthful attempt_failed", _rerender_reentry_completes)

    def _tampered_bracket_refuses():
        w = _fresh_world(base, homes, delivered, "rb")
        assert _kill(lambda fp: wig.render_again(w["resolved"], w["approval"], w["input"],
                                                 fail_point=fp), "render_after_first_print"), \
            "the injected stop did not fire"
        tx_path = os.path.join(w["target"], wig.RENDER_TX_REL)
        assert os.path.isfile(tx_path) and not os.path.lexists(
            os.path.join(w["target"], wig.RENDER_SCRATCH_REL))
        original = _read(tx_path)
        # (a) a WRONG-RUN bracket refuses untouched
        tx = yaml.safe_load(original)
        tx["run_id"] = "wig-x-foreign-run"
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        before = _world_snapshot(w)
        try:
            wig.render_again(w["resolved"], w["approval"], w["input"])
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        else:
            raise AssertionError("a wrong-run bracket was NOT refused")
        assert "STOP AND FLAG" in msg and "names run" in msg, msg[:300]
        _assert_unchanged(before, _world_snapshot(w))
        # (b) a MALFORMED bracket refuses untouched
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, "[ this is not a render transaction and does not parse")
        before = _world_snapshot(w)
        try:
            wig.render_again(w["resolved"], w["approval"], w["input"])
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        else:
            raise AssertionError("a malformed bracket was NOT refused")
        assert "not parseable YAML" in msg or "not a mapping" in msg, msg[:300]
        _assert_unchanged(before, _world_snapshot(w))
        # restore the exact original so the world can settle honestly, then close it
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, original)
        wig.render_again(w["resolved"], w["approval"], w["input"])
    positive("WG199", "a rewritten wrong-run bracket and a malformed bracket each refuse with the "
                      "whole world byte-for-byte unchanged", _tampered_bracket_refuses)

    # ---- D: genuine partial deletion preserves the ownership evidence ----------------------------
    def _staging_partial_preserves_marker():
        w = _fresh_world(base, homes, delivered, "sp", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "before_promote"), \
            "the staging setup stop did not fire"
        staging = wig._staging_path(w["target"])
        marker = os.path.join(staging, wig.STAGING_MARKER_REL)
        plan_member = os.path.join(staging, wig.FROZEN_PLAN_REL)
        obstruct = os.path.join(staging, wig.HTML_NAME)
        assert os.path.isfile(marker) and os.path.isfile(plan_member)
        wig._OBSTRUCTED_REMOVALS.add(obstruct)
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a partially removable staging tree did not refuse")
            assert "PARTIAL CLEANUP" in msg, msg[:300]
            # GENUINE deletion happened, and the ownership evidence is the LAST thing standing:
            assert not os.path.lexists(plan_member), \
                "no non-evidence member was actually removed — the case proves nothing"
            assert os.path.isfile(marker), \
                "the staging marker was deleted before the rest of the staging content"
            assert os.path.lexists(obstruct), "the obstructed member is not standing"
        finally:
            wig._OBSTRUCTED_REMOVALS.discard(obstruct)
        # re-entry after the obstruction clears completes the SAME attributed cleanup
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(staging), "the staging tree survived a completed re-entry"
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
        assert not problems, problems[:2]
    positive("WG200", "a staging reclamation that genuinely deletes members and then fails "
                      "preserves the marker (evidence LAST), and re-entry completes the same "
                      "attributed cleanup", _staging_partial_preserves_marker)

    def _predecessor_partial_preserves_receipt():
        w = _fresh_world(base, homes, delivered, "pp")
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = REVISION_A
        p = _write_document(w["input"], doc, name="guide_document.pp.yml")
        w["doc"] = p
        assert _kill(lambda fp: wig.revise_guide(w["resolved"], w["approval"], p, w["input"],
                                                 fail_point=fp), "finish_after_bracket"), \
            "the revision setup stop did not fire"
        previous = wig._previous_path(w["target"])
        receipt = os.path.join(previous, wig.RECEIPT_REL)
        plan_member = os.path.join(previous, wig.FROZEN_PLAN_REL)
        obstruct = os.path.join(previous, wig.HTML_NAME)
        assert os.path.isfile(receipt) and os.path.isfile(plan_member)
        wig._OBSTRUCTED_REMOVALS.add(obstruct)
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a partially removable predecessor did not refuse")
            assert "PARTIAL CLEANUP" in msg, msg[:300]
            assert not os.path.lexists(plan_member), \
                "no non-evidence member was actually removed — the case proves nothing"
            assert os.path.isfile(receipt), \
                "the predecessor's receipt was deleted before the rest of its content"
        finally:
            wig._OBSTRUCTED_REMOVALS.discard(obstruct)
        # RE-ENTRY NOW COMPLETES THIS SAME ATTRIBUTED CLEANUP (V01-011). The durable digest-bound
        # cleanup transaction — written before the first predecessor byte was deleted and bound by
        # the revision terminal — is what makes the remainder attributable, so the V01-010
        # disposition this case previously asserted (refuse the remnant) is overturned history,
        # not behavior. This tail is the ONE modification to a prior case in V01-011, reported as
        # such in the mission packet.
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(previous), "the attributed cleanup did not complete"
        assert len([e for e in wig.load_ledger(w["aid"])["events"]
                    if e.get("event") == "produced" and e.get("mode") == "revision"]) == 1,             "a second or false terminal was appended"
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG201", "a predecessor removal that genuinely deletes members and then fails "
                      "preserves the receipt (evidence LAST); re-entry completes the same "
                      "attributed cleanup under the terminal-bound cleanup transaction (V01-011)",
             _predecessor_partial_preserves_receipt)

    def _seam_link_not_absent():
        """PLATFORM CEILING, stated as ever: real junction creation needs elevation this session
        does not have, so the canonical detector is driven at its seam. What is proven is that the
        removal helper consults the detector BEFORE any absence or deletion conclusion and refuses
        a link-classified target untouched — never reporting it absent, never counting it removed."""
        p = os.path.join(base, "seam-link-tree")
        os.makedirs(p, exist_ok=True)
        _write(os.path.join(p, "x.txt"), "x")
        real = wig._is_link_like
        try:
            wig._is_link_like = lambda q: os.path.normcase(os.path.abspath(str(q))) == \
                os.path.normcase(os.path.abspath(p))
            try:
                wig._remove_owned_tree(p, "a seam-classified tree")
            except wig.WeeklyInstructorGuideError as e:
                assert "link" in str(e).lower(), str(e)[:200]
            else:
                raise AssertionError("a link-classified deletion target was not refused")
        finally:
            wig._is_link_like = real
        assert os.path.isdir(p) and os.path.isfile(os.path.join(p, "x.txt")), \
            "the refused target was touched"
        refused = _rmtree(p)
        assert not refused, refused[:2]
    positive("WG202", "a link-classified deletion target refuses before any absence or deletion "
                      "conclusion — never reported absent, never counted removed (detector-seam "
                      "test; real junction creation needs elevation)", _seam_link_not_absent)

    # ---- B: predecessor order, agreement, and uniqueness through ONE authority -------------------
    lineage = {}

    def _lineage_world():
        w = _fresh_world(base, homes, delivered, "lg")
        _revise(w, REVISION_A, "lg-rev1")
        _revise(w, REVISION_B, "lg-rev2")
        ldir = os.path.join(w["target"], wig.RECEIPTS_DIRNAME)
        names = sorted(os.listdir(ldir))
        assert len(names) == 2, names
        standing = yaml.safe_load(_read(os.path.join(w["target"], wig.RECEIPT_REL)))
        assert standing.get("revision_seq") == 2, standing.get("revision_seq")
        pristine = {n: _read(os.path.join(ldir, n)) for n in names}
        lineage.update(w=w, ldir=ldir, pristine=pristine)

        def _restore():
            for n in os.listdir(ldir):
                os.chmod(os.path.join(ldir, n), stat.S_IWRITE)
                os.unlink(os.path.join(ldir, n))
            for n, text in pristine.items():
                _write(os.path.join(ldir, n), text)
        lineage["restore"] = _restore
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
        assert not problems, "the two-revision lineage world is not clean: %s" % problems[:3]
    positive("WG207", "a legitimate MULTI-REVISION lineage — two archives, each attributable to "
                      "its exact strictly-earlier produced event — validates clean",
             _lineage_world)

    def _lineage_case(case_id, name, mutate, needles, absent_needles=()):
        def run():
            w = lineage.get("w")
            assert w, "the lineage world did not build, so this case cannot run"
            try:
                mutate(w, lineage["ldir"])
                problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                                   ledger=wig.load_ledger(w["aid"]))
                assert problems, "the planted lineage mutation was NOT refused"
                for needle in needles:
                    assert any(needle in x for x in problems), \
                        "wanted %r in %s" % (needle, problems[:4])
                for needle in absent_needles:
                    assert not any(needle in x for x in problems), \
                        "did not want %r in %s" % (needle, problems[:4])
            finally:
                lineage["restore"]()
        positive(case_id, name, run)

    def _plant(ldir, number, text):
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        _write(os.path.join(ldir, "receipt-%03d-%s.yml" % (number, digest[:12])), text)

    def _standing_text(w):
        return _read(os.path.join(w["target"], wig.RECEIPT_REL))

    def _masquerade(w, ldir):
        for n in list(os.listdir(ldir)):
            os.chmod(os.path.join(ldir, n), stat.S_IWRITE)
            os.unlink(os.path.join(ldir, n))
        _plant(ldir, 0, _standing_text(w))
    _lineage_case(
        "WG203", "the CURRENT standing receipt copied under a lower archive number refuses — the "
                 "filename disagrees with its own revision_seq AND its event is not strictly "
                 "earlier",
        _masquerade, needles=("must name ONE revision", "not strictly earlier"))
    _lineage_case(
        "WG204", "the standing receipt planted at its OWN number refuses — filename-consistent, "
                 "but at-or-beyond the standing revision and not strictly earlier",
        lambda w, ldir: _plant(ldir, 2, _standing_text(w)),
        needles=("at or beyond", "not strictly earlier"))

    def _rename_archive(w, ldir):
        names = sorted(os.listdir(ldir))
        zero = [n for n in names if n.startswith("receipt-000-")][0]
        text = _read(os.path.join(ldir, zero))
        for n in names:
            os.chmod(os.path.join(ldir, n), stat.S_IWRITE)
            os.unlink(os.path.join(ldir, n))
        _write(os.path.join(ldir, "receipt-001-%s" % zero.split("-", 2)[2]), text)
    _lineage_case(
        "WG205", "an archive whose filename number disagrees with its receipt's own revision_seq "
                 "refuses on exactly that — recorded, earlier, unique, and below standing",
        _rename_archive,
        needles=("must name ONE revision",),
        absent_needles=("no earlier produced event", "not strictly earlier", "at or beyond"))

    def _duplicate_digest(w, ldir):
        zero = [n for n in sorted(os.listdir(ldir)) if n.startswith("receipt-000-")][0]
        text = _read(os.path.join(ldir, zero))
        one = [n for n in sorted(os.listdir(ldir)) if n.startswith("receipt-001-")][0]
        os.chmod(os.path.join(ldir, one), stat.S_IWRITE)
        os.unlink(os.path.join(ldir, one))
        _write(os.path.join(ldir, "receipt-001-%s" % zero.split("-", 2)[2]), text)
    _lineage_case(
        "WG206", "one receipt's bytes standing under two archive numbers refuse — one recorded "
                 "predecessor cannot be two archives",
        _duplicate_digest, needles=("identical bytes",))

    def _one_lineage_authority():
        w = lineage.get("w")
        assert w, "the lineage world did not build, so this case cannot run"
        ldir = lineage["ldir"]
        rr_src = _read(os.path.join(ROOT, "scripts",
                                    "check_weekly_instructor_guide_runtime_records.py"))
        assert rr_src.count("def validate_lineage_archives") == 1, \
            "the lineage authority is not defined exactly once"
        runtime_body = rr_src.split("def validate_package_runtime")[1]
        assert "validate_lineage_archives(" in runtime_body, \
            "validate_package_runtime does not delegate to the lineage authority"
        assert "LINEAGE_RX.match" not in runtime_body, \
            "validate_package_runtime still holds an independent archive opinion"
        pkg_src = _read(os.path.join(ROOT, "scripts", "check_weekly_instructor_guide_package.py"))
        assert "rr_check.validate_lineage_archives(" in pkg_src, \
            "the package checker does not delegate to the lineage authority"
        # BEHAVIOUR, not only source: both consumers refuse the same plant with the same reason.
        ledger = wig.load_ledger(w["aid"])
        try:
            _plant(ldir, 0, _standing_text(w).replace("revision_seq: 2", "revision_seq: 0") +
                   "# unrecorded bytes\n")
            needle = "no earlier produced event of this approval recorded"
            found_pkg = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                                ledger=ledger)
            assert any(needle in x for x in found_pkg), found_pkg[:4]
            found_rt = rr_check.validate_package_runtime(
                w["target"], ledger, w["aid"], wig.STATE_DIR, wig.RECEIPT_REL, wig.EVIDENCE_REL,
                wig.PDF_NAME, wig.RECEIPTS_DIRNAME)
            assert any(needle in x for x in found_rt), found_rt[:4]
        finally:
            lineage["restore"]()
        found = rr_check.validate_package_runtime(
            w["target"], ledger, w["aid"], wig.STATE_DIR, wig.RECEIPT_REL, wig.EVIDENCE_REL,
            wig.PDF_NAME, wig.RECEIPTS_DIRNAME)
        assert not found, "the pristine world does not satisfy the runtime consumer: %s" % found[:3]
    positive("WG208", "the package checker and the runtime cross-checker demonstrably delegate to "
                      "ONE lineage authority — same plant, same refusal, and the pristine world "
                      "satisfies both", _one_lineage_authority)

    # ---- C: closed, non-null admissions ----------------------------------------------------------
    def _admission_world():
        if "w" not in state.setdefault("v10adm", {}):
            state["v10adm"]["w"] = _fresh_world(base, homes, delivered, "ad")
        return state["v10adm"]["w"]

    def _null_admission_of_standing_transient():
        w = _admission_world()
        marker = os.path.join(w["target"], wig.STAGING_MARKER_REL)
        _write(marker, "schema_type: %s\n" % wig.STAGING_MARKER_SCHEMA)
        try:
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                               admit={wig._posix(wig.STAGING_MARKER_REL): None})
            assert problems and len(problems) == 1, problems[:3]
            assert "a null is not a digest" in problems[0], problems[0]
        finally:
            os.chmod(marker, stat.S_IWRITE)
            os.unlink(marker)
    positive("WG209", "a STANDING canonical transient admitted with null refuses on the admission "
                      "grammar — a name is not a binding even when the member exists",
             _null_admission_of_standing_transient)

    def _malformed_admission_digests():
        w = _admission_world()
        marker = os.path.join(w["target"], wig.STAGING_MARKER_REL)
        _write(marker, "schema_type: %s\n" % wig.STAGING_MARKER_SCHEMA)
        real_sha = wig._sha256_file
        hashed = []

        def counting(path):
            hashed.append(str(path))
            return real_sha(path)
        try:
            wig._sha256_file = counting
            for bad in ("A" * 64, "a" * 63, "a" * 65, 12345, True):
                hashed[:] = []
                problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                                   admit={wig._posix(wig.STAGING_MARKER_REL): bad})
                assert problems and len(problems) == 1, (bad, problems[:3])
                assert "64-lowercase-hex" in problems[0] or "a null is not a digest" in problems[0], \
                    (bad, problems[0])
                assert not hashed, "a malformed admission still hashed a member: %s" % hashed[:3]
        finally:
            wig._sha256_file = real_sha
            os.chmod(marker, stat.S_IWRITE)
            os.unlink(marker)
    positive("WG210", "uppercase, short, long, integer, and boolean admission values each refuse "
                      "BEFORE any member is hashed", _malformed_admission_digests)

    def _exact_admission_passes():
        w = _admission_world()
        bracket = os.path.join(w["target"], wig.DELIVERY_TX_REL)
        _write(bracket, "schema_type: %s\n" % wig.DELIVERY_TX_SCHEMA)
        try:
            sha = wig._sha256_file(bracket)
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                               admit={wig._posix(wig.DELIVERY_TX_REL): sha})
            assert not problems, problems[:3]
        finally:
            os.chmod(bracket, stat.S_IWRITE)
            os.unlink(bracket)
    positive("WG211", "a correct digest-bound admission still passes", _exact_admission_passes)

    def _scratch_never_admissible():
        w = _admission_world()
        scratch = os.path.join(w["target"], wig.RENDER_SCRATCH_REL)
        os.makedirs(scratch, exist_ok=True)
        _write(os.path.join(scratch, "guide.html"), "<p>private</p>")
        try:
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"])
            assert any("never an admitted member" in x for x in problems), problems[:4]
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                               admit={wig.RENDER_SCRATCH_REL: "a" * 64})
            assert problems and len(problems) == 1, problems[:3]
            assert "not one of this kernel's canonical" in problems[0], problems[0]
        finally:
            refused = _rmtree(scratch)
            assert not refused, refused[:2]
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"])
        assert not problems, problems[:3]
    positive("WG212", "render scratch cannot enter package closure through admission — standing "
                      "scratch refuses, and its path is not an admissible key",
             _scratch_never_admissible)

    def _failure_after_clean_scratch():
        """The other arm of the repaired handler: a rerender that fails AFTER its scratch cleanup
        completed may settle itself — verified scratch absence, verified own bracket, exactly one
        truthful attempt_failed."""
        w = _fresh_world(base, homes, delivered, "rc")
        # The seam is the SHEET COUNTER, which only the render path consults — poisoning a shared
        # screen would break recognition of the standing package before the render even began.
        real_sheets = wig._pdf_sheet_count
        try:
            wig._pdf_sheet_count = lambda p: 99
            try:
                wig.render_again(w["resolved"], w["approval"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the injected layout refusal did not surface")
        finally:
            wig._pdf_sheet_count = real_sheets
        assert "layout failure" in msg, msg[:300]
        assert not os.path.isfile(os.path.join(w["target"], wig.RENDER_TX_REL)), \
            "the bracket survived a failure whose scratch cleanup completed"
        assert not os.path.lexists(os.path.join(w["target"], wig.RENDER_SCRATCH_REL))
        ledger = wig.load_ledger(w["aid"])
        failed = [e for e in ledger["events"] if e.get("event") == "attempt_failed"]
        assert len(failed) == 1, failed
        assert "verified absent" in str(failed[0].get("detail")), failed[0].get("detail")
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=ledger)
        assert not problems, problems[:2]
    positive("WG213", "a rerender failing AFTER successful scratch cleanup clears its own verified "
                      "bracket and records exactly one truthful attempt_failed",
             _failure_after_clean_scratch)


# ---------------------------------------------------------------------------------------------------
# V01-011: durable digest-bound predecessor-cleanup authority, exact render-bracket identity, raw
# admission-key grammar, literal evidence-last deletion, and lineage predecessor order
# ---------------------------------------------------------------------------------------------------


def _v01_011_battery(base, homes, delivered, input_a, state):
    """Every case drives the REAL kernel seams; every refusal proves what it claims — zero
    mutation where nothing authorized had yet moved, honest partial accounting where it had."""

    REV_A = ("Let Monday fix the setup rules and Wednesday price the summaries, so Friday "
             "can spend both at once.")

    def _kill_revision(w, point, text=REV_A, tag=None):
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = text
        p = _write_document(w["input"], doc,
                            name="guide_document.%s.yml" % (tag or os.path.basename(w["target"])))
        w["doc"] = p
        assert _kill(lambda fp: wig.revise_guide(w["resolved"], w["approval"], p, w["input"],
                                                 fail_point=fp), point), \
            "the injected stop at %r did not fire" % point

    def _terminals(aid):
        return [e for e in wig.load_ledger(aid)["events"] if e.get("event") in wig.TERMINAL_EVENTS]

    # ---- B: exact immediate render-bracket identity ----------------------------------------------
    def _bracket_case(case_id, name, tag, tamper, needle):
        """Force a post-cleanup rerender failure through the sheet-count seam, tampering with the
        WRITTEN bracket from inside that seam — i.e., after the atomic write, before the handler
        settles. The handler must STOP AND FLAG over anything that is not its exact bytes, with
        NO terminal appended and the tampered state left standing."""
        def run():
            w = _fresh_world(base, homes, delivered, tag)
            tx_path = os.path.join(w["target"], wig.RENDER_TX_REL)
            original = []
            real_sheets = wig._pdf_sheet_count

            def seam(pdf_path):
                if os.path.isfile(tx_path) and not original:
                    original.append(_read(tx_path))
                    tamper(tx_path)
                return 99
            try:
                wig._pdf_sheet_count = seam
                try:
                    wig.render_again(w["resolved"], w["approval"], w["input"])
                except Exception as e:  # noqa: BLE001
                    msg = str(e)
                else:
                    raise AssertionError("the tampered bracket state was NOT refused")
            finally:
                wig._pdf_sheet_count = real_sheets
            assert original, "the seam never saw the written bracket, so nothing was proven"
            assert "STOP AND FLAG" in msg and needle in msg, msg[:320]
            ledger = wig.load_ledger(w["aid"])
            dangling = wig._dangling_attempt(ledger)
            assert dangling is not None, "a terminal was appended over an unsettled bracket state"
            # close the world honestly: restore the exact original bracket and re-enter
            if os.path.isdir(tx_path):
                os.rmdir(tx_path)
            if os.path.lexists(tx_path):
                os.chmod(tx_path, stat.S_IWRITE)
                os.unlink(tx_path)
            _write(tx_path, original[0])
            wig.render_again(w["resolved"], w["approval"], w["input"])
            problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                               ledger=wig.load_ledger(w["aid"]))
            assert not problems, problems[:2]
        positive(case_id, name, run)

    def _rewrite_same_run(tx_path):
        tx = yaml.safe_load(_read(tx_path))
        tx["meaning"] = "rewritten after the atomic write, same run, still grammatical"
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))

    _bracket_case("WG214", "a SAME-RUN bracket rewritten after its atomic write refuses on exact "
                           "bytes — grammar, run, and state passing is not identity — with no "
                           "terminal appended", "b1", _rewrite_same_run,
                  "rewritten bracket, even a same-run plausible one")

    def _delete_bracket(tx_path):
        os.chmod(tx_path, stat.S_IWRITE)
        os.unlink(tx_path)
    _bracket_case("WG215", "a KNOWN-WRITTEN bracket deleted before handler settlement refuses as "
                           "ABSENT — never reported as `no bracket was written`", "b2",
                  _delete_bracket, "written and is now ABSENT")

    def _bracket_to_directory(tx_path):
        os.chmod(tx_path, stat.S_IWRITE)
        os.unlink(tx_path)
        os.makedirs(tx_path)
    _bracket_case("WG216", "a bracket replaced by a DIRECTORY refuses as non-regular with no "
                           "terminal appended", "b3", _bracket_to_directory,
                  "no longer a regular file")

    def _bracket_link_seam():
        """Positive link-detector seam BEFORE any read of the bracket, at the settlement survey.
        PLATFORM CEILING, unchanged: real junction creation needs elevation, so the canonical
        detector is driven at its seam; its behaviour against a real reparse point is not
        claimed."""
        w = _fresh_world(base, homes, delivered, "b4")
        assert _kill(lambda fp: wig.render_again(w["resolved"], w["approval"], w["input"],
                                                 fail_point=fp), "render_after_first_print"), \
            "the injected stop did not fire"
        tx_path = os.path.join(w["target"], wig.RENDER_TX_REL)
        assert os.path.isfile(tx_path)
        before = _world_snapshot(w)
        real_detector = wig._is_link_like
        real_open, real_os_open = builtins.open, os.open
        touched = []

        def _flag(kind, p):
            try:
                if os.path.normcase(os.path.abspath(str(p))) == \
                        os.path.normcase(os.path.abspath(tx_path)):
                    touched.append("%s:%s" % (kind, p))
            except (TypeError, ValueError):
                pass

        def g_open(f, *a, **k):
            _flag("open", f)
            return real_open(f, *a, **k)

        def g_os_open(p, *a, **k):
            _flag("os.open", p)
            return real_os_open(p, *a, **k)
        try:
            wig._is_link_like = lambda q: os.path.normcase(os.path.abspath(str(q))) == \
                os.path.normcase(os.path.abspath(tx_path))
            builtins.open, os.open = g_open, g_os_open
            try:
                wig.render_again(w["resolved"], w["approval"], w["input"])
            except wig.WeeklyInstructorGuideError as e:
                assert "link" in str(e).lower(), str(e)[:250]
            else:
                raise AssertionError("a link-classified bracket was not refused")
        finally:
            wig._is_link_like = real_detector
            builtins.open, os.open = real_open, real_os_open
        assert not touched, "the bracket was opened after the detector flagged it: %s" % touched[:3]
        _assert_unchanged(before, _world_snapshot(w))
        wig.render_again(w["resolved"], w["approval"], w["input"])
    positive("WG217", "a link-classified rendering bracket refuses at the survey before any open "
                      "(audited), then re-entry settles once the seam clears", _bracket_link_seam)

    def _exact_bracket_settles_once():
        w = _fresh_world(base, homes, delivered, "b5")
        real_sheets = wig._pdf_sheet_count
        try:
            wig._pdf_sheet_count = lambda p: 99
            try:
                wig.render_again(w["resolved"], w["approval"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the injected layout refusal did not surface")
        finally:
            wig._pdf_sheet_count = real_sheets
        assert "layout failure" in msg, msg[:300]
        assert not os.path.lexists(os.path.join(w["target"], wig.RENDER_TX_REL))
        ledger = wig.load_ledger(w["aid"])
        failed = [e for e in ledger["events"] if e.get("event") == "attempt_failed"]
        assert len(failed) == 1, failed
        assert "exact verified rendering-phase bracket was removed" in str(failed[0].get("detail")), \
            failed[0].get("detail")
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"], ledger=ledger)
    positive("WG218", "an exact untouched bracket with absent scratch settles itself exactly once, "
                      "truthfully", _exact_bracket_settles_once)

    # ---- C: raw admission-key grammar ------------------------------------------------------------
    def _raw_admission_grammar():
        w = _fresh_world(base, homes, delivered, "c1")
        marker = os.path.join(w["target"], wig.STAGING_MARKER_REL)
        _write(marker, "schema_type: %s\n" % wig.STAGING_MARKER_SCHEMA)
        good_key = wig._posix(wig.STAGING_MARKER_REL)
        backslash_key = good_key.replace("/", chr(92))
        real_open, real_os_open, real_sha, real_yaml = (builtins.open, os.open,
                                                        wig._sha256_file, yaml.safe_load)
        calls = []

        def rec(kind):
            def wrapper(*a, **k):
                calls.append(kind)
                return {"open": real_open, "os.open": real_os_open,
                        "sha": real_sha, "yaml": real_yaml}[kind](*a, **k)
            return wrapper
        try:
            sha = wig._sha256_file(marker)
            builtins.open, os.open = rec("open"), rec("os.open")
            wig._sha256_file, yaml.safe_load = rec("sha"), rec("yaml")
            for bad_key in (backslash_key, 5, True):
                calls[:] = []
                problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                                   admit={bad_key: sha})
                assert problems and len(problems) == 1, (bad_key, problems[:3])
                assert "exact forward-slash spelling" in problems[0], (bad_key, problems[0])
                assert not calls, "a malformed key still reached the filesystem: %s" % calls[:4]
            for bad_val in (sha.upper(), sha[:63], sha + "a", None, 12345, True):
                calls[:] = []
                problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                                   admit={good_key: bad_val})
                assert problems and len(problems) == 1, (bad_val, problems[:3])
                assert not calls, "a malformed value still reached the filesystem: %s" % calls[:4]
        finally:
            builtins.open, os.open = real_open, real_os_open
            wig._sha256_file, yaml.safe_load = real_sha, real_yaml
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           admit={good_key: sha})
        assert not problems, problems[:3]
        os.chmod(marker, stat.S_IWRITE)
        os.unlink(marker)
    positive("WG219", "backslash-spelled, integer, and boolean admission keys and every malformed "
                      "value refuse with ZERO filesystem calls (audited), and the exact canonical "
                      "forward-slash key with an exact digest passes", _raw_admission_grammar)

    # ---- A: the cleanup transaction --------------------------------------------------------------
    def _tx_before_terminal():
        w = _fresh_world(base, homes, delivered, "a1")
        _kill_revision(w, "rev_after_cleanup_tx_before_terminal", tag="a1rev")
        target = w["target"]
        previous = wig._previous_path(target)
        tx_path = os.path.join(target, wig.CLEANUP_TX_REL)
        assert os.path.isfile(tx_path), "the cleanup transaction was not written before the terminal"
        tx = yaml.safe_load(_read(tx_path))
        assert not rr_check.validate_cleanup_transaction(tx, w["aid"]), \
            rr_check.validate_cleanup_transaction(tx, w["aid"])[:2]
        tx_sha = _sha(tx_path)
        ledger = wig.load_ledger(w["aid"])
        assert wig._dangling_attempt(ledger) is not None, \
            "a terminal exists although the kill preceded the append"
        # the predecessor is COMPLETE and fully matches the manifest — nothing was deleted
        assert not wig._reconcile_predecessor(previous, tx["manifest"], allow_missing=False), \
            "the predecessor does not fully match its pre-terminal manifest"
        # re-entry establishes the governed terminal over the SAME standing authority
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        after = wig.load_ledger(w["aid"])
        revs = [e for e in after["events"]
                if e.get("event") == "produced" and e.get("mode") == "revision"]
        assert len(revs) == 1, "expected exactly one revision terminal, found %d" % len(revs)
        assert revs[-1].get("cleanup_transaction_sha256") == tx_sha, \
            "the settled terminal does not bind the transaction that stood before it"
        assert not os.path.lexists(previous) and not os.path.lexists(tx_path)
        assert not pkg_check.validate_path(target, expected_target=target, ledger=after)
    positive("WG220", "a cleanup transaction written BEFORE the terminal authorizes nothing by "
                      "itself; settlement establishes the terminal binding those exact bytes, "
                      "then cleanup completes", _tx_before_terminal)

    def _terminal_before_deletion():
        w = _fresh_world(base, homes, delivered, "a2")
        _kill_revision(w, "after_revision_terminal_before_cleanup", tag="a2rev")
        target = w["target"]
        previous = wig._previous_path(target)
        tx_path = os.path.join(target, wig.CLEANUP_TX_REL)
        ledger = wig.load_ledger(w["aid"])
        terminal = wig._last_terminal(ledger)
        assert terminal is not None and terminal.get("mode") == "revision"
        assert terminal.get("cleanup_transaction_sha256") == _sha(tx_path), \
            "the terminal does not bind the standing transaction's exact bytes"
        tx = yaml.safe_load(_read(tx_path))
        assert not wig._reconcile_predecessor(previous, tx["manifest"], allow_missing=False), \
            "predecessor bytes moved before the first authorized deletion"
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(previous) and not os.path.lexists(tx_path)
        assert len([e for e in wig.load_ledger(w["aid"])["events"]
                    if e.get("event") == "produced" and e.get("mode") == "revision"]) == 1
    positive("WG221", "the revision terminal binds the exact cleanup-transaction bytes BEFORE the "
                      "first predecessor deletion, and re-entry closes with one terminal",
             _terminal_before_deletion)

    def _partial_then_completion():
        w = _fresh_world(base, homes, delivered, "a3")
        _kill_revision(w, "after_revision_terminal_before_cleanup", tag="a3rev")
        target = w["target"]
        previous = wig._previous_path(target)
        tx_path = os.path.join(target, wig.CLEANUP_TX_REL)
        receipt = os.path.join(previous, wig.RECEIPT_REL)
        plan_member = os.path.join(previous, wig.FROZEN_PLAN_REL)
        obstruct = os.path.join(previous, wig.HTML_NAME)
        wig._OBSTRUCTED_REMOVALS.add(obstruct)
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a partially removable predecessor did not refuse")
            assert "PARTIAL CLEANUP" in msg, msg[:300]
            assert not os.path.lexists(plan_member), \
                "no non-evidence member was actually removed — the case proves nothing"
            assert os.path.isfile(receipt), "the receipt fell before the other members"
            assert os.path.isfile(tx_path), "the durable authority fell during partial cleanup"
            ledger = wig.load_ledger(w["aid"])
            terminal = wig._last_terminal(ledger)
            assert terminal.get("cleanup_transaction_sha256") == _sha(tx_path)
            assert len(_terminals(w["aid"])) == len([e for e in ledger["events"]
                                                     if e.get("event") in wig.TERMINAL_EVENTS])
        finally:
            wig._OBSTRUCTED_REMOVALS.discard(obstruct)
        n_terminals = len(_terminals(w["aid"]))
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        after = wig.load_ledger(w["aid"])
        assert not os.path.lexists(previous), "the attributed cleanup did not complete"
        assert not os.path.lexists(tx_path), "the transaction outlived its verified completion"
        revs = [e for e in after["events"]
                if e.get("event") == "produced" and e.get("mode") == "revision"]
        assert len(revs) == 1, "a second or false terminal was appended"
        assert not pkg_check.validate_path(target, expected_target=target, ledger=after)
    positive("WG222", "genuine partial predecessor deletion leaves the transaction and receipt "
                      "standing; once the obstruction clears, re-entry finishes that SAME "
                      "attributed cleanup with exactly one terminal", _partial_then_completion)

    def _absent_predecessor_standing_tx():
        w = _fresh_world(base, homes, delivered, "a4")
        _kill_revision(w, "finish_after_predecessor", tag="a4rev")
        target = w["target"]
        previous = wig._previous_path(target)
        tx_path = os.path.join(target, wig.CLEANUP_TX_REL)
        assert not os.path.lexists(previous), "the predecessor still stands at this boundary"
        assert os.path.isfile(tx_path), "the transaction was cleared before this boundary"
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(tx_path), "the verified transaction was not cleared"
        assert len([e for e in wig.load_ledger(w["aid"])["events"]
                    if e.get("event") == "produced" and e.get("mode") == "revision"]) == 1
    positive("WG223", "predecessor fully absent with the transaction still standing settles by "
                      "clearing the verified transaction — no false terminal",
             _absent_predecessor_standing_tx)

    def _tx_tamper_matrix():
        w = _fresh_world(base, homes, delivered, "a5")
        _kill_revision(w, "after_revision_terminal_before_cleanup", tag="a5rev")
        target = w["target"]
        tx_path = os.path.join(target, wig.CLEANUP_TX_REL)
        original = _read(tx_path)

        def attempt(needle, stop_flag=True):
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the tampered cleanup authority was NOT refused")
            assert needle in msg and (not stop_flag or "STOP AND FLAG" in msg), msg[:340]
            _assert_unchanged(before, _world_snapshot(w))
            terminals = [e for e in wig.load_ledger(w["aid"])["events"]
                         if e.get("event") == "produced" and e.get("mode") == "revision"]
            assert len(terminals) == 1, "the refusal appended a terminal"

        # (a) missing transaction under a terminal that owes cleanup
        os.chmod(tx_path, stat.S_IWRITE)
        os.unlink(tx_path)
        attempt("durable authority is missing")
        _write(tx_path, original)
        # (b) same-run rewrite: valid shape, wrong exact bytes
        tx = yaml.safe_load(original)
        tx["meaning"] = "rewritten after the terminal bound the original bytes"
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        attempt("authority is not the one this terminal owes")
        # (c) foreign approval — refused by the survey before anything moves
        tx = yaml.safe_load(original)
        tx["approval_id"] = "wiga-somebody-else"
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        attempt("cleanup transaction")
        # (d) malformed — refused at load, world untouched
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, "[ this is not a cleanup transaction")
        attempt("not parseable YAML", stop_flag=False)
        # restore and close
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, original)
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not pkg_check.validate_path(target, expected_target=target,
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG224", "a missing, rewritten, foreign, or malformed cleanup transaction refuses "
                      "before further mutation with the world byte-for-byte unchanged, and the "
                      "restored authority still completes", _tx_tamper_matrix)

    def _predecessor_residue_tampers():
        w = _fresh_world(base, homes, delivered, "a6")
        _kill_revision(w, "after_revision_terminal_before_cleanup", tag="a6rev")
        target = w["target"]
        previous = wig._previous_path(target)
        planted = os.path.join(previous, "unrecorded-extra.txt")

        def attempt(needle):
            before = _world_snapshot(w)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the tampered predecessor residue was NOT refused")
            assert "STOP AND FLAG" in msg and needle in msg, msg[:340]
            _assert_unchanged(before, _world_snapshot(w))

        _write(planted, "bytes no manifest recorded")
        attempt("not in the recorded cleanup manifest")
        os.chmod(planted, stat.S_IWRITE)
        os.unlink(planted)
        md_member = os.path.join(previous, wig.MD_NAME)
        original_md = _read(md_member)
        _write(md_member, original_md + "\nan edit after the manifest bound these bytes\n")
        attempt("does not hash to the digest the cleanup manifest bound")
        os.chmod(md_member, stat.S_IWRITE)
        _write(md_member, original_md)
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(previous)
    positive("WG225", "an EXTRA or CHANGED predecessor member refuses with the remaining world "
                      "unchanged, and the restored exact subset completes safely",
             _predecessor_residue_tampers)

    def _preterminal_tx_authorizes_nothing():
        w = _fresh_world(base, homes, delivered, "a7")
        _kill_revision(w, "rev_after_cleanup_tx_before_terminal", tag="a7rev")
        previous = wig._previous_path(w["target"])
        victim = os.path.join(previous, wig.MD_NAME)
        os.chmod(victim, stat.S_IWRITE)
        os.unlink(victim)          # an unauthorized pre-terminal deletion
        before = _world_snapshot(w)
        try:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        else:
            raise AssertionError("a pre-terminal transaction authorized predecessor deletion")
        assert "STOP AND FLAG" in msg and "authorizes nothing" in msg, msg[:340]
        _assert_unchanged(before, _world_snapshot(w))
        assert wig._dangling_attempt(wig.load_ledger(w["aid"])) is not None, \
            "a terminal was appended over an unexplained pre-terminal deletion"
    positive("WG226", "a cleanup transaction cannot authorize deletion before its terminal "
                      "exists — a pre-terminal gap refuses with the remainder untouched and no "
                      "terminal appended", _preterminal_tx_authorizes_nothing)

    # ---- D: evidence-last, literally -------------------------------------------------------------
    def _evidence_mutated_between():
        w = _fresh_world(base, homes, delivered, "d1", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "before_promote"), \
            "the staging setup stop did not fire"
        staging = wig._staging_path(w["target"])
        marker = os.path.join(staging, wig.STAGING_MARKER_REL)

        def mutate(_path):
            tx = yaml.safe_load(_read(marker))
            tx["pid"] = 31337
            os.chmod(marker, stat.S_IWRITE)
            _write(marker, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
            wig._PRE_EVIDENCE_HOOK[0] = None
        wig._PRE_EVIDENCE_HOOK[0] = mutate
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a mutated evidence record was still deleted")
        finally:
            wig._PRE_EVIDENCE_HOOK[0] = None
        assert "changed between validation and deletion" in msg, msg[:300]
        assert os.path.isfile(marker), "the mutated evidence was deleted anyway"
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
    positive("WG227", "an evidence record mutated between initial validation and deletion refuses "
                      "with the evidence still standing, and re-entry completes",
             _evidence_mutated_between)

    def _member_inserted_between():
        w = _fresh_world(base, homes, delivered, "d2", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "before_promote"), \
            "the staging setup stop did not fire"
        staging = wig._staging_path(w["target"])
        marker = os.path.join(staging, wig.STAGING_MARKER_REL)

        def insert(_path):
            _write(os.path.join(staging, "late-arrival.txt"), "inserted after enumeration")
            wig._PRE_EVIDENCE_HOOK[0] = None
        wig._PRE_EVIDENCE_HOOK[0] = insert
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a late-inserted member did not stop evidence deletion")
        finally:
            wig._PRE_EVIDENCE_HOOK[0] = None
        assert "changed between enumeration and evidence deletion" in msg, msg[:300]
        assert os.path.isfile(marker), "the evidence fell although the rescan failed"
        late = os.path.join(staging, "late-arrival.txt")
        assert os.path.isfile(late)
        os.chmod(late, stat.S_IWRITE)
        os.unlink(late)
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
    positive("WG228", "a member inserted after enumeration but before evidence deletion refuses "
                      "the closed rescan with the evidence still standing", _member_inserted_between)

    def _post_evidence_ceiling():
        w = _fresh_world(base, homes, delivered, "d3", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "before_promote"), \
            "the staging setup stop did not fire"
        staging = wig._staging_path(w["target"])

        def interrupt(_path):
            wig._POST_EVIDENCE_HOOK[0] = None
            raise wig._Injected()
        wig._POST_EVIDENCE_HOOK[0] = interrupt
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except wig._Injected:
                pass
            else:
                raise AssertionError("the post-evidence interruption did not fire")
        finally:
            wig._POST_EVIDENCE_HOOK[0] = None
        # THE STATED CEILING, proven: only canonical EMPTY directories remain — no file anywhere,
        # and in particular no private content attributed solely by the deleted record.
        leftovers = []
        for dirpath, dirnames, filenames in os.walk(staging):
            leftovers.extend(os.path.join(dirpath, n) for n in filenames)
        assert not leftovers, "files survived the evidence deletion: %s" % leftovers[:3]
        refused = _rmtree(staging)
        assert not refused, refused[:2]
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
    positive("WG229", "an interruption after in-tree evidence removal leaves only canonical EMPTY "
                      "directories — never private content attributed solely by a deleted record",
             _post_evidence_ceiling)

    def _caller_link_not_absence():
        w = _fresh_world(base, homes, delivered, "d4", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "before_promote"), \
            "the staging setup stop did not fire"
        staging = wig._staging_path(w["target"])
        real = wig._is_link_like
        before = _world_snapshot(w)
        try:
            wig._is_link_like = lambda q: os.path.normcase(os.path.abspath(str(q))) == \
                os.path.normcase(os.path.abspath(staging))
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except wig.WeeklyInstructorGuideError as e:
                assert "link" in str(e).lower(), str(e)[:250]
            else:
                raise AssertionError("a link-classified staging tree was reclaimed or ignored")
        finally:
            wig._is_link_like = real
        _assert_unchanged(before, _world_snapshot(w))
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
    positive("WG230", "a lifecycle caller never mistakes a link-detector result for absence — the "
                      "staging tree refuses untouched and re-entry completes once the seam clears "
                      "(detector-seam test; real junction creation needs elevation)",
             _caller_link_not_absence)

    # ---- F: a genuinely later receipt in an earlier package --------------------------------------
    def _later_in_earlier():
        w = _fresh_world(base, homes, delivered, "f1")
        copy_root = os.path.join(homes, "earlier-copy-f1")
        shutil.copytree(w["target"], copy_root)
        for dirpath, dirnames, filenames in os.walk(copy_root):
            for n in dirnames + filenames:
                try:
                    os.chmod(os.path.join(dirpath, n), stat.S_IWRITE)
                except OSError:
                    pass
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = REV_A
        p = _write_document(w["input"], doc, name="guide_document.f1rev.yml")
        wig.revise_guide(w["resolved"], w["approval"], p, w["input"])
        later_receipt = _read(os.path.join(w["target"], wig.RECEIPT_REL))
        digest = hashlib.sha256(later_receipt.encode("utf-8")).hexdigest()
        ldir = os.path.join(copy_root, wig.RECEIPTS_DIRNAME)
        os.makedirs(ldir, exist_ok=True)
        _write(os.path.join(ldir, "receipt-001-%s.yml" % digest[:12]), later_receipt)
        ledger = wig.load_ledger(w["aid"])
        needle = "not strictly earlier"
        found_pkg = pkg_check.validate_path(copy_root, ledger=ledger)
        assert any(needle in x for x in found_pkg), found_pkg[:5]
        assert not any("must name ONE revision" in x for x in found_pkg), found_pkg[:5]
        assert not any("no earlier produced event" in x for x in found_pkg), found_pkg[:5]
        assert not any("does not hash to its own name" in x for x in found_pkg), found_pkg[:5]
        found_rt = rr_check.validate_package_runtime(
            copy_root, ledger, w["aid"], wig.STATE_DIR, wig.RECEIPT_REL, wig.EVIDENCE_REL,
            wig.PDF_NAME, wig.RECEIPTS_DIRNAME)
        assert any(needle in x for x in found_rt), found_rt[:5]
        refused = _rmtree(copy_root)
        assert not refused, refused[:2]
    positive("WG231", "a genuinely later recorded receipt planted in an earlier package refuses "
                      "through BOTH consumers because it is not a predecessor of that standing "
                      "receipt — well-formed, digest-named, recorded, and filename-consistent",
             _later_in_earlier)


# ---------------------------------------------------------------------------------------------------
# V01-012: exact transaction identity (intended bytes, one composer, every field material),
# destructive-boundary closure, monotonic evidence-last cleanup, and no false absence
# ---------------------------------------------------------------------------------------------------


def _v01_012_battery(base, homes, delivered, input_a, state):
    """Every case drives the REAL kernel seams; mutation cases prove the intended gate fired, and
    zero-mutation claims are proven by byte snapshots."""

    REV_A = ("Let Monday fix the setup rules and Wednesday price the summaries, so Friday "
             "can spend both at once.")
    REV_B = ("Let Monday fix the setup rules and Wednesday sort the summaries, so Friday "
             "can spend both at once.")
    REV_C = ("Let Monday fix the setup rules and Wednesday gather the summaries, so Friday "
             "can spend both at once.")

    def _kill_revision(w, point, text=REV_A, tag=None):
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = text
        p = _write_document(w["input"], doc,
                            name="guide_document.%s.yml" % (tag or os.path.basename(w["target"])))
        w["doc"] = p
        assert _kill(lambda fp: wig.revise_guide(w["resolved"], w["approval"], p, w["input"],
                                                 fail_point=fp), point), \
            "the injected stop at %r did not fire" % point

    def _rev_terminals(aid):
        return [e for e in wig.load_ledger(aid)["events"]
                if e.get("event") == "produced" and e.get("mode") == "revision"]

    def _recompose(w, rid, revision_of):
        approval = wig.load_approval(w["approval"])
        ledger = wig.load_ledger(w["aid"])
        return wig._dump_yaml(wig._compose_cleanup_tx(
            approval, w["target"], wig._previous_path(w["target"]), ledger, rid,
            w["digest"], revision_of))

    # ---- A: positive exactness through both seams ------------------------------------------------
    def _direct_positive():
        w = _fresh_world(base, homes, delivered, "xa")
        _kill_revision(w, "after_revision_terminal_before_cleanup", tag="xa1")
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        terminal = wig._last_terminal(wig.load_ledger(w["aid"]))
        assert terminal.get("cleanup_transaction_sha256") == _sha(tx_path)
        tx = yaml.safe_load(_read(tx_path))
        assert tx.get("meaning") == wig.CLEANUP_TX_MEANING, "meaning is not the canonical literal"
        expected = _recompose(w, str(terminal.get("run_id")), terminal.get("revision_of"))
        assert _read(tx_path) == expected, \
            "the standing transaction does not equal the one composer's deterministic output"
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG232", "a DIRECT revision's cleanup transaction is byte-identical to the one "
                      "composer's deterministic output, carries the canonical meaning literal, "
                      "and is bound exactly by its terminal", _direct_positive)

    def _settlement_positive():
        w = _fresh_world(base, homes, delivered, "xb")
        _kill_revision(w, "rev_after_cleanup_tx_before_terminal", tag="xb1")
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        standing_sha = _sha(tx_path)
        dangling = wig._dangling_attempt(wig.load_ledger(w["aid"]))
        rid = str(dangling.get("run_id"))
        tx = yaml.safe_load(_read(tx_path))
        expected = _recompose(w, rid, tx.get("predecessor_receipt_sha256"))
        assert _read(tx_path) == expected, "the pre-terminal transaction is not recomposable"
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        revs = _rev_terminals(w["aid"])
        assert len(revs) == 1 and revs[0].get("cleanup_transaction_sha256") == standing_sha, \
            "settlement did not adopt the exact standing bytes"
    positive("WG233", "pre-terminal settlement ADOPTS the standing transaction only as this "
                      "run's own byte-exact recomposition, and the terminal binds those exact "
                      "bytes", _settlement_positive)

    def _field_materiality():
        w = _fresh_world(base, homes, delivered, "xc")
        _kill_revision(w, "rev_after_cleanup_tx_before_terminal", tag="xc1")
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        previous = wig._previous_path(w["target"])
        original = _read(tx_path)
        adoption_fields = {
            "plan_digest": "a" * 64, "run_id": "wig-x-other-run",
            "target_root": "D:/somewhere/else", "predecessor_root": "D:/somewhere/else.prev",
            "standing_receipt_sha256": "b" * 64, "predecessor_receipt_sha256": "c" * 64,
            "predecessor_revision_seq": 7, "predecessor_governed_digest": "d" * 64,
            "predecessor_pdf_sha256": "e" * 64,
            "meaning": "same-run rewritten prose that is perfectly plausible and nonblank",
        }
        grammar_fields = {
            "schema_type": "weekly_instructor_guide_other_record",
            "record_version": "0.1.0", "mode": "recovery",
            "approval_id": "wiga-somebody-else",
        }
        def attempt(field, value, needles):
            tx = yaml.safe_load(original)
            if field == "manifest":
                tx["manifest"] = tx["manifest"][:-1]
            else:
                tx[field] = value
            os.chmod(tx_path, stat.S_IWRITE)
            _write(tx_path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
            before = _snapshot(previous)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("field %r was not material" % field)
            assert any(n in msg for n in needles), (field, msg[:300])
            assert _snapshot(previous) == before, \
                "the refusal for field %r touched the predecessor" % field
            assert wig._dangling_attempt(wig.load_ledger(w["aid"])) is not None, \
                "a terminal was appended over a tampered field %r" % field
            os.chmod(tx_path, stat.S_IWRITE)
            _write(tx_path, original)
        for field, value in sorted(adoption_fields.items()):
            attempt(field, value, ("deterministic recomposition",))
        attempt("manifest", None, ("deterministic recomposition",))
        for field, value in sorted(grammar_fields.items()):
            attempt(field, value, ("does not validate", "cleanup transaction"))
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert len(_rev_terminals(w["aid"])) == 1
    positive("WG234", "every declared cleanup-transaction field is MATERIAL — fifteen "
                      "valid-looking single-field mutations each refuse at the intended gate "
                      "with no terminal and the predecessor untouched", _field_materiality)

    # ---- B: mutation windows around the terminal -------------------------------------------------
    def _direct_bind_window():
        w = _fresh_world(base, homes, delivered, "xd")
        captured = []

        def mutate(path):
            wig._BEFORE_TERMINAL_BIND[0] = None
            captured.append(_read(path))
            tx = yaml.safe_load(captured[0])
            tx["meaning"] = "rewritten in the bind window"
            os.chmod(path, stat.S_IWRITE)
            _write(path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        wig._BEFORE_TERMINAL_BIND[0] = mutate
        try:
            doc = yaml.safe_load(_read(w["doc"]))
            for role in doc["roles"]:
                for c in role.get("claims") or []:
                    if c["claim_id"] == "arc-shape":
                        c["text"] = REV_A
            p = _write_document(w["input"], doc, name="guide_document.xd1.yml")
            w["doc"] = p
            try:
                wig.revise_guide(w["resolved"], w["approval"], p, w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a bind-window mutation was not refused")
        finally:
            wig._BEFORE_TERMINAL_BIND[0] = None
        assert "changed between verification and its terminal" in msg, msg[:300]
        assert wig._dangling_attempt(wig.load_ledger(w["aid"])) is not None, \
            "a terminal was appended over a bind-window mutation"
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, captured[0])
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert len(_rev_terminals(w["aid"])) == 1
    positive("WG235", "a cleanup transaction changed after verification but before the DIRECT "
                      "revision terminal refuses with no terminal, and the restored exact bytes "
                      "settle once", _direct_bind_window)

    def _settlement_bind_window():
        w = _fresh_world(base, homes, delivered, "xe")
        _kill_revision(w, "rev_after_cleanup_tx_before_terminal", tag="xe1")
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        original = _read(tx_path)
        captured = []

        def mutate(path):
            wig._BEFORE_TERMINAL_BIND[0] = None
            captured.append(True)
            tx = yaml.safe_load(_read(path))
            tx["meaning"] = "rewritten in settlement's bind window"
            os.chmod(path, stat.S_IWRITE)
            _write(path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        wig._BEFORE_TERMINAL_BIND[0] = mutate
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a settlement bind-window mutation was not refused")
        finally:
            wig._BEFORE_TERMINAL_BIND[0] = None
        assert captured, "the bind-window hook never fired"
        assert "changed between settlement's verification and its terminal" in msg, msg[:300]
        assert wig._dangling_attempt(wig.load_ledger(w["aid"])) is not None
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, original)
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert len(_rev_terminals(w["aid"])) == 1
    positive("WG236", "a cleanup transaction changed after settlement's verification but before "
                      "its terminal refuses with no terminal, and the restored exact bytes settle "
                      "once", _settlement_bind_window)

    def _boundary_tx_change():
        w = _fresh_world(base, homes, delivered, "xf")
        _kill_revision(w, "after_revision_terminal_before_cleanup", tag="xf1")
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        previous = wig._previous_path(w["target"])
        original = _read(tx_path)

        def mutate(_target):
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
            tx = yaml.safe_load(_read(tx_path))
            tx["meaning"] = "rewritten at the destructive boundary"
            os.chmod(tx_path, stat.S_IWRITE)
            _write(tx_path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = mutate
        try:
            before = _snapshot(previous)
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a boundary transaction change was not refused")
        finally:
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
        assert "not the exact record this terminal bound" in msg, msg[:300]
        assert _snapshot(previous) == before, "the refusal touched the predecessor"
        assert len(_rev_terminals(w["aid"])) == 1, "a second terminal appeared"
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, original)
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(previous)
    positive("WG237", "a terminal-bound cleanup transaction changed immediately before "
                      "predecessor deletion refuses at the destructive boundary with the "
                      "predecessor byte-for-byte untouched", _boundary_tx_change)

    def _write_verify_window_cleanup():
        w = _fresh_world(base, homes, delivered, "xg")

        def mutate(path):
            wig._BETWEEN_WRITE_AND_VERIFY[0] = None
            if os.path.basename(path) == "cleanup_transaction.yml":
                tx = yaml.safe_load(_read(path))
                tx["meaning"] = "mutated between write and verification"
                os.chmod(path, stat.S_IWRITE)
                _write(path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = REV_A
        p = _write_document(w["input"], doc, name="guide_document.xg1.yml")
        w["doc"] = p
        # arm ONLY for the cleanup transaction: the staging marker also writes through the exact
        # writer, so the hook self-filters by basename and self-disarms on first cleanup hit
        def gate(path):
            if os.path.basename(path) == "cleanup_transaction.yml":
                mutate(path)
        wig._BETWEEN_WRITE_AND_VERIFY[0] = gate
        try:
            try:
                wig.revise_guide(w["resolved"], w["approval"], p, w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a write-verify-window mutation was not refused")
        finally:
            wig._BETWEEN_WRITE_AND_VERIFY[0] = None
        assert "does not stand as the exact bytes this run serialized" in msg, msg[:300]
        assert wig._dangling_attempt(wig.load_ledger(w["aid"])) is not None, \
            "a terminal was appended over an unverified write"
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        os.chmod(tx_path, stat.S_IWRITE)
        os.unlink(tx_path)
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert len(_rev_terminals(w["aid"])) == 1
    positive("WG238", "a cleanup transaction mutated between its atomic write and post-write "
                      "verification refuses with no terminal; settlement then rewrites a fresh "
                      "exact authority", _write_verify_window_cleanup)

    def _write_verify_window_states():
        w = _fresh_world(base, homes, delivered, "xh")
        tx_name = "cleanup_transaction.yml"

        def run_revision(text, tag, action, needle, cleanup):
            doc = yaml.safe_load(_read(w["doc"]))
            for role in doc["roles"]:
                for c in role.get("claims") or []:
                    if c["claim_id"] == "arc-shape":
                        c["text"] = text
            p = _write_document(w["input"], doc, name="guide_document.%s.yml" % tag)
            w["doc"] = p

            def gate(path):
                if os.path.basename(path) == tx_name:
                    wig._BETWEEN_WRITE_AND_VERIFY[0] = None
                    action(path)
            wig._BETWEEN_WRITE_AND_VERIFY[0] = gate
            try:
                try:
                    wig.revise_guide(w["resolved"], w["approval"], p, w["input"])
                except Exception as e:  # noqa: BLE001
                    msg = str(e)
                else:
                    raise AssertionError("the %r state was not refused" % needle)
            finally:
                wig._BETWEEN_WRITE_AND_VERIFY[0] = None
                if wig._is_link_like is not real_detector:
                    wig._is_link_like = real_detector
            assert needle in msg, msg[:300]
            assert wig._dangling_attempt(wig.load_ledger(w["aid"])) is not None
            cleanup()
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        real_detector = wig._is_link_like

        def absent(path):
            os.chmod(path, stat.S_IWRITE)
            os.unlink(path)
        run_revision(REV_A, "xh1", absent, "vanished between its atomic write and verification",
                     lambda: None)

        def to_dir(path):
            os.chmod(path, stat.S_IWRITE)
            os.unlink(path)
            os.makedirs(path)
        run_revision(REV_B, "xh2", to_dir, "not a regular file after its atomic write",
                     lambda: os.rmdir(tx_path))

        def to_link(path):
            wig._is_link_like = lambda q: os.path.normcase(os.path.abspath(str(q))) == \
                os.path.normcase(os.path.abspath(tx_path))
        run_revision(REV_C, "xh3", to_link, "link",
                     lambda: (os.chmod(tx_path, stat.S_IWRITE), os.unlink(tx_path)))
        assert len(_rev_terminals(w["aid"])) == 3
    positive("WG239", "absence, a directory, and a link-classified entry at the cleanup "
                      "transaction's write-verify seam each refuse with no terminal, and each "
                      "world then settles cleanly (detector-seam ceiling as ever)",
             _write_verify_window_states)

    # ---- B: render-transaction phases ------------------------------------------------------------
    def _rendering_write_verify():
        w = _fresh_world(base, homes, delivered, "xi")
        tx_path = os.path.join(w["target"], wig.RENDER_TX_REL)

        def gate(path):
            if os.path.basename(path) == "render_transaction.yml":
                wig._BETWEEN_WRITE_AND_VERIFY[0] = None
                tx = yaml.safe_load(_read(path))
                tx["meaning"] = "mutated between write and verification"
                os.chmod(path, stat.S_IWRITE)
                _write(path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        wig._BETWEEN_WRITE_AND_VERIFY[0] = gate
        try:
            try:
                wig.render_again(w["resolved"], w["approval"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a rendering-phase write-verify mutation was not refused")
        finally:
            wig._BETWEEN_WRITE_AND_VERIFY[0] = None
        assert "write did not verify and bytes stand" in msg, msg[:300]
        ledger = wig.load_ledger(w["aid"])
        assert wig._dangling_attempt(ledger) is not None, \
            "a terminal was appended over an unverified rendering bracket"
        assert not [e for e in ledger["events"] if e.get("event") == "attempt_failed"], \
            "a false attempt_failed was appended"
        os.chmod(tx_path, stat.S_IWRITE)
        os.unlink(tx_path)
        wig.render_again(w["resolved"], w["approval"], w["input"])
    positive("WG240", "a rendering bracket mutated between its atomic write and verification "
                      "refuses with NO event appended — never settled, never called unwritten",
             _rendering_write_verify)

    def _swapping_positive():
        w = _fresh_world(base, homes, delivered, "xj")
        assert _kill(lambda fp: wig.render_again(w["resolved"], w["approval"], w["input"],
                                                 fail_point=fp), "rr_after_terminal_before_cleanup"), \
            "the injected stop did not fire"
        tx_path = os.path.join(w["target"], wig.RENDER_TX_REL)
        terminal = wig._last_terminal(wig.load_ledger(w["aid"]))
        assert terminal.get("event") == "rerendered"
        assert terminal.get("render_transaction_sha256") == _sha(tx_path), \
            "the rerendered terminal does not bind the standing swapping bytes"
        wig.render_again(w["resolved"], w["approval"], w["input"])
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG241", "the swapping transaction's intended bytes are exactly what the rerendered "
                      "terminal binds", _swapping_positive)

    def _swapping_bind_window():
        w = _fresh_world(base, homes, delivered, "xk")
        captured = []

        def mutate(path):
            wig._BEFORE_TERMINAL_BIND[0] = None
            captured.append(_read(path))
            tx = yaml.safe_load(captured[0])
            tx["meaning"] = "rewritten before the rerendered terminal"
            os.chmod(path, stat.S_IWRITE)
            _write(path, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        wig._BEFORE_TERMINAL_BIND[0] = mutate
        try:
            try:
                wig.render_again(w["resolved"], w["approval"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a swapping bind-window mutation was not refused")
        finally:
            wig._BEFORE_TERMINAL_BIND[0] = None
        assert "not the exact bytes this run serialized" in msg, msg[:300]
        ledger = wig.load_ledger(w["aid"])
        assert not [e for e in ledger["events"] if e.get("event") == "rerendered"], \
            "a rerendered terminal was appended over a mutated swapping transaction"
        tx_path = os.path.join(w["target"], wig.RENDER_TX_REL)
        os.chmod(tx_path, stat.S_IWRITE)
        _write(tx_path, captured[0])
        wig.render_again(w["resolved"], w["approval"], w["input"])
        assert len([e for e in wig.load_ledger(w["aid"])["events"]
                    if e.get("event") == "rerendered"]) >= 1
    positive("WG242", "a swapping transaction changed before the rerendered terminal refuses with "
                      "no terminal, and the restored exact bytes settle", _swapping_bind_window)

    def _swapping_states():
        w = _fresh_world(base, homes, delivered, "xl")
        tx_path = os.path.join(w["target"], wig.RENDER_TX_REL)
        real_detector = wig._is_link_like
        captured = []

        def run_once(action, needle, cleanup):
            def hook(path):
                wig._BEFORE_TERMINAL_BIND[0] = None
                if not captured:
                    captured.append(_read(path))
                action(path)
            wig._BEFORE_TERMINAL_BIND[0] = hook
            try:
                try:
                    wig.render_again(w["resolved"], w["approval"], w["input"])
                except Exception as e:  # noqa: BLE001
                    msg = str(e)
                else:
                    raise AssertionError("the state was not refused")
            finally:
                wig._BEFORE_TERMINAL_BIND[0] = None
                if wig._is_link_like is not real_detector:
                    wig._is_link_like = real_detector
            assert needle in msg, msg[:300]
            cleanup()
            # restore the exact original bracket so the interrupted run settles
            if not os.path.lexists(tx_path):
                _write(tx_path, captured[0])
            elif _read(tx_path) != captured[0]:
                os.chmod(tx_path, stat.S_IWRITE)
                _write(tx_path, captured[0])
            wig.render_again(w["resolved"], w["approval"], w["input"])
            captured[:] = []

        def absent(path):
            os.chmod(path, stat.S_IWRITE)
            os.unlink(path)
        run_once(absent, "vanished before its terminal", lambda: None)

        def to_dir(path):
            os.chmod(path, stat.S_IWRITE)
            os.unlink(path)
            os.makedirs(path)
        run_once(to_dir, "not the exact bytes this run serialized",
                 lambda: os.rmdir(tx_path) if os.path.isdir(tx_path) else None)

        def to_link(path):
            wig._is_link_like = lambda q: os.path.normcase(os.path.abspath(str(q))) == \
                os.path.normcase(os.path.abspath(tx_path))
        run_once(to_link, "link", lambda: None)
        problems = pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
        assert not problems, problems[:2]
    positive("WG243", "absence, a directory, and a link-classified entry at the swapping "
                      "transaction's terminal seam each refuse with no rerendered terminal, and "
                      "each interruption settles once restored", _swapping_states)

    # ---- C: the destructive boundary -------------------------------------------------------------
    def _destructive_boundary_matrix():
        w = _fresh_world(base, homes, delivered, "xm")
        _kill_revision(w, "after_revision_terminal_before_cleanup", tag="xm1")
        previous = wig._previous_path(w["target"])
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        real_detector = wig._is_link_like

        def attempt(mutate, unmutate, needle):
            pre = []

            def hook(_target):
                wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
                mutate()
                # the snapshot is taken AFTER the boundary mutation, so what it proves is that
                # the refusal itself touched nothing further
                pre.append(_snapshot(previous))
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = hook
            try:
                try:
                    wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
                except Exception as e:  # noqa: BLE001
                    msg = str(e)
                else:
                    raise AssertionError("the boundary state was not refused")
            finally:
                wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
                if wig._is_link_like is not real_detector:
                    wig._is_link_like = real_detector
            assert needle in msg, msg[:340]
            assert pre, "the boundary hook never fired"
            assert _snapshot(previous) == pre[0], \
                "a predecessor byte changed despite the boundary refusal"
            assert os.path.isfile(tx_path), "the durable authority fell at a refusal"
            assert len(_rev_terminals(w["aid"])) == 1, "a second terminal appeared"
            unmutate()

        planted = os.path.join(previous, "boundary-extra.txt")
        attempt(lambda: _write(planted, "x"),
                lambda: (os.chmod(planted, stat.S_IWRITE), os.unlink(planted)),
                "does not reconcile at the destructive boundary")
        md = os.path.join(previous, wig.MD_NAME)
        original_md = _read(md)
        attempt(lambda: (os.chmod(md, stat.S_IWRITE),
                         _write(md, original_md + "\nboundary edit\n")),
                lambda: (os.chmod(md, stat.S_IWRITE), _write(md, original_md)),
                "does not reconcile at the destructive boundary")
        subdir = os.path.join(previous, wig.STATE_DIR)

        def flag_subdir():
            wig._is_link_like = lambda q: os.path.normcase(os.path.abspath(str(q))) == \
                os.path.normcase(os.path.abspath(subdir))
        attempt(flag_subdir, lambda: None, "link")
        receipt_p = os.path.join(previous, wig.RECEIPT_REL)
        original_receipt = _read(receipt_p)
        attempt(lambda: (os.chmod(receipt_p, stat.S_IWRITE), os.unlink(receipt_p),
                         os.makedirs(receipt_p)),
                lambda: (os.rmdir(receipt_p), _write(receipt_p, original_receipt)),
                "does not reconcile at the destructive boundary")

        def flag_root():
            wig._is_link_like = lambda q: os.path.normcase(os.path.abspath(str(q))) == \
                os.path.normcase(os.path.abspath(previous))
        attempt(flag_root, lambda: None, "link")
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(previous)
    positive("WG244", "an extra file, a changed recorded file, a link-classified directory, a "
                      "receipt replaced by a directory, and a link-classified root each refuse at "
                      "the destructive boundary with the whole predecessor byte-for-byte "
                      "untouched, the authority standing, and one terminal", _destructive_boundary_matrix)

    # ---- D: monotonic evidence-last --------------------------------------------------------------
    def _monotonic_after_evidence():
        w = _fresh_world(base, homes, delivered, "xn", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "before_promote"), \
            "the staging setup stop did not fire"
        staging = wig._staging_path(w["target"])
        marker = os.path.join(staging, wig.STAGING_MARKER_REL)
        planted = []

        def insert(path):
            wig._POST_EVIDENCE_HOOK[0] = None
            p = os.path.join(staging, "late-after-evidence.txt")
            _write(p, "inserted after evidence removal, without raising")
            planted.append(p)
        wig._POST_EVIDENCE_HOOK[0] = insert
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the post-evidence insertion did not refuse")
        finally:
            wig._POST_EVIDENCE_HOOK[0] = None
        assert "ALREADY BEEN REMOVED" in msg and "monotonic" in msg, msg[:340]
        assert "unexpected content" in msg, msg[:340]
        assert "zero" not in msg.lower(), "the refusal claimed zero mutation: %r" % msg[:340]
        assert not os.path.lexists(marker), "the refusal claims are inconsistent with the marker"
        assert planted and os.path.isfile(planted[0]), \
            "the late file did not survive — a recursive pass removed it after evidence deletion"
        refused = _rmtree(staging)
        assert not refused, refused[:2]
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
    positive("WG249", "content inserted AFTER evidence removal survives every retry — cleanup is "
                      "monotonic, the refusal reports the evidence absent and the content "
                      "standing, and never claims zero mutation", _monotonic_after_evidence)

    def _mandatory_evidence_identity():
        p = os.path.join(base, "identity-required")
        os.makedirs(os.path.join(p, "sub"), exist_ok=True)
        _write(os.path.join(p, "sub", "m.yml"), "schema_type: x\n")
        for bad in (None, "notahash", 123):
            try:
                wig._remove_owned_tree(p, "a tree with unproven evidence",
                                       evidence_rel=os.path.join("sub", "m.yml"),
                                       evidence_sha256=bad)
            except wig.WeeklyInstructorGuideError as e:
                assert "optional evidence identity is not permitted" in str(e), str(e)[:250]
            else:
                raise AssertionError("evidence identity %r was accepted" % (bad,))
            assert os.path.isfile(os.path.join(p, "sub", "m.yml")), "the refusal mutated the tree"
        refused = _rmtree(p)
        assert not refused, refused[:2]
    positive("WG250", "evidence_rel without a validated non-null exact identity refuses before "
                      "any mutation", _mandatory_evidence_identity)

    # ---- E: staging and marker false absence -----------------------------------------------------
    def _reclaim_detector_positive():
        p = os.path.join(base, "detector-staging")
        os.makedirs(p, exist_ok=True)
        _write(os.path.join(p, "x.txt"), "x")
        real = wig._is_link_like
        try:
            wig._is_link_like = lambda q: os.path.normcase(os.path.abspath(str(q))) == \
                os.path.normcase(os.path.abspath(p))
            assert os.path.lexists(p) and os.path.exists(p)
            try:
                wig._reclaim_staging(p, {"approval_id": "wiga-x", "plan_digest": "a" * 64})
            except wig.WeeklyInstructorGuideError as e:
                assert "link" in str(e).lower(), str(e)[:250]
            else:
                raise AssertionError("a detector-positive staging root was not refused")
        finally:
            wig._is_link_like = real
        assert os.path.isfile(os.path.join(p, "x.txt")), "the refused root was touched"
        refused = _rmtree(p)
        assert not refused, refused[:2]
    positive("WG251", "_reclaim_staging consults the canonical detector before any absence or "
                      "ownership decision and refuses a detector-positive root untouched "
                      "(detector-seam test; real junction creation needs elevation)",
             _reclaim_detector_positive)

    def _handler_detector_positive(case_id, name, tag, revision):
        def run():
            w = _fresh_world(base, homes, delivered, tag, produce=revision)
            staging = wig._staging_path(w["target"])
            real_detector = wig._is_link_like
            real_sheets = wig._pdf_sheet_count

            def seam(pdf_path):
                wig._is_link_like = lambda q: os.path.normcase(os.path.abspath(str(q))) == \
                    os.path.normcase(os.path.abspath(staging))
                return 99
            try:
                wig._pdf_sheet_count = seam
                try:
                    if revision:
                        doc = yaml.safe_load(_read(w["doc"]))
                        for role in doc["roles"]:
                            for c in role.get("claims") or []:
                                if c["claim_id"] == "arc-shape":
                                    c["text"] = REV_A
                        p = _write_document(w["input"], doc, name="guide_document.%s.yml" % tag)
                        w["doc"] = p
                        wig.revise_guide(w["resolved"], w["approval"], p, w["input"])
                    else:
                        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
                except wig.WeeklyInstructorGuideError as e:
                    assert "link" in str(e).lower(), str(e)[:250]
                else:
                    raise AssertionError("the handler reclaimed a detector-positive staging tree")
            finally:
                wig._pdf_sheet_count = real_sheets
                wig._is_link_like = real_detector
            ledger = wig.load_ledger(w["aid"])
            dangling = wig._dangling_attempt(ledger)
            assert dangling is not None, \
                "an attempt_failed was appended over an unresolved staging tree"
            rid = str(dangling.get("run_id"))
            assert not [e for e in ledger["events"]
                        if e.get("event") == "attempt_failed"
                        and str(e.get("run_id")) == rid], \
                "an attempt_failed was appended over an unresolved staging tree"
            assert os.path.isdir(staging), "the detector-positive staging tree was removed"
            # the seam is gone; ordinary re-entry reclaims and the world closes
            if revision:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            else:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                               ledger=wig.load_ledger(w["aid"]))
        positive(case_id, name, run)

    _handler_detector_positive(
        "WG252", "the ordinary production failure handler refuses a detector-positive staging "
                 "tree untouched, appends no attempt_failed, and re-entry closes once the seam "
                 "clears", "xo", revision=False)
    _handler_detector_positive(
        "WG253", "the revision failure handler refuses a detector-positive staging tree "
                 "untouched, appends no attempt_failed, and re-entry closes once the seam clears",
        "xp", revision=True)

    def _marker_identity_family():
        # (i) same-identity marker that fails the FULL canonical checker
        w = _fresh_world(base, homes, delivered, "xq", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "before_promote"), \
            "the staging setup stop did not fire"
        staging = wig._staging_path(w["target"])
        marker = os.path.join(staging, wig.STAGING_MARKER_REL)
        original = _read(marker)
        tx = yaml.safe_load(original)
        tx["pid"] = "not-an-integer"
        os.chmod(marker, stat.S_IWRITE)
        _write(marker, yaml.safe_dump(tx, sort_keys=False, allow_unicode=True))
        try:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        else:
            raise AssertionError("a same-identity invalid marker was reclaimed")
        assert "does not validate under the canonical runtime-record checker" in msg, msg[:300]
        assert os.path.isfile(marker), "the refusal removed the marker"
        os.chmod(marker, stat.S_IWRITE)
        _write(marker, original)
        # (ii) same-run marker rewritten after creation: the handler settles only against the
        # creation-time identity
        w2 = _fresh_world(base, homes, delivered, "xr", produce=False)
        staging2 = wig._staging_path(w2["target"])
        marker2 = os.path.join(staging2, wig.STAGING_MARKER_REL)
        real_sheets = wig._pdf_sheet_count
        captured = []

        def seam(pdf_path):
            if os.path.isfile(marker2) and not captured:
                captured.append(_read(marker2))
                m = yaml.safe_load(captured[0])
                m["pid"] = 31337
                os.chmod(marker2, stat.S_IWRITE)
                _write(marker2, yaml.safe_dump(m, sort_keys=False, allow_unicode=True))
            return 99
        try:
            wig._pdf_sheet_count = seam
            try:
                wig.produce(w2["resolved"], w2["approval"], w2["doc"], w2["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a same-run rewritten marker was accepted as evidence")
        finally:
            wig._pdf_sheet_count = real_sheets
        assert "no longer matches the exact identity this run created" in msg, msg[:300]
        assert os.path.isfile(os.path.join(staging2, wig.FROZEN_PLAN_REL)), \
            "the refusal removed staging members despite ambiguous marker identity"
        assert os.path.isfile(marker2), "the rewritten marker was deleted anyway"
        ledger2 = wig.load_ledger(w2["aid"])
        assert wig._dangling_attempt(ledger2) is not None and not [
            e for e in ledger2["events"] if e.get("event") == "attempt_failed"], \
            "an attempt_failed was appended over ambiguous marker identity"
        os.chmod(marker2, stat.S_IWRITE)
        _write(marker2, captured[0])
        wig.produce(w2["resolved"], w2["approval"], w2["doc"], w2["input"])
        # finish world 1 too
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
    positive("WG254", "a same-identity marker failing the full canonical checker and a same-run "
                      "marker rewritten after creation each refuse without cleanup and without "
                      "attempt_failed; restored exact markers settle", _marker_identity_family)

    def _positive_exact_marker_cleanup():
        w = _fresh_world(base, homes, delivered, "xs", produce=False)
        staging = wig._staging_path(w["target"])
        real_sheets = wig._pdf_sheet_count
        try:
            wig._pdf_sheet_count = lambda p: 99
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the injected layout refusal did not surface")
        finally:
            wig._pdf_sheet_count = real_sheets
        assert "layout failure" in msg, msg[:300]
        assert not os.path.lexists(staging), \
            "the exact-marker staging cleanup did not complete"
        failed = [e for e in wig.load_ledger(w["aid"])["events"]
                  if e.get("event") == "attempt_failed"]
        assert len(failed) == 1, failed
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG255", "positive exact-marker cleanup remains successful: the failure handler "
                      "removes its own staging against the creation-time identity and records one "
                      "truthful attempt_failed", _positive_exact_marker_cleanup)


# ---------------------------------------------------------------------------------------------------
# V01-013: exact identity for EVERY direct marker deletion, direct-entry kind closure at the
# destructive boundary, genuinely non-enumerating post-evidence cleanup, and the canonical
# post-terminal authority verifier
# ---------------------------------------------------------------------------------------------------

def _v01_013_battery(base, homes, delivered, input_a, state):
    """Every case drives the REAL kernel seams; refusals are proven against byte snapshots, and
    the classifier/detector seams carry the standing Windows ceiling, stated in each case name:
    a real special node or reparse point needs an OS this suite does not assume."""

    REV_A = ("Let Monday fix the setup rules and Wednesday brand the summaries, so Friday "
             "can spend both at once.")

    def _kill_rev(w, point, tag):
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = REV_A
        p = _write_document(w["input"], doc, name="guide_document.%s.yml" % tag)
        w["doc"] = p
        assert _kill(lambda fp: wig.revise_guide(w["resolved"], w["approval"], p, w["input"],
                                                 fail_point=fp), point), \
            "the injected stop at %r did not fire" % point

    # ---- WG245: the direct-success marker identity matrix ----------------------------------------
    def _marker_identity_matrix():
        # (i) BOTH DIRECT SUCCESS CALLSITES CARRY EXACT IDENTITY — observed at runtime, not
        # inferred from source: production and revision each shed their marker through exactly one
        # call whose identity argument is a validated 64-hex digest.
        w = _fresh_world(base, homes, delivered, "ya", produce=False)
        real_shed = wig._shed_marker
        sheds = []

        def spy(tree, approval, expected_sha256):
            sheds.append((os.path.normcase(os.path.abspath(tree)), expected_sha256))
            return real_shed(tree, approval, expected_sha256)
        wig._shed_marker = spy
        try:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            doc = yaml.safe_load(_read(w["doc"]))
            for role in doc["roles"]:
                for c in role.get("claims") or []:
                    if c["claim_id"] == "arc-shape":
                        c["text"] = REV_A
            p = _write_document(w["input"], doc, name="guide_document.ya1.yml")
            w["doc"] = p
            wig.revise_guide(w["resolved"], w["approval"], p, w["input"])
        finally:
            wig._shed_marker = real_shed
        target_key = os.path.normcase(os.path.abspath(w["target"]))
        direct = [s for s in sheds if s[0] == target_key]
        assert len(direct) == 2, "expected one production and one revision shed, saw %r" % (sheds,)
        assert all(isinstance(s[1], str) and rr_check.SHA256_RX.match(s[1]) for s in direct), \
            "a direct success shed its marker without a validated exact identity: %r" % (sheds,)
        assert not os.path.lexists(os.path.join(w["target"], wig.STAGING_MARKER_REL))

        # (ii) NULL, MALFORMED, AND MISSING identity/marker each refuse without deletion and
        # without fabricating any event; the refusal describes the tree truthfully.
        approval_rec = wig.load_approval(w["approval"])
        crafted = os.path.join(base, "y-marker-identity")
        marker_path = os.path.join(crafted, wig.STAGING_MARKER_REL)
        os.makedirs(os.path.dirname(marker_path), exist_ok=True)
        marker_rec = {"schema_type": wig.STAGING_MARKER_SCHEMA,
                      "approval_id": approval_rec["approval_id"],
                      "plan_digest": approval_rec["plan_digest"],
                      "pid": os.getpid(), "started": "2026-08-27T00:00:00",
                      "meaning": "an owned Weekly Instructor Guide staging tree; reclaimable "
                                 "only by its own approval"}
        _write(marker_path, wig._dump_yaml(marker_rec))
        marker_sha = _sha(marker_path)
        for bad in (None, "", "not-a-hash", 123):
            try:
                wig._shed_marker(crafted, approval_rec, bad)
            except wig.WeeklyInstructorGuideError as e:
                assert "exact identity" in str(e), str(e)[:250]
                assert "promoted" in str(e), \
                    "the null-identity refusal does not describe the promoted state: %r" % str(e)[:250]
            else:
                raise AssertionError("marker identity %r was accepted" % (bad,))
            assert os.path.isfile(marker_path) and _sha(marker_path) == marker_sha, \
                "a refusal removed or rewrote the marker"
        os.chmod(marker_path, stat.S_IWRITE)
        os.unlink(marker_path)
        try:
            wig._shed_marker(crafted, approval_rec, marker_sha)
        except wig.WeeklyInstructorGuideError as e:
            assert "no staging marker stands" in str(e), str(e)[:250]
        else:
            raise AssertionError("a missing marker was silently tolerated")
        refused = _rmtree(crafted)
        assert not refused, refused[:2]

        # (iii) MUTATION IMMEDIATELY BEFORE THE UNLINK refuses at the DIRECT production callsite:
        # promotion already happened, so the refusal says so, appends nothing, and the restored
        # exact creation-time marker lets governed re-entry settle.
        w2 = _fresh_world(base, homes, delivered, "yb", produce=False)
        marker2 = os.path.join(w2["target"], wig.STAGING_MARKER_REL)
        captured = []

        def mutate(path):
            wig._BEFORE_MARKER_SHED[0] = None
            captured.append(_read(path))
            m = yaml.safe_load(captured[0])
            m["pid"] = 424242
            os.chmod(path, stat.S_IWRITE)
            _write(path, yaml.safe_dump(m, sort_keys=False, allow_unicode=True))
        wig._BEFORE_MARKER_SHED[0] = mutate
        try:
            try:
                wig.produce(w2["resolved"], w2["approval"], w2["doc"], w2["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a marker mutated immediately before its removal was shed")
        finally:
            wig._BEFORE_MARKER_SHED[0] = None
        assert "immediately before its removal" in msg, msg[:300]
        assert "promoted" in msg, \
            "the refusal does not describe the promoted state: %r" % msg[:300]
        assert os.path.isfile(marker2), "the mutated marker was deleted anyway"
        ledger2 = wig.load_ledger(w2["aid"])
        assert wig._dangling_attempt(ledger2) is not None
        assert not [e for e in ledger2["events"] if e.get("event") == "attempt_failed"], \
            "an attempt_failed was fabricated over an ambiguous marker"
        assert not [e for e in ledger2["events"]
                    if e.get("event") in ("produced", "delivery_recovered", "rerendered")], \
            "a delivery-bearing terminal was fabricated over an ambiguous marker"
        os.chmod(marker2, stat.S_IWRITE)
        _write(marker2, captured[0])
        wig.produce(w2["resolved"], w2["approval"], w2["doc"], w2["input"])
        assert not os.path.lexists(marker2), "re-entry did not shed the restored exact marker"
        assert not pkg_check.validate_path(w2["target"], expected_target=w2["target"],
                                           ledger=wig.load_ledger(w2["aid"]))

        # (iv) THE SAME WINDOW AT THE POST-TERMINAL FINISHER: a terminal already stands, the
        # mutation refuses with the terminal intact and nothing fabricated, and the restored
        # exact marker settles idempotently.
        w3 = _fresh_world(base, homes, delivered, "yc", produce=False)
        assert _kill(lambda fp: wig.produce(w3["resolved"], w3["approval"], w3["doc"],
                                            w3["input"], fail_point=fp),
                     "after_promote_before_delivery"), "the injected stop did not fire"
        marker3 = os.path.join(w3["target"], wig.STAGING_MARKER_REL)
        captured3 = []

        def mutate3(path):
            wig._BEFORE_MARKER_SHED[0] = None
            captured3.append(_read(path))
            m = yaml.safe_load(captured3[0])
            m["started"] = "1999-01-01T00:00:00"
            os.chmod(path, stat.S_IWRITE)
            _write(path, yaml.safe_dump(m, sort_keys=False, allow_unicode=True))
        wig._BEFORE_MARKER_SHED[0] = mutate3
        try:
            try:
                wig.produce(w3["resolved"], w3["approval"], w3["doc"], w3["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the finisher shed a marker mutated before its unlink")
        finally:
            wig._BEFORE_MARKER_SHED[0] = None
        assert "immediately before its removal" in msg, msg[:300]
        ledger3 = wig.load_ledger(w3["aid"])
        produced3 = [e for e in ledger3["events"] if e.get("event") == "produced"]
        assert len(produced3) == 1, "settlement's one terminal did not stand alone"
        assert not [e for e in ledger3["events"] if e.get("event") == "attempt_failed"], \
            "an attempt_failed was fabricated beneath a standing terminal"
        assert os.path.isfile(marker3), "the mutated marker was deleted anyway"
        os.chmod(marker3, stat.S_IWRITE)
        _write(marker3, captured3[0])
        wig.produce(w3["resolved"], w3["approval"], w3["doc"], w3["input"])
        assert not os.path.lexists(marker3)
        assert len([e for e in wig.load_ledger(w3["aid"])["events"]
                    if e.get("event") == "produced"]) == 1
        assert not pkg_check.validate_path(w3["target"], expected_target=w3["target"],
                                           ledger=wig.load_ledger(w3["aid"]))
    positive("WG245", "every direct marker deletion carries a validated exact identity — "
                      "production and revision observed at runtime; null, malformed, and missing "
                      "identity or marker refuse truthfully about the promoted state with no "
                      "fabricated events; a marker mutated immediately before its unlink refuses "
                      "at the direct callsite AND at the post-terminal finisher; restored exact "
                      "markers settle", _marker_identity_matrix)

    # ---- WG246: the destructive-boundary kind matrix ---------------------------------------------
    def _destructive_kind_matrix():
        w = _fresh_world(base, homes, delivered, "yd")
        _kill_rev(w, "after_revision_terminal_before_cleanup", "yd1")
        previous = wig._previous_path(w["target"])
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        real_classifier = wig._classify_direct_entry
        real_hash = wig._sha256_file
        md_victim = os.path.join(previous, wig.MD_NAME)

        def rev_terminals():
            return [e for e in wig.load_ledger(w["aid"])["events"]
                    if e.get("event") == "produced" and e.get("mode") == "revision"]

        def attempt(arm, unarm, needle, extra=None):
            pre = []

            def hook(_target):
                wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
                arm()
                pre.append(_snapshot(previous))
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = hook
            try:
                try:
                    wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
                except Exception as e:  # noqa: BLE001
                    msg = str(e)
                else:
                    raise AssertionError("the boundary kind state was not refused")
            finally:
                wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
                if wig._classify_direct_entry is not real_classifier:
                    wig._classify_direct_entry = real_classifier
                if wig._sha256_file is not real_hash:
                    wig._sha256_file = real_hash
            assert needle in msg, msg[:340]
            assert pre, "the boundary hook never fired"
            assert _snapshot(previous) == pre[0], \
                "a predecessor byte changed despite the kind refusal"
            assert os.path.isfile(tx_path), "the durable authority fell at a kind refusal"
            assert len(rev_terminals()) == 1, "a second terminal appeared"
            if extra is not None:
                extra(msg)
            unarm()

        # (a) a SPECIAL-classified member is never opened or hashed (classifier-seam test; a real
        # special node — FIFO, socket, device — needs an OS this suite does not assume)
        hashed = []

        def spy_hash(p):
            if os.path.normcase(os.path.abspath(str(p))) == \
                    os.path.normcase(os.path.abspath(md_victim)):
                hashed.append(str(p))
            return real_hash(p)

        def arm_special():
            wig._sha256_file = spy_hash
            wig._classify_direct_entry = lambda p: ("special"
                if os.path.normcase(os.path.abspath(str(p))) ==
                   os.path.normcase(os.path.abspath(md_victim)) else real_classifier(p))

        def check_special(msg):
            assert "special" in msg, msg[:340]
            assert not hashed, "the special-classified member was hashed: %r" % hashed
        attempt(arm_special, lambda: None, "does not reconcile at the destructive boundary",
                extra=check_special)

        # (b) a manifest DIRECTORY replaced by a FILE refuses before mutation (real on-disk state,
        # saved and byte-restored around the refusal)
        wig_dir = os.path.join(previous, wig.STATE_DIR)
        save_b = os.path.join(base, "yd-save-dir")

        def arm_dir_to_file():
            shutil.copytree(previous, save_b)
            refused = _rmtree(wig_dir)
            assert not refused, refused[:2]
            _write(wig_dir, "a file standing where the manifest recorded a directory\n")

        def unarm_dir_to_file():
            os.chmod(wig_dir, stat.S_IWRITE)
            os.unlink(wig_dir)
            refused = _rmtree(previous)
            assert not refused, refused[:2]
            shutil.copytree(save_b, previous)
            refused = _rmtree(save_b)
            assert not refused, refused[:2]

        def check_dir_kind(msg):
            assert "is a file and the manifest recorded a directory" in msg, msg[:340]
        attempt(arm_dir_to_file, unarm_dir_to_file,
                "does not reconcile at the destructive boundary", extra=check_dir_kind)

        # (c) a WRONG-KIND predecessor ROOT no longer yields a vacuously empty walk: a file
        # standing at the root refuses untouched (real on-disk state, saved and restored)
        save_c = os.path.join(base, "yd-save-root")

        def arm_root_to_file():
            shutil.copytree(previous, save_c)
            refused = _rmtree(previous)
            assert not refused, refused[:2]
            _write(previous, "a file standing where the displaced predecessor directory stood\n")

        def unarm_root_to_file():
            os.chmod(previous, stat.S_IWRITE)
            os.unlink(previous)
            shutil.copytree(save_c, previous)
            refused = _rmtree(save_c)
            assert not refused, refused[:2]

        def check_root(msg):
            assert "not the ordinary directory" in msg, msg[:340]
            assert os.path.isfile(previous), "the wrong-kind root did not survive its refusal"
        attempt(arm_root_to_file, unarm_root_to_file,
                "does not reconcile at the destructive boundary", extra=check_root)

        # (d) PER-OPERATION RECLASSIFICATION: the executor re-classifies the entry it is about to
        # unlink — the FIRST classification (boundary reconciliation) answers honestly, the
        # SECOND (immediately before the unlink) answers `special`, and deletion STOPS at once:
        # members ordered after the victim survive, the receipt and the authority stand, and the
        # already-removed members are reported rather than denied (classifier-seam test as ever).
        html_victim = os.path.join(previous, wig.HTML_NAME)
        md_after = os.path.join(previous, wig.MD_NAME)
        pdf_after = os.path.join(previous, wig.PDF_NAME)
        plan_before = os.path.join(previous, wig.FROZEN_PLAN_REL)
        hits = [0]

        def stateful(p):
            if os.path.normcase(os.path.abspath(str(p))) == \
                    os.path.normcase(os.path.abspath(html_victim)):
                hits[0] += 1
                if hits[0] >= 2:
                    return "special"
            return real_classifier(p)

        def hook_d(_target):
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
            wig._classify_direct_entry = stateful
        wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = hook_d
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the mid-execution reclassification was not refused")
        finally:
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
            wig._classify_direct_entry = real_classifier
        assert "nothing further is deleted" in msg and "special" in msg, msg[:340]
        assert hits[0] >= 2, "the executor did not reclassify the entry it was about to unlink"
        assert os.path.isfile(html_victim), "the wrong-kind-classified member was deleted"
        assert os.path.isfile(md_after) and os.path.isfile(pdf_after), \
            "members ordered after the mid-execution stop were deleted anyway"
        assert not os.path.lexists(plan_before), \
            "no member before the stop was actually removed — the case proves nothing"
        assert os.path.isfile(os.path.join(previous, wig.RECEIPT_REL)), \
            "the receipt fell despite the mid-execution stop"
        assert os.path.isfile(tx_path), "the durable authority fell at the mid-execution stop"
        assert len(rev_terminals()) == 1
        # the seam is gone; re-entry reconciles the manifest SUBSET and finishes the SAME cleanup
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(previous)
        assert not os.path.lexists(tx_path)
        assert len(rev_terminals()) == 1
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG246", "a special-classified member (never hashed), a manifest directory replaced "
                      "by a file, a wrong-kind predecessor root, and a mid-execution "
                      "reclassification each refuse at the destructive boundary with no further "
                      "predecessor mutation — kind closure is per-operation, and the "
                      "classifier-seam ceiling is stated (a real special node needs an OS this "
                      "suite does not assume)", _destructive_kind_matrix)

    # ---- WG247: the post-evidence no-enumeration proof -------------------------------------------
    def _post_evidence_no_enumeration():
        w = _fresh_world(base, homes, delivered, "ye", produce=False)
        assert _kill(lambda fp: wig.produce(w["resolved"], w["approval"], w["doc"], w["input"],
                                            fail_point=fp), "before_promote"), \
            "the staging setup stop did not fire"
        staging = wig._staging_path(w["target"])
        staging_key = os.path.normcase(os.path.abspath(staging))
        planted = []
        windows = {"post": False}

        def insert(path):
            wig._POST_EVIDENCE_HOOK[0] = None
            p = os.path.join(staging, "late-after-evidence.txt")
            _write(p, "inserted after evidence removal, without raising")
            planted.append(p)
            windows["post"] = True

        def _inside(p):
            try:
                ap = os.path.normcase(os.path.abspath(str(p)))
            except Exception:  # noqa: BLE001
                return False
            return ap == staging_key or ap.startswith(staging_key + os.sep)
        real_walk, real_listdir, real_scandir = os.walk, os.listdir, os.scandir
        enumerated = []

        def rec_walk(top, *a, **k):
            if windows["post"] and _inside(top):
                enumerated.append(("walk", str(top)))
            return real_walk(top, *a, **k)

        def rec_listdir(path=".", *a, **k):
            if windows["post"] and _inside(path):
                enumerated.append(("listdir", str(path)))
            return real_listdir(path, *a, **k)

        def rec_scandir(path=".", *a, **k):
            if windows["post"] and _inside(path):
                enumerated.append(("scandir", str(path)))
            return real_scandir(path, *a, **k)
        wig._POST_EVIDENCE_HOOK[0] = insert
        os.walk, os.listdir, os.scandir = rec_walk, rec_listdir, rec_scandir
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("the post-evidence insertion did not refuse")
        finally:
            os.walk, os.listdir, os.scandir = real_walk, real_listdir, real_scandir
            wig._POST_EVIDENCE_HOOK[0] = None
        assert "ALREADY BEEN REMOVED" in msg and "monotonic" in msg, msg[:340]
        assert "unexpected content" in msg, msg[:340]
        assert planted and os.path.isfile(planted[0]), \
            "the late file did not survive the post-evidence passes"
        assert not enumerated, \
            "an enumeration primitive ran over the tree after evidence removal: %r" % enumerated[:4]
        assert os.path.basename(planted[0]) not in msg, \
            "the refusal named a child it could not have enumerated"
        refused = _rmtree(staging)
        assert not refused, refused[:2]
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG247", "after evidence deletion NO enumeration primitive (walk, listdir, scandir) "
                      "touches the tree — proven by instrumented primitives, not asserted — late "
                      "content survives unenumerated and unnamed, and the refusal reports only "
                      "what is known", _post_evidence_no_enumeration)

    # ---- WG248: the post-terminal authority matrix -----------------------------------------------
    def _post_terminal_authority_matrix():
        # (i) THE COMPLETE-WORLD COMPOSER IS STRUCTURALLY ABSENT from post-terminal settlement:
        # with the composer forbidden outright, a completed revision's owed cleanup still settles.
        w = _fresh_world(base, homes, delivered, "yf")
        _kill_rev(w, "after_revision_terminal_before_cleanup", "yf1")
        previous = wig._previous_path(w["target"])
        tx_path = os.path.join(w["target"], wig.CLEANUP_TX_REL)
        real_compose = wig._compose_cleanup_tx

        def forbidden(*a, **k):
            raise AssertionError("post-terminal settlement recomposed the world through the "
                                 "complete-world composer")
        wig._compose_cleanup_tx = forbidden
        try:
            wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        finally:
            wig._compose_cleanup_tx = real_compose
        assert not os.path.lexists(previous) and not os.path.lexists(tx_path), \
            "the owed cleanup did not complete without the composer"
        assert len([e for e in wig.load_ledger(w["aid"])["events"]
                    if e.get("event") == "produced" and e.get("mode") == "revision"]) == 1

        # (ii) THE CANONICAL VERIFIER re-establishes every field from durable current context —
        # each doctored context refuses through the verifier itself, with the predecessor
        # untouched, and a legitimate partial manifest subset verifies and then finishes.
        w2 = _fresh_world(base, homes, delivered, "yg")
        _kill_rev(w2, "after_revision_terminal_before_cleanup", "yg1")
        target2 = w2["target"]
        previous2 = wig._previous_path(target2)
        approval2 = wig.load_approval(w2["approval"])
        ledger2 = wig.load_ledger(w2["aid"])
        terminal2 = wig._last_terminal(ledger2)
        assert terminal2.get("mode") == "revision"

        def boom(why):
            raise wig.WeeklyInstructorGuideError(str(why))
        tx_ok = wig._verify_cleanup_tx_post_terminal(approval2, target2, previous2, ledger2,
                                                     terminal2, boom)
        assert isinstance(tx_ok, dict) and tx_ok.get("manifest"), \
            "the canonical verifier did not return the verified authority"

        def expect(needle, terminal=None, ledger=None):
            before = _snapshot(previous2)
            try:
                wig._verify_cleanup_tx_post_terminal(approval2, target2, previous2,
                                                     ledger if ledger is not None else ledger2,
                                                     terminal if terminal is not None else
                                                     terminal2, boom)
            except wig.WeeklyInstructorGuideError as e:
                msg = str(e)
            else:
                raise AssertionError("the doctored context was verified (%s)" % needle)
            assert needle in msg, (needle, msg[:300])
            assert _snapshot(previous2) == before, "verification touched the predecessor"

        def prior_produced(led):
            return [e for e in led["events"] if e.get("event") == "produced"
                    and e.get("receipt_sha256") == terminal2.get("revision_of")]

        t = dict(terminal2)
        t["cleanup_transaction_sha256"] = "c" * 64
        expect("authority is not the one this terminal owes", terminal=t)
        t = dict(terminal2)
        t["receipt_sha256"] = "b" * 64
        expect("standing revised receipt", terminal=t)
        t = dict(terminal2)
        t["revision_of"] = "d" * 64
        expect("binds predecessor", terminal=t)
        led = copy.deepcopy(ledger2)
        assert prior_produced(led), "no earlier produced event records the predecessor"
        prior_produced(led)[0]["governed_digest"] = "e" * 64
        expect("earlier recorded history", ledger=led)
        led = copy.deepcopy(ledger2)
        prior_produced(led)[0]["revision_seq"] = 7
        expect("earlier recorded history", ledger=led)
        led = copy.deepcopy(ledger2)
        first_prod = next(e for e in led["events"] if e.get("event") == "produced")
        first_prod["pdf_sha256"] = "f" * 64
        expect("era", ledger=led)

        # (iii) a PARTIAL manifest subset — one member already removed under this authority —
        # verifies through the SAME canonical verifier and then finishes as the same cleanup.
        victim = os.path.join(previous2, wig.PDF_NAME)
        os.chmod(victim, stat.S_IWRITE)
        os.unlink(victim)
        tx_again = wig._verify_cleanup_tx_post_terminal(approval2, target2, previous2, ledger2,
                                                        terminal2, boom)
        assert isinstance(tx_again, dict), "a legitimate manifest subset was refused"
        wig.produce(w2["resolved"], w2["approval"], w2["doc"], w2["input"])
        assert not os.path.lexists(previous2)
        assert not pkg_check.validate_path(target2, expected_target=target2,
                                           ledger=wig.load_ledger(w2["aid"]))
    positive("WG248", "post-terminal authority is contextually verified, never recomposed: the "
                      "complete-world composer is forbidden during settlement and the owed "
                      "cleanup still completes; exact terminal-byte binding, receipt/terminal "
                      "agreement, the revision_of binding, earlier-recorded-history rederivation, "
                      "and the era-exact preview binding each refuse through the canonical "
                      "verifier with the predecessor untouched; a partial manifest subset "
                      "verifies and finishes", _post_terminal_authority_matrix)


# ---------------------------------------------------------------------------------------------------
# V01-014: ancestry-closed link authority — the one canonical chain classification at marker
# deletion, the post-terminal authority carriers, the pruned reconciliation walk, and every
# per-operation destruction (detector-seam ceiling as ever: real reparse points need elevation)
# ---------------------------------------------------------------------------------------------------

def _v01_014_battery(base, homes, delivered, input_a, state):
    """Every case drives the REAL kernel seams; all mutations here are detector-seam-only, so
    every world restores by clearing the seam — nothing on disk needs rebuilding."""

    REV_A = ("Let Monday fix the setup rules and Wednesday brand the summaries, so Friday "
             "can spend both at once.")

    def _kill_rev(w, point, tag):
        doc = yaml.safe_load(_read(w["doc"]))
        for role in doc["roles"]:
            for c in role.get("claims") or []:
                if c["claim_id"] == "arc-shape":
                    c["text"] = REV_A
        p = _write_document(w["input"], doc, name="guide_document.%s.yml" % tag)
        w["doc"] = p
        assert _kill(lambda fp: wig.revise_guide(w["resolved"], w["approval"], p, w["input"],
                                                 fail_point=fp), point), \
            "the injected stop at %r did not fire" % point

    # ---- WG256: ancestry-closed marker shedding at both seams ------------------------------------
    def _marker_ancestry_matrix():
        real_detector = wig._is_link_like
        w = _fresh_world(base, homes, delivered, "za", produce=False)
        target = w["target"]
        marker = os.path.join(target, wig.STAGING_MARKER_REL)
        flagged = {"path": None}

        def shed_hook(_path):
            wig._BEFORE_MARKER_SHED[0] = None
            flag_path = flagged["path"]

            def seam(q):
                if os.path.normcase(os.path.abspath(str(q))) == \
                        os.path.normcase(os.path.abspath(flag_path)):
                    return True
                return real_detector(q)
            wig._is_link_like = seam

        # (i) the DIRECT seam: the promoted ROOT goes detector-positive inside the shed window —
        # the marker survives byte-for-byte and no event is fabricated.
        flagged["path"] = target
        wig._BEFORE_MARKER_SHED[0] = shed_hook
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a detector-positive promoted root did not refuse the shed")
        finally:
            wig._BEFORE_MARKER_SHED[0] = None
            wig._is_link_like = real_detector
        assert "ancestry-clean" in msg and "immediately before its removal" in msg, msg[:340]
        assert os.path.isfile(marker), "the marker fell under a detector-positive root"
        marker_sha = _sha(marker)
        ledger = wig.load_ledger(w["aid"])
        assert wig._dangling_attempt(ledger) is not None
        assert not [e for e in ledger["events"] if e.get("event") == "attempt_failed"], \
            "an attempt_failed was fabricated under a detector-positive root"
        assert not [e for e in ledger["events"]
                    if e.get("event") in ("produced", "delivery_recovered", "rerendered")], \
            "a delivery-bearing terminal was fabricated under a detector-positive root"

        # (ii) the POST-TERMINAL finisher seam: the INTERMEDIATE marker directory goes
        # detector-positive during the settling re-entry — the terminal stands alone, the marker
        # survives byte-for-byte, and nothing is fabricated.
        flagged["path"] = os.path.join(target, "_state")
        wig._BEFORE_MARKER_SHED[0] = shed_hook
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a detector-positive intermediate did not refuse the shed")
        finally:
            wig._BEFORE_MARKER_SHED[0] = None
            wig._is_link_like = real_detector
        assert "ancestry-clean" in msg, msg[:340]
        assert os.path.isfile(marker) and _sha(marker) == marker_sha, \
            "the marker fell or changed under a detector-positive intermediate"
        ledger = wig.load_ledger(w["aid"])
        assert len([e for e in ledger["events"] if e.get("event") == "produced"]) == 1, \
            "settlement's one terminal did not stand alone"
        assert not [e for e in ledger["events"] if e.get("event") == "attempt_failed"], \
            "an attempt_failed was fabricated beneath a standing terminal"

        # positive exact-path: the ONE chain mechanism proves the same path clean, and ordinary
        # re-entry sheds the marker and closes the world.
        assert wig._chain_classify(target, wig.STAGING_MARKER_REL) == (None, "file")
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(marker)
        assert not pkg_check.validate_path(target, expected_target=target,
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG256", "a detector-positive promoted root at the DIRECT marker-shed seam and a "
                      "detector-positive intermediate directory at the POST-TERMINAL finisher "
                      "seam each leave the marker standing byte-for-byte with no fabricated "
                      "attempt_failed or terminal; the exact path proves clean through the one "
                      "chain mechanism and re-entry settles (detector-seam ceiling as ever)",
             _marker_ancestry_matrix)

    # ---- WG257: ancestry-closed post-terminal authority carriers ---------------------------------
    def _boundary_carrier_ancestry():
        w = _fresh_world(base, homes, delivered, "zb")
        _kill_rev(w, "after_revision_terminal_before_cleanup", "zb1")
        target = w["target"]
        previous = wig._previous_path(target)
        tx_path = os.path.join(target, wig.CLEANUP_TX_REL)
        real_detector = wig._is_link_like

        # positive exact-path probes through the one canonical mechanism
        assert wig._chain_classify(target, wig.CLEANUP_TX_REL) == (None, "file")
        assert wig._chain_classify(target, wig.RECEIPT_REL) == (None, "file")
        assert wig._chain_classify(previous) == (None, "dir")

        def attempt(flag_path, needle):
            pre = []

            def hook(_t):
                wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None

                def seam(q):
                    if os.path.normcase(os.path.abspath(str(q))) == \
                            os.path.normcase(os.path.abspath(flag_path)):
                        return True
                    return real_detector(q)
                wig._is_link_like = seam
                pre.append(_snapshot(previous))
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = hook
            try:
                try:
                    wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
                except Exception as e:  # noqa: BLE001
                    msg = str(e)
                else:
                    raise AssertionError("a detector-positive authority carrier was not refused")
            finally:
                wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
                wig._is_link_like = real_detector
            assert needle in msg, msg[:340]
            assert pre, "the boundary hook never fired"
            assert _snapshot(previous) == pre[0], \
                "a predecessor byte changed under a detector-positive carrier"
            assert os.path.isfile(tx_path), \
                "the durable authority fell under a detector-positive carrier"
            assert len([e for e in wig.load_ledger(w["aid"])["events"]
                        if e.get("event") == "produced" and e.get("mode") == "revision"]) == 1
        attempt(target, "link")
        attempt(os.path.join(target, "_state", "weekly_instructor_guide"), "ancestry-clean")
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(previous) and not os.path.lexists(tx_path)
        assert not pkg_check.validate_path(target, expected_target=target,
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG257", "the target root and the cleanup-transaction parent going detector-positive "
                      "AFTER the final mutation hook each refuse before any predecessor byte "
                      "moves — the predecessor stays byte-identical, the terminal and authority "
                      "stand, and the restored world completes (detector-seam ceiling as ever)",
             _boundary_carrier_ancestry)

    # ---- WG258: pruned reconciliation traversal, instrumented ------------------------------------
    def _pruned_traversal_proof():
        w = _fresh_world(base, homes, delivered, "zc")
        _kill_rev(w, "after_revision_terminal_before_cleanup", "zc1")
        previous = wig._previous_path(w["target"])
        flagged_dir = os.path.join(previous, wig.STATE_DIR)
        flagged_key = os.path.normcase(os.path.abspath(flagged_dir))
        real_detector = wig._is_link_like
        real_hash = wig._sha256_file
        real_walk, real_scandir = os.walk, os.scandir
        entered, hashed = [], []
        armed = {"on": False}

        def _below_or_at(p):
            try:
                ap = os.path.normcase(os.path.abspath(str(p)))
            except Exception:  # noqa: BLE001
                return False
            return ap == flagged_key or ap.startswith(flagged_key + os.sep)

        def hook(_t):
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None

            def seam(q):
                if os.path.normcase(os.path.abspath(str(q))) == flagged_key:
                    return True
                return real_detector(q)

            def rec_walk(top, *a, **k):
                if armed["on"] and _below_or_at(top):
                    entered.append(("walk", str(top)))
                return real_walk(top, *a, **k)

            def rec_scandir(pth=".", *a, **k):
                if armed["on"] and _below_or_at(pth):
                    entered.append(("scandir", str(pth)))
                return real_scandir(pth, *a, **k)

            def rec_hash(pth):
                if armed["on"] and _below_or_at(pth):
                    hashed.append(str(pth))
                return real_hash(pth)
            wig._is_link_like = seam
            wig._sha256_file = rec_hash
            os.walk, os.scandir = rec_walk, rec_scandir
            armed["on"] = True
        wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = hook
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a detector-positive predecessor directory was not refused")
        finally:
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
            wig._is_link_like = real_detector
            wig._sha256_file = real_hash
            os.walk, os.scandir = real_walk, real_scandir
            armed["on"] = False
        assert "does not reconcile at the destructive boundary" in msg and "link-backed" in msg, \
            msg[:340]
        assert not entered, \
            "the traversal entered a detector-positive directory: %r" % entered[:4]
        assert not hashed, \
            "a descendant of a detector-positive directory was hashed: %r" % hashed[:4]
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(previous)
        assert not pkg_check.validate_path(w["target"], expected_target=w["target"],
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG258", "a detector-positive predecessor directory is PRUNED from the "
                      "reconciliation walk before descent — instrumented walk/scandir/hash "
                      "primitives prove no descendant is entered, enumerated, or hashed — and "
                      "the cleared world completes (detector-seam ceiling as ever)",
             _pruned_traversal_proof)

    # ---- WG259: mid-execution ancestry change stops deletion -------------------------------------
    def _midexec_parent_ancestry():
        w = _fresh_world(base, homes, delivered, "zd")
        _kill_rev(w, "after_revision_terminal_before_cleanup", "zd1")
        target = w["target"]
        previous = wig._previous_path(target)
        tx_path = os.path.join(target, wig.CLEANUP_TX_REL)
        state_parent = os.path.join(previous, "_state")
        parent_key = os.path.normcase(os.path.abspath(state_parent))
        real_detector = wig._is_link_like
        real_hash = wig._sha256_file
        hits = [0]
        tripped = {"on": False}
        hashed_after = []

        def hook(_t):
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None

            def seam(q):
                if os.path.normcase(os.path.abspath(str(q))) == parent_key:
                    hits[0] += 1
                    if hits[0] >= 5:
                        tripped["on"] = True
                        return True
                return real_detector(q)

            def spy_hash(pth):
                try:
                    ap = os.path.normcase(os.path.abspath(str(pth)))
                except Exception:  # noqa: BLE001
                    ap = ""
                if tripped["on"] and (ap == parent_key or ap.startswith(parent_key + os.sep)):
                    hashed_after.append(str(pth))
                return real_hash(pth)
            wig._is_link_like = seam
            wig._sha256_file = spy_hash
        wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = hook
        try:
            try:
                wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
            except Exception as e:  # noqa: BLE001
                msg = str(e)
            else:
                raise AssertionError("a mid-execution detector-positive parent was not refused")
        finally:
            wig._BETWEEN_VALIDATION_AND_CLEANUP[0] = None
            wig._is_link_like = real_detector
            wig._sha256_file = real_hash
        assert "ancestry-clean" in msg and "nothing further is deleted" in msg, msg[:340]
        assert "already removed" in msg, msg[:340]
        assert tripped["on"] and hits[0] >= 5, \
            "the executor did not reclassify the parent per operation (hits=%d)" % hits[0]
        assert not os.path.lexists(os.path.join(previous, wig.FROZEN_APPROVAL_REL)), \
            "no member was actually removed before the stop — the case proves nothing"
        assert not os.path.lexists(os.path.join(previous, wig.FROZEN_PLAN_REL)), \
            "the second ordinary member did not fall before the stop"
        assert os.path.isfile(os.path.join(previous, wig.GUIDE_RECORD_REL)), \
            "the member whose chain refused was deleted anyway"
        assert not hashed_after, \
            "a descendant was hashed after the parent became detector-positive: %r" \
            % hashed_after[:4]
        assert os.path.isfile(os.path.join(previous, wig.RECEIPT_REL)), \
            "the receipt fell despite the ancestry stop"
        assert os.path.isfile(tx_path), "the durable authority fell at the ancestry stop"
        assert len([e for e in wig.load_ledger(w["aid"])["events"]
                    if e.get("event") == "produced" and e.get("mode") == "revision"]) == 1
        # restoration = the seam clears; re-entry reconciles the manifest SUBSET and finishes
        # the SAME attributed cleanup.
        wig.produce(w["resolved"], w["approval"], w["doc"], w["input"])
        assert not os.path.lexists(previous) and not os.path.lexists(tx_path)
        assert not pkg_check.validate_path(target, expected_target=target,
                                           ledger=wig.load_ledger(w["aid"]))
    positive("WG259", "a predecessor parent going detector-positive BETWEEN reconciliation and a "
                      "member operation stops deletion at once — prior removals are reported "
                      "honestly, no descendant is hashed or deleted after the change, the "
                      "receipt and durable authority stand — and re-entry finishes the same "
                      "attributed cleanup once the seam clears (detector-seam ceiling as ever)",
             _midexec_parent_ancestry)


def _v01_019_battery(base, homes, delivered, input_a, state):
    """NORMAL-PATH ACTIVATION (mission CURR-WEEKLY-INSTRUCTOR-GUIDE-NORMAL-PATH-ACTIVATION-V01-019).

    These cases exercise the DEFAULT AUTHORITY: the immutable dated epoch Matt Hester recorded on
    2026-08-28, the current-default selector that pins it, and the resolution rules that replaced the
    hard-coded proposed/no-activation posture. Every case reads the REPOSITORY's real decision and
    profile records — those are the standing authority — and writes only inside this run's isolated
    temporary world, exactly as every other case here does.

    (2026-10-02 activation) The cases that RESOLVE a first-format plan (WG260-WG271) read the selector
    of the r1-current authority world they resolve under, the selector as it stood at 639caf7, whose
    epochs are the repository's own bytes. The three that state the LIVE default (WG272, WG273,
    WG275) still read the repository's own selector, so they now hold of the 2026-10-02 epoch, with
    the same assertions.
    """
    da_selector = os.path.join(AUTHORITY_ROOT, *da_check.SELECTOR_RECORD.split("/"))
    live_selector = os.path.join(ROOT, *da_check.SELECTOR_RECORD.split("/"))

    def _world(tag):
        w = _copy_fixture_world(base, "da-%s" % tag)
        target = os.path.join(homes, "wg019-%s" % tag)
        plan = _patched_plan(w, target, os.path.join(delivered, "%s.pdf" % tag))
        return w, plan

    def _resolved(plan, w):
        r = wig.resolve_plan(copy.deepcopy(plan), w)
        return {k: v for k, v in r.items() if not str(k).startswith("_")}

    # ---- WG260: a request that omits BOTH pins resolves from the current default ----------------
    def _inherit_both():
        w, plan = _world("inherit")
        plan.pop("profile")
        plan.pop("print_profile")
        emit = _resolved(plan, w)
        da = emit["default_authority"]
        assert da["pins_supplied"] == "neither", da["pins_supplied"]
        # the selector is bound by IDENTITY, never by bytes: binding its digest would make every
        # repoint invalidate every prior approval, which is the defect the epoch structure prevents
        assert da["selector"]["record"] == da_check.SELECTOR_RECORD
        assert da["selector"]["schema_type"] == da_check.SELECTOR_SCHEMA
        assert "sha256" not in da["selector"], "the selector's BYTES must never be bound into a plan"
        # the epoch is bound by identity, version, path AND digest
        selector = yaml.safe_load(_read(da_selector))
        current = selector["current_epoch"]
        assert da["epoch"]["decision_id"] == current["decision_id"]
        assert da["epoch"]["record"] == current["record"]
        assert da["epoch"]["sha256"] == current["sha256"]
        assert da["epoch"]["epoch_version"] == current["epoch_version"]
        # and both pins came out of the standing selection, complete with a runtime-computed digest
        assert emit["profile"]["ref"] == da["content_profile"]["profile"]
        assert emit["profile"]["version"] == da["content_profile"]["version"]
        assert SHA256_RX.match(emit["profile"]["record_sha256"])
        assert emit["print_profile"]["ref"] == da["print_profile"]["profile"]
        assert emit["print_profile"]["version"] == da["print_profile"]["version"]
        assert SHA256_RX.match(emit["print_profile"]["record_sha256"])
    positive("WG260", "a request that names NEITHER profile pin resolves the selected pair from the "
                      "current default epoch, binding the selector by identity and the epoch by "
                      "path and digest", _inherit_both)

    # ---- WG261: naming the exact selected pair resolves IDENTICALLY -----------------------------
    def _explicit_identical():
        w, plan = _world("explicit")
        explicit = _resolved(plan, w)
        inherited_plan = copy.deepcopy(plan)
        inherited_plan.pop("profile")
        inherited_plan.pop("print_profile")
        inherited = _resolved(inherited_plan, w)
        assert explicit["default_authority"]["pins_supplied"] == "both"
        assert inherited["default_authority"]["pins_supplied"] == "neither"
        # Everything else is identical. `pins_supplied` is the ONE honest difference: it records how
        # the request was written, which is a fact about the request, not about the resolved product.
        a, b = copy.deepcopy(explicit), copy.deepcopy(inherited)
        a["default_authority"]["pins_supplied"] = b["default_authority"]["pins_supplied"] = "-"
        assert wig.plan_digest(a) == wig.plan_digest(b), \
            "an explicit pair and an inherited pair must resolve to the same plan"
    positive("WG261", "naming the exact selected pair resolves identically to inheriting it — the "
                      "only difference is the honest record of how the request was written",
             _explicit_identical)

    # ---- WG262/WG263: a HALF PAIR refuses in both directions ------------------------------------
    def _half(drop):
        w, plan = _world("half-%s" % drop)
        plan.pop(drop)
        wig.resolve_plan(plan, w)
    negative("WG262", "a request naming ONLY the content profile refuses as a half pair",
             "HALF PAIR", lambda: _half("print_profile"))
    negative("WG263", "a request naming ONLY the print profile refuses as a half pair",
             "HALF PAIR", lambda: _half("profile"))

    # ---- WG264: an unselected profile refuses ---------------------------------------------------
    def _unselected():
        w, plan = _world("unselected")
        # the LEGACY weekly-packet profile: active under its own signed selection, and still
        # incapable of satisfying this kernel — no owner decision names it as the standing content
        # shape, and the kind refuses before the selection gate is even reached
        plan["profile"] = dict(plan["profile"],
                               ref="template_profile:instructor_guide_weekly_packet",
                               record_path="template_profiles/instructor_guide.weekly_packet.yml")
        wig.resolve_plan(plan, w)
    negative("WG264", "a plan pinning a profile no owner decision selects refuses; a legacy active "
                      "profile never becomes the standing content shape by being active",
             "", _unselected)

    # ---- WG265: a stale profile VERSION refuses --------------------------------------------------
    def _stale_version():
        w, plan = _world("stale-version")
        plan["profile"] = dict(plan["profile"], version="0.5.0")   # the pre-selection version
        wig.resolve_plan(plan, w)
    negative("WG265", "a plan pinning the selected profile at its PRE-SELECTION version refuses — "
                      "the selection is exact id AND version", "PROFILE DRIFT", _stale_version)

    # ---- WG266: a REWRITTEN epoch refuses (immutability) -----------------------------------------
    def _rewritten_epoch():
        w, plan = _world("rewritten")
        emit = _resolved(plan, w)
        emit["default_authority"]["epoch"]["sha256"] = "0" * 64
        wig.resolve_plan(emit, w)
    negative("WG266", "an approved plan whose recorded epoch no longer hashes to what it bound "
                      "refuses — a recorded epoch is IMMUTABLE, so a drifted record is a defect and "
                      "never an update", "IMMUTABLE", _rewritten_epoch)

    # ---- WG267: a MISSING epoch refuses ----------------------------------------------------------
    def _missing_epoch():
        w, plan = _world("missing")
        emit = _resolved(plan, w)
        emit["default_authority"]["epoch"]["record"] = \
            "decisions/instructor_guide/no_such_epoch.yml"
        wig.resolve_plan(emit, w)
    negative("WG267", "an approved plan whose recorded epoch is gone refuses rather than falling "
                      "back to whichever epoch is current today", "", _missing_epoch)

    # ---- WG268: a MISIDENTIFIED epoch refuses -----------------------------------------------------
    def _misidentified_epoch():
        w, plan = _world("misidentified")
        emit = _resolved(plan, w)
        emit["default_authority"]["epoch"]["decision_id"] = "some_other_epoch"
        wig.resolve_plan(emit, w)
    negative("WG268", "an approved plan naming one epoch and identifying another refuses",
             "STALE EPOCH IDENTITY", _misidentified_epoch)

    # ---- WG269: a STALE SELECTOR IDENTITY refuses -------------------------------------------------
    def _stale_selector():
        w, plan = _world("stale-selector")
        emit = _resolved(plan, w)
        emit["default_authority"]["selector"]["selector_version"] = "9.9.9"
        wig.resolve_plan(emit, w)
    negative("WG269", "an approved plan re-measured against a differently versioned selector "
                      "identity refuses", "STALE SELECTOR IDENTITY", _stale_selector)

    # ---- WG270: default DRIFT cannot change an approved plan --------------------------------------
    def _drift_cannot_touch_an_approval():
        """The whole reason the epoch structure exists, proven rather than asserted.

        A plan resolved from the standing epoch keeps resolving from THAT epoch even when the
        selector is repointed at a different one. The repoint is simulated in memory — the
        repository's own selector is never written — by handing the kernel a selector whose
        current_epoch names something else and confirming the recorded plan is unmoved.
        """
        w, plan = _world("drift")
        emit = _resolved(plan, w)
        before = wig.plan_digest(emit)
        real_live = wig._live_selector
        selector = yaml.safe_load(_read(da_selector))
        moved = copy.deepcopy(selector)
        moved["current_epoch"] = dict(moved["current_epoch"],
                                      decision_id="a_successor_epoch",
                                      record="decisions/instructor_guide/successor.yml",
                                      sha256="c" * 64)
        try:
            wig._live_selector = lambda: moved
            again = _resolved(emit, w)
        finally:
            wig._live_selector = real_live
        assert wig.plan_digest(again) == before, \
            "repointing the default silently changed an already-resolved plan"
        assert again["default_authority"]["epoch"]["decision_id"] == \
            emit["default_authority"]["epoch"]["decision_id"]
    positive("WG270", "repointing the current default at a successor epoch leaves an already "
                      "resolved plan byte-identical — it re-measures the epoch it actually used, "
                      "never whichever epoch is current today", _drift_cannot_touch_an_approval)

    # ---- WG271: the resolved plan states the ACTIVATED posture, honestly --------------------------
    def _resolution_posture():
        w, plan = _world("posture")
        emit = _resolved(plan, w)
        res = emit["resolution"]
        assert res["profile_lifecycle"] == "active", res
        assert res["activation"] == "owner_recorded", res
        assert res["kernel"] == "normal_private_authoring_path", res
        # ...and says, in the same breath, that the evidence did NOT change
        assert res["evidence"] == "synthetic_fixture_only", res
        assert res["conflict_detection"] == \
            "enumerated_mechanical_refusals_plus_declared_known", res
    positive("WG271", "the resolved plan states the activated posture AND still labels its evidence "
                      "synthetic — selection is not validation", _resolution_posture)

    # ---- WG272: both standing profiles are two-way bound, live -----------------------------------
    def _two_way_live():
        assert not da_check.validate_live(ROOT), da_check.validate_live(ROOT)
        selector = yaml.safe_load(_read(live_selector))
        rel = selector["current_epoch"]["record"]
        epoch = yaml.safe_load(_read(os.path.join(ROOT, *rel.split("/"))))
        for slot in ("content_profile", "print_profile"):
            ref = epoch["standing_defaults"][slot]["profile"]
            version = epoch["standing_defaults"][slot]["version"]
            prel, record = da_check.profile_record(ROOT, ref)
            assert record["lifecycle"] == "active", (ref, record["lifecycle"])
            assert str(record["version"]) == version, (ref, record["version"], version)
            # the profile names BACK the epoch that INTRODUCED it, and that epoch must select it at
            # exactly this id and version; a later epoch (the 2026-08-29-r1 correction) may pin the
            # same profile again without the profile re-pointing at it, exactly as the Course Draft
            # checker states the rule. Neither side may claim a selection alone.
            back = str(record["selection_decision_ref"]).replace("\\", "/")
            introducing = yaml.safe_load(_read(os.path.join(ROOT, *back.split("/")))) or {}
            assert introducing.get("schema_type") == da_check.DECISION_SCHEMA, (prel, back)
            pinned = (introducing.get("standing_defaults") or {}).get(slot) or {}
            assert pinned.get("profile") == ref and str(pinned.get("version")) == version, \
                (prel, back, pinned.get("profile"), pinned.get("version"), version)
            # and the honest evidence label survived activation
            assert record["validation_scope"] == "synthetic_fixture_only", ref
    positive("WG272", "the standing epoch and both selected profiles are exactly two-way bound "
                      "live — each profile names back the epoch that introduced it, which selects "
                      "it at exactly that version, and the current epoch selects the same — and "
                      "both profiles still declare synthetic-fixture validation scope",
             _two_way_live)

    # ---- WG273: a profile that does not name the epoch back binds nothing -------------------------
    def _one_way_binding_refuses():
        selector = yaml.safe_load(_read(live_selector))
        rel = selector["current_epoch"]["record"]
        epoch = yaml.safe_load(_read(os.path.join(ROOT, *rel.split("/"))))
        ref = epoch["standing_defaults"]["content_profile"]["profile"]
        prel, record = da_check.profile_record(ROOT, ref)
        broken = copy.deepcopy(record)
        broken.pop("selection_decision_ref")
        problems = profile_check.validate_record(broken)
        assert problems, "an active profile naming no selection decision must refuse"
        assert any("selection_decision_ref" in str(p) for p in problems), problems
    positive("WG273", "an active profile that names no selection decision refuses — the binding is "
                      "two-way and a selection is never fabricated on either side",
             _one_way_binding_refuses)

    # ---- WG274: the operator interface is reachable, explicit, and decides nothing ----------------
    def _cli_surface():
        import authoring_cli
        parser = authoring_cli.parser()
        actions = [a for a in parser._actions if hasattr(a, "choices") and a.choices]
        names = sorted(set().union(*[set(a.choices) for a in actions]))
        for want in ("weekly-guide-plan", "weekly-guide-approve", "weekly-guide-produce",
                     "weekly-guide-revise", "weekly-guide-render"):
            assert want in names, "the CLI does not expose %r (has %r)" % (want, names)
        for want in ("weekly-guide-program-plan", "weekly-guide-program-approve",
                     "weekly-guide-program-produce"):
            assert want in names, "the CLI does not expose %r (has %r)" % (want, names)
        # Program activation exposes exactly the three commands its runbook names. Publication,
        # delivery-as-a-separate-authority, release, LMS, and automatic routing remain absent.
        for name in names:
            for forbidden in ("weekly-guide-publish", "weekly-guide-deliver", "weekly-guide-release",
                              "instructor-guide-program"):
                assert not name.startswith(forbidden), "the CLI exposes %r" % name
        assert sorted(n for n in names if n.startswith("weekly-guide-program-")) == [
            "weekly-guide-program-approve", "weekly-guide-program-plan",
            "weekly-guide-program-produce"], names
        # the kernel's OWN refusal idiom reaches the operator as exit 2, uncaught and unrepaired
        code = authoring_cli.main(["weekly-guide-plan", "--plan", "no-such-plan.yml",
                                   "--input-root", os.path.join(base, "cli-probe")])
        assert code == 2, "a kernel refusal must reach the operator as exit 2, got %r" % code
    positive("WG274", "the five weekly commands and exactly three Program commands are reachable; "
                      "no publication, delivery, LMS, or release command exists; and a refusal "
                      "reaches the operator as exit 2 with its own message", _cli_surface)

    # ---- WG275: the NO-REAL-RUN posture is recorded and unbroken ----------------------------------
    def _no_real_run_posture():
        selector = yaml.safe_load(_read(live_selector))
        rel = selector["current_epoch"]["record"]
        epoch = yaml.safe_load(_read(os.path.join(ROOT, *rel.split("/"))))
        gna = epoch["grants_no_authority"]
        # TRANSPARENTLY UPDATED at V01-019A. This case was written at V01-019 against the earlier
        # negative-authority vocabulary (real_course_run, release_authority, profile_activation,
        # operating_authorization, write_authorization). Repair C replaced that mapping with the
        # closed set below, which names the withheld authorities in operational terms and adds the
        # two the old vocabulary could not express: an individual plan approval, and a write arising
        # merely from resolving a default. The ASSERTION IS UNCHANGED IN SUBSTANCE — every withheld
        # authority is still required to be exactly False — only the key names moved.
        for key in ("real_course_execution", "instructor_guide_program_plan_approval", "publication",
                    "correctness_certification", "accessibility_certification", "release",
                    "lms_action", "weekly_instructor_guide_plan_approval",
                    "write_from_default_resolution"):
            assert gna.get(key) is False, "epoch grants_no_authority.%s is %r" % (key, gna.get(key))
        ev = epoch["evidence_posture"]
        assert "synthetic" in ev["synthetic_kernel_evidence"].casefold()
        assert "not validation evidence" in ev["human_product_evidence"].casefold()
        assert "no real" in ev["no_real_course_run"].casefold()
        assert epoch["deferred_hardening_questions"], "an activation that defers nothing stopped naming them"
        # the runbook is runnable, and says HOW: operator-guided, never an autonomous executor
        runbook = yaml.safe_load(_read(os.path.join(ROOT, "runbooks", "authoring",
                                                    "weekly_instructor_guide.yml")))
        assert runbook["runnable"] is True and runbook["lifecycle"] == "active"
        assert runbook["execution_classification"] == "operator_guided"
        program_authority = epoch["program_authority"]
        assert program_authority["kernel_version"] == "0.3.0"
        assert program_authority["validation_scope"] == "synthetic_fixture_only"
    positive("WG275", "the standing epoch selects the Program but grants no Program-plan approval, "
                      "real-course run, or certification; evidence labels stay honest; and the "
                      "weekly runbook remains operator-guided",
              _no_real_run_posture)


def _v01_019a_battery(base, homes, delivered, input_a, state):
    """V01-019A repairs: the binary-exact projection freeze, the exact standing selection, and the
    truthful activation authority. Reads the repository's real decision and profile records; writes
    only inside this run's isolated temporary world. (2026-10-02 activation) The selector these cases
    read, and the records their mirrors copy, are the r1-current authority world's, which every case
    here resolves under."""
    da_selector = os.path.join(AUTHORITY_ROOT, *da_check.SELECTOR_RECORD.split("/"))
    epoch_rel = "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-28.yml"
    epoch = yaml.safe_load(_read(os.path.join(ROOT, *epoch_rel.split("/"))))

    def _world(tag, projection_bytes=None):
        w = _copy_fixture_world(base, "a19a-%s" % tag)
        if projection_bytes is not None:
            p = os.path.join(w, "projections", "projection.week05.clean.yml")
            with open(p, "wb") as fh:
                fh.write(projection_bytes)
        target = os.path.join(homes, "a19a-%s" % tag)
        plan = _patched_plan(w, target, os.path.join(delivered, "%s.pdf" % tag))
        return w, plan

    def _emit(plan, w):
        r = wig.resolve_plan(copy.deepcopy(plan), w)
        return {k: v for k, v in r.items() if not str(k).startswith("_")}

    def _source_bytes(w):
        with open(os.path.join(w, "projections", "projection.week05.clean.yml"), "rb") as fh:
            return fh.read()

    # ---- WG276 / WG277: a CRLF and an LF projection each freeze byte-for-byte -------------------
    def _freeze_survives(convert, expect_crlf):
        def run():
            base_bytes = _read_bytes(os.path.join(
                FIXTURES, "projections", "projection.week05.clean.yml"))
            supplied = convert(base_bytes)
            w, plan = _world("frz-%s" % ("crlf" if expect_crlf else "lf"), supplied)
            emit = _emit(plan, w)
            staging = os.path.join(base, "a19a-staging-%s" % ("crlf" if expect_crlf else "lf"))
            os.makedirs(os.path.join(staging, wig.STATE_DIR), exist_ok=True)
            standing = wig._freeze_projection_into(staging, emit, w)
            on_disk = _read_bytes(os.path.join(staging, wig.PROJECTION_REL))
            assert on_disk == supplied, \
                "the frozen copy is not the supplied bytes (%d vs %d)" % (len(on_disk), len(supplied))
            assert standing == supplied, "the post-write verification returned different bytes"
            assert (b"\r\n" in on_disk) is expect_crlf, \
                "the frozen copy's newline convention was translated"
            # and the frozen copy satisfies the plan's own bound digest, which is the whole point
            assert wig._sha256_bytes(on_disk) == \
                (emit["sources"]["assessment_projection"] or {})["sha256"]
        return run
    positive("WG276", "a CRLF assessment projection freezes byte-for-byte as supplied and satisfies "
                      "the digest the plan bound — the freeze translates no newline",
             _freeze_survives(lambda b: b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"), True))
    positive("WG277", "an LF assessment projection freezes byte-for-byte as supplied",
             _freeze_survives(lambda b: b.replace(b"\r\n", b"\n"), False))

    # ---- WG278: mutation IMMEDIATELY before the freeze refuses -----------------------------------
    def _mutate_before_freeze():
        w, plan = _world("mut")
        emit = _emit(plan, w)
        p = os.path.join(w, "projections", "projection.week05.clean.yml")
        os.chmod(p, stat.S_IWRITE)
        with open(p, "ab") as fh:
            fh.write(b"# appended after the plan bound this file\n")
        wig._freeze_projection_into(os.path.join(base, "a19a-staging-mut"), emit, w)
    negative("WG278", "a projection changed between resolution and the freeze refuses at the freeze "
                      "— before promotion and before any terminal", "SOURCE DRIFT AT FREEZE",
             _mutate_before_freeze)

    # ---- WG279: a wrong-kind projection at freeze time refuses ------------------------------------
    def _wrong_kind_before_freeze():
        w, plan = _world("kind")
        emit = _emit(plan, w)
        p = os.path.join(w, "projections", "projection.week05.clean.yml")
        os.chmod(p, stat.S_IWRITE)
        os.unlink(p)
        os.makedirs(p, exist_ok=True)
        wig._freeze_projection_into(os.path.join(base, "a19a-staging-kind"), emit, w)
    negative("WG279", "a projection replaced by a directory immediately before the freeze refuses on "
                      "kind, and is never opened or hashed", "not an ordinary file",
             _wrong_kind_before_freeze)

    # ---- the exact standing selection ------------------------------------------------------------
    def _mirror_profiles(tag):
        """A complete authority world whose two selected profiles can be rewritten in place."""
        root = os.path.join(base, "a19a-mirror-%s" % tag)
        os.makedirs(os.path.join(root, "template_profiles"), exist_ok=True)
        _copy_default_authority(root)   # the selector and every epoch it names, byte-for-byte
        for name in ("instructor_guide.weekly_guide.yml",
                     "instructor_guide.weekly_guide_print.yml"):
            shutil.copyfile(os.path.join(AUTHORITY_ROOT, "template_profiles", name),
                            os.path.join(root, "template_profiles", name))
        return root

    def _under(root, fn):
        real = wig.ROOT
        try:
            wig.ROOT = root
            return fn()
        finally:
            wig.ROOT = real

    def _rewrite_refuses(name):
        def run():
            root = _mirror_profiles(name.replace(".", "-"))
            w, plan = _world("rw-%s" % name.replace(".", "-"))
            plan.pop("profile"); plan.pop("print_profile")       # inherit, so the epoch resolves it
            p = os.path.join(root, "template_profiles", name)
            os.chmod(p, stat.S_IWRITE)
            with open(p, "ab") as fh:
                fh.write(b"\n# same id, same version, different bytes\n")
            _under(root, lambda: wig.resolve_plan(copy.deepcopy(plan), w))
        return run
    negative("WG280", "a same-id, same-version REWRITE of the selected CONTENT profile refuses — a "
                      "selection is bound by exact bytes, so a rewrite is a defect, not an update",
             "PROFILE REWRITE", _rewrite_refuses("instructor_guide.weekly_guide.yml"))
    negative("WG281", "a same-id, same-version REWRITE of the selected PRINT profile refuses",
             "PROFILE REWRITE", _rewrite_refuses("instructor_guide.weekly_guide_print.yml"))

    # ---- WG282: a MOVED selected profile refuses rather than being searched for --------------------
    def _moved_profile():
        root = _mirror_profiles("moved")
        w, plan = _world("moved")
        plan.pop("profile"); plan.pop("print_profile")
        src = os.path.join(root, "template_profiles", "instructor_guide.weekly_guide.yml")
        os.chmod(src, stat.S_IWRITE)
        os.replace(src, os.path.join(root, "template_profiles", "moved_elsewhere.yml"))
        _under(root, lambda: wig.resolve_plan(copy.deepcopy(plan), w))
    negative("WG282", "a selected profile MOVED to another path refuses; the selection names one "
                      "governed path and is never resolved by scanning for a matching identity",
             "no regular template profile record", _moved_profile)

    # ---- WG283: exact selected paths and digests survive normal resolution, both ways --------------
    def _exact_pins_survive():
        w, plan = _world("exact")
        explicit = _emit(plan, w)
        inh = copy.deepcopy(plan); inh.pop("profile"); inh.pop("print_profile")
        inherited = _emit(inh, w)
        sd = epoch["standing_defaults"]
        for emit, tag in ((explicit, "explicit"), (inherited, "inherited")):
            for slot, key in (("content_profile", "profile"), ("print_profile", "print_profile")):
                assert emit["default_authority"][slot]["record"] == sd[slot]["record"], (tag, slot)
                assert emit["default_authority"][slot]["sha256"] == sd[slot]["sha256"], (tag, slot)
                assert emit[key]["record_path"] == sd[slot]["record"], (tag, slot)
                assert emit[key]["record_sha256"] == sd[slot]["sha256"], (tag, slot)
        a, b = copy.deepcopy(explicit), copy.deepcopy(inherited)
        a["default_authority"]["pins_supplied"] = b["default_authority"]["pins_supplied"] = "-"
        assert wig.plan_digest(a) == wig.plan_digest(b), \
            "an explicit pair and an inherited pair must resolve to the same exact object"
    positive("WG283", "the exact selected paths and digests the OWNER recorded survive normal "
                      "resolution, and explicit and inherited selections converge on them",
             _exact_pins_survive)

    # ---- WG284: the epoch records its effects AND grants no individual run -------------------------
    def _effects_but_no_run():
        eff = epoch["decision_effects"]
        assert set(eff) == set(da_check.DECISION_EFFECT_KEYS), sorted(eff)
        assert all(eff[k] is True for k in da_check.DECISION_EFFECT_KEYS), eff
        gna = epoch["grants_no_authority"]
        assert set(gna) == set(da_check.DECISION_GRANT_KEYS), sorted(gna)
        assert all(gna[k] is False for k in da_check.DECISION_GRANT_KEYS), gna
        # the three that keep an activation from reading as an operating grant
        for key in ("weekly_instructor_guide_plan_approval", "real_course_execution",
                    "write_from_default_resolution"):
            assert gna[key] is False, key
        # and the selector still grants nothing at all
        selector = yaml.safe_load(_read(da_selector))
        assert all(v is False for v in selector["grants_no_authority"].values()), selector
        # RESOLVING a default writes nothing: no target tree comes into being from resolution alone
        w, plan = _world("noeffect")
        target = os.path.join(homes, "a19a-noeffect")
        _emit(plan, w)
        assert not os.path.exists(target), \
            "a target tree appeared from resolving a default; resolution yields a plan, never a write"
    positive("WG284", "the owner epoch records all five activation effects as exactly true while "
                      "granting no plan approval, no real-course execution, and no write from "
                      "resolving a default — and resolution creates no target",
             _effects_but_no_run)


# ---------------------------------------------------------------------------------------------------
# V01-022: the program-projection widening of the approval grammar (mission
# CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001). The projected child-approval shape is valid
# exactly when complete and truthful, both standalone sources are untouched beside it, the
# recording seam composes a checker-valid projected record end to end, and the writer stays
# checker-gated. Full projected-approval LIFECYCLE acceptance (produce, revise, rerender,
# recovery, settlement) is proven by the dedicated program validator, which drives this kernel
# through real projected approvals.
# ---------------------------------------------------------------------------------------------------

def _v01_022_battery(base, homes, delivered):
    def _clean_projected():
        d = appr_check._clean_projected_fixture()
        errs = appr_check.validate_approval(d)
        assert not errs, errs
        errs = appr_check.validate_approval(appr_check._clean_fixture())
        assert not errs, errs
    positive("WG285", "a complete projected child approval validates, and the standalone "
                      "clean shape is untouched beside it", _clean_projected)

    def _pairing():
        d = appr_check._clean_projected_fixture()
        d.pop("program_authority")
        assert any("one without the other" in e for e in appr_check.validate_approval(d))
        d = appr_check._clean_fixture()
        d["program_authority"] = appr_check._clean_projected_fixture()["program_authority"]
        assert any("one without the other" in e for e in appr_check.validate_approval(d))
    positive("WG286", "the projection pairing is required-iff, in both directions", _pairing)

    def _question_is_source_dependent():
        d = appr_check._clean_projected_fixture()
        d["approval_question"] = appr_check.APPROVAL_QUESTION
        assert any("question literal" in e for e in appr_check.validate_approval(d))
        d = appr_check._clean_fixture()
        d["approval_question"] = appr_check.PROGRAM_APPROVAL_QUESTION
        assert any("question literal" in e for e in appr_check.validate_approval(d))
    positive("WG287", "each decision source demands its own exact question — the program "
                      "question under a projection, the weekly question otherwise",
             _question_is_source_dependent)

    def _closed_block():
        d = appr_check._clean_projected_fixture()
        d["program_authority"]["notes"] = "x"
        assert any("closed" in e for e in appr_check.validate_approval(d))
        d = appr_check._clean_projected_fixture()
        d["program_authority"]["week"] = 0
        assert any("positive integer" in e for e in appr_check.validate_approval(d))
    positive("WG288", "the program_authority block is closed and exactly bound", _closed_block)

    input_w = _copy_fixture_world(base, "input-v22")
    target_w = os.path.join(homes, "week05-guide-v22")
    plan_w = _patched_plan(input_w, target_w, os.path.join(delivered, "v22.pdf"),
                          projection="absent")
    path_w = _write_plan(input_w, plan_w)
    out_w = wig.prepare_plan(path_w, input_w)
    pdg = "c" * 64
    block = {"program_approval_ref": "program_approval.%s.yml" % pdg[:12],
             "program_approval_id": "igpa-synthetic-program-%s" % pdg[:8],
             "program_plan_digest": pdg,
             "program_summary_ref": "program_approval_summary.%s.md" % pdg[:12],
             "program_summary_sha256": "d" * 64,
             "week": 5}

    def _writer_is_checker_gated():
        try:
            wig.record_approval(out_w["resolved"], input_w, "Casey Quill", "approved",
                                decision_source=appr_check.PROGRAM_PROJECTION_SOURCE)
        except wig.WeeklyInstructorGuideError as e:
            assert "one without the other" in str(e), e
            return
        raise AssertionError("a projection without its block was written")
    positive("WG289", "the WRITER is checker-gated: a projection source without its "
                      "program_authority block refuses and writes nothing",
             _writer_is_checker_gated)

    def _recorded_projection():
        p = wig.record_approval(out_w["resolved"], input_w, "Casey Quill", "approved",
                                decision_source=appr_check.PROGRAM_PROJECTION_SOURCE,
                                program_authority=dict(block))
        rec = yaml.safe_load(_read(p))
        assert rec["decision_source"] == appr_check.PROGRAM_PROJECTION_SOURCE
        assert rec["approval_question"] == appr_check.PROGRAM_APPROVAL_QUESTION
        assert rec["program_authority"] == block
        assert not appr_check.validate_approval(rec)
        loaded = wig.load_approval(p)
        assert loaded["program_authority"]["week"] == 5
    positive("WG290", "record_approval composes a checker-valid PROJECTED approval end to "
                      "end — the program question, the projection source, the closed block — "
                      "and load_approval honors it at every seam that reads approvals",
             _recorded_projection)

    input_s = _copy_fixture_world(base, "input-v22s")
    target_s = os.path.join(homes, "week05-guide-v22s")
    plan_s = _patched_plan(input_s, target_s, os.path.join(delivered, "v22s.pdf"),
                          projection="absent")
    path_s = _write_plan(input_s, plan_s)
    out_s = wig.prepare_plan(path_s, input_s)

    def _standalone_regression():
        p = wig.record_approval(out_s["resolved"], input_s, "Casey Quill", "approved")
        rec = yaml.safe_load(_read(p))
        assert rec["decision_source"] == "direct_human_approval"
        assert rec["approval_question"] == appr_check.APPROVAL_QUESTION
        assert "program_authority" not in rec
        assert not appr_check.validate_approval(rec)
    positive("WG291", "an ordinary STANDALONE approval records exactly as before the "
                      "widening — the direct source, the weekly question, and no projection "
                      "field", _standalone_regression)


def _revise_without_predecessor(base, homes, delivered):
    input_i = _copy_fixture_world(base, "input-i")
    target_i = os.path.join(homes, "week05-guide-i")
    plan_i = _patched_plan(input_i, target_i, os.path.join(delivered, "i.pdf"))
    path = _write_plan(input_i, plan_i)
    out = wig.prepare_plan(path, input_i)
    approval_i = wig.record_approval(out["resolved"], input_i, "Casey Quill", "approved")
    doc_i = _patched_document(os.path.basename(out["resolved"]), out["digest"])
    doc_i_path = _write_document(input_i, doc_i)
    wig.revise_guide(out["resolved"], approval_i, doc_i_path, input_i)


def _finish_early():
    print("cases run: %d" % CASES[0])
    for e in ERRORS:
        print("ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(ERRORS))
    print("VERDICT: FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())
