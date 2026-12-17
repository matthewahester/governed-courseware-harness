#!/usr/bin/env python3
"""validate_v3_course_draft_offering_route — the ordinary Course Draft path from a saved syllabus reading.

Evidence, not certification. Exit 0 = clean; prints RESULT: N ERROR. Mission CURR-SYLLABUS-TO-PLAN-V01-001 (2026-09-26)
built the path as an inactive candidate: an ordinary course offering interpretation record (grammar 0.2.0), starting
configurations chosen per course (starting_configurations/), a deterministic derivation of one complete Course Draft
plan request, a plan field `offering_binding` that the kernel re-derives at resolution, production, revision and
rerender, and an approval summary that says where each value came from. Since 2026-09-27
(CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001) the committed repository carries Matt Hester's owner activation of
the route (decisions/authoring/course_draft_offering_route_activation.yml), and the gate reads an owner activation
FIRST and never falls through. Every world below is a disposable byte copy of the checkout, so each one states which
authority it carries; plant() removes every route authority a copy holds, the committed owner activation included,
before it plants the ones that world asks for:

  * the GATE world: no route authority at all (the committed owner activation removed from the copy);
  * the ACTIVATION world: a TEST owner activation of the route, written in the proposal's closed grammar for a
    synthetic test identity, in that copy only and in place of the committed record - never an activation of anything
    real;
  * the SYNTHETIC world: the synthetic evaluation authority copied from its committed fixture source, in that copy
    only, and no owner activation;
  * the INVALID-OWNER world: a malformed owner activation beside a valid synthetic evaluation authority;
  * the E2E mirror: the Course Draft validator's repository mirror and CLI/world helpers (imported, not copied), with
    the same TEST owner activation planted in the mirror only, in place of the committed record. The produce seam has
    no root parameter, so production, revision and rerender run from the mirror's own root. The committed lab
    activation stands in every copy, so the lab-led and mixed configurations resolve their labs under it;
  * the ACTUAL-ACTIVATION mirror (SP36, SP37): a separate byte copy that KEEPS the committed owner activation. It is
    verified byte-equal to the checkout, every file it carries, when it is built and again after the cases that use
    it, and it holds no synthetic evaluation authority. Production and rerender under the actual record run there
    only; at the actual root (SP35) the proof only reads.

All content is synthetic (examples/course_offering_interpretation_fixtures/route/ and, for P4 and P5, the lab fixtures'
own syllabi and bundles). The real tracked tree is hashed before and after (SP20).

CURR-HARNESS-V1-UX-POLISH-001 (2026-12-15) added SP39: a bound summary gives the left-out requirements that read the same
one line with their count, and a summary written before, with one line for each, is recognized and never rewritten.

CURR-STUDIO-SYLLABUS-START-V01-001 (2026-10-25) added SP38: grammar 0.3.0 through the route, in the ACTIVATION world. A
third-edition record's undisposed proposals block the complete derivation by name, and offering-plan-request's --json
refusal carries the same blockers as structured codes and writes nothing; its revision 2, which disposes of them,
derives a plan bound to the converted text, which the real CLI writes and the kernel resolves through its plan binding.

CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001, Phase B (2026-09-27), wrote the owner activation and adapted the
proof to it: SP01 now finds exactly the owner activation in the committed repository, and SP35-SP37 prove the ACTUAL
record (its corroboration at the actual root, P1, P4 and P5 end to end under it, and its degraded, edited and withdrawn
forms refused). Every other case keeps the world it had.

CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001 (2026-09-27) added SP33 and SP34 and tightened SP32's symlink form
after V01-003 found that the locked rerender followed a file symlink at the approved plan's name and accepted a
byte-identical copy outside the input root. The kernel now establishes the plan's permitted path (_approved_plan_path)
before it opens the plan, for bound and unbound plans alike; the cases watch the links and their targets for opens of
any mode.

CURR-SYLLABUS-TO-PLAN-V01-003 (2026-09-26) added SP29-SP32 after a second review found that the rerender preflight
opened the plan its approval named before checking that reference, and let a malformed bound plan fall through to the
lock. The observer below also records every open, of ANY mode, of the paths a case watches, so a content read is seen.

CURR-SYLLABUS-TO-PLAN-V01-002 (2026-09-26) added SP21-SP28 after an independent review found that a bound plan's
rerender took its approval lock before refusing drift, and that SP09 and SP10 covered only part of the drift the
binding promises. Those cases run the real CLI entry point (authoring_cli.main) under an OBSERVER: a test-local harness
in each disposable world that installs a Python audit hook and records every filesystem mutation the run ATTEMPTS (a
write-mode open, the lock file's exclusive create included; mkdir, attempted even when the folder exists; remove,
rename, replace, rmtree, copy, chmod; any subprocess). A refusal must attempt none. The harness adds nothing to the
kernel or the CLI; for SP26 it also appends to one file after the run's checks made before its lock and before the lock
is acquired.

COVERAGE:
  SP01  the committed surface: Matt Hester's owner activation stands at its fixed path and validates as an owner
        activation (never as synthetic evaluation), and no synthetic evaluation authority stands; the proposal validates
        and stays proposed; the synthetic source validates only as synthetic evaluation; the five starting
        configurations validate; the kernel never names the synthetic source; no CLI flag or kernel/derivation
        parameter relabels work as synthetic; the gate reads no environment variable
  SP02  with NO route authority an ordinary record refuses before anything is derived or written: the complete
        derivation, the partial fragment derivation, the real CLI's offering-plan-request, and draft-plan of a bound
        request, each writing nothing into the input root
  SP03  a test owner activation admits an ordinary record (ordinary_activation, bound by path and raw digest); a
        machine decider, a self-recorded decision, a changed proposal digest, a flipped flag, an unknown key refuse; an
        invalid owner record never falls through; would-be synthetic environment switches relabel nothing
  SP04  the synthetic evaluation authority admits only a synthetic_fixture record of its exact committed syllabi and
        labels, never an ordinary record, never another syllabus; and the partial derivations of the committed
        synthetic-fixture records are byte-identical whatever authority stands
  SP05  starting configurations: P1-P5 validate; every forbidden setting refuses; an edited configuration refuses at
        the record check and at plan resolution; a substituted or relocated configuration refuses; restoring the exact
        bytes restores both
  SP06  one complete plan request per configuration P1-P5: it passes the plan checker, resolves under the kernel with
        its production scope accepted, is byte-identical on rerun, carries no private value, and a private dependency
        blocks by name
  SP07  blocked results name what is open: no configuration decision, an open blocker question, an unsettled gap, a
        lab with no run fields, a lab under a notes-only configuration, a lab-led unit with no lab, hybrid delivery
        without its adjustment (and the recorded adjustment then derives and resolves), and a kernel refusal
  SP08  the binding at RESOLUTION: an edited record, configuration, syllabus, record-backed plan field or resolver
        block, and an edited or withdrawn route authority each refuse draft-plan resolution; the exact bytes restore it
  SP09  the binding at PRODUCTION and REVISION through the real CLI: an edited record refuses draft-produce and
        draft-revise before any write (no target, no history event; the draft unchanged); the exact bytes restore both
  SP10  the binding at RERENDER: an edited record, configuration or syllabus, and a withdrawn authority, refuse
        draft-render before its attempt (no history event, the preview unchanged); the exact bytes restore it
  SP11  plans WITHOUT the binding resolve and summarize as before (no binding key, the ordinary summary with its
        original wording), the historical epoch re-resolves to its frozen digest, and a malformed binding refuses
  SP12  the bound summaries (P1, P2, P4, P5): where each value came from, in plain words with short syllabus quotes; the
        open questions and the accepted gaps instead of "carries no such material"; P2's exactly-three-visuals line;
        exactly one question; no machine vocabulary (the separation scan and the Course Draft proof's token lists)
  SP13  P1 (notes only) END TO END through the real CLI: offering-check, offering-plan-request (immutable, recognized
        on rerun), draft-plan, draft-approve, draft-produce, draft-render
  SP14  P4 (lab-led) end to end on the lab fixtures' lab-led bundle, labs under the committed lab activation
  SP15  P5 (notes with a companion lab) end to end on the lab fixtures' mixed bundle
  SP16  the two commands' refusals: a blocked derivation writes nothing and names what is open; a record with findings
        exits 1 and names them; a different request under an existing plan id refuses rather than overwrite
  SP17  registration: every direct dependency (by AST) of this proof, the offering module and checker, and the
        configuration checker, and every record this proof reads, obliges it in the suite's GOVERNANCE_OBLIGATIONS
        under the suite's own path rule; every obliged key is rostered
  SP21  the drift matrix, one drift kind per case, each in a fresh world walked through draft-plan, draft-approve,
  -SP24 draft-produce, draft-revise and draft-render: the offering record's bytes (SP21), the chosen configuration's
        bytes (SP22), the bound syllabus's bytes (SP23), and one record-backed plan field (SP24; the request at
        resolution, the approved resolved plan after it) each refuse at resolution, production, revision and rerender
        for the expected reason and by the expected check (the offering binding; for the syllabus at resolution,
        production and revision the kernel's own syllabus binding, which reads the same bytes first), attempting no
        filesystem mutation and leaving the input root, the whole draft (its _state and _site included), this
        approval's history and the history folder byte-identical; restoring the exact bytes restores each operation,
        which the observer then sees write (and, past resolution, take its lock)
  SP25  the offering comparison itself: an approval recorded through draft-approve for a resolved plan whose one
        record-backed field disagrees with its saved reading (so approval, summary, bundle and plan agree) is refused at
        draft-produce by the comparison, not by any plan-digest check, attempting no write
  SP26  the locked re-measurement stays the authority: a record change landing after every check made before the lock
        (the rerender preflight included) and before the lock is acquired is refused UNDER the lock at production,
        revision and rerender, with only the lock's own take, write and release observed; the exact bytes restore each
  SP27  the gate at the same four seams, observed as SP21-SP24 are: the route's owner activation withdrawn (the E2E
        mirror's test activation, restored byte for byte) refuses resolution, production, revision and rerender,
        attempting no write; restoring it restores each operation
  SP28  lock ownership stands for a bound plan: while a dead run's lock stands, a bound rerender without drift still
        meets the contention refusal (only the lock's exclusive create attempted; the lock left byte for byte), one
        with record drift is refused by the preflight before the lock is tried (no attempt), and removing the dead
        lock, the one documented manual step, restores the rerender
  SP29  (V01-003, R2) MALFORMED record-backed fields, observed as SP21-SP24 are, in the request at resolution and the
  -SP31 approved resolved plan after it: course_intent written as null (SP29), audience removed (SP30), and unit 2's
        exception written as a bare string (SP31). Each refuses at the four seams attempting no write - by the
        offering comparison at resolution, by the plan checker at production and revision, and by the plan checker
        in the rerender preflight, before the lock - and the exact bytes restore each operation
  SP32  (V01-003, R1; its symlink form tightened on 2026-09-27) a rerender never opens a plan reference that is not the
        approved one: absolute, forward-slash, traversing, drive-relative, rooted and extended-length references to
        canaries outside the input root, an unapproved sibling plan, a junction inside the reference, the approval path
        through a junction, and a file symlink at the approved name are each refused; the observer, watching them for
        opens of any mode, sees none at all (the symlink is refused by the plan-path check under the lock, before
        anything behind it is opened); restored, the approved plan's read is seen
  SP33  (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001) the locked rerender opens the approved plan only at its
        permitted path, for a BOUND plan (a produced P1 draft): a file symlink at the approved name to a byte-identical
        copy outside the input root, to the approved plan itself moved aside inside it, and to a non-plan canary; the
        approval path through a directory junction and through a directory symlink to a complete packet copy outside;
        and the live and frozen approvals both naming a traversing reference, and a junction reference, that end in the
        approved name. Each is refused under the lock by the expected check for its stated reason, with no watched link
        or target opened before or after the lock, only the lock's own mutations, and the input root, the draft and the
        history byte for byte once the form is undone; the helper's resolve layer is also called directly, with its link
        test blinded in-process; restored, the regular-file rerender runs and the approved plan's read is seen
  SP34  the same forms and the same observations for an UNBOUND plan (the Course Draft proof's standard world, whose
        plan carries no offering_binding)
  SP35  (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001) the ACTUAL owner activation corroborates at the actual
        root, which the case only reads: the record holds no carriage return, validates, records Matt Hester's ratified
        in-session decision of 2026-09-27 written down by the mission's interface (never by him), and binds the
        committed proposal by path and raw digest; the gate's own read returns it at its raw digest and the route
        capability is the proposal's; the complete derivations of P1, P4 and P5 are admitted under it and their plans
        resolve bound to it; a synthetic_fixture record is still refused there, because the owner activation never
        admits one; and the real CLI's offering-check at the actual root, with would-be switches set, admits the P1
        record under the actual record and writes nothing
  SP36  (activation) P1, P4 and P5 END TO END under the ACTUAL owner activation, in the actual-activation mirror, on
        wholly synthetic inputs: offering-check; offering-plan-request, recognized unchanged on rerun and equal to the
        request derived read-only at the actual root; draft-plan, whose plan binds the actual record and the proposal
        by path and raw digest and re-resolves identically at the actual root; the summary's one question; draft-approve;
        draft-produce, a recognized second produce, and a governed rerender; the shapes on disk; no attempt history under
        the actual root; and the mirror still byte-equal to the checkout afterwards
  SP37  (activation) the owner-drift, withdrawal and no-fall-through checks under the ACTUAL record: in a gate-world
        copy beside a valid synthetic evaluation authority, the actual bytes at the fixed path admit an ordinary record,
        and copies of the actual record degraded ten ways (a machine decider, a self-recorded decision, another decision
        source, a changed proposal digest, a flipped flag, an unknown key, a missing key, a date before the proposal,
        unreadable YAML, an empty file) refuse an ordinary and a synthetic_fixture record alike; and in the
        actual-activation mirror the committed record edited by one comment, or withdrawn, refuses a bound P1 plan's
        resolution, production and rerender with no history event, the input root and the draft unchanged, while the
        exact bytes restore each operation
  SP20  zero writes: the repository tree digest and git status are unchanged
"""
import ast
import contextlib
import copy
import functools
import io
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True

import yaml  # noqa: E402

import _course_draft as cd  # noqa: E402
import _course_offering_interpretation as coi  # noqa: E402
import _scratch as scratch  # noqa: E402
import _validator_runtime as rt  # noqa: E402
import authoring_cli  # noqa: E402  (the command surface, inspected)
import check_course_draft_plan_structure as plan_check  # noqa: E402
import check_course_draft_public_separation as sep_check  # noqa: E402
import check_course_draft_starting_configuration as cfg_check  # noqa: E402
import check_course_offering_interpretation as coi_check  # noqa: E402
import validate_v3_course_draft as vcd  # noqa: E402  (the mirror harness and world helpers, imported)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ROUTE_REL = "examples/course_offering_interpretation_fixtures/route"
ROUTE = os.path.join(ROOT, *ROUTE_REL.split("/"))
LAB_FIX = os.path.join(ROOT, "examples", "course_draft_lab_fixtures")
HISTORICAL = os.path.join(ROOT, "examples", "course_draft_fixtures", "historical_epoch")
HISTORICAL_PLAN = "plan.resolved.ada22af7f08e.yml"
APPROVER = "Casey Human Owner"
KEYS = {"P1": "syn-4101", "P2": "syn-4102", "P3": "syn-4103", "P4": "syn-1250", "P5": "syn-3350"}
LAB_SHAPES = {"syn-1250": "lab_led", "syn-3350": "mixed"}
PROOF_KEY = "course_draft_offering_route"
CONFIG_CHECK_KEY = "course_draft_starting_configuration"
# the Course Draft proof's machine-vocabulary lists (CD03 and CD51), reused here for bound summaries
SUMMARY_TOKENS = ("template_profile:", "control_profile:", "contract:", "runbook:", "check:", "stats_visual_intensive",
                  "hybrid_studio_supported", "sha256", "digest", "kernel", "ledger", "receipt", "schema_type",
                  "record_sha256", "plan_digest", "starting_configuration:", "coi-", "cdo-", "0.1.0", "0.2.0", "0.6.0",
                  "grant")
WOULD_BE_SWITCHES = {"CURRICULUM_AGENT_V3_SYNTHETIC": "1", "COURSE_DRAFT_SYNTHETIC": "1",
                     "OFFERING_ROUTE_AUTHORITY": "synthetic_evaluation", "SYNTHETIC_EVALUATION": "1",
                     "CURRICULUM_AGENT_V3_ACTIVATION": "ordinary_activation"}
UNBOUND_SUMMARY_LINE = "this plan carries no such material"

ERRORS = []
COUNT = [0]
_cases = rt.PrintingCases(COUNT, ERRORS, detail_excerpt=900)
_STATE = {}
_load_yaml = rt.load_yaml
_write_yaml = vcd._write_yaml
_sha = rt.sha256_file
_tree_digest = functools.partial(rt.tree_digest, unreadable=rt.RAISE)
_full_digest = functools.partial(rt.tree_digest, skip_dirs=(), unreadable=rt.RAISE)  # every file, _state and _site too


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


def _dump(data):
    buffer = io.StringIO()
    yaml.safe_dump(data, buffer, sort_keys=False, allow_unicode=True)
    return buffer.getvalue()


# =====================================================================================================
# worlds: disposable repository copies, each stating its authority
# =====================================================================================================
def _scratch_dir(prefix):
    path = str(scratch.new_scratch_dir(prefix=prefix))
    _STATE.setdefault("works", []).append(path)
    return path


def owner_record(repo, **changes):
    """A TEST owner activation in the proposal's closed grammar, for a synthetic identity. Never a real activation."""
    record = {"schema_type": coi.ROUTE_AUTHORITY_SCHEMA, "authority_id": "cdo-activation-validation-test",
              "authority_kind": "ordinary_activation", "status": "ratified", "decision_maker": APPROVER,
              "recorded_by": "validation recording interface (disposable world)",
              "decision_source": "explicit_decision_in_session", "activated_on": "2099-01-01",
              "capability": {"record": coi.ROUTE_PROPOSAL_PATH,
                             "sha256": _sha(os.path.join(repo, *coi.ROUTE_PROPOSAL_PATH.split("/")))},
              "grants_no_authority": {k: False for k in coi.ROUTE_NO_AUTHORITY_KEYS},
              "meaning": "a disposable validation-world activation shape; not an activation of anything real"}
    record.update(changes)
    return record


def set_authority(repo, kind, record):
    path = os.path.join(repo, *coi.ROUTE_AUTHORITY_PATHS[kind].split("/"))
    if record is None:
        if os.path.exists(path):
            os.unlink(path)
    elif isinstance(record, bytes):
        with open(path, "wb") as fh:
            fh.write(record)
    else:
        _write_yaml(path, record)


def plant(repo, owner=None, synthetic=False):
    """Remove every route authority from a copy (the committed owner activation included), then plant exactly the ones
    asked for. The gate reads an owner activation first, so a world that kept the committed record would silently turn
    every inactive and synthetic-evaluation case into an ordinary one."""
    for kind in coi.ROUTE_AUTHORITY_PATHS:
        set_authority(repo, kind, None)
        expect(not os.path.exists(os.path.join(repo, *coi.ROUTE_AUTHORITY_PATHS[kind].split("/"))),
               "a route %s record survived its removal in %s" % (kind, repo))
    if owner is not None:
        set_authority(repo, "ordinary_activation", owner_record(repo) if owner == "valid" else owner)
    if synthetic:
        shutil.copyfile(os.path.join(ROOT, *coi.ROUTE_SYNTHETIC_SOURCE.split("/")),
                        os.path.join(repo, *coi.ROUTE_AUTHORITY_PATHS["synthetic_evaluation"].split("/")))


