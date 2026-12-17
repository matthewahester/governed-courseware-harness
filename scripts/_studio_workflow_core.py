#!/usr/bin/env python3
"""curriculum-agent-v3 - the Studio Authoring Bridge's WORKFLOW CORE (candidate, 0.16.0, inactive).

WHAT THIS IS. The shared job discipline of the four workflows that 0.16.0 adds beside the Course Draft:
the Assessment Draft and the Assessment Program (scripts/_studio_assessment_bridge.py) and the Weekly
Instructor Guide and the Instructor Guide Program (scripts/_studio_guide_bridge.py). Each workflow is a
`Workflow` spec; this module gives every spec the same operations, in the same order the Course Draft
takes them: resolve the plan, bind the sources, record a decision a named human already made, reserve
one generation, stage the drafted content, produce (and, for one document, revise and render), and
report the job's status.

WHAT IT REUSES, AND WHAT IT DOES NOT CHANGE. The activation boundary, the strict request shapes, the
path confinement, the evidence digests, the scope and proposal identities, the permit check and the
reservation check are the engine's own functions in scripts/_studio_authoring_bridge.py, called here
and never copied. None of the Course Draft's sixteen operations, records or ledgers changes.

ONE LEDGER PER WORKFLOW. A workflow job lives under
`_state/studio_authoring_bridge/workflows/<workflow>/jobs/<jobId>.json`, apart from the Course Draft's
`_state/studio_authoring_bridge/jobs/`. A job id is held by exactly one ledger: an operation of one
workflow on a job id another workflow's ledger holds is refused `job_conflict`, both ways, before the
job's own record, any root or any kernel is touched.

THE KERNELS ARE CALLED, NEVER REIMPLEMENTED. Each step runs the kernel's own command-line entry
(scripts/assessment_production_cli.py or scripts/authoring_cli.py) with a fixed executable and an
argument list this module builds from screened fields. No request field becomes a flag, an executable
or a path outside the caller's declared roots. A toolchain the caller names arrives in the request on
stdin, never on a command line of this bridge; it reaches the kernel as the kernel's own documented
input: its `--tex-toolchain-root` argument, or the kernel process's PATH, the two environment names
scripts/_pdf_programs.py reads and, for a named Edge, the guide kernel's own CURRICULUM_AGENT_V3_EDGE.

NO MACHINE PATH, CONTENT OR STDERR ESCAPES. A response carries file names relative to the caller's
input root, digests, counts and bounded labels. The kernel's own refusal text is passed on with every
known root replaced by its name and every other absolute path replaced by `<path>`; stderr is never
read into a response.
"""
from __future__ import annotations

import contextlib
import io
import json
import locale
import os
import re
import shutil
import subprocess
import sys

import _studio_authoring_bridge as bridge
import _studio_authoring_state as jobstate
import _pdf_programs as pdf_programs

BridgeRefusal = bridge.BridgeRefusal

WORKFLOW_JOB_SCHEMA = "studio_authoring_bridge_workflow_job/v0.1"
WORKFLOW_STATE_PARTS = ("_state", "studio_authoring_bridge", "workflows")
COURSE_DRAFT_WORKFLOW = "course_draft"
# The four workflows 0.16.0 adds, in the order capabilities report them. The Course Draft is the fifth,
# first in that report, and keeps its own ledger.
WORKFLOW_NAMES = ("assessment_draft", "assessment_program", "weekly_instructor_guide", "instructor_guide_program")
# Two surfaces that never meet: an assessment job's destinations and a guide job's destinations may not
# overlap, in either direction (strict surface separation).
SURFACE_OF = {"assessment_draft": "assessment", "assessment_program": "assessment",
              "weekly_instructor_guide": "guide", "instructor_guide_program": "guide"}

# Mapping keys that name private material. Any of them, at any depth of a plan or of drafted content, is refused
# before the kernel is asked for anything, on both surfaces.
PRIVATE_MATERIAL_KEYS = frozenset({
    "private_sources", "private_reads", "private_content_access_grant", "private_assessment_access",
    "item_bank", "question_bank", "prior_assessment", "existing_bank", "answer_key", "answer_keys",
    "rubric", "rubrics", "scoring_guide", "scoring_rubric", "solutions", "solution_key", "secure_variant",
    "secure_variants",
})
# Path segments (of a bound source's relative path, its dots read as separators) no source may sit under.
PRIVATE_PATH_TOKENS = frozenset({
    "key", "keys", "answer-key", "answer-keys", "answer_key", "answer_keys", "answers", "rubric", "rubrics",
    "bank", "banks", "item-bank", "item_bank", "question-bank", "question_bank", "solution", "solutions",
    "secure", "private",
})

MAX_STAGED_DOCUMENT_BYTES = 512 * 1024
MAX_PROGRAM_ENTRIES = 64
MAX_KERNEL_REASON_CHARS = 800

# The operations every workflow takes, in order, with each one's deadline group (the contract's
# `workflows.<name>.operations[].deadline_seconds`). A program takes no revise and no render.
BASE_OPERATIONS = ("resolve_plan", "bind_sources", "record_decision", "reserve_generation", "stage_source",
                   "produce", "revise", "render", "job_status")
PROGRAM_OPERATIONS = ("resolve_plan", "bind_sources", "record_decision", "reserve_generation", "stage_source",
                      "produce", "job_status")
METADATA_OPERATIONS = frozenset({"bind_sources", "reserve_generation", "job_status"})

# Toolchain inputs, by request key: a FILE whose name (without .exe) is the named program, or a FOLDER.
TOOLCHAIN_FILES = {"pdftotextPath": "pdftotext", "pdfinfoPath": "pdfinfo", "pdffontsPath": "pdffonts",
                   "edgePath": "msedge"}
TOOLCHAIN_FOLDERS = {"texToolchainRoot": None, "xelatexFolder": "xelatex"}
TOOLCHAIN_PDFTOTEXT_ENV = pdf_programs.ENV_NAMES["pdftotext"]
TOOLCHAIN_PDFINFO_ENV = pdf_programs.ENV_NAMES["pdfinfo"]
# The Weekly Instructor Guide kernel's own name for a named Microsoft Edge, which it checks before its two fixed
# Edge locations and PATH (CURR-HARNESS-V1-AUDIT-FIX-001, decision D8). A named `toolchain.edgePath` reaches the
# kernel process under this name, and no kernel process this bridge starts carries it otherwise (toolchain_env).
TOOLCHAIN_EDGE_ENV = "CURRICULUM_AGENT_V3_EDGE"

_DRIVE_PATH_RX = re.compile(r"[A-Za-z]:[\\/][^\s\"'<>|,;]*")
_UNC_PATH_RX = re.compile(r"\\\\[^\s\"'<>|,;]+")
_POSIX_HOME_RX = re.compile(r"(?<![\w<])/(?:home|Users|tmp|var|private|mnt|opt|root)/[^\s\"'<>|,;]*")


# =====================================================================================================
# THE WORKFLOW SPEC
# =====================================================================================================
class Workflow(object):
    """One workflow: its name, its operation prefix, its kernel entry and its hooks.

    A sibling module subclasses this and overrides the hooks; every operation below calls them."""

    name = None
    prefix = None
    cli = None
    program = False
    steps = ("produce", "revise")
    approval_scope = None
    approval_grants = ()
    toolchain_keys = ()
    stage_runs_kernel = False
    # The plan's own ceiling keys, each of which must be exactly true, and the path segments no source may
    # sit under.
    ceiling_keys = ()
    path_tokens = frozenset()

    def private_path_tokens(self):
        return self.path_tokens

    def screen_ceiling(self, plan, where):
        require_ceiling(plan, self.ceiling_keys, where)

    # --- hooks a workflow overrides -----------------------------------------------------------------
    def plan_args(self, plan_file, input_root):                                # pragma: no cover
        raise NotImplementedError

    def plan_result(self, result, input_root):                                 # pragma: no cover
        raise NotImplementedError

    def approve_args(self, resolved_plan_file, input_root, decision):          # pragma: no cover
        raise NotImplementedError

    def approval_result(self, result, input_root):                             # pragma: no cover
        raise NotImplementedError

    def screen_request(self, plan, input_root, auth, root):                    # pragma: no cover
        raise NotImplementedError

    def destinations(self, plan):
        """The plan's declared write destinations: [(where, text)]; the target root comes first."""
        return [("the plan's target_root", str(plan.get("target_root") or ""))]

    def display(self, resolved):                                               # pragma: no cover
        raise NotImplementedError

    def stage_keys(self):                                                      # pragma: no cover
        raise NotImplementedError

    def stage(self, record, params, input_root, version, auth, root):          # pragma: no cover
        raise NotImplementedError

    def production_file_key(self):
        """The request key naming the staged file a production step reads, or None."""
        return None

    def toolchain_gate(self, record, toolchain, input_root):
        """Refuse, before anything is consumed, a toolchain the job's plan cannot use. Returns a label."""
        return None

    def production_args(self, step, record, entry, input_root, toolchain):     # pragma: no cover
        raise NotImplementedError

    def production_projection(self, step, record, result):                     # pragma: no cover
        raise NotImplementedError

    def render_args(self, record, input_root, toolchain):                      # pragma: no cover
        raise NotImplementedError

    def render_projection(self, record, result):                               # pragma: no cover
        raise NotImplementedError

    # --- derived ------------------------------------------------------------------------------------
    def operation_bases(self):
        return PROGRAM_OPERATIONS if self.program else BASE_OPERATIONS

    def operation_names(self):
        return tuple("%s_%s" % (self.prefix, base) for base in self.operation_bases())

    def deadline_of(self, base):
        if base in METADATA_OPERATIONS or (base == "stage_source" and not self.stage_runs_kernel):
            return bridge.METADATA_DEADLINE_SECONDS
        return bridge.KERNEL_DEADLINE_SECONDS

    def deadlines(self):
        return {"%s_%s" % (self.prefix, base): self.deadline_of(base) for base in self.operation_bases()}

    def handlers(self):
        table = {
            "resolve_plan": op_resolve_plan,
            "bind_sources": op_bind_sources,
            "record_decision": op_record_decision,
            "reserve_generation": op_reserve_generation,
            "stage_source": op_stage_source,
            "produce": lambda spec, request, auth, root: op_production(spec, request, auth, root, "produce"),
            "revise": lambda spec, request, auth, root: op_production(spec, request, auth, root, "revise"),
            "render": op_render,
            "job_status": op_job_status,
        }
        out = {}
        for base in self.operation_bases():
            handler = table[base]
            out["%s_%s" % (self.prefix, base)] = (lambda h: (lambda request, auth, root=None:
                                                             h(self, request, auth, root)))(handler)
        return out


