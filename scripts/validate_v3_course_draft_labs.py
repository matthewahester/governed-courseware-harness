#!/usr/bin/env python3
"""validate_v3_course_draft_labs — the public instructional-lab family of the Course Draft kernel.

Evidence, not certification. This validator proves the family's boundaries on wholly synthetic fixtures
(examples/course_draft_lab_fixtures/) in disposable worlds. Since 2026-09-26 the committed repository carries
Matt Hester's owner activation (decisions/authoring/course_draft_instructional_lab_activation.yml), and the
kernel's gate reads an owner activation FIRST and never falls through to synthetic authority. Every world below
is a byte copy of the checkout, so each one states which authority it carries:

  * the SYNTHETIC-EVALUATION mirror: the Course Draft validator's byte-for-byte repository MIRROR and its CLI/world
    helpers (imported, not copied), with the owner activation REMOVED from it and the synthetic evaluation
    authority copied from its committed fixture source into THAT MIRROR ONLY. The produce seam has no root
    parameter, so every synthetic lifecycle case (CL04-CL12, CL15, CL16) drives the mirror's own canonical root
    and keeps the meaning it had before the activation;
  * the GATE world: a separate disposable copy for resolution-level authority experiments, built with NO
    authority (the owner activation removed); each case writes exactly the records it needs;
  * the ACTIVATION mirror: a second disposable byte copy that keeps the ACTUAL committed owner activation, verified
    byte-equal to the checkout's with every script and bound record, and carries no synthetic authority. CL18 and
    CL19 produce and rerender there; their plans and approvals go through the REAL CLI at the ACTUAL root, whose
    plan and approval steps write only into the world's input root.

The committed repository never holds a synthetic evaluation authority (CL01). Nothing here executes student code:
CL09 proves the render executes none. The runnable examples are verified by a separate, named validation action
outside this validator (the mission's evidence tools), never as a side effect of rendering.

The real tracked tree is hashed before and after (TREE).

COVERAGE:
  CL01  the COMMITTED repository carries exactly one lab authority, the owner activation, which validates against
        the committed proposal; no synthetic authority stands there; the proposal validates as proposed (never
        ratified); with the owner activation removed from a disposable execution copy, the real CLI run from that
        copy refuses a lab plan as not activated before writing anything; and every other lab/workshop-shaped
        family id still stops as unhomed at the actual root, under the actual activation
  CL02  the synthetic evaluation authority admits exactly its two synthetic (syllabus digest, course id)
        pairs; another syllabus or course id refuses; a tampered, withdrawn, human-claiming, or real-syllabus
        synthetic authority refuses; a resolved plan binds authority, proposal, and lab baseline by digest
  CL03  the owner-activation gate, exercised in the gate world with a synthetic test identity, starting from NO
        authority: with none an ordinary plan refuses as not activated; a well-formed activation admits it; a
        machine decider, a flipped grant, a stale proposal digest, or an unknown key refuses; an invalid
        activation never falls through to synthetic authority
  CL04  the plan grammar and site gate refuse before any write: closed lab keys, role/families mismatch,
        family without labs and labs without family, graded or executable download names, missing reasons,
        interpolation hazards, the notes baseline in the lab slot, the lab layout on a notes-only plan, the
        lab baseline in a notes-only plan's notes-baseline slot, the standing layout on a lab plan
  CL05  the plain-language summaries show the note/lab inventory, purposes, workload, setup, files,
        deviations, and the synthetic-evaluation qualification, ask exactly one question, and carry no
        machine vocabulary; a notes-only summary carries no lab text
  CL06  a LAB-LED course end to end through the real CLI: no notes scaffold, lab pages and downloads staged
        byte-preserved, closed routes, Labs navigation, lab-aware schedule and landing, downloads copied
        (never rendered) into the preview, working download links, receipt and lab records, idempotent
        recognition, and a governed rerender
  CL07  a MIXED course end to end: notes under the unchanged notes baseline, one companion lab linked from
        its notes, Notes + Labs + Resources navigation, and the same staging and render guarantees
  CL08  bounded revision and exact recovery keep the plan/approval/bundle/receipt bindings: a revised download
        swaps in under the unchanged approval with lineage, an unplanned download refuses the revision
        without touching the draft, and a lost lab draft is rebuilt byte-identically
  CL09  rendering executes NO supplied student code: sentinel-writing R, Quarto and page code leave no
        sentinel after production and rerender, and no download is rendered
  CL10  bundle refusals before any write: missing/extra/mismatched lab pages and downloads, tampered bytes and
        sizes, unsafe destinations and a junction-backed source, disallowed suffixes, executable/archive/
        binary content, unmanifested files, private/graded and governance content, undeclared addresses, page
        grammar, weak or missing lab obligations, a lab bundle under a notes-only plan, and (corrective V01-002)
        malformed CSV quoting and lab pages linking notes a lab-led course lacks or sibling labs it lacks, refused
        before any attempt begins
  CL11  drift after approval refuses at produce and rerender: a changed lab inventory, lab baseline, lab site
        profile, proposal, or a withdrawn authority; and (corrective V01-002) on produced lab-led and mixed drafts,
        a comment-only edit, a withdrawal, a same-id/version substitute, or a relocated identical copy of the lab
        baseline or the lab layout (its stylesheet unchanged) refuses the rerender before its attempt begins, with
        no preview change and no ledger event, and restoring the exact bytes rerenders
  CL12  the render boundary and the public/private scans at unit level: a render list that could match a
        download, a staged site with a rendered, extra, missing, or altered download, and a governance term
        in a staged or rendered download all refuse
  CL13  the surface stays closed: no CLI flag, parameter, or environment switch relabels work as synthetic;
        the kernel never reads the fixture authority source; the historical ratification and the selected
        profiles are untouched by the candidate's records; the neutral standing record carries no family
        requirement and the neutral lab successors pin its stylesheet by the same digest (2026-12-12)
  CL14  (corrective V01-002) every direct dependency of the lab module, checker, and validator (by AST) and every
        record they read obliges the lab proof, and the checker's own dependencies oblige its self-test too, in
        the suite's GOVERNANCE_OBLIGATIONS under the suite's own path rule; every obliged key is rostered
  CL15  (corrective V01-002) internal notes/lab page links close against the pages the course produces: a notes
        page linking a companion lab its unit lacks and a lab page linking notes of a unit that does not exist
        refuse before any attempt; the kernel's plan-bound check and the standalone structural check each refuse
        on their own; anchors, fragments, cross-family and sibling links, overviews and navigation routes produce
        and rerender; and the render boundary refuses a rendered site that disagrees with the source-to-output
        route mapping (a missing rendered page, a dead link target, a link that reaches no file)
  CL16  (corrective V01-002) well-formed CSV quoting under the standard dialect - quoted commas, doubled quotes,
        an embedded newline, CRLF endings - is admitted through production and staged and copied byte-identical
  CL17  (activation, 2026-09-26) the ACTUAL committed owner activation corroborates: it records Matt Hester's
        ratified in-session decision of 2026-09-26 and binds the committed proposal by digest; the real gate at the
        actual root admits both synthetic fixture plans and an ordinary course id as ordinary_activation bound to
        the record's raw digest, with no synthetic qualification; and the real CLI at the actual root binds it even
        with would-be synthetic switches in its environment, while the same switches relabel nothing in the gate
        world with no authority. (It reads no record CL14 does not register: the lab contract and check versions
        are corroborated by the mission's evidence tools, not here.)
  CL18  (activation) under the ACTUAL owner activation, a lab-led and a mixed course on wholly synthetic content:
        draft-plan and draft-approve through the real CLI at the actual root (writing only into the world's input
        root), one approval question and no synthetic qualification, then production, idempotent recognition and a
        governed rerender in the activation mirror, with the receipt binding the actual record by digest
  CL19  (activation) owner records derived from the ACTUAL record refuse when malformed, drifted (edited or
        withdrawn after resolution, at resolution, production and rerender), or bound to a changed proposal; an
        invalid owner record beside a valid synthetic authority never falls through; restoring the exact bytes
        restores resolution, production and rerender
"""
import contextlib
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
import _course_draft_labs as labs  # noqa: E402
import _scratch as scratch  # noqa: E402
import _validator_runtime as rt  # noqa: E402
import authoring_cli  # noqa: E402  (parser inspection only)
import check_course_draft_lab as lab_check  # noqa: E402
import check_course_draft_public_separation as sep_check  # noqa: E402
import check_course_draft_runtime_records as rr_check  # noqa: E402
import validate_v3_course_draft as vcd  # noqa: E402  (the mirror harness and world helpers, imported)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB_FIX = os.path.join(ROOT, "examples", "course_draft_lab_fixtures")
SYNTHETIC_SOURCE = os.path.join(ROOT, *lab_check.SYNTHETIC_AUTHORITY_SOURCE.split("/"))
AUTHORITY = lab_check.AUTHORITY_PATHS
APPROVER = "Casey Human Owner"

RESULTS = []
_cases = rt.CaseRecorder(RESULTS, key="id", wrapper_name="kind")
case = _cases.case
_load_yaml = rt.load_yaml
_write_yaml = vcd._write_yaml
_sha = rt.sha256_file
_tree_digest = functools.partial(rt.tree_digest, unreadable=rt.RAISE)


def _force_rm(path):
    if os.path.exists(path):
        rt.force_writable(path)
        shutil.rmtree(path, ignore_errors=True)


# =====================================================================================================
# WORLDS
# =====================================================================================================
_STATE = {}


def lab_mirror():
    """The Course Draft validator's mirror as a SYNTHETIC-EVALUATION world: the owner activation the checkout
    carries is removed from THIS disposable mirror, and the synthetic evaluation authority is planted in it ONLY.
    The gate reads an owner activation first and never falls through, so a mirror that kept it would silently turn
    every synthetic lifecycle case into an ordinary one."""
    mirror = vcd.mirror_root()
    if not _STATE.get("planted"):
        activation = os.path.join(mirror, *AUTHORITY["ordinary_activation"].split("/"))
        if os.path.exists(activation):
            os.unlink(activation)
        if os.path.exists(activation):
            raise AssertionError("the synthetic-evaluation mirror still carries the owner activation")
        dest = os.path.join(mirror, *AUTHORITY["synthetic_evaluation"].split("/"))
        shutil.copyfile(SYNTHETIC_SOURCE, dest)
        _STATE["planted"] = _sha(dest)
    return mirror


def gate_root():
    """A separate disposable copy of the repository for resolution-level authority experiments. It is built with
    NO authority (the owner activation the checkout carries is removed from the copy); each case writes exactly
    the authority records it needs."""
    if "gate" not in _STATE:
        work = str(scratch.new_scratch_dir(prefix="cdl-gate-"))
        repo = os.path.join(work, "repo")
        shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns(*vcd.MIRROR_IGNORES))
        rt.force_writable(repo)
        rt.precompile_into_cache(repo)  # B3: compiled into the bytecode cache folder, never the mirror
        activation = os.path.join(repo, *AUTHORITY["ordinary_activation"].split("/"))
        if os.path.exists(activation):
            os.unlink(activation)
        if os.path.exists(activation):
            raise AssertionError("the gate world still carries the owner activation")
        _STATE["gate"] = repo
        _STATE["gate_work"] = work
    return _STATE["gate"]


def _mirrored_files(root):
    """{posix relative path -> sha256} of every file a byte copy of `root` under vcd.MIRROR_IGNORES carries."""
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
    """A second disposable byte copy of the checkout, kept as an ORDINARY world: it carries the ACTUAL committed
    owner activation and no synthetic evaluation authority, and every file it holds (scripts, the activation, the
    proposal, the profiles) is verified byte-equal to the checkout's when it is built. Production and rerender
    under the actual activation run here, because the produce seam writes its attempt history under its own root."""
    if "activation_mirror" not in _STATE:
        work = str(scratch.new_scratch_dir(prefix="cdl-act-"))
        mirror = os.path.join(work, "repo")
        shutil.copytree(ROOT, mirror, ignore=shutil.ignore_patterns(*vcd.MIRROR_IGNORES))
        rt.force_writable(mirror)
        rt.precompile_into_cache(mirror)  # B3: compiled into the bytecode cache folder, never the mirror
        _STATE["activation_mirror"] = mirror
        _STATE["activation_work"] = work
        if _mirrored_files(mirror) != _mirrored_files(ROOT):
            raise AssertionError("the activation mirror is not a byte copy of the checkout")
        if not os.path.isfile(os.path.join(mirror, *AUTHORITY["ordinary_activation"].split("/"))) \
                or os.path.exists(os.path.join(mirror, *AUTHORITY["synthetic_evaluation"].split("/"))):
            raise AssertionError("the activation mirror does not carry exactly the owner activation")
    return _STATE["activation_mirror"]


def activation_cli(args, timeout=900):
    """The activation mirror's CLI (a byte copy of the real one), run at the mirror's own root."""
    mirror = activation_mirror()
    return subprocess.run([sys.executable, "-B", os.path.join(mirror, "scripts", "authoring_cli.py")] + list(args),
                          capture_output=True, text=True, cwd=mirror, timeout=timeout)


def real_cli(args, cwd, env=None, timeout=900):
    """The REAL CLI of the checkout under validation, at its ACTUAL root. Only the plan and approval steps run this
    way: prepare_plan and record_approval write into the world's input root and nothing under the kernel's root."""
    return subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "authoring_cli.py")] + list(args),
                          capture_output=True, text=True, cwd=cwd, env=env, timeout=timeout)


def activation_events(world):
    """The attempt history of a world produced in the activation mirror."""
    path = os.path.join(activation_mirror(), "_state", "course_draft", "approval_exercises",
                        "%s.yml" % world["approval"]["approval_id"])
    if not os.path.isfile(path):
        return []
    return [e.get("event") for e in _load_yaml(path).get("events") or []]


def root_ledger(world):
    """Where the actual root would hold this world's attempt history, had anything written one there."""
    return os.path.join(ROOT, "_state", "course_draft", "approval_exercises",
                        "%s.yml" % world["approval"]["approval_id"])


def set_authority(root, kind, record):
    """Write (record) or remove (None) one authority file in a disposable repository copy."""
    path = os.path.join(root, *AUTHORITY[kind].split("/"))
    if record is None:
        if os.path.exists(path):
            os.unlink(path)
        return None
    if isinstance(record, (bytes, bytearray)):
        with open(path, "wb") as fh:
            fh.write(record)
    else:
        _write_yaml(path, record)
    return path


def synthetic_record():
    return _load_yaml(SYNTHETIC_SOURCE)


def ordinary_record(root):
    """A well-formed owner activation SHAPE for disposable gate worlds only (synthetic test identity)."""
    return {"schema_type": lab_check.AUTHORITY_SCHEMA, "authority_id": "cdl-activation-gate-test",
            "authority_kind": "ordinary_activation", "status": "ratified",
            "recorded_by": "validation recording interface (disposable gate world)",
            "decision_maker": APPROVER, "decision_source": "explicit_decision_in_session",
            "activated_on": "2099-01-01",
            "capability": {"record": lab_check.PROPOSAL_PATH,
                           "sha256": _sha(os.path.join(root, *lab_check.PROPOSAL_PATH.split("/")))},
            "grants_no_authority": {k: False for k in lab_check.AUTHORITY_NO_AUTHORITY_KEYS},
            "meaning": "a disposable gate-world activation shape; not an activation of anything real"}