def world(tag, owner=None, synthetic=False):
    key = "world-" + tag
    if key not in _STATE:
        repo = os.path.join(_scratch_dir("sp-%s-" % tag), "repo")
        shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns(*vcd.MIRROR_IGNORES))
        rt.force_writable(repo)
        rt.precompile_into_cache(repo)  # B3: compiled into the bytecode cache folder, never the mirror
        plant(repo, owner, synthetic)
        _STATE[key] = repo
    return _STATE[key]


def gate_world():
    return world("gate")


def act_world():
    return world("act", owner="valid")


def e2e_mirror():
    """The Course Draft validator's shared mirror, with the TEST owner activation planted in the mirror only, in place
    of the committed record (production under the ACTUAL record runs in activation_mirror, below)."""
    mirror = vcd.mirror_root()
    if not _STATE.get("mirror-planted"):
        plant(mirror, owner="valid")
        _STATE["mirror-planted"] = True
    return mirror


def world_cli(repo, args, cwd, env=None, timeout=900):
    full = dict(os.environ)
    full.update(env or {})
    return subprocess.run([sys.executable, "-B", os.path.join(repo, "scripts", "authoring_cli.py")] + list(args),
                          capture_output=True, text=True, cwd=cwd, env=full, timeout=timeout)


def e2e_cli(args, timeout=900):
    e2e_mirror()
    return vcd.mirror_cli(args, timeout=timeout)


# =====================================================================================================
# input roots: a record, its syllabus and its run choices, copied at the record's own relative paths
# =====================================================================================================
def record_rel(key):
    return "%s/records/%s.r1.yml" % (ROUTE_REL, key)


def committed_record(key):
    return _load_yaml(os.path.join(ROOT, *record_rel(key).split("/")))


def inputs(key, tag, record_mutate=None, choices_mutate=None, syllabus_append=None, scope=None):
    """A disposable input root holding one route record (committed bytes, or a mutated copy), the syllabus it binds at
    the same relative path, and run choices with this world's own target."""
    work = _scratch_dir("sp-in-%s-" % tag)
    inroot = os.path.join(work, "inputs")
    record = committed_record(key)
    syllabus = record["sources"]["syllabus"]["path"]
    dest = os.path.join(inroot, *syllabus.split("/"))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copyfile(os.path.join(ROOT, *syllabus.split("/")), dest)
    mutated = record_mutate is not None or syllabus_append is not None or scope is not None
    if syllabus_append is not None:
        with open(dest, "ab") as fh:
            fh.write(syllabus_append.encode("utf-8"))
        record["sources"]["syllabus"]["sha256"] = _sha(dest)
    if scope is not None:
        record["scope"] = scope
    if record_mutate is not None:
        record = record_mutate(record) or record
    rec_dest = os.path.join(inroot, *record_rel(key).split("/"))
    os.makedirs(os.path.dirname(rec_dest), exist_ok=True)
    if mutated:
        _write_yaml(rec_dest, record)
    else:
        shutil.copyfile(os.path.join(ROOT, *record_rel(key).split("/")), rec_dest)
    choices = _load_yaml(os.path.join(ROUTE, "run_choices", "%s.yml" % key))
    target = os.path.join(work, "out", "draft").replace("\\", "/")
    choices["target_root"] = target
    if choices_mutate is not None:
        choices = choices_mutate(choices) or choices
    _write_yaml(os.path.join(inroot, "run_choices.yml"), choices)
    return {"work": work, "input_root": inroot, "record": record_rel(key), "choices": choices, "target": target,
            "key": key, "record_path": rec_dest, "syllabus_path": dest}


def derive(repo, w, **kw):
    return coi.derive_course_draft_plan(w["record"], input_root=w["input_root"], repo_root=repo,
                                        run_choices=kw.get("choices", w["choices"]))


def refuses(fn, needles, label):
    try:
        fn()
    except (coi.InterpretationError, cd.art.AuthoringRuntimeError) as exc:
        text = " ".join(str(exc).split())
        if not any(n in text for n in needles):
            raise AssertionError("%s refused, but not for %r: %s" % (label, needles, text[:500]))
        return text
    raise AssertionError("%s was NOT refused" % label)


def request_into(repo, w, name="plan.yml"):
    """Derive the request in a world and write it into the input root; returns the request."""
    result = derive(repo, w)
    expect(result["status"] == "derived", "%s did not derive: %s" % (w["key"], result["blockers"][:3]))
    _write_yaml(os.path.join(w["input_root"], name), result["request"])
    return result["request"]


def resolve(repo, w, plan):
    return cd.resolve_plan(plan, w["input_root"], root=repo)


@contextlib.contextmanager
def edited(path, fn):
    """Edit one file for the duration of a block, then restore its exact bytes and assert the restore."""
    with open(path, "rb") as fh:
        original = fh.read()
    try:
        fn(path, original)
        yield
    finally:
        with open(path, "wb") as fh:
            fh.write(original)
        with open(path, "rb") as fh:
            expect(fh.read() == original, "the exact bytes of %s were not restored" % path)


def append_comment(path, original):
    with open(path, "wb") as fh:
        fh.write(original + b"# an edit after the plan was resolved\n")


def withdraw(path, original):
    os.unlink(path)


