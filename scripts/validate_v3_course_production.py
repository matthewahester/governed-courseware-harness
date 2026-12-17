#!/usr/bin/env python3
"""validate_v3_course_production — AW-2: the human-granted, single-use, composition-pinned Course Production run.

Every world here is SYNTHETIC and built in a unique unsynced scratch directory: a synthetic charter, a
synthetic grant naming a synthetic HUMAN (the committed clean fixture's own posture), a request derived from
the committed AW-0 runtime fixture, and session-rendered figure bytes this file writes itself. Nothing
depends on a real course and nothing can write to one, and the tracked tree is hashed before and after so
"writes nothing into the tracked tree" is measured, not promised.

THE MIRROR HARNESS (CURR-AW2-BOUNDARY-CORRECTIVE-002). `produce()` deliberately has NO root/ledger_root
parameter any more: ledger, lock, and witness state derive from the executing module's own canonical
repository root, so a caller cannot redirect the spend record to an alternate empty directory and mint a
second use. This validator therefore builds ONE byte-for-byte MIRROR of the repository in scratch per run
(everything except .git, _state, __pycache__, _site, .quarto, node_modules) and drives every functional
produce() case through `python <mirror>/scripts/authoring_cli.py produce ...` — the mirror's scripts ARE
the code under test at their own canonical root, and every ledger/lock/witness byte lands in the mirror,
never in the real repository. The one case that needs in-process instrumentation (CP16, the mid-run
charter swap) imports the MIRROR's modules under sys.path/module isolation and restores the real modules
afterwards. Loader-level unit cases (ledger, witness, revision refusals) keep using the REAL repository's
loader APIs with explicit scratch root= — that layer is the model, not the seam, and its root parameters
are legitimate instrumentation.

WHAT THE SYNTHETIC GRANTS ARE AND ARE NOT. The cases construct grant RECORDS in order to measure the loader
and the executor against them — binding a charter digest computed moments earlier and composition pins read
from the real registry. That is instrumentation, not authority: every constructed grant names a synthetic
human, authorizes only a scratch directory, and the module under test decides whether it runs. CP01 keeps
this honest the other way around: `scripts/course_production_grant.py` itself exposes NO path that could
mint, issue, or write a grant, discharged by source inspection (the AW-1 idiom), never by assertion.

THE SEQUENCE UNDER TEST, carried whole from RP-1 to the course level:

    a CONFIRMED CHARTER is not an AUTHORIZATION   (CP03: the clean pair runs; every degraded pair refuses)
    an AUTHORIZATION    is not an EXECUTION       (CP04: the ledger's boundary is the spend, monotonically)
    an EXECUTION        is not an ACCEPTANCE      (CP06: the receipt reports; every advisory shortfall on
                                                   its face; provenance says model_drafted_under_grant;
                                                   nothing is release-ready)

CP06 is the money case: one bounded mirror-CLI round-trip into a scratch target — course root created,
honest provenance on every page record, the mirror ledger settled exercised_successfully, the per-grant
boundary witness present, and NOT ONE byte outside the authorized target root and the mirror's ledger
directory.

COVERAGE MAP (CP01-CP15 carried and reworked onto the mirror seam; CP16-CP22 new for the boundary
corrective):
    CP01  no minting path: source inspection over the loader module (real file, read-only)
    CP02  the registered checkable's own --self-test, as a subprocess
    CP03  loader: a clean synthetic pair is runnable; author/drift/pin/unit degradations refuse by name
    CP04  loader ledger: the boundary is the spend; post-boundary release and tampering refuse
    CP05  mirror CLI: an invalid grant and a course/units/root-mismatched request refuse, by name, with
          zero target bytes and zero ledger events
    CP06  the money case, through the mirror CLI wall to wall
    CP07  a request that changes charter-governed intent or outcomes refuses BEFORE any write
    CP08  a human-confirmed charter REVISION runs bounded through the mirror CLI; a mis-bound effective
          digest and post-revision base drift each refuse (loader level)
    CP09  the staging ancestry guard, plus the mirror-CLI refusal for a target below a public tree
    CP10  contention through the mirror CLI: rival lock file and live hold refuse with no ledger touch, a
          rival target survives the loser, exactly one winner settles, no ledger event is lost
    CP11  the boundary witness (loader level): deleted individual ledger reads INDETERMINATE; unreadable
          and wrong-schema witnesses fail closed
    CP12  a checker-only malformed grant is blocked by the REAL registered check, in preflight and via
          the mirror CLI
    CP13  labs chrome: honest empty stub from the Labs-bearing layout; a NAMED lab family refuses unhomed
    CP14  the CLI seam itself: --json --dry-run writes nothing (no target, no ledger, no lock, no
          witness); the positive run prints COURSE PRODUCTION DRAFT CANDIDATE; a refusal exits 2 as JSON
    CP15  the durable evidence parsed from DISK: real registered-check entry, honest provenance, the
          advisory-shortfall correspondence, the charter binding, the page's own Prose provenance section
    CP16  a charter mutated BETWEEN initial preflight and the LOCKED FINAL AUTHORIZATION SNAPSHOT refuses
          under the lock, before any reservation or write (in-process, mirror modules, instrumented
          load_charter)
    CP17  the FULL charter_confirmation match: a request differing in ONLY `source`, and one in ONLY
          `scope`, each refuse naming exactly the differing field
    CP18  no root/ledger_root replay path: produce()'s signature and the CLI parser expose no such
          parameter, and deleting an exercised grant's staged target does NOT resurrect the grant — the
          re-invocation is refused as spent from the canonical state root
    CP19  two DISTINCT grants concurrently exercising the per-grant witness path: no lost rows, no
          cross-contamination, neither deletes the other's state
    CP20  deleting EITHER exercised grant's individual ledger (witness surviving) reads INDETERMINATE and
          not runnable, independently, without disturbing the other grant
    CP21  revision strictness: each required contract field omitted refuses by name; a revision dated
          AFTER grant issuance refuses; an ambiguous date refuses; the valid revision still matches
    CP22  corrupt ledger and corrupt witness inputs return the CONTROLLED refusal through the mirror CLI:
          exit 2, the JSON refusal shape, no traceback, no target, no new ledger event
    CP23  a grant revoked (rewritten) BETWEEN preflight and the locked snapshot refuses as GRANT DRIFT
          under the lock — zero ledger events, no witness, no lock residue, no target (in-process,
          mirror modules, instrumented cpg.load)
    CP24  a syntactically malformed (parse-broken) ledger refuses through the mirror CLI as controlled
          exit-2 JSON — no traceback, no target, the corrupt bytes byte-identical afterwards
    CP25  a syntactically malformed per-grant witness refuses the same controlled way — no traceback,
          no target, no new ledger event, the corrupt bytes byte-identical afterwards
    CP26  a ledger corrupted MID-LIFECYCLE (after the locked reserve, before write_boundary) surfaces as
          the controlled STOP AND FLAG refusal, never a YAMLError traceback; corrupt bytes intact
    CP27  revision chronology is EXACT: equal full timestamps refuse; a same-day date-only pair refuses
          as unprovable ordering; a strictly earlier day (and a strictly earlier same-day full
          timestamp) proves precedence and passes

Evidence, not certification. Exit 0 = clean. Writes only under scratch (mirror included); the tracked
tree is byte-identical.
"""
import argparse
import ast
import base64
import contextlib
import copy
import functools
import hashlib
import importlib
import inspect
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # the in-process mirror import must not litter the mirror with .pyc files

import yaml  # noqa: E402

import _course_production as prod  # noqa: E402
import _scratch as scratch  # noqa: E402
import _validator_runtime as vrt  # noqa: E402  (the shared scaffolding; `rt` is the AW2 cases' local world)
import authoring_cli  # noqa: E402  (the real parser, inspected by CP18; produce runs use the MIRROR's copy)
import authoring_draft_grant as adg  # noqa: E402
import authoring_preflight as preflight  # noqa: E402
import check_course_production_grant_structure as struct_check  # noqa: E402
import course_production_grant as cpg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
SKIPPED = []  # deliberately never appended to: every case must execute on this machine
NOTES = {}

GRANT_MODULE = os.path.join(ROOT, "scripts", "course_production_grant.py")
STRUCTURE_CHECK = os.path.join(ROOT, "scripts", "check_course_production_grant_structure.py")
REQUEST_FIXTURE = os.path.join(ROOT, "examples", "authoring_runtime_fixtures", "request.clean.yml")
REGISTRY = os.path.join(ROOT, "registries", "available_foundation.v3.yml")