# =====================================================================================================
# LEDGERS
# =====================================================================================================
def ledger_root(root=None):
    return os.path.join(root or bridge.ROOT, *WORKFLOW_STATE_PARTS)


def workflow_jobs_dir(workflow, root=None):
    return os.path.join(ledger_root(root), workflow, "jobs")


def workflow_job_path(workflow, job_id, root=None):
    return os.path.join(workflow_jobs_dir(workflow, root), "%s.json" % job_id)


def ledgers_holding(job_id, root=None):
    """Every workflow whose ledger holds a record for this job id, the Course Draft's included. The id is
    matched against the protocol's job-id shape first, so nothing else is ever joined onto a path."""
    if not isinstance(job_id, str) or not bridge.JOB_ID_RX.match(job_id):
        return []
    holders = []
    if os.path.isfile(bridge._job_path(job_id, root)):
        holders.append(COURSE_DRAFT_WORKFLOW)
    for name in WORKFLOW_NAMES:
        if os.path.isfile(workflow_job_path(name, job_id, root)):
            holders.append(name)
    return holders


def refuse_foreign_job(job_id, root, own):
    """A JOB ID BELONGS TO ONE WORKFLOW. Refused before the job's own record, any root or any kernel is read."""
    foreign = [name for name in ledgers_holding(job_id, root) if name != own]
    if foreign:
        raise BridgeRefusal(
            "job_conflict",
            "this job id belongs to another workflow's ledger; a job keeps the workflow it was created in, "
            "and one workflow's operations never read, continue or retarget another workflow's job",
            {"rule": "job_belongs_to_another_workflow", "jobWorkflow": foreign[0], "requestWorkflow": own})


def load_job(spec, job_id, course_id, root=None, auth=None):
    """Read ONE workflow job and prove its workflow, its course and its authorization kind."""
    refuse_foreign_job(job_id, root, spec.name)
    path = workflow_job_path(spec.name, job_id, root)
    if not os.path.isfile(path):
        raise BridgeRefusal("job_unknown", "no job record exists for this job id in this workflow")
    try:
        with io.open(path, encoding="utf-8") as handle:
            record = json.load(handle)
    except (OSError, ValueError):
        raise BridgeRefusal("job_unknown", "the job record could not be read")
    if not isinstance(record, dict) or record.get("courseId") != course_id:
        raise BridgeRefusal("job_conflict", "this job belongs to a different course; a job is never retargeted")
    if record.get("workflow") != spec.name or record.get("schema") != WORKFLOW_JOB_SCHEMA:
        raise BridgeRefusal("job_conflict", "this job record is not a job of this workflow",
                            {"rule": "job_belongs_to_another_workflow", "requestWorkflow": spec.name})
    if auth is not None:
        bridge.require_same_authorization_kind(record, auth)
    return record


def save_job(spec, record, root=None):
    jobstate.atomic_write_json(workflow_job_path(spec.name, record["jobId"], root), record)
    return record


def new_job(spec, job_id, course_id, auth):
    record = bridge._new_job(job_id, course_id, auth)
    record.update({"schema": WORKFLOW_JOB_SCHEMA, "workflow": spec.name, "stagedVersions": [],
                   "producedVersions": [], "render": None})
    return record


@contextlib.contextmanager
def job_lock(spec, job_id, root=None, *, purpose, timeout=None):
    path = workflow_job_path(spec.name, job_id, root)
    try:
        lock = jobstate.acquire(
            path, purpose=purpose,
            timeout=jobstate.DEFAULT_LOCK_TIMEOUT_SECONDS if timeout is None else timeout)
    except jobstate.LockUnavailable:
        raise BridgeRefusal(
            "job_conflict",
            "another operation is holding this job's record; nothing was changed. This says the lock was "
            "held for the whole bounded wait, and nothing about the other holder.")
    try:
        yield lock
    finally:
        lock.release()


def _now_text():
    return bridge._now().isoformat().replace("+00:00", "Z")


def _note(record, event, **fields):
    return bridge._note(record, event, **fields)


# =====================================================================================================
# STRICT SURFACES
# =====================================================================================================
def _segments(text):
    return [part for part in re.split(r"[\\/]+", str(text or "").lower()) if part]


def screen_private_keys(value, keys, where, depth=0):
    """Refuse any mapping key in `keys`, at any depth: private material is not a plan's to name."""
    if depth > 24:
        raise BridgeRefusal("malformed_request", "%s nests too deeply" % where)
    if isinstance(value, dict):
        for key, child in value.items():
            if isinstance(key, str) and key.lower() in keys:
                raise BridgeRefusal(
                    "source_rejected",
                    "%s names private material (%s); this bridge drafts only key-free, public-source work and "
                    "never opens a private bank, key, rubric or private assessment" % (where, key),
                    {"where": where, "rule": "private_material", "key": key})
            screen_private_keys(child, keys, where, depth + 1)
    elif isinstance(value, list):
        for child in value:
            screen_private_keys(child, keys, where, depth + 1)


def require_ceiling(plan, keys, where):
    """The plan's own ceiling holds every key, each exactly true. Anything less asks for authority this
    bridge cannot grant."""
    ceiling = plan.get("ceiling")
    missing = [key for key in keys if not (isinstance(ceiling, dict) and ceiling.get(key) is True)]
    if missing:
        raise BridgeRefusal(
            "authorization_mismatch",
            "%s does not hold its ceiling: %s must each be true; a plan that lifts a ceiling asks for authority "
            "this bridge grants to no one" % (where, ", ".join(missing)),
            {"where": where, "rule": "ceiling", "missing": missing})


def _overlaps(a, b):
    na, nb = bridge._normalized(a), bridge._normalized(b)
    return na == nb or na.startswith(nb + os.sep) or nb.startswith(na + os.sep)


def recorded_destinations(workflow, root=None, exclude_job=None):
    """The destinations every job of one workflow recorded (its target root and any delivery)."""
    out = []
    folder = workflow_jobs_dir(workflow, root)
    if not os.path.isdir(folder):
        return out
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json") or name[:-5] == exclude_job:
            continue
        try:
            with io.open(os.path.join(folder, name), encoding="utf-8") as handle:
                record = json.load(handle)
        except (OSError, ValueError):
            continue
        if not isinstance(record, dict):
            continue
        for value in [record.get("targetRoot")] + list(record.get("deliveryRoots") or []):
            if isinstance(value, str) and value:
                out.append(value)
    return out


def refuse_surface_collision(spec, destinations, root, job_id):
    """STRICT SURFACE SEPARATION: no destination of this job may overlap a destination any job of the other
    surface recorded. Checked on the plan as requested, before the kernel, and again on the resolved plan."""
    mine = SURFACE_OF[spec.name]
    for other in WORKFLOW_NAMES:
        if SURFACE_OF[other] == mine:
            continue
        for recorded in recorded_destinations(other, root, exclude_job=job_id):
            for where, value in destinations:
                if value and _overlaps(value, recorded):
                    rule = "assessment_path_collision" if mine == "guide" else "guide_path_collision"
                    raise BridgeRefusal(
                        "path_rejected",
                        "%s overlaps a destination an %s job recorded; an assessment's private drafts and an "
                        "instructor guide never share a folder" % (where, "assessment" if mine == "guide"
                                                                   else "instructor guide"),
                        {"where": where, "rule": rule})


def canonical_destinations(spec, plan, auth, root):
    """Every declared destination, canonically confined (inside the evaluation root on the synthetic path,
    outside this repository always). Returns [(where, canonical)]."""
    out = []
    for where, text in spec.destinations(plan):
        if not text:
            raise BridgeRefusal("path_rejected", "%s is not declared" % where, {"where": where})
        out.append((where, bridge._contained_destination(text, where, auth, root)))
    return out