# =====================================================================================================
# SP01 - the committed surface
# =====================================================================================================
def sp01():
    # since 2026-09-27 the committed repository holds exactly one route authority: Matt Hester's owner activation
    expect(not os.path.exists(os.path.join(ROOT, *coi.ROUTE_AUTHORITY_PATHS["synthetic_evaluation"].split("/"))),
           "a route synthetic_evaluation record stands in the committed repository")
    owner_path = os.path.join(ROOT, *coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"].split("/"))
    expect(os.path.isfile(owner_path), "no owner activation of the route stands in the committed repository")
    owner = coi.load_record(owner_path)
    problems = coi.validate_route_authority(owner, root=ROOT, expected_kind="ordinary_activation")
    expect(not problems, "the committed owner activation does not validate: %s" % problems[:3])
    expect(coi.validate_route_authority(owner, root=ROOT, expected_kind="synthetic_evaluation"),
           "the committed owner activation validates as synthetic evaluation")
    proposal = coi.load_record(os.path.join(ROOT, *coi.ROUTE_PROPOSAL_PATH.split("/")))
    expect(not coi.validate_route_proposal(proposal), "the proposal: %s" % coi.validate_route_proposal(proposal)[:3])
    expect(proposal.get("status") == "proposed", "the proposal is not proposed")
    source = coi.load_record(os.path.join(ROOT, *coi.ROUTE_SYNTHETIC_SOURCE.split("/")))
    expect(not coi.validate_route_authority(source, root=ROOT, expected_kind="synthetic_evaluation"),
           "the synthetic source does not validate")
    expect(coi.validate_route_authority(source, root=ROOT, expected_kind="ordinary_activation"),
           "the synthetic source validates as an owner activation")
    names = sorted(os.listdir(os.path.join(ROOT, "starting_configurations")))
    expect(len([n for n in names if n.endswith(".yml")]) >= 5, "fewer than five starting configurations")
    for name in names:
        record, problems = cfg_check.configuration_problems(ROOT, "starting_configurations/" + name)
        expect(not problems, "%s: %s" % (name, problems[:3]))
        expect(record.get("standing") is False and record.get("chosen") == "per_course",
               "%s is not chosen per course and never standing" % name)
    with open(os.path.join(HERE, "_course_draft.py"), encoding="utf-8") as fh:
        kernel = fh.read()
    expect(coi.ROUTE_SYNTHETIC_SOURCE not in kernel and "route/authority" not in kernel,
           "the kernel names the route's synthetic authority source")
    flags = set()
    for action in authoring_cli.parser()._subparsers._group_actions:
        for name, sub in action.choices.items():
            if name.startswith(("draft-", "offering-")):
                for a in sub._actions:
                    flags.update(a.option_strings)
    bad = sorted(f for f in flags if re.search(r"synthetic|authority|activation|fixture|relabel", f))
    expect(not bad, "a command flag could relabel work: %s" % bad)
    import inspect
    for fn in (cd.prepare_plan, cd.resolve_plan, cd.produce, cd.revise_draft, cd.render_draft,
               coi.derive_course_draft_plan, coi.plan_binding, coi.route_authority):
        params = [p for p in inspect.signature(fn).parameters
                  if re.search(r"synthetic|authority|activation|relabel|ordinary", p)]
        expect(not params, "%s takes a relabelling parameter %s" % (fn.__name__, params))
    for name in ("_course_offering_interpretation.py", "check_course_draft_starting_configuration.py"):
        with open(os.path.join(HERE, name), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        reads = [n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr in ("environ", "getenv")]
        expect(not reads, "%s reads the environment (%s)" % (name, reads))


# =====================================================================================================
# SP02 - no route authority: nothing is derived or written
# =====================================================================================================
def sp02():
    repo = gate_world()
    w = inputs("syn-4101", "gate")
    refuses(lambda: derive(repo, w), ["not activated in this repository"], "the complete derivation")
    record = coi.load_record(w["record_path"])
    refuses(lambda: coi.derive(record, "course_draft", input_root=w["input_root"], repo_root=repo),
            ["not activated in this repository"], "the partial Course Draft derivation")
    before = _tree_digest(w["input_root"])
    proc = world_cli(repo, ["offering-plan-request", "--record", w["record"], "--run-choices", "run_choices.yml",
                            "--input-root", w["input_root"]], cwd=w["work"])
    expect(proc.returncode == 2 and "not activated in this repository" in proc.stderr,
           "the gate world's CLI did not refuse: rc %s %s" % (proc.returncode, proc.stderr[-400:]))
    expect(_tree_digest(w["input_root"]) == before, "the refused offering-plan-request wrote into the input root")
    request_into(act_world(), w)                       # a request derived where the route stands ...
    before = _tree_digest(w["input_root"])
    proc = world_cli(repo, ["draft-plan", "--plan", "plan.yml", "--input-root", w["input_root"]], cwd=w["work"])
    expect(proc.returncode == 2 and "not activated in this repository" in proc.stderr,
           "draft-plan of a bound request in the gate world did not refuse: %s" % proc.stderr[-400:])
    expect(_tree_digest(w["input_root"]) == before, "the refused draft-plan wrote into the input root")


# =====================================================================================================
# SP03 - the owner activation: admits; invalid ones refuse and never fall through; no switch relabels
# =====================================================================================================
def sp03():
    repo = act_world()
    w = inputs("syn-4101", "act")
    result = derive(repo, w)
    expect(result["status"] == "derived", "the activation world did not derive P1: %s" % result["blockers"][:3])
    expect(result["authority"]["kind"] == "ordinary_activation"
           and result["authority"]["record"] == coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"]
           and result["authority"]["sha256"] == _sha(os.path.join(
               repo, *coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"].split("/"))),
           "the admitting authority is not the owner activation bound by path and raw digest: %s" % result["authority"])
    bad_repo = world("invalid-owner", synthetic=True)
    synthetic_w = inputs("syn-4101", "invalid-owner-synthetic", scope="synthetic_fixture")
    variants = {
        "machine decider": owner_record(bad_repo, decision_maker="the offering route kernel"),
        "self-recorded": owner_record(bad_repo, recorded_by=APPROVER),
        "changed proposal digest": owner_record(bad_repo, capability={"record": coi.ROUTE_PROPOSAL_PATH,
                                                                      "sha256": "0" * 64}),
        "flipped flag": owner_record(bad_repo, grants_no_authority=dict(
            {k: False for k in coi.ROUTE_NO_AUTHORITY_KEYS}, course_plan_approval=True)),
        "unknown key": owner_record(bad_repo, admits=[]),
        "not yaml": b"schema_type: [unterminated\n",
        "empty file": b"",
        "comments only": b"# withdrawn\n",
        "null document": b"null\n",
        "bare document marker": b"---\n",
        "self-named decider": owner_record(bad_repo, decision_maker="cdo-activation-validation-test"),
    }
    for label, record in variants.items():
        set_authority(bad_repo, "ordinary_activation", record)
        for ww in (w, synthetic_w):
            refuses(lambda: coi.derive_course_draft_plan(ww["record"], input_root=ww["input_root"], repo_root=bad_repo,
                                                         run_choices=ww["choices"]),
                    ["does not validate", "could not be read as YAML"], "an invalid owner activation (%s)" % label)
    set_authority(bad_repo, "ordinary_activation", None)
    gate = gate_world()
    before = _tree_digest(w["input_root"])
    proc = world_cli(gate, ["offering-plan-request", "--record", w["record"], "--run-choices", "run_choices.yml",
                            "--input-root", w["input_root"]], cwd=w["work"], env=WOULD_BE_SWITCHES)
    expect(proc.returncode == 2 and "not activated in this repository" in proc.stderr,
           "would-be synthetic switches relabelled the gate world: %s" % proc.stderr[-300:])
    expect(_tree_digest(w["input_root"]) == before, "the switched CLI wrote into the input root")


# =====================================================================================================
# SP04 - synthetic evaluation: exact synthetic pairs only; the synthetic fixtures' partial derivations unchanged
# =====================================================================================================
def sp04():
    repo = world("synthetic", synthetic=True)
    w = inputs("syn-4101", "synthetic", scope="synthetic_fixture")
    result = derive(repo, w)
    expect(result["status"] == "derived" and result["authority"]["kind"] == "synthetic_evaluation",
           "the synthetic evaluation authority did not admit its own synthetic record: %s %s"
           % (result.get("authority"), result["blockers"][:2]))
    resolved = resolve(repo, w, result["request"])
    expect(resolved["offering_binding"]["authority"]["kind"] == "synthetic_evaluation",
           "the resolved plan does not bind the synthetic evaluation authority")
    ordinary = inputs("syn-4101", "synthetic-ordinary")
    refuses(lambda: derive(repo, ordinary), ["not activated in this repository"],
            "an ordinary record under synthetic evaluation alone")
    other = inputs("syn-1250", "synthetic-other", scope="synthetic_fixture")
    refuses(lambda: derive(repo, other), ["admits only its named synthetic syllabi"],
            "a synthetic_fixture record of a syllabus the authority does not name")
    act, gate = act_world(), gate_world()
    for name, record in coi_check.positive_records():
        for destination in coi.DESTINATIONS:
            outs = [_dump(coi.derive(record, destination, input_root=ROOT, repo_root=r)) for r in (gate, act, repo)]
            expect(outs[0] == outs[1] == outs[2], "%s %s derives differently with a route authority standing"
                   % (name, destination))


# =====================================================================================================
# SP05 - starting configurations
# =====================================================================================================
def sp05():
    base = cfg_check.load_record(os.path.join(ROOT, "starting_configurations",
                                              "course_draft_p1_lecture_without_labs.0.1.0.yml"))
    for key in cfg_check.FORBIDDEN_KEYS:
        for where in ("top", "settings"):
            record = json.loads(json.dumps(base))
            (record if where == "top" else record["settings"])[key] = "a value"
            problems = cfg_check.validate_configuration(record)
            expect(any("may never set %s" % key in p for p in problems),
                   "setting %s (%s) was not refused as forbidden: %s" % (key, where, problems[:2]))
    repo = act_world()
    w = inputs("syn-4101", "config")
    request = request_into(repo, w)
    resolve(repo, w, request)
    config = os.path.join(repo, "starting_configurations", "course_draft_p1_lecture_without_labs.0.1.0.yml")
    with edited(config, append_comment):
        refuses(lambda: derive(repo, w), ["CONFIGURATION_CHOICE"], "an edited configuration at the record check")
        refuses(lambda: resolve(repo, w, request), ["STARTING CONFIGURATION DRIFT"],
                "an edited configuration at plan resolution")
    resolve(repo, w, request)
    substitute = json.loads(json.dumps(request))
    p2 = "starting_configurations/course_draft_p2_lecture_three_credit_hybrid.0.1.0.yml"
    substitute["offering_binding"]["configuration"] = {"path": p2, "sha256": _sha(os.path.join(repo, *p2.split("/")))}
    refuses(lambda: resolve(repo, w, substitute), ["OFFERING DISAGREEMENT"], "a substituted configuration")
    relocated_dir = os.path.join(repo, "starting_configurations", "copy")
    os.makedirs(relocated_dir, exist_ok=True)
    shutil.copyfile(config, os.path.join(relocated_dir, os.path.basename(config)))
    relocated = json.loads(json.dumps(request))
    relocated["offering_binding"]["configuration"]["path"] = "starting_configurations/copy/" + os.path.basename(config)
    refuses(lambda: resolve(repo, w, relocated), ["STARTING CONFIGURATION DRIFT"], "a relocated identical copy")
    shutil.rmtree(relocated_dir)
    resolve(repo, w, request)
    _sp05_files()


def _cfg_refused(repo, rel, reason, label):
    record, problems = cfg_check.configuration_problems(repo, rel)
    expect(record is None or problems, "%s was not refused" % label)
    expect(any(reason in p for p in problems), "%s was refused, but not for %r: %s" % (label, reason, problems[:2]))


def _cfg_self_test(repo):
    return subprocess.run([sys.executable, "-B", os.path.join(repo, "scripts",
                                                              "check_course_draft_starting_configuration.py"),
                           "--self-test"], capture_output=True, text=True, cwd=repo, timeout=600)


def _sp05_files():
    """The file-level refusals of configuration_problems, each for its own reason, and the successor rule, in a
    disposable world of their own (review of CURR-SYLLABUS-TO-PLAN-V01-001)."""
    repo = world("config-files")
    name = "course_draft_p1_lecture_without_labs.0.1.0.yml"
    rel = "starting_configurations/" + name
    path = os.path.join(repo, "starting_configurations", name)
    with open(path, "rb") as fh:
        raw = fh.read()
    for label, data in (("a configuration with a carriage return", raw.replace(b"\n", b"\r\n")),
                        ("a configuration with a byte-order mark", b"\xef\xbb\xbf" + raw)):
        with open(path, "wb") as fh:
            fh.write(data)
        try:
            _cfg_refused(repo, rel, "byte-order mark or a carriage return", label)
        finally:
            with open(path, "wb") as fh:
                fh.write(raw)
    misnamed = "starting_configurations/course_draft_p9_misnamed.0.1.0.yml"
    shutil.copyfile(path, os.path.join(repo, *misnamed.split("/")))
    _cfg_refused(repo, misnamed, "is not named after its configuration_id and version", "a misnamed configuration")
    os.unlink(os.path.join(repo, *misnamed.split("/")))
    folder = os.path.join(repo, "starting_configurations")
    real = folder + "-real"
    os.rename(folder, real)
    try:
        made = subprocess.run(["cmd", "/c", "mklink", "/J", os.path.normpath(folder), os.path.normpath(real)],
                              capture_output=True, text=True)
        expect(made.returncode == 0, "mklink /J failed: %s" % (made.stderr or made.stdout).strip()[:200])
        _cfg_refused(repo, rel, "reaches through a symlink or junction", "a configuration reached through a junction")
    finally:
        if os.path.lexists(folder):
            os.rmdir(folder)  # removes the junction itself, never what it points at
        os.rename(real, folder)
    # a successor stands BESIDE its predecessor and names it; the checker's own self-test stays clean. Its version
    # is one past every committed version of the configuration, so it never overwrites a committed record that a
    # later configuration names by its bytes (the neutral v1.0 0.3.0 names 0.2.0; CURR-HARNESS-V1-AUDIT-FIX-001)
    stem = name[:-len(".0.1.0.yml")]
    taken = [tuple(int(n) for n in m.group(1).split("."))
             for m in (re.match(r"%s\.(\d+\.\d+\.\d+)\.yml\Z" % re.escape(stem), f) for f in os.listdir(folder))
             if m]
    version = "%d.%d.0" % (max(taken)[0], max(taken)[1] + 1)
    successor = "starting_configurations/%s.%s.yml" % (stem, version)
    expect(not os.path.lexists(os.path.join(repo, *successor.split("/"))),
           "the successor fixture %s would overwrite a committed configuration" % successor)
    text = raw.decode("utf-8").replace('version: "0.1.0"', 'version: "%s"' % version, 1)
    named = text.replace("supersedes: null", "supersedes:\n  path: %s\n  sha256: %s" % (rel, _sha(path)), 1)
    expect(named != text and 'version: "%s"' % version in named, "the successor fixture could not be composed")
    with open(os.path.join(repo, *successor.split("/")), "wb") as fh:
        fh.write(named.encode("utf-8"))
    record, problems = cfg_check.configuration_problems(repo, successor)
    expect(record is not None and not problems, "a sound successor was refused: %s" % problems[:2])
    proc = _cfg_self_test(repo)
    expect(proc.returncode == 0, "a sound successor beside its predecessor turned the checker's self-test red: %s"
           % (proc.stdout + proc.stderr)[-400:])
    with open(os.path.join(repo, *successor.split("/")), "wb") as fh:
        fh.write(text.encode("utf-8"))
    proc = _cfg_self_test(repo)
    expect(proc.returncode != 0 and "names no predecessor in supersedes" in proc.stdout + proc.stderr,
           "a later version naming no predecessor was not refused by the self-test: %s"
           % (proc.stdout + proc.stderr)[-400:])
    os.unlink(os.path.join(repo, *successor.split("/")))


# =====================================================================================================
# SP06 - one complete request per configuration
# =====================================================================================================
def sp06():
    repo = act_world()
    for label, key in sorted(KEYS.items()):
        w = inputs(key, "derive-" + label.lower())
        result = derive(repo, w)
        expect(result["status"] == "derived", "%s did not derive: %s" % (label, result["blockers"][:3]))
        request = result["request"]
        expect(not plan_check.validate_plan(request), "%s's request fails the plan checker: %s"
               % (label, plan_check.validate_plan(request)[:3]))
        again = derive(repo, w)
        expect(_dump(again) == _dump(result), "%s's derivation is not byte-identical on rerun" % label)
        resolved = resolve(repo, w, request)
        expect(resolved["production_scope"] == request["production_scope"],
               "%s's production scope is not the kernel's own" % label)
        expect(set(resolved["offering_binding"]) == set(plan_check.OFFERING_BINDING_REQUEST_KEYS
                                                        + plan_check.OFFERING_BINDING_RESOLVER_KEYS),
               "%s's resolved binding block is incomplete" % label)
        again_resolved = resolve(repo, w, resolved)
        expect(cd.plan_digest(again_resolved) == cd.plan_digest(resolved), "%s re-resolution is not idempotent" % label)
        expect(result["provenance"] and "request" not in result["provenance"], "%s has no private provenance" % label)
    grading = "\n## Grading\n\n- Homework: 40%\n- Exams: 60%\n"

    def private_facts(record):
        record["facts"] += [
            {"fact_id": "F-hw", "field": "assessment.component", "value": "Homework", "evidence": ["- Homework: 40%"],
             "classification": "private_lms"},
            {"fact_id": "F-hw-w", "field": "assessment.weight", "value": 40, "about": "F-hw",
             "evidence": ["Homework: 40%"], "classification": "private_lms"}]
        return record
    w = inputs("syn-4101", "private", record_mutate=private_facts, syllabus_append=grading)
    result = derive(repo, w)
    expect(result["status"] == "derived", "private facts beside the plan blocked it: %s" % result["blockers"][:2])
    text = _dump(result["request"]) + _dump(result["summary_rows"])
    expect("Homework" not in text and "40%" not in text, "a private value reached the request or its summary rows")

    def private_audience(record):
        record = private_facts(record)
        for entry in record["interpretations"]:
            if entry["interpretation_id"] == "I-audience":
                entry["basis"] = ["F-hw"]
                entry["classification"] = "private_lms"
        return record
    w = inputs("syn-4101", "private-dep", record_mutate=private_audience, syllabus_append=grading)
    result = derive(repo, w)
    expect(result["status"] == "blocked" and "PRIVATE_DEPENDENCY" in {b["code"] for b in result["blockers"]}
           and result["request"] is None, "a private dependency did not block by name: %s" % result["blockers"][:3])


# =====================================================================================================
# SP07 - blocked results name what is open
# =====================================================================================================
def _without(section, ident_key, ident):
    def mutate(record):
        record[section] = [e for e in record[section] if e.get(ident_key) != ident]
        return record
    return mutate


def _codes(result):
    return {b["code"] for b in result["blockers"]}


def sp07():
    repo = act_world()
    blocked = {}
    w = inputs("syn-4101", "blk-config", record_mutate=_without("decisions", "decision_id", "D-config"))
    blocked["no configuration decision"] = (derive(repo, w), "MISSING_REQUIRED_FIELD", "course_draft.starting_configuration")

    def open_question(record):
        record["questions"].append({"question_id": "Q-units", "question": "Should the midterm review be its own unit?",
                                    "triage": "blocker", "status": "ready_for_human_review",
                                    "concerns": {"fields": ["course_draft.unit_plan"]}})
        return record
    w = inputs("syn-4101", "blk-question", record_mutate=open_question)
    blocked["open blocker question"] = (derive(repo, w), "OPEN_BLOCKER_QUESTION", "Q-units")

    def open_gap(record):
        record["capability_gaps"][0]["disposition"] = "open"
        record["capability_gaps"][0].pop("decision")
        record["decisions"] = [d for d in record["decisions"] if d["decision_id"] != "D-project"]
        return record
    w = inputs("syn-4101", "blk-gap", record_mutate=open_gap)
    blocked["unsettled gap"] = (derive(repo, w), "CAPABILITY_GAP_UNSETTLED", "G-project")
    w = inputs("syn-1250", "blk-labrun", choices_mutate=lambda c: dict(c, labs={"unit-01": c["labs"]["unit-01"]}))
    blocked["lab with no run fields"] = (derive(repo, w), "LAB_RUN_CHOICE_MISSING", "unit-02")

    def lab_in_notes_only(record):
        for entry in record["interpretations"]:
            if entry["interpretation_id"] == "I-units":
                entry["value"][0]["lab"] = {"basis": "curation", "basis_note": "a lab the session thought would help"}
        return record
    w = inputs("syn-4101", "blk-shape", record_mutate=lab_in_notes_only)
    blocked["lab under notes only"] = (derive(repo, w), "FAMILY_SHAPE_CONFLICT", "unit-01")

    def lab_led_without_lab(record):
        for entry in record["interpretations"]:
            if entry["interpretation_id"] == "I-units":
                entry["value"][1].pop("lab")
        return record
    w = inputs("syn-1250", "blk-labled", record_mutate=lab_led_without_lab,
               choices_mutate=lambda c: dict(c, labs={"unit-01": c["labs"]["unit-01"]}))
    blocked["lab-led unit with no lab"] = (derive(repo, w), "FAMILY_SHAPE_CONFLICT", "unit-02")

    def studio(record):
        for entry in record["interpretations"]:
            if entry["interpretation_id"] == "I-pattern":
                entry["value"] = "studio_supported"
        return record
    w = inputs("syn-1250", "blk-hybrid", record_mutate=studio)
    blocked["hybrid delivery without its adjustment"] = (derive(repo, w), "DELIVERY_ADJUSTMENT_REQUIRED",
                                                         "course_draft.configuration_adjustment")

    def bracket(record):
        for entry in record["interpretations"]:
            if entry["interpretation_id"] == "I-units":
                entry["value"][0]["title"] = "Describing [and] sampling data"
        return record
    w = inputs("syn-4101", "blk-kernel", record_mutate=bracket)
    blocked["kernel refusal"] = (derive(repo, w), "KERNEL_REFUSAL", "plan")
    for label, (result, code, where) in blocked.items():
        expect(result["status"] == "blocked" and result["request"] is None,
               "%s did not block: %s" % (label, result["status"]))
        expect(any(b["code"] == code and b["where"] == where for b in result["blockers"]),
               "%s did not name %s at %s: %s" % (label, code, where, [(b["code"], b["where"]) for b in result["blockers"]]))

    def studio_adjusted(record):
        record = studio(record)
        record["decisions"].append({"decision_id": "D-hybrid", "field": "course_draft.configuration_adjustment",
                                    "value": "add_modifier:hybrid_studio_supported",
                                    "statement": "Show the studio delivery as the hybrid adjustment; in this lab-led "
                                                 "course it changes no lab target.",
                                    "words": "Yes, record the hybrid adjustment.", "decided_by": APPROVER,
                                    "decided_on": "2099-08-02", "status": "passed_by_human",
                                    "classification": "public_eligible"})
        return record
    w = inputs("syn-1250", "hybrid-adjusted", record_mutate=studio_adjusted)
    result = derive(repo, w)
    expect(result["status"] == "derived", "the recorded hybrid adjustment did not derive: %s" % result["blockers"][:2])
    mods = [m["modifier_id"] for m in result["request"]["instructional_baseline"]["modifiers"]]
    expect(mods == ["hybrid_studio_supported"], "the adjustment did not reach the plan: %s" % mods)
    resolve(repo, w, result["request"])
    _sp07_record_rules(repo)


def _record_file(w):
    """The record copy inside a disposable input root (a record path is relative to its input root)."""
    return os.path.join(w["input_root"], *w["record"].split("/"))


def _sp07_record_rules(repo):
    """Review of CURR-SYLLABUS-TO-PLAN-V01-001: a question about the grading scheme is never quoted, and a blocker's
    detail names a question by id, never by its words; the partial Course Draft fragment carries a blocker question
    about an unresolved second-edition field; lab keys that are not text refuse by name; and a structured value
    compares by content, not by the order its keys were written in."""
    def scheme_question(record):
        record["questions"].append({
            "question_id": "Q-scheme", "question": "Is the final exam worth 35% or 40% of the course grade?",
            "triage": "blocker", "status": "ready_for_human_review",
            "concerns": {"fields": ["assessment_program.grading_scheme"]}})
        return record
    w = inputs("syn-4101", "rule-scheme", record_mutate=scheme_question)
    result = derive(repo, w)
    expect(result["status"] == "derived", "a grading-scheme question blocked the plan: %s" % result["blockers"][:2])
    rows = [r["text"] for r in result["summary_rows"] if r["topic"].startswith("Still open")]
    expect(any("(kept private)" in t for t in rows) and not any("35%" in t for t in rows),
           "a grading-scheme question was quoted into the summary: %s" % rows)

    def audience_question(record):
        record["interpretations"] = [e for e in record["interpretations"] if e["interpretation_id"] != "I-audience"]
        record["questions"].append({
            "question_id": "Q-aud", "question": "Who exactly is this course for this term?", "triage": "blocker",
            "status": "ready_for_human_review", "concerns": {"fields": ["course_draft.audience"]}})
        return record
    w = inputs("syn-4101", "rule-partial", record_mutate=audience_question)
    partial = coi.derive(coi.load_record(_record_file(w)), "course_draft", input_root=w["input_root"], repo_root=repo)
    expect(partial["status"] == "derived"
           and any("question Q-aud" in c for c in partial["unresolved_blockers_carried"]),
           "the partial fragment dropped a blocker question about an unresolved plan field: %s"
           % partial.get("unresolved_blockers_carried"))
    complete = derive(repo, w)
    named = [b for b in complete["blockers"] if b["code"] == "OPEN_BLOCKER_QUESTION" and b["where"] == "Q-aud"]
    expect(complete["status"] == "blocked" and named and "Who exactly" not in named[0]["detail"],
           "the complete request did not block on the question by id: %s" % named)

    def int_lab_key(choices):
        labs = dict(choices["labs"])
        labs[7] = labs["unit-02"]
        return dict(choices, labs=labs)
    w = inputs("syn-3350", "rule-labkey", choices_mutate=int_lab_key)
    refuses(lambda: derive(repo, w), ["labs keys are unit ids written as text"], "a lab key that is not text")

    def reordered_twin(record):
        for entry in list(record["interpretations"]):
            if entry["interpretation_id"] == "I-sources":
                twin = json.loads(json.dumps(entry))
                twin["interpretation_id"] = "I-sources-again"
                twin["value"]["open_sources"] = [dict(reversed(list(s.items())))
                                                 for s in twin["value"]["open_sources"]]
                record["interpretations"].append(twin)
        return record
    w = inputs("syn-4101", "rule-order", record_mutate=reordered_twin)
    with open(_record_file(w), encoding="utf-8") as fh:
        written = fh.read()
    expect("I-sources-again" in written, "the twin reading was not written")
    findings = coi.validate_record(coi.load_record(_record_file(w)), w["input_root"], repo_root=repo)
    expect(not [f for f in findings if f["code"].endswith("_CONFLICT")],
           "two equal readings written in a different key order conflict: %s" % findings[:2])


# =====================================================================================================
# SP08 - the binding at resolution
# =====================================================================================================
def sp08():
    repo = act_world()
    w = inputs("syn-4101", "bind")
    request = request_into(repo, w)
    info = cd.prepare_plan("plan.yml", w["input_root"], root=repo)
    resolved = cd.load_plan(info["resolved_plan"])
    resolved = {k: v for k, v in resolved.items() if not k.startswith("_")}
    expect(cd.plan_digest(resolve(repo, w, resolved)) == cd.plan_digest(resolved), "the resolved plan is not stable")
    with edited(w["record_path"], append_comment):
        refuses(lambda: resolve(repo, w, resolved), ["OFFERING RECORD DRIFT"], "an edited record")
    config = os.path.join(repo, "starting_configurations", "course_draft_p1_lecture_without_labs.0.1.0.yml")
    with edited(config, append_comment):
        refuses(lambda: resolve(repo, w, resolved), ["STARTING CONFIGURATION DRIFT"], "an edited configuration")
    with edited(w["syllabus_path"], append_comment):
        refuses(lambda: resolve(repo, w, resolved), ["SYLLABUS DRIFT"], "an edited syllabus")
    changed = json.loads(json.dumps(resolved))
    changed["course_intent"] = "Students learn something the syllabus never said."
    refuses(lambda: resolve(repo, w, changed), ["OFFERING DISAGREEMENT", "course_intent"], "an edited plan field")
    changed = json.loads(json.dumps(request))
    changed["units"][0]["topics"].append("a topic the reading never gave")
    refuses(lambda: resolve(repo, w, changed), ["OFFERING DISAGREEMENT"], "an edited unit in the request")
    changed = json.loads(json.dumps(resolved))
    changed["offering_binding"]["provenance"][0]["text"] = "Something else entirely"
    refuses(lambda: resolve(repo, w, changed), ["OFFERING BINDING DRIFT"], "an edited provenance row")
    activation = os.path.join(repo, *coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"].split("/"))
    with edited(activation, append_comment):
        refuses(lambda: resolve(repo, w, resolved), ["OFFERING BINDING DRIFT"], "an edited route authority")
    with edited(activation, withdraw):
        refuses(lambda: resolve(repo, w, resolved), ["not activated in this repository"], "a withdrawn activation")
    expect(cd.plan_digest(resolve(repo, w, resolved)) == cd.plan_digest(resolved),
           "restoring the exact bytes did not restore resolution")


# =====================================================================================================
# the end-to-end worlds (the Course Draft validator's mirror, the TEST activation planted there)
# =====================================================================================================
def lab_bundle(w, shape):
    manifest = _load_yaml(os.path.join(LAB_FIX, "bundle.%s.clean.yml" % shape))
    root = manifest["bundle_root"]
    dest = os.path.join(w["input_root"], root)
    if os.path.isdir(dest):
        rt.force_writable(dest)
        shutil.rmtree(dest)
    shutil.copytree(os.path.join(LAB_FIX, root), dest)
    rt.force_writable(dest)
    manifest["plan_ref"] = os.path.basename(w["resolved_plan"])
    manifest["plan_digest"] = w["plan_digest"]
    _write_yaml(os.path.join(w["input_root"], "bundle.yml"), manifest)
    w["bundle_path"] = os.path.join(w["input_root"], "bundle.yml")


def e2e(key, tag):
    """One key through the real CLI in the E2E mirror: check, request, plan, approve, bundle, produce."""
    cache = "e2e-%s-%s" % (key, tag)
    if cache in _STATE:
        return _STATE[cache]
    w = inputs(key, "e2e-" + tag)
    proc = e2e_cli(["offering-check", "--record", w["record"], "--input-root", w["input_root"], "--json"])
    expect(proc.returncode == 0, "offering-check refused %s: %s %s" % (key, proc.stdout[-400:], proc.stderr[-400:]))
    check = json.loads(proc.stdout)
    expect(check["valid"] and check["route"]["admitted"] and check["route"]["authority"]["kind"] == "ordinary_activation",
           "offering-check did not report an admitted record: %s" % check["route"])
    args = ["offering-plan-request", "--record", w["record"], "--run-choices", "run_choices.yml", "--input-root",
            w["input_root"], "--json"]
    proc = e2e_cli(args)
    expect(proc.returncode == 0, "offering-plan-request refused %s: %s" % (key, proc.stderr[-800:]))
    made = json.loads(proc.stdout)
    request_bytes = open(made["plan_request"], "rb").read()
    proc = e2e_cli(args)
    expect(proc.returncode == 0 and open(made["plan_request"], "rb").read() == request_bytes,
           "a repeated offering-plan-request was not recognized unchanged: %s" % proc.stderr[-300:])
    expect(os.path.isfile(made["provenance"]), "no private provenance beside the request")
    w["plan_path"] = os.path.basename(made["plan_request"])
    vcd.plan_step(w)
    w["approval"] = vcd.approve_step(w, approver=APPROVER, approved_on="2099-08-20")
    if key in LAB_SHAPES:
        lab_bundle(w, LAB_SHAPES[key])
    else:
        vcd.bundle_step(w, figures=3)
    proc = vcd.produce_step(w)
    expect(proc.returncode == 0, "draft-produce refused %s: %s %s" % (key, proc.stdout[-800:], proc.stderr[-1200:]))
    receipt = _load_yaml(os.path.join(w["target"], "_state", "course_draft", "production_receipt.yml"))
    expect((receipt.get("plan") or {}).get("plan_digest") == w["plan_digest"],
           "the receipt does not bind the approved plan")
    _STATE[cache] = w
    return w


def events(w):
    return vcd._ledger_events(w["approval"]["approval_id"]) or []


def refused_cli(w, run, needles, label, target_exists):
    before_events = list(events(w))
    before_tree = _tree_digest(w["target"]) if os.path.isdir(w["target"]) else None
    proc = run(w)
    out = (proc.stdout or "") + (proc.stderr or "")
    expect(proc.returncode != 0, "%s was NOT refused" % label)
    expect(any(n in out for n in needles), "%s refused, but not for %r: %s" % (label, needles, out[-500:]))
    expect(list(events(w)) == before_events, "%s: the attempt history changed (%s)"
           % (label, events(w)[len(before_events):]))
    if target_exists:
        expect(_tree_digest(w["target"]) == before_tree, "%s: the draft changed" % label)
    else:
        expect(not os.path.exists(w["target"]), "%s: a target exists after the refusal" % label)


def sp09():
    w = inputs("syn-4101", "prodrev")
    e2e_mirror()
    proc = e2e_cli(["offering-plan-request", "--record", w["record"], "--run-choices", "run_choices.yml",
                    "--input-root", w["input_root"], "--json"])
    expect(proc.returncode == 0, "offering-plan-request refused: %s" % proc.stderr[-500:])
    w["plan_path"] = os.path.basename(json.loads(proc.stdout)["plan_request"])
    vcd.plan_step(w)
    w["approval"] = vcd.approve_step(w, approver=APPROVER, approved_on="2099-08-20")
    vcd.bundle_step(w, figures=3)
    with edited(w["record_path"], append_comment):
        refused_cli(w, vcd.produce_step, ["OFFERING RECORD DRIFT"], "draft-produce with an edited record", False)
    proc = vcd.produce_step(w)
    expect(proc.returncode == 0, "restoring the record did not restore production: %s" % proc.stderr[-800:])
    with edited(w["record_path"], append_comment):
        refused_cli(w, vcd.revise_step, ["OFFERING RECORD DRIFT"], "draft-revise with an edited record", True)
    proc = vcd.revise_step(w)
    expect(proc.returncode == 0, "restoring the record did not restore the revision: %s" % proc.stderr[-800:])
    expect("produced" in events(w), "the history records no production")


def sp10():
    w = e2e("syn-4101", "p1")
    mirror = e2e_mirror()
    config = os.path.join(mirror, "starting_configurations", "course_draft_p1_lecture_without_labs.0.1.0.yml")
    activation = os.path.join(mirror, *coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"].split("/"))
    for label, path, fn, needles in (
            ("an edited record", w["record_path"], append_comment, ["OFFERING RECORD DRIFT"]),
            ("an edited configuration", config, append_comment, ["STARTING CONFIGURATION DRIFT"]),
            ("an edited syllabus", w["syllabus_path"], append_comment, ["does not validate", "SOURCE_DIGEST"]),
            ("a withdrawn activation", activation, withdraw, ["not activated in this repository"])):
        with edited(path, fn):
            refused_cli(w, vcd.render_step, needles, "draft-render with %s" % label, True)
    before = len(events(w))
    proc = vcd.render_step(w)
    expect(proc.returncode == 0, "restoring the exact bytes did not restore the rerender: %s" % proc.stderr[-800:])
    expect(events(w)[before:] == ["attempt_started", "rerendered"], "the rerender is not a governed attempt: %s"
           % events(w)[before:])


# =====================================================================================================
# SP21-SP28 - the drift matrix at the four seams, with every mutation attempt observed (CURR-SYLLABUS-TO-PLAN-V01-002)
# =====================================================================================================
SEAMS = ("resolution", "production", "revision", "rerender")
P1_CONFIG = "course_draft_p1_lecture_without_labs.0.1.0.yml"
FIELD = "course_intent"                      # a record-backed plan field (course_draft.course_intent in the record)
FIELD_VALUE = "Students learn something the syllabus never said."
OFFERING_REFUSAL = "the plan's saved syllabus reading does not support it"   # every refusal of the offering binding
# Every Python-level filesystem mutation, and any subprocess, a run can attempt. A write-mode open (the lock file's
# exclusive create included) is recognized by its flags or mode; mkdir is raised even when the directory exists.
MUTATING_EVENTS = ("os.chmod", "os.chown", "os.exec", "os.link", "os.mkdir", "os.posix_spawn", "os.remove",
                   "os.rename", "os.rmdir", "os.spawn", "os.startfile", "os.symlink", "os.system", "os.truncate",
                   "os.utime", "shutil.chown", "shutil.copyfile", "shutil.copymode", "shutil.copystat",
                   "shutil.copytree", "shutil.move", "shutil.rmtree", "subprocess.Popen", "tempfile.mkdtemp",
                   "tempfile.mkstemp")
_OBSERVER_HARNESS = '''
import contextlib
import json
import os
import sys

sys.path.insert(0, os.path.join(%(repo)r, "scripts"))
sys.dont_write_bytecode = True
# The observation log is opened BEFORE the hook is installed and written with os.write, which raises no audit event,
# so nothing the harness does is recorded as an attempt of the run it observes.
LOG = os.open(%(log)r, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
MUTATING = frozenset(%(mutating)r)
QUIET = [False]
# WATCHED paths: every open of one of them (or of anything under a watched folder) is recorded whatever its mode, so a
# content read is seen as well as a write. Extended-length prefixes are removed and paths normalized before matching.
WATCH = [os.path.normcase(os.path.normpath(p)) for p in %(watch)r]
EXTENDED = chr(92) * 2 + "?" + chr(92)


def watched(path):
    if not WATCH or not isinstance(path, (str, bytes, os.PathLike)):
        return False
    text = os.fsdecode(os.fspath(path))
    if text.startswith(EXTENDED):
        text = text[len(EXTENDED):]
    full = os.path.normcase(os.path.normpath(os.path.abspath(text)))
    return any(full == w or full.startswith(w + os.sep) for w in WATCH)


def hook(event, args):
    if QUIET[0]:
        return
    read = False
    if event == "open":
        path, mode, flags = (list(args) + [None, None, None])[:3]
        if not ((isinstance(flags, int) and flags & WRITE_FLAGS)
                or (isinstance(mode, str) and any(c in mode for c in "wax+"))):
            if not watched(path):
                return
            read = True
    elif event not in MUTATING:
        return
    entry = {"event": event, "args": [str(a) for a in args]}
    if read:
        entry["read"] = True
    os.write(LOG, (json.dumps(entry) + "\\n").encode("utf-8"))


CHANGE = %(change)r
if CHANGE:
    import _course_draft as cd
    real_lock = cd.approval_lock

    @contextlib.contextmanager
    def lock_after_a_change(approval, root=None):
        # the change lands after every check the run makes before its lock and before the lock is acquired: the
        # window no preflight can close, and the one the locked measurement must
        QUIET[0] = True
        try:
            with open(CHANGE, "ab") as fh:
                fh.write(b"# changed after the checks made before the lock\\n")
        finally:
            QUIET[0] = False
        with real_lock(approval, root) as held:
            yield held

    cd.approval_lock = lock_after_a_change

sys.addaudithook(hook)
import authoring_cli  # noqa: E402

code = authoring_cli.main(%(argv)r)
os.close(LOG)
sys.exit(code)
'''


def observed_cli(w, args, change=None, watch=(), timeout=900):
    """Run the real CLI entry point (authoring_cli.main, with the arguments the Course Draft proof's steps pass) in its
    own process in the E2E mirror, with a Python audit hook recording every filesystem mutation the run ATTEMPTS, and
    every open, read or write, of a path in `watch` (a recorded read carries "read": true). This is test
    instrumentation only: it adds no path, flag or switch to the kernel or the CLI. With `change`, the harness appends
    to that file after the run's checks made before its lock and before the lock is acquired."""
    mirror = e2e_mirror()
    number = _STATE["observed"] = _STATE.get("observed", 0) + 1
    log = os.path.join(w["work"], "observe-%03d.jsonl" % number)
    script = os.path.join(w["work"], "observe-%03d.py" % number)
    with io.open(script, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(_OBSERVER_HARNESS % {"repo": mirror, "log": log, "mutating": sorted(MUTATING_EVENTS),
                                       "change": change, "argv": list(args), "watch": list(watch)})
    proc = subprocess.run([sys.executable, "-B", script], capture_output=True, text=True, cwd=mirror,
                          timeout=timeout)
    expect(os.path.isfile(log), "the observer wrote no log (rc %s): %s" % (proc.returncode, (proc.stderr or "")[-400:]))
    with io.open(log, encoding="utf-8") as fh:
        attempts = [json.loads(line) for line in fh if line.strip()]
    return proc, attempts


def _seam_args(w, seam):
    """The exact CLI arguments the Course Draft proof's plan_step, produce_step, revise_step and render_step pass."""
    if seam == "resolution":
        return ["draft-plan", "--plan", w["plan_path"], "--input-root", w["input_root"], "--json"]
    if seam in ("production", "revision"):
        return ["draft-produce" if seam == "production" else "draft-revise", "--plan",
                os.path.basename(w["resolved_plan"]), "--approval", vcd._approval_name(w), "--bundle", "bundle.yml",
                "--input-root", w["input_root"]]
    return ["draft-render", "--course-root", w["target"], "--input-root", w["input_root"], "--approval",
            vcd._approval_name(w)]


def change_field(path, original):
    """Change ONE record-backed plan field and nothing else, as content (the proof asserts exactly that)."""
    before = yaml.safe_load(original.decode("utf-8"))
    with open(path, "wb") as fh:
        fh.write(_dump(dict(before, **{FIELD: FIELD_VALUE})).encode("utf-8"))
    with open(path, "rb") as fh:
        after = yaml.safe_load(fh.read().decode("utf-8"))
    differing = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    expect(differing == [FIELD], "the field edit changed %s, not exactly %s" % (differing, FIELD))


def _drift_at(w, kind, seam):
    """The one file a drift kind edits, and how. The record and syllabus are the input root's copies; the configuration
    is the mirror's (restored byte for byte); the field is edited in the plan the seam reads - the request at
    resolution, the approved resolved plan at production, revision and rerender."""
    if kind == "record":
        return w["record_path"], append_comment
    if kind == "configuration":
        return os.path.join(e2e_mirror(), "starting_configurations", P1_CONFIG), append_comment
    if kind == "syllabus":
        return w["syllabus_path"], append_comment
    if kind == "authority":
        return os.path.join(e2e_mirror(), *coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"].split("/")), withdraw
    plan = os.path.join(w["input_root"], w["plan_path"]) if seam == "resolution" else w["resolved_plan"]
    return plan, (_malformed(kind) if kind in MALFORMED else change_field)


# R2 (CURR-SYLLABUS-TO-PLAN-V01-003): a MALFORMED record-backed field is record-backed drift too. Each kind breaks one
# field the saved reading gives the plan so that the plan checker refuses it: the field, and the checker's words.
MALFORMED = {
    "null-intent": ("course_intent", "the plan declares no course_intent"),
    "no-audience": ("audience", "the plan declares no audience"),
    "exception-type": ("units", "units[2] exception is not a mapping"),
}
PLAN_CHECK_REFUSALS = ("the plan does not validate:", "the live resolved plan does not validate;")


def _malformed(kind):
    """Break ONE record-backed field, and only that field (asserted): course_intent written as null, audience removed,
    or unit 2's exception written as a bare string where a mapping is required. The result must fail the plan
    checker, so these cases test the malformed path and not the valid-shaped disagreement SP24 keeps."""
    key = MALFORMED[kind][0]

    def edit(path, original):
        before = yaml.safe_load(original.decode("utf-8"))
        after = copy.deepcopy(before)
        if kind == "null-intent":
            after["course_intent"] = None
        elif kind == "no-audience":
            del after["audience"]
        else:
            expect(isinstance(after["units"][1].get("exception"), dict), "unit 2 carries no exception to break")
            after["units"][1]["exception"] = "review"
        with open(path, "wb") as fh:
            fh.write(_dump(after).encode("utf-8"))
        with open(path, "rb") as fh:
            written = yaml.safe_load(fh.read().decode("utf-8"))
        differing = sorted(k for k in set(before) | set(written) if before.get(k) != written.get(k))
        expect(differing == [key], "the %s edit changed %s, not exactly %s" % (kind, differing, key))
        expect(any(MALFORMED[kind][1] in p for p in plan_check.validate_plan(written)),
               "the %s edit did not make the plan checker refuse it: %s" % (kind, plan_check.validate_plan(written)))
    return edit


def _expected(kind, seam):
    """The refusal each drift kind must meet at each seam, and which check must be the one that met it. The kernel's
    own syllabus binding reads the same bytes FIRST wherever the plan is re-resolved (resolution, production and
    revision), so there the offering re-derivation is not what refuses; a rerender re-resolves nothing, so there the
    offering binding's record check (the syllabus digest the record binds) is."""
    if kind == "record":
        return ("OFFERING RECORD DRIFT",), "offering binding"
    if kind == "configuration":
        return ("STARTING CONFIGURATION DRIFT",), "offering binding"
    if kind == "syllabus":
        if seam == "rerender":
            return ("does not validate", "SOURCE_DIGEST"), "offering binding"
        return ("SYLLABUS DRIFT",), "kernel syllabus binding"
    if kind == "authority":
        return ("not activated in this repository",), "offering binding"
    if kind in MALFORMED:
        # at resolution the request is re-derived before the plan checker runs (resolve_plan), so the offering
        # comparison meets the malformed field first; production and revision check the plan's shape before anything
        # else (_verify_world), and so does the rerender preflight now, before its lock
        if seam == "resolution":
            return ("OFFERING DISAGREEMENT", MALFORMED[kind][0]), "offering binding"
        return (PLAN_CHECK_REFUSALS[1 if seam == "rerender" else 0], MALFORMED[kind][1]), "plan checker"
    return ("OFFERING DISAGREEMENT", FIELD), "offering binding"


def _reached(text):
    if OFFERING_REFUSAL in text:
        return "offering binding"
    if "SYLLABUS DRIFT" in text:
        return "kernel syllabus binding"
    if any(needle in text for needle in PLAN_CHECK_REFUSALS):
        return "plan checker"
    return "another check"


def _seam_state(w):
    """What a refused operation must leave byte for byte: the input root, the draft, this approval's history, and the
    mirror's whole attempt-history folder (its lock files included). Every digest here covers EVERY file - the draft's
    _state (receipt, private records, render evidence, transaction marker) and _site (the preview) included, which the
    authoring tree digest the earlier cases use skips. A folder that does not exist compares as an empty one: that no
    file appears is what matters, and the observer sees any folder made."""
    ledger = vcd._mirror_ledger_dir()
    return {"input_root": _full_digest(w["input_root"]),
            "target": _full_digest(w["target"]) if os.path.isdir(w["target"]) else None,
            "ledger_folder": _full_digest(ledger) if os.path.isdir(ledger) else {},
            "events": list(events(w) or []) if w.get("approval") else None}


def _lock_file(w):
    return vcd._lock_path(w["approval"]["approval_id"])


def _same_path(a, b):
    return os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(os.path.normpath(str(b)))


def _took_lock(attempts, w):
    return any(a["event"] == "open" and _same_path(a["args"][0], _lock_file(w)) for a in attempts)


def _lock_lifecycle(attempt, w):
    """One mutation of the per-approval lock's own lifecycle (approval_lock): its folder made (the attempt-history
    folder, or a parent of it inside the mirror, attempted even when present), the lock file created and written
    through its descriptor, and removed."""
    event, path = attempt["event"], attempt["args"][0]
    if event == "os.mkdir":
        folder = os.path.normcase(os.path.normpath(path))
        ledger = os.path.normcase(os.path.normpath(vcd._mirror_ledger_dir()))
        mirror = os.path.normcase(os.path.normpath(e2e_mirror()))
        return (folder == ledger or ledger.startswith(folder + os.sep)) and folder.startswith(mirror + os.sep)
    if event in ("open", "os.remove") and _same_path(path, _lock_file(w)):
        return True
    return event == "open" and path.isdigit()


def _refusal(proc):
    return " ".join(((proc.stdout or "") + " " + (proc.stderr or "")).split())


def _bound_world(tag, through=None):
    """A fresh P1 world in the E2E mirror: the plan request derived through the real CLI; with through="approval", also
    plan, approval and bundle through the real CLI (nothing produced)."""
    e2e_mirror()
    w = inputs("syn-4101", tag)
    proc = e2e_cli(["offering-plan-request", "--record", w["record"], "--run-choices", "run_choices.yml",
                    "--input-root", w["input_root"], "--json"])
    expect(proc.returncode == 0, "offering-plan-request refused: %s" % proc.stderr[-500:])
    w["plan_path"] = os.path.basename(json.loads(proc.stdout)["plan_request"])
    if through == "approval":
        vcd.plan_step(w)
        w["approval"] = vcd.approve_step(w, approver=APPROVER, approved_on="2099-08-20")
        vcd.bundle_step(w, figures=3)
    return w


def _matrix(case_id, kind):
    """ONE drift kind at the four seams, in one fresh world walked through the real lifecycle: at each seam the drift is
    made, the operation is run under the observer and must refuse for the expected reason, attempting no filesystem
    mutation and leaving the input root, the draft and the history byte-identical; then the exact bytes are restored
    and the same operation, observed again, runs (the observer's own positive control: it sees that run's writes and,
    past resolution, its lock)."""
    w = _bound_world("mx-" + kind)
    for seam in SEAMS:
        if seam == "production":
            w["approval"] = vcd.approve_step(w, approver=APPROVER, approved_on="2099-08-20")
            vcd.bundle_step(w, figures=3)
        needles, reached = _expected(kind, seam)
        path, edit = _drift_at(w, kind, seam)
        label = "%s drift at %s" % (kind, seam)
        before = _seam_state(w)
        with edited(path, edit):
            proc, attempts = observed_cli(w, _seam_args(w, seam))
        text = _refusal(proc)
        expect(proc.returncode == 2, "%s was not refused (rc %s): %s" % (label, proc.returncode, text[-400:]))
        expect(all(n in text for n in needles), "%s refused, but not for %s: %s" % (label, needles, text[-500:]))
        expect(_reached(text) == reached, "%s was refused by the %s, not the %s: %s"
               % (label, _reached(text), reached, text[-300:]))
        expect(not attempts, "%s: the refused run attempted %d filesystem mutation(s): %s"
               % (label, len(attempts), attempts[:4]))
        expect(_seam_state(w) == before, "%s: the input root, the draft, the history or its folder changed" % label)
        proc, restored = observed_cli(w, _seam_args(w, seam))
        expect(proc.returncode == 0, "restoring the exact bytes did not restore %s: %s" % (seam, _refusal(proc)[-600:]))
        if seam == "resolution":
            info = json.loads(proc.stdout)
            w.update(info)
            expect(any(_same_path(a["args"][0], info["resolved_plan"]) for a in restored),
                   "the observer did not see the restored draft-plan write its resolved plan: %s" % restored[:3])
        else:
            expect(_took_lock(restored, w), "the observer did not see the restored %s take its lock: %s"
                   % (seam, restored[:3]))
        print("  cell %s %s/%s: refused, rc 2, by the %s (%s); mutation attempts while refusing: 0; exact bytes "
              "restored: %s ran, rc 0, %d mutation attempts observed%s"
              % (case_id, kind, seam, reached, " + ".join(needles), seam, len(restored),
                 "" if seam == "resolution" else ", its lock among them"))


def sp21():
    _matrix("SP21", "record")


def sp22():
    _matrix("SP22", "configuration")


def sp23():
    _matrix("SP23", "syllabus")


def sp24():
    _matrix("SP24", "field")


def sp27():
    _matrix("SP27", "authority")


def sp25():
    """The offering comparison ITSELF, isolated at production: an approval recorded through the real draft-approve for a
    resolved plan whose one record-backed field disagrees with its saved reading (its summary bytes carried under the
    new digest scope), so the approval, its summary, the bundle and the plan all agree with one another and only the
    re-derivation can see the disagreement."""
    w = _bound_world("isolated-field")
    vcd.plan_step(w)
    plan = {k: v for k, v in cd.load_plan(w["resolved_plan"]).items() if not k.startswith("_")}
    expect(plan.get(FIELD) and plan[FIELD] != FIELD_VALUE, "the resolved plan carries no %s to change" % FIELD)
    plan[FIELD] = FIELD_VALUE
    digest = cd.plan_digest(plan)
    stem = os.path.basename(w["resolved_plan"]).split(".resolved.")[0]
    path = os.path.join(w["input_root"], "%s.resolved.%s.yml" % (stem, digest[:12]))
    _write_yaml(path, plan)
    expect(cd.plan_digest(cd.load_plan(path)) == digest, "the changed plan does not round-trip to its digest")
    summary = os.path.join(w["input_root"], "approval_summary.%s.md" % digest[:12])
    shutil.copyfile(w["approval_summary"], summary)
    w["resolved_plan"], w["plan_digest"] = path, digest
    w["approval"] = vcd.approve_step(w, approver=APPROVER, approved_on="2099-08-20")
    expect(not cd.approval_problems(w["approval"], plan, summary_path=summary, plan_filename=os.path.basename(path)),
           "the recorded approval does not agree with the plan it binds, so the case would not isolate the comparison")
    vcd.bundle_step(w, figures=3)
    before = _seam_state(w)
    proc, attempts = observed_cli(w, _seam_args(w, "production"))
    text = _refusal(proc)
    expect(proc.returncode == 2 and "OFFERING DISAGREEMENT" in text and FIELD in text,
           "the disagreeing field did not refuse draft-produce by the offering comparison: rc %s %s"
           % (proc.returncode, text[-500:]))
    expect(_reached(text) == "offering binding" and "MATERIAL DRIFT" not in text,
           "the refusal is not the offering comparison's own: %s" % text[-300:])
    expect(not attempts and _seam_state(w) == before and not os.path.exists(w["target"]),
           "the refused production attempted or made a write: %s" % attempts[:4])
    print("  cell SP25 field/production, the approval agreeing with its plan: refused, rc 2, by the offering binding's "
          "field comparison (OFFERING DISAGREEMENT + %s); no plan-digest refusal; mutation attempts while refusing: 0"
          % FIELD)


def sp26():
    """The LOCKED re-measurement stays the authority: a record change landing after every check a run makes before its
    lock (the rerender preflight included) and before the lock is acquired is refused UNDER the lock at production,
    revision and rerender. The observer sees the lock taken and released and no other mutation - no history event,
    no target, no recovery - and the exact bytes restore each operation through the plain CLI."""
    w = _bound_world("locked", through="approval")
    run = {"production": vcd.produce_step, "revision": vcd.revise_step, "rerender": vcd.render_step}
    for seam in ("production", "revision", "rerender"):
        with open(w["record_path"], "rb") as fh:
            original = fh.read()
        before = _seam_state(w)
        try:
            proc, attempts = observed_cli(w, _seam_args(w, seam), change=w["record_path"])
        finally:
            with open(w["record_path"], "wb") as fh:
                fh.write(original)
        text = _refusal(proc)
        label = "a record change after the checks before the lock, at %s" % seam
        expect(proc.returncode == 2 and "OFFERING RECORD DRIFT" in text and _reached(text) == "offering binding",
               "%s was not refused by the locked binding check: rc %s %s" % (label, proc.returncode, text[-400:]))
        expect(_took_lock(attempts, w), "%s: the refusal did not come under the lock: %s" % (label, attempts[:4]))
        others = [a for a in attempts if not _lock_lifecycle(a, w)]
        expect(not others, "%s: a mutation beyond the lock itself: %s" % (label, others[:4]))
        expect(_seam_state(w) == before, "%s: the input root, the draft, the history or its folder changed" % label)
        before_events = len(events(w) or [])
        proc = run[seam](w)
        expect(proc.returncode == 0, "restoring the exact bytes did not restore %s: %s" % (seam, proc.stderr[-600:]))
        if seam == "rerender":
            expect(events(w)[before_events:] == ["attempt_started", "rerendered"],
                   "the restored rerender is not a governed attempt: %s" % events(w)[before_events:])
        print("  cell SP26 record/%s, changed after the checks before the lock: refused under the lock, rc 2, by the "
              "offering binding (OFFERING RECORD DRIFT); mutations observed: the lock's own %d (take, write, release) "
              "and nothing else; exact bytes restored: %s ran, rc 0" % (seam, len(attempts), seam))


def sp28():
    """Lock ownership stands for a bound plan. While a dead run's lock stands, a bound rerender WITHOUT drift still meets
    the contention refusal: the preflight neither takes, removes nor bypasses a lock. One WITH drift is refused by the
    preflight before the lock is even tried. The standing lock is left for a human either way, and removing it (the one
    documented manual step) restores the rerender."""
    w = _bound_world("dead-lock", through="approval")
    proc = vcd.produce_step(w)
    expect(proc.returncode == 0, "draft-produce refused a clean bound world: %s" % proc.stderr[-600:])
    lock = _lock_file(w)
    dead = ("approval_id: %s\npid: 999999\nacquired: 2099-08-20T09:00:00\n" % w["approval"]["approval_id"]).encode("utf-8")
    with open(lock, "wb") as fh:            # what a run killed while it held the lock leaves behind
        fh.write(dead)
    before = _seam_state(w)
    proc, attempts = observed_cli(w, _seam_args(w, "rerender"))
    text = _refusal(proc)
    expect(proc.returncode == 2 and "locked by another invocation" in text,
           "a bound rerender without drift did not meet the standing lock: rc %s %s" % (proc.returncode, text[-400:]))
    expect(_took_lock(attempts, w) and all(_lock_lifecycle(a, w) for a in attempts)
           and not any(a["event"] == "os.remove" for a in attempts),
           "the contended rerender attempted more than the lock's exclusive create: %s" % attempts[:4])
    contended = len(attempts)
    with open(lock, "rb") as fh:
        expect(fh.read() == dead, "the standing lock was changed")
    expect(_seam_state(w) == before, "the contended rerender changed the draft, the history or its folder")
    with edited(w["record_path"], append_comment):
        proc, attempts = observed_cli(w, _seam_args(w, "rerender"))
    text = _refusal(proc)
    expect(proc.returncode == 2 and "OFFERING RECORD DRIFT" in text and "locked by another" not in text,
           "a drifted bound rerender was not refused by the preflight ahead of the standing lock: rc %s %s"
           % (proc.returncode, text[-400:]))
    expect(not attempts, "the drifted rerender attempted %d mutation(s) with the lock standing: %s"
           % (len(attempts), attempts[:4]))
    with open(lock, "rb") as fh:
        expect(fh.read() == dead, "the standing lock was changed")
    expect(_seam_state(w) == before, "the drifted rerender changed the draft, the history or its folder")
    os.unlink(lock)                         # the documented human step: a person reads a dead run's lock and removes it
    before_events = len(events(w) or [])
    proc = vcd.render_step(w)
    expect(proc.returncode == 0 and events(w)[before_events:] == ["attempt_started", "rerendered"],
           "removing the dead lock did not restore the rerender: %s %s" % (proc.stderr[-400:], events(w)[before_events:]))
    print("  cell SP28 rerender while a dead run's lock stands: without drift, refused by the lock (locked by another "
          "invocation) with %d attempt(s), the lock's folder and exclusive create only; with record drift, refused by "
          "the preflight (OFFERING RECORD DRIFT) before the lock, 0 attempts; the lock left byte for byte; removed by "
          "hand, the rerender ran" % contended)


def sp29():
    _matrix("SP29", "null-intent")


def sp30():
    _matrix("SP30", "no-audience")


def sp31():
    _matrix("SP31", "exception-type")


# =====================================================================================================
# SP32 - R1: a plan reference is followed only once it is the approved one (CURR-SYLLABUS-TO-PLAN-V01-003)
# =====================================================================================================
APPROVAL_PATH_CHECK = "the approval path's confinement under the input root"
PLAN_PATH_CHECK = "the plan's permitted path, under the lock"
AUTHORITY_CHECKS = (
    ("escapes its declared root", APPROVAL_PATH_CHECK),
    ("unverifiable authority", "the live approval's validation"),
    ("does not agree with the approval this draft was produced under",
     "the live approval's agreement with the draft's frozen approval"),
    ("rests on the bound artifacts, not on substitutes", "the canonical authority source's artifact names"),
    ("PLAN PATH REFUSED", PLAN_PATH_CHECK),
    ("not a course_draft_plan record", "the plan loader's record type, after the lock"),
)


def _authority_check(text):
    for needle, name in AUTHORITY_CHECKS:
        if needle in text:
            return name
    return None


def _set_plan_ref(value):
    """Point the live approval's plan_ref at `value`, changing nothing else in it (asserted)."""
    def edit(path, original):
        before = yaml.safe_load(original.decode("utf-8"))
        with open(path, "wb") as fh:
            fh.write(_dump(dict(before, plan_ref=value)).encode("utf-8"))
        with open(path, "rb") as fh:
            written = yaml.safe_load(fh.read().decode("utf-8"))
        differing = sorted(k for k in set(before) | set(written) if before.get(k) != written.get(k))
        expect(differing == ["plan_ref"] and written["plan_ref"] == value,
               "the approval edit changed %s, not exactly plan_ref" % differing)
    return edit


def _junction(link, target):
    """A directory junction at `link` pointing at `target`: mklink /J needs no privilege; asserted made."""
    made = subprocess.run(["cmd", "/c", "mklink", "/J", os.path.normpath(link), os.path.normpath(target)],
                          capture_output=True, text=True)
    expect(made.returncode == 0 and os.path.isjunction(link),
           "mklink /J failed: %s" % (made.stderr or made.stdout).strip()[:200])


def _lock_taken_at(attempts, w):
    for index, attempt in enumerate(attempts):
        if attempt["event"] == "open" and not attempt.get("read") and _same_path(attempt["args"][0], _lock_file(w)):
            return index
    return len(attempts)


def _sp32_state(w, skip):
    """The draft, this approval's history and the history folder, and the input root without the test's own
    junctions (a walk would follow them), every file of each."""
    ledger = vcd._mirror_ledger_dir()
    return {"input_root": rt.tree_digest(w["input_root"], skip_dirs=tuple(skip), unreadable=rt.RAISE),
            "target": _full_digest(w["target"]), "ledger_folder": _full_digest(ledger) if os.path.isdir(ledger) else {},
            "events": list(events(w) or [])}


def sp32():
    """R1: the rerender preflight opens a plan only once its reference is the approved one. A produced bound draft's
    live approval is made to name, in turn, targets that must never be followed: synthetic canaries wholly inside the
    disposable world but outside its input root, reached by an absolute reference (backslashes, then forward slashes),
    a traversing one, a drive-relative traversing one, a rooted one with no drive, an extended-length one, an
    unapproved sibling plan inside the input root, and a directory junction inside the reference; the approval path
    itself is then routed through a junction out of the input root; and a FILE SYMLINK is stood at the approved plan's
    own name, pointing at a canary. The observer watches every canary, the sibling, each junction and the symlink for
    opens of ANY mode. Each run is refused under the lock, and nothing watched is opened at all: the reference forms by
    the locked authority checks, and the symlink form, since CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001, by
    the plan-path check before anything behind the link is opened (V01-003 recorded the locked sequence following it).
    Restored, the rerender runs, and the observer sees the approved plan read: the read observer's positive control."""
    w = _bound_world("canary", through="approval")
    proc = vcd.produce_step(w)
    expect(proc.returncode == 0, "draft-produce refused a clean bound world: %s" % proc.stderr[-600:])
    approval = w["approval_path"]
    folder = os.path.dirname(approval)
    ref = cd.load_approval(approval)["plan_ref"]
    approved = os.path.join(folder, ref)
    expect(_same_path(approved, w["resolved_plan"]), "the approval does not name the approved resolved plan")
    canary_dir = os.path.join(w["work"], "canary")
    os.makedirs(canary_dir)
    canary = os.path.join(canary_dir, "canary.yml")
    canary_bytes = b"schema_type: canary\nnote: a synthetic canary; any open of this file is what SP32 detects\n"
    with open(canary, "wb") as fh:
        fh.write(canary_bytes)
    sibling_name = ref.split(".resolved.")[0] + ".resolved.000000000000.yml"
    sibling = os.path.join(folder, sibling_name)
    shutil.copyfile(approved, sibling)          # an unapproved plan beside the approved one: a byte copy, even
    outside = os.path.join(w["work"], "outside-approval")
    os.makedirs(outside)
    shutil.copyfile(approval, os.path.join(outside, os.path.basename(approval)))
    shutil.copyfile(canary, os.path.join(outside, ref))
    jx, ja = os.path.join(folder, "jx"), os.path.join(w["input_root"], "ja")
    drive, rooted = os.path.splitdrive(canary)
    forms = [("absolute", canary), ("absolute, forward slashes", canary.replace("\\", "/")),
             ("traversing", "..\\canary\\canary.yml"), ("drive-relative traversing", drive + "..\\canary\\canary.yml"),
             ("rooted, no drive", rooted), ("extended-length", "\\\\?\\" + canary),
             ("an unapproved sibling plan", sibling_name), ("a junction inside the reference", "jx\\canary.yml")]
    watch = [canary_dir, sibling, outside, jx, ja]
    _junction(jx, canary_dir)
    _junction(ja, outside)
    try:
        for label, value in forms:
            before = _sp32_state(w, ("jx", "ja"))
            with edited(approval, _set_plan_ref(value)):
                proc, attempts = observed_cli(w, _seam_args(w, "rerender"), watch=watch)
            _sp32_refused(w, label, proc, attempts, before, allow_locked_read=False)
        before = _sp32_state(w, ("jx", "ja"))
        via_junction = ["draft-render", "--course-root", w["target"], "--input-root", w["input_root"], "--approval",
                        "ja\\" + os.path.basename(approval)]
        proc, attempts = observed_cli(w, via_junction, watch=watch)
        _sp32_refused(w, "the approval path through a junction out of the input root", proc, attempts, before,
                      allow_locked_read=False)
        aside = approved + ".aside"
        os.replace(approved, aside)
        try:
            os.symlink(canary, approved)
            before = _sp32_state(w, ("jx", "ja"))
            proc, attempts = observed_cli(w, _seam_args(w, "rerender"), watch=watch + [approved])
            _sp32_refused(w, "a file symlink at the approved plan's own name", proc, attempts, before,
                          allow_locked_read=False, check=PLAN_PATH_CHECK)
        finally:
            if os.path.lexists(approved):
                os.unlink(approved)             # the link itself, never what it points at
            os.replace(aside, approved)
        with open(canary, "rb") as fh:
            expect(fh.read() == canary_bytes, "the canary changed")
    finally:
        for link in (jx, ja):
            if os.path.lexists(link):
                os.rmdir(link)                  # removes the junction itself, never what it points at
    before_events = len(events(w) or [])
    proc, attempts = observed_cli(w, _seam_args(w, "rerender"), watch=[approved])
    expect(proc.returncode == 0, "the restored rerender was refused: %s" % _refusal(proc)[-500:])
    reads = [a for a in attempts if a.get("read") and _same_path(a["args"][0], approved)]
    expect(reads and _took_lock(attempts, w), "the observer did not see the approved plan read and the lock taken")
    expect(events(w)[before_events:] == ["attempt_started", "rerendered"], "the restored rerender's history: %s"
           % events(w)[before_events:])
    print("  cell SP32 restored: the rerender ran, rc 0; the observer saw the approved plan opened for reading %d "
          "time(s) and the lock taken (the read observer's positive control)" % len(reads))


def _sp32_refused(w, label, proc, attempts, before, allow_locked_read, check=None):
    text = _refusal(proc)
    wanted, check = check, _authority_check(text)
    lock_at = _lock_taken_at(attempts, w)
    early_reads = [a for a in attempts[:lock_at] if a.get("read")]
    late_reads = [a for a in attempts[lock_at:] if a.get("read")]
    others = [a for a in attempts if not a.get("read") and not _lock_lifecycle(a, w)]
    expect(proc.returncode == 2 and check, "%s was not refused by a locked authority check: rc %s %s"
           % (label, proc.returncode, text[-400:]))
    expect(wanted is None or check == wanted, "%s was refused by %s, not by %s: %s"
           % (label, check, wanted, text[-400:]))
    expect(not early_reads, "%s: a watched target was OPENED before the lock: %s" % (label, early_reads[:3]))
    expect(allow_locked_read or not late_reads, "%s: a watched target was opened under the lock: %s"
           % (label, late_reads[:3]))
    expect(not others, "%s: a mutation beyond the lock's own: %s" % (label, others[:3]))
    expect(_sp32_state(w, ("jx", "ja")) == before, "%s: the input root, the draft or the history changed" % label)
    print("  cell SP32 %s: refused, rc 2, by %s; watched opens before the lock: 0; %s; mutations: the lock's own %d"
          % (label, check, ("watched opens after the lock, by the locked sequence: %d (%s)"
                            % (len(late_reads), ", ".join(sorted({os.path.basename(a["args"][0]) for a in late_reads})))
                            if late_reads else "watched opens at all: 0"),
             len([a for a in attempts if not a.get("read")])))


# =====================================================================================================
# SP33-SP34 - the locked rerender opens the approved plan only at its permitted path, bound and unbound
# (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001)
# =====================================================================================================
def _produced_world(bound, tag):
    """A produced draft in the E2E mirror, through the real CLI. Bound: a P1 world, whose plan carries offering_binding
    (admitted by the mirror's TEST owner activation). Unbound: the Course Draft proof's own standard world, whose plan
    carries no binding."""
    if bound:
        w = _bound_world(tag, through="approval")
    else:
        e2e_mirror()
        w = vcd.build_world(_scratch_dir("sp-in-%s-" % tag), mode="standard")
        vcd.plan_step(w)
        w["approval"] = vcd.approve_step(w, approver=APPROVER, approved_on="2099-08-20")
        vcd.bundle_step(w)
    kind = "bound" if bound else "unbound"
    proc = vcd.produce_step(w)
    expect(proc.returncode == 0, "draft-produce refused a clean %s world: %s" % (kind, proc.stderr[-600:]))
    expect(("offering_binding" in cd.load_plan(w["resolved_plan"])) == bound,
           "the %s world's approved plan %s offering_binding" % (kind, "lacks" if bound else "carries"))
    return w


@contextlib.contextmanager
def _linked_at(approved, target=None):
    """Move the approved plan aside inside the input root and stand a FILE SYMLINK at its name, pointing at `target`
    (None: at the moved plan itself); afterwards remove the link itself, never what it points at, and move the plan
    back, asserting its exact bytes."""
    aside = approved + ".aside"
    with open(approved, "rb") as fh:
        original = fh.read()
    os.replace(approved, aside)
    try:
        os.symlink(aside if target is None else target, approved)
        expect(os.path.islink(approved), "no file symlink stands at the approved plan's name")
        yield
    finally:
        if os.path.lexists(approved):
            os.unlink(approved)
        os.replace(aside, approved)
        with open(approved, "rb") as fh:
            expect(fh.read() == original, "the approved plan's exact bytes were not restored")


@contextlib.contextmanager
def _both_plan_refs(approval, frozen_copy, value):
    """Point the live approval's plan_ref AND the draft's frozen approval copy's at `value`, changing nothing else in
    either (asserted), then restore both files' exact bytes. The frozen copy is read for identity only until the draft
    is measured, so only the plan-path check can refuse such a reference before the plan is opened."""
    with edited(approval, _set_plan_ref(value)):
        with edited(frozen_copy, _set_plan_ref(value)):
            yield


def _linked_refused(case_id, w, label, proc, attempts, before, skip, check, detail):
    """One form's verdict: refused, rc 2, by `check`, for the reason `detail` names, under the lock; NO watched link or
    target opened at all, before or after the lock; no mutation but the lock's own; and the input root (without the
    test's own directory links), the whole draft, this approval's history and the history folder byte for byte once the
    form is undone. Returns the problems found (none when it holds) and prints the cell."""
    text = _refusal(proc)
    found = _authority_check(text)
    reads = sorted({os.path.normpath(a["args"][0]) for a in attempts if a.get("read")})
    others = [a for a in attempts if not a.get("read") and not _lock_lifecycle(a, w)]
    problems = []
    if proc.returncode != 2:
        problems.append("rc %s, not a refusal (%s)" % (proc.returncode, text[-240:]))
    elif found != check or detail not in text:
        problems.append("refused by %s, not by %s for %r (%s)" % (found, check, detail, text[-300:]))
    if not _took_lock(attempts, w):
        problems.append("the run never took the lock, so the refusal was not the locked sequence's")
    if reads:
        problems.append("watched opens: %s" % reads[:4])
    if others:
        problems.append("mutations beyond the lock's own: %s" % others[:3])
    if _sp32_state(w, skip) != before:
        problems.append("the input root, the draft or the history changed")
    print("  cell %s %s: %s" % (case_id, label, "PROBLEM: " + "; ".join(problems) if problems else
                                "refused, rc 2, by %s; watched opens: 0 before and after the lock; mutations: the "
                                "lock's own %d; restored byte for byte" % (check, len(attempts))))
    return problems


def _resolve_layer(case_id, w, approved, target):
    """The helper's second layer, called directly in this process: with its link test blinded for the one call (a
    stand-in for a redirection the link test cannot name), a file symlink at the approved name pointing at `target` is
    still refused, by resolution, before anything behind it is opened; with the link undone, the regular file is the
    permitted path. The blinding touches no file and ends with the call."""
    input_root, approval = os.path.realpath(w["input_root"]), os.path.realpath(w["approval_path"])
    ref = os.path.basename(approved)
    real = cd.art._is_link_like
    with _linked_at(approved, target):
        cd.art._is_link_like = lambda path: False
        try:
            path, problem = cd._approved_plan_path(input_root, approval, {"plan_ref": ref}, ref)
        finally:
            cd.art._is_link_like = real
    expect(path is None and "resolves to" in str(problem),
           "with the link test blinded, the resolve layer did not refuse a symlink at the approved name: %r" % (problem,))
    path, problem = cd._approved_plan_path(input_root, approval, {"plan_ref": ref}, ref)
    expect(problem is None and _same_path(path, approved),
           "the regular approved plan is not its own permitted path: %r" % (problem,))
    print("  cell %s the helper's resolve layer, called directly: with its link test blinded in this process, a file "
          "symlink at the approved name to the byte-identical outside copy is still refused (\"resolves to\"); undone, "
          "the regular file is the permitted path" % case_id)


def _linked_plan(case_id, bound):
    """The locked rerender opens the approved plan only at its PERMITTED PATH (_approved_plan_path). In a produced draft,
    bound or unbound, each form below is made, run under the observer watching every link and target for opens of any
    mode, and undone byte for byte: a file symlink at the approved plan's name pointing at a byte-identical copy outside
    the input root, at the approved plan itself moved aside inside it, and at a non-plan canary; the approval path
    through a directory junction and through a directory symlink to a complete byte copy of the packet outside; and the
    live approval and the draft's frozen copy both naming a traversing reference, and a junction reference, that end in
    the approved name. Every form must be refused under the lock by its expected check, for its own stated reason,
    opening nothing watched and mutating nothing but the lock. The helper's resolve layer is then checked directly
    (_resolve_layer). Undone, the regular-file rerender runs, and the observer sees the approved plan read and the lock
    taken (its positive control)."""
    kind = "bound" if bound else "unbound"
    w = _produced_world(bound, "linked-" + kind)
    approval = w["approval_path"]
    folder = os.path.dirname(approval)
    live = cd.load_approval(approval)
    ref, summary = live["plan_ref"], live["summary_ref"]
    approved = os.path.join(folder, ref)
    expect(_same_path(approved, w["resolved_plan"]) and _same_path(folder, w["input_root"]),
           "the approval does not name the approved resolved plan beside it in the input root")
    frozen_copy = os.path.join(w["target"], "_state", "course_draft", "approval_record.yml")
    expect(cd.load_approval(frozen_copy)["plan_ref"] == ref, "the draft's frozen approval names another plan")
    outside = os.path.join(w["work"], "outside-packet")     # a complete byte copy of the packet, outside the input root
    os.makedirs(outside)
    for name in (os.path.basename(approval), ref, summary):
        shutil.copyfile(os.path.join(folder, name), os.path.join(outside, name))
    copy_path = os.path.join(outside, ref)
    expect(_sha(copy_path) == _sha(approved), "the outside copy is not byte-identical to the approved plan")
    canary_dir = os.path.join(w["work"], "canary")
    os.makedirs(canary_dir)
    canary = os.path.join(canary_dir, "canary.yml")
    with open(canary, "wb") as fh:
        fh.write(b"schema_type: canary\nnote: a synthetic canary; any open of this file is what SP33 and SP34 detect\n")
    pinned = {p: _sha(p) for p in [canary] + [os.path.join(outside, n) for n in os.listdir(outside)]}
    skip = ("ja", "dl", "jx")
    ja, dl, jx = (os.path.join(folder, name) for name in skip)
    watch = [approved, approved + ".aside", outside, canary_dir, ja, dl, jx]
    rerender = _seam_args(w, "rerender")

    def through(link):
        return ["draft-render", "--course-root", w["target"], "--input-root", w["input_root"], "--approval",
                link + "\\" + os.path.basename(approval)]
    at_name, escapes, not_exact = ("stands at the approved plan's own name", "escapes its declared root",
                                   "the live approval names plan_ref")
    forms = (
        ("a file symlink at the approved name to a byte-identical copy outside the input root",
         lambda: _linked_at(approved, copy_path), rerender, PLAN_PATH_CHECK, at_name),
        ("a file symlink at the approved name to the approved plan itself, moved aside inside the input root",
         lambda: _linked_at(approved), rerender, PLAN_PATH_CHECK, at_name),
        ("a file symlink at the approved name to a non-plan canary outside the input root",
         lambda: _linked_at(approved, canary), rerender, PLAN_PATH_CHECK, at_name),
        ("the approval path through a directory junction to the packet copy outside the input root",
         contextlib.nullcontext, through("ja"), APPROVAL_PATH_CHECK, escapes),
        ("the approval path through a directory symlink to the packet copy outside the input root",
         contextlib.nullcontext, through("dl"), APPROVAL_PATH_CHECK, escapes),
        ("the live and frozen approvals both naming a traversing reference that ends in the approved name",
         lambda: _both_plan_refs(approval, frozen_copy, "..\\outside-packet\\" + ref), rerender, PLAN_PATH_CHECK,
         not_exact),
        ("the live and frozen approvals both naming a junction reference that ends in the approved name",
         lambda: _both_plan_refs(approval, frozen_copy, "jx\\" + ref), rerender, PLAN_PATH_CHECK, not_exact))
    _junction(ja, outside)
    os.symlink(outside, dl, target_is_directory=True)
    expect(os.path.islink(dl), "no directory symlink was made")
    _junction(jx, outside)
    problems = []
    try:
        for label, form, argv, check, detail in forms:
            before = _sp32_state(w, skip)
            with form():
                proc, attempts = observed_cli(w, argv, watch=watch)
            problems += ["%s: %s" % (label, p) for p in _linked_refused(case_id, w, label, proc, attempts, before,
                                                                        skip, check, detail)]
        changed = sorted(p for p, digest in pinned.items() if _sha(p) != digest)
        expect(not changed, "a canary or the outside packet changed: %s" % changed)
    finally:
        for link in (ja, dl, jx):
            if os.path.lexists(link):
                os.rmdir(link)                  # removes the directory link itself, never what it points at
    expect(not problems, "%d refusal requirement(s) failed:\n    %s" % (len(problems), "\n    ".join(problems)))
    _resolve_layer(case_id, w, approved, copy_path)
    before_events = len(events(w) or [])
    proc, attempts = observed_cli(w, rerender, watch=[approved])
    expect(proc.returncode == 0, "the undone %s rerender was refused: %s" % (kind, _refusal(proc)[-500:]))
    reads = [a for a in attempts if a.get("read") and _same_path(a["args"][0], approved)]
    expect(reads and _took_lock(attempts, w), "the observer did not see the approved plan read and the lock taken")
    expect(events(w)[before_events:] == ["attempt_started", "rerendered"], "the undone rerender's history: %s"
           % events(w)[before_events:])
    print("  cell %s undone: the %s regular-file rerender ran, rc 0, a governed attempt; the observer saw the approved "
          "plan opened for reading %d time(s) and the lock taken" % (case_id, kind, len(reads)))


def sp33():
    _linked_plan("SP33", bound=True)


def sp34():
    _linked_plan("SP34", bound=False)


# =====================================================================================================
# SP11 - plans without the binding
# =====================================================================================================
def sp11():
    work = _scratch_dir("sp-unbound-")
    w = vcd.build_world(work, mode="standard")
    plan = _load_yaml(os.path.join(w["input_root"], w["plan_path"]))
    expect("offering_binding" not in plan, "the unbound fixture plan carries a binding")
    resolved = cd.resolve_plan(plan, w["input_root"])
    expect("offering_binding" not in resolved, "an unbound plan gained a binding key")
    summary = cd.approval_summary_text(resolved)
    expect(UNBOUND_SUMMARY_LINE in summary and "## Where each setting came from" not in summary,
           "an unbound plan's summary changed its wording")
    frozen = cd.load_plan(os.path.join(HISTORICAL, HISTORICAL_PLAN))
    again = cd.resolve_plan({k: v for k, v in frozen.items() if not k.startswith("_")}, HISTORICAL)
    expect(cd.plan_digest(again) == cd.plan_digest(frozen) and cd.plan_digest(frozen).startswith("ada22af7"),
           "the historical epoch no longer re-resolves to its frozen digest")
    for rel in ("records/C:/Windows/win.ini", "records/C:rec.yml", "records/E:/r.yml"):
        expect(coi._safe_rel(rel), "a drive inside a segment passed the record-path rule: %r" % rel)
        refuses(lambda: coi.load_bound_record(w["input_root"], rel), ["names a drive"],
                "a record path naming a drive inside a segment (%s)" % rel)
    for bad in ({"record": {"path": "records/E:/r.yml", "sha256": "0" * 64}},
                {"record": {"path": "records/C:rec.yml", "sha256": "0" * 64}},
                {"record": {"path": "../x.yml", "sha256": "0" * 64}},
                {"record": {"path": "r.yml", "sha256": "0" * 64}, "configuration": {"path": "elsewhere/c.yml",
                                                                                     "sha256": "0" * 64}},
                "not a mapping"):
        broken = dict(plan, offering_binding=bad)
        expect(plan_check.offering_binding_problems(bad), "a malformed binding passed the plan checker: %r" % (bad,))
        refuses(lambda: cd.resolve_plan(broken, w["input_root"]), ["offering_binding"], "a malformed binding")


# =====================================================================================================
# SP12 - the bound summaries
# =====================================================================================================
def _questions(text):
    return [ln for ln in text.splitlines() if ln.strip().endswith("?") and not ln.lstrip().startswith(("-", "*"))
            and not re.match(r"^\s*\d+\.", ln)]


def sp12():
    repo = act_world()
    summaries = {}
    for label in ("P1", "P2", "P4", "P5"):
        w = inputs(KEYS[label], "summary-" + label.lower())
        request_into(repo, w)
        info = cd.prepare_plan("plan.yml", w["input_root"], root=repo)
        with open(info["approval_summary"], encoding="utf-8") as fh:
            summaries[label] = fh.read()
    for label, text in summaries.items():
        expect(_questions(text) == [cd.APPROVAL_QUESTION], "%s asks %s" % (label, _questions(text)))
        expect(not sep_check.scan_text(text), "%s carries governance vocabulary: %s" % (label, sep_check.scan_text(text)[:2]))
        low = text.lower()
        found = [t for t in SUMMARY_TOKENS if t.lower() in low]
        expect(not found, "%s carries machine vocabulary %s" % (label, found))
        expect(not re.search(r"\b[0-9a-f]{40,64}\b", text), "%s carries a hex identifier" % label)
        for topic in ("## Where each setting came from", "- Course:", "- Term and dates:", "- Credits and meetings:",
                      "- Delivery:", "- Outcomes:", "- Unit plan:", "- Starting configuration:", "- Course shape:",
                      "- Sources:", "chosen for this course only and never a default"):
            expect(topic in text, "%s's summary lacks %r" % (label, topic))
        expect(UNBOUND_SUMMARY_LINE not in text, "%s still says the plan carries no such material" % label)
    p1 = summaries["P1"]
    expect('the syllabus ("Term: Fall 2099")' in p1, "P1 does not quote the syllabus for its term")
    expect("- Not produced by this draft: the syllabus asks for \"A semester data project" in p1,
           "P1 does not list the accepted capability gap plainly")
    expect("- Still open, not blocking this plan: Should unit 3 point students" in p1,
           "P1 does not list its open non-blocking question")
    expect("your decision of 2099-08-01" in p1, "P1 does not say which values were the owner's decisions")
    expect("exactly 3 meaningful visuals per ordinary unit" in summaries["P2"],
           "P2 does not state that its two adjustments leave exactly 3 visuals per unit")
    expect("a lab for every unit" in summaries["P4"] and "Labs:" in summaries["P4"],
           "P4 does not say where its labs came from")
    expect("with a companion lab on the units the unit plan chooses" in summaries["P5"],
           "P5 does not state its family shape")
    exception = [ln for ln in p1.splitlines() if ln.startswith("- Unit exception:")]
    expect(exception and all("in the unit plan I proposed from the syllabus" in ln and '("Unit 1' not in ln
                             for ln in exception),
           "P1's unit exception is attributed to an unrelated quote: %s" % exception)
    labs = [ln for ln in summaries["P5"].splitlines() if ln.startswith("- Labs:") and "a lab, placed in" in ln]
    expect(labs and "it rests on explicit curation" in labs[0] and "lab-target adjustment" in labs[0],
           "P5's lab row does not give the lab's own basis and the run-supplied details: %s" % labs)
    _sp12_private_questions(repo)


_GRADING = "\n## Grading\n\n- Homework: 40%\n- Exams: 60%\n"


def _private_facts(record):
    record["facts"] += [
        {"fact_id": "F-hw", "field": "assessment.component", "value": "Homework", "evidence": ["- Homework: 40%"],
         "classification": "private_lms"},
        {"fact_id": "F-hw-w", "field": "assessment.weight", "value": 40, "about": "F-hw",
         "evidence": ["Homework: 40%"], "classification": "private_lms"}]
    return record


def _gap_question(record):
    record = _private_facts(record)
    record["capability_gaps"].append({
        "gap_id": "G-weights", "workflow": "assessment_program", "requirement": ["F-hw-w"],
        "harness_rule": "a synthetic rule for this validation case", "disposition": "open"})
    record["questions"].append({
        "question_id": "Q-weights", "question": "Should the Homework weight stay at 40% or drop to 30% this term?",
        "triage": "non_blocker", "status": "ready_for_human_review", "concerns": {"gap": "G-weights"}})
    return record


def _statement_question(record):
    record = _private_facts(record)
    record["facts"].append({"fact_id": "F-exam-share", "field": "syllabus.statement", "value": "Exams: 60%",
                            "evidence": ["- Exams: 60%"], "classification": "private_lms"})
    record["questions"].append({
        "question_id": "Q-exam-share", "question": "Is the Exams 60% share right, or should exams count 50%?",
        "triage": "non_blocker", "status": "ready_for_human_review", "concerns": {"fields": ["syllabus.statement"]}})
    return record


def _sp12_private_questions(repo):
    """An open question is quoted only when nothing it concerns is above the public ceiling: a question about a gap
    over private material, or about a public-kind field whose entries are private, stays unquoted."""
    for label, mutate in (("a question about a private gap", _gap_question),
                          ("a question about a privately classified field", _statement_question)):
        w = inputs("syn-4101", "summary-private-" + mutate.__name__.strip("_"), record_mutate=mutate,
                   syllabus_append=_GRADING)
        result = derive(repo, w)
        expect(result["status"] == "derived", "%s blocked the plan: %s" % (label, result["blockers"][:3]))
        rows = [r["text"] for r in result["summary_rows"] if r["topic"].startswith("Still open")]
        expect(any("(kept private)" in t for t in rows) and not any("%" in t for t in rows),
               "%s was quoted into the summary: %s" % (label, rows))
        text = _dump(result["request"])
        expect("40%" not in text and "60%" not in text, "%s reached the plan request" % label)
    request_into(repo, w)
    info = cd.prepare_plan("plan.yml", w["input_root"], root=repo)
    with open(info["approval_summary"], encoding="utf-8") as fh:
        summary = fh.read()
    expect("60%" not in summary and "40%" not in summary and "(kept private)" in summary,
           "the approval summary quotes a private question")


# =====================================================================================================
# SP13-SP15 - end to end through the real CLI
# =====================================================================================================
def _end_to_end(key):
    w = e2e(key, "p-" + key)
    before = len(events(w))
    proc = vcd.render_step(w)
    expect(proc.returncode == 0, "draft-render refused %s: %s" % (key, proc.stderr[-800:]))
    expect(events(w)[before:] == ["attempt_started", "rerendered"], "%s's rerender history: %s"
           % (key, events(w)[before:]))
    expect(os.path.isfile(os.path.join(w["target"], "_site", "index.html")), "%s rendered no preview" % key)
    resolved = cd.load_plan(os.path.join(w["input_root"], os.path.basename(w["resolved_plan"])))
    expect(resolved["offering_binding"]["authority"]["kind"] == "ordinary_activation",
           "%s's plan does not bind the owner activation" % key)
    return w


def sp13():
    w = _end_to_end("syn-4101")
    for unit in ("unit-01", "unit-02", "unit-03"):
        expect(os.path.isfile(os.path.join(w["target"], "notes", "%s.qmd" % unit)), "P1 staged no %s notes" % unit)
    expect(not os.path.isdir(os.path.join(w["target"], "labs")), "P1 staged labs")


def sp14():
    w = _end_to_end("syn-1250")
    expect(os.path.isfile(os.path.join(w["target"], "labs", "unit-01.qmd")) and
           not os.path.isdir(os.path.join(w["target"], "notes")), "P4 is not lab-led on disk")


def sp15():
    w = _end_to_end("syn-3350")
    expect(os.path.isfile(os.path.join(w["target"], "notes", "unit-01.qmd")) and
           os.path.isfile(os.path.join(w["target"], "labs", "unit-02.qmd")) and
           not os.path.isfile(os.path.join(w["target"], "labs", "unit-01.qmd")), "P5 is not notes with one companion lab")


# =====================================================================================================
# SP16 - the commands' refusals
# =====================================================================================================
def sp16():
    e2e_mirror()
    w = inputs("syn-4101", "cli-blocked", record_mutate=_without("decisions", "decision_id", "D-config"))
    before = _tree_digest(w["input_root"])
    proc = e2e_cli(["offering-plan-request", "--record", w["record"], "--run-choices", "run_choices.yml",
                    "--input-root", w["input_root"]])
    expect(proc.returncode == 2 and "MISSING_REQUIRED_FIELD at course_draft.starting_configuration" in proc.stderr,
           "a blocked derivation did not refuse by name: %s" % proc.stderr[-400:])
    expect(_tree_digest(w["input_root"]) == before, "a blocked offering-plan-request wrote something")

    def bad_sha(record):
        for d in record["decisions"]:
            if d["decision_id"] == "D-config":
                d["value"]["sha256"] = "0" * 64
        return record
    w = inputs("syn-4101", "cli-findings", record_mutate=bad_sha)
    proc = e2e_cli(["offering-check", "--record", w["record"], "--input-root", w["input_root"]])
    expect(proc.returncode == 1 and "CONFIGURATION_CHOICE" in proc.stdout, "offering-check did not report findings: "
           "rc %s %s" % (proc.returncode, proc.stdout[-300:]))
    w = inputs("syn-4101", "cli-immutable")
    args = ["offering-plan-request", "--record", w["record"], "--run-choices", "run_choices.yml", "--input-root",
            w["input_root"]]
    expect(e2e_cli(args).returncode == 0, "the first request was refused")
    choices = dict(w["choices"], target_root=w["target"] + "-elsewhere")
    _write_yaml(os.path.join(w["input_root"], "run_choices.yml"), choices)
    proc = e2e_cli(args)
    expect(proc.returncode == 2 and "different content" in proc.stderr,
           "a different request under the same plan id was not refused: %s" % proc.stderr[-300:])


# =====================================================================================================
# SP17 - registration (the lab proof's CL14 rule)
# =====================================================================================================
def _direct_imports(path):
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return sorted("scripts/%s.py" % n for n in names if os.path.isfile(os.path.join(HERE, "%s.py" % n)))


def sp17():
    import validate_v3_suite as suite

    def obliged(path):
        return {k for surface, keys, _why in suite.GOVERNANCE_OBLIGATIONS
                if path == surface.rstrip("/") or path.startswith(surface.rstrip("/") + "/") for k in keys}
    rostered = {k for group in (suite.VALIDATORS, suite.CHECK_SELF_TESTS, suite.INTEGRITY) for k, _s, _w in group}
    need = {}
    for script in ("scripts/validate_v3_course_draft_offering_route.py", "scripts/_course_offering_interpretation.py",
                   "scripts/check_course_offering_interpretation.py",
                   "scripts/check_course_draft_starting_configuration.py"):
        need.setdefault(script, set()).add(PROOF_KEY)
        for dep in _direct_imports(os.path.join(ROOT, *script.split("/"))):
            need.setdefault(dep, set()).add(PROOF_KEY)
    for dep in _direct_imports(os.path.join(HERE, "check_course_draft_starting_configuration.py")) \
            + ["scripts/check_course_draft_starting_configuration.py", "starting_configurations/x",
               "examples/course_draft_starting_configuration_fixtures/x", "control_profiles/x", "template_profiles/x"]:
        need.setdefault(dep, set()).add(CONFIG_CHECK_KEY)
    # the offering record's check and proof re-measure every chosen configuration and the profiles it pins
    for surface in ("starting_configurations/x", "control_profiles/x", "template_profiles/x"):
        need.setdefault(surface, set()).update({"course_offering_interpretation", "course_offering_interpretation_check"})
    # the records this proof reads directly or through the kernel's resolution of its worlds
    for record in (coi.ROUTE_PROPOSAL_PATH, "starting_configurations/x", ROUTE_REL + "/x",
                   "examples/course_offering_interpretation_fixtures/cases/x", "examples/course_draft_lab_fixtures/x",
                   "examples/course_draft_fixtures/x", "control_profiles/course_draft_baseline.yml",
                   "control_profiles/course_draft_instructional_lab_baseline.yml",
                   "template_profiles/site_layout.course_family_instructional_labs.yml"):
        need.setdefault(record, set()).add(PROOF_KEY)
    # the offering record's check re-measures the lab syllabi two route records bind, and reads the route authority at
    # both fixed paths in the committed repository (the owner activation standing, no synthetic evaluation authority)
    need.setdefault("examples/course_draft_lab_fixtures/x", set()).update(
        {"course_offering_interpretation", "course_offering_interpretation_check"})
    for rel in coi.ROUTE_AUTHORITY_PATHS.values():
        need.setdefault(rel, set()).update({PROOF_KEY, "course_offering_interpretation_check"})
    lacking = {path: sorted(keys - obliged(path)) for path, keys in need.items() if keys - obliged(path)}
    expect(not lacking, "not obliged: %s" % sorted(lacking.items())[:8])
    unrostered = sorted({k for surface, keys, _w in suite.GOVERNANCE_OBLIGATIONS for k in keys} - rostered)
    expect(not unrostered, "obliged but unrostered: %s" % unrostered)
    expect(PROOF_KEY in rostered and CONFIG_CHECK_KEY in rostered, "the route proof or the configuration check is "
           "not rostered")


# =====================================================================================================
# SP35-SP37 - the ACTUAL owner activation (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001, 2026-09-27)
# =====================================================================================================
ACTUAL_DECISION = {"authority_kind": "ordinary_activation", "status": "ratified", "decision_maker": "Matt Hester",
                   "decision_source": "explicit_decision_in_session", "activated_on": "2026-09-27"}
ACTIVATION_MISSION = "CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001"


def actual_binding():
    """The authority every plan resolved under the ACTUAL committed owner activation binds: its fixed path and the raw
    SHA-256 of the checkout's bytes."""
    rel = coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"]
    return {"kind": "ordinary_activation", "record": rel, "sha256": _sha(os.path.join(ROOT, *rel.split("/")))}


def proposal_binding():
    """The route capability: the committed proposal by path and raw SHA-256."""
    return {"record": coi.ROUTE_PROPOSAL_PATH, "sha256": _sha(os.path.join(ROOT, *coi.ROUTE_PROPOSAL_PATH.split("/")))}


def _mirrored_files(root):
    """{posix relative path: sha256} of every file a byte copy of `root` under vcd.MIRROR_IGNORES carries."""
    ignore = shutil.ignore_patterns(*vcd.MIRROR_IGNORES)
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        skipped = ignore(dirpath, dirnames + filenames)
        dirnames[:] = [d for d in dirnames if d not in skipped]
        for name in filenames:
            if name not in skipped:
                full = os.path.join(dirpath, name)
                out[os.path.relpath(full, root).replace("\\", "/")] = _sha(full)
    return out


def activation_mirror():
    """The ACTUAL-ACTIVATION mirror: a separate disposable byte copy of the checkout that KEEPS the committed owner
    activation. Every file it carries is verified byte-equal to the checkout's when it is built, and it holds no
    synthetic evaluation authority. Production and rerender under the actual record run here only, because the produce
    seam writes its attempt history under its own root; at the actual root the proof only reads."""
    if "actual-mirror" not in _STATE:
        repo = os.path.join(_scratch_dir("sp-actual-"), "repo")
        shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns(*vcd.MIRROR_IGNORES))
        rt.force_writable(repo)
        rt.precompile_into_cache(repo)  # B3: compiled into the bytecode cache folder, never the mirror
        expect(_mirrored_files(repo) == _mirrored_files(ROOT), "the actual-activation mirror is not a byte copy of the "
                                                               "checkout")
        owner = os.path.join(repo, *coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"].split("/"))
        expect(os.path.isfile(owner) and _sha(owner) == actual_binding()["sha256"],
               "the actual-activation mirror does not carry the committed owner activation's bytes")
        expect(not os.path.exists(os.path.join(repo, *coi.ROUTE_AUTHORITY_PATHS["synthetic_evaluation"].split("/"))),
               "the actual-activation mirror carries a synthetic evaluation authority")
        _STATE["actual-mirror"] = repo
    return _STATE["actual-mirror"]


def act_cli(args, env=None, timeout=900):
    """The actual-activation mirror's CLI (a byte copy of the real one), run at the mirror's own root."""
    repo = activation_mirror()
    return world_cli(repo, args, cwd=repo, env=env, timeout=timeout)


def act_events(w):
    """The attempt history of a world produced in the actual-activation mirror."""
    path = os.path.join(activation_mirror(), "_state", "course_draft", "approval_exercises",
                        "%s.yml" % w["approval"]["approval_id"])
    if not os.path.isfile(path):
        return []
    return [e.get("event") for e in _load_yaml(path).get("events") or []]


def root_ledger(w):
    """Where the actual root would hold this world's attempt history, had anything written one there."""
    return os.path.join(ROOT, "_state", "course_draft", "approval_exercises", "%s.yml" % w["approval"]["approval_id"])


def _act_request(w):
    """offering-plan-request in the actual-activation mirror; the request's file name becomes the world's plan."""
    args = ["offering-plan-request", "--record", w["record"], "--run-choices", "run_choices.yml", "--input-root",
            w["input_root"], "--json"]
    proc = act_cli(args)
    expect(proc.returncode == 0, "offering-plan-request refused %s under the actual activation: %s"
           % (w["key"], _refusal(proc)[-600:]))
    made = json.loads(proc.stdout)
    w["plan_path"] = os.path.basename(made["plan_request"])
    return args, made


def _act_plan(w):
    proc = act_cli(["draft-plan", "--plan", w["plan_path"], "--input-root", w["input_root"], "--json"])
    expect(proc.returncode == 0, "draft-plan refused %s under the actual activation: %s"
           % (w["key"], _refusal(proc)[-600:]))
    info = json.loads(proc.stdout)
    w.update(info)
    return info


def _act_approve(w):
    """The one approval, RECORDED through the mirror's draft-approve (the synthetic approver the proof uses)."""
    proc = act_cli(["draft-approve", "--plan", os.path.basename(w["resolved_plan"]), "--input-root", w["input_root"],
                    "--approved-by", APPROVER, "--response", "approved", "--approved-on", "2099-08-20", "--json"])
    expect(proc.returncode == 0, "draft-approve refused %s under the actual activation: %s"
           % (w["key"], _refusal(proc)[-600:]))
    w["approval_path"] = json.loads(proc.stdout)["approval"]
    w["approval"] = _load_yaml(w["approval_path"])
    return w["approval"]


def _act_produce(w):
    return act_cli(["draft-produce", "--plan", os.path.basename(w["resolved_plan"]), "--approval",
                    vcd._approval_name(w), "--bundle", "bundle.yml", "--input-root", w["input_root"]])


def _act_render(w):
    return act_cli(["draft-render", "--course-root", w["target"], "--input-root", w["input_root"], "--approval",
                    vcd._approval_name(w)])


def _act_refused(w, run, needles, label, target_exists):
    """ONE operation in the actual-activation mirror that must refuse for the expected reason, leaving the attempt
    history, the input root and the draft (every file, _state and _site included) byte for byte."""
    before_events = list(act_events(w))
    before_input = _full_digest(w["input_root"])
    before_target = _full_digest(w["target"]) if os.path.isdir(w["target"]) else None
    proc = run()
    text = _refusal(proc)
    expect(proc.returncode != 0, "%s was NOT refused" % label)
    expect(any(n in text for n in needles), "%s refused, but not for %r: %s" % (label, needles, text[-500:]))
    expect(act_events(w) == before_events, "%s: the attempt history changed (%s)"
           % (label, act_events(w)[len(before_events):]))
    expect(_full_digest(w["input_root"]) == before_input, "%s: the input root changed" % label)
    if target_exists:
        expect(_full_digest(w["target"]) == before_target, "%s: the draft changed" % label)
    else:
        expect(not os.path.exists(w["target"]), "%s: a target exists after the refusal" % label)
    return text


def sp35():
    """The ACTUAL owner activation corroborates at the actual root, which this case only reads."""
    want, proposal = actual_binding(), proposal_binding()
    path = os.path.join(ROOT, *want["record"].split("/"))
    with open(path, "rb") as fh:
        expect(b"\r" not in fh.read(), "the committed owner activation carries a carriage return; plans bind its raw "
                                       "digest")
    record = _load_yaml(path)
    problems = coi.validate_route_authority(record, root=ROOT, expected_kind="ordinary_activation")
    expect(not problems, "the committed owner activation does not validate: %s" % problems[:3])
    decided = {key: str(record.get(key)) for key in ACTUAL_DECISION}
    expect(decided == ACTUAL_DECISION, "the owner activation does not record Matt Hester's ratified in-session decision "
                                       "of 2026-09-27: %r" % decided)
    recorder = " ".join(str(record.get("recorded_by") or "").split())
    expect(ACTIVATION_MISSION in recorder and recorder != record.get("decision_maker"),
           "recorded_by does not name the mission's interface as distinct from the decider: %r" % recorder)
    expect(record.get("capability") == proposal, "the owner activation does not bind the committed proposal by path "
                                                 "and raw digest: %r" % record.get("capability"))
    expect(all(v is False for v in (record.get("grants_no_authority") or {}).values())
           and set(record.get("grants_no_authority") or {}) == set(coi.ROUTE_NO_AUTHORITY_KEYS),
           "a grants_no_authority flag of the owner activation is not false")
    read = coi.route_authority({"scope": coi.ORDINARY_SCOPE}, ROOT)
    expect(read == want, "the gate's own read at the actual root returned %r, not %r" % (read, want))
    expect(coi.route_capability(ROOT) == proposal, "the route capability at the actual root is not the proposal's")
    for label in ("P1", "P4", "P5"):
        w = inputs(KEYS[label], "root-" + label.lower())
        result = derive(ROOT, w)
        expect(result["status"] == "derived" and result["authority"] == want and result["capability"] == proposal,
               "%s was not admitted under the actual owner activation at the actual root: %s %s"
               % (label, result.get("authority"), result["blockers"][:2]))
        block = resolve(ROOT, w, result["request"])["offering_binding"]
        expect(block["authority"] == want and block["capability"] == proposal,
               "%s's plan does not resolve bound to the actual record and proposal at the actual root: %s"
               % (label, block.get("authority")))
        print("  cell SP35 %s at the actual root: derived and resolved as ordinary_activation, bound to the owner "
              "activation at %s... and the proposal at %s..." % (label, want["sha256"][:12], proposal["sha256"][:12]))
    synthetic = inputs("syn-4101", "root-synthetic", scope="synthetic_fixture")
    refuses(lambda: derive(ROOT, synthetic), ["only under its synthetic evaluation authority"],
            "a synthetic_fixture record at the actual root, where only the owner activation stands")
    w = inputs("syn-4101", "root-cli")
    before = _full_digest(w["input_root"])
    proc = world_cli(ROOT, ["offering-check", "--record", w["record"], "--input-root", w["input_root"], "--json"],
                     cwd=w["work"], env=WOULD_BE_SWITCHES)
    expect(proc.returncode == 0, "the real CLI's offering-check at the actual root refused: %s" % _refusal(proc)[-400:])
    route = json.loads(proc.stdout)["route"]
    expect(route["admitted"] and route["authority"] == want,
           "with would-be switches set, the real CLI at the actual root reported %s" % route)
    expect(_full_digest(w["input_root"]) == before, "offering-check at the actual root wrote into the input root")


def _actual_end_to_end(label, key):
    """ONE configuration through the mirror's real CLI under the ACTUAL owner activation: check, request, plan, the one
    question, approval, bundle, production, recognition, rerender."""
    cache = "actual-e2e-" + key
    if cache in _STATE:
        return _STATE[cache]
    want, proposal = actual_binding(), proposal_binding()
    w = inputs(key, "actual-" + label.lower())
    proc = act_cli(["offering-check", "--record", w["record"], "--input-root", w["input_root"], "--json"])
    expect(proc.returncode == 0, "offering-check refused %s: %s" % (label, _refusal(proc)[-400:]))
    check = json.loads(proc.stdout)
    expect(check["valid"] and check["route"]["admitted"] and check["route"]["authority"] == want,
           "offering-check did not admit %s under the actual owner activation: %s" % (label, check["route"]))
    args, made = _act_request(w)
    with open(made["plan_request"], "rb") as fh:
        request_bytes = fh.read()
    proc = act_cli(args)
    with open(made["plan_request"], "rb") as fh:
        expect(proc.returncode == 0 and fh.read() == request_bytes,
               "a repeated offering-plan-request for %s was not recognized unchanged: %s" % (label, _refusal(proc)[-300:]))
    at_root = derive(ROOT, w)
    expect(at_root["status"] == "derived" and _load_yaml(made["plan_request"]) == at_root["request"],
           "the request the mirror wrote for %s is not the one derived read-only at the actual root" % label)
    _act_plan(w)
    resolved = cd.load_plan(w["resolved_plan"])
    binding = resolved.get("offering_binding") or {}
    expect(binding.get("authority") == want and binding.get("capability") == proposal,
           "%s's plan binds %r and %r, not the actual owner activation and proposal"
           % (label, binding.get("authority"), binding.get("capability")))
    again = cd.resolve_plan({k: v for k, v in resolved.items() if not k.startswith("_")}, w["input_root"], root=ROOT)
    expect(cd.plan_digest(again) == w["plan_digest"],
           "%s's plan, resolved in the mirror, does not re-resolve identically at the actual root" % label)
    with open(w["approval_summary"], encoding="utf-8") as fh:
        summary = fh.read()
    expect(_questions(summary) == [cd.APPROVAL_QUESTION], "%s's summary asks %s" % (label, _questions(summary)))
    expect("## Where each setting came from" in summary and "chosen for this course only and never a default" in summary,
           "%s's summary does not say where its settings came from" % label)
    found = [t for t in SUMMARY_TOKENS if t.lower() in summary.lower()] + sep_check.scan_text(summary)
    expect(not found, "%s's summary carries machine vocabulary: %s" % (label, found[:3]))
    approval = _act_approve(w)
    expect(approval.get("plan_digest") == w["plan_digest"] and approval.get("approved_by") == APPROVER,
           "%s's approval does not bind the plan the mirror resolved" % label)
    if key in LAB_SHAPES:
        lab_bundle(w, LAB_SHAPES[key])
    else:
        vcd.bundle_step(w, figures=3)
    proc = _act_produce(w)
    expect(proc.returncode == 0, "draft-produce refused %s under the actual activation: %s" % (label, _refusal(proc)[-800:]))
    expect(act_events(w)[-2:] == ["attempt_started", "produced"], "%s's production history: %s" % (label, act_events(w)))
    receipt = _load_yaml(os.path.join(w["target"], "_state", "course_draft", "production_receipt.yml"))
    expect((receipt.get("plan") or {}).get("plan_digest") == w["plan_digest"],
           "%s's receipt does not bind the approved plan, which binds the actual record" % label)
    proc = _act_produce(w)
    expect(proc.returncode == 0 and act_events(w)[-1:] == ["recognized_prior_success"],
           "%s's matching second produce was not recognized: %s" % (label, act_events(w)[-3:]))
    before = len(act_events(w))
    proc = _act_render(w)
    expect(proc.returncode == 0 and act_events(w)[before:] == ["attempt_started", "rerendered"],
           "%s's governed rerender did not complete: %s %s" % (label, act_events(w)[before:], _refusal(proc)[-300:]))
    expect(os.path.isfile(os.path.join(w["target"], "_site", "index.html")), "%s rendered no preview" % label)
    expect(not os.path.exists(root_ledger(w)), "%s: an attempt history appeared under the actual root" % label)
    _STATE[cache] = w
    return w


def sp36():
    mirror = activation_mirror()
    shapes = {
        "P1": lambda t: all(os.path.isfile(os.path.join(t, "notes", "%s.qmd" % u)) for u in ("unit-01", "unit-02",
                                                                                             "unit-03"))
        and not os.path.isdir(os.path.join(t, "labs")),
        "P4": lambda t: os.path.isfile(os.path.join(t, "labs", "unit-01.qmd")) and not os.path.isdir(os.path.join(t,
                                                                                                                 "notes")),
        "P5": lambda t: os.path.isfile(os.path.join(t, "notes", "unit-01.qmd"))
        and os.path.isfile(os.path.join(t, "labs", "unit-02.qmd"))
        and not os.path.isfile(os.path.join(t, "labs", "unit-01.qmd"))}
    for label in ("P1", "P4", "P5"):
        w = _actual_end_to_end(label, KEYS[label])
        expect(shapes[label](w["target"]), "%s's draft does not have its configuration's shape on disk" % label)
        print("  cell SP36 %s under the actual owner activation: checked, requested (recognized on rerun, equal to the "
              "actual root's), planned with one question, approved, produced, recognized, rerendered; the plan binds "
              "%s... and the receipt the plan %s..." % (label, actual_binding()["sha256"][:12], w["plan_digest"][:12]))
    expect(_mirrored_files(mirror) == _mirrored_files(ROOT),
           "the actual-activation mirror's files no longer equal the checkout's after production")


def _act_bound_world(tag):
    """A fresh P1 world in the actual-activation mirror, through request, plan, approval and bundle; nothing produced."""
    w = inputs("syn-4101", tag)
    _act_request(w)
    _act_plan(w)
    _act_approve(w)
    vcd.bundle_step(w, figures=3)
    return w


def sp37():
    want = actual_binding()
    rel = want["record"]
    with open(os.path.join(ROOT, *rel.split("/")), "rb") as fh:
        actual_bytes = fh.read()
    actual = yaml.safe_load(actual_bytes.decode("utf-8"))
    # (a) in a gate-world copy beside a valid synthetic evaluation authority: the actual bytes admit an ordinary record;
    # degraded copies of the actual record refuse an ordinary and a synthetic_fixture record alike, never falling through
    repo = world("actual-degraded", synthetic=True)
    ordinary = inputs("syn-4101", "actual-degraded")
    synthetic = inputs("syn-4101", "actual-degraded-synthetic", scope="synthetic_fixture")
    set_authority(repo, "ordinary_activation", actual_bytes)
    result = derive(repo, ordinary)
    expect(result["status"] == "derived" and result["authority"] == want,
           "the actual bytes at the fixed path did not admit the ordinary record: %s" % result.get("authority"))
    result = derive(repo, synthetic)
    expect(result["status"] == "derived" and result["authority"]["kind"] == "synthetic_evaluation",
           "beside the actual record, the synthetic_fixture record did not go through its own authority: %s"
           % result.get("authority"))
    flags = dict(actual.get("grants_no_authority") or {})
    variants = {
        "a machine decider": dict(actual, decision_maker="the offering route kernel"),
        "a self-recorded decision": dict(actual, recorded_by=actual.get("decision_maker")),
        "another decision source": dict(actual, decision_source="inferred_from_context"),
        "a changed proposal digest": dict(actual, capability={"record": coi.ROUTE_PROPOSAL_PATH, "sha256": "0" * 64}),
        "a flipped flag": dict(actual, grants_no_authority=dict(flags, real_course_run=True)),
        "an unknown key": dict(actual, admits=[]),
        "a missing key": {k: v for k, v in actual.items() if k != "meaning"},
        "a date before the proposal": dict(actual, activated_on="2020-01-01"),
        "unreadable YAML": actual_bytes + b"meaning: [unterminated\n",
        "an empty file": b"",
    }
    try:
        for label, record in variants.items():
            set_authority(repo, "ordinary_activation", record)
            for ww in (ordinary, synthetic):
                refuses(lambda: derive(repo, ww), ["does not validate", "could not be read as YAML"],
                        "the actual owner activation with %s (%s record)" % (label, ww["record"].split("/")[-1]))
    finally:
        set_authority(repo, "ordinary_activation", None)
    print("  cell SP37 degraded copies of the actual record: %d forms, each refusing an ordinary and a synthetic_fixture "
          "record beside a valid synthetic evaluation authority; the actual bytes admitted the ordinary record"
          % len(variants))
    # (b) in the actual-activation mirror: the committed record edited or withdrawn refuses a bound P1 plan's resolution,
    # production and rerender; the exact bytes restore each operation
    mirror = activation_mirror()
    owner = os.path.join(mirror, *rel.split("/"))
    w = _act_bound_world("actual-drift")
    resolved = {k: v for k, v in cd.load_plan(w["resolved_plan"]).items() if not k.startswith("_")}
    drifts = (("edited by one comment", append_comment, ["OFFERING BINDING DRIFT"]),
              ("withdrawn", withdraw, ["not activated in this repository"]))
    for label, fn, needles in drifts:
        with edited(owner, fn):
            refuses(lambda: cd.resolve_plan(resolved, w["input_root"], root=mirror), needles,
                    "resolution with the actual owner activation %s" % label)
            _act_refused(w, lambda: _act_produce(w), needles, "draft-produce with the actual owner activation %s"
                         % label, target_exists=False)
    expect(cd.plan_digest(cd.resolve_plan(resolved, w["input_root"], root=mirror)) == w["plan_digest"],
           "restoring the exact bytes did not restore resolution")
    proc = _act_produce(w)
    expect(proc.returncode == 0 and act_events(w)[-2:] == ["attempt_started", "produced"],
           "restoring the exact bytes did not restore production: %s %s" % (act_events(w), _refusal(proc)[-400:]))
    for label, fn, needles in drifts:
        with edited(owner, fn):
            _act_refused(w, lambda: _act_render(w), needles, "draft-render with the actual owner activation %s" % label,
                         target_exists=True)
    before = len(act_events(w))
    proc = _act_render(w)
    expect(proc.returncode == 0 and act_events(w)[before:] == ["attempt_started", "rerendered"],
           "restoring the exact bytes did not restore the rerender: %s" % act_events(w)[before:])
    expect(_sha(owner) == want["sha256"], "the mirror's owner activation is not the committed bytes after the case")
    expect(_mirrored_files(mirror) == _mirrored_files(ROOT),
           "the actual-activation mirror's files no longer equal the checkout's after the drift cases")
    print("  cell SP37 the actual record edited by one comment and withdrawn, in the actual-activation mirror: each "
          "refused resolution, production and rerender of a bound P1 plan with no history event and the input root and "
          "draft unchanged; the exact bytes restored resolution, production and the rerender")


# =====================================================================================================
# SP38 - grammar 0.3.0 through the route (CURR-STUDIO-SYLLABUS-START-V01-001)
# =====================================================================================================
THIRD_REL = "examples/course_offering_interpretation_fixtures/third_edition"


def third_inputs(tag, revision):
    """A disposable input root holding one third-edition record and every file it binds, at the same relative paths:
    its predecessor, the converted text, the original's byte copy and the consent record; and run choices aimed at this
    world's own target."""
    work = _scratch_dir("sp-3e-%s-" % tag)
    inroot = os.path.join(work, "inputs")
    rel = "%s/records/syn-4301.r%d.yml" % (THIRD_REL, revision)
    record = _load_yaml(os.path.join(ROOT, *rel.split("/")))
    syllabus = record["sources"]["syllabus"]
    for path in sorted({rel, "%s/records/syn-4301.r1.yml" % THIRD_REL, syllabus["path"],
                        syllabus["conversion"]["original"]["path"], record["reading"]["consent"]["path"]}):
        dest = os.path.join(inroot, *path.split("/"))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, *path.split("/")), dest)
    choices = _load_yaml(os.path.join(ROOT, *("%s/run_choices/syn-4301.yml" % THIRD_REL).split("/")))
    target = os.path.join(work, "out", "draft").replace("\\", "/")
    choices["target_root"] = target
    _write_yaml(os.path.join(inroot, "run_choices.yml"), choices)
    return {"work": work, "input_root": inroot, "record": rel, "choices": choices, "target": target}


def sp38():
    repo = act_world()
    first = third_inputs("r1", 1)
    blocked = derive(repo, first)
    codes = sorted({(b["code"], b["where"]) for b in blocked["blockers"]})
    expect(blocked["status"] == "blocked" and ("PROPOSAL_UNDISPOSED", "P-001") in codes
           and ("PROPOSAL_UNDISPOSED", "P-002") in codes, "revision 1's undisposed proposals did not block: %s" % codes)
    before = _tree_digest(first["input_root"])
    proc = world_cli(repo, ["offering-plan-request", "--record", first["record"], "--run-choices", "run_choices.yml",
                            "--input-root", first["input_root"], "--json"], repo)
    refusal = json.loads(proc.stdout or "{}")
    structured = sorted({(b.get("code"), b.get("where")) for b in refusal.get("blockers") or []})
    expect(proc.returncode == 2 and refusal.get("refused") is True and structured == codes
           and "PROPOSAL_UNDISPOSED at P-001" in refusal.get("error", ""),
           "the CLI's refusal does not carry the blockers as structured codes: %s" % proc.stdout[-600:])
    expect(_tree_digest(first["input_root"]) == before, "a blocked offering-plan-request wrote something")
    second = third_inputs("r2", 2)
    derived = derive(repo, second)
    expect(derived["status"] == "derived" and derived["request"]["syllabus"]["path"].endswith(".converted.txt"),
           "revision 2 did not derive a plan bound to the converted text: %s" % derived["blockers"][:3])
    proc = world_cli(repo, ["offering-plan-request", "--record", second["record"], "--run-choices", "run_choices.yml",
                            "--input-root", second["input_root"], "--json"], repo)
    expect(proc.returncode == 0, "offering-plan-request refused revision 2: %s" % proc.stdout[-600:])
    plan_id = second["choices"]["plan_id"]
    proc = world_cli(repo, ["draft-plan", "--plan", "%s.yml" % plan_id, "--input-root", second["input_root"], "--json"],
                     repo)
    expect(proc.returncode == 0 and json.loads(proc.stdout).get("plan_digest"),
           "the kernel did not resolve the plan bound to a 0.3.0 reading: %s" % (proc.stdout or proc.stderr)[-600:])


# =====================================================================================================
# SP39 - left-out requirements that read the same take one line (CURR-HARNESS-V1-UX-POLISH-001)
# =====================================================================================================
def _private_gaps(record):
    """Two more syllabus requirements, both kept private, left out by the owner decision that leaves the project out."""
    record = _private_facts(record)
    for gap, fact in (("G-homework", "F-hw"), ("G-homework-weight", "F-hw-w")):
        record["capability_gaps"].append({
            "gap_id": gap, "workflow": "course_draft", "requirement": [fact],
            "harness_rule": "a synthetic rule for this validation case", "disposition": "proceed_without",
            "decision": "D-project"})
    next(d for d in record["decisions"] if d["decision_id"] == "D-project")["disposes"] += ["G-homework",
                                                                                            "G-homework-weight"]
    return record


def sp39():
    repo = act_world()
    w = inputs(KEYS["P1"], "left-out", record_mutate=_private_gaps, syllabus_append=_GRADING)
    request_into(repo, w)
    info = cd.prepare_plan("plan.yml", w["input_root"], root=repo)

    def left_out():
        with open(info["approval_summary"], encoding="utf-8") as fh:
            return [ln for ln in fh.read().splitlines() if ln.startswith("- Not produced by this draft:")]

    tail = "(kept private), which this draft does not produce, as you decided on 2099-08-01."
    one = "- Not produced by this draft: a syllabus requirement " + tail
    counted = left_out()
    expect(len(counted) == 2 and 'the syllabus asks for "A semester data project' in counted[0]
           and counted[1] == "- Not produced by this draft: 2 syllabus requirements " + tail,
           "two requirements whose lines read the same do not take one line with their count: %s" % counted)
    # the same plan's summary as it was written before, one line each: an approval may already bind those bytes
    resolved = _load_yaml(info["resolved_plan"])
    earlier = cd.approval_summary_text(resolved, each_open_row=True).rstrip() + "\n"
    names = sorted(os.listdir(w["input_root"]))
    os.unlink(info["approval_template"])
    with open(info["approval_summary"], "w", encoding="utf-8", newline="\n") as fh:
        fh.write(earlier)
    written = _sha(info["approval_summary"])
    again = cd.prepare_plan("plan.yml", w["input_root"], root=repo)
    expect(left_out() == counted[:1] + [one, one] and _sha(info["approval_summary"]) == written
           and again["summary_sha256"] == written
           and _load_yaml(again["approval_template"])["summary_sha256"] == written
           and sorted(os.listdir(w["input_root"])) == names,
           "a summary written with one line for each requirement was not recognized as it stands")
    with open(info["approval_summary"], "a", encoding="utf-8", newline="\n") as fh:
        fh.write("One more line.\n")
    refuses(lambda: cd.prepare_plan("plan.yml", w["input_root"], root=repo), ["already exists"],
            "a summary that differs in any other way")
    # a plan that leaves out one requirement reads exactly as it did
    plain = inputs(KEYS["P1"], "left-out-one")
    bound = resolve(repo, plain, request_into(repo, plain))
    expect(cd.approval_summary_text(bound) == cd.approval_summary_text(bound, each_open_row=True),
           "a plan that leaves out one requirement changed its summary")


# =====================================================================================================
TESTS = (("SP01", "the committed surface holds only the owner activation and no relabelling switch", sp01),
         ("SP02", "no route authority: an ordinary record derives and writes nothing", sp02),
         ("SP03", "the owner activation admits; invalid ones refuse and never fall through", sp03),
         ("SP04", "synthetic evaluation admits only its exact synthetic pairs", sp04),
         ("SP05", "starting configurations: sound, forbidden settings, drift and substitution", sp05),
         ("SP06", "one complete, deterministic, private-safe request per configuration", sp06),
         ("SP07", "blocked results name what is open", sp07),
         ("SP08", "the binding refuses drift and disagreement at resolution", sp08),
         ("SP09", "the binding refuses drift at production and revision, before any write", sp09),
         ("SP10", "the binding refuses drift at rerender, before its attempt", sp10),
         ("SP11", "plans without the binding resolve and summarize as before", sp11),
         ("SP12", "bound summaries say where each value came from, with one question", sp12),
         ("SP13", "P1 notes only, end to end through the real CLI", sp13),
         ("SP14", "P4 lab-led, end to end", sp14),
         ("SP15", "P5 notes with a companion lab, end to end", sp15),
         ("SP16", "the commands refuse blocked, invalid, and conflicting requests", sp16),
         ("SP17", "suite registration and obligations", sp17),
         ("SP21", "record drift refuses at resolution, production, revision and rerender, attempting no write", sp21),
         ("SP22", "configuration drift refuses at the four seams, attempting no write", sp22),
         ("SP23", "syllabus drift refuses at the four seams, attempting no write", sp23),
         ("SP24", "a changed record-backed plan field refuses at the four seams, attempting no write", sp24),
         ("SP25", "the offering comparison itself refuses a disagreeing field that its approval agrees with", sp25),
         ("SP26", "a change after the checks made before the lock is refused under the lock", sp26),
         ("SP27", "a withdrawn route authority refuses at the four seams, attempting no write", sp27),
         ("SP28", "lock ownership stands for a bound plan while a dead run's lock stands", sp28),
         ("SP29", "a record-backed field written as null refuses at the four seams, attempting no write", sp29),
         ("SP30", "a removed record-backed field refuses at the four seams, attempting no write", sp30),
         ("SP31", "a record-backed field of the wrong structured type refuses at the four seams, attempting no write",
          sp31),
         ("SP32", "a rerender never opens a plan reference that is not the approved one", sp32),
         ("SP33", "a bound rerender opens the approved plan only at its permitted path; links are refused unopened",
          sp33),
         ("SP34", "an unbound rerender opens the approved plan only at its permitted path; links are refused unopened",
          sp34),
         ("SP35", "the actual owner activation corroborates at the actual root, which is only read", sp35),
         ("SP36", "P1, P4 and P5 end to end under the actual owner activation, in a byte-verified copy", sp36),
         ("SP37", "degraded, edited and withdrawn forms of the actual owner activation refuse; no fall-through", sp37),
         ("SP38", "grammar 0.3.0: undisposed proposals block by name with structured codes; dispositions derive a plan "
                  "the kernel resolves", sp38),
         ("SP39", "left-out requirements that read the same take one line with their count; a summary written before, "
                  "with one line for each, is recognized and never rewritten", sp39))


def _git_status():
    proc = subprocess.run(["git", "--no-optional-locks", "-C", ROOT, "status", "--porcelain"], capture_output=True,
                          text=True)
    return proc.stdout


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    known = {cid for cid, _n, _f in TESTS}
    unknown = sorted(set(argv) - known - {"SP20"})
    if unknown:
        print("unknown case id(s): %s" % unknown)
        return 2
    selected = [t for t in TESTS if not argv or t[0] in argv]
    before_tree, before_status = _tree_digest(ROOT), _git_status()
    try:
        for cid, name, fn in selected:
            _cases.positive(cid, name, fn)
    finally:
        vcd.discard_mirror()
        for work in _STATE.get("works", []):
            rt.force_writable(work)
            scratch.discard(work)
    after_tree, after_status = _tree_digest(ROOT), _git_status()
    if before_tree == after_tree and before_status == after_status:
        _cases.ok("SP20", "zero writes: the repository tree digest and git status are unchanged")
    else:
        changed = sorted(set(before_tree.items()) ^ set(after_tree.items()))[:6]
        _cases.fail("SP20", "zero writes", "the repository changed: %s; status %r -> %r"
                    % (changed, before_status[:200], after_status[:200]))
    print("cases: %d" % COUNT[0])
    for e in ERRORS:
        print("  ERROR: %s" % e[:600])
    print("RESULT: %d ERROR" % len(ERRORS))
    print("VERDICT: %s" % ("OK (evidence, not certification)" if not ERRORS else "FAIL"))
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