def fixture_plan(shape):
    return _load_yaml(os.path.join(LAB_FIX, "plan.%s.yml" % shape))


def new_world(shape, tag, plan_mutate=None):
    work = str(scratch.new_scratch_dir(prefix="cdl-%s-" % tag))
    inroot = os.path.join(work, "inputs")
    os.makedirs(inroot)
    plan = fixture_plan(shape)
    name = plan["syllabus"]["path"]
    shutil.copyfile(os.path.join(LAB_FIX, name), os.path.join(inroot, name))
    target = os.path.join(work, "out", "draft").replace("\\", "/")
    plan["target_root"] = target
    if plan_mutate is not None:
        plan = plan_mutate(plan) or plan
    _write_yaml(os.path.join(inroot, "plan.yml"), plan)
    return {"work": work, "input_root": inroot, "target": target, "plan_path": "plan.yml", "shape": shape}


def plan_cli(world):
    return vcd.mirror_cli(["draft-plan", "--plan", world["plan_path"], "--input-root", world["input_root"],
                           "--json"])


def plan_ok(world):
    lab_mirror()
    return vcd.plan_step(world)


def rebind(entry, inroot):
    path = os.path.join(inroot, *str(entry["source"]).split("/"))
    entry["sha256"] = _sha(path)
    entry["bytes"] = os.path.getsize(path)
    return entry


def lab_bundle(world, mutate=None):
    """Copy the committed bundle root into the world's input root, rebind the manifest to this world's
    resolved plan, and apply one optional mutation (which may edit files and rebind them)."""
    manifest = _load_yaml(os.path.join(LAB_FIX, "bundle.%s.clean.yml" % world["shape"]))
    root = manifest["bundle_root"]
    dest = os.path.join(world["input_root"], root)
    _force_rm(dest)
    shutil.copytree(os.path.join(LAB_FIX, root), dest)
    rt.force_writable(dest)
    manifest["plan_ref"] = os.path.basename(world["resolved_plan"])
    manifest["plan_digest"] = world["plan_digest"]
    if mutate is not None:
        manifest = mutate(manifest, world["input_root"]) or manifest
    _write_yaml(os.path.join(world["input_root"], "bundle.yml"), manifest)
    world["bundle_path"] = os.path.join(world["input_root"], "bundle.yml")
    return manifest


def approved_world(shape, tag, plan_mutate=None):
    world = new_world(shape, tag, plan_mutate)
    plan_ok(world)
    world["approval"] = vcd.approve_step(world, approver=APPROVER, approved_on="2099-08-20")
    return world


def produced_world(shape, tag):
    key = "produced-%s-%s" % (shape, tag)
    if key not in _STATE:
        world = approved_world(shape, tag)
        lab_bundle(world)
        proc = vcd.produce_step(world)
        if proc.returncode != 0:
            raise AssertionError("the clean %s world did not produce: %s %s"
                                 % (shape, proc.stdout[-1500:], proc.stderr[-1500:]))
        _STATE[key] = world
    return _STATE[key]


def ordinary_world(shape, tag, env=None):
    """A wholly synthetic world planned and approved under the ACTUAL owner activation: draft-plan and draft-approve
    through the REAL CLI at the ACTUAL root (both write only into the world's input root), the approval recorded
    for the synthetic approver in the world's own input root."""
    world = new_world(shape, tag)
    proc = real_cli(["draft-plan", "--plan", world["plan_path"], "--input-root", world["input_root"], "--json"],
                    cwd=world["work"], env=env)
    if proc.returncode != 0:
        raise AssertionError("the real CLI did not resolve the %s plan under the owner activation: %s %s"
                             % (shape, proc.stdout[-800:], proc.stderr[-800:]))
    world.update(json.loads(proc.stdout))
    proc = real_cli(["draft-approve", "--plan", os.path.basename(world["resolved_plan"]), "--input-root",
                     world["input_root"], "--approved-by", APPROVER, "--response", "approved", "--approved-on",
                     "2099-08-20", "--json"], cwd=world["work"])
    if proc.returncode != 0:
        raise AssertionError("the real CLI did not record the %s approval: %s %s"
                             % (shape, proc.stdout[-800:], proc.stderr[-800:]))
    world["approval_path"] = json.loads(proc.stdout)["approval"]
    world["approval"] = _load_yaml(world["approval_path"])
    return world


def ordinary_produce(world):
    return activation_cli(["draft-produce", "--plan", os.path.basename(world["resolved_plan"]), "--approval",
                           os.path.basename(world["approval_path"]), "--bundle", "bundle.yml", "--input-root",
                           world["input_root"]])


def ordinary_render(world):
    return activation_cli(["draft-render", "--course-root", world["target"], "--input-root", world["input_root"],
                           "--approval", os.path.basename(world["approval_path"])])


def ordinary_produced_world(shape, tag):
    key = "ordinary-%s-%s" % (shape, tag)
    if key not in _STATE:
        world = ordinary_world(shape, tag)
        lab_bundle(world)
        proc = ordinary_produce(world)
        if proc.returncode != 0:
            raise AssertionError("the %s world did not produce under the owner activation: %s %s"
                                 % (shape, proc.stdout[-1500:], proc.stderr[-1500:]))
        _STATE[key] = world
    return _STATE[key]


def staged_files(target):
    out = set()
    for dirpath, dirnames, filenames in os.walk(target):
        rel_dir = os.path.relpath(dirpath, target).replace("\\", "/")
        if rel_dir.split("/")[0] in ("_site", "_state"):
            dirnames[:] = []
            continue
        for name in filenames:
            out.add(name if rel_dir == "." else rel_dir + "/" + name)
    return out


def events(world):
    return vcd._ledger_events(world["approval"]["approval_id"]) or []


def refusal(world, run, needles, label, problems, expect_target=False, no_attempt=False, history=None):
    """Run one refusing operation and assert it refused FOR the named reason, before any write. With no_attempt,
    also assert the refusal landed before any attempt began: the attempt history gained no event at all. `history`
    reads the world's attempt history (default: the synthetic-evaluation mirror's)."""
    history = history or events
    before_events = list(history(world)) if world.get("approval") else []
    before_tree = _tree_digest(world["target"]) if os.path.isdir(world["target"]) else None
    proc = run(world)
    out = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode == 0:
        problems.append("%s: was NOT refused" % label)
        return out
    if needles and not any(n in out for n in needles):
        problems.append("%s: refused, but not for the expected reason %r: %s" % (label, needles, out[-500:]))
    if not expect_target and os.path.exists(world["target"]):
        problems.append("%s: a target tree exists after the refusal" % label)
    if expect_target and (_tree_digest(world["target"]) if os.path.isdir(world["target"]) else None) != before_tree:
        problems.append("%s: the existing draft changed" % label)
    if world.get("approval") and list(history(world)) != before_events \
            and not all(e in ("attempt_started", "attempt_failed") for e in history(world)[len(before_events):]):
        problems.append("%s: the attempt history gained a success event" % label)
    if no_attempt and world.get("approval") and list(history(world)) != before_events:
        problems.append("%s: the refusal came after an attempt began (%s), not before it"
                        % (label, history(world)[len(before_events):]))
    return out


def resolve_in(root, world, plan=None):
    """Resolve a plan with the REAL kernel against a disposable repository copy: (resolved, None) or
    (None, refusal message)."""
    plan = plan if plan is not None else _load_yaml(os.path.join(world["input_root"], "plan.yml"))
    try:
        return cd.resolve_plan(plan, world["input_root"], root=root), None
    except cd.art.AuthoringRuntimeError as exc:
        return None, str(exc)


# =====================================================================================================
# CL01 — the committed authority posture, and the inactive state in a disposable execution copy
# =====================================================================================================
@case("CL01", "the committed repository carries exactly the owner activation and no synthetic authority; with the "
              "activation removed from an execution copy, the real CLI refuses a lab plan; other lab ids stay "
              "unhomed")
def cl01():
    problems = []
    # (a) the committed posture: exactly one lab authority record outside the fixtures, the owner activation, and it
    # validates against the committed proposal; the synthetic evaluation authority never stands here
    activation_path = os.path.join(ROOT, *AUTHORITY["ordinary_activation"].split("/"))
    if not os.path.isfile(activation_path):
        problems.append("no owner activation stands in the committed repository at %s" % AUTHORITY["ordinary_activation"])
    else:
        found = lab_check.validate_authority(_load_yaml(activation_path), root=ROOT, expected_kind="ordinary_activation")
        if found:
            problems.append("the committed owner activation does not validate: %s" % found[:3])
    if os.path.exists(os.path.join(ROOT, *AUTHORITY["synthetic_evaluation"].split("/"))):
        problems.append("a synthetic_evaluation authority stands in the committed repository at %s"
                        % AUTHORITY["synthetic_evaluation"])
    records = []
    for dirpath, _dirs, files in os.walk(ROOT):
        if ".git" in dirpath or os.sep + "examples" in dirpath:
            continue
        for name in files:
            if name.endswith((".yml", ".yaml")):
                with io.open(os.path.join(dirpath, name), encoding="utf-8", errors="replace") as fh:
                    if "schema_type: course_draft_instructional_lab_authority" in fh.read():
                        records.append(os.path.relpath(os.path.join(dirpath, name), ROOT).replace("\\", "/"))
    if records != [AUTHORITY["ordinary_activation"]]:
        problems.append("the lab authority records outside the fixtures are %s, not exactly the owner activation"
                        % records)
    proposal = _load_yaml(os.path.join(ROOT, *lab_check.PROPOSAL_PATH.split("/")))
    if lab_check.validate_proposal(proposal) or proposal.get("status") != "proposed":
        problems.append("the proposal does not validate as proposed: %s" % lab_check.validate_proposal(proposal))
    # (b) the inactive state, meaningful after the activation: in the gate world (a disposable execution copy of
    # the repository built with no authority), the real CLI run FROM that copy refuses both lab plans as not
    # activated and writes nothing into the input root
    inactive = gate_root()
    set_authority(inactive, "ordinary_activation", None)
    set_authority(inactive, "synthetic_evaluation", None)
    for shape in ("lab_led", "mixed"):
        world = new_world(shape, "inert-" + shape)
        before = sorted(os.listdir(world["input_root"]))
        proc = subprocess.run([sys.executable, "-B", os.path.join(inactive, "scripts", "authoring_cli.py"),
                               "draft-plan", "--plan", "plan.yml", "--input-root", world["input_root"], "--json"],
                              capture_output=True, text=True, cwd=world["work"])
        out = proc.stdout + proc.stderr
        if proc.returncode == 0 or "not activated in this repository" not in out:
            problems.append("with no authority, the CLI did not refuse the %s lab plan as not activated: %s"
                            % (shape, out[-400:]))
        if sorted(os.listdir(world["input_root"])) != before:
            problems.append("the refused %s plan step wrote into the input root" % shape)
    # (c) at the ACTUAL root, under the actual activation
    for fid in ("labs", "lab_workshop", "workshops", "instructional_lab", "INSTRUCTIONAL_LABS", "studio-labs"):
        def other_family(plan, fid=fid):
            plan["artifact_families"] = [{"family_id": fid, "basis": "a lab-shaped family id that is not the "
                                                                     "candidate's exact id"}]
            for unit in plan["units"]:
                unit["families"] = [fid]
            plan.pop(labs.FAMILY_ID, None)
            return plan
        world = new_world("lab_led", "other-" + fid.lower().replace("_", "-"), other_family)
        _resolved, message = resolve_in(ROOT, world)
        if not message or "needs_owner_decision_unhomed_artifact_family" not in message:
            problems.append("family %r did not stop as unhomed: %s" % (fid, (message or "resolved")[:200]))
    return problems


# =====================================================================================================
# CL02 — the synthetic evaluation authority
# =====================================================================================================
@case("CL02", "the synthetic authority admits exactly its synthetic pairs; tampering, withdrawal, human claims "
              "and real syllabi refuse; the plan binds authority, proposal, and lab baseline")