# =====================================================================================================
# THE KERNEL
# =====================================================================================================
def run_cli(spec, args, root=None, env=None, timeout=bridge.KERNEL_DEADLINE_SECONDS):
    """ONE call to the workflow's UNCHANGED kernel entry, with a fixed executable and a built argument list. A call
    that names no environment gets toolchain_env's for no toolchain: inherited, without a stray Edge name."""
    root = root or bridge.ROOT
    env = toolchain_env({}) if env is None else env
    command = [sys.executable, "-B", os.path.join(root, "scripts", spec.cli)] + list(args)
    try:
        return subprocess.run(command, capture_output=True, cwd=root, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        raise BridgeRefusal("kernel_refused", "the kernel call exceeded its deadline", {"deadlineSeconds": timeout})
    except OSError as exc:
        raise BridgeRefusal("internal_failure", "the kernel could not be started (%s)" % type(exc).__name__)


def _decode(data):
    try:
        return (data or b"").decode("utf-8")
    except UnicodeDecodeError:
        return (data or b"").decode(locale.getpreferredencoding(False), "replace")


class Scrubber(object):
    """Replace every known root in a kernel's text by its name, and any other absolute path by `<path>`."""

    def __init__(self, named):
        variants = []
        for label, value in named:
            if not isinstance(value, str) or not value:
                continue
            forms = {value, os.path.normpath(value), value.replace("\\", "/"), os.path.normpath(value).replace("\\", "/")}
            try:
                real = os.path.realpath(value)
                forms.update({real, real.replace("\\", "/")})
            except OSError:
                pass
            for form in forms:
                if len(form) > 3:
                    variants.append((form, label))
        variants.sort(key=lambda pair: -len(pair[0]))
        self.variants = variants

    def __call__(self, text):
        text = str(text or "")
        for form, label in self.variants:
            text = re.sub(re.escape(form), lambda _m, label=label: label, text, flags=re.IGNORECASE)
        text = _DRIVE_PATH_RX.sub("<path>", text)
        text = _UNC_PATH_RX.sub("<path>", text)
        text = _POSIX_HOME_RX.sub("<path>", text)
        text = bridge.CONTROL_RX.sub(" ", text)
        return text[:MAX_KERNEL_REASON_CHARS]


def scrubber_for(record=None, input_root=None, auth=None, root=None, toolchain=None, extra=()):
    named = [("<engine>", os.path.abspath(root or bridge.ROOT))]
    if input_root:
        named.append(("<inputRoot>", input_root))
    if record:
        named.append(("<inputRoot>", record.get("inputRoot")))
        named.append(("<targetRoot>", record.get("targetRoot")))
        named.append(("<targetRoot>", record.get("declaredTarget")))
        for value in record.get("deliveryRoots") or []:
            named.append(("<deliveryRoot>", value))
        for value in record.get("declaredDeliveries") or []:
            named.append(("<deliveryRoot>", value))
    if auth is not None and auth.evaluation_root:
        named.append(("<evaluationRoot>", auth.evaluation_root))
    for value in (toolchain or {}).values():
        named.append(("<toolchain>", value))
    named.extend(extra)
    return Scrubber(named)


def kernel_json(completed, step, scrub):
    """The kernel's own JSON, or its own refusal, scrubbed of machine paths. Never its stderr."""
    text = _decode(completed.stdout).strip()
    if completed.returncode != 0:
        reason = None
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                reason = parsed.get("error")
        except ValueError:
            reason = None
        raise BridgeRefusal("kernel_refused",
                            scrub(reason) if reason else "the kernel refused the %s step" % step,
                            {"exitCode": completed.returncode, "step": step})
    try:
        parsed = json.loads(text)
    except ValueError:
        raise BridgeRefusal("kernel_refused", "the kernel produced no readable result", {"step": step})
    if not isinstance(parsed, dict):
        raise BridgeRefusal("kernel_refused", "the kernel result is not an object", {"step": step})
    return parsed


# =====================================================================================================
# TOOLCHAINS
# =====================================================================================================
def parse_toolchain(params, spec):
    """The toolchain a production or render step names, from the request on stdin and from nowhere else.
    Each path is absolute, real (not a link), and the program or folder it says it is. None is echoed."""
    value = params.get("toolchain")
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise BridgeRefusal("malformed_request", "params.toolchain must be an object")
    bridge._closed_keys(value, spec.toolchain_keys, "params.toolchain")
    out = {}
    for key in spec.toolchain_keys:
        if key not in value:
            continue
        text = bridge._require_str(value, key, "params.toolchain", None, 1024)
        if not os.path.isabs(text) or os.path.islink(text):
            raise BridgeRefusal("path_rejected", "params.toolchain.%s must be an absolute local path, not a link" % key,
                                {"where": "params.toolchain.%s" % key})
        if key in TOOLCHAIN_FOLDERS:
            if not os.path.isdir(text):
                raise BridgeRefusal("path_rejected", "params.toolchain.%s is not an existing folder" % key,
                                    {"where": "params.toolchain.%s" % key})
            program = TOOLCHAIN_FOLDERS[key]
            if program and not any(os.path.isfile(os.path.join(text, program + suffix)) for suffix in ("", ".exe")):
                raise BridgeRefusal("path_rejected", "params.toolchain.%s holds no %s" % (key, program),
                                    {"where": "params.toolchain.%s" % key})
        else:
            stem = os.path.basename(text).lower()
            if stem.endswith(".exe"):
                stem = stem[:-4]
            if not os.path.isfile(text) or stem != TOOLCHAIN_FILES[key]:
                raise BridgeRefusal("path_rejected", "params.toolchain.%s is not the %s program file"
                                    % (key, TOOLCHAIN_FILES[key]), {"where": "params.toolchain.%s" % key})
        out[key] = os.path.normpath(text)
    return out


def toolchain_env(toolchain):
    """The kernel process's environment when a toolchain is named: its folders first on PATH, the two names
    scripts/_pdf_programs.py reads for pdftotext and pdfinfo, and, for a named Edge, the guide kernel's own
    TOOLCHAIN_EDGE_ENV. None (inherit) when nothing is named.

    A NAMED EDGE IS THE EDGE THAT PRINTS (CURR-HARNESS-V1-AUDIT-FIX-001). Its folder first on PATH was all a
    named Edge used to get, and the kernel tries its two fixed locations before PATH, so a named Edge was
    used only on a machine that had neither. The kernel now checks TOOLCHAIN_EDGE_ENV first, and it is set
    here to the named absolute path for this one kernel process. It is never inherited: a value in this
    bridge's own environment is removed from every kernel process whose request names no edgePath (so the
    result is an environment, not None, whenever one stands), because a toolchain comes from the request on
    stdin and from nowhere else."""
    stray_edge = TOOLCHAIN_EDGE_ENV in os.environ and not toolchain.get("edgePath")
    if not stray_edge and not any(key in toolchain for key in ("xelatexFolder", "pdffontsPath", "edgePath",
                                                               "pdftotextPath", "pdfinfoPath")):
        return None
    env = dict(os.environ)
    env.pop(TOOLCHAIN_EDGE_ENV, None)
    front = []
    if toolchain.get("xelatexFolder"):
        front.append(toolchain["xelatexFolder"])
    for key in ("pdffontsPath", "edgePath"):
        if toolchain.get(key):
            front.append(os.path.dirname(toolchain[key]))
    if front:
        env["PATH"] = os.pathsep.join(front + [env.get("PATH", "")])
    if toolchain.get("pdftotextPath"):
        env[TOOLCHAIN_PDFTOTEXT_ENV] = toolchain["pdftotextPath"]
    if toolchain.get("pdfinfoPath"):
        env[TOOLCHAIN_PDFINFO_ENV] = toolchain["pdfinfoPath"]
    if toolchain.get("edgePath"):
        env[TOOLCHAIN_EDGE_ENV] = toolchain["edgePath"]
    return env


def _edge_candidates():
    """The Weekly Instructor Guide kernel's own fixed Edge locations, read from its source, never restated."""
    path = os.path.join(bridge.HERE, "_weekly_instructor_guide.py")
    try:
        with io.open(path, encoding="utf-8") as handle:
            text = handle.read()
    except OSError:
        return ()
    # The tuple closes on a line of its own; its entries hold parentheses of their own ("Program Files (x86)").
    block = re.search(r"^EDGE_CANDIDATES = \($(.*?)^\)", text, re.S | re.M)
    return tuple(re.findall(r'r"([^"]+)"', block.group(1))) if block else ()


def toolchain_availability():
    """Yes or no for each program a workflow kernel looks for, as the kernels look for them. No path, no
    version, no identity."""
    def found(lookup):
        # The lookup is passed in, not the program's name, so each name goes straight into scripts/_pdf_programs.py.
        try:
            return lookup() is not None
        except (pdf_programs.PdfProgramError, OSError, ValueError):
            return False
    return {
        "xelatexOnPath": shutil.which("xelatex") is not None,
        "pdftotextFound": found(lambda: pdf_programs.find("pdftotext")),
        "pdfinfoFound": found(lambda: pdf_programs.find("pdfinfo")),
        "pdffontsOnPath": shutil.which("pdffonts") is not None,
        "edgeFound": any(os.path.isfile(c) for c in _edge_candidates()) or shutil.which("msedge") is not None,
        "taggedToolchainRoot": "named_per_request",
    }


# =====================================================================================================
# SMALL FILE HELPERS
# =====================================================================================================
def read_yaml(path):
    return bridge._read_plan_yaml(path)


def yaml_bytes(document):
    import yaml
    return yaml.safe_dump(document, sort_keys=False, allow_unicode=True, width=100).encode("utf-8")


def publish_once(data, final_path, where):
    """Write ONE new file, never over an existing one. A file already standing there with the same bytes is
    accepted as this same file; with other bytes, refused."""
    if os.path.lexists(final_path):
        if os.path.isfile(final_path) and not os.path.islink(final_path):
            with io.open(final_path, "rb") as handle:
                if handle.read() == data:
                    return False
        raise BridgeRefusal("job_conflict", "%s already exists with other bytes and is immutable" % where,
                            {"where": where})
    temp = "%s.%s.pending" % (final_path, bridge.sha256_bytes(data)[:12])
    with io.open(temp, "wb") as handle:
        handle.write(data)
    try:
        try:
            os.link(temp, final_path)
        except FileExistsError:
            raise BridgeRefusal("job_conflict", "%s appeared while it was being written" % where, {"where": where})
        except OSError:
            if os.path.lexists(final_path):
                raise BridgeRefusal("job_conflict", "%s appeared while it was being written" % where,
                                    {"where": where})
            os.replace(temp, final_path)
    finally:
        if os.path.exists(temp):
            os.remove(temp)
    return True


def job_file_name(stem, job_id, version, suffix=".yml"):
    name = "%s.%s.v%d%s" % (stem, job_id[:12], version, suffix)
    if not bridge.SAFE_NAME_RX.match(name):                    # pragma: no cover - shape guard
        raise BridgeRefusal("internal_failure", "a staged file name is not a permitted file name")
    return name


def next_version(record):
    recorded = [int(v.get("version") or 0) for v in (record.get("stagedVersions") or [])]
    return max(recorded + [0]) + 1


def screen_document(document, where):
    if not isinstance(document, dict) or not document:
        raise BridgeRefusal("malformed_request", "%s must be a non-empty object" % where)
    try:
        size = len(json.dumps(document, ensure_ascii=False).encode("utf-8"))
    except (TypeError, ValueError):
        raise BridgeRefusal("malformed_request", "%s is not plain JSON data" % where)
    if size > MAX_STAGED_DOCUMENT_BYTES:
        raise BridgeRefusal("limit_exceeded", "%s exceeds its byte ceiling" % where,
                            {"maxBytes": MAX_STAGED_DOCUMENT_BYTES})
    if bridge.first_failed_screen(document) is not None:
        raise BridgeRefusal("source_rejected", "%s carries a character this bridge refuses" % where,
                            {"where": where, "screen": bridge.first_failed_screen(document)})
    return document


def pdf_facts(path):
    """A produced PDF's digest and size, or None when it is not there."""
    if not os.path.isfile(path) or os.path.islink(path):
        return None
    return {"sha256": bridge.file_digest(path), "bytes": os.path.getsize(path)}


# =====================================================================================================
# OPERATIONS
# =====================================================================================================
def op_resolve_plan(spec, request, auth, root=None):
    params = bridge._require_object(request, "params")
    bridge._closed_keys(params, ("inputRoot", "planFile"), "params")
    input_root = bridge._contained_root(bridge._require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    plan_file = bridge._require_str(params, "planFile", "params", bridge.SAFE_NAME_RX, 128)
    plan_path = os.path.join(input_root, plan_file)
    if not os.path.isfile(plan_path) or os.path.islink(plan_path):
        raise BridgeRefusal("path_rejected", "params.planFile does not exist under the input root")
    job_id, course_id = bridge._job_identity(request)
    existing = None
    if os.path.isfile(workflow_job_path(spec.name, job_id, root)) or ledgers_holding(job_id, root):
        existing = load_job(spec, job_id, course_id, root, auth=auth)
    # THE BRIDGE'S OWN SCREENS OF THE PLAN AS REQUESTED, before the kernel is asked for anything: no private
    # material, the plan's own ceiling, its destinations confined, and no destination on the other surface.
    plan = read_yaml(plan_path)
    if not plan:
        raise BridgeRefusal("malformed_request", "params.planFile is not a readable plan")
    spec.screen_request(plan, input_root, auth, root)
    requested = canonical_destinations(spec, plan, auth, root)
    refuse_surface_collision(spec, requested, root, job_id)

    scrub = scrubber_for(existing, input_root, auth, root, extra=[("<targetRoot>", t) for _w, t in requested])
    result = kernel_json(run_cli(spec, spec.plan_args(plan_file, input_root), root), "resolve_plan", scrub)
    facts = spec.plan_result(result, input_root)
    for key in ("resolved", "summary"):
        path = facts.get(key) or ""
        if not path or bridge._normalized(os.path.dirname(path)) != bridge._normalized(input_root):
            raise BridgeRefusal("kernel_refused", "the kernel's resolved plan or summary is not in the input root")
    if not bridge.HEX64_RX.match(facts.get("planDigest") or "") or not bridge.HEX64_RX.match(
            facts.get("summaryDigest") or ""):
        raise BridgeRefusal("kernel_refused", "the kernel returned an unexpected plan identity")

    with job_lock(spec, job_id, root, purpose="%s.resolve_plan" % spec.name):
        path = workflow_job_path(spec.name, job_id, root)
        record = (load_job(spec, job_id, course_id, root, auth=auth) if os.path.isfile(path)
                  else new_job(spec, job_id, course_id, auth))
        if record.get("planDigest") not in (None, facts["planDigest"]):
            raise BridgeRefusal("scope_drift", "this job already resolved a different plan; a material plan change "
                                "takes a fresh reviewed scope", {"rule": "material_plan_change"})
        resolved = read_yaml(facts["resolved"])
        spec.screen_ceiling(resolved, "the resolved plan")
        destinations = canonical_destinations(spec, resolved, auth, root)
        refuse_surface_collision(spec, destinations, root, job_id)
        target_root = destinations[0][1]
        if record.get("producedVersion") is None and bridge._target_state(target_root) is not None:
            raise BridgeRefusal(
                "path_rejected",
                "the plan's target folder already exists; a first draft is made only into a folder that does not "
                "exist yet, so this job was not recorded", {"where": "resolve_plan", "rule": "existing_target",
                                                            "targetState": bridge._target_state(target_root)})
        if record.get("targetRoot") not in (None, "", target_root):
            raise BridgeRefusal("scope_drift", "this job already resolved a different target; a material target "
                                "change takes a fresh reviewed scope")
        record.update({
            "state": "plan_resolved",
            "planDigest": facts["planDigest"],
            "summaryDigest": facts["summaryDigest"],
            "inputRoot": input_root,
            "resolvedPlanFile": os.path.basename(facts["resolved"]),
            "summaryFile": os.path.basename(facts["summary"]),
            "targetRoot": target_root,
            "declaredTarget": str(resolved.get("target_root") or ""),
            "deliveryRoots": [value for _where, value in destinations[1:]],
            "declaredDeliveries": [text for _where, text in spec.destinations(resolved)[1:]],
            "display": spec.display(resolved),
        })
        observed, absent = bridge.observe_evidence(record)
        if absent:
            raise BridgeRefusal("path_rejected", "the kernel's own resolved plan or approval summary is not readable "
                                "under the declared input root", {"absent": sorted(absent)})
        record["evidence"] = observed
        _note(record, "plan_resolved", planDigest=facts["planDigest"])
        save_job(spec, record, root)
    return {"workflow": spec.name, "planDigest": facts["planDigest"], "summaryDigest": facts["summaryDigest"],
            "resolvedPlanFile": record["resolvedPlanFile"], "summaryFile": record["summaryFile"],
            "approvalQuestion": bridge._safe_label(facts.get("question"), 400),
            "display": record["display"], "jobState": record["state"]}


def op_bind_sources(spec, request, auth, root=None):
    params = bridge._require_object(request, "params")
    bridge._closed_keys(params, ("inputRoot", "sources", "route", "purpose", "expiresAt", "generationAllowance"),
                        "params")
    input_root = bridge._contained_root(bridge._require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    entries = bridge._require_list(params, "sources", "params", bridge.MAX_SOURCES + 1)
    if len(entries) > bridge.MAX_SOURCES:
        raise BridgeRefusal("limit_exceeded", "at most %d sources may be bound" % bridge.MAX_SOURCES,
                            {"maxSources": bridge.MAX_SOURCES})
    route = bridge._require_str(params, "route", "params", bridge.LABEL_RX, 200)
    purpose = bridge._require_str(params, "purpose", "params", bridge.LABEL_RX, 400)
    expires_at = bridge._require_str(params, "expiresAt", "params", bridge.LABEL_RX, 64)
    expiry = bridge._parse_instant(expires_at, "params.expiresAt")
    now = bridge._now()
    if expiry <= now:
        raise BridgeRefusal("scope_drift", "params.expiresAt is not in the future")
    if (expiry - now).total_seconds() > bridge.MAX_PERMIT_LIFETIME_SECONDS:
        raise BridgeRefusal("limit_exceeded", "params.expiresAt exceeds the permitted permit lifetime",
                            {"maxPermitLifetimeSeconds": bridge.MAX_PERMIT_LIFETIME_SECONDS})
    allowance = params.get("generationAllowance")
    if not isinstance(allowance, int) or isinstance(allowance, bool) or not 1 <= allowance <= 64:
        raise BridgeRefusal("malformed_request", "params.generationAllowance must be an integer between 1 and 64")
    job_id, course_id = bridge._job_identity(request)
    with job_lock(spec, job_id, root, purpose="%s.bind_sources" % spec.name):
        record = load_job(spec, job_id, course_id, root, auth=auth)
        bound, total, seen = [], 0, set()
        for index, entry in enumerate(entries):
            where = "sources[%d]" % index
            if not isinstance(entry, dict):
                raise BridgeRefusal("malformed_request", "each source must be an object")
            bridge._closed_keys(entry, ("sourceId", "relativePath"), where)
            source_id = bridge._require_str(entry, "sourceId", where, bridge.SAFE_NAME_RX, 128)
            relative = bridge._require_str(entry, "relativePath", where, bridge.SAFE_REL_RX, 256)
            if source_id in seen:
                raise BridgeRefusal("source_rejected", "source ids must be distinct")
            seen.add(source_id)
            # A PRIVATE PATH IS NEVER A SOURCE: no bank, key, rubric or (for a guide) assessment folder.
            private = sorted(set(_segments(relative.replace(".", "/"))) & spec.private_path_tokens())
            if private:
                raise BridgeRefusal("source_rejected", "a selected source lies on a private path; this workflow "
                                    "reads public, key-free sources only",
                                    {"sourceId": source_id, "rule": "private_path"})
            path = bridge._join_checked(input_root, relative, "%s.relativePath" % where)
            if not os.path.isfile(path) or os.path.islink(path):
                raise BridgeRefusal("source_rejected", "a selected source is missing or is a link",
                                    {"sourceId": source_id})
            suffix = os.path.splitext(path)[1].lower()
            if suffix not in bridge.PERMITTED_SOURCE_SUFFIXES:
                raise BridgeRefusal("source_rejected", "a selected source is not a permitted text class",
                                    {"sourceId": source_id})
            size = os.path.getsize(path)
            if size > bridge.MAX_SOURCE_BYTES:
                raise BridgeRefusal("limit_exceeded", "a selected source exceeds its byte ceiling",
                                    {"sourceId": source_id, "maxSourceBytes": bridge.MAX_SOURCE_BYTES})
            total += size
            if total > bridge.MAX_TOTAL_SOURCE_BYTES:
                raise BridgeRefusal("limit_exceeded", "the selected sources exceed the total ceiling",
                                    {"maxTotalBytes": bridge.MAX_TOTAL_SOURCE_BYTES})
            with io.open(path, "rb") as handle:
                raw = handle.read()
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                raise BridgeRefusal("source_rejected", "a selected source is not valid UTF-8", {"sourceId": source_id})
            bound.append({"sourceId": source_id, "relativePath": relative,
                          "class": bridge.PERMITTED_SOURCE_SUFFIXES[suffix], "bytes": size,
                          "rawSha256": bridge.sha256_bytes(raw), "deliveredSha256": bridge.sha256_text(text),
                          "deliveredEqualsRaw": bridge.sha256_text(text) == bridge.sha256_bytes(raw)})
        if record.get("state") == "created" or not record.get("planDigest"):
            raise BridgeRefusal("authorization_absent", "this job has not resolved its plan yet, and a source-use "
                                "permit is bound to a resolved plan", {"where": "bind_sources"})
        previous = record.get("permit") if isinstance(record.get("permit"), dict) else None
        if previous is not None and previous.get("revoked"):
            raise BridgeRefusal("scope_drift", "this job's source-use permit was revoked; a revoked grant is not "
                                "reinstated by rebinding")
        reserved = int(record.get("generationsReserved") or 0)
        permit = {
            "permitId": bridge.sha256_text("%s|%s|%s|%s|%s" % (spec.name, job_id, record.get("planDigest"), route,
                                                               expires_at))[:32],
            "jobId": job_id, "courseId": course_id, "planDigest": record.get("planDigest"),
            "targetRoot": record.get("targetRoot"), "inputRoot": input_root, "route": route, "purpose": purpose,
            "expiresAt": expires_at, "generationAllowance": allowance, "generationsUsed": reserved,
            "revoked": False, "sources": bound, "totalBytes": total, "simulated": auth.simulated,
            "boundAt": _now_text(),
            "rebindCount": 0 if previous is None else int(previous.get("rebindCount") or 0) + 1,
        }
        record["permit"] = permit
        if record.get("state") in ("plan_resolved", "declined", "sources_bound"):
            record["state"] = "sources_bound"
        record["reservation"] = None
        proposed = bridge.scope_digest(record)
        decision = record.get("decision") if isinstance(record.get("decision"), dict) else None
        covered = decision is not None and decision.get("scopeDigest") == proposed
        proposal = bridge.proposal_digest(record)
        record["proposal"] = {"proposalId": proposal, "proposedAt": _now_text(),
                              "rebindCount": permit["rebindCount"]}
        _note(record, "sources_bound", sourceCount=len(bound), totalBytes=total, proposalId=proposal[:16],
              coveredByStandingDecision=covered)
        save_job(spec, record, root)
    return {"workflow": spec.name, "permitId": permit["permitId"], "sourceCount": len(bound), "totalBytes": total,
            "proposedScopeDigest": proposed, "proposalId": proposal, "coveredByStandingDecision": covered,
            "scopeNote": ("Binding proposes a source-use scope; it authorizes nothing. A generation needs an "
                          "affirmative decision bound to THIS scope."),
            "sources": [{k: e[k] for k in ("sourceId", "class", "bytes", "rawSha256", "deliveredSha256",
                                           "deliveredEqualsRaw")} for e in bound],
            "generationAllowance": allowance, "generationsUsed": reserved, "expiresAt": expires_at,
            "jobState": record["state"]}


def _verify_approval_record(spec, path):
    """The approval the kernel wrote holds this workflow's own scope and grants no authority at all."""
    record = read_yaml(path)
    grants = record.get("grants_no_authority")
    problems = []
    if record.get("scope") != spec.approval_scope:
        problems.append("scope")
    if not isinstance(grants, dict) or any(value is not False for value in grants.values()):
        problems.append("grants_no_authority")
    elif any(key not in grants for key in spec.approval_grants):
        problems.append("grants_no_authority_keys")
    if problems:
        raise BridgeRefusal("kernel_refused", "the kernel's approval record does not hold this workflow's private "
                            "scope with every authority withheld, so no decision was bound",
                            {"rule": "approval_scope", "problems": problems})
    return record


def op_record_decision(spec, request, auth, root=None):
    params = bridge._require_object(request, "params")
    bridge._closed_keys(params, ("inputRoot", "resolvedPlanFile", "planDigest", "shownSummaryDigest", "proposalId",
                                 "decision"), "params")
    input_root = bridge._contained_root(bridge._require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    resolved_plan_file = bridge._require_str(params, "resolvedPlanFile", "params", bridge.SAFE_NAME_RX, 128)
    plan_digest = bridge._require_str(params, "planDigest", "params", bridge.HEX64_RX, 64)
    shown_digest = bridge._require_str(params, "shownSummaryDigest", "params", bridge.HEX64_RX, 64)
    proposal_id = bridge._require_str(params, "proposalId", "params", bridge.HEX64_RX, 64)
    decision = bridge._require_object(params, "decision")
    bridge._closed_keys(decision, ("approvedBy", "response", "approvedOn", "recordedBy", "verbatim", "affirmative"),
                        "params.decision")
    affirmative = bridge._require_bool(decision, "affirmative", "params.decision")
    approved_by = bridge._require_str(decision, "approvedBy", "params.decision", bridge.LABEL_RX, 200)
    response = bridge._require_str(decision, "response", "params.decision", bridge.LABEL_RX, 200)
    approved_on = bridge._require_str(decision, "approvedOn", "params.decision", re.compile(r"^\d{4}-\d{2}-\d{2}$"), 10)
    recorded_by = bridge._require_str(decision, "recordedBy", "params.decision", bridge.LABEL_RX, 200)
    verbatim = decision.get("verbatim")
    if verbatim is not None:
        verbatim = bridge._require_str(decision, "verbatim", "params.decision", bridge.LABEL_RX, 400)
    job_id, course_id = bridge._job_identity(request)
    with job_lock(spec, job_id, root, purpose="%s.record_decision.admit" % spec.name,
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(spec, job_id, course_id, root, auth=auth)
        bridge.require_proposal_unchanged(record, proposal_id, "record_decision")
    if record.get("planDigest") != plan_digest or record.get("resolvedPlanFile") != resolved_plan_file:
        raise BridgeRefusal("scope_drift", "the decision names a plan this job did not resolve")
    if record.get("summaryDigest") != shown_digest:
        raise BridgeRefusal("scope_drift", "the shown-summary digest does not match the summary this job resolved; a "
                            "redrawn or rewritten summary cannot be recorded as the original")
    if bridge._normalized(record.get("inputRoot") or "") != bridge._normalized(input_root):
        raise BridgeRefusal("scope_drift", "this request names a different input root than the job")
    if auth.simulated and approved_by not in bridge.FIXTURE_APPROVERS:
        raise BridgeRefusal("authorization_mismatch", "a synthetic evaluation may record only a declared fixture "
                            "approver; it can never serialize a real person's approval")
    if approved_by.strip().lower() == recorded_by.strip().lower():
        raise BridgeRefusal("malformed_request", "the recording interface is never the approver")
    if not affirmative:
        with job_lock(spec, job_id, root, purpose="%s.record_decision.declined" % spec.name,
                      timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
            record = load_job(spec, job_id, course_id, root, auth=auth)
            bridge.require_proposal_unchanged(record, proposal_id, "record_decision.declined")
            _note(record, "decision_declined", response=bridge._safe_label(response, 64))
            if not record.get("decision"):
                record["state"] = "declined"
            save_job(spec, record, root)
        return {"workflow": spec.name, "recorded": False, "jobState": record["state"],
                "kernelReason": "the operator did not affirm this scope; the kernel was not asked to record anything",
                "simulated": auth.simulated}
    if record.get("approvalRef"):
        return _reaffirm(spec, job_id, course_id, root, auth, approved_by, recorded_by, proposal_id, input_root)
    scrub = scrubber_for(record, input_root, auth, root)
    completed = run_cli(spec, spec.approve_args(resolved_plan_file, input_root, {
        "approvedBy": approved_by, "response": response, "approvedOn": approved_on, "recordedBy": recorded_by,
        "verbatim": verbatim}), root)
    if completed.returncode != 0:
        with job_lock(spec, job_id, root, purpose="%s.record_decision.declined" % spec.name,
                      timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
            record = load_job(spec, job_id, course_id, root, auth=auth)
            _note(record, "decision_recorded_nothing", response=bridge._safe_label(response, 64))
            if bridge.proposal_digest(record) == proposal_id and not record.get("decision"):
                record["state"] = "declined"
            save_job(spec, record, root)
        try:
            parsed = json.loads(_decode(completed.stdout).strip())
            reason = parsed.get("error") if isinstance(parsed, dict) else None
        except ValueError:
            reason = None
        return {"workflow": spec.name, "recorded": False, "jobState": record["state"],
                "kernelReason": scrub(reason) if reason else "the kernel recorded no approval for this response",
                "simulated": auth.simulated}
    result = kernel_json(completed, "record_decision", scrub)
    approval_path, approval_id = spec.approval_result(result, input_root)
    if not approval_path or bridge._normalized(os.path.dirname(approval_path)) != bridge._normalized(input_root):
        raise BridgeRefusal("kernel_refused", "the kernel's approval record is not in the input root")
    with job_lock(spec, job_id, root, purpose="%s.record_decision" % spec.name,
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(spec, job_id, course_id, root, auth=auth)
        approval_ref = os.path.basename(approval_path)
        record.update({"approvalRef": approval_ref, "approvalId": bridge._safe_label(approval_id, 128),
                       "approvalSimulated": auth.simulated})
        observed, absent = bridge.observe_evidence(record)
        if absent:
            raise BridgeRefusal("path_rejected", "the approval evidence the kernel just wrote is not readable under the "
                                "declared input root", {"absent": sorted(absent)})
        record["evidence"] = observed
        try:
            _verify_approval_record(spec, approval_path)
        except BridgeRefusal:
            _note(record, "approval_scope_refused", approvalId=record["approvalId"])
            save_job(spec, record, root)
            raise
        if bridge.proposal_digest(record) != proposal_id:
            _note(record, "decision_proposal_superseded", approvalId=record["approvalId"])
            save_job(spec, record, root)
            return {"workflow": spec.name, "recorded": False, "jobState": record.get("state"),
                    "proposalSuperseded": True, "kernelApprovalWritten": True, "approvalFile": approval_ref,
                    "kernelReason": ("The kernel recorded its approval for this plan, and it is immutable and was left "
                                     "untouched. No source-use decision was bound: the proposal this answer was given "
                                     "for is not the one that now stands."),
                    "simulated": auth.simulated}
        record["state"] = "approved"
        record["approvedBy"] = approved_by
        record["recordedBy"] = recorded_by
        record["decision"] = {"scopeDigest": bridge.scope_digest(record), "proposalId": proposal_id,
                              "approvalRef": approval_ref, "approvalId": record["approvalId"],
                              "approvedBy": approved_by, "recordedBy": recorded_by, "simulated": auth.simulated,
                              "boundAt": _now_text(), "permitId": (record.get("permit") or {}).get("permitId"),
                              "workflow": spec.name}
        _note(record, "decision_recorded", approvalId=record["approvalId"],
              scopeDigest=record["decision"]["scopeDigest"][:16])
        save_job(spec, record, root)
    return {"workflow": spec.name, "recorded": True, "approvalFile": record["approvalRef"],
            "approvalId": record["approvalId"], "scopeDigest": record["decision"]["scopeDigest"],
            "proposalId": proposal_id, "approvedBy": approved_by, "recordedBy": recorded_by,
            "approvalScope": spec.approval_scope, "simulated": auth.simulated, "jobState": record["state"],
            "note": ("This is a SIMULATED approval recorded for an isolated synthetic evaluation. It is not any real "
                     "person's approval." if auth.simulated else
                     "Recorded by the kernel's own recorder from a decision a named human made.")}


def _reaffirm(spec, job_id, course_id, root, auth, approved_by, recorded_by, proposal_id, input_root):
    """Bind this bridge's own source-use decision over the kernel approval already recorded. Writes no approval."""
    with job_lock(spec, job_id, root, purpose="%s.record_decision.reaffirm" % spec.name,
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(spec, job_id, course_id, root, auth=auth)
        approval_path = bridge._join_checked(input_root, record["approvalRef"], "the job's recorded approval")
        bridge.verify_evidence(record)
        if auth.kind == "production":
            bridge.require_same_approver(record, approval_path, approved_by)
        bridge.require_proposal_unchanged(record, proposal_id, "record_decision.reaffirm")
        previous = record.get("decision") if isinstance(record.get("decision"), dict) else None
        record["state"] = "approved" if record.get("producedVersion") is None else record.get("state")
        record["decision"] = {"scopeDigest": bridge.scope_digest(record), "proposalId": proposal_id,
                              "approvalRef": record["approvalRef"], "approvalId": record.get("approvalId"),
                              "approvedBy": approved_by, "recordedBy": recorded_by, "simulated": auth.simulated,
                              "boundAt": _now_text(), "permitId": (record.get("permit") or {}).get("permitId"),
                              "reaffirmed": True, "workflow": spec.name,
                              "supersedesScopeDigest": None if previous is None else previous.get("scopeDigest")}
        _note(record, "decision_reaffirmed", scopeDigest=record["decision"]["scopeDigest"][:16])
        save_job(spec, record, root)
    return {"workflow": spec.name, "recorded": True, "reaffirmed": True, "kernelApprovalUnchanged": True,
            "approvalFile": record["approvalRef"], "approvalId": record.get("approvalId"),
            "scopeDigest": record["decision"]["scopeDigest"], "proposalId": proposal_id, "approvedBy": approved_by,
            "recordedBy": recorded_by, "simulated": auth.simulated, "jobState": record["state"]}


def _require_first_draft(record):
    target = record.get("targetRoot") or ""
    if record.get("producedVersion") is None and bridge._target_state(target) is not None:
        raise BridgeRefusal("path_rejected", "the plan's target folder already exists; a first draft is made only into "
                            "a folder that does not exist yet, so no generation was reserved",
                            {"where": "reserve_generation", "rule": "existing_target",
                             "targetState": bridge._target_state(target)})


def op_reserve_generation(spec, request, auth, root=None):
    params = bridge._require_object(request, "params")
    bridge._closed_keys(params, ("inputRoot", "step"), "params")
    input_root = bridge._contained_root(bridge._require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    step = bridge._require_str(params, "step", "params", re.compile(r"^(produce|revise)$"), 16)
    if step not in spec.steps:
        raise BridgeRefusal("malformed_request", "this workflow takes no %s step" % step,
                            {"workflow": spec.name, "steps": list(spec.steps)})
    job_id, course_id = bridge._job_identity(request)
    with job_lock(spec, job_id, root, purpose="%s.reserve_generation" % spec.name):
        record = load_job(spec, job_id, course_id, root, auth=auth)
        if record.get("state") in ("created", "plan_resolved", "sources_bound", "declined") or not record.get(
                "approvalRef"):
            raise BridgeRefusal("authorization_absent", "no complete approval is recorded for this job; a generation "
                                "cannot be reserved until the bound pair verifies")
        bridge.verify_decision_covers_current_scope(record)
        permit = bridge.verify_permit(record, auth, root, expect_input_root=input_root)
        if step == "produce":
            _require_first_draft(record)
        elif record.get("producedVersion") is None:
            raise BridgeRefusal("authorization_absent", "nothing has been produced for this job yet, so there is "
                                "nothing to revise", {"rule": "revise_before_produce"})
        reserved = int(record.get("generationsReserved") or 0) + 1
        reservation_id = bridge.sha256_text("%s|%s|%s|%d|%s" % (spec.name, job_id, permit["permitId"], reserved,
                                                                _now_text()))[:32]
        record["reservation"] = {
            "reservationId": reservation_id, "step": step, "permitId": permit["permitId"],
            "planDigest": record.get("planDigest"), "targetRoot": record.get("targetRoot"), "inputRoot": input_root,
            "generationNumber": reserved,
            "sources": [{"sourceId": e["sourceId"], "rawSha256": e["rawSha256"], "bytes": e["bytes"]}
                        for e in permit.get("sources") or []],
            "staged": False, "consumed": False, "reservedAt": _now_text()}
        record["generationsReserved"] = reserved
        record["generationsUsed"] = reserved
        permit["generationsUsed"] = reserved
        _note(record, "generation_reserved", reservationId=reservation_id, step=step, generationNumber=reserved)
        save_job(spec, record, root)
    return {"workflow": spec.name, "reservationId": reservation_id, "step": step, "permitId": permit["permitId"],
            "generationNumber": reserved, "generationsUsed": reserved,
            "generationAllowance": permit["generationAllowance"], "expiresAt": permit["expiresAt"],
            "sources": record["reservation"]["sources"], "jobState": record.get("state"),
            "scopeDigest": (record.get("decision") or {}).get("scopeDigest"),
            "note": ("The allowance is spent at reservation, not at success. The digests above are the bytes this "
                     "reservation permits to be delivered, and nothing else.")}


def op_stage_source(spec, request, auth, root=None):
    """Write the drafted content as ONE new immutable version the kernel will read, and nothing else."""
    params = bridge._require_object(request, "params")
    bridge._closed_keys(params, ("inputRoot", "resolvedPlanFile", "planDigest", "reservationId") + spec.stage_keys(),
                        "params")
    input_root = bridge._contained_root(bridge._require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    resolved_plan_file = bridge._require_str(params, "resolvedPlanFile", "params", bridge.SAFE_NAME_RX, 128)
    plan_digest = bridge._require_str(params, "planDigest", "params", bridge.HEX64_RX, 64)
    job_id, course_id = bridge._job_identity(request)
    with job_lock(spec, job_id, root, purpose="%s.stage_source" % spec.name,
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(spec, job_id, course_id, root, auth=auth)
        if record.get("planDigest") != plan_digest or record.get("resolvedPlanFile") != resolved_plan_file:
            raise BridgeRefusal("scope_drift", "the staged content names a plan this job did not resolve")
        reservation = bridge._require_reservation(record, params, "params")
        if reservation.get("staged"):
            raise BridgeRefusal("job_conflict", "this reservation has already staged its content")
        if bridge._normalized(reservation.get("inputRoot") or "") != bridge._normalized(input_root):
            raise BridgeRefusal("scope_drift", "the reservation was taken against a different input root")
        bridge.verify_evidence(record)
        version = next_version(record)
        entry = spec.stage(record, params, input_root, version, auth, root)
        entry.update({"version": version, "reservationId": reservation["reservationId"], "stagedAt": _now_text()})
        versions = list(record.get("stagedVersions") or [])
        versions.append(entry)
        record["stagedVersions"] = versions
        reservation["staged"] = True
        reservation["stagedVersion"] = version
        if record.get("producedVersion") is None:
            record["state"] = "source_staged"
        _note(record, "source_staged", version=version, fileCount=len(entry.get("files") or []))
        save_job(spec, record, root)
    out = {"workflow": spec.name, "version": version, "jobState": record["state"],
           "files": [{"name": f["name"], "sha256": f["sha256"], "bytes": f["bytes"]} for f in entry["files"]]}
    if entry.get("primaryFile"):
        out[spec.production_file_key()] = entry["primaryFile"]
    for key in ("questionCount", "wordingNotes", "entries"):
        if key in entry:
            out[key] = entry[key]
    return out


def _staged_entry(record, version):
    return next((v for v in (record.get("stagedVersions") or []) if int(v.get("version") or 0) == int(version)), None)


def _verify_staged(entry, input_root):
    for item in entry.get("files") or []:
        path = bridge._join_checked(input_root, item["name"], "a staged file")
        if not os.path.isfile(path) or os.path.islink(path) or bridge.file_digest(path) != item["sha256"]:
            raise BridgeRefusal("scope_drift", "a staged file is missing or its bytes have changed since it was staged",
                                {"file": item["name"]})


def op_production(spec, request, auth, root, step):
    params = bridge._require_object(request, "params")
    file_key = spec.production_file_key()
    keys = ("inputRoot", "resolvedPlanFile", "approvalFile", "reservationId", "toolchain")
    bridge._closed_keys(params, keys + ((file_key,) if file_key else ()), "params")
    if step not in spec.steps:
        raise BridgeRefusal("unknown_operation", "this workflow takes no %s step" % step)
    input_root = bridge._contained_root(bridge._require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    resolved_plan_file = bridge._require_str(params, "resolvedPlanFile", "params", bridge.SAFE_NAME_RX, 128)
    approval_file = bridge._require_str(params, "approvalFile", "params", bridge.SAFE_NAME_RX, 128)
    staged_file = bridge._require_str(params, file_key, "params", bridge.SAFE_NAME_RX, 128) if file_key else None
    toolchain = parse_toolchain(params, spec)
    job_id, course_id = bridge._job_identity(request)
    # PHASE 1, HELD: validate against current state, decide the toolchain, consume the reservation.
    with job_lock(spec, job_id, root, purpose="%s.%s.start" % (spec.name, step)):
        record = load_job(spec, job_id, course_id, root, auth=auth)
        if record.get("state") in ("created", "plan_resolved", "sources_bound", "declined"):
            raise BridgeRefusal("authorization_absent", "no complete approval is recorded for this job; generation "
                                "cannot proceed until the bound pair verifies")
        bridge.verify_decision_covers_current_scope(record)
        if record.get("approvalRef") != approval_file:
            raise BridgeRefusal("scope_drift", "the named approval is not this job's recorded approval")
        if record.get("resolvedPlanFile") != resolved_plan_file:
            raise BridgeRefusal("scope_drift", "the named plan is not this job's resolved plan")
        permit = bridge.verify_permit(record, auth, root, expect_input_root=input_root, check_allowance=False)
        reservation = bridge._require_reservation(record, params, "params", step=step)
        if not reservation.get("staged"):
            raise BridgeRefusal("authorization_mismatch", "this reservation has staged no content to produce from")
        entry = _staged_entry(record, reservation.get("stagedVersion"))
        if entry is None or (file_key and entry.get("primaryFile") != staged_file):
            raise BridgeRefusal("scope_drift", "that staged file is not the one this reservation staged")
        _verify_staged(entry, input_root)
        if step == "produce":
            _require_first_draft(record)
        elif record.get("producedVersion") is None:
            raise BridgeRefusal("authorization_absent", "nothing has been produced for this job yet, so there is "
                                "nothing to revise")
        appearance = spec.toolchain_gate(record, toolchain, input_root)
        reservation["consumed"] = True
        reservation["consumedFor"] = step
        settlement = {"settlementId": bridge.sha256_text("%s|%s|%s|%s" % (job_id, reservation["reservationId"], step,
                                                                          _now_text()))[:32],
                      "seq": int(record.get("settlementSeq") or 0) + 1, "step": step,
                      "reservationId": reservation["reservationId"], "version": entry["version"],
                      "startedAt": _now_text()}
        record["settlementSeq"] = settlement["seq"]
        record["settlement"] = dict(settlement, state="started")
        _note(record, "%s_started" % step, version=entry["version"], settlementId=settlement["settlementId"])
        save_job(spec, record, root)
    # PHASE 2, NOT HELD: the kernel runs. The call itself is inside the try (CURR-HARNESS-V1-AUDIT-FIX-001):
    # until 2026-12-12 only the reading of its result was, so a kernel that overran its deadline or could not
    # be started raised from run_cli and left this settlement `started` for good. Every refusal now ends it in
    # the bridge's kernel_failure state with its reason, while no newer settlement has started.
    scrub = scrubber_for(record, input_root, auth, root, toolchain)
    try:
        completed = run_cli(spec, spec.production_args(step, record, entry, input_root, toolchain), root,
                            env=toolchain_env(toolchain))
        result = kernel_json(completed, step, scrub)
    except BridgeRefusal as refusal:
        with job_lock(spec, job_id, root, purpose="%s.%s.failed" % (spec.name, step),
                      timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
            current = load_job(spec, job_id, course_id, root, auth=auth)
            state, failure = bridge.kernel_failure(refusal)
            if int(current.get("settlementSeq") or 0) == settlement["seq"]:
                current["settlement"] = dict(settlement, state=state, failure=failure, settledAt=_now_text())
            _note(current, "%s_%s" % (step, state), settlementId=settlement["settlementId"],
                  reason=failure["reason"])
            save_job(spec, current, root)
        raise
    # PHASE 3, HELD AGAIN: settle against the record as it now stands.
    with job_lock(spec, job_id, root, purpose="%s.%s.settle" % (spec.name, step),
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        current = load_job(spec, job_id, course_id, root, auth=auth)
        newest = int(current.get("settlementSeq") or 0)
        if newest > settlement["seq"]:
            _note(current, "%s_settlement_superseded" % step, settlementId=settlement["settlementId"])
            save_job(spec, current, root)
            raise BridgeRefusal("job_conflict", "a newer generation settled this job while this one was running; the "
                                "completed work is preserved and its result is not applied over the newer state",
                                {"thisSettlement": settlement["seq"], "newestSettlement": newest})
        projection = spec.production_projection(step, current, result)
        current["state"] = "produced" if step == "produce" else "revised"
        current["producedVersion"] = entry["version"]
        history = [row for row in (current.get("producedVersions") or [])
                   if isinstance(row, dict) and row.get("version") != entry["version"]]
        history.append({"version": entry["version"], "step": step, "settlementId": settlement["settlementId"],
                        "settledAt": _now_text(), "appearance": appearance,
                        "outputs": projection.get("outputs") or []})
        current["producedVersions"] = history
        current["settlement"] = dict(settlement, state="settled", settledAt=_now_text())
        _note(current, step, version=entry["version"], settlementId=settlement["settlementId"])
        save_job(spec, current, root)
    return {"workflow": spec.name, "step": step, "jobState": current["state"],
            "producedVersion": current["producedVersion"], "settlementId": settlement["settlementId"],
            "generationsUsed": int(current.get("generationsReserved") or 0),
            "generationAllowance": permit["generationAllowance"], "appearance": appearance,
            "toolchain": {"namedKeys": sorted(toolchain)}, "kernel": projection,
            "note": ("Kernel success is structural completeness, not content acceptance, correctness, accessibility "
                     "sign-off, release readiness or any authority beyond a private draft.")}


def op_render(spec, request, auth, root=None):
    params = bridge._require_object(request, "params")
    bridge._closed_keys(params, ("inputRoot", "approvalFile", "toolchain"), "params")
    input_root = bridge._contained_root(bridge._require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    approval_file = bridge._require_str(params, "approvalFile", "params", bridge.SAFE_NAME_RX, 128)
    toolchain = parse_toolchain(params, spec)
    job_id, course_id = bridge._job_identity(request)
    with job_lock(spec, job_id, root, purpose="%s.render.start" % spec.name):
        record = load_job(spec, job_id, course_id, root, auth=auth)
        if record.get("producedVersion") is None:
            raise BridgeRefusal("authorization_absent", "nothing has been produced for this job yet, so there is "
                                "nothing to render")
        if record.get("approvalRef") != approval_file:
            raise BridgeRefusal("scope_drift", "the named approval is not this job's recorded approval")
        if bridge._normalized(record.get("inputRoot") or "") != bridge._normalized(input_root):
            raise BridgeRefusal("scope_drift", "this request names a different input root than the job")
        bridge.verify_evidence(record)
        bridge._contained_destination(record.get("targetRoot") or "", "the job's target root", auth, root)
        appearance = spec.toolchain_gate(record, toolchain, input_root)
        render_id = bridge.sha256_text("%s|%s|render|%s" % (spec.name, job_id, _now_text()))[:32]
        started_version = record.get("producedVersion")
        record["render"] = {"renderId": render_id, "state": "started", "producedVersionAtStart": started_version,
                            "startedAt": _now_text()}
        save_job(spec, record, root)
    # The kernel call is inside the try, as production's is (CURR-HARNESS-V1-AUDIT-FIX-001), so an overrun
    # deadline or a kernel that could not start ends this render too, with its reason, never `started`.
    scrub = scrubber_for(record, input_root, auth, root, toolchain)
    try:
        completed = run_cli(spec, spec.render_args(record, input_root, toolchain), root, env=toolchain_env(toolchain))
        result = kernel_json(completed, "render", scrub)
    except BridgeRefusal as refusal:
        with job_lock(spec, job_id, root, purpose="%s.render.failed" % spec.name,
                      timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
            current = load_job(spec, job_id, course_id, root, auth=auth)
            state, failure = bridge.kernel_failure(refusal)
            if (current.get("render") or {}).get("renderId") == render_id:
                current["render"] = dict(current["render"], state=state, failure=failure, settledAt=_now_text())
            _note(current, "render_%s" % state, renderId=render_id, reason=failure["reason"])
            save_job(spec, current, root)
        raise
    with job_lock(spec, job_id, root, purpose="%s.render.settle" % spec.name,
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        current = load_job(spec, job_id, course_id, root, auth=auth)
        projection = spec.render_projection(current, result)
        current["render"] = {"renderId": render_id, "state": "settled", "producedVersionAtStart": started_version,
                             "matchesCurrentProducedVersion": current.get("producedVersion") == started_version,
                             "appearance": appearance, "outputs": projection.get("outputs") or [],
                             "settledAt": _now_text()}
        _note(current, "rendered", renderId=render_id)
        save_job(spec, current, root)
    return {"workflow": spec.name, "renderId": render_id, "jobState": current.get("state"),
            "producedVersionAtStart": started_version,
            "matchesCurrentProducedVersion": current["render"]["matchesCurrentProducedVersion"],
            "appearance": appearance, "toolchain": {"namedKeys": sorted(toolchain)}, "kernel": projection,
            "note": ("A render refreshes the private preview under the live, unchanged approval. It is not a new "
                     "draft, and it accepts nothing.")}


def op_job_status(spec, request, auth, root=None):
    params = bridge._require_object(request, "params")
    bridge._closed_keys(params, (), "params")
    job_id, course_id = bridge._job_identity(request)
    record = load_job(spec, job_id, course_id, root, auth=auth)
    permit = record.get("permit") if isinstance(record.get("permit"), dict) else None
    try:
        bridge.verify_decision_covers_current_scope(record)
        decision_state = "valid"
    except BridgeRefusal:
        decision_state = "absent_or_stale"
    return {
        "workflow": spec.name, "jobId": record["jobId"], "courseId": record["courseId"],
        "jobState": record.get("state"), "simulated": record.get("simulated", False),
        "planDigest": record.get("planDigest"), "summaryDigest": record.get("summaryDigest"),
        "resolvedPlanFile": record.get("resolvedPlanFile"), "summaryFile": record.get("summaryFile"),
        "approvalFile": record.get("approvalRef"), "approvalId": record.get("approvalId"),
        "inputRoot": record.get("inputRoot"), "targetRoot": record.get("targetRoot"),
        "display": record.get("display") or {},
        "stagedVersions": [{"version": v.get("version"), "primaryFile": v.get("primaryFile"),
                            "files": [{"name": f.get("name"), "sha256": f.get("sha256")} for f in v.get("files") or []]}
                           for v in (record.get("stagedVersions") or [])],
        "producedVersion": record.get("producedVersion"),
        "producedVersions": [{"version": row.get("version"), "step": row.get("step"),
                              "appearance": row.get("appearance"), "outputs": row.get("outputs") or []}
                             for row in (record.get("producedVersions") or []) if isinstance(row, dict)],
        "render": record.get("render"),
        "decision": None if not isinstance(record.get("decision"), dict) else {
            "scopeDigest": record["decision"].get("scopeDigest"), "approvalId": record["decision"].get("approvalId"),
            "approvedBy": record["decision"].get("approvedBy"), "simulated": bool(record["decision"].get("simulated")),
            "coversCurrentScope": decision_state == "valid"},
        "permit": None if permit is None else {
            "permitId": permit.get("permitId"), "sourceCount": len(permit.get("sources") or []),
            "totalBytes": permit.get("totalBytes"), "route": permit.get("route"), "purpose": permit.get("purpose"),
            "expiresAt": permit.get("expiresAt"), "generationsUsed": permit.get("generationsUsed"),
            "generationAllowance": permit.get("generationAllowance"), "revoked": bool(permit.get("revoked")),
            "sources": [{"sourceId": e.get("sourceId"), "class": e.get("class"), "bytes": e.get("bytes"),
                         "rawSha256": e.get("rawSha256"), "deliveredSha256": e.get("deliveredSha256")}
                        for e in (permit.get("sources") or [])]},
        "generationsReserved": int(record.get("generationsReserved") or 0),
        "restorationLaunchedNothing": True,
    }


# =====================================================================================================
# THE CATALOGUE
# =====================================================================================================
def catalogue(specs):
    """(operation -> handler, operation -> deadline, workflow -> operation names), in spec order."""
    handlers, deadlines, by_workflow = {}, {}, {}
    for spec in specs:
        handlers.update(spec.handlers())
        deadlines.update(spec.deadlines())
        by_workflow[spec.name] = list(spec.operation_names())
    return handlers, deadlines, by_workflow