# One real, inert 1x1 PNG. The executor verifies existence, suffix, boundedness, and bytes-hash — it never
# renders — but a genuinely well-formed PNG keeps the fixture honest.
PNG_1PX = base64.b64decode(
    b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")

COURSE = "Synthetic Statistics Foundations"
HUMAN = "Synthetic Course Owner"
CONFIRMATION_REF = "human_decision:synthetic-charter-confirmation-001"
VISUAL_ID = "week-01-relationship"

# The charter-governed narrative facts, stated ONCE and mirrored between the bound charter and the
# request's course fields. The executor equality-validates these; CP07 measures that changing any of them
# in the request alone refuses before any write.
INTENT = "Model one honest bounded synthetic summary and its interpretation, for validation only."
AUDIENCE = "synthetic validation only; no real student ever sees this material"
CONSTRAINTS = "Local draft candidate only; no publication, deployment, LMS write, or release."
OUTCOMES = [{"id": "OUT_01", "outcome": "Interpret a synthetic summary."}]

CHARTER = {
    "schema_type": "course_charter",
    "course": COURSE,
    "human_confirmed_authority_status": "human_confirmed",
    "course_question": "What does one honest synthetic summary support, and what does it not?",
    "course_intent": INTENT,
    "audience": AUDIENCE,
    "constraints": CONSTRAINTS,
    "outcomes": copy.deepcopy(OUTCOMES),
    "weekly_arc": ["week-01: a synthetic summary and its interpretation"],
}

# The three composition pins, by EXACT id — versions resolved at runtime from the registry and canonical
# records (never hardcoded), the same two-way binding the loader re-measures. These are the ids the
# committed AW-0 fixture already resolves, so the pins and the resolver agree.
PIN_IDS = {
    "anatomy_profile": "template_profile:page_anatomy_public_course_page",
    "control_profile": "control_profile:base_invariant",
    "site_layout": "template_profile:site_layout_quarto_public_course",
}


_cases = vrt.CaseRecorder(RESULTS, key="id", wrapper_name="kind")
_record, case = _cases.record, _cases.case


# =====================================================================================================
# scratch worlds — allocated off the Drive mirror, force-writable before removal
# =====================================================================================================
# Clear the read-only attribute on a tree before removal — and on the MIRROR right after it is copied,
# because files that transit a Google Drive mirror carry ReadOnly and a mirror inheriting it would make the
# subprocess's own ledger/witness writes fail.
_force_writable = vrt.force_writable

with_world = functools.partial(vrt.run_in_scratch, prefix="cp-aw2-")


def _write_yaml(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(data, fh, sort_keys=False, allow_unicode=True, width=110)
    return path


def _load_yaml(path):
    with io.open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


_PINS = None


def resolved_pins():
    """{slot: {profile, version}} — ids checked against the registry, versions read from the canonical
    records the registry names. Read-only; a pin that does not resolve fails the case, as it would the run."""
    global _PINS
    if _PINS is not None:
        return _PINS
    registry = _load_yaml(REGISTRY) or {}
    by_id = {}
    for section in ("template_profiles", "control_profiles"):
        for row in registry.get(section) or []:
            if isinstance(row, dict) and row.get("id"):
                by_id[str(row["id"])] = str(row.get("canonical_path") or "")
    pins = {}
    for slot, pid in PIN_IDS.items():
        rel = by_id.get(pid)
        if not rel:
            raise AssertionError("registry %s does not list %s" % (os.path.basename(REGISTRY), pid))
        record = _load_yaml(os.path.join(ROOT, *rel.split("/"))) or {}
        if str(record.get("id")) != pid or not str(record.get("version") or ""):
            raise AssertionError("canonical record %s does not carry id %s with a version" % (rel, pid))
        pins[slot] = {"profile": pid, "version": str(record["version"])}
    _PINS = pins
    return pins


# =====================================================================================================
# THE MIRROR — one copied repository per validator run; its scripts are the seam under test at their
# own canonical root, and every canonical-root byte (ledger, lock, witness) lands inside it
# =====================================================================================================
_MIRROR = {}
# A virtual environment made inside the clone (`.venv`, `venv`: docs/requirements.md; ignored in .gitignore) is never
# copied either (CURR-HARNESS-V1-AUDIT-FIX-001): it is local tooling, not a committed input. Nor is what
# `pip install -e .` or a package build writes into the clone, `*.egg-info` and `build` (CURR-HARNESS-V1-FINAL-POLISH-001).
MIRROR_IGNORES = (".git", "_state", "__pycache__", "_site", ".quarto", "node_modules", "*.pyc", ".venv", "venv",
                  "*.egg-info", "build")


def mirror_root():
    if _MIRROR.get("error"):
        raise AssertionError(_MIRROR["error"])
    if _MIRROR.get("path"):
        return _MIRROR["path"]
    work = str(scratch.new_scratch_dir("cp-aw2-mirror-"))
    _MIRROR["work"] = work
    mirror = os.path.join(work, "repo")
    try:
        started = time.time()
        shutil.copytree(ROOT, mirror, ignore=shutil.ignore_patterns(*MIRROR_IGNORES))
        _force_writable(mirror)  # the copy inherits the Drive mirror's ReadOnly attributes; clear them NOW
        _MIRROR["seconds"] = time.time() - started
    except Exception as e:                                            # noqa: BLE001
        _MIRROR["error"] = "the repository mirror could not be built: %s: %s" % (type(e).__name__, e)
        raise AssertionError(_MIRROR["error"])
    _MIRROR["path"] = mirror
    return mirror


def discard_mirror():
    work = _MIRROR.get("work")
    if work:
        _force_writable(work)
        scratch.discard(work)


def mirror_cli(args, timeout=600):
    """Run the MIRROR's authoring_cli as a reader would. -B keeps the mirror free of .pyc noise so the
    before/after inventories measure the run, not the interpreter."""
    mirror = mirror_root()
    return subprocess.run([sys.executable, "-B", os.path.join(mirror, "scripts", "authoring_cli.py")]
                          + list(args), capture_output=True, text=True, cwd=mirror, timeout=timeout)


def produce_cli(world, request_name="request.yml", extra=()):
    # --legacy-synthetic-fixture: the CLI gate added by the Course Draft v0.2 corrective — the
    # grant-bound path is retained for exactly these synthetic regression fixtures, and the validator
    # declares that scope the same way a human fixture run would.
    return mirror_cli(["produce", "--request", request_name, "--input-root", world["input_root"],
                       "--grant", world["grant_path"], "--legacy-synthetic-fixture"] + list(extra))


def _json_payload(proc):
    try:
        return json.loads(proc.stdout)
    except ValueError:
        return None


def mirror_ledger(world):
    return cpg.ledger_path(world["grant"], mirror_root())


def mirror_witness(world):
    return cpg._witness_path(world["grant"], mirror_root())


@contextlib.contextmanager
def mirror_modules(*names):
    """Import the MIRROR's modules in-process, isolated: mirror scripts first on sys.path, every real
    scripts/ module purged from sys.modules for the duration, everything restored afterwards. Used only
    where subprocess seams cannot reach (CP16's mid-run instrumentation)."""
    mirror_scripts = os.path.join(mirror_root(), "scripts")
    real_scripts = os.path.join(ROOT, "scripts")
    saved_modules = dict(sys.modules)
    saved_path = list(sys.path)
    for name, mod in list(sys.modules.items()):
        if name == "__main__":
            continue
        source = getattr(mod, "__file__", None)
        if source and _under(os.path.abspath(source), real_scripts):
            del sys.modules[name]
    sys.path.insert(0, mirror_scripts)
    try:
        yield tuple(importlib.import_module(name) for name in names)
    finally:
        sys.path[:] = saved_path
        sys.modules.clear()
        sys.modules.update(saved_modules)


# =====================================================================================================
# synthetic worlds
# =====================================================================================================
def make_charter(work, name="course_charter.yml", **overrides):
    charter = copy.deepcopy(CHARTER)
    charter.update(overrides)
    return _write_yaml(charter, os.path.join(work, "course_records", name))


def make_grant(charter_path, target, grant_id):
    """One synthetic grant record: a synthetic human's authority fields, a charter bound by its REAL
    computed digest, and composition pins that actually resolve. Instrumentation, not authority."""
    charter = cpg.load_charter(charter_path)
    return {
        "schema_type": "course_production_grant",
        "grant_id": grant_id,
        "authorized_by": HUMAN,
        "decision_maker": HUMAN,
        "recorded_by": "grant editor interface",
        "decision_source": "explicit_grant_file",
        "issued_on": "2026-08-04",
        "basis": "synthetic validation issuance over a world built moments earlier",
        "course": COURSE,
        "charter_ref": charter_path.replace("\\", "/"),
        "charter_digest": cpg.charter_digest(charter),
        "charter_confirmation": {
            "value": "human_confirmed",
            "confirmation_ref": CONFIRMATION_REF,
            "source": "direct_human_request",
            "scope": "the full synthetic charter as digested above",
            "confirmed_by": HUMAN,
        },
        "artifact_families": [
            {"family_id": "weekly_notes",
             "class_structure_basis": "the synthetic course publishes one concept note per week",
             "composition": copy.deepcopy(resolved_pins())},
        ],
        "units": [{"unit_id": "week-01", "families": ["weekly_notes"]}],
        "target_root": target.replace("\\", "/"),
        "prose_authority": {"model_drafted_under_grant": True, "human_review_reserved": True},
        "visual_production": {"mode": "session_rendered", "executor_role": "verify_and_stage"},
        "purpose": "author",
        "lane": "authoring",
        "target_surface": "public",
        "authorization": "draft",
        "single_use": True,
        "grants_no_authority": {key: False for key in cpg.NO_AUTHORITY_KEYS},
    }


def grant_world(work, grant_id, name="grant.yml", charter_path=None):
    """Charter + grant + not-yet-existing target, loaded through the loader. `ledger_root` is the scratch
    world itself and is used ONLY by loader-level cases; the production seam derives its own root."""
    if charter_path is None:
        charter_path = make_charter(work, "%s.charter.yml" % grant_id)
    target = os.path.join(work, "out", grant_id)
    os.makedirs(os.path.join(work, "out"), exist_ok=True)
    grant = make_grant(charter_path, target, grant_id)
    path = _write_yaml(grant, os.path.join(work, name))
    return {"grant_path": path, "grant": cpg.load(path), "charter_path": charter_path,
            "target": target, "ledger_root": work}


def build_request(target, grant):
    """The committed AW-0 clean request, adapted to AW-2: exactly the three required operations, an explicit
    full_course scope, unit-id slugs, the grant's authorized root as the declared output, the grant's own
    charter binding (ref + canonical digest), course fields that mirror the bound charter's governed
    content, and the grant's FULL charter_confirmation record verbatim — because the executor now matches
    all five confirmation fields, and a request that silently differed would be, and is measured to be, a
    refusal."""
    request = copy.deepcopy(_load_yaml(REQUEST_FIXTURE))
    request["request_id"] = "cp-aw2-production-run-001"
    request["operations"] = list(prod.REQUIRED_OPERATIONS)
    request["resolver_requests"] = {op: request["resolver_requests"][op] for op in prod.REQUIRED_OPERATIONS}
    request["authoring_run_scope"] = prod.RUN_SCOPES[0]
    request["weeks"][0]["slug"] = "week-01"  # under this runbook a week's slug IS its unit id
    request["output"] = {"course_root": target.replace("\\", "/")}
    request["course"]["intent"] = INTENT
    request["course"]["audience"] = AUDIENCE
    request["course"]["constraints"] = CONSTRAINTS
    request["charter_binding"] = {"charter_ref": grant["charter_ref"],
                                  "charter_digest": grant["charter_digest"]}
    request["charter_confirmation"] = copy.deepcopy(grant["charter_confirmation"])
    return request


def production_world(work, grant_id="cpg-aw2-synthetic-001", charter_path=None, grant_mutate=None):
    """The full executor world: charter, grant, request, and one session-rendered PNG. The MIRROR supplies
    the profiles, registries, and runbooks — its own canonical tree — so nothing is copied per world."""
    world = grant_world(work, grant_id, name="%s.grant.yml" % grant_id, charter_path=charter_path)
    if grant_mutate is not None:
        record = _load_yaml(world["grant_path"])
        grant_mutate(record)
        _write_yaml(record, world["grant_path"])
        world["grant"] = cpg.load(world["grant_path"])
    input_root = os.path.join(work, "input-%s" % grant_id)
    fig_path = os.path.join(input_root, "figures", "%s.png" % VISUAL_ID)
    os.makedirs(os.path.dirname(fig_path))
    with io.open(fig_path, "wb") as fh:
        fh.write(PNG_1PX)
    request = build_request(world["target"], world["grant"])
    request[prod.ASSET_FIELD] = [{
        "visual_id": VISUAL_ID,
        "unit_id": "week-01",
        "source_path": "figures/%s.png" % VISUAL_ID,
        "sha256": adg.file_digest(fig_path),
        "fig_alt": "Synthetic relationship diagram connecting the summary to its interpretation.",
        "caption": "Synthetic relationship diagram staged from the authoring session.",
    }]
    _write_yaml(request, os.path.join(input_root, "request.yml"))
    world.update({"input_root": input_root, "request": request, "figure_sha256": adg.file_digest(fig_path)})
    return world


def _refusal(fn):
    """Run fn expecting the refusal idiom; return the message, or None if nothing refused."""
    try:
        fn()
        return None
    except Exception as e:                                            # noqa: BLE001
        return "%s: %s" % (type(e).__name__, e)


def _inventory(root):
    out = set()
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in files:
            out.add(os.path.join(dirpath, name))
    return out


def _under(path, root):
    return os.path.normcase(os.path.abspath(path)).startswith(os.path.normcase(os.path.abspath(root)) + os.sep)


def _ledger_file(world):
    return cpg.ledger_path(world["grant"], world["ledger_root"])


def _exercise_loader(grant, root, run_id, when=None):
    """Drive ONE loader-level reserve -> boundary -> settle lifecycle under its own per-grant lock."""
    with cpg.grant_lock(grant, root):
        cpg.reserve(grant, run_id, grant["_source_digest"], grant["target_root"], root=root, when=when)
        cpg.write_boundary(grant, run_id, root=root, when=when)
        cpg.settle(grant, run_id, cpg.E_SUCCEEDED, root=root, when=when,
                   detail="synthetic authorized write completed")


# =====================================================================================================
# THE SHARED POSITIVE ROUND-TRIP — produced once through the MIRROR CLI, measured by CP06 (behavior),
# CP13 (labs chrome), CP14 (the positive CLI voice), CP15 (durable evidence), and CP18 (the spent grant
# after its target is deleted). One authorized run, five honest readings of it. Its scratch world
# outlives the with_world idiom deliberately and is discarded by main().
# =====================================================================================================
_ROUNDTRIP = {}


def roundtrip_world():
    if _ROUNDTRIP.get("error"):
        raise AssertionError(_ROUNDTRIP["error"])
    if _ROUNDTRIP.get("proc") is not None:
        return _ROUNDTRIP
    mirror = mirror_root()
    work = str(scratch.new_scratch_dir("cp-aw2-rt-"))
    _ROUNDTRIP["work"] = work
    try:
        world = production_world(work, grant_id="cpg-aw2-shared-rt")
        before_work = _inventory(work)
        before_mirror = _inventory(mirror)
        started = time.time()
        proc = produce_cli(world)
        if proc.returncode != 0:
            raise AssertionError("exit %d: %s" % (proc.returncode,
                                                  (proc.stderr or proc.stdout).strip()[:400]))
        _ROUNDTRIP.update({"world": world, "proc": proc, "seconds": time.time() - started,
                           "new_work_files": _inventory(work) - before_work,
                           "new_mirror_files": _inventory(mirror) - before_mirror})
    except Exception as e:                                            # noqa: BLE001
        _ROUNDTRIP["error"] = ("the shared positive round-trip failed: %s: %s" % (type(e).__name__, e))
        raise AssertionError(_ROUNDTRIP["error"])
    return _ROUNDTRIP


def discard_roundtrip():
    work = _ROUNDTRIP.get("work")
    if work:
        _force_writable(work)
        scratch.discard(work)


# =====================================================================================================
# CP01 — the negative space: the loader module has no minting path, and every writer writes only
# exercise EVIDENCE (ledger, boundary witness, lock) — never anything a loader would read as a grant
# =====================================================================================================
@case("CP01", "no minting path: the module's only writers are the ledger, the witness, and the lock")
def cp01():
    problems = []
    # (a) no module-defined FUNCTION reads as a way to create a grant — the AW-1 discharge. Exception
    #     classes are excluded deliberately: refusing is the opposite of issuing.
    minting = re.compile(r"^(?:issue|mint|create|make|forge|sign|self_issue|materialize|new_grant|"
                         r"write_grant|save_grant|emit_grant|authorize)", re.I)
    for name in dir(cpg):
        obj = getattr(cpg, name, None)
        if isinstance(obj, type) or not callable(obj):
            continue
        if getattr(obj, "__module__", None) != "course_production_grant":
            continue
        if minting.match(name):
            problems.append("course_production_grant exposes %r, which reads as a way to create a grant" % name)
    # (b) the module's file-writing functions are EXACTLY the ledger appender, the boundary-witness
    #     appender, and the lock creator — and none of them can produce a file whose loaded schema_type
    #     would be course_production_grant. Discharged over the AST, not asserted. The scan covers
    #     yaml.safe_dump, io/builtin open in a writing mode, os.open (the lock's O_CREAT|O_EXCL), and
    #     fdopen in a writing mode, so a new writer cannot hide behind a different call form.
    source = io.open(GRANT_MODULE, encoding="utf-8").read()
    tree = ast.parse(source)
    writers = {}
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for sub in ast.walk(node):
            if not isinstance(sub, ast.Call):
                continue
            called = getattr(sub.func, "attr", None) or getattr(sub.func, "id", None)
            owner = getattr(getattr(sub.func, "value", None), "id", None)
            if called == "safe_dump":
                writers.setdefault(node.name, set()).add("yaml.safe_dump")
            if called == "open" and owner == "os":
                writers.setdefault(node.name, set()).add("os.open")
            elif called in ("open", "fdopen"):
                mode = ""
                if len(sub.args) > 1 and isinstance(sub.args[1], ast.Constant):
                    mode = str(sub.args[1].value)
                for kw in sub.keywords:
                    if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                        mode = str(kw.value.value)
                if any(ch in mode for ch in "wax+"):
                    writers.setdefault(node.name, set()).add("%s(%r)" % (called, mode))
    expected_writers = {"_append_event", "_witness_boundary", "grant_lock"}
    if set(writers) != expected_writers:
        problems.append("file-writing calls live in %s, not only in the ledger appender, the boundary "
                        "witness, and the lock (%s)" % (sorted(writers) or "no function",
                                                        sorted(expected_writers)))
    src_of = {node.name: ast.get_source_segment(source, node) for node in tree.body
              if isinstance(node, ast.FunctionDef)}
    append_src = src_of.get("_append_event") or ""
    if "EXERCISE_SCHEMA" not in append_src:
        problems.append("_append_event does not stamp the EXERCISE schema on what it writes")
    if '"course_production_grant"' in append_src or re.search(r"(?<![A-Z_])\bSCHEMA\b", append_src):
        problems.append("_append_event references the GRANT schema — the one writer could write a grant")
    witness_src = src_of.get("_witness_boundary") or ""
    if "WITNESS_SCHEMA" not in witness_src:
        problems.append("_witness_boundary does not stamp the WITNESS schema on what it writes")
    if '"course_production_grant"' in witness_src or re.search(r"(?<![A-Z_])\bSCHEMA\b", witness_src):
        problems.append("_witness_boundary references the GRANT schema")
    lock_src = src_of.get("grant_lock") or ""
    if "safe_dump" in lock_src or "schema_type" in lock_src:
        problems.append("grant_lock writes structured YAML — the lock file must stay an inert holder note")
    if cpg.EXERCISE_SCHEMA == cpg.SCHEMA or cpg.WITNESS_SCHEMA == cpg.SCHEMA:
        problems.append("an evidence schema equals the grant schema, so an evidence writer writes grants")
    NOTES["CP01"] = ("%d module-defined callables scanned; writers %s stamp %r / %r and an inert lock note"
                     % (sum(1 for n in dir(cpg)
                            if callable(getattr(cpg, n, None))
                            and getattr(getattr(cpg, n), "__module__", None) == "course_production_grant"),
                        sorted(expected_writers), cpg.EXERCISE_SCHEMA, cpg.WITNESS_SCHEMA))
    return problems


# =====================================================================================================
# CP02 — the registry checkable's own self-test, as the CLI a reader would run
# =====================================================================================================
@case("CP02", "check_course_production_grant_structure --self-test passes over the committed fixtures")
def cp02():
    result = subprocess.run([sys.executable, STRUCTURE_CHECK, "--self-test"],
                            capture_output=True, text=True, cwd=ROOT, timeout=300)
    problems = []
    if result.returncode != 0:
        problems.append("self-test exited %d: %s" % (result.returncode,
                                                     (result.stderr or result.stdout).strip()[:300]))
    if "RESULT: 0 ERROR" not in (result.stdout or ""):
        problems.append("self-test did not report RESULT: 0 ERROR: %r" % (result.stdout or "")[-200:])
    NOTES["CP02"] = "exit 0, RESULT: 0 ERROR over examples/course_production_fixtures/"
    return problems


# =====================================================================================================
# CP03 — the loader over synthetics: one clean pair is runnable; every degradation names its refusal
# =====================================================================================================
@case("CP03", "a clean charter+grant pair is runnable; author, drift, pin, and unit degradations refuse")
def cp03():
    def body(work):
        problems = []
        world = grant_world(work, "cpg-cp03-clean")
        verdict = cpg.runnable_verdict(world["grant"], ledger_root=world["ledger_root"])
        if not verdict["runnable"]:
            problems.append("the clean synthetic pair is not runnable: %s" % verdict["reasons"][:3])
        gate = verdict.get("effective_run_authorization") or {}
        if gate.get("status") != "passed_by_human":
            problems.append("the clean pair's authorization gate is %r, not passed_by_human" % gate.get("status"))
        structural = struct_check.validate_course_production_grant(world["grant"])
        if structural:
            problems.append("the registry checkable rejects the clean synthetic grant: %s" % structural[:2])

        # (a) a non-human authorized_by is refused wherever the shared word rule finds its marker
        machine = copy.deepcopy(world["grant"])
        machine["authorized_by"] = machine["decision_maker"] = "the harness"
        shape = cpg.shape_problems(machine)
        if not any("not a named human" in p for p in shape):
            problems.append("a grant authored by 'the harness' was accepted as human: %s" % shape[:2])
        if cpg.runnable_verdict(machine, ledger_root=world["ledger_root"])["runnable"]:
            problems.append("a machine-authored grant reached runnable")

        # (b) CHARTER DRIFT: the charter is edited after issuance and the re-derived digest stops matching
        drift = grant_world(work, "cpg-cp03-drift", name="grant_drift.yml")
        with io.open(drift["charter_path"], "a", encoding="utf-8", newline="\n") as fh:
            fh.write("post_issuance_edit: somebody rewrote the charter after the human confirmed it\n")
        drift_verdict = cpg.runnable_verdict(drift["grant"], ledger_root=drift["ledger_root"])
        if drift_verdict["runnable"]:
            problems.append("a grant survived its charter changing under it")
        if not any("CHARTER DRIFT" in str(r) for r in drift_verdict["reasons"]):
            problems.append("the drift refusal does not name CHARTER DRIFT: %s" % drift_verdict["reasons"][:2])

        # (c) a family missing a composition slot is a refusal, never an inference
        partial = copy.deepcopy(world["grant"])
        del partial["artifact_families"][0]["composition"]["control_profile"]
        shape = cpg.shape_problems(partial)
        if not any("missing the control_profile slot" in p for p in shape):
            problems.append("a family missing its control_profile slot was accepted: %s" % shape[:2])
        if cpg.runnable_verdict(partial, ledger_root=world["ledger_root"])["runnable"]:
            problems.append("a partially pinned composition reached runnable")

        # (d) a unit naming an undeclared family is a refusal
        undeclared = copy.deepcopy(world["grant"])
        undeclared["units"][0]["families"] = ["weekly_notes", "labs"]
        shape = cpg.shape_problems(undeclared)
        if not any("which artifact_families does not declare" in p for p in shape):
            problems.append("a unit naming an undeclared family was accepted: %s" % shape[:2])
        if cpg.runnable_verdict(undeclared, ledger_root=world["ledger_root"])["runnable"]:
            problems.append("an undeclared-family unit list reached runnable")
        NOTES["CP03"] = "clean pair runnable (passed_by_human); 4 degradations refused by name"
        return problems
    return with_world(body)


# =====================================================================================================
# CP04 — the ledger: the boundary is the spend, release cannot follow it, tampering fails closed
# =====================================================================================================
@case("CP04", "reserve/boundary/settle spends the grant once; post-boundary release and tampering refuse")
def cp04():
    def body(work):
        problems = []
        ledger = work  # loader-level instrumentation root; the SEAM's own root is exercised by CP06/CP18

        # (a) the full sequence settles exercised_successfully, and the spent grant is never runnable again
        spent = grant_world(work, "cpg-cp04-spent")["grant"]
        cpg.reserve(spent, "run-1", spent["_source_digest"], spent["target_root"], root=ledger)
        cpg.write_boundary(spent, "run-1", root=ledger)
        cpg.settle(spent, "run-1", cpg.E_SUCCEEDED, root=ledger, detail="synthetic authorized write completed")
        state = cpg.exercise_state(spent, ledger)
        if state["state"] != cpg.EXERCISED_SUCCESSFULLY:
            problems.append("the settled exercise reads as %r, not exercised_successfully" % state["state"])
        verdict = cpg.runnable_verdict(spent, ledger_root=ledger)
        if verdict["runnable"]:
            problems.append("a spent single-use grant was handed out again")
        elif not any("already exercised_successfully" in str(r) for r in verdict["reasons"]):
            problems.append("the spent refusal does not name the exercise state: %s" % verdict["reasons"][:2])
        refusal = _refusal(lambda: cpg.reserve(spent, "run-2", spent["_source_digest"],
                                               spent["target_root"], root=ledger))
        if refusal is None or "single-use" not in refusal:
            problems.append("a second reservation on a spent grant was not refused: %r" % refusal)

        # (b) `released` after the boundary is the rollback laundering the model exists to refuse
        crossed = grant_world(work, "cpg-cp04-crossed", name="grant_crossed.yml")["grant"]
        cpg.reserve(crossed, "run-1", crossed["_source_digest"], crossed["target_root"], root=ledger)
        cpg.write_boundary(crossed, "run-1", root=ledger)
        refusal = _refusal(lambda: cpg.settle(crossed, "run-1", cpg.E_RELEASED, root=ledger))
        if refusal is None or "released" not in refusal:
            problems.append("a post-boundary release was not refused: %r" % refusal)

        # (c) a hand-edited event breaks the chain: indeterminate, never runnable, never extendable
        tampered = grant_world(work, "cpg-cp04-tampered", name="grant_tampered.yml")["grant"]
        cpg.reserve(tampered, "run-1", tampered["_source_digest"], tampered["target_root"], root=ledger)
        cpg.write_boundary(tampered, "run-1", root=ledger)
        cpg.settle(tampered, "run-1", cpg.E_SUCCEEDED, root=ledger, detail="settled before tampering")
        ledger_file = cpg.ledger_path(tampered, ledger)
        record = _load_yaml(ledger_file)
        record["events"][0]["target_root"] = "somewhere/the/human/never/authorized"
        _write_yaml(record, ledger_file)
        state = cpg.exercise_state(tampered, ledger)
        if state["state"] != cpg.INDETERMINATE:
            problems.append("a hand-edited ledger reads as %r, not indeterminate" % state["state"])
        if not state.get("integrity"):
            problems.append("the tampered ledger produced no integrity finding")
        if cpg.runnable_verdict(tampered, ledger_root=ledger)["runnable"]:
            problems.append("an unverifiable exercise history was read as runnable")
        refusal = _refusal(lambda: cpg.reserve(tampered, "run-2", tampered["_source_digest"],
                                               tampered["target_root"], root=ledger))
        if refusal is None:
            problems.append("a reservation extended a ledger that does not verify")
        NOTES["CP04"] = "spent-once, post-boundary release refused, tampered chain fails closed"
        return problems
    return with_world(body)


# =====================================================================================================
# CP05 — the executor's guards through the mirror CLI, all on the near side of the boundary
# =====================================================================================================
@case("CP05", "mirror CLI: an invalid grant and a course/units/root-mismatched request refuse by name")
def cp05():
    def body(work):
        problems = []

        # (a) an invalid grant (machine-authored) blocks before any request work
        broken = grant_world(work, "cpg-cp05-machine", name="grant_machine.yml")
        record = _load_yaml(broken["grant_path"])
        record["authorized_by"] = record["decision_maker"] = "the harness"
        _write_yaml(record, broken["grant_path"])
        dummy_input = os.path.join(work, "empty-input")
        os.makedirs(dummy_input)
        proc = mirror_cli(["produce", "--request", "request.yml", "--input-root", dummy_input,
                           "--grant", broken["grant_path"], "--legacy-synthetic-fixture", "--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2:
            problems.append("a machine-authored grant exited %d, not 2" % proc.returncode)
        if payload is None or payload.get("refused") is not True:
            problems.append("the machine-grant refusal did not print the JSON refusal shape: %r"
                            % proc.stdout[:200])
        elif "does not make this run runnable" not in str(payload.get("error") or ""):
            problems.append("the machine-grant refusal does not name runnability: %r" % payload.get("error"))
        if os.path.exists(cpg.ledger_path(broken["grant"], mirror_root())):
            problems.append("the machine-grant refusal touched the mirror's exercise ledger")
        if os.path.exists(broken["target"]):
            problems.append("the machine-grant refusal created the target root")

        # (b) a request asking for another course, another unit list, and another root is refused whole
        world = production_world(work, grant_id="cpg-cp05-mismatch")
        mismatch = copy.deepcopy(world["request"])
        mismatch["course"]["title"] = "Another Synthetic Course"
        extra_week = copy.deepcopy(mismatch["weeks"][0])
        extra_week["week_id"] = extra_week["slug"] = "week-02"
        mismatch["weeks"].append(extra_week)
        mismatch["output"]["course_root"] = os.path.join(work, "out", "elsewhere").replace("\\", "/")
        _write_yaml(mismatch, os.path.join(world["input_root"], "request_mismatch.yml"))
        proc = produce_cli(world, "request_mismatch.yml", extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2 or payload is None or payload.get("refused") is not True:
            problems.append("the mismatch refusal did not exit 2 with the JSON refusal shape: %d %r"
                            % (proc.returncode, proc.stdout[:200]))
        else:
            error = str(payload.get("error") or "")
            for needle in ("one grant, one course", "not exactly the grant's enumerated units",
                           "is not the grant's authorized target root"):
                if needle not in error:
                    problems.append("the mismatch refusal does not name %r" % needle)
        if os.path.exists(world["target"]):
            problems.append("a refused run created the target root")
        if os.path.exists(mirror_ledger(world)):
            problems.append("a pre-boundary refusal touched the mirror's exercise ledger")
        NOTES["CP05"] = ("machine grant and course/units/root mismatch each refused (exit 2, JSON) with "
                         "0 target bytes and 0 mirror ledger events")
        return problems
    return with_world(body)


# =====================================================================================================
# CP06 — the money case: one bounded production round-trip through the mirror CLI, measured wall to wall
# =====================================================================================================
@case("CP06", "one grant-authorized mirror-CLI produce stages the course, says so honestly, and spends its one use")
def cp06():
    problems = []
    rt = roundtrip_world()
    world = rt["world"]
    target = world["target"]
    mirror = mirror_root()
    ledger_dir = os.path.dirname(mirror_ledger(world))

    # (a) the course root exists, exactly where the human authorized it — and the CLI names it
    if not os.path.isdir(target):
        problems.append("no course root was created at the authorized target")
        return problems
    stdout = rt["proc"].stdout or ""
    named = re.search(r"COURSE PRODUCTION DRAFT CANDIDATE: (.+)", stdout)
    if not named or os.path.normcase(os.path.abspath(named.group(1).strip())) != \
            os.path.normcase(os.path.abspath(target)):
        problems.append("the CLI did not name the authorized course root: %r" % stdout[:200])

    # (b) the receipt: honest provenance, a passed-by-human gate, the advisory-shortfall section
    receipt_path = os.path.join(target, "_state", "authoring", "production_receipt.yml")
    if not os.path.isfile(receipt_path):
        problems.append("no durable production receipt was staged")
        return problems
    receipt = _load_yaml(receipt_path) or {}
    if receipt.get("schema_type") != prod.RECEIPT_SCHEMA:
        problems.append("the receipt's schema_type is %r" % receipt.get("schema_type"))
    if (receipt.get("prose_provenance") or {}).get("label") != cpg.PROVENANCE_LABEL:
        problems.append("the receipt's prose provenance is %r, not %r"
                        % (receipt.get("prose_provenance"), cpg.PROVENANCE_LABEL))
    gate = (receipt.get("grant") or {}).get("effective_run_authorization") or {}
    if gate.get("status") != "passed_by_human":
        problems.append("the receipt's authorization gate is %r, not passed_by_human" % gate.get("status"))
    if "advisory_shortfalls" not in receipt or not isinstance(receipt["advisory_shortfalls"], list):
        problems.append("the receipt carries no advisory_shortfalls section")
    if not str(receipt.get("advisory_posture") or "").strip():
        problems.append("the receipt states no advisory posture")

    # (c) every produced page record says who drafted the prose — never laundered, never omitted
    page_record = _load_yaml(os.path.join(target, "_state", "authoring", "page_records", "week-01.yml"))
    provenance = (page_record or {}).get("provenance") or {}
    if provenance.get("prose_authorship") != cpg.PROVENANCE_LABEL or \
            provenance.get("provenance_owner") != cpg.PROVENANCE_LABEL:
        problems.append("the page record's provenance is %r, not %r" % (provenance, cpg.PROVENANCE_LABEL))
    if provenance.get("drafted_under_grant") != world["grant"]["grant_id"]:
        problems.append("the page record does not name the grant it was drafted under")

    # (d) the session-rendered figure was staged by content hash and referenced with fig-alt
    staged_rel = "%s/week-01/%s.png" % (prod.FIGURE_DIRNAME, VISUAL_ID)
    staged_path = os.path.join(target, *staged_rel.split("/"))
    if not os.path.isfile(staged_path):
        problems.append("the verified session-rendered asset was not staged at %s" % staged_rel)
    elif adg.file_digest(staged_path) != world["figure_sha256"]:
        problems.append("the staged asset's bytes do not hash to the verified source")
    page_text = io.open(os.path.join(target, "notes", "week-01.qmd"), encoding="utf-8").read()
    if 'fig-alt="' not in page_text or ("../" + staged_rel) not in page_text:
        problems.append("the staged page does not reference its figure with an explicit fig-alt")

    # (e) the single use is spent, in the MIRROR's canonical ledger and nowhere else — and the per-grant
    #     boundary witness records exactly this grant's crossing. The grant file itself is untouched.
    state = cpg.exercise_state(world["grant"], mirror)
    if state["state"] != cpg.EXERCISED_SUCCESSFULLY:
        problems.append("the mirror ledger settled %r, not exercised_successfully" % state["state"])
    names = [e.get("event") for e in state["events"]]
    if names != [cpg.E_RESERVED, cpg.E_WRITE_STARTED, cpg.E_SUCCEEDED]:
        problems.append("the exercise history is %s, not reserve/boundary/settle" % names)
    if cpg.runnable_verdict(world["grant"], ledger_root=mirror)["runnable"]:
        problems.append("the exercised grant still reads as runnable")
    if adg.file_digest(world["grant_path"]) != world["grant"]["_source_digest"]:
        problems.append("the run edited the human's grant record")
    witness = mirror_witness(world)
    if not os.path.isfile(witness):
        problems.append("no per-grant boundary witness exists beside the mirror ledger")
    else:
        rows = (_load_yaml(witness) or {}).get("rows") or []
        own = [r for r in rows if isinstance(r, dict) and r.get("grant_id") == world["grant"]["grant_id"]]
        if len(own) != 1 or len(rows) != 1:
            problems.append("the per-grant witness carries %d row(s), %d for this grant — expected exactly "
                            "its own single crossing" % (len(rows), len(own)))
    if os.path.exists(cpg.ledger_path(world["grant"], ROOT)):
        problems.append("the mirrored run wrote a ledger into the REAL repository")

    # (f) per-unit observation and production records exist and answer to the run
    obs = _load_yaml(os.path.join(target, "_state", "authoring", "page_observations",
                                  "produce_course_draft.week-01.yml"))
    observed_checks = {str(c.get("check")) for c in ((obs or {}).get("checks") or [])}
    if not {"check:page_observed_anatomy", "check:page_observed_visual_evidence"} <= observed_checks:
        problems.append("the unit observation record does not carry the two observers: %s"
                        % sorted(observed_checks))
    unit = _load_yaml(os.path.join(target, "_state", "authoring", "profile_applications",
                                   "produce_course_draft.week-01.yml"))
    if (unit or {}).get("prose_provenance") != cpg.PROVENANCE_LABEL:
        problems.append("the unit production record does not carry the honest provenance label")

    # (g) the course report exists, is structurally valid, and surfaces the advisory posture
    report_path = os.path.join(target, "_state", "run_reports", "produce_course_draft.md")
    if not os.path.isfile(report_path):
        problems.append("no course report was staged")
    else:
        import check_run_report_structure as report_check
        report_errors = report_check.validate(report_path)
        if report_errors:
            problems.append("the staged course report fails its checker: %s" % report_errors[:2])
        report_text = io.open(report_path, encoding="utf-8").read()
        if "ADVISORY SHORTFALL" not in report_text and "No advisory shortfall" not in report_text:
            problems.append("the course report does not state its advisory-shortfall outcome")

    # (h) NOT ONE byte outside the boundary: in the scratch world, only the authorized target; in the
    #     mirror, only the exercise-ledger directory (ledger, witness, and — transiently — the lock)
    outside_work = sorted(path for path in rt["new_work_files"] if not _under(path, target))
    if outside_work:
        problems.append("the run wrote outside the authorized target in scratch: %s" % outside_work[:5])
    outside_mirror = sorted(path for path in rt["new_mirror_files"] if not _under(path, ledger_dir))
    if outside_mirror:
        problems.append("the run wrote outside the ledger directory in the mirror: %s" % outside_mirror[:5])
    NOTES["CP06"] = ("mirror-CLI round-trip in %.1fs: %d staged file(s), 1 figure by hash, mirror ledger "
                     "settled exercised_successfully, per-grant witness present, 0 bytes outside the "
                     "boundary" % (rt["seconds"], len(_inventory(target))))
    return problems


# =====================================================================================================
# CP07 — charter-governed content: same title, same confirmation, different substance -> refusal
# =====================================================================================================
@case("CP07", "a request that changes charter-governed intent or outcomes refuses before any write")
def cp07():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp07-governed")

        # (a) the same course title and the same confirmation, but a different course_intent
        changed = copy.deepcopy(world["request"])
        changed["course"]["intent"] = "A silently different course intent the human never confirmed."
        _write_yaml(changed, os.path.join(world["input_root"], "request_intent.yml"))
        proc = produce_cli(world, "request_intent.yml", extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2 or payload is None:
            problems.append("a changed charter-governed course_intent did not refuse as exit-2 JSON: %d %r"
                            % (proc.returncode, proc.stdout[:200]))
        else:
            error = str(payload.get("error") or "")
            if "does not stage the bound effective charter's governed content" not in error:
                problems.append("the refusal does not name the charter-content gate: %r" % error[:200])
            if "course_intent" not in error:
                problems.append("the refusal does not name the drifted field course_intent: %r" % error[:200])
        if os.path.exists(world["target"]):
            problems.append("the intent-drift refusal created the target root")
        if os.path.exists(mirror_ledger(world)):
            problems.append("the intent-drift refusal touched the mirror's exercise ledger")

        # (b) the same again, with an outcome the bound charter never recorded
        changed = copy.deepcopy(world["request"])
        changed["course"]["outcomes"] = list(changed["course"]["outcomes"]) + [{
            "id": "OUT_02", "label": "An outcome the charter never recorded.",
            "assessment_category": "ungraded_practice"}]
        _write_yaml(changed, os.path.join(world["input_root"], "request_outcomes.yml"))
        proc = produce_cli(world, "request_outcomes.yml", extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2 or payload is None:
            problems.append("changed outcomes did not refuse as exit-2 JSON: %d %r"
                            % (proc.returncode, proc.stdout[:200]))
        elif "Outcomes are charter-governed" not in str(payload.get("error") or ""):
            problems.append("the outcomes refusal does not say outcomes are charter-governed: %r"
                            % str(payload.get("error") or "")[:200])
        if os.path.exists(world["target"]):
            problems.append("the outcomes-drift refusal created the target root")
        if os.path.exists(mirror_ledger(world)):
            problems.append("the outcomes-drift refusal touched the mirror's exercise ledger")

        # (c) the unchanged request still passes the same gate — the refusals above are the drift, not the gate
        verdict = cpg.runnable_verdict(world["grant"], ledger_root=work)
        if not verdict["runnable"]:
            problems.append("the undrifted pair is not runnable, so the refusals above prove nothing: %s"
                            % verdict["reasons"][:2])
        NOTES["CP07"] = ("intent drift and outcome drift each refused BEFORE reserve: 0 target bytes, "
                         "0 mirror ledger events; the undrifted pair stays runnable")
        return problems
    return with_world(body)


# =====================================================================================================
# CP08 — the charter revision: an explicit human-confirmed evolution grants the EFFECTIVE charter
# =====================================================================================================
def _revision_record(base_path, base_digest, effective_path, effective_digest):
    # revised_on is a STRICTLY EARLIER calendar day than the synthetic grant's issued_on (2026-08-04):
    # chronology is exact, and a same-day date-only pair is an unprovable order and refuses (CP27).
    return {
        "schema_type": "course_charter_revision",
        "revision_id": "revision-cp08-001",
        "revised_by": HUMAN,
        "revised_on": "2026-08-03",
        "rationale": "Diagnostic intake sharpened the course intent before any grant was issued.",
        "base_charter_ref": base_path.replace("\\", "/"),
        "base_charter_digest": base_digest,
        "effective_charter_ref": effective_path.replace("\\", "/"),
        "effective_charter_digest": effective_digest,
        "confirmation": {
            "value": "human_confirmed",
            "confirmation_ref": "human_decision:synthetic-charter-revision-001",
            "source": "direct_human_request",
            "scope": "the full revised synthetic charter as digested above",
            "confirmed_by": HUMAN,
        },
    }


@case("CP08", "a human-confirmed charter revision runs bounded via the mirror CLI; digest mis-binding and base drift refuse")
def cp08():
    def body(work):
        problems = []
        base_intent = "An earlier confirmed intent, superseded by the human's explicit revision."
        base_path = make_charter(work, "base.charter.yml", course_intent=base_intent)
        effective_path = make_charter(work, "effective.charter.yml")
        base_digest = cpg.charter_digest(cpg.load_charter(base_path))
        effective_digest = cpg.charter_digest(cpg.load_charter(effective_path))
        revision = _revision_record(base_path, base_digest, effective_path, effective_digest)
        revision_path = _write_yaml(revision, os.path.join(work, "course_records", "revision.yml"))

        def bind_revision(record):
            record["charter_revision_ref"] = revision_path.replace("\\", "/")

        # (a) the revised, human-confirmed effective charter + a grant binding it: one bounded mirror-CLI
        #     round-trip — the valid revision round-trip, kept from the prior version and adapted to the
        #     canonical-root seam
        world = production_world(work, grant_id="cpg-cp08-revised", charter_path=effective_path,
                                 grant_mutate=bind_revision)
        verdict = cpg.runnable_verdict(world["grant"], ledger_root=work)
        if not verdict["runnable"]:
            problems.append("the revision-bound grant is not runnable: %s" % verdict["reasons"][:3])
            return problems
        proc = produce_cli(world)
        if proc.returncode != 0:
            problems.append("the revision-bound mirror run exited %d: %s"
                            % (proc.returncode, (proc.stderr or proc.stdout).strip()[:300]))
            return problems
        if not os.path.isdir(world["target"]):
            problems.append("the revision-bound run staged no course root")
        state = cpg.exercise_state(world["grant"], mirror_root())
        if state["state"] != cpg.EXERCISED_SUCCESSFULLY:
            problems.append("the revision-bound run settled %r, not exercised_successfully" % state["state"])
        binding = _load_yaml(os.path.join(world["target"], "_state", "intake", "charter_binding.yml")) or {}
        if binding.get("charter_revision_ref") != revision_path.replace("\\", "/"):
            problems.append("the staged charter-binding record does not name the revision: %r"
                            % binding.get("charter_revision_ref"))
        receipt = _load_yaml(os.path.join(world["target"], "_state", "authoring",
                                          "production_receipt.yml")) or {}
        if (receipt.get("grant") or {}).get("charter_digest") != effective_digest:
            problems.append("the receipt does not carry the revision's effective charter digest")

        # (b) a revision whose confirmed effective digest is NOT what the grant binds is a refusal
        bad_revision = copy.deepcopy(revision)
        bad_revision["effective_charter_digest"] = base_digest  # a real digest, of the WRONG charter
        bad_revision_path = _write_yaml(bad_revision, os.path.join(work, "course_records", "revision_bad.yml"))
        target2 = os.path.join(work, "out", "cpg-cp08-badrev")
        grant2 = make_grant(effective_path, target2, "cpg-cp08-badrev")
        grant2["charter_revision_ref"] = bad_revision_path.replace("\\", "/")
        grant2 = cpg.load(_write_yaml(grant2, os.path.join(work, "grant_badrev.yml")))
        verdict2 = cpg.runnable_verdict(grant2, ledger_root=work)
        if verdict2["runnable"]:
            problems.append("a grant bound to a revision confirming a DIFFERENT effective digest ran")
        elif not any("the named revision confirmed effective" in str(r) for r in verdict2["reasons"]):
            problems.append("the mis-bound revision refusal does not name the digest bond: %s"
                            % verdict2["reasons"][:2])

        # (c) the base charter edited AFTER the revision: the recorded lineage no longer describes disk
        with io.open(base_path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("post_revision_edit: somebody rewrote the base after the human confirmed the revision\n")
        target3 = os.path.join(work, "out", "cpg-cp08-drift")
        grant3 = make_grant(effective_path, target3, "cpg-cp08-drift")
        grant3["charter_revision_ref"] = revision_path.replace("\\", "/")
        grant3 = cpg.load(_write_yaml(grant3, os.path.join(work, "grant_basedrift.yml")))
        verdict3 = cpg.runnable_verdict(grant3, ledger_root=work)
        if verdict3["runnable"]:
            problems.append("a grant whose revision lineage no longer matches the base charter ran")
        elif not any("REVISION LINEAGE DRIFT" in str(r) for r in verdict3["reasons"]):
            problems.append("the base-drift refusal does not name REVISION LINEAGE DRIFT: %s"
                            % verdict3["reasons"][:2])
        NOTES["CP08"] = ("real base/effective digests: revision-bound mirror-CLI round-trip settled "
                         "exercised_successfully; wrong effective digest and base-file drift each refused")
        return problems
    return with_world(body)


# =====================================================================================================
# CP09 — the staging ancestry: a synthetic public tree taints its missing descendants; neutral runs
# =====================================================================================================
@case("CP09", "a target below a synthetic Quarto tree refuses despite missing parents; neutral resolves")
def cp09():
    def body(work):
        problems = []
        # (a) a neutral fresh target outside every public tree resolves and is runnable — the positive path
        neutral = grant_world(work, "cpg-cp09-neutral")
        resolved = cpg.target_root(neutral["grant"])
        if os.path.normcase(resolved) != os.path.normcase(os.path.abspath(neutral["target"])):
            problems.append("the neutral target resolved to %r, not the authorized %s"
                            % (resolved, neutral["target"]))
        if not cpg.runnable_verdict(neutral["grant"], ledger_root=work)["runnable"]:
            problems.append("a neutral fresh target outside every public tree did not reach runnable")

        # (b) a synthetic Quarto/public tree, and a target nested BELOW it through parents that do not
        #     exist: the full existing ancestry decides, and the gap does not launder the lineage
        public_tree = os.path.join(work, "publictree")
        os.makedirs(public_tree)
        _write_yaml({"project": {"type": "website"}}, os.path.join(public_tree, "_quarto.yml"))
        nested = os.path.join(public_tree, "missing1", "missing2", "target")
        charter_path = make_charter(work, "cpg-cp09-nested.charter.yml")
        grant = make_grant(charter_path, nested, "cpg-cp09-nested")
        grant_path = _write_yaml(grant, os.path.join(work, "grant_nested.yml"))
        grant = cpg.load(grant_path)
        refusal = _refusal(lambda: cpg.target_root(grant))
        if refusal is None or "sits inside a public course/site tree" not in refusal:
            problems.append("a target below a synthetic Quarto tree resolved: %r" % refusal)
        verdict = cpg.runnable_verdict(grant, ledger_root=work)
        if verdict["runnable"]:
            problems.append("the nested-below-public grant reached runnable")
        elif not any("sits inside a public course/site tree" in str(r) for r in verdict["reasons"]):
            problems.append("the nested refusal does not name the public-tree lineage: %s"
                            % verdict["reasons"][:2])
        dummy_input = os.path.join(work, "empty-input")
        os.makedirs(dummy_input)
        proc = mirror_cli(["produce", "--request", "request.yml", "--input-root", dummy_input,
                           "--grant", grant_path, "--legacy-synthetic-fixture", "--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2 or payload is None or \
                "does not make this run runnable" not in str(payload.get("error") or ""):
            problems.append("the mirror CLI did not refuse the nested-below-public target: %d %r"
                            % (proc.returncode, proc.stdout[:200]))
        if os.path.exists(os.path.join(public_tree, "missing1")):
            problems.append("the refusal materialized the missing intermediate parents")
        if os.path.exists(cpg.ledger_path(grant, mirror_root())):
            problems.append("the nested-target refusal touched the mirror's exercise ledger")
        NOTES["CP09"] = ("neutral fresh target resolved and runnable; <quarto-tree>/missing1/missing2/target "
                         "refused with 0 target bytes and 0 ledger events")
        return problems
    return with_world(body)


# =====================================================================================================
# CP10 — contention through the mirror CLI: rival locks refuse without a ledger touch, rival work is
# never cleaned up, exactly one winner settles, and the ledger loses nothing
# =====================================================================================================
@case("CP10", "contended reservation: locks refuse with no ledger touch, rival work survives, one winner")
def cp10():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp10-contended")
        ledger_file = mirror_ledger(world)
        lock_path = ledger_file + cpg.LOCK_SUFFIX

        # (a) the interleaving race, simulated exactly: a rival's lock file already exists in the MIRROR
        os.makedirs(os.path.dirname(lock_path), exist_ok=True)
        with io.open(lock_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("grant_id: cpg-cp10-contended\npid: rival-99999\nacquired: 2026-08-04T00:00:00\n")
        proc = produce_cli(world, extra=["--json"])
        payload = _json_payload(proc)
        error = str((payload or {}).get("error") or "")
        if proc.returncode != 2 or "locked by another invocation" not in error:
            problems.append("a pre-created rival lock did not refuse the run: %d %r"
                            % (proc.returncode, (proc.stdout or proc.stderr)[:200]))
        elif "rival-99999" not in error:
            problems.append("the lock refusal does not name the recorded holder: %r" % error[:200])
        if os.path.exists(ledger_file):
            problems.append("the lock refusal touched the exercise ledger")
        if not os.path.isfile(lock_path):
            problems.append("the loser auto-released the rival's lock — a lock that can be stolen "
                            "serializes nothing")
        if os.path.exists(world["target"]):
            problems.append("the lock refusal created the target root")
        os.unlink(lock_path)

        # (b) a live hold across the whole lifecycle — the honest single-machine contention. The REAL
        #     loader's grant_lock (root=mirror) holds the same canonical lock the mirror CLI derives.
        holder = cpg.grant_lock(world["grant"], mirror_root())
        holder.__enter__()
        try:
            proc = produce_cli(world, extra=["--json"])
        finally:
            holder.__exit__(None, None, None)
        payload = _json_payload(proc)
        if proc.returncode != 2 or "locked by another invocation" not in str((payload or {}).get("error") or ""):
            problems.append("a held grant lock did not refuse the concurrent run: %d %r"
                            % (proc.returncode, (proc.stdout or proc.stderr)[:200]))
        if os.path.exists(ledger_file):
            problems.append("the contended run touched the exercise ledger")

        # (c) a pre-existing RIVAL target directory is refused BEFORE the boundary and NEVER deleted:
        #     only a course root this invocation's own makedirs created may ever be cleaned up
        os.makedirs(world["target"])
        sentinel = os.path.join(world["target"], "RIVAL.txt")
        with io.open(sentinel, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("a rival invocation's work; deleting this would be cross-run cleanup\n")
        proc = produce_cli(world, extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2 or \
                "refusing to overwrite an existing course root" not in str((payload or {}).get("error") or ""):
            problems.append("an existing course root did not refuse the run: %d %r"
                            % (proc.returncode, (proc.stdout or proc.stderr)[:200]))
        if not os.path.isfile(sentinel):
            problems.append("the loser DELETED the rival's pre-existing target directory — the made-flag "
                            "rule is broken")
        state = cpg.exercise_state(world["grant"], mirror_root())
        if state["state"] != cpg.NOT_EXERCISED:
            problems.append("the pre-boundary refusal spent the grant: %r" % state["state"])
        names = [e.get("event") for e in state["events"]]
        if names != [cpg.E_RESERVED, cpg.E_RELEASED]:
            problems.append("the refused run's ledger history is %s, not reserve/release" % names)

        # (d) exactly one winner: the rival directory is withdrawn, a fresh run id wins, and settles once
        _force_writable(world["target"])
        shutil.rmtree(world["target"])
        winner = copy.deepcopy(world["request"])
        winner["request_id"] = "cp-aw2-production-run-002"
        _write_yaml(winner, os.path.join(world["input_root"], "request2.yml"))
        proc = produce_cli(world, "request2.yml")
        if proc.returncode != 0:
            problems.append("the winner exited %d: %s" % (proc.returncode,
                                                          (proc.stderr or proc.stdout).strip()[:300]))
        state = cpg.exercise_state(world["grant"], mirror_root())
        if state["state"] != cpg.EXERCISED_SUCCESSFULLY:
            problems.append("the winner settled %r, not exercised_successfully" % state["state"])
        names = [e.get("event") for e in state["events"]]
        expected = [cpg.E_RESERVED, cpg.E_RELEASED, cpg.E_RESERVED, cpg.E_WRITE_STARTED, cpg.E_SUCCEEDED]
        if names != expected:
            problems.append("the ledger lost or reordered events: %s (expected %s)" % (names, expected))
        _path, record = cpg.load_ledger(world["grant"], mirror_root())
        findings = cpg.verify_ledger(record, world["grant"])
        if findings:
            problems.append("the settled ledger no longer verifies: %s" % findings[:2])

        # (e) the loser after the fact: refused by the spent state, with the winner's work untouched
        third = copy.deepcopy(world["request"])
        third["request_id"] = "cp-aw2-production-run-003"
        _write_yaml(third, os.path.join(world["input_root"], "request3.yml"))
        proc = produce_cli(world, "request3.yml", extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2 or \
                "already exercised_successfully" not in str((payload or {}).get("error") or ""):
            problems.append("a second run on the spent grant was not refused by name: %d %r"
                            % (proc.returncode, (proc.stdout or proc.stderr)[:200]))
        after = [e.get("event") for e in cpg.exercise_state(world["grant"], mirror_root())["events"]]
        if after != expected:
            problems.append("the refused second run changed the ledger: %s" % after)
        if not os.path.isfile(os.path.join(world["target"], "_state", "authoring", "production_receipt.yml")):
            problems.append("the refused second run disturbed the winner's staged course")
        NOTES["CP10"] = ("rival lock file and live hold each refused with 0 ledger events; rival target "
                         "survived the loser; one winner settled; %d events verify with none lost"
                         % len(expected))
        return problems
    return with_world(body)


# =====================================================================================================
# CP11 — the boundary witness: individual-ledger deletion and witness ambiguity both fail closed
# =====================================================================================================
@case("CP11", "a deleted exercised ledger reads INDETERMINATE via the witness; an unreadable witness fails closed")
def cp11():
    def body(work):
        problems = []
        # (a) exercised grant, individually deleted ledger, surviving witness -> INDETERMINATE, refused
        root_a = os.path.join(work, "rootA")
        deleted = grant_world(work, "cpg-cp11-deleted")["grant"]
        cpg.reserve(deleted, "run-1", deleted["_source_digest"], deleted["target_root"], root=root_a)
        cpg.write_boundary(deleted, "run-1", root=root_a)
        cpg.settle(deleted, "run-1", cpg.E_SUCCEEDED, root=root_a, detail="settled before deletion")
        if cpg.exercise_state(deleted, root_a)["state"] != cpg.EXERCISED_SUCCESSFULLY:
            problems.append("the exercised precondition did not settle")
        os.remove(cpg.ledger_path(deleted, root_a))
        state = cpg.exercise_state(deleted, root_a)
        if state["state"] != cpg.INDETERMINATE:
            problems.append("a deleted exercised ledger reads as %r, not indeterminate" % state["state"])
        if "boundary witness" not in str(state.get("note") or ""):
            problems.append("the indeterminate state does not name the boundary witness: %r" % state.get("note"))
        verdict = cpg.runnable_verdict(deleted, ledger_root=root_a)
        if verdict["runnable"]:
            problems.append("a witness-contradicted grant was handed out again")
        elif not any("indeterminate" in str(r) for r in verdict["reasons"]):
            problems.append("the witness refusal does not name the indeterminate state: %s"
                            % verdict["reasons"][:2])
        refusal = _refusal(lambda: cpg.reserve(deleted, "run-2", deleted["_source_digest"],
                                               deleted["target_root"], root=root_a))
        if refusal is None or "indeterminate" not in refusal:
            problems.append("a reservation was granted over a witness-contradicted history: %r" % refusal)

        # (b) an unreadable witness (torn YAML) is ambiguous evidence and fails closed even for a
        #     fresh grant with no ledger at all
        root_b = os.path.join(work, "rootB")
        fresh = grant_world(work, "cpg-cp11-unreadable", name="grant_unreadable.yml")["grant"]
        witness_b = cpg._witness_path(fresh, root_b)
        os.makedirs(os.path.dirname(witness_b), exist_ok=True)
        with io.open(witness_b, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("schema_type: [unclosed\n")
        state = cpg.exercise_state(fresh, root_b)
        if state["state"] != cpg.INDETERMINATE:
            problems.append("an unreadable witness reads as %r, not indeterminate" % state["state"])
        if "ambiguous" not in str(state.get("note") or ""):
            problems.append("the unreadable-witness state does not call the evidence ambiguous")
        if cpg.runnable_verdict(fresh, ledger_root=root_b)["runnable"]:
            problems.append("a grant under an unreadable witness reached runnable")
        refusal = _refusal(lambda: cpg.reserve(fresh, "run-1", fresh["_source_digest"],
                                               fresh["target_root"], root=root_b))
        if refusal is None:
            problems.append("a reservation was granted under an unreadable witness")

        # (c) a witness that parses but is not a witness RECORD is equally ambiguous
        root_c = os.path.join(work, "rootC")
        other = grant_world(work, "cpg-cp11-notrecord", name="grant_notrecord.yml")["grant"]
        witness_c = cpg._witness_path(other, root_c)
        os.makedirs(os.path.dirname(witness_c), exist_ok=True)
        _write_yaml({"schema_type": "somebody_elses_record", "rows": []}, witness_c)
        state = cpg.exercise_state(other, root_c)
        if state["state"] != cpg.INDETERMINATE:
            problems.append("a wrong-schema witness reads as %r, not indeterminate" % state["state"])
        if cpg.runnable_verdict(other, ledger_root=root_c)["runnable"]:
            problems.append("a grant under a wrong-schema witness reached runnable")
        NOTES["CP11"] = ("deleted exercised ledger -> indeterminate via the surviving witness; torn and "
                         "wrong-schema witnesses each fail closed for a fresh grant")
        return problems
    return with_world(body)


# =====================================================================================================
# CP12 — the checker-only defect: shape_problems accepts it, the REAL registered check blocks it
# =====================================================================================================
@case("CP12", "a self-reported-spend grant passes shape but the registered check blocks preflight and the CLI")
def cp12():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp12-checker",
                                 grant_mutate=lambda g: g.update({"spent": True}))
        shape = cpg.shape_problems(world["grant"])
        if shape:
            problems.append("shape_problems caught the spend field itself, so this case would not prove "
                            "the checker matters: %s" % shape[:2])
        verdict = cpg.runnable_verdict(world["grant"], ledger_root=work)
        registered = verdict.get("registered_check") or {}
        if registered.get("status") != "blocked":
            problems.append("verdict['registered_check']['status'] is %r, not blocked" % registered.get("status"))
        if not any("spent" in str(e) for e in registered.get("errors") or []):
            problems.append("the registered check's errors do not name the self-reported spend field: %s"
                            % (registered.get("errors") or [])[:2])
        if verdict["runnable"]:
            problems.append("a checker-only-invalid grant reached runnable")
        elif not any(str(r).startswith("check:course_production_grant_structure:")
                     for r in verdict["reasons"]):
            problems.append("no refusal reason is attributed to the registered check: %s"
                            % verdict["reasons"][:2])
        proc = produce_cli(world, extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2 or \
                "does not make this run runnable" not in str((payload or {}).get("error") or ""):
            problems.append("the mirror CLI did not refuse the checker-only-invalid grant: %d %r"
                            % (proc.returncode, (proc.stdout or proc.stderr)[:200]))
        if os.path.exists(mirror_ledger(world)):
            problems.append("the checker refusal touched the exercise ledger — it did not run before "
                            "reservation")
        if os.path.exists(world["target"]):
            problems.append("the checker refusal created the target root")

        # a second checker-only shape: an events history claimed ON the grant record itself
        events_grant = copy.deepcopy(world["grant"])
        events_grant["grant_id"] = "cpg-cp12-events"
        del events_grant["spent"]
        events_grant["events"] = []
        if cpg.shape_problems(events_grant):
            problems.append("shape_problems caught the events field itself")
        verdict2 = cpg.runnable_verdict(events_grant, ledger_root=work)
        if (verdict2.get("registered_check") or {}).get("status") != "blocked" or verdict2["runnable"]:
            problems.append("a grant carrying its own events history was not blocked by the registered check")
        NOTES["CP12"] = ("spent: true and events: [] both pass shape_problems and are blocked by the real "
                         "registered check in preflight; the mirror CLI refused with 0 ledger events")
        return problems
    return with_world(body)


# =====================================================================================================
# CP13 — labs chrome: the layout's Labs section is an honest stub, never a lab-family production claim
# =====================================================================================================
@case("CP13", "a Labs-bearing layout with no lab family stages the honest stub; a named lab family refuses")
def cp13():
    problems = []
    # (a) positive, on the shared round-trip: the pinned layout selects Labs, the grant names no lab
    #     family, and the staged chrome is the honest empty index — no dead nav route, no claim
    rt = roundtrip_world()
    stub = os.path.join(rt["world"]["target"], "labs", "index.qmd")
    if not os.path.isfile(stub):
        problems.append("the Labs-bearing layout staged no labs/index.qmd stub")
    else:
        stub_text = io.open(stub, encoding="utf-8").read()
        if "No lab drafts are included in this bounded request." not in stub_text:
            problems.append("the labs stub does not state that no lab drafts are included: %r" % stub_text[:160])

    # (b) negative, in its own world: a grant NAMING a lab family is refused as unhomed, by recorded status
    def body(work):
        inner = []

        def add_labs(record):
            record["artifact_families"].append({
                "family_id": "labs",
                "class_structure_basis": "the synthetic course claims a weekly lab meeting",
                "composition": copy.deepcopy(resolved_pins()),
            })
            record["units"][0]["families"] = ["weekly_notes", "labs"]

        world = production_world(work, grant_id="cpg-cp13-labfamily", grant_mutate=add_labs)
        proc = produce_cli(world, extra=["--json"])
        payload = _json_payload(proc)
        error = str((payload or {}).get("error") or "")
        if proc.returncode != 2 or payload is None:
            inner.append("a grant naming a lab family did not refuse via the mirror CLI: %d %r"
                         % (proc.returncode, (proc.stdout or proc.stderr)[:200]))
        else:
            if preflight.UNHOMED_STATUS not in error:
                inner.append("the lab-family refusal does not carry the recorded unhomed status %r: %r"
                             % (preflight.UNHOMED_STATUS, error[:200]))
            if preflight.UNHOMED_DECISION_ID not in error:
                inner.append("the lab-family refusal does not name the blocking decision %r"
                             % preflight.UNHOMED_DECISION_ID)
        if os.path.exists(world["target"]):
            inner.append("the unhomed refusal created the target root")
        if os.path.exists(mirror_ledger(world)):
            inner.append("the unhomed refusal touched the exercise ledger")
        return inner

    problems.extend(with_world(body))
    NOTES["CP13"] = ("labs/index.qmd honest stub staged by the Labs-selecting layout with no lab family; "
                     "a NAMED lab family refused with %s and 0 bytes" % preflight.UNHOMED_STATUS)
    return problems


# =====================================================================================================
# CP14 — the CLI seam, as a reader would actually run it (the MIRROR's CLI, subprocess)
# =====================================================================================================
@case("CP14", "mirror CLI produce: --json --dry-run writes nothing; the real run says DRAFT CANDIDATE; a refusal exits 2 as JSON")
def cp14():
    def body(work):
        problems = []
        mirror = mirror_root()

        # (a) --json --dry-run: parseable JSON, and NOTHING written — no target, no ledger, no lock,
        #     no witness, in the mirror or anywhere else
        world = production_world(work, grant_id="cpg-cp14-dry")
        before_mirror = _inventory(mirror)
        proc = produce_cli(world, extra=["--dry-run", "--json"])
        if proc.returncode != 0:
            problems.append("the dry run exited %d: %s" % (proc.returncode,
                                                           (proc.stderr or proc.stdout).strip()[:300]))
        else:
            payload = _json_payload(proc)
            if payload is None:
                problems.append("--json --dry-run did not print parseable JSON: %r" % proc.stdout[:200])
            else:
                if payload.get("dry_run") is not True:
                    problems.append("the dry-run JSON does not declare dry_run: true")
                if os.path.normcase(os.path.abspath(str(payload.get("course_root") or ""))) != \
                        os.path.normcase(os.path.abspath(world["target"])):
                    problems.append("the dry-run JSON names course_root %r, not the authorized target"
                                    % payload.get("course_root"))
                if payload.get("verified_session_rendered_assets") != 1:
                    problems.append("the dry run did not verify the one session-rendered asset")
        if os.path.exists(world["target"]):
            problems.append("the CLI dry run created the target root")
        for path, label in ((mirror_ledger(world), "ledger"),
                            (mirror_ledger(world) + cpg.LOCK_SUFFIX, "lock"),
                            (mirror_witness(world), "witness"),
                            (cpg.ledger_path(world["grant"], ROOT), "REAL-repository ledger")):
            if os.path.exists(path):
                problems.append("the CLI dry run created a %s file" % label)
        stray = _inventory(mirror) - before_mirror
        if stray:
            problems.append("the dry run wrote %d file(s) into the mirror: %s"
                            % (len(stray), sorted(stray)[:3]))

        # (b) the positive voice, on the shared round-trip: the honest DRAFT CANDIDATE line and the
        #     honest provenance sentence, from the CLI a reader would run
        rt = roundtrip_world()
        stdout = rt["proc"].stdout or ""
        if "COURSE PRODUCTION DRAFT CANDIDATE" not in stdout:
            problems.append("the positive run did not print the COURSE PRODUCTION DRAFT CANDIDATE line: %r"
                            % stdout[:200])
        if "model_drafted_under_grant" not in stdout:
            problems.append("the positive run's voice does not name the model-drafted provenance")

        # (c) a refusal (missing grant file): exit 2, the JSON refusal shape, and nothing written
        missing = dict(world, grant_path=os.path.join(work, "no-such-grant.yml"))
        out_before = set(os.listdir(os.path.join(work, "out")))
        proc = produce_cli(missing, extra=["--json"])
        if proc.returncode != 2:
            problems.append("the missing-grant refusal exited %d, not 2" % proc.returncode)
        payload = _json_payload(proc)
        if payload is None:
            problems.append("the refusal did not print the JSON refusal shape: %r" % proc.stdout[:200])
        else:
            if payload.get("refused") is not True:
                problems.append("the refusal JSON does not carry refused: true")
            if "could not be read" not in str(payload.get("error") or ""):
                problems.append("the refusal JSON does not say the grant could not be read: %r"
                                % payload.get("error"))
        out_after = set(os.listdir(os.path.join(work, "out")))
        if out_after != out_before:
            problems.append("the refusal changed the output directory: %s" % sorted(out_after - out_before))
        NOTES["CP14"] = ("dry-run JSON with 0 bytes anywhere (no target/ledger/lock/witness); the shared "
                         "positive run printed DRAFT CANDIDATE; missing grant exited 2 as JSON")
        return problems
    return with_world(body)


# =====================================================================================================
# CP15 — the durable evidence, parsed from DISK rather than from any returned mapping
# =====================================================================================================
@case("CP15", "the staged receipt, charter binding, report, and page carry the run's real evidence on disk")
def cp15():
    problems = []
    rt = roundtrip_world()
    world, target = rt["world"], rt["world"]["target"]

    # (a) the receipt on disk: the REAL registered-check result, never a restatement
    receipt = _load_yaml(os.path.join(target, "_state", "authoring", "production_receipt.yml")) or {}
    entries = [c for c in (receipt.get("checks") or [])
               if c.get("check") == "check:course_production_grant_structure"]
    if len(entries) != 1:
        problems.append("the receipt carries %d check:course_production_grant_structure entr(y/ies), not 1"
                        % len(entries))
    else:
        entry = entries[0]
        if entry.get("status") != "passed_automated":
            problems.append("the registered-check entry's status is %r, not passed_automated"
                            % entry.get("status"))
        if entry.get("errors") not in ([], None):
            problems.append("the registered-check entry carries errors on a passed run: %s"
                            % entry.get("errors"))
        if "preflight" not in str(entry.get("ran") or ""):
            problems.append("the registered-check entry does not say WHEN it ran (preflight): %r"
                            % entry.get("ran"))
    if (receipt.get("prose_provenance") or {}).get("label") != cpg.PROVENANCE_LABEL:
        problems.append("the receipt on disk does not carry the %r label" % cpg.PROVENANCE_LABEL)
    if receipt.get("request_id") != world["request"]["request_id"]:
        problems.append("the receipt on disk answers to request %r, not the run's" % receipt.get("request_id"))

    # (b) the advisory shortfalls on the receipt correspond to the course report's own section
    shortfalls = receipt.get("advisory_shortfalls")
    report_text = io.open(os.path.join(target, "_state", "run_reports", "produce_course_draft.md"),
                          encoding="utf-8").read()
    if not isinstance(shortfalls, list):
        problems.append("the receipt's advisory_shortfalls is not a list: %r" % (shortfalls,))
    elif shortfalls:
        if "ADVISORY SHORTFALL" not in report_text or ("(%d)" % len(shortfalls)) not in report_text:
            problems.append("the report does not surface the receipt's %d advisory shortfall(s)"
                            % len(shortfalls))
        for row in shortfalls:
            if str(row.get("check")) not in report_text:
                problems.append("the report omits advisory shortfall from %s" % row.get("check"))
    else:
        if "No advisory shortfall" not in report_text:
            problems.append("the receipt lists no advisory shortfall but the report does not say so")

    # (c) the staged charter-binding record names the bound charter by ref and canonical digest
    binding = _load_yaml(os.path.join(target, "_state", "intake", "charter_binding.yml")) or {}
    if binding.get("schema_type") != "course_production_charter_binding":
        problems.append("the charter-binding record's schema_type is %r" % binding.get("schema_type"))
    if binding.get("charter_ref") != world["grant"]["charter_ref"] or \
            binding.get("charter_digest") != world["grant"]["charter_digest"]:
        problems.append("the charter-binding record does not carry the grant's own ref+digest")
    validated = set(binding.get("equality_validated_fields") or [])
    if not {"course", "course_intent", "audience", "constraints", "outcomes"} <= validated:
        problems.append("the charter-binding record does not list the governed fields it validated: %s"
                        % sorted(validated))

    # (d) the staged public page's own Prose provenance section, in the page bytes a student would read
    page_text = io.open(os.path.join(target, "notes", "week-01.qmd"), encoding="utf-8").read()
    if "## Prose provenance" not in page_text:
        problems.append("the staged page carries no Prose provenance section")
    if "model_drafted_under_grant" not in page_text:
        problems.append("the staged page's provenance does not say model_drafted_under_grant")
    if world["grant"]["grant_id"] not in page_text:
        problems.append("the staged page's provenance does not name the grant it was drafted under")

    # (e) the staged records this runbook promises all exist on disk
    expected = [
        "_quarto.yml", "public_surface_manifest.yml", "index.qmd", "syllabus.qmd",
        "notes/week-01.qmd", "_authoring/week_plans/week-01.yml", "_authoring/visual_plans/week-01.yml",
        "_state/intake/charter_binding.yml", "_state/authoring/production_receipt.yml",
        "_state/authoring/page_records/week-01.yml",
        "_state/authoring/page_observations/produce_course_draft.week-01.yml",
        "_state/authoring/profile_applications/produce_course_draft.week-01.yml",
        "_state/resolution/produce_course_draft/selected_control_set.yml",
        "_state/run_reports/produce_course_draft.md",
    ]
    missing = [rel for rel in expected
               if not os.path.isfile(os.path.join(target, *rel.split("/")))]
    if missing:
        problems.append("staged records missing from disk: %s" % missing[:5])
    NOTES["CP15"] = ("receipt parsed from disk: real registered-check entry (passed_automated, ran in "
                     "preflight), %s label, %d advisory shortfall(s) matching the report; charter binding "
                     "and page provenance verified in the staged bytes"
                     % (cpg.PROVENANCE_LABEL, len(receipt.get("advisory_shortfalls") or [])))
    return problems


# =====================================================================================================
# CP16 — the LOCKED FINAL AUTHORIZATION SNAPSHOT: a charter swapped between preflight and the lock
# refuses under the lock, before any reservation or write (in-process, the MIRROR's own modules)
# =====================================================================================================
@case("CP16", "a charter mutated between preflight and the locked snapshot refuses under the lock, spending nothing")
def cp16():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp16-swap")
        lock_path = mirror_ledger(world) + cpg.LOCK_SUFFIX
        charter_norm = os.path.normcase(os.path.abspath(world["charter_path"]))
        with mirror_modules("_course_production", "course_production_grant",
                            "_authoring_runtime") as (prod_m, cpg_m, art_m):
            if not _under(os.path.abspath(prod_m.__file__), mirror_root()):
                return ["the mirror import resolved %s outside the mirror" % prod_m.__file__]
            original_load = cpg_m.load_charter
            state = {"pristine": None, "calls": 0, "swapped": False, "locked_reads": 0}

            def wrapped(path):
                # Only the charter under test is instrumented; anything else passes straight through.
                if os.path.normcase(os.path.abspath(path)) != charter_norm:
                    return original_load(path)
                state["calls"] += 1
                if os.path.exists(lock_path):
                    # THE LOCKED FINAL SNAPSHOT: a genuine fresh read of what is on disk NOW.
                    state["locked_reads"] += 1
                    return original_load(path)
                if state["pristine"] is None:
                    # The FIRST successful call returns the true pristine bytes AND rewrites the on-disk
                    # charter (governed-content change, digest change). Later PRE-LOCK calls see the
                    # cached pristine record, which places the mutation exactly between the executor's
                    # read-only preflight and its locked final authorization snapshot.
                    state["pristine"] = original_load(path)
                    mutated = _load_yaml(world["charter_path"])
                    mutated["course_intent"] = ("A swapped course intent injected between preflight and "
                                                "the locked final authorization snapshot.")
                    _write_yaml(mutated, world["charter_path"])
                    state["swapped"] = True
                return copy.deepcopy(state["pristine"])

            cpg_m.load_charter = wrapped
            try:
                refusal = None
                try:
                    prod_m.produce("request.yml", world["input_root"], world["grant_path"])
                except art_m.AuthoringRuntimeError as e:
                    refusal = str(e)
                except Exception as e:                                # noqa: BLE001
                    problems.append("the swap raised an uncontrolled %s: %s" % (type(e).__name__, e))
            finally:
                cpg_m.load_charter = original_load
        if not state["swapped"]:
            problems.append("the instrumented load_charter never rewrote the on-disk charter, so the case "
                            "proved nothing")
        if state["locked_reads"] < 1:
            problems.append("no fresh charter read happened under the lock (calls=%d)" % state["calls"])
        if refusal is None and not problems:
            problems.append("a charter swapped between preflight and the locked snapshot did NOT refuse")
        elif refusal is not None:
            if "CHARTER DRIFT under the lock" not in refusal:
                problems.append("the refusal is not the locked-snapshot drift refusal: %r" % refusal[:240])
            if "nothing was reserved and nothing was written" not in refusal:
                problems.append("the refusal does not state that nothing was reserved or written: %r"
                                % refusal[:240])
        if cpg.charter_digest(cpg.load_charter(world["charter_path"])) == world["grant"]["charter_digest"]:
            problems.append("the on-disk charter still digests to the grant's binding — the swap never took")
        if os.path.exists(mirror_ledger(world)):
            problems.append("the locked-snapshot refusal touched the exercise ledger — zero events required")
        if os.path.exists(mirror_witness(world)):
            problems.append("the locked-snapshot refusal wrote a boundary witness")
        if os.path.exists(world["target"]):
            problems.append("the locked-snapshot refusal created the target root")
        if os.path.exists(lock_path):
            problems.append("the refused run left its lock behind")
        NOTES["CP16"] = ("in-process mirror run: charter swapped on disk after the first read; the locked "
                         "snapshot re-read it fresh and refused (CHARTER DRIFT under the lock) with 0 "
                         "ledger events, no witness, no target, lock released (%d charter reads)"
                         % state["calls"])
        return problems
    return with_world(body)


# =====================================================================================================
# CP17 — the FULL confirmation match: a single differing field is a different human act, named exactly
# =====================================================================================================
@case("CP17", "a request differing from the grant's charter_confirmation in only source, or only scope, refuses by name")
def cp17():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp17-confirmation")

        # (a) ONLY `source` differs — still a runtime-valid source value, so only the grant match can
        #     refuse it, and it must name exactly the differing field
        source_req = copy.deepcopy(world["request"])
        source_req["charter_confirmation"]["source"] = "explicit_decision_file"
        _write_yaml(source_req, os.path.join(world["input_root"], "request_source.yml"))
        proc = produce_cli(world, "request_source.yml", extra=["--json"])
        payload = _json_payload(proc)
        error = str((payload or {}).get("error") or "")
        if proc.returncode != 2 or payload is None:
            problems.append("a source-only confirmation mismatch did not refuse as exit-2 JSON: %d %r"
                            % (proc.returncode, (proc.stdout or proc.stderr)[:200]))
        else:
            if "charter_confirmation.source" not in error:
                problems.append("the source-only refusal does not name charter_confirmation.source: %r"
                                % error[:240])
            if "charter_confirmation.scope" in error:
                problems.append("the source-only refusal also names scope — the match lost field precision")
        if os.path.exists(world["target"]) or os.path.exists(mirror_ledger(world)):
            problems.append("the source-only refusal wrote a target or ledger byte")

        # (b) ONLY `scope` differs
        scope_req = copy.deepcopy(world["request"])
        scope_req["charter_confirmation"]["scope"] = "a different confirmation scope the grant never carried"
        _write_yaml(scope_req, os.path.join(world["input_root"], "request_scope.yml"))
        proc = produce_cli(world, "request_scope.yml", extra=["--json"])
        payload = _json_payload(proc)
        error = str((payload or {}).get("error") or "")
        if proc.returncode != 2 or payload is None:
            problems.append("a scope-only confirmation mismatch did not refuse as exit-2 JSON: %d %r"
                            % (proc.returncode, (proc.stdout or proc.stderr)[:200]))
        else:
            if "charter_confirmation.scope" not in error:
                problems.append("the scope-only refusal does not name charter_confirmation.scope: %r"
                                % error[:240])
            if "charter_confirmation.source" in error:
                problems.append("the scope-only refusal also names source — the match lost field precision")
        if os.path.exists(world["target"]) or os.path.exists(mirror_ledger(world)):
            problems.append("the scope-only refusal wrote a target or ledger byte")
        NOTES["CP17"] = ("source-only and scope-only confirmation mismatches each refused naming exactly "
                         "their own field; 0 target bytes, 0 ledger events")
        return problems
    return with_world(body)


# =====================================================================================================
# CP18 — no root-A/root-B replay through the supported seam: the parameter does not exist, the flag
# does not exist, and a deleted target does not resurrect a spent grant
# =====================================================================================================
@case("CP18", "produce() and the CLI expose no root/ledger_root; a deleted target does not resurrect the spent grant")
def cp18():
    problems = []
    # (a) the seam's signature: no root, no ledger_root, anywhere
    params = set(inspect.signature(prod.produce).parameters)
    for forbidden in ("root", "ledger_root"):
        if forbidden in params:
            problems.append("produce() exposes a %r parameter — the alternate-state-root replay path is "
                            "back" % forbidden)
    if not {"request_path", "input_root", "grant_path", "dry_run", "when"} <= params:
        problems.append("produce()'s signature is not the documented seam: %s" % sorted(params))

    # (b) the CLI parser: no such flag on the produce subcommand
    ap = authoring_cli.parser()
    sub = next(a for a in ap._actions if isinstance(a, argparse._SubParsersAction))
    produce_parser = sub.choices["produce"]
    option_strings = {s for action in produce_parser._actions for s in action.option_strings}
    for forbidden in ("--root", "--ledger-root", "--ledger_root"):
        if forbidden in option_strings:
            problems.append("the CLI produce subcommand exposes %s" % forbidden)
    for required in ("--request", "--input-root", "--grant", "--dry-run", "--json"):
        if required not in option_strings:
            problems.append("the CLI produce subcommand lost its documented %s flag" % required)

    # (c) functionally: the shared grant is exercised; DELETE its staged target; re-invoke produce with
    #     the same grant. The spend record lives at the canonical root, so the cleaned target must not
    #     resurrect the grant — refused as spent, and nothing is re-staged.
    rt = roundtrip_world()
    world, target = rt["world"], rt["world"]["target"]
    ledger_file = mirror_ledger(world)
    if not os.path.isdir(target):
        problems.append("the shared round-trip target is already gone; nothing to delete")
        return problems
    _force_writable(target)
    shutil.rmtree(target)
    if os.path.exists(target):
        problems.append("the staged target could not be deleted; the replay premise did not hold")
        return problems
    ledger_before = io.open(ledger_file, "rb").read()
    replay = copy.deepcopy(world["request"])
    replay["request_id"] = "cp-aw2-production-run-replay"
    _write_yaml(replay, os.path.join(world["input_root"], "request_replay.yml"))
    proc = produce_cli(world, "request_replay.yml", extra=["--json"])
    payload = _json_payload(proc)
    if proc.returncode != 2 or payload is None or payload.get("refused") is not True:
        problems.append("the replay after target deletion was not refused as exit-2 JSON: %d %r"
                        % (proc.returncode, (proc.stdout or proc.stderr)[:200]))
    elif "already exercised_successfully" not in str(payload.get("error") or ""):
        problems.append("the replay refusal does not name the spent state: %r"
                        % str(payload.get("error") or "")[:240])
    if os.path.exists(target):
        problems.append("the refused replay re-created the deleted target — a second use on one approval")
    if io.open(ledger_file, "rb").read() != ledger_before:
        problems.append("the refused replay changed the canonical ledger")
    NOTES["CP18"] = ("produce() signature and CLI parser expose no root/ledger_root; with the staged "
                     "target deleted, the same grant re-invoked was refused as spent from the canonical "
                     "state root and the ledger is byte-identical")
    return problems


# =====================================================================================================
# CP19 — two DISTINCT grants concurrently exercising the per-grant witness path
# =====================================================================================================
@case("CP19", "two distinct grants exercised concurrently keep separate witnesses with exactly their own rows")
def cp19():
    def body(work):
        problems = []
        alpha = grant_world(work, "cpg-cp19-alpha", name="grant_alpha.yml")
        beta = grant_world(work, "cpg-cp19-beta", name="grant_beta.yml")
        barrier = threading.Barrier(2)
        errors = {}

        def drive(world, run_id):
            grant = world["grant"]
            try:
                with cpg.grant_lock(grant, work):
                    barrier.wait(60)   # both locks held before either reserves
                    cpg.reserve(grant, run_id, grant["_source_digest"], grant["target_root"], root=work)
                    barrier.wait(60)   # both reserved before either crosses the boundary
                    cpg.write_boundary(grant, run_id, root=work)
                    barrier.wait(60)   # both boundary witnesses written before either settles
                    cpg.settle(grant, run_id, cpg.E_SUCCEEDED, root=work,
                               detail="concurrent synthetic exercise")
            except Exception as e:                                    # noqa: BLE001
                errors[grant["grant_id"]] = "%s: %s" % (type(e).__name__, e)
                with contextlib.suppress(Exception):
                    barrier.abort()

        threads = [threading.Thread(target=drive, args=(alpha, "run-alpha")),
                   threading.Thread(target=drive, args=(beta, "run-beta"))]
        for t in threads:
            t.start()
        for t in threads:
            t.join(120)
        if any(t.is_alive() for t in threads):
            return ["a concurrent exercise thread did not finish"]
        for gid, message in sorted(errors.items()):
            problems.append("grant %s raised during the concurrent exercise: %s" % (gid, message))
        wit_a, wit_b = cpg._witness_path(alpha["grant"], work), cpg._witness_path(beta["grant"], work)
        if os.path.normcase(wit_a) == os.path.normcase(wit_b):
            problems.append("the two grants share one witness file — the per-grant split is gone")
        for world, run_id in ((alpha, "run-alpha"), (beta, "run-beta")):
            gid = world["grant"]["grant_id"]
            state = cpg.exercise_state(world["grant"], work)
            if state["state"] != cpg.EXERCISED_SUCCESSFULLY:
                problems.append("%s settled %r, not exercised_successfully" % (gid, state["state"]))
            names = [e.get("event") for e in state["events"]]
            if names != [cpg.E_RESERVED, cpg.E_WRITE_STARTED, cpg.E_SUCCEEDED]:
                problems.append("%s's ledger lost or reordered events: %s" % (gid, names))
            _path, record = cpg.load_ledger(world["grant"], work)
            findings = cpg.verify_ledger(record, world["grant"])
            if findings:
                problems.append("%s's ledger no longer verifies after the concurrent run: %s"
                                % (gid, findings[:1]))
            witness_path = cpg._witness_path(world["grant"], work)
            if not os.path.isfile(witness_path):
                problems.append("%s has no per-grant boundary witness" % gid)
                continue
            rows = (_load_yaml(witness_path) or {}).get("rows") or []
            own = [r for r in rows if isinstance(r, dict) and r.get("grant_id") == gid]
            foreign = [r for r in rows if isinstance(r, dict) and r.get("grant_id") != gid]
            if len(own) != 1 or own[0].get("run_id") != run_id:
                problems.append("%s's witness does not carry exactly its own crossing: %s" % (gid, rows))
            if foreign:
                problems.append("%s's witness carries another grant's row — cross-contamination: %s"
                                % (gid, foreign[:2]))
        NOTES["CP19"] = ("two threads, barrier-interleaved reserve/boundary/settle for two grants under "
                         "one root: both settled, both ledgers verify, each witness holds exactly its own "
                         "single row")
        return problems
    return with_world(body)


# =====================================================================================================
# CP20 — deleting EITHER grant's individual ledger (witness surviving) fails closed, independently
# =====================================================================================================
@case("CP20", "deleting either exercised grant's ledger reads INDETERMINATE and not runnable, without touching the other")
def cp20():
    def body(work):
        problems = []
        alpha = grant_world(work, "cpg-cp20-alpha", name="grant_alpha.yml")
        beta = grant_world(work, "cpg-cp20-beta", name="grant_beta.yml")
        _exercise_loader(alpha["grant"], work, "run-alpha")
        _exercise_loader(beta["grant"], work, "run-beta")
        for world in (alpha, beta):
            if cpg.exercise_state(world["grant"], work)["state"] != cpg.EXERCISED_SUCCESSFULLY:
                return ["the exercised precondition did not settle for %s" % world["grant"]["grant_id"]]

        # (a) delete ALPHA's individual ledger: alpha fails closed, beta is untouched
        os.remove(cpg.ledger_path(alpha["grant"], work))
        state_a = cpg.exercise_state(alpha["grant"], work)
        if state_a["state"] != cpg.INDETERMINATE:
            problems.append("alpha with a deleted ledger reads %r, not indeterminate" % state_a["state"])
        if "boundary witness" not in str(state_a.get("note") or ""):
            problems.append("alpha's indeterminate note does not name the boundary witness")
        verdict_a = cpg.runnable_verdict(alpha["grant"], ledger_root=work)
        if verdict_a["runnable"]:
            problems.append("alpha was handed out again over its deleted ledger")
        elif not any("indeterminate" in str(r) for r in verdict_a["reasons"]):
            problems.append("alpha's refusal does not name the indeterminate state: %s"
                            % verdict_a["reasons"][:2])
        state_b = cpg.exercise_state(beta["grant"], work)
        if state_b["state"] != cpg.EXERCISED_SUCCESSFULLY:
            problems.append("deleting alpha's ledger disturbed beta's state: %r" % state_b["state"])
        if not os.path.isfile(cpg.ledger_path(beta["grant"], work)):
            problems.append("deleting alpha's ledger removed beta's ledger")
        if not os.path.isfile(cpg._witness_path(alpha["grant"], work)):
            problems.append("alpha's witness did not survive its ledger's deletion")

        # (b) delete BETA's individual ledger: beta now fails closed the same way, independently
        os.remove(cpg.ledger_path(beta["grant"], work))
        state_b = cpg.exercise_state(beta["grant"], work)
        if state_b["state"] != cpg.INDETERMINATE:
            problems.append("beta with a deleted ledger reads %r, not indeterminate" % state_b["state"])
        verdict_b = cpg.runnable_verdict(beta["grant"], ledger_root=work)
        if verdict_b["runnable"]:
            problems.append("beta was handed out again over its deleted ledger")
        for world in (alpha, beta):
            witness_path = cpg._witness_path(world["grant"], work)
            rows = (_load_yaml(witness_path) or {}).get("rows") or []
            gid = world["grant"]["grant_id"]
            if [r.get("grant_id") for r in rows if isinstance(r, dict)] != [gid]:
                problems.append("%s's witness rows changed under the deletions: %s" % (gid, rows))
        NOTES["CP20"] = ("alpha's and beta's individual ledger deletions each read INDETERMINATE / not "
                         "runnable via their own surviving witnesses, without disturbing the other grant")
        return problems
    return with_world(body)


# =====================================================================================================
# CP21 — revision strictness: every contract field is load-bearing, and only unambiguous, pre-issuance
# revisions bind
# =====================================================================================================
REVISION_REQUIRED_FIELDS = ("revision_id", "revised_by", "revised_on", "rationale",
                            "base_charter_ref", "base_charter_digest",
                            "effective_charter_ref", "effective_charter_digest", "confirmation")


@case("CP21", "each omitted revision field refuses by name; post-issuance and ambiguous dates refuse; the valid revision matches")
def cp21():
    def body(work):
        problems = []
        base_path = make_charter(work, "cp21-base.charter.yml",
                                 course_intent="An earlier confirmed intent, superseded by revision.")
        effective_path = make_charter(work, "cp21-effective.charter.yml")
        base_digest = cpg.charter_digest(cpg.load_charter(base_path))
        effective_digest = cpg.charter_digest(cpg.load_charter(effective_path))
        valid = _revision_record(base_path, base_digest, effective_path, effective_digest)

        def grant_over(revision_path, grant_id):
            grant = make_grant(effective_path, os.path.join(work, "out", grant_id), grant_id)
            grant["charter_revision_ref"] = revision_path.replace("\\", "/")
            return grant

        # the valid revision is the control: it matches, so every refusal below is the omission's own
        control_path = _write_yaml(copy.deepcopy(valid), os.path.join(work, "rev", "valid.yml"))
        control_problems = cpg.match_problems(grant_over(control_path, "cpg-cp21-valid"))
        if control_problems:
            problems.append("the fully populated revision does not match, so the omissions below prove "
                            "nothing: %s" % control_problems[:2])

        # (a) omit EXACTLY one required field at a time; the refusal must name it
        for index, field in enumerate(REVISION_REQUIRED_FIELDS):
            partial = copy.deepcopy(valid)
            del partial[field]
            partial_path = _write_yaml(partial, os.path.join(work, "rev", "omit_%s.yml" % field))
            findings = cpg.match_problems(grant_over(partial_path, "cpg-cp21-omit-%02d" % index))
            if not findings:
                problems.append("a revision omitting %s was accepted" % field)
            elif not any(field in str(p) for p in findings):
                problems.append("the refusal for an omitted %s does not name it: %s" % (field, findings[:2]))

        # (b) a revision dated AFTER the grant's issuance is a post-grant override wearing a lineage record
        late = copy.deepcopy(valid)
        late["revised_on"] = "2026-08-05"  # the synthetic grant is issued_on 2026-08-04
        late_path = _write_yaml(late, os.path.join(work, "rev", "late.yml"))
        findings = cpg.match_problems(grant_over(late_path, "cpg-cp21-late"))
        if not any("AFTER the grant's issuance" in str(p) for p in findings):
            problems.append("a revision dated after grant issuance was not refused by name: %s" % findings[:2])

        # (c) an ambiguous date on an authorization lineage is refused, never guessed at
        ambiguous = copy.deepcopy(valid)
        ambiguous["revised_on"] = "08/04/2026"
        ambiguous_path = _write_yaml(ambiguous, os.path.join(work, "rev", "ambiguous.yml"))
        findings = cpg.match_problems(grant_over(ambiguous_path, "cpg-cp21-ambiguous"))
        if not any("not an unambiguous timestamp" in str(p) for p in findings):
            problems.append("an ambiguous revised_on (08/04/2026) was not refused by name: %s" % findings[:2])
        NOTES["CP21"] = ("%d single-field omissions each refused naming their field; post-issuance date "
                         "and ambiguous date refused; the fully populated revision matches (CP08 runs it)"
                         % len(REVISION_REQUIRED_FIELDS))
        return problems
    return with_world(body)


# =====================================================================================================
# CP22 — corrupt canonical state is a CONTROLLED refusal at the seam: exit 2, the JSON refusal shape,
# no traceback, no target, no new ledger event
# =====================================================================================================
@case("CP22", "a corrupted ledger and a corrupted witness each refuse via the mirror CLI as controlled exit-2 JSON")
def cp22():
    def body(work):
        problems = []
        mirror = mirror_root()

        # (a) a hand-edited ledger event under the canonical root
        world = production_world(work, grant_id="cpg-cp22-ledger")
        grant = world["grant"]
        cpg.reserve(grant, "run-corrupt", grant["_source_digest"], grant["target_root"], root=mirror)
        ledger_file = cpg.ledger_path(grant, mirror)
        record = _load_yaml(ledger_file)
        record["events"][0]["target_root"] = "somewhere/the/hand/edit/points"
        _write_yaml(record, ledger_file)
        ledger_before = io.open(ledger_file, "rb").read()
        proc = produce_cli(world, extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2:
            problems.append("the corrupted ledger exited %d, not 2" % proc.returncode)
        if payload is None or payload.get("refused") is not True:
            problems.append("the corrupted ledger did not print the JSON refusal shape: %r"
                            % (proc.stdout or proc.stderr)[:200])
        elif "does not verify" not in str(payload.get("error") or ""):
            problems.append("the corrupted-ledger refusal does not say the history does not verify: %r"
                            % str(payload.get("error") or "")[:240])
        if "Traceback" in (proc.stdout + proc.stderr):
            problems.append("the corrupted ledger leaked a Python traceback")
        if os.path.exists(world["target"]):
            problems.append("the corrupted-ledger refusal created the target root")
        if io.open(ledger_file, "rb").read() != ledger_before:
            problems.append("the refusal appended to the corrupted ledger — it must not be extended")

        # (b) a torn witness file under the canonical root, for a fresh grant with no ledger at all
        fresh = production_world(work, grant_id="cpg-cp22-witness")
        witness_path = mirror_witness(fresh)
        os.makedirs(os.path.dirname(witness_path), exist_ok=True)
        with io.open(witness_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("schema_type: [unclosed\n")
        proc = produce_cli(fresh, extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2:
            problems.append("the corrupted witness exited %d, not 2" % proc.returncode)
        if payload is None or payload.get("refused") is not True:
            problems.append("the corrupted witness did not print the JSON refusal shape: %r"
                            % (proc.stdout or proc.stderr)[:200])
        elif "indeterminate" not in str(payload.get("error") or ""):
            problems.append("the corrupted-witness refusal does not name the indeterminate state: %r"
                            % str(payload.get("error") or "")[:240])
        if "Traceback" in (proc.stdout + proc.stderr):
            problems.append("the corrupted witness leaked a Python traceback")
        if os.path.exists(fresh["target"]):
            problems.append("the corrupted-witness refusal created the target root")
        if os.path.exists(mirror_ledger(fresh)):
            problems.append("the corrupted-witness refusal created a ledger event")
        NOTES["CP22"] = ("hand-edited ledger and torn witness each refused as {'refused': true} exit 2, "
                         "no traceback, no target, no new ledger event")
        return problems
    return with_world(body)


# =====================================================================================================
# CP23 — GRANT DRIFT under the lock: a grant revoked between preflight and the locked final snapshot
# refuses before any reservation or write (in-process, the MIRROR's modules, instrumented cpg.load)
# =====================================================================================================
@case("CP23", "a grant revoked between preflight and the locked snapshot refuses as GRANT DRIFT, spending nothing")
def cp23():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp23-revoked")
        lock_path = mirror_ledger(world) + cpg.LOCK_SUFFIX
        grant_norm = os.path.normcase(os.path.abspath(world["grant_path"]))
        pristine_digest = world["grant"]["_source_digest"]
        with mirror_modules("_course_production", "course_production_grant",
                            "_authoring_runtime") as (prod_m, cpg_m, art_m):
            original_load = cpg_m.load
            state = {"pristine": None, "calls": 0, "swapped": False, "locked_reads": 0}

            def wrapped(path):
                # Only the grant under test is instrumented; anything else passes straight through.
                if os.path.normcase(os.path.abspath(path)) != grant_norm:
                    return original_load(path)
                state["calls"] += 1
                if os.path.exists(lock_path):
                    # The locked re-read: a genuine fresh read of what is on disk NOW.
                    state["locked_reads"] += 1
                    return original_load(path)
                if state["pristine"] is None:
                    # The FIRST successful load returns the true pristine record AND rewrites the
                    # on-disk grant to revoked — the human withdrawing the approval mid-flight. Later
                    # PRE-LOCK loads see the cached pristine record, which places the revocation
                    # exactly between preflight and the locked final authorization snapshot.
                    state["pristine"] = original_load(path)
                    mutated = _load_yaml(world["grant_path"])
                    mutated["revoked"] = True
                    mutated["revocation"] = {
                        "revoked_by": HUMAN, "revoked_on": "2026-08-05",
                        "reason": "the human withdrew the approval while a run was in flight"}
                    _write_yaml(mutated, world["grant_path"])
                    state["swapped"] = True
                return copy.deepcopy(state["pristine"])

            cpg_m.load = wrapped
            try:
                refusal = None
                try:
                    prod_m.produce("request.yml", world["input_root"], world["grant_path"])
                except art_m.AuthoringRuntimeError as e:
                    refusal = str(e)
                except Exception as e:                                # noqa: BLE001
                    problems.append("the revocation swap raised an uncontrolled %s: %s"
                                    % (type(e).__name__, e))
            finally:
                cpg_m.load = original_load
        if not state["swapped"]:
            problems.append("the instrumented load never rewrote the on-disk grant, so the case proved "
                            "nothing")
        if state["locked_reads"] < 1:
            problems.append("no fresh grant read happened under the lock (calls=%d)" % state["calls"])
        if refusal is None and not problems:
            problems.append("a grant revoked between preflight and the locked snapshot did NOT refuse")
        elif refusal is not None:
            if "GRANT DRIFT under the lock" not in refusal:
                problems.append("the refusal is not the locked-snapshot grant-drift refusal: %r"
                                % refusal[:240])
            if "Nothing was reserved and nothing was written" not in refusal:
                problems.append("the refusal does not state that nothing was reserved or written: %r"
                                % refusal[:240])
        on_disk = _load_yaml(world["grant_path"]) or {}
        if on_disk.get("revoked") is not True:
            problems.append("the on-disk grant does not carry the revocation — the swap never took")
        if adg.file_digest(world["grant_path"]) == pristine_digest:
            problems.append("the on-disk grant still hashes to the pristine bytes — the swap never took")
        if os.path.exists(mirror_ledger(world)):
            problems.append("the grant-drift refusal touched the exercise ledger — zero events required")
        if os.path.exists(mirror_witness(world)):
            problems.append("the grant-drift refusal wrote a boundary witness")
        if os.path.exists(world["target"]):
            problems.append("the grant-drift refusal created the target root")
        if os.path.exists(lock_path):
            problems.append("the refused run left its lock behind")
        NOTES["CP23"] = ("in-process mirror run: grant rewritten to revoked:true after the first load; "
                         "the locked re-read caught the raw-digest drift and refused (GRANT DRIFT under "
                         "the lock) with 0 ledger events, no witness, no target, lock released (%d grant "
                         "reads)" % state["calls"])
        return problems
    return with_world(body)


# =====================================================================================================
# CP24 — a PARSE-BROKEN ledger at preflight: reported, refused, and left byte-for-byte intact
# =====================================================================================================
@case("CP24", "a syntactically malformed ledger refuses via the mirror CLI as controlled exit-2 JSON, bytes intact")
def cp24():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp24-malformed-ledger")
        ledger_file = mirror_ledger(world)
        os.makedirs(os.path.dirname(ledger_file), exist_ok=True)
        with io.open(ledger_file, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("events: [ {unclosed\n")
        before = hashlib.sha256(io.open(ledger_file, "rb").read()).hexdigest()
        proc = produce_cli(world, extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2:
            problems.append("the malformed ledger exited %d, not 2" % proc.returncode)
        if payload is None or payload.get("refused") is not True:
            problems.append("the malformed ledger did not print the JSON refusal shape: %r"
                            % (proc.stdout or proc.stderr)[:200])
        elif "not parseable YAML" not in str(payload.get("error") or ""):
            problems.append("the refusal does not report the unparseable ledger: %r"
                            % str(payload.get("error") or "")[:240])
        if "Traceback" in (proc.stdout + proc.stderr):
            problems.append("the malformed ledger leaked a Python traceback")
        if os.path.exists(world["target"]):
            problems.append("the malformed-ledger refusal created the target root")
        after = hashlib.sha256(io.open(ledger_file, "rb").read()).hexdigest()
        if after != before:
            problems.append("the corrupt ledger bytes were changed (sha256 %s -> %s) — corrupted "
                            "evidence must be reported and left exactly as found" % (before[:12], after[:12]))
        NOTES["CP24"] = ("a parse-broken ledger refused as {'refused': true} exit 2, no traceback, no "
                         "target, corrupt bytes sha256-identical before/after")
        return problems
    return with_world(body)


# =====================================================================================================
# CP25 — a PARSE-BROKEN per-grant witness at preflight: the same controlled refusal, bytes intact
# =====================================================================================================
@case("CP25", "a syntactically malformed witness refuses via the mirror CLI as controlled exit-2 JSON, bytes intact")
def cp25():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp25-malformed-witness")
        witness_path = mirror_witness(world)
        os.makedirs(os.path.dirname(witness_path), exist_ok=True)
        with io.open(witness_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("rows: [ {unclosed\n")
        before = hashlib.sha256(io.open(witness_path, "rb").read()).hexdigest()
        proc = produce_cli(world, extra=["--json"])
        payload = _json_payload(proc)
        if proc.returncode != 2:
            problems.append("the malformed witness exited %d, not 2" % proc.returncode)
        if payload is None or payload.get("refused") is not True:
            problems.append("the malformed witness did not print the JSON refusal shape: %r"
                            % (proc.stdout or proc.stderr)[:200])
        elif "indeterminate" not in str(payload.get("error") or ""):
            problems.append("the refusal does not name the indeterminate state: %r"
                            % str(payload.get("error") or "")[:240])
        if "Traceback" in (proc.stdout + proc.stderr):
            problems.append("the malformed witness leaked a Python traceback")
        if os.path.exists(world["target"]):
            problems.append("the malformed-witness refusal created the target root")
        if os.path.exists(mirror_ledger(world)):
            problems.append("the malformed-witness refusal created a ledger event")
        after = hashlib.sha256(io.open(witness_path, "rb").read()).hexdigest()
        if after != before:
            problems.append("the corrupt witness bytes were changed (sha256 %s -> %s)"
                            % (before[:12], after[:12]))
        NOTES["CP25"] = ("a parse-broken witness refused as {'refused': true} exit 2, no traceback, no "
                         "target, no ledger event, corrupt bytes sha256-identical before/after")
        return problems
    return with_world(body)


# =====================================================================================================
# CP26 — corruption INSIDE the lifecycle seam: the ledger breaks after the locked reserve and before
# write_boundary, and the executor surfaces the controlled STOP AND FLAG refusal, never a traceback
# =====================================================================================================
@case("CP26", "a ledger corrupted between reserve and the boundary surfaces STOP AND FLAG, never a YAMLError")
def cp26():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp26-seam")
        with mirror_modules("_course_production", "course_production_grant",
                            "_authoring_runtime") as (prod_m, cpg_m, art_m):
            original_boundary = cpg_m.write_boundary
            state = {"corrupted": False, "corrupt_sha": None, "ledger": None}

            def wrapped(grant, run_id, root=None, when=None, detail=None):
                # The seam corruption: garbage appended to the ledger AFTER the locked verdict and
                # reserve succeeded, BEFORE the boundary event is appended — then call straight through.
                ledger_file = cpg_m.ledger_path(grant, root)
                with io.open(ledger_file, "a", encoding="utf-8", newline="\n") as fh:
                    fh.write("\n{unclosed: [garbage appended after the reserve event\n")
                state["ledger"] = ledger_file
                state["corrupt_sha"] = hashlib.sha256(io.open(ledger_file, "rb").read()).hexdigest()
                state["corrupted"] = True
                return original_boundary(grant, run_id, root=root, when=when, detail=detail)

            cpg_m.write_boundary = wrapped
            try:
                refusal = None
                uncontrolled = None
                try:
                    prod_m.produce("request.yml", world["input_root"], world["grant_path"])
                except art_m.AuthoringRuntimeError as e:
                    refusal = str(e)
                except Exception as e:                                # noqa: BLE001
                    uncontrolled = "%s: %s" % (type(e).__name__, e)
            finally:
                cpg_m.write_boundary = original_boundary
        if not state["corrupted"]:
            problems.append("write_boundary was never reached, so the seam corruption proved nothing")
        if uncontrolled is not None:
            problems.append("the mid-lifecycle corruption surfaced as an uncontrolled exception, not the "
                            "AuthoringRuntimeError refusal: %s" % uncontrolled[:240])
        elif refusal is None:
            problems.append("a ledger corrupted between reserve and the boundary did NOT refuse")
        else:
            if "STOP AND FLAG" not in refusal:
                problems.append("the refusal is not the STOP AND FLAG boundary refusal: %r" % refusal[:240])
            if "not parseable YAML" not in refusal:
                problems.append("the refusal does not report the unparseable ledger it hit: %r"
                                % refusal[:240])
        if state["ledger"]:
            after = hashlib.sha256(io.open(state["ledger"], "rb").read()).hexdigest()
            if after != state["corrupt_sha"]:
                problems.append("the corrupt ledger bytes were changed after the refusal — never "
                                "repaired, extended, or overwritten")
            if os.path.exists(state["ledger"] + ".tmp"):
                problems.append("the refused append left a stray ledger temporary behind")
        if os.path.exists(world["target"]):
            problems.append("the seam-corruption refusal created the target root")
        if os.path.exists(mirror_ledger(world) + cpg.LOCK_SUFFIX):
            problems.append("the refused run left its lock behind")
        NOTES["CP26"] = ("garbage appended to the ledger after reserve, before the boundary: the "
                         "controlled STOP AND FLAG refusal fired (no YAMLError traceback), corrupt bytes "
                         "sha256-identical, no target, lock released")
        return problems
    return with_world(body)


# =====================================================================================================
# CP27 — revision chronology is EXACT: precedence must be PROVEN, never presumed
# =====================================================================================================
@case("CP27", "equal timestamps and same-day date-only revisions refuse; strictly earlier proves and passes")
def cp27():
    def body(work):
        problems = []
        base_path = make_charter(work, "cp27-base.charter.yml",
                                 course_intent="An earlier confirmed intent, superseded by revision.")
        effective_path = make_charter(work, "cp27-effective.charter.yml")
        base_digest = cpg.charter_digest(cpg.load_charter(base_path))
        effective_digest = cpg.charter_digest(cpg.load_charter(effective_path))

        def chronology(revised_on, issued_on, gid):
            revision = _revision_record(base_path, base_digest, effective_path, effective_digest)
            revision["revised_on"] = revised_on
            revision_path = _write_yaml(revision, os.path.join(work, "rev", "%s.yml" % gid))
            grant = make_grant(effective_path, os.path.join(work, "out", gid), gid)
            grant["issued_on"] = issued_on
            grant["charter_revision_ref"] = revision_path.replace("\\", "/")
            return cpg.match_problems(grant)

        # (a) equal full timestamps prove nothing about order: refuse
        findings = chronology("2026-08-04T10:00:00", "2026-08-04T10:00:00", "cpg-cp27-equal")
        if not any("does not strictly precede" in str(p) for p in findings):
            problems.append("equal full timestamps were not refused as non-strict precedence: %s"
                            % findings[:2])

        # (b) a same-day DATE-ONLY pair is an unprovable order: refuse, by name
        findings = chronology("2026-08-04", "2026-08-04", "cpg-cp27-sameday")
        if not any("cannot be PROVEN to precede" in str(p) for p in findings):
            problems.append("a same-day date-only pair was not refused as unprovable: %s" % findings[:2])
        elif not any("unprovable order" in str(p) for p in findings):
            problems.append("the same-day refusal does not name the unprovable order: %s" % findings[:2])

        # (c) mixed precision on the same day is still unprovable: refuse
        findings = chronology("2026-08-04T09:00:00", "2026-08-04", "cpg-cp27-mixed")
        if not any("cannot be PROVEN to precede" in str(p) for p in findings):
            problems.append("a same-day mixed-precision pair was not refused as unprovable: %s"
                            % findings[:2])

        # (d) a later timestamp on the same day is not precedence: refuse
        findings = chronology("2026-08-04T10:00:01", "2026-08-04T10:00:00", "cpg-cp27-later")
        if not any("does not strictly precede" in str(p) for p in findings):
            problems.append("a later same-day timestamp was not refused: %s" % findings[:2])

        # (e) a STRICTLY earlier calendar day proves precedence at any precision: the valid control
        findings = chronology("2026-08-03", "2026-08-04", "cpg-cp27-earlier")
        if findings:
            problems.append("a strictly-earlier-day date-only revision does not match: %s" % findings[:2])

        # (f) same day, both full timestamps, revised STRICTLY earlier: proven, passes
        findings = chronology("2026-08-04T09:59:59", "2026-08-04T10:00:00", "cpg-cp27-provable")
        if findings:
            problems.append("a strictly earlier same-day full-timestamp revision does not match: %s"
                            % findings[:2])
        NOTES["CP27"] = ("equal timestamps, same-day date-only, mixed precision, and later-same-day all "
                         "refused by name; strictly earlier day and strictly earlier same-day timestamp "
                         "both match")
        return problems
    return with_world(body)


# =====================================================================================================
# CP28 — the SETTLEMENT seam: the ledger breaks after the locked reserve and the pre-boundary release
# settle (existing course root) meets it; the executor surfaces the controlled refusal, never a
# YAMLError, leaves the corrupt bytes and the pre-existing target exactly as found, and fails closed
# =====================================================================================================
@case("CP28", "a ledger corrupted between reserve and the release settle refuses controlled, bytes and rival target intact")
def cp28():
    def body(work):
        problems = []
        world = production_world(work, grant_id="cpg-cp28-settle-seam")
        with mirror_modules("_course_production", "course_production_grant",
                            "_authoring_runtime") as (prod_m, cpg_m, art_m):
            original_reserve = cpg_m.reserve
            state = {"corrupted": False, "corrupt_sha": None, "ledger": None}

            def wrapped(grant, run_id, digest, target, root=None, when=None):
                # Call straight through, THEN break the world: garbage appended to the ledger and the
                # authorized course root created by a rival — both after the locked reserve succeeded
                # and before the executor's own existing-root check, so the pre-boundary RELEASE settle
                # is the first ledger touch to meet the corruption.
                out = original_reserve(grant, run_id, digest, target, root=root, when=when)
                ledger_file = cpg_m.ledger_path(grant, root)
                with io.open(ledger_file, "a", encoding="utf-8", newline="\n") as fh:
                    fh.write("\n{unclosed: [garbage appended after the reserve event\n")
                state["ledger"] = ledger_file
                state["corrupt_sha"] = hashlib.sha256(io.open(ledger_file, "rb").read()).hexdigest()
                state["corrupted"] = True
                os.makedirs(world["target"])
                return out

            cpg_m.reserve = wrapped
            try:
                refusal = None
                uncontrolled = None
                try:
                    prod_m.produce("request.yml", world["input_root"], world["grant_path"])
                except art_m.AuthoringRuntimeError as e:
                    refusal = str(e)
                except Exception as e:                                # noqa: BLE001
                    uncontrolled = "%s: %s" % (type(e).__name__, e)
            finally:
                cpg_m.reserve = original_reserve
        if not state["corrupted"]:
            problems.append("reserve was never reached, so the settlement-seam corruption proved nothing")
        if uncontrolled is not None:
            problems.append("the settlement-seam corruption surfaced as an uncontrolled exception, not "
                            "the AuthoringRuntimeError refusal: %s" % uncontrolled[:240])
        elif refusal is None:
            problems.append("a ledger corrupted between reserve and the release settle did NOT refuse")
        else:
            if "refusing to overwrite an existing course root" not in refusal:
                problems.append("the refusal does not carry the existing-root refusal: %r" % refusal[:240])
            if "release event could not be recorded" not in refusal:
                problems.append("the refusal does not say the release could not be recorded: %r"
                                % refusal[:240])
            if "not parseable YAML" not in refusal:
                problems.append("the refusal does not report the unparseable ledger it hit: %r"
                                % refusal[:240])
            if "reservation stands unsettled" not in refusal:
                problems.append("the refusal does not state the fail-closed unsettled reservation: %r"
                                % refusal[:240])
        if state["ledger"]:
            after = hashlib.sha256(io.open(state["ledger"], "rb").read()).hexdigest()
            if after != state["corrupt_sha"]:
                problems.append("the corrupt ledger bytes were changed after the refusal — never "
                                "repaired, extended, or overwritten")
            if os.path.exists(state["ledger"] + ".tmp"):
                problems.append("the refused settle left a stray ledger temporary behind")
        if not os.path.isdir(world["target"]):
            problems.append("the pre-existing (rival) course root was deleted — a tree this invocation "
                            "did not create must be left exactly where it stands")
        elif os.listdir(world["target"]):
            problems.append("the refused run wrote into the pre-existing course root: %s"
                            % os.listdir(world["target"])[:5])
        if os.path.exists(mirror_witness(world)):
            problems.append("the settlement-seam refusal wrote a boundary witness")
        if os.path.exists(mirror_ledger(world) + cpg.LOCK_SUFFIX):
            problems.append("the refused run left its lock behind")
        NOTES["CP28"] = ("garbage appended to the ledger and a rival target created after reserve: the "
                         "release settle met the corruption and refused controlled (existing root + "
                         "unrecordable release + unparseable ledger + unsettled reservation), corrupt "
                         "bytes sha256-identical, rival tree untouched, no witness, lock released")
        return problems
    return with_world(body)


# =====================================================================================================
# the harness
# =====================================================================================================
TESTS = [cp01, cp02, cp03, cp04, cp05, cp06, cp07, cp08, cp09, cp10, cp11, cp12, cp13, cp14, cp15,
         cp16, cp17, cp18, cp19, cp20, cp21, cp22, cp23, cp24, cp25, cp26, cp27, cp28]


_tree_digest = vrt.tree_digest


def main(argv=None):
    started = time.time()
    before = _tree_digest(ROOT)
    try:
        for test in TESTS:
            test()
    finally:
        discard_roundtrip()
        discard_mirror()
    after = _tree_digest(ROOT)
    drift = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))

    print("validate_v3_course_production — AW-2 grant-bounded Course Production "
          "(one charter · one composition per family · one unit list · one staging root · one run)")
    failures = 0
    for row in RESULTS:
        if row["problems"]:
            failures += 1
            detail = " ".join(str(row["problems"][0]).split())[:300]
            print("%s %s: FAIL — %s" % (row["id"], row["name"], detail))
            for problem in row["problems"][1:]:
                print("        ERROR: %s" % " ".join(str(problem).split())[:300])
        else:
            print("%s %s: OK — %s" % (row["id"], row["name"], NOTES.get(row["id"], "clean")))
    for skipped in SKIPPED:                                           # pragma: no cover — kept empty by design
        print("  SKIPPED: %s" % skipped)
    if drift:
        failures += 1
        print("TREE tracked-tree integrity: FAIL — %d file(s) changed under the validator: %s"
              % (len(drift), drift[:5]))
    else:
        print("  tracked tree: %d file(s) hashed before/after; 0 difference(s); mirror built in %.1fs; "
              "%.1fs total" % (len(before), _MIRROR.get("seconds", 0.0), time.time() - started))
    print("RESULT: %d ERROR" % failures)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