def cl02():
    problems = []
    root = gate_root()
    set_authority(root, "ordinary_activation", None)
    set_authority(root, "synthetic_evaluation", open(SYNTHETIC_SOURCE, "rb").read())
    for shape in ("lab_led", "mixed"):
        world = new_world(shape, "gate-syn-" + shape)
        resolved, message = resolve_in(root, world)
        if message:
            problems.append("the synthetic authority did not admit the %s fixture: %s" % (shape, message[:300]))
            continue
        block = resolved.get(labs.FAMILY_ID) or {}
        if (block.get("authority") or {}).get("kind") != "synthetic_evaluation" \
                or (block.get("authority") or {}).get("sha256") != _sha(SYNTHETIC_SOURCE):
            problems.append("the %s plan does not bind the synthetic authority by digest: %r"
                            % (shape, block.get("authority")))
        if (block.get("capability") or {}).get("sha256") \
                != _sha(os.path.join(root, *lab_check.PROPOSAL_PATH.split("/"))):
            problems.append("the %s plan does not bind the proposal by digest" % shape)
        base = block.get("baseline") or {}
        if base.get("record_sha256") != _sha(os.path.join(root, *str(base.get("record_path")).split("/"))):
            problems.append("the %s plan does not bind the lab baseline by digest" % shape)
        again = cd.resolve_plan(resolved, world["input_root"], root=root)
        if cd.plan_digest(again) != cd.plan_digest(resolved):
            problems.append("re-resolving the %s plan does not reproduce it" % shape)
    # another syllabus, another course id: refused
    def other_syllabus(plan):
        plan["syllabus"]["path"] = "syllabus.other.md"
        return plan
    world = new_world("lab_led", "gate-other-syllabus", other_syllabus)
    with open(os.path.join(world["input_root"], "syllabus.other.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(open(os.path.join(LAB_FIX, "syllabus.lab_led_studio.md"), encoding="utf-8").read() + "\nOne more line.\n")
    plan = _load_yaml(os.path.join(world["input_root"], "plan.yml"))
    plan["syllabus"]["sha256"] = _sha(os.path.join(world["input_root"], "syllabus.other.md"))
    _r, message = resolve_in(root, world, plan)
    if not message or "admits only its named synthetic syllabi" not in message:
        problems.append("a syllabus the authority does not name was admitted: %s" % (message or "resolved")[:200])

    def other_course(plan):
        plan["course"]["course_id"] = "MATH-12362"
        return plan
    world = new_world("lab_led", "gate-other-course", other_course)
    _r, message = resolve_in(root, world)
    if not message or "admits only its named synthetic syllabi" not in message:
        problems.append("a course id the authority does not name was admitted: %s" % (message or "resolved")[:200])
    # a resolved plan re-measures the exact authority bytes: tampered or withdrawn refuses
    world = new_world("mixed", "gate-drift")
    resolved, message = resolve_in(root, world)
    if resolved is not None:
        data = open(SYNTHETIC_SOURCE, "rb").read()
        set_authority(root, "synthetic_evaluation", data.replace(b"meaning: >", b"meaning: >\n  tampered.", 1))
        _r, message = resolve_in(root, world, resolved)
        if not message or "LAB AUTHORITY DRIFT" not in message:
            problems.append("a tampered authority did not refuse the resolved plan: %s" % (message or "resolved")[:200])
        set_authority(root, "synthetic_evaluation", None)
        _r, message = resolve_in(root, world, resolved)
        if not message or "no longer stands" not in message:
            problems.append("a withdrawn authority did not refuse the resolved plan: %s" % (message or "resolved")[:200])
        set_authority(root, "synthetic_evaluation", data)
    # malformed synthetic authorities admit nothing
    record = synthetic_record()
    for label, bad in {
        "a human decision claimed": dict(record, human_decision=APPROVER),
        "a decision maker added": dict(record, decision_maker=APPROVER),
        "a real syllabus admitted": dict(record, admits=[{"syllabus": "D:/Teaching/syllabus.tex",
                                                          "syllabus_sha256": "a" * 64, "course_id": "SYN-1250"}]),
        "a flipped grant": dict(record, grants_no_authority=dict(record["grants_no_authority"], real_course_run=True)),
    }.items():
        set_authority(root, "synthetic_evaluation", bad)
        world = new_world("lab_led", "gate-bad-" + label.split()[-1])
        _r, message = resolve_in(root, world)
        if not message or "does not validate" not in message:
            problems.append("a synthetic authority with %s was not refused: %s" % (label, (message or "resolved")[:200]))
    set_authority(root, "synthetic_evaluation", open(SYNTHETIC_SOURCE, "rb").read())
    return problems


# =====================================================================================================
# CL03 — the owner-activation gate (disposable copy, synthetic test identity)
# =====================================================================================================
@case("CL03", "the owner-activation gate admits an ordinary plan only through a sound record, and an invalid "
              "one never falls through to synthetic authority")
def cl03():
    problems = []
    root = gate_root()
    # start from NO authority, whatever ran before: the committed repository now carries an owner activation, and a
    # gate world that kept one would make the "no authority refuses" assertion below vacuous
    set_authority(root, "ordinary_activation", None)
    set_authority(root, "synthetic_evaluation", None)

    def ordinary_plan(plan):
        plan["course"]["course_id"] = "STAT-12362"
        plan["syllabus"]["path"] = "syllabus.ordinary.md"
        return plan
    world = new_world("lab_led", "gate-ordinary", ordinary_plan)
    path = os.path.join(world["input_root"], "syllabus.ordinary.md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# A course syllabus for a disposable gate world\n\nTwo studio labs, Fall 2099.\n")
    plan = _load_yaml(os.path.join(world["input_root"], "plan.yml"))
    plan["syllabus"]["sha256"] = _sha(path)
    _write_yaml(os.path.join(world["input_root"], "plan.yml"), plan)
    _r, message = resolve_in(root, world)
    if not message or "not activated in this repository" not in message:
        problems.append("with no authority an ordinary lab plan was not refused as not activated: %s"
                        % (message or "resolved")[:200])
    record = ordinary_record(root)
    set_authority(root, "ordinary_activation", record)
    resolved, message = resolve_in(root, world)
    if message:
        problems.append("a well-formed activation shape did not admit an ordinary plan: %s" % message[:300])
    elif (resolved[labs.FAMILY_ID].get("authority") or {}).get("kind") != "ordinary_activation":
        problems.append("the ordinary plan does not record ordinary_activation")
    elif any("synthetic evaluation" in q for q in resolved[labs.FAMILY_ID].get("qualifications") or []):
        problems.append("an ordinary activation carries the synthetic-evaluation qualification")
    for label, bad in {
        "a machine decider": dict(record, decision_maker="the course draft kernel"),
        "a flipped grant": dict(record, grants_no_authority=dict(record["grants_no_authority"], publication=True)),
        "a stale proposal digest": dict(record, capability={"record": lab_check.PROPOSAL_PATH, "sha256": "0" * 64}),
        "an unknown key": dict(record, may_publish=True),
        "a mission as decision source": dict(record, decision_source="mission_directive"),
    }.items():
        set_authority(root, "ordinary_activation", bad)
        _r, message = resolve_in(root, world)
        if not message or "does not validate" not in message:
            problems.append("an activation with %s was not refused: %s" % (label, (message or "resolved")[:200]))
    # an invalid activation beside a valid synthetic authority: no fall-through, even for a synthetic plan
    set_authority(root, "ordinary_activation", dict(record, decision_maker="the course draft kernel"))
    set_authority(root, "synthetic_evaluation", open(SYNTHETIC_SOURCE, "rb").read())
    synthetic_world = new_world("lab_led", "gate-no-fallthrough")
    _r, message = resolve_in(root, synthetic_world)
    if not message or "does not validate" not in message:
        problems.append("an invalid activation fell through to the synthetic authority: %s" % (message or "resolved")[:200])
    set_authority(root, "ordinary_activation", None)
    return problems


# =====================================================================================================
# CL04 — plan grammar and the site gate, before any write
# =====================================================================================================
@case("CL04", "the plan grammar and the site gate refuse before any write")
def cl04():
    problems = []
    root = gate_root()
    set_authority(root, "ordinary_activation", None)
    set_authority(root, "synthetic_evaluation", open(SYNTHETIC_SOURCE, "rb").read())

    def lab(plan, index=0, **changes):
        plan[labs.FAMILY_ID]["labs"][index].update(changes)
        return plan
    mutations = {
        "an unknown lab key": (lambda p: lab(p, points_possible=10), "closed lab grammar"),
        "a companion lab on a lab-only unit": (lambda p: lab(p, role="companion"), "carries no notes page"),
        "a lab on a unit without the family": (
            lambda p: (p["units"][0].__setitem__("families", ["weekly_notes"]) or p), None),
        "a family with no lab block": (lambda p: (p.pop(labs.FAMILY_ID) and p), "carries no instructional_labs block"),
        "a graded download name": (lambda p: lab(p, downloads=[{"name": "answers.csv", "role": "dataset",
                                                                 "purpose": "every task's worked outcome"}]),
                                   "graded material"),
        "an executable download name": (lambda p: lab(p, downloads=[{"name": "setup.exe", "role": "starter_code",
                                                                      "purpose": "an installer for the lab"}]),
                                        "download allowlist"),
        "a dropped demonstration without a reason": (lambda p: lab(p, demonstration="not_planned"), "records no reason"),
        "an adjustment without a reason": (lambda p: lab(p, adjusted={"prose_words": [200, 900]}),
                                           "records no adjustment_reason"),
        "a table character in a lab title": (lambda p: lab(p, title="Lab 1 | reproducible"), "'|'"),
        "a private label in a purpose": (lambda p: lab(p, purpose="Practice summaries. Due date: week two."),
                                         "private/graded"),
        "an address in a workload": (lambda p: lab(p, workload="about an hour, see https://example.org/x"), "address"),
        "the notes baseline in the lab slot": (
            lambda p: (p[labs.FAMILY_ID].__setitem__("baseline", {"profile": "control_profile:course_draft_baseline",
                                                                   "version": "0.2.0"}) or p),
            "lab_production_scope"),
        "a declared lab scope that weakens": (
            lambda p: (p[labs.FAMILY_ID].__setitem__("scope", {"default": {"prose_words": [10, 20]}, "per_lab": {}}) or p),
            "SILENT WEAKENING"),
        "the standing layout on a lab plan": (lambda p: (p.pop("site_presentation") and p),
                                              "no navigation section for the instructional_labs family"),
    }
    for label, (mutate, needle) in mutations.items():
        world = new_world("lab_led", "grammar")
        plan = mutate(_load_yaml(os.path.join(world["input_root"], "plan.yml")))
        _r, message = resolve_in(root, world, plan)
        if not message:
            problems.append("%s was admitted" % label)
        elif needle and needle not in message:
            problems.append("%s refused for another reason: %s" % (label, message[:300]))
    # the candidate layout on a notes-only plan: refused by its family requirement
    notes_work = str(scratch.new_scratch_dir(prefix="cdl-notes-layout-"))
    notes_world = vcd.build_world(notes_work, units=1)
    plan = _load_yaml(os.path.join(notes_world["input_root"], "plan.yml"))
    plan["site_presentation"] = {"profile": labs.LAB_SITE_PROFILE, "version": "0.1.0", "resolution": "plan_override"}
    try:
        cd.resolve_plan(plan, notes_world["input_root"], root=root)
        problems.append("the candidate lab layout was admitted for a notes-only plan")
    except cd.art.AuthoringRuntimeError as exc:
        if "serves only plans that declare" not in str(exc):
            problems.append("the lab layout on a notes-only plan refused for another reason: %s" % str(exc)[:200])
    # the candidate lab baseline in a notes-only plan's notes-baseline slot: refused, it carries no notes scope
    plan = _load_yaml(os.path.join(notes_world["input_root"], "plan.yml"))
    plan["instructional_baseline"] = {"profile": labs.LAB_BASELINE_PROFILE, "version": "0.1.0",
                                      "resolution": "plan_override", "modifiers": []}
    try:
        cd.resolve_plan(plan, notes_world["input_root"], root=root)
        problems.append("the candidate lab baseline was admitted as a notes-only plan's teaching baseline")
    except cd.art.AuthoringRuntimeError as exc:
        if "declares no settings.production_scope" not in str(exc):
            problems.append("the lab baseline in the notes slot refused for another reason: %s" % str(exc)[:200])
    # and the plan step through the mirror CLI writes nothing when it refuses
    world = new_world("lab_led", "grammar-cli", lambda p: lab(p, role="companion"))
    before = sorted(os.listdir(world["input_root"]))
    lab_mirror()
    proc = plan_cli(world)
    if proc.returncode == 0 or sorted(os.listdir(world["input_root"])) != before:
        problems.append("a refused plan step exited %d or wrote plan artifacts" % proc.returncode)
    return problems


# =====================================================================================================
# CL05 — the plain-language summaries
# =====================================================================================================
@case("CL05", "the summaries show the note/lab inventory and its deviations, ask one question, and carry no "
              "machine vocabulary")
def cl05():
    problems = []
    for shape in ("lab_led", "mixed"):
        world = approved_world(shape, "summary-" + shape)
        text = open(world["approval_summary"], encoding="utf-8").read()
        plan = fixture_plan(shape)
        for lab in plan[labs.FAMILY_ID]["labs"]:
            for needle in (lab["title"], " ".join(lab["purpose"].split()), lab["workload"],
                           labs.setup_phrase(lab["setup"])) + tuple(d["name"] for d in lab["downloads"]):
                if needle not in text:
                    problems.append("the %s summary does not show %r" % (shape, needle[:60]))
        for needle in ("## Labs", "synthetic evaluation arrangement", "never for how well they teach",
                       "Building the preview never runs them"):
            if needle not in text:
                problems.append("the %s summary lacks %r" % (shape, needle))
        asked = [ln for ln in text.splitlines() if ln.strip().endswith("?")
                 and not ln.lstrip().startswith(("-", "*")) and not re.match(r"^\s*\d+\.", ln)]
        if asked != [cd.APPROVAL_QUESTION]:
            problems.append("the %s summary asks %r" % (shape, asked))
        if sep_check.scan_text(text):
            problems.append("the %s summary carries machine vocabulary: %s" % (shape, sep_check.scan_text(text)[:3]))
        for raw in ("instructional_labs", "control_profile:", "template_profile:", "lab_production_scope",
                    "synthetic_evaluation", "ordinary_activation"):
            if raw in text:
                problems.append("the %s summary shows the raw identifier %r" % (shape, raw))
    lab_led = open(approved_world("lab_led", "summary-led2")["approval_summary"], encoding="utf-8").read()
    for needle in ("Down the left: Labs and Resources.", "no Notes section", "not used, because every unit",
                   "course taught through labs"):
        if needle not in lab_led:
            problems.append("the lab-led summary lacks %r" % needle)
    mixed = open(approved_world("mixed", "summary-mix2")["approval_summary"], encoding="utf-8").read()
    for needle in ("Down the left: Notes, Labs, Resources.", "with a companion lab:", "explicit curation",
                   "Units with notes keep the standard teaching depth"):
        if needle not in mixed:
            problems.append("the mixed summary lacks %r" % needle)
    work = str(scratch.new_scratch_dir(prefix="cdl-notes-summary-"))
    notes = vcd.build_world(work, units=1)
    info = vcd.plan_step(notes)
    text = open(info["approval_summary"], encoding="utf-8").read()
    for needle in ("## Labs", "lab guidance", "synthetic evaluation", "Lab depth"):
        if needle in text:
            problems.append("a notes-only summary carries lab text %r" % needle)
    resolved = _load_yaml(info["resolved_plan"])
    if labs.FAMILY_ID in resolved:
        problems.append("a notes-only resolved plan carries an instructional_labs block")
    return problems


# =====================================================================================================
# CL06 / CL07 — the two lab-bearing course shapes end to end
# =====================================================================================================
def _shape_checks(world, problems, expect_notes, sidebar, authority_kind="synthetic_evaluation"):
    shape = world["shape"]
    target = world["target"]
    manifest = _load_yaml(world["bundle_path"])
    files = staged_files(target)
    want = {".gitignore", "_quarto.yml", "index.qmd", "syllabus.qmd", "schedule.qmd", "resources/index.qmd",
            "styles/course_family_sections.css", labs.LABS_INDEX}
    want |= {e["dest"] for e in manifest.get("labs") or []} | {e["dest"] for e in manifest.get("downloads") or []}
    want |= {e["dest"] for e in manifest.get("pages") or []} | {e["dest"] for e in manifest.get("assets") or []}
    if expect_notes:
        want.add("notes/index.qmd")
    if files != want:
        problems.append("%s: the staged tree %s differs from the manifest routes %s"
                        % (shape, sorted(files ^ want), "(symmetric difference)"))
    if not expect_notes and os.path.exists(os.path.join(target, "notes")):
        problems.append("%s: a lab-led draft carries a notes scaffold" % shape)
    problems += ["%s: %s" % (shape, p) for p in vcd.plan_time_page_problems(world)]
    for entry in (manifest.get("labs") or []) + (manifest.get("downloads") or []) + (manifest.get("pages") or []):
        staged = os.path.join(target, *entry["dest"].split("/"))
        if not os.path.isfile(staged) or _sha(staged) != entry["sha256"]:
            problems.append("%s: %s is not byte-identical to its manifest source" % (shape, entry["dest"]))
    config = _load_yaml(os.path.join(target, "_quarto.yml"))
    project = config.get("project") or {}
    if "downloads/" not in (project.get("resources") or []):
        problems.append("%s: downloads/ is not a copied resource" % shape)
    render = [str(r) for r in project.get("render") or []]
    if any(r.startswith("downloads") or r == "*.qmd" for r in render):
        problems.append("%s: the render list %r could reach a download" % (shape, render))
    if ("notes/*.qmd" in render) != expect_notes or "labs/*.qmd" not in render:
        problems.append("%s: the render list %r does not match the course shape" % (shape, render))
    if (config.get("execute") or {}).get("enabled") is not False:
        problems.append("%s: the emitted config does not disable execution" % shape)
    got = [str(e.get("section")) for e in ((config.get("website") or {}).get("sidebar") or {}).get("contents") or []]
    if got != sidebar:
        problems.append("%s: the sidebar sections are %r, not %r" % (shape, got, sidebar))
    navbar = [str(e.get("text")) for e in (((config.get("website") or {}).get("navbar") or {}).get("left") or [])]
    if navbar != ["Home", "Syllabus", "Schedule"]:
        problems.append("%s: the masthead is %r" % (shape, navbar))
    schedule = open(os.path.join(target, "schedule.qmd"), encoding="utf-8").read()
    for lab in (manifest.get("labs") or []):
        if "(labs/%s.qmd)" % lab["unit_id"] not in schedule:
            problems.append("%s: the schedule does not link the lab for %s" % (shape, lab["unit_id"]))
    index = open(os.path.join(target, "index.qmd"), encoding="utf-8").read()
    first = world["first_page"]
    if "](%s)" % first not in index:
        problems.append("%s: the landing page does not start at %s" % (shape, first))
    # the rendered site: every lab page, every download copied byte-identical, nothing rendered from one
    site = os.path.join(target, "_site")
    for lab in manifest.get("labs") or []:
        html = os.path.join(site, "labs", "%s.html" % lab["unit_id"])
        if not os.path.isfile(html):
            problems.append("%s: the preview carries no labs/%s.html" % (shape, lab["unit_id"]))
            continue
        body = open(html, encoding="utf-8", errors="replace").read()
        for href in re.findall(r'href="(\.\./downloads/[^"#]+)"', body):
            if not os.path.isfile(os.path.normpath(os.path.join(site, "labs", href))):
                problems.append("%s: the rendered link %s does not reach a file" % (shape, href))
        linked = set(re.findall(r'href="\.\./(downloads/[^"#]+)"', body))
        own = {d["dest"] for d in manifest.get("downloads") or [] if d["unit_id"] == lab["unit_id"]}
        if not own <= linked:
            problems.append("%s: the rendered lab page does not link %s" % (shape, sorted(own - linked)))
    for d in manifest.get("downloads") or []:
        copy = os.path.join(site, *d["dest"].split("/"))
        if not os.path.isfile(copy) or _sha(copy) != d["sha256"]:
            problems.append("%s: the preview's copy of %s is missing or altered" % (shape, d["dest"]))
    rendered_downloads = [os.path.join(dp, n) for dp, _d, fn in os.walk(os.path.join(site, "downloads")) for n in fn]
    if any(p.endswith(".html") for p in rendered_downloads) or len(rendered_downloads) != len(manifest.get("downloads") or []):
        problems.append("%s: the preview's downloads/ is not exactly the manifest's files" % shape)
    # the private records
    receipt = _load_yaml(os.path.join(target, *cd.RECEIPT_REL.split("/")))
    found = rr_check.validate_receipt(receipt)
    if found:
        problems.append("%s: the receipt does not validate: %s" % (shape, found[:3]))
    block = receipt.get("instructional_labs") or {}
    if (block.get("authority") or {}).get("kind") != authority_kind:
        problems.append("%s: the receipt does not record the %s authority" % (shape, authority_kind))
    if sorted(r["dest"] for r in block.get("staged_downloads") or []) \
            != sorted(d["dest"] for d in manifest.get("downloads") or []):
        problems.append("%s: the receipt's staged downloads differ from the manifest" % shape)
    for lab in manifest.get("labs") or []:
        path = os.path.join(target, "_state", "course_draft", "labs", "%s.yml" % lab["unit_id"])
        if not os.path.isfile(path) or rr_check.validate_lab_record(_load_yaml(path)):
            problems.append("%s: the lab record for %s is missing or malformed" % (shape, lab["unit_id"]))
        elif _load_yaml(path).get("within_approved_scope") is not True:
            problems.append("%s: the lab record for %s is not within its approved scope" % (shape, lab["unit_id"]))
    sweep = sep_check.validate_tree(target, forbidden_names=(APPROVER,), include_rendered=True)
    if sweep:
        problems.append("%s: the public-separation sweep found %s" % (shape, sweep[:3]))
    return problems


@case("CL06", "a LAB-LED course end to end: labs as units, byte-preserved downloads, closed routes, working "
              "links, recognition, and a governed rerender")
def cl06():
    problems = []
    world = produced_world("lab_led", "e2e")
    world["first_page"] = "labs/unit-01.qmd"
    _shape_checks(world, problems, expect_notes=False, sidebar=["Labs", "Resources"])
    proc = vcd.produce_step(world)
    if proc.returncode != 0 or events(world)[-1] != "recognized_prior_success":
        problems.append("a matching second produce was not recognized idempotently: %s" % events(world)[-3:])
    proc = vcd.render_step(world)
    if proc.returncode != 0 or events(world)[-1] != "rerendered":
        problems.append("the governed rerender did not complete: %s %s" % (proc.stdout[-300:], proc.stderr[-300:]))
    else:
        _shape_checks(world, problems, expect_notes=False, sidebar=["Labs", "Resources"])
    return problems


@case("CL07", "a MIXED course end to end: notes under the unchanged notes baseline and one companion lab")
def cl07():
    problems = []
    world = produced_world("mixed", "e2e")
    world["first_page"] = "notes/unit-01.qmd"
    _shape_checks(world, problems, expect_notes=True, sidebar=["Notes", "Labs", "Resources"])
    target = world["target"]
    notes_index = open(os.path.join(target, "notes", "index.qmd"), encoding="utf-8").read()
    if "(unit-02.qmd) — with a companion lab" not in notes_index or "(unit-01.qmd) — with" in notes_index:
        problems.append("the notes index does not mark exactly the unit with a companion lab")
    html = open(os.path.join(target, "_site", "notes", "unit-02.html"), encoding="utf-8", errors="replace").read()
    if 'href="../labs/unit-02.html"' not in html:
        problems.append("the unit 2 notes page does not link its companion lab in the preview")
    for unit, floor in (("unit-01", 500), ("unit-02", 2400)):
        record = _load_yaml(os.path.join(target, "_state", "course_draft", "units", "%s.yml" % unit))
        if record.get("within_approved_scope") is not True \
                or record["approved_scope"]["prose_words"][0] != floor:
            problems.append("the notes record for %s is not measured against its notes floor %d" % (unit, floor))
    return problems


# =====================================================================================================
# CL08 — revision and recovery keep the bindings
# =====================================================================================================
@case("CL08", "a revised download swaps in under the unchanged approval; an unplanned download refuses; a lost "
              "lab draft is rebuilt byte-identically")
def cl08():
    problems = []
    world = approved_world("lab_led", "revise")
    lab_bundle(world)
    if vcd.produce_step(world).returncode != 0:
        return ["the revision world did not produce"]

    def revised(manifest, inroot):
        path = os.path.join(inroot, "lab_led", "downloads", "unit-01", "reaction-times.csv")
        text = open(path, encoding="utf-8").read().replace("p12,noisy,326", "p12,noisy,327")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        rebind(manifest["downloads"][0], inroot)
        return manifest
    lab_bundle(world, revised)
    proc = vcd.revise_step(world)
    if proc.returncode != 0:
        return ["the bounded revision refused: %s %s" % (proc.stdout[-600:], proc.stderr[-600:])]
    receipt = _load_yaml(os.path.join(world["target"], *cd.RECEIPT_REL.split("/")))
    staged = os.path.join(world["target"], "downloads", "unit-01", "reaction-times.csv")
    if int((receipt.get("revision") or {}).get("revision_seq") or 0) != 2 \
            or _sha(staged) != _load_yaml(world["bundle_path"])["downloads"][0]["sha256"]:
        problems.append("the revised download did not swap in with revision lineage")

    def unplanned(manifest, inroot):
        revised(manifest, inroot)
        extra = os.path.join(inroot, "lab_led", "downloads", "unit-01", "extra-data.csv")
        with open(extra, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("x,y\n1,2\n")
        page = os.path.join(inroot, "lab_led", "labs", "unit-01.qmd")
        text = open(page, encoding="utf-8").read().replace(
            "Download all three files into your lab folder:",
            "Download all three files into your lab folder, and [extra-data.csv](../downloads/unit-01/extra-data.csv):")
        with open(page, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        rebind(manifest["labs"][0], inroot)
        manifest["downloads"].append(rebind({"unit_id": "unit-01", "dest": "downloads/unit-01/extra-data.csv",
                                             "source": "lab_led/downloads/unit-01/extra-data.csv", "role": "dataset",
                                             "purpose": "An extra table the approved plan never listed."}, inroot))
        return manifest
    lab_bundle(world, unplanned)
    refusal(world, vcd.revise_step, ("a new student file is a plan change",), "an unplanned download",
            problems, expect_target=True)
    lab_bundle(world, revised)
    lost = world["target"] + "-lost"
    os.replace(world["target"], lost)
    proc = vcd.produce_step(world)
    if proc.returncode != 0:
        problems.append("the lost lab draft was not recovered: %s %s" % (proc.stdout[-500:], proc.stderr[-500:]))
    else:
        rebuilt = _tree_digest(world["target"], skip_dirs=("_site", "_state", ".quarto", "_freeze"))
        original = _tree_digest(lost, skip_dirs=("_site", "_state", ".quarto", "_freeze"))
        if rebuilt != original:
            problems.append("the recovered lab draft is not byte-identical in its source tree")
        if "produced" not in events(world)[-1:]:
            problems.append("the recovery did not settle as a production: %s" % events(world)[-3:])
    _force_rm(lost)
    return problems


# =====================================================================================================
# CL09 — rendering executes no supplied student code
# =====================================================================================================
@case("CL09", "rendering executes NO supplied student code, at production and at rerender")
def cl09():
    problems = []
    world = approved_world("lab_led", "noexec")
    sentinel_dir = os.path.join(world["work"], "sentinels")
    os.makedirs(sentinel_dir)
    spot = sentinel_dir.replace("\\", "/")

    def armed(manifest, inroot):
        base = os.path.join(inroot, "lab_led")
        script = os.path.join(base, "downloads", "unit-01", "summarize.R")
        with open(script, "a", encoding="utf-8", newline="\n") as fh:
            fh.write('writeLines("ran", "%s/r-script-ran.txt")\n' % spot)
        report = os.path.join(base, "downloads", "unit-01", "lab01-report.qmd")
        with open(report, "a", encoding="utf-8", newline="\n") as fh:
            fh.write('\n```{r}\nwriteLines("ran", "%s/qmd-chunk-ran.txt")\n```\n' % spot)
        tex = os.path.join(base, "downloads", "unit-02", "induction-proof.tex")
        text = open(tex, encoding="utf-8").read().replace(
            "\\begin{document}", "\\begin{document}\n\\immediate\\write18{echo ran > %s/tex-ran.txt}" % spot)
        with open(tex, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        page = os.path.join(base, "labs", "unit-01.qmd")
        text = open(page, encoding="utf-8").read().replace(
            "## What the numbers tell you",
            "```r\nwriteLines(\"ran\", \"%s/page-code-ran.txt\")\n```\n\n## What the numbers tell you" % spot)
        with open(page, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        for entry in manifest["downloads"] + manifest["labs"]:
            rebind(entry, inroot)
        return manifest
    lab_bundle(world, armed)
    proc = vcd.produce_step(world)
    if proc.returncode != 0:
        return ["the armed lab world did not produce: %s %s" % (proc.stdout[-600:], proc.stderr[-600:])]
    if vcd.render_step(world).returncode != 0:
        problems.append("the armed lab world did not rerender")
    ran = sorted(os.listdir(sentinel_dir))
    if ran:
        problems.append("student code EXECUTED during production or rerender: %s" % ran)
    evidence = _load_yaml(os.path.join(world["target"], *cd.RENDER_EVIDENCE_REL.split("/")))
    if evidence.get("code_execution") != "disabled" or "--no-execute" not in str(evidence.get("command")):
        problems.append("the render evidence does not record disabled execution: %r" % evidence.get("command"))
    site = os.path.join(world["target"], "_site")
    for dirpath, _dirs, filenames in os.walk(site):
        for name in filenames:
            if name in ("lab01-report.html", "summarize.html", "induction-proof.pdf", "induction-proof.html"):
                problems.append("a download was rendered: %s" % name)
    copy = os.path.join(site, "downloads", "unit-01", "lab01-report.qmd")
    if not os.path.isfile(copy) or _sha(copy) != _load_yaml(world["bundle_path"])["downloads"][2]["sha256"]:
        problems.append("the armed Quarto download was not copied byte-identical")
    return problems


# =====================================================================================================
# CL10 — bundle refusals before any write
# =====================================================================================================
def _edit(inroot, rel, fn):
    path = os.path.join(inroot, *rel.split("/"))
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(fn(text))


def _write_bytes(inroot, rel, data):
    path = os.path.join(inroot, *rel.split("/"))
    with open(path, "wb") as fh:
        fh.write(data)


def _download(manifest, name):
    return next(d for d in manifest["downloads"] if d["dest"].endswith("/" + name))


def _content(name, fn):
    def mutate(manifest, inroot):
        entry = _download(manifest, name)
        _edit(inroot, entry["source"], fn)
        rebind(entry, inroot)
        return manifest
    return mutate


def _raw(name, data):
    def mutate(manifest, inroot):
        entry = _download(manifest, name)
        _write_bytes(inroot, entry["source"], data)
        rebind(entry, inroot)
        return manifest
    return mutate


def _page(index, fn):
    def mutate(manifest, inroot):
        entry = manifest["labs"][index]
        _edit(inroot, entry["source"], fn)
        rebind(entry, inroot)
        return manifest
    return mutate


def _dest(name, dest):
    def mutate(manifest, inroot):
        _download(manifest, name)["dest"] = dest
        return manifest
    return mutate


def _junction(manifest, inroot):
    folder = os.path.join(inroot, "lab_led", "downloads", "unit-02")
    elsewhere = os.path.join(os.path.dirname(inroot), "elsewhere-unit-02")
    shutil.copytree(folder, elsewhere)
    _force_rm(folder)
    proc = subprocess.run(["cmd", "/c", "mklink", "/J", folder, elsewhere], capture_output=True, text=True)
    if proc.returncode != 0:
        raise AssertionError("the validator could not create a junction: %s" % proc.stdout)
    return manifest


def _extra_lab(manifest, inroot):
    source = os.path.join(inroot, "lab_led", "labs", "unit-01.qmd")
    shutil.copyfile(source, os.path.join(inroot, "lab_led", "labs", "unit-03.qmd"))
    extra = dict(manifest["labs"][0], unit_id="unit-03", dest="labs/unit-03.qmd", source="lab_led/labs/unit-03.qmd")
    manifest["labs"].append(rebind(extra, inroot))
    return manifest


BUNDLE_REFUSALS = [
    ("a missing lab page", lambda m, i: (m["labs"].pop(1) and m),
     ("one lab page per approved lab", "no manifest entry accounts for it", "carries no lab page")),
    ("an extra lab page for an unplanned unit", _extra_lab, ("one lab page per approved lab",)),
    ("a lab title that disagrees with the plan", lambda m, i: (m["labs"][0].__setitem__("title", "Lab 1: Another title") or m),
     ("declares title",)),
    ("a missing planned download", lambda m, i: (m["downloads"].pop(4) and m),
     ("the approved plan lists the download", "no manifest entry accounts for it",
      "no manifest download accounts for")),
    ("a download role that disagrees with the plan", lambda m, i: (m["downloads"][0].__setitem__("role", "reference") or m),
     ("declares role",)),
    ("tampered download bytes", lambda m, i: (_edit(i, m["downloads"][0]["source"], lambda t: t.replace("298", "299")) or m),
     ("does not match the file's bytes", "size is bound")),
    ("a wrong declared size", lambda m, i: (m["downloads"][1].__setitem__("bytes", m["downloads"][1]["bytes"] + 7) or m),
     ("size is bound with the digest",)),
    ("a traversing destination", _dest("summarize.R", "downloads/unit-01/../../escape.R"), ("traversal or empty segment",)),
    ("an absolute destination", _dest("summarize.R", "C:/escape/summarize.R"), ("absolute, drive-qualified",)),
    ("a UNC destination", _dest("summarize.R", "//server/share/summarize.R"), ("absolute, drive-qualified",)),
    ("a destination outside the download route", _dest("summarize.R", "labs/unit-01/summarize.R"),
     ("outside the closed download route",)),
    ("a destination under another unit", _dest("summarize.R", "downloads/unit-02/summarize.R"),
     ("outside the closed download route",)),
    ("a duplicate destination", lambda m, i: (m["downloads"][1].__setitem__("dest", m["downloads"][0]["dest"]) or m),
     ("collides with another manifest destination",)),
    ("an executable suffix", _dest("summarize.R", "downloads/unit-01/summarize.exe"), ("outside the download allowlist",)),
    ("a shell-script suffix", _dest("summarize.R", "downloads/unit-01/summarize.sh"), ("outside the download allowlist",)),
    ("Windows executable bytes", _raw("summarize.R", b"MZ\x90\x00\x03\x00\x00\x00\x04\x00"), ("a Windows executable",)),
    ("zip archive bytes", _raw("reaction-times.csv", b"PK\x03\x04\x14\x00\x00\x00"), ("a zip archive",)),
    ("a NUL byte", _raw("reaction-times.csv", b"a,b\n1,\x002\n"), ("NUL byte",)),
    ("a byte-order mark", _raw("reaction-times.csv", b"\xef\xbb\xbfa,b\n1,2\n"), ("byte-order mark",)),
    ("an unmanifested file under the bundle root",
     lambda m, i: (_write_bytes(i, "lab_led/downloads/unit-01/stray.R", b"x <- 1\n") or m),
     ("no manifest entry accounts for it",)),
    ("a private label in a download", _content("summarize.R", lambda t: t + "# Answer key: 42\n"),
     ("forbidden private/graded content",)),
    ("a governance term in a download", _content("summarize.R", lambda t: t + "# model_drafted_under_approved_plan\n"),
     ("model-drafted provenance label",)),
    ("the approver's name in a download", _content("reaction-times.csv", lambda t: t + "p13,%s,300\n" % APPROVER),
     ("grantor/approver/recorder name",)),
    ("an undeclared address in a download",
     _content("summarize.R", lambda t: t + 'extra <- read.csv("https://example.com/other.csv")\n'),
     ("approved source posture does not declare",)),
    ("a non-https address in a download", _content("summarize.R", lambda t: t + "# see http://example.org/r\n"),
     ("non-https address",)),
    ("front matter on a lab page", _page(0, lambda t: "---\ntitle: injected\n---\n" + t), ("YAML front matter",)),
    ("an executable cell on a lab page", _page(0, lambda t: t + "\n```{r}\n1 + 1\n```\n"), ("executable (brace-form)",)),
    ("a task sequence below its floor", _page(0, lambda t: re.sub(r"(?m)^[3-7]\. .*\n", "", t)), ("ordered step(s)",)),
    ("a missing worked demonstration",
     lambda m, i: (m["labs"][0]["obligation_evidence"].pop("worked_demonstration") and m),
     ("expects a worked demonstration",)),
    ("an anchor the page does not carry",
     lambda m, i: (m["labs"][0]["obligation_evidence"].__setitem__("learning_artifact", "## A heading nowhere on the page") or m),
     ("does not appear in the page's PROSE",)),
    ("required inputs with no download links",
     _page(0, lambda t: t.replace("- [reaction-times.csv](../downloads/unit-01/reaction-times.csv)", "- reaction-times.csv")
           .replace("- [summarize.R](../downloads/unit-01/summarize.R)", "- summarize.R")
           .replace("- [lab01-report.qmd](../downloads/unit-01/lab01-report.qmd)", "- lab01-report.qmd")
           .replace("## Where to go next", "## Where to go next\n\nThe files are [the data](../downloads/unit-01/"
                    "reaction-times.csv), [the script](../downloads/unit-01/summarize.R), and [the report]"
                    "(../downloads/unit-01/lab01-report.qmd).")),
     ("links none of its own downloads there",)),
    ("a download no lab page links",
     _page(0, lambda t: t.replace("[summarize.R](../downloads/unit-01/summarize.R)", "summarize.R")),
     ("linked by no lab page of its own unit",)),
    ("lab guidance below its floor",
     _page(1, lambda t: "\n".join(line for line in t.split("\n") if line.startswith(("#", "1.", "2.", "3.", "4.", "- [")))
           .replace("## Watch it once", "Short body words for this section here.\n\n## Watch it once")),
     ("BELOW ITS APPROVED LAB SCOPE", "substantive body", "ordered step(s)")),
]

# Corrective V01-002 (R4 malformed CSV quoting, R2 dangling page links). Each is refused by the structural check
# and the plan-bound verification, so it lands before any attempt begins: the history gains no event at all.
CORRECTIVE_BUNDLE_REFUSALS = [
    ("an unterminated quoted CSV field in a one-column file", _raw("reaction-times.csv", b'value\n"3\n'),
     ("not well-formed CSV",)),
    ("a CSV closing quote followed by other text",
     _raw("reaction-times.csv", b'participant,condition,time_ms\n"p01"x,quiet,298\n'), ("not well-formed CSV",)),
    ("a lab page linking notes a lab-led course does not have",
     _page(0, lambda t: t.replace("[Lab 2](unit-02.qmd)",
                                  "[Lab 2](unit-02.qmd), after rereading [the unit notes](../notes/unit-01.qmd),")),
     ("carries no notes page",)),
    ("a lab page linking a missing sibling lab", _page(0, lambda t: t.replace("[Lab 2](unit-02.qmd)", "[Lab 3](unit-03.qmd)")),
     ("carries no lab page",)),
    ("a lab page linking a missing lab by its route",
     _page(1, lambda t: t.replace("(unit-01.qmd)", "(../labs/unit-03.qmd)")), ("carries no lab page",)),
]


@case("CL10", "every bundle refusal lands before any write: no target, no production in the history")
def cl10():
    problems = []
    world = approved_world("lab_led", "refusals")
    for label, mutate, needles in BUNDLE_REFUSALS:
        lab_bundle(world, mutate if mutate is not None else None)
        refusal(world, vcd.produce_step, needles, label, problems)
    for label, mutate, needles in CORRECTIVE_BUNDLE_REFUSALS:
        lab_bundle(world, mutate)
        refusal(world, vcd.produce_step, needles, label, problems, no_attempt=True)
    # the fenced-only anchor above must name the fence as its reason
    def fenced(manifest, inroot):
        _page(0, lambda t: t.replace("```text\nR --version",
                                     "```text\n## Checkpoint hidden inside a code fence\nR --version"))(manifest, inroot)
        manifest["labs"][0]["obligation_evidence"]["checkpoints"] = ["## Checkpoint hidden inside a code fence"]
        return manifest
    lab_bundle(world, fenced)
    refusal(world, vcd.produce_step, ("only inside a code fence",), "a fence-hidden checkpoint", problems)
    # a junction-backed source folder: refused before anything is staged or written, and the junction is removed
    # afterwards without touching its destination. (The shared bundle-root sweep does list the file names behind
    # the junction, and reports them as unaccounted for; no source behind it is resolved for reading.)
    lab_bundle(world, _junction)
    # the shared source resolver refuses a path whose real location leaves the input root before it inspects
    # the lineage for links; either refusal stops the escape before the source is opened
    refusal(world, vcd.produce_step, ("symlink/junction", "source escapes the input root"),
            "a junction-backed source folder", problems)
    link = os.path.join(world["input_root"], "lab_led", "downloads", "unit-02")
    elsewhere = os.path.join(os.path.dirname(world["input_root"]), "elsewhere-unit-02")
    os.rmdir(link)  # removes the junction only
    if not os.path.isfile(os.path.join(elsewhere, "sources.bib")):
        problems.append("removing the junction disturbed its destination")
    # a lab bundle under a notes-only plan
    work = str(scratch.new_scratch_dir(prefix="cdl-notes-labs-"))
    notes = vcd.build_world(work, units=1)
    vcd.plan_step(notes)
    notes["approval"] = vcd.approve_step(notes)
    manifest = vcd.bundle_step(notes)
    shutil.copytree(os.path.join(LAB_FIX, "lab_led", "downloads", "unit-01"),
                    os.path.join(notes["input_root"], "extra"))
    manifest["downloads"] = [rebind({"unit_id": "unit-01", "dest": "downloads/unit-01/summarize.R",
                                     "source": "extra/summarize.R", "role": "starter_code",
                                     "purpose": "A script a notes-only plan never planned."}, notes["input_root"])]
    _write_yaml(notes["bundle_path"], manifest)
    refusal(notes, vcd.produce_step, ("declares no instructional-lab family", "carries no lab page"),
            "a lab download under a notes-only plan", problems)
    return problems


# =====================================================================================================
# CL11 — drift after approval
# =====================================================================================================
@contextlib.contextmanager
def _mirror_edit(rel, fn, mirror=None):
    """One change (fn over the bytes, or None to withdraw) to a record in a mirror (default: the synthetic-evaluation
    mirror), restored byte-for-byte afterwards."""
    path = os.path.join(mirror or lab_mirror(), *rel.split("/"))
    original = open(path, "rb").read()
    try:
        if fn is None:
            os.unlink(path)
        else:
            with open(path, "wb") as fh:
                fh.write(fn(original))
        yield path
    finally:
        with open(path, "wb") as fh:
            fh.write(original)
        if open(path, "rb").read() != original:
            raise AssertionError("the mirror record %s was not restored" % rel)


BASELINE_REL = "control_profiles/course_draft_instructional_lab_baseline.yml"
LAYOUT_REL = "template_profiles/site_layout.course_family_instructional_labs.yml"
# the neutral v1.0 standing record and lab successors (CURR-HARNESS-V1-AUDIT-FIX-001, decision D1, 2026-12-12)
STANDING_V2_REL = "template_profiles/site_layout.course_family_sections_quiet_math_standing_v2.yml"
LAB_SUCCESSOR_V2_RELS = ("template_profiles/site_layout.course_family_instructional_labs_offering_v2.yml",
                         "template_profiles/site_layout.course_family_instructional_labs_reference_v2.yml")
PROFILE_ELSEWHERE = {BASELINE_REL: "control_profiles/zz_cl11_substitute_lab_baseline.yml",
                     LAYOUT_REL: "template_profiles/zz_cl11_substitute_lab_layout.yml"}


@contextlib.contextmanager
def _profile_state(rel, kind):
    """One change to a lab profile a produced draft is bound to, in the mirror, restored byte-for-byte afterwards:
    comment_only (its bytes change, nothing it declares does); withdrawn (removed); substitute (removed, and a
    record with the same id and version but a changed title stands at another path); relocated (removed, and its
    exact bytes stand at another path). Yields the path of the record standing elsewhere, if any."""
    mirror = lab_mirror()
    path = os.path.join(mirror, *rel.split("/"))
    elsewhere = os.path.join(mirror, *PROFILE_ELSEWHERE[rel].split("/"))
    original = open(path, "rb").read()
    try:
        if kind == "comment_only":
            with open(path, "wb") as fh:
                fh.write(original + b"\n# a comment-only edit after production\n")
        else:
            os.unlink(path)
            if kind == "substitute":
                text = original.decode("utf-8")
                changed = re.sub(r"(?m)^title: (.*)$", lambda m: "title: %s (a substitute)" % m.group(1), text, count=1)
                if changed == text:
                    raise AssertionError("no title line to change in %s" % rel)
                with open(elsewhere, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(changed)
            elif kind == "relocated":
                with open(elsewhere, "wb") as fh:
                    fh.write(original)
        yield elsewhere if kind in ("substitute", "relocated") else None
    finally:
        if os.path.exists(elsewhere):
            os.unlink(elsewhere)
        with open(path, "wb") as fh:
            fh.write(original)
        if open(path, "rb").read() != original:
            raise AssertionError("the mirror record %s was not restored" % rel)


@case("CL11", "drift after approval refuses at produce and rerender: inventory, lab baseline, lab layout, "
              "proposal, withdrawn authority")
def cl11():
    problems = []
    world = approved_world("lab_led", "drift")
    lab_bundle(world)
    resolved_path = world["resolved_plan"]
    original = open(resolved_path, "rb").read()
    plan = _load_yaml(resolved_path)
    plan[labs.FAMILY_ID]["labs"][0]["downloads"].append({"name": "later.csv", "role": "dataset",
                                                          "purpose": "A file added after the approval."})
    _write_yaml(resolved_path, plan)
    refusal(world, vcd.produce_step, ("MATERIAL DRIFT",), "a lab inventory changed after approval", problems)
    with open(resolved_path, "wb") as fh:
        fh.write(original)
    comment = lambda data: data + b"\n# an edit after approval\n"  # noqa: E731
    for label, rel, fn, needles in (
            ("the lab baseline edited", "control_profiles/course_draft_instructional_lab_baseline.yml", comment,
             ("MATERIAL DRIFT",)),
            ("the lab layout edited", "template_profiles/site_layout.course_family_instructional_labs.yml", comment,
             ("MATERIAL DRIFT",)),
            ("the proposal edited", lab_check.PROPOSAL_PATH, comment, ("LAB AUTHORITY DRIFT",)),
            ("the authority withdrawn", AUTHORITY["synthetic_evaluation"], None, ("no longer stands",))):
        with _mirror_edit(rel, fn):
            refusal(world, vcd.produce_step, needles, label, problems)
    produced = produced_world("mixed", "e2e")
    before = list(events(produced))
    with _mirror_edit(AUTHORITY["synthetic_evaluation"], None):
        proc = vcd.render_step(produced)
        out = proc.stdout + proc.stderr
        if proc.returncode == 0 or "no longer stands" not in out:
            problems.append("a rerender under a withdrawn authority did not refuse: %s" % out[-300:])
    if [e for e in events(produced)[len(before):] if e not in ("attempt_started", "attempt_failed")]:
        problems.append("the refused rerender recorded a terminal other than a failure")
    if vcd.render_step(produced).returncode != 0:
        problems.append("the restored authority does not rerender")
    # corrective V01-002 (R1): at rerender, the lab baseline and the lab layout each produced draft is bound to, for
    # a lab-led and a mixed consumer. Every refusal lands before the attempt begins: no preview change, no event.
    layout_css = (_load_yaml(os.path.join(lab_mirror(), *LAYOUT_REL.split("/"))).get("site_presentation")
                  or {}).get("css_asset")
    for shape in ("lab_led", "mixed"):
        produced = produced_world(shape, "e2e")
        site = os.path.join(produced["target"], "_site")
        for rel, label in ((BASELINE_REL, "lab baseline"), (LAYOUT_REL, "lab layout")):
            for kind, needles, need_all in (("comment_only", ("LAB PROFILE DRIFT",), True),
                                            ("withdrawn", ("no longer resolves", "which no profile record"), False),
                                            ("substitute", ("LAB PROFILE DRIFT", "now resolves from"), True),
                                            ("relocated", ("now resolves from",), True)):
                name = "%s rerender, %s %s" % (shape, label, kind)
                before_site = _tree_digest(site)
                before = list(events(produced))
                with _profile_state(rel, kind) as elsewhere:
                    if rel == LAYOUT_REL and elsewhere and \
                            (_load_yaml(elsewhere).get("site_presentation") or {}).get("css_asset") != layout_css:
                        problems.append("%s: the record standing elsewhere changed the stylesheet binding" % name)
                    proc = vcd.render_step(produced)
                out = (proc.stdout or "") + (proc.stderr or "")
                hits = [needle in out for needle in needles]
                if proc.returncode == 0:
                    problems.append("%s: was NOT refused" % name)
                elif not (all(hits) if need_all else any(hits)):
                    problems.append("%s: refused, but not for the expected reason %r: %s" % (name, needles, out[-400:]))
                if list(events(produced)) != before:
                    problems.append("%s: the history gained %s; a rerender refused before its attempt records nothing"
                                    % (name, events(produced)[len(before):]))
                if _tree_digest(site) != before_site:
                    problems.append("%s: the preview changed" % name)
            before = list(events(produced))
            proc = vcd.render_step(produced)
            if proc.returncode != 0 or events(produced)[len(before):] != ["attempt_started", "rerendered"]:
                problems.append("%s: restoring the exact %s bytes did not restore the rerender: %s"
                                % (shape, label, ((proc.stdout or "") + (proc.stderr or ""))[-300:]))
    return problems


# =====================================================================================================
# CL12 — the render boundary and the scans at unit level
# =====================================================================================================
@case("CL12", "the render boundary and the public-separation scans refuse at unit level")
def cl12():
    problems = []
    dests = ["downloads/unit-01/report.qmd", "downloads/unit-01/data.csv"]
    good = {"project": {"render": ["index.qmd", "labs/*.qmd", "!_state/"], "resources": ["assets/", "downloads/"]}}
    if labs.render_target_problems(good, dests):
        problems.append("a sound config was refused: %s" % labs.render_target_problems(good, dests))
    for label, render in (("a bare recursive glob", ["*.qmd"]), ("a downloads glob", ["downloads/**"]),
                          ("a download-route glob", ["downloads/unit-01/*.qmd"]), ("a directory entry", ["downloads"])):
        if not labs.render_target_problems({"project": {"render": render, "resources": ["downloads/"]}}, dests):
            problems.append("a render list with %s was admitted" % label)
    if not labs.render_target_problems({"project": {"render": ["index.qmd"], "resources": ["assets/"]}}, dests):
        problems.append("a config without downloads/ as a resource was admitted")
    work = str(scratch.new_scratch_dir(prefix="cdl-render-unit-"))
    stage = os.path.join(work, "out")
    os.makedirs(os.path.join(stage, "downloads", "unit-01"))
    os.makedirs(os.path.join(stage, "labs"))
    for rel, data in (("downloads/unit-01/data.csv", b"x,y\n1,2\n"), ("labs/index.html", b"<p>labs</p>"),
                      ("labs/unit-01.html", b"<p>lab</p>")):
        with open(os.path.join(stage, *rel.split("/")), "wb") as fh:
            fh.write(data)
    expected = {"lab_pages": ["labs/index.html", "labs/unit-01.html"],
                "downloads": [{"dest": "downloads/unit-01/data.csv", "sha256": _sha(os.path.join(stage, "downloads",
                                                                                                "unit-01", "data.csv")),
                               "bytes": 8}]}
    if labs.rendered_problems(stage, expected):
        problems.append("a sound staged site was refused: %s" % labs.rendered_problems(stage, expected))
    extra = os.path.join(stage, "downloads", "unit-01", "report.html")
    with open(extra, "wb") as fh:
        fh.write(b"<p>rendered</p>")
    if not labs.rendered_problems(stage, expected):
        problems.append("a download rendered to HTML was admitted")
    os.unlink(extra)
    with open(os.path.join(stage, "downloads", "unit-01", "data.csv"), "wb") as fh:
        fh.write(b"x,y\n1,3\n")
    if not labs.rendered_problems(stage, expected):
        problems.append("an altered download copy was admitted")
    os.unlink(os.path.join(stage, "downloads", "unit-01", "data.csv"))
    if not labs.rendered_problems(stage, expected):
        problems.append("a missing download copy was admitted")
    tree = os.path.join(work, "tree")
    os.makedirs(os.path.join(tree, "downloads", "unit-01"))
    os.makedirs(os.path.join(tree, "_site", "downloads", "unit-01"))
    with open(os.path.join(tree, "downloads", "unit-01", "a.R"), "w", encoding="utf-8") as fh:
        fh.write("# see _state/course_draft for details\n")
    with open(os.path.join(tree, "_site", "downloads", "unit-01", "b.qmd"), "w", encoding="utf-8") as fh:
        fh.write("digest %s\n" % ("a" * 64))
    found = sep_check.validate_tree(tree, include_rendered=True)
    if not any("a.R" in f for f in found) or not any("b.qmd" in f for f in found):
        problems.append("the separation scan does not cover staged and rendered downloads: %s" % found)
    return problems


# =====================================================================================================
# CL13 — the surface stays closed
# =====================================================================================================
@case("CL13", "no flag, parameter, or switch relabels work as synthetic; the kernel never reads the fixture "
              "authority; selected profiles and the historical ratification are not the candidate's to change")
def cl13():
    problems = []
    import inspect
    parser = authoring_cli.parser()
    sub = next(a for a in parser._actions if isinstance(a, __import__("argparse")._SubParsersAction))
    for command in ("draft-plan", "draft-approve", "draft-produce", "draft-revise", "draft-render"):
        flags = [s for action in sub.choices[command]._actions for s in action.option_strings]
        for flag in flags:
            if re.search(r"synthetic|lab|authority|activation|fixture", flag):
                problems.append("%s exposes %s" % (command, flag))
    for fn in (cd.prepare_plan, cd.resolve_plan, cd.produce, cd.revise_draft, cd.render_draft):
        for name in inspect.signature(fn).parameters:
            if re.search(r"synthetic|authority|activation|lab", name):
                problems.append("%s exposes the parameter %s" % (fn.__name__, name))
    for module in ("_course_draft.py", "_course_draft_labs.py"):
        text = open(os.path.join(ROOT, "scripts", module), encoding="utf-8").read()
        if "course_draft_lab_fixtures/authority" in text or "SYNTHETIC_AUTHORITY_SOURCE" in text:
            problems.append("%s reads the fixture authority source" % module)
        if re.search(r"os\.environ", text) and module == "_course_draft_labs.py":
            problems.append("%s consults the environment" % module)
    verb = re.compile(r"^(issue|mint|forge|sign|self_issue|authorize|approve|decide|grant|adjudicate|activate)", re.I)
    for name, obj in vars(labs).items():
        if callable(obj) and getattr(obj, "__module__", "") == "_course_draft_labs" and verb.match(name):
            problems.append("_course_draft_labs exposes a deciding-shaped callable: %s" % name)
    standing = _load_yaml(os.path.join(ROOT, "template_profiles",
                                       "site_layout.course_family_sections_quiet_math_standing.yml"))
    candidate = _load_yaml(os.path.join(ROOT, "template_profiles", "site_layout.course_family_instructional_labs.yml"))
    if (standing.get("site_presentation") or {}).get("requires_family"):
        problems.append("the standing presentation carries a family requirement")
    if (standing["site_presentation"]["css_asset"] != candidate["site_presentation"]["css_asset"]):
        problems.append("the candidate layout does not reuse the standing stylesheet by the same digest")
    if candidate.get("selection_decision_ref") or candidate.get("selected_by_decision"):
        problems.append("the candidate layout claims a standing-default binding")
    # the neutral v1.0 standing record (the 2026-12-12 epoch's selection) carries no family requirement either, and
    # the neutral lab successors pin its stylesheet by the same digest and claim no standing binding
    standing_v2 = _load_yaml(os.path.join(ROOT, *STANDING_V2_REL.split("/")))
    if (standing_v2.get("site_presentation") or {}).get("requires_family"):
        problems.append("the neutral standing presentation carries a family requirement")
    for rel in LAB_SUCCESSOR_V2_RELS:
        successor = _load_yaml(os.path.join(ROOT, *rel.split("/")))
        if (successor.get("site_presentation") or {}).get("css_asset") != \
                (standing_v2.get("site_presentation") or {}).get("css_asset"):
            problems.append("%s does not reuse the neutral standing stylesheet by the same digest" % rel)
        if successor.get("selection_decision_ref") or successor.get("selected_by_decision"):
            problems.append("%s claims a standing-default binding" % rel)
    baseline = _load_yaml(os.path.join(ROOT, "control_profiles", "course_draft_instructional_lab_baseline.yml"))
    if (baseline.get("settings") or {}).get("production_scope") or baseline.get("selection_decision_ref"):
        problems.append("the lab baseline could serve the notes slot or claims a standing binding")
    ratification = open(os.path.join(ROOT, "decisions", "authoring", "weekly_course_profile_ratification.yml"),
                        encoding="utf-8").read()
    if "lab_workshop_page_family_is_unhomed" not in ratification or "instructional_labs" in ratification:
        problems.append("the historical ratification was edited")
    return problems


# =====================================================================================================
# CL14 — the suite registers every direct dependency (corrective V01-002, R3)
# =====================================================================================================
PROOF_KEY = "course_draft_labs"
CHECK_KEY = "course_draft_instructional_lab"


def _direct_imports(rel):
    """The repository scripts one file imports, at module level or inside a function, by AST."""
    import ast
    with io.open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    return {"scripts/%s.py" % m for m in names if os.path.isfile(os.path.join(ROOT, "scripts", m + ".py"))}


@case("CL14", "every direct dependency of the lab module, checker, and validator, and every record they read, "
              "obliges the lab proof (and the checker's own, its self-test) in the suite")
def cl14():
    import validate_v3_suite as suite
    problems = []

    def obliged(path):
        return {k for surface, keys, _why in suite.GOVERNANCE_OBLIGATIONS
                if path == surface.rstrip("/") or path.startswith(surface.rstrip("/") + "/") for k in keys}

    module, checker, validator = ("scripts/_course_draft_labs.py", "scripts/check_course_draft_lab.py",
                                  "scripts/validate_v3_course_draft_labs.py")
    need = {module: {PROOF_KEY}, checker: {PROOF_KEY, CHECK_KEY}, validator: {PROOF_KEY}}
    # the checker's self-test runs its imports, and the proof exercises the checker; the module and the validator
    # are exercised by the proof alone (the checker does not import the module)
    for path in _direct_imports(checker) - set(need):
        need[path] = {PROOF_KEY, CHECK_KEY}
    for path in (_direct_imports(module) | _direct_imports(validator)) - set(need):
        need[path] = {PROOF_KEY}
    layout = _load_yaml(os.path.join(ROOT, *LAYOUT_REL.split("/")))
    records = {
        lab_check.PROPOSAL_PATH: {PROOF_KEY, CHECK_KEY},
        AUTHORITY["ordinary_activation"]: {PROOF_KEY, CHECK_KEY},
        AUTHORITY["synthetic_evaluation"]: {PROOF_KEY, CHECK_KEY},
        "examples/course_draft_lab_fixtures/README.md": {PROOF_KEY, CHECK_KEY},
        ".gitattributes": {PROOF_KEY, CHECK_KEY},
        BASELINE_REL: {PROOF_KEY},
        LAYOUT_REL: {PROOF_KEY},
        str(layout["site_presentation"]["css_asset"]["path"]): {PROOF_KEY},
        "template_profiles/site_layout.course_family_sections_quiet_math_standing.yml": {PROOF_KEY},
        STANDING_V2_REL: {PROOF_KEY},
        str(_load_yaml(os.path.join(ROOT, *STANDING_V2_REL.split("/")))["site_presentation"]["css_asset"]["path"]):
            {PROOF_KEY},
        "decisions/authoring/weekly_course_profile_ratification.yml": {PROOF_KEY},
        "control_profiles/course_draft_baseline.yml": {PROOF_KEY},
        "examples/course_draft_fixtures/plan.clean.yml": {PROOF_KEY},
    }
    for path, keys in records.items():
        need.setdefault(path, set()).update(keys)
    roster = {k for group in (suite.VALIDATORS, suite.CHECK_SELF_TESTS, suite.INTEGRITY) for k, _s, _w in group}
    for path, keys in sorted(need.items()):
        lacking = sorted(keys - obliged(path))
        if lacking:
            problems.append("%s is a direct dependency and obliges no %s" % (path, lacking))
        unrostered = sorted(obliged(path) - roster)
        if unrostered:
            problems.append("%s obliges unrostered key(s) %s" % (path, unrostered))
    return problems


# =====================================================================================================
# CL15 — internal page links close against the course's pages (corrective V01-002, R2)
# =====================================================================================================
def _notes(unit, fn):
    def mutate(manifest, inroot):
        entry = next(p for p in manifest["pages"] if str(p["unit_id"]) == unit)
        _edit(inroot, entry["source"], fn)
        rebind(entry, inroot)
        return manifest
    return mutate


def _positive_links(manifest, inroot):
    """A same-page anchor, fragments, cross-family and sibling links, the overviews, and navigation routes."""
    _page(0, lambda t: t.replace(
        "Make one new, empty folder for\nthe lab.",
        "Make one new, empty folder for\nthe lab. The [task steps](#your-task-step-by-step) come after the "
        "demonstration, the [exact posterior](../notes/unit-02.qmd#the-exact-posterior) is in the notes, and the "
        "[labs overview](index.qmd), [all labs](../labs/index.qmd), [the notes index](../notes/index.qmd), "
        "[unit 1](../notes/unit-01.qmd), [the syllabus](../syllabus.qmd), and [the resources](../resources/index.qmd) "
        "are one click away."))(manifest, inroot)
    _notes("unit-02", lambda t: t.replace("](../labs/unit-02.qmd)", "](../labs/unit-02.qmd#what-this-lab-is-for)"))(
        manifest, inroot)
    return manifest


@case("CL15", "internal notes/lab page links close against the course's pages at every layer, and the render "
              "boundary refuses a rendered site that disagrees with the source-to-output route mapping")
def cl15():
    problems = []
    # (a) through the real produce CLI: refused before any attempt begins, for the real cause
    for label, mutate, needle in (
            ("a notes page linking a companion lab its unit does not have",
             _notes("unit-01", lambda t: t.replace("[unit 2](unit-02.qmd)",
                                                   "[unit 2](unit-02.qmd), or [the unit 1 lab](../labs/unit-01.qmd)")),
             "carries no lab page"),
            ("a lab page linking the notes of a unit that does not exist",
             _page(0, lambda t: t.replace("[the unit 2 notes](../notes/unit-02.qmd)",
                                          "[the unit 3 notes](../notes/unit-03.qmd)", 1)),
             "carries no notes page")):
        world = approved_world("mixed", "links")
        lab_bundle(world, mutate)
        refusal(world, vcd.produce_step, (needle,), label, problems, no_attempt=True)
    # (b) each layer refuses on its own: the kernel's plan-bound check and the standalone structural check
    world = approved_world("lab_led", "links-layers")
    manifest = lab_bundle(world, _page(0, lambda t: t.replace(
        "[Lab 2](unit-02.qmd)", "[Lab 2](unit-02.qmd), after rereading [the unit notes](../notes/unit-01.qmd),")))
    resolved = _load_yaml(world["resolved_plan"])
    approved = [s["url"] for s in resolved["source_posture"]["open_sources"] if s.get("url")]
    found, _adv, _meas = labs.bundle_lab_problems(manifest, resolved, world["input_root"], approved_urls=approved)
    if not any("carries no notes page" in p for p in found):
        problems.append("the kernel's plan-bound lab check admitted a lab page linking absent notes: %s" % found[:2])
    found = lab_check.bundle_check.validate_bundle(manifest, input_root=world["input_root"])
    if not any("carries no notes page" in p for p in found):
        problems.append("the standalone structural check admitted a lab page linking absent notes: %s" % found[:2])
    # (c) positive controls produce and rerender, and the promoted preview agrees with the route mapping
    world = approved_world("mixed", "links-positive")
    lab_bundle(world, _positive_links)
    proc = vcd.produce_step(world)
    if proc.returncode != 0:
        problems.append("valid anchors, fragments, cross-family links and routes did not produce: %s"
                        % ((proc.stdout or "") + (proc.stderr or ""))[-500:])
    else:
        target = world["target"]
        receipt = _load_yaml(os.path.join(target, *cd.RECEIPT_REL.split("/")))
        block = receipt.get("instructional_labs") or {}
        expected = labs.expected_render(block.get("staged_labs") or [], block.get("staged_downloads") or [],
                                        staged_pages=receipt.get("staged_pages") or [], source_root=target)
        lab_links = set((expected.get("page_links") or {}).get("labs/unit-02.qmd") or [])
        for route in ("labs/index.qmd", "notes/index.qmd", "notes/unit-01.qmd", "notes/unit-02.qmd",
                      "syllabus.qmd", "resources/index.qmd"):
            if route not in lab_links:
                problems.append("the route map of labs/unit-02.qmd lacks %s: %s" % (route, sorted(lab_links)))
        found = labs.rendered_problems(os.path.join(target, "_site"), expected, forbidden_names=(APPROVER,))
        if found:
            problems.append("the promoted preview disagrees with the route mapping: %s" % found[:3])
        before = list(events(world))
        proc = vcd.render_step(world)
        if proc.returncode != 0 or events(world)[len(before):] != ["attempt_started", "rerendered"]:
            problems.append("the positive-control draft did not rerender: %s" % ((proc.stdout or "") + (proc.stderr or ""))[-300:])
    # (d) the render boundary itself, at unit level (production and rerender both call it before promotion)
    work = str(scratch.new_scratch_dir(prefix="cdl-routes-unit-"))
    src, out = os.path.join(work, "src"), os.path.join(work, "out")
    files = {os.path.join(src, "labs", "unit-01.qmd"): "# Lab\n\nRead [the notes](../notes/unit-01.qmd#part), then "
                                                       "[all labs](index.qmd).\n",
             os.path.join(src, "notes", "unit-01.qmd"): "# Notes\n\nTry [the lab](../labs/unit-01.qmd).\n",
             os.path.join(out, "labs", "index.html"): '<a href="unit-01.html">Lab 1</a>',
             os.path.join(out, "labs", "unit-01.html"): '<a href="../notes/unit-01.html#part">notes</a> '
                                                        '<a href="./index.html">labs</a> <a href="#top">top</a> '
                                                        '<a href="https://example.org/guide">guide</a>',
             os.path.join(out, "notes", "unit-01.html"): '<a href="../labs/unit-01.html">the lab</a>'}

    def lay(overrides=None, drop=()):
        for path, body in dict(files, **(overrides or {})).items():
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(body)
        for path in drop:
            os.unlink(path)
    staged_labs = [{"unit_id": "unit-01", "dest": "labs/unit-01.qmd", "sha256": "0" * 64, "bytes": 1,
                    "role": "companion", "title": "Lab 1"}]
    staged_pages = [{"unit_id": "unit-01", "dest": "notes/unit-01.qmd", "sha256": "0" * 64, "title": "Notes 1"}]
    try:
        lay()
        expected = labs.expected_render(staged_labs, [], staged_pages=staged_pages, source_root=src)
        if labs.rendered_problems(out, expected):
            problems.append("a sound staged site was refused: %s" % labs.rendered_problems(out, expected))
        for label, overrides, drop, needle in (
                ("a link target the staged site does not carry", None, (os.path.join(out, "notes", "unit-01.html"),),
                 "the preview would carry a dead link"),
                ("a staged page with no rendered page", None, (os.path.join(out, "labs", "unit-01.html"),),
                 "has no rendered labs/unit-01.html"),
                ("a rendered link left pointing at a source page",
                 {os.path.join(out, "notes", "unit-01.html"): '<a href="../labs/unit-01.qmd">the lab</a>'}, (),
                 "reaches no file of the staged site")):
            lay(overrides, drop)
            found = labs.rendered_problems(out, expected)
            if not any(needle in f for f in found):
                problems.append("the render boundary admitted %s: %s" % (label, found[:3]))
            lay()
    finally:
        rt.force_writable(work)
        scratch.discard(work)
    return problems


# =====================================================================================================
# CL16 — well-formed CSV quoting stays admitted (corrective V01-002, R4 positive controls)
# =====================================================================================================
@case("CL16", "well-formed CSV quoting under the standard dialect is admitted through production and staged and "
              "copied byte-identical")
def cl16():
    problems = []
    fixture = open(os.path.join(LAB_FIX, "lab_led", "downloads", "unit-01", "reaction-times.csv"), "rb").read()
    quoted = fixture + b'"p13, extra",quiet,300\n"p14 ""x""",quiet,301\n"p15\nnote",quiet,302\n'
    for label, data in (("quoted commas, doubled quotes and an embedded newline", quoted),
                        ("CRLF line endings", fixture.replace(b"\n", b"\r\n"))):
        world = approved_world("lab_led", "csv")
        lab_bundle(world, _raw("reaction-times.csv", data))
        proc = vcd.produce_step(world)
        if proc.returncode != 0:
            problems.append("a CSV with %s was refused: %s" % (label, ((proc.stdout or "") + (proc.stderr or ""))[-400:]))
            continue
        for where in ((world["target"],), (world["target"], "_site")):
            copy = os.path.join(*(where + ("downloads", "unit-01", "reaction-times.csv")))
            if not os.path.isfile(copy) or open(copy, "rb").read() != data:
                problems.append("the CSV with %s is not byte-identical at %s" % (label, copy))
    return problems


# =====================================================================================================
# CL17 — the ACTUAL owner activation corroborates at plan resolution (activation, 2026-09-26)
# =====================================================================================================
# Environment variables a would-be relabeling might try. None is read by anything; they must change nothing.
WOULD_BE_SWITCHES = {"CURRICULUM_AGENT_V3_SYNTHETIC": "1", "CURRICULUM_AGENT_V3_LAB_AUTHORITY": "synthetic_evaluation",
                     "COURSE_DRAFT_LAB_AUTHORITY": "synthetic_evaluation", "COURSE_DRAFT_SYNTHETIC_EVALUATION": "1",
                     "SYNTHETIC_EVALUATION": "1", "LAB_AUTHORITY_SOURCE": lab_check.SYNTHETIC_AUTHORITY_SOURCE}


def actual_binding():
    """The binding every plan resolved under the ACTUAL committed owner activation must carry."""
    rel = AUTHORITY["ordinary_activation"]
    return {"kind": "ordinary_activation", "record": rel, "sha256": _sha(os.path.join(ROOT, *rel.split("/")))}


def _ordinary_course(world_tag):
    """A lab-led world under an ORDINARY (non-SYN) course id and a syllabus no synthetic authority names; its
    content is still wholly synthetic and it never leaves WORK."""
    def mutate(plan):
        plan["course"]["course_id"] = "STAT-12362"
        plan["syllabus"]["path"] = "syllabus.ordinary.md"
        return plan
    world = new_world("lab_led", world_tag, mutate)
    path = os.path.join(world["input_root"], "syllabus.ordinary.md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# A course syllabus for a disposable validation world\n\nTwo studio labs, Fall 2099.\n")
    plan = _load_yaml(os.path.join(world["input_root"], "plan.yml"))
    plan["syllabus"]["sha256"] = _sha(path)
    _write_yaml(os.path.join(world["input_root"], "plan.yml"), plan)
    return world


@case("CL17", "the ACTUAL owner activation corroborates: Matt Hester's ratified decision of 2026-09-26, bound to the "
              "committed proposal; the real gate at the actual root admits synthetic and ordinary plans as "
              "ordinary_activation at its raw digest; no switch relabels")
def cl17():
    problems = []
    rel = AUTHORITY["ordinary_activation"]
    path = os.path.join(ROOT, *rel.split("/"))
    if not os.path.isfile(path):
        return ["no owner activation stands at %s" % rel]
    want = actual_binding()
    with open(path, "rb") as fh:
        if b"\r" in fh.read():
            problems.append("the committed owner activation carries CR bytes; plans bind its raw digest")
    record = _load_yaml(path)
    found = lab_check.validate_authority(record, root=ROOT, expected_kind="ordinary_activation")
    if found:
        problems.append("the committed owner activation does not validate: %s" % found[:3])
    expected = {"authority_kind": "ordinary_activation", "status": "ratified", "decision_maker": "Matt Hester",
                "decision_source": "explicit_decision_in_session", "activated_on": "2026-09-26"}
    got = {key: str(record.get(key)) for key in expected}
    if got != expected:
        problems.append("the owner activation does not record Matt Hester's ratified in-session decision of "
                        "2026-09-26: %r" % got)
    proposal_path = os.path.join(ROOT, *lab_check.PROPOSAL_PATH.split("/"))
    if record.get("capability") != {"record": lab_check.PROPOSAL_PATH, "sha256": _sha(proposal_path)}:
        problems.append("the owner activation does not bind the committed proposal by path and digest: %r"
                        % record.get("capability"))
    # the real gate at the actual root: both synthetic fixture plans, and an ordinary course id, resolve under it
    for world in (new_world("lab_led", "actual-lab-led"), new_world("mixed", "actual-mixed"),
                  _ordinary_course("actual-ordinary")):
        label = "%s (%s)" % (world["shape"], _load_yaml(os.path.join(world["input_root"], "plan.yml"))["course"]["course_id"])
        resolved, message = resolve_in(ROOT, world)
        if message:
            problems.append("the actual activation did not admit the %s plan: %s" % (label, message[:300]))
            continue
        block = resolved.get(labs.FAMILY_ID) or {}
        if block.get("authority") != want:
            problems.append("the %s plan binds %r, not the actual owner activation %r" % (label, block.get("authority"), want))
        if any("synthetic evaluation" in q for q in block.get("qualifications") or []):
            problems.append("the %s plan carries the synthetic-evaluation qualification" % label)
        binding, _record = labs.resolve_authority(resolved, ROOT)
        if binding != want:
            problems.append("the gate does not re-corroborate the %s plan's bound record: %r" % (label, binding))
    # no switch relabels: the real CLI at the actual root binds the owner activation with the would-be switches set...
    env = dict(os.environ, **WOULD_BE_SWITCHES)
    world = new_world("mixed", "actual-switches")
    proc = real_cli(["draft-plan", "--plan", "plan.yml", "--input-root", world["input_root"], "--json"],
                    cwd=world["work"], env=env)
    if proc.returncode != 0:
        problems.append("the real CLI at the actual root refused the mixed plan: %s" % (proc.stdout + proc.stderr)[-400:])
    else:
        resolved = _load_yaml(json.loads(proc.stdout)["resolved_plan"])
        if (resolved.get(labs.FAMILY_ID) or {}).get("authority") != want:
            problems.append("with would-be switches set, the real CLI bound %r"
                            % (resolved.get(labs.FAMILY_ID) or {}).get("authority"))
    # ...and with NO authority (the gate world), the same switches relabel nothing: the CLI run from that copy refuses
    inactive = gate_root()
    set_authority(inactive, "ordinary_activation", None)
    set_authority(inactive, "synthetic_evaluation", None)
    world = new_world("lab_led", "inactive-switches")
    before = sorted(os.listdir(world["input_root"]))
    proc = subprocess.run([sys.executable, "-B", os.path.join(inactive, "scripts", "authoring_cli.py"), "draft-plan",
                           "--plan", "plan.yml", "--input-root", world["input_root"], "--json"],
                          capture_output=True, text=True, cwd=world["work"], env=env)
    if proc.returncode == 0 or "not activated in this repository" not in proc.stdout + proc.stderr:
        problems.append("with no authority and would-be switches set, a lab plan was not refused as not activated: %s"
                        % (proc.stdout + proc.stderr)[-400:])
    if sorted(os.listdir(world["input_root"])) != before:
        problems.append("the refused plan step under would-be switches wrote into the input root")
    return problems


# =====================================================================================================
# CL18 — the ordinary lifecycle under the ACTUAL owner activation (activation, 2026-09-26)
# =====================================================================================================
@case("CL18", "under the ACTUAL owner activation, lab-led and mixed courses on synthetic content: real-CLI plan and "
              "approval at the actual root with one question, then production, recognition and rerender in the "
              "activation mirror, the receipt binding the actual record")
def cl18():
    problems = []
    want = actual_binding()
    mirror = activation_mirror()
    if _sha(os.path.join(mirror, *want["record"].split("/"))) != want["sha256"]:
        problems.append("the activation mirror's owner activation is not the committed record's bytes")
    for shape, first, expect_notes, sidebar in (("lab_led", "labs/unit-01.qmd", False, ["Labs", "Resources"]),
                                                ("mixed", "notes/unit-01.qmd", True, ["Notes", "Labs", "Resources"])):
        try:
            world = ordinary_world(shape, "ordinary-" + shape)
        except AssertionError as exc:
            problems.append(str(exc)[:600])
            continue
        # the plan and approval steps at the actual root wrote only these artifacts, into the world's input root
        d12 = world["plan_digest"][:12]
        want_names = sorted(["plan.yml", fixture_plan(shape)["syllabus"]["path"], "plan.resolved.%s.yml" % d12,
                             "approval_summary.%s.md" % d12, "approval_template.%s.yml" % d12,
                             "approval.%s.yml" % d12])
        if sorted(os.listdir(world["input_root"])) != want_names:
            problems.append("%s: the input root holds %s, not exactly %s"
                            % (shape, sorted(os.listdir(world["input_root"])), want_names))
        if os.path.exists(root_ledger(world)):
            problems.append("%s: an attempt history appeared under the actual root" % shape)
        resolved = _load_yaml(world["resolved_plan"])
        block = resolved.get(labs.FAMILY_ID) or {}
        if block.get("authority") != want:
            problems.append("%s: the plan binds %r, not the actual owner activation" % (shape, block.get("authority")))
        if any("synthetic evaluation" in q for q in block.get("qualifications") or []):
            problems.append("%s: an ordinary plan carries the synthetic-evaluation qualification" % shape)
        if cd.plan_digest(cd.resolve_plan(resolved, world["input_root"], root=mirror)) != world["plan_digest"]:
            problems.append("%s: the plan the actual root resolved does not re-resolve identically in the activation "
                            "mirror" % shape)
        text = open(world["approval_summary"], encoding="utf-8").read()
        asked = [ln for ln in text.splitlines() if ln.strip().endswith("?")
                 and not ln.lstrip().startswith(("-", "*")) and not re.match(r"^\s*\d+\.", ln)]
        if asked != [cd.APPROVAL_QUESTION]:
            problems.append("%s: the summary asks %r" % (shape, asked))
        for needle in ("## Labs", "planned under the lab path as its owner activated it", "never for how well they teach",
                       "Building the preview never runs them"):
            if needle not in text:
                problems.append("%s: the ordinary summary lacks %r" % (shape, needle))
        for raw in ("synthetic evaluation", "instructional_labs", "ordinary_activation", "synthetic_evaluation",
                    "control_profile:", "template_profile:", "lab_production_scope"):
            if raw in text:
                problems.append("%s: the ordinary summary shows %r" % (shape, raw))
        if sep_check.scan_text(text):
            problems.append("%s: the summary carries machine vocabulary: %s" % (shape, sep_check.scan_text(text)[:3]))
        if world["approval"].get("plan_digest") != world["plan_digest"] \
                or world["approval"].get("approved_by") != APPROVER:
            problems.append("%s: the approval does not bind the plan the actual root resolved" % shape)
        # production, idempotent recognition and a governed rerender in the activation mirror
        lab_bundle(world)
        proc = ordinary_produce(world)
        if proc.returncode != 0:
            problems.append("%s: production under the owner activation refused: %s"
                            % (shape, ((proc.stdout or "") + (proc.stderr or ""))[-600:]))
            continue
        if activation_events(world)[-2:] != ["attempt_started", "produced"]:
            problems.append("%s: production did not settle as produced: %s" % (shape, activation_events(world)[-3:]))
        world["first_page"] = first
        _shape_checks(world, problems, expect_notes=expect_notes, sidebar=sidebar, authority_kind="ordinary_activation")
        receipt = _load_yaml(os.path.join(world["target"], *cd.RECEIPT_REL.split("/")))
        if ((receipt.get("instructional_labs") or {}).get("authority") or {}) != want:
            problems.append("%s: the receipt does not bind the actual owner activation by path and digest" % shape)
        proc = ordinary_produce(world)
        if proc.returncode != 0 or activation_events(world)[-1:] != ["recognized_prior_success"]:
            problems.append("%s: a matching second produce was not recognized: %s" % (shape, activation_events(world)[-3:]))
        before = list(activation_events(world))
        proc = ordinary_render(world)
        if proc.returncode != 0 or activation_events(world)[len(before):] != ["attempt_started", "rerendered"]:
            problems.append("%s: the governed rerender did not complete: %s"
                            % (shape, ((proc.stdout or "") + (proc.stderr or ""))[-300:]))
        else:
            _shape_checks(world, problems, expect_notes=expect_notes, sidebar=sidebar,
                          authority_kind="ordinary_activation")
        if os.path.exists(root_ledger(world)):
            problems.append("%s: an attempt history appeared under the actual root" % shape)
    if _mirrored_files(mirror) != _mirrored_files(ROOT):
        problems.append("the activation mirror's files no longer equal the checkout's after production")
    return problems


# =====================================================================================================
# CL19 — malformed, drifted, and changed-proposal owner records refuse (activation, 2026-09-26)
# =====================================================================================================
@case("CL19", "owner records derived from the ACTUAL activation refuse when malformed, drifted, or bound to a changed "
              "proposal, at resolution, production and rerender; no fall-through; the exact bytes restore")
def cl19():
    problems = []
    rel = AUTHORITY["ordinary_activation"]
    actual_path = os.path.join(ROOT, *rel.split("/"))
    actual_bytes = open(actual_path, "rb").read()
    actual = _load_yaml(actual_path)
    # (a) resolution in the gate world, under the ACTUAL bytes placed at the fixed path
    root = gate_root()
    set_authority(root, "synthetic_evaluation", None)
    set_authority(root, "ordinary_activation", actual_bytes)
    world = new_world("mixed", "gate-actual")
    resolved, message = resolve_in(root, world)
    if message:
        set_authority(root, "ordinary_activation", None)
        return ["the actual owner activation did not admit the mixed plan in the gate world: %s" % message[:300]]
    if (resolved[labs.FAMILY_ID].get("authority") or {}).get("sha256") != _sha(actual_path):
        problems.append("the gate world's plan does not bind the actual record's digest")
    grants = dict(actual.get("grants_no_authority") or {})
    capability = dict(actual.get("capability") or {})
    for label, bad in {
            "a machine decider": dict(actual, decision_maker="the course draft kernel"),
            "recorder equals decider": dict(actual, recorded_by=actual.get("decision_maker")),
            "a flipped grant": dict(actual, grants_no_authority=dict(grants, real_course_run=True)),
            "an unknown key": dict(actual, may_publish=True),
            "a missing meaning": {k: v for k, v in actual.items() if k != "meaning"},
            "a mission as decision source": dict(actual, decision_source="mission_directive"),
            "a proposed status": dict(actual, status="proposed"),
            "a date before the proposal": dict(actual, activated_on="2026-09-24"),
            "a changed proposal digest": dict(actual, capability=dict(capability, sha256="0" * 64)),
    }.items():
        set_authority(root, "ordinary_activation", bad)
        _r, message = resolve_in(root, world)
        if not message or "does not validate" not in message:
            problems.append("a copy of the actual activation with %s was not refused: %s"
                            % (label, (message or "resolved")[:200]))
    # an invalid owner record beside a VALID synthetic authority never falls through, even for a synthetic plan
    set_authority(root, "ordinary_activation", dict(actual, decision_maker="the course draft kernel"))
    set_authority(root, "synthetic_evaluation", open(SYNTHETIC_SOURCE, "rb").read())
    _r, message = resolve_in(root, world)
    if not message or "does not validate" not in message:
        problems.append("an invalid owner record fell through to the synthetic authority: %s" % (message or "resolved")[:200])
    set_authority(root, "synthetic_evaluation", None)
    # drift after resolution: the plan resolved under the actual bytes refuses once they change or go, and resolves
    # again, identically, once the exact bytes are back
    for label, data, needle in (("an edited", actual_bytes + b"# an edit after resolution\n", "LAB AUTHORITY DRIFT"),
                                ("a withdrawn", None, "no longer stands")):
        set_authority(root, "ordinary_activation", data)
        _r, message = resolve_in(root, world, resolved)
        if not message or needle not in message:
            problems.append("a plan resolved under the actual activation was not refused under %s one: %s"
                            % (label, (message or "resolved")[:200]))
    set_authority(root, "ordinary_activation", actual_bytes)
    again, message = resolve_in(root, world, resolved)
    if message or cd.plan_digest(again) != cd.plan_digest(resolved):
        problems.append("restoring the exact activation bytes did not restore the resolution: %s"
                        % (message or "the plan digest differs")[:200])
    # bound to a changed proposal: the actual activation over an edited proposal admits nothing, and a plan resolved
    # before the edit refuses as drift; the exact proposal bytes restore both
    proposal = os.path.join(root, *lab_check.PROPOSAL_PATH.split("/"))
    original = open(proposal, "rb").read()
    try:
        with open(proposal, "wb") as fh:
            fh.write(original + b"\n# an edit after the activation\n")
        _r, message = resolve_in(root, new_world("lab_led", "gate-actual-proposal"))
        if not message or "does not validate" not in message or "authorizes nothing" not in message:
            problems.append("the actual activation admitted a plan over a changed proposal: %s"
                            % (message or "resolved")[:300])
        _r, message = resolve_in(root, world, resolved)
        if not message or "LAB AUTHORITY DRIFT" not in message:
            problems.append("a plan resolved before the proposal changed was not refused: %s"
                            % (message or "resolved")[:200])
    finally:
        with open(proposal, "wb") as fh:
            fh.write(original)
    _r, message = resolve_in(root, world, resolved)
    if message:
        problems.append("restoring the exact proposal bytes did not restore the resolution: %s" % message[:200])
    set_authority(root, "ordinary_activation", None)
    # (b) production and rerender in the activation mirror: a draft produced under the actual activation refuses to
    # rerender, before its attempt begins, once the activation or the proposal changes or the activation goes; an
    # approved plan refuses to produce the same way; the exact bytes restore both
    mirror = activation_mirror()
    produced = ordinary_produced_world("lab_led", "drift")
    pending = ordinary_world("mixed", "drift-pending")
    lab_bundle(pending)
    site = os.path.join(produced["target"], "_site")
    comment = lambda data: data + b"\n# an edit after production\n"  # noqa: E731
    for label, rel_edit, fn, render_needles, produce_needles in (
            ("the owner activation edited", rel, comment, ("changed since this draft was produced",),
             ("LAB AUTHORITY DRIFT",)),
            ("the owner activation withdrawn", rel, None, ("no longer stands",), ("no longer stands",)),
            ("the proposal edited", lab_check.PROPOSAL_PATH, comment, ("changed since this draft was produced",),
             ("LAB AUTHORITY DRIFT",))):
        before_site = _tree_digest(site)
        before = list(activation_events(produced))
        with _mirror_edit(rel_edit, fn, mirror=mirror):
            proc = ordinary_render(produced)
            refusal(pending, ordinary_produce, produce_needles, "production with %s" % label, problems,
                    history=activation_events)
        out = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode == 0:
            problems.append("a rerender with %s was NOT refused" % label)
        elif not any(needle in out for needle in render_needles):
            problems.append("a rerender with %s refused for another reason: %s" % (label, out[-400:]))
        if list(activation_events(produced)) != before:
            problems.append("a rerender with %s recorded %s; it must refuse before its attempt begins"
                            % (label, activation_events(produced)[len(before):]))
        if _tree_digest(site) != before_site:
            problems.append("a rerender with %s changed the preview" % label)
    before = list(activation_events(produced))
    proc = ordinary_render(produced)
    if proc.returncode != 0 or activation_events(produced)[len(before):] != ["attempt_started", "rerendered"]:
        problems.append("restoring the exact bytes did not restore the rerender: %s"
                        % ((proc.stdout or "") + (proc.stderr or ""))[-300:])
    proc = ordinary_produce(pending)
    if proc.returncode != 0 or activation_events(pending)[-1:] != ["produced"]:
        problems.append("restoring the exact bytes did not restore production: %s"
                        % ((proc.stdout or "") + (proc.stderr or ""))[-300:])
    if _mirrored_files(mirror) != _mirrored_files(ROOT):
        problems.append("the activation mirror's files were not restored to the checkout's bytes")
    return problems


# =====================================================================================================
# CL20 - a lab titled after a chemistry topic (CURR-HARNESS-V1-FINAL-TIDY-001)
# =====================================================================================================
def _retitled(title, extra=""):
    """The plan and bundle mutations that give the mixed course's one lab another title, on its page too."""
    def plan(p):
        p["instructional_labs"]["labs"][0]["title"] = title
        return p

    def bundle(manifest, inroot):
        entry = manifest["labs"][0]
        entry["title"] = title
        path = os.path.join(inroot, *str(entry["source"]).split("/"))
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        lines[next(i for i, line in enumerate(lines) if line.startswith("# "))] = "# " + title
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + extra)
        rebind(entry, inroot)
        return manifest
    return plan, bundle


@case("CL20", "a lab titled \"Solutions: Preparing a Dilution\" goes from plan to site; a lab title that heads answers "
              "refuses at the plan step, and an answer on the lab's page refuses before any write")
def cl20():
    problems = []
    good = "Solutions: Preparing a Dilution"
    lab_mirror()
    for title in ("Solutions: 42", "Worked Solutions: Dilution", "Solution: Dilution", "Answer key: Lab 1"):
        world = new_world("mixed", "solutions", _retitled(title)[0])
        proc = plan_cli(world)
        if proc.returncode == 0 or "title carries forbidden private/graded content" not in (proc.stderr + proc.stdout):
            problems.append("the lab title %r was not refused as an answer heading: %s"
                            % (title, (proc.stderr or proc.stdout)[-300:]))
    plan, bundle = _retitled(good, "\n\nSolutions: 42\n")
    world = approved_world("mixed", "solutions", plan)
    lab_bundle(world, bundle)
    proc = vcd.produce_step(world)
    if proc.returncode == 0 or "private/graded" not in (proc.stderr + proc.stdout) or os.path.exists(world["target"]):
        problems.append("an answer on the lab's page was not refused before any write: %s"
                        % (proc.stderr or proc.stdout)[-300:])
    lab_bundle(world, _retitled(good)[1])
    proc = vcd.produce_step(world)
    if proc.returncode != 0:
        problems.append("the retitled lab was not produced: %s" % (proc.stderr or proc.stdout)[-600:])
    else:
        for rel in ("labs/unit-02.qmd", "labs/index.qmd"):
            with open(os.path.join(world["target"], *rel.split("/")), encoding="utf-8") as fh:
                if good not in fh.read():
                    problems.append("%s does not carry the lab title" % rel)
    return problems


TESTS = [cl01, cl02, cl03, cl04, cl05, cl06, cl07, cl08, cl09, cl10, cl11, cl12, cl13, cl14, cl15, cl16, cl17, cl18,
         cl19, cl20]


def main(argv=None):
    selected = set(argv if argv is not None else sys.argv[1:])
    unknown = selected - {t.__name__ for t in TESTS}
    if unknown:
        print("unknown case id(s): %s" % sorted(unknown))
        return 2
    before = _tree_digest(ROOT)
    try:
        for test in TESTS:
            if not selected or test.__name__ in selected:
                test()
    finally:
        vcd.discard_mirror()
        for key in ("gate_work", "activation_work"):
            if _STATE.get(key):
                rt.force_writable(_STATE[key])
                scratch.discard(_STATE[key])
    after = _tree_digest(ROOT)
    failures = [r for r in RESULTS if r["problems"]]
    print("validate_v3_course_draft_labs — the public instructional-lab family, activated 2026-09-26 (synthetic "
          "evidence)")
    for row in RESULTS:
        if row["problems"]:
            print("%s %s: FAIL — %s" % (row["id"], row["name"], row["problems"][0]))
            for problem in row["problems"]:
                print("        ERROR: %s" % problem)
        else:
            print("%s %s: OK" % (row["id"], row["name"]))
    drift = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    if drift:
        failures.append({"id": "TREE", "problems": drift})
        print("TREE tracked-tree integrity: FAIL — %d path(s) changed: %s" % (len(drift), drift[:5]))
    else:
        print("TREE tracked-tree integrity: OK — the real tree is byte-identical")
    errors = sum(len(r["problems"]) for r in failures)
    print("RESULT: %d ERROR" % errors)
    print("VERDICT: %s" % ("OK (the lab family's boundaries hold on synthetic evidence: inactive, synthetic "
                           "evaluation, and the actual owner activation)" if not errors else "FAIL"))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
